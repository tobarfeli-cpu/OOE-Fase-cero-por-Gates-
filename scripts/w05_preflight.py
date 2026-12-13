"""Independent, read-only W05 diagnostics. Publication is always blocked."""
import argparse
from contextlib import closing
from datetime import date
from hashlib import sha256
from io import BytesIO
from itertools import chain
import json
from pathlib import Path
import re
import unicodedata

from openpyxl import load_workbook
from PIL import Image

from property_brief import cell_text, code_identifiers
from property_brief_actions import _has_iso_date


DR = 'Design Requirements'
ER = 'Evidence Register'
CONTROL = 'Project Control'
TABLES = {
    DR: ('DR ID',),
    ER: ('Evidence ID',),
    'PB Codes': ('ID', 'DR ID', 'Evidence ID', 'Consulted', 'Pending ID'),
    'PB Pending': ('ID', 'Revision', 'Status', 'Evidence ID'),
    'PB Guidance': ('Checked on',),
    'PB History': ('ID', 'Revision', 'Status'),
    'PB Figures': ('Image',),
}
REQUIRED_PB = ('PB Issue', 'PB Codes', 'PB Pending', 'PB History', 'PB Figures')
ALIASES = {
    DR: {
        'DR ID': ('Design Requirement ID', 'Requirement ID'),
        'Requirement': ('Design Requirement', 'Requisito', 'Requirement / instruction',
                        'Requirement / decision', 'Design requirement / decision', 'Requirement / action', 'Design instruction / criterion'),
        'Instruction': ('Design instruction',),
        'Evidence ID': ('Evidence IDs', 'Evidence', 'Evidence / Source', 'Evidence IDs / references', 'Evidence IDs / source references',
                        'Evidence / finding / decision references', 'Evidence / decision IDs'),
        'Controls': ('AR / P controls',),
        'Recorded status': ('Task status',),
        'Source': ('Source / decision', 'Source / evidence', 'Basis'),
        'Verification': ('Verification / acceptance', 'Verification planned', 'Planned verification'),
        'Drawing / issue': ('Drawing / sheet', 'Drawing / model', 'Drawing / issue reference'),
        'Disposition': ('Applicability', 'Disposition / status'),
        'Rationale': ('Justification', 'Exclusion rationale', 'N/A rationale', 'Reason'),
        'Reviewer': ('Reviewed by', 'Revisor'),
        'Destination': ('Proposed destination', 'Handoff destination'),
    },
    ER: {'Evidence ID': ('Evidence IDs', 'ID'), 'Status': ('Evidence status',)},
    'PB Pending': {'Evidence ID': ('Evidence', 'Evidence IDs')},
    'PB Codes': {'Evidence ID': ('Evidence', 'Evidence IDs')},
}
SHEET_ALIASES = {DR: ('Design Requirements Register',), ER: ('Master Evidence Register',),
                 CONTROL: ('Project Setup',)}


def normalized(value):
    value = unicodedata.normalize('NFKC', cell_text(value)).casefold()
    return ' '.join(value.split())


def first_sheet(workbook, title, errors):
    names = {normalized(name) for name in (title, *SHEET_ALIASES.get(title, ()))}
    matches = [name for name in workbook.sheetnames if normalized(name) in names]
    if len(matches) > 1:
        errors.add('AMBIGUOUS_SHEET:' + title)
    return matches[0] if len(matches) == 1 else None


def table(sheet, title, required, errors):
    """Locate one header and retain physical XLSX row numbers through blank rows."""
    variants = ALIASES.get(title, {})
    reverse = {normalized(alias): key for key in (*required, *variants)
               for alias in (key, *variants.get(key, ()))}
    stream = enumerate(sheet.values, start=1)
    # Keep the title block bounded while allowing several leading notes and blank rows.
    buffered = []
    for _ in range(32):
        item = next(stream, None)
        if item is None:
            break
        buffered.append(item)
    headers = []
    for row_number, cells in buffered:
        keys = [reverse.get(normalized(v), cell_text(v)) for v in cells]
        if set(required) <= set(keys):
            headers.append((row_number, keys))
    if len(headers) != 1:
        errors.add('SCHEMA:' + title)
        return []
    location, keys = headers[0]
    populated = [normalized(key) for key in keys if key]
    if len(set(populated)) != len(populated):
        errors.add('SCHEMA:' + title)
        return []
    records = []
    for row_number, cells in chain(buffered, stream):
        if row_number > location and any(cell_text(v) for v in cells):
            record = {key: cell_text(value) for key, value in zip(keys, cells) if key}
            record['location'] = {'sheet': sheet.title, 'row': row_number}
            records.append(record)
    return records


def field_pairs(sheet, title, errors):
    result = {}
    for row in sheet.values:
        if not any(cell_text(value) for value in row):
            continue
        key, value = (cell_text(v) for v in (tuple(row) + (None, None))[:2])
        if normalized(key) in {'field', 'key', 'campo'} and normalized(value) in {'value', 'valor'}:
            continue
        if not key or key in result:
            errors.add('DUPLICATE_OR_INVALID_KEY:' + title)
        else:
            result[key] = value
    return result


def indexed(records, key, errors):
    result = {}
    for row in records:
        identifier = row.get(key, '')
        if not identifier or identifier.startswith('=') or identifier in result:
            errors.add('INVALID_ID:' + key)
        else:
            result[identifier] = row
    return result


def references(value):
    """Only explicit IDs delimited by slash, semicolon, comma or a line break."""
    return list(dict.fromkeys(part.strip() for part in re.split(r'[/;,\n]', value) if part.strip()))


def evidence_references(value):
    # Real W05s distinguish evidence from findings/decisions with a vertical bar.
    # Tagged findings and narrative requests are preserved in the raw field.
    sections = value.split('|')
    evidence = []
    for section in sections:
        tag = re.match(r'\s*(Evidence Register|Sheet Review|Risk Decision Log)\s*/\s*',
                       section, re.I)
        if tag and tag[1].casefold() != 'evidence register':
            continue
        section = section[tag.end():] if tag else section
        for item in references(section):
            bare = re.sub(r'\s*\([^()]*\)\s*$', '', item)
            if re.fullmatch(r'(?:[A-Za-z]+-?\d+[A-Za-z]?(?:-[A-Za-z0-9]+)*|EV-[A-Z][A-Z0-9-]*)', bare):
                if not re.fullmatch(r'R\d+', bare):
                    evidence.append(bare)
    return list(dict.fromkeys(evidence))


def valid_date(value, cutoff):
    # openpyxl exposes native Excel dates as midnight datetime strings via cell_text.
    value = value.removesuffix(' 00:00:00')
    return _has_iso_date(value) and date.fromisoformat(value) <= cutoff


def revision_order(revision):
    match = re.fullmatch(r'REV[ _-]?(\d+)(?:_TEST_ONLY)?', revision, re.I)
    return int(match[1]) if match else None


def verify_history(pending, history, evidence, issue, errors):
    events_by_id = {}
    for item in history:
        events_by_id.setdefault(item.get('ID', ''), []).append(item)
    for identifier in events_by_id.keys() - pending.keys():
        errors.add('HISTORY_ORPHAN:' + identifier)
    for identifier, item in pending.items():
        events = events_by_id.get(identifier, [])
        ranks = [revision_order(event.get('Revision', '')) for event in events]
        active_rank = revision_order(item.get('Revision', ''))
        statuses = {event.get('Status', '') for event, rank in zip(events, ranks)
                    if event.get('Revision') == item.get('Revision') or (rank is not None and rank == active_rank)}
        future_or_ambiguous = (
            any(rank is None for rank in ranks) and
            any(event.get('Revision') != item.get('Revision') for event in events)
        ) or (active_rank is not None and any(rank is not None and rank > active_rank for rank in ranks))
        issue_rank = revision_order(issue.get('Revision', ''))
        if (statuses != {item.get('Status')} or not item.get('Revision') or not item.get('Status')
                or future_or_ambiguous or (issue_rank is not None and active_rank is not None and active_rank > issue_rank)):
            errors.add('HISTORY:' + identifier)
        refs = evidence_references(item.get('Evidence ID', ''))
        if any(ref not in evidence for ref in refs):
            errors.add('EVIDENCE:PENDING:' + identifier)
        if normalized(item.get('Status')) == 'closed' and (not refs or any(
                normalized(evidence.get(ref, {}).get('Status')) != 'verified' for ref in refs)):
            errors.add('CLOSURE:' + identifier)


def verify_figures(rows, root, pending, errors, expected_images):
    figures = {}
    for row in rows:
        reference = row.get('Image', '')
        if not reference:
            if row.get('Pending ID') not in pending:
                errors.add('IMAGE')
            continue
        relative = Path(reference)
        target = (root / relative).resolve()
        if relative.is_absolute() or not target.is_relative_to(root) or reference in figures:
            errors.add('IMAGE_PATH')
            continue
        try:
            data = target.read_bytes()
            with Image.open(BytesIO(data)) as image:
                if image.format not in ('PNG', 'JPEG'):
                    raise ValueError('Unsupported image format')
                image.verify()
            digest = sha256(data).hexdigest()
            expected = row.get('SHA-256') or row.get('SHA256')
            if expected and expected.lower() != digest:
                errors.add('IMAGE_HASH:' + reference)
            figures[reference] = digest
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            errors.add('IMAGE')
    if expected_images is not None and len(figures) != expected_images:
        errors.add('EXPECTED_FIGURES')
    return figures


def reconcile_requirements(requirements, evidence, codes, errors):
    links = {identifier: set() for identifier in requirements}
    for code_id, code in codes.items():
        dr_id = code.get('DR ID', '')
        if dr_id in links:
            links[dr_id].add(code_id)
        elif dr_id or not code.get('Pending ID'):
            errors.add('DR:' + code_id)
    diagnostics = []
    for identifier, row in requirements.items():
        stated_codes = code_identifiers(row.get('Source', ''))
        inconsistencies, missing = [], []
        for code_id in sorted(stated_codes):
            if code_id not in codes or codes[code_id].get('DR ID') != identifier:
                inconsistencies.append('PB_CODE_REFERENCE:' + code_id)
        if row.get('Source'):
            for code_id in sorted(links[identifier] - stated_codes):
                inconsistencies.append('PB_CODE_BACKLINK:' + code_id)
        for code_id in sorted(links[identifier]):
            code = codes[code_id]
            for dr_field, code_field in (('Instruction', 'Instruction'), ('Verification', 'Verification'),
                                         ('Controls', 'Controls')):
                if row.get(dr_field) and code.get(code_field) and row[dr_field] != code[code_field]:
                    inconsistencies.append(f'PB_CODE_FIELD:{code_id}:{dr_field}')
        refs = evidence_references(row.get('Evidence ID', '') or row.get('Acceptance Evidence', ''))
        related = list(dict.fromkeys(refs + [ref for code_id in sorted(links[identifier])
                                            for ref in evidence_references(codes[code_id].get('Evidence ID', ''))]))
        if not (row.get('Requirement') or row.get('Instruction')):
            missing.append('REQUIREMENT')
        if not related:
            missing.append('EVIDENCE')
        for ref in related:
            if ref not in evidence:
                inconsistencies.append('UNKNOWN_EVIDENCE:' + ref)
        exclusion = normalized(row.get('Disposition')) in {'excluded', 'excluido', 'n/a', 'not applicable', 'no aplica'}
        reason = row.get('Rationale', '')
        if exclusion and not reason:
            missing.append('EXCLUSION_RATIONALE')
        if exclusion and links[identifier]:
            inconsistencies.append('EXCLUSION_WITH_LINK')
        if not exclusion and not links[identifier]:
            missing.append('PB_CODE_LINK')
        if inconsistencies:
            errors.add('RECONCILIATION:' + identifier)
        if exclusion and reason and not inconsistencies:
            state, action = 'excluded', 'Preservar la justificación y revisar si cambia el alcance.'
        elif links[identifier] and not missing and not inconsistencies:
            state, action = 'linked', 'Cotejar el traspaso con la fuente y el responsable.'
        else:
            state, action = 'pending', 'Resolver faltantes y cotejar vínculos explícitos con el coordinador.'
        diagnostics.append({'dr_id': identifier, 'location': row['location'],
                            'requirement': row.get('Requirement') or row.get('Instruction', ''),
                            'instruction': row.get('Instruction', ''), 'controls': row.get('Controls', ''),
                            'source_status': row.get('Recorded status', ''), 'owner': row.get('Owner', ''),
                            'evidence_raw': row.get('Evidence ID', ''),
                            'evidence_found': [ref for ref in related if ref in evidence],
                            'drawing_issue': row.get('Drawing / issue', ''),
                            'verification': row.get('Verification', ''), 'evidence': related,
                            'pb_codes': sorted(links[identifier]), 'status': state, 'missing': missing,
                            'inconsistencies': inconsistencies, 'exclusion_rationale': reason if exclusion else '',
                            'recorded_destination': row.get('Destination', ''), 'recorded_reviewer': row.get('Reviewer', ''),
                            'recommended_action': action})
    return diagnostics


def inspect_book(path, cutoff, *, expected_project=None, expected_images=None):
    """Identify the profile by sheet structure and diagnose explicit relationships."""
    path = Path(path).resolve()
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    errors, data, available = set(), {}, {}
    with closing(load_workbook(BytesIO(raw), read_only=True, data_only=False, keep_links=False)) as book:
        for title in (*TABLES, CONTROL, 'PB Issue'):
            name = first_sheet(book, title, errors)
            if name:
                available[title] = name
                if title in TABLES:
                    data[title] = table(book[name], title, TABLES[title], errors)
        control = field_pairs(book[available[CONTROL]], CONTROL, errors) if CONTROL in available else {}
        issue = field_pairs(book[available['PB Issue']], 'PB Issue', errors) if 'PB Issue' in available else {}
        inventory = list(book.sheetnames)
    adapted = any(normalized(title) in {normalized(key) for key in (*REQUIRED_PB, 'PB Guidance', 'PB Actions')}
                  for title in inventory)
    required = {DR, ER, *(REQUIRED_PB if adapted else (CONTROL,))}
    missing_sheets = sorted(required - available.keys())
    errors.update('MISSING_SHEET:' + title for title in missing_sheets)
    project = control.get('Project ID') or issue.get('Case', '')
    if not project or project.startswith('='):
        errors.add('PROJECT')
    if expected_project is not None and project != expected_project:
        errors.add('PROJECT_MISMATCH')
    if adapted and (not issue.get('Case') or issue.get('Case') != project):
        errors.add('CASE')
    if adapted and not issue.get('Revision'):
        errors.add('ISSUE_REVISION')
    if adapted and not valid_date(issue.get('Date', ''), cutoff):
        errors.add('DATE:Issue')
    requirements = indexed(data.get(DR, []), 'DR ID', errors)
    if not requirements:
        errors.add('EMPTY_DR')
    evidence = indexed(data.get(ER, []), 'Evidence ID', errors)
    pending = indexed(data.get('PB Pending', []), 'ID', errors)
    codes = indexed(data.get('PB Codes', []), 'ID', errors)
    verify_history(pending, data.get('PB History', []), evidence, issue, errors)
    for row in data.get('PB Guidance', []):
        if not valid_date(row.get('Checked on', ''), cutoff):
            errors.add('DATE:Guidance')
        identifier = row.get('ID')
        if identifier and identifier not in pending:
            errors.add('GUIDANCE_PENDING:' + identifier)
        if identifier in pending and row.get('Revision') and row['Revision'] != pending[identifier].get('Revision'):
            errors.add('GUIDANCE_REVISION:' + identifier)
    for identifier, row in codes.items():
        if not valid_date(row.get('Consulted', ''), cutoff):
            errors.add('DATE:Consulted')
        if any(ref not in evidence for ref in evidence_references(row.get('Evidence ID', ''))):
            errors.add('EVIDENCE:' + identifier)
        if row.get('Pending ID') and row['Pending ID'] not in pending:
            errors.add('PENDING:' + identifier)
    diagnostics = reconcile_requirements(requirements, evidence, codes, errors)
    figures = verify_figures(data.get('PB Figures', []), path.parent, pending, errors, expected_images)
    if digest != sha256(path.read_bytes()).hexdigest():
        raise RuntimeError('SOURCE_CHANGED')
    return {'mode': 'TEST_ONLY', 'publication': 'BLOCKED', 'project': project, 'sha256': digest,
            'profile': 'PB' if adapted else 'native', 'sheets': inventory, 'missing_sheets': missing_sheets,
            'errors': sorted(errors), 'images': figures, 'total': len(diagnostics),
            'codes_without_dr': [key for key, row in codes.items() if not row.get('DR ID')],
            'code_evidence': {key: {'raw': row.get('Evidence ID', ''),
                                   'ids': evidence_references(row.get('Evidence ID', '')),
                                   'pending_id': row.get('Pending ID', '')} for key, row in codes.items()},
            'pending_mapping': sum(row['status'] == 'pending' for row in diagnostics),
            'code_links_by_dr': {row['dr_id']: row['pb_codes'] for row in diagnostics},
            'requirements': diagnostics}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('xlsx', type=Path)
    parser.add_argument('--cutoff', required=True, type=date.fromisoformat, help='Fecha de corte local de Los Ángeles')
    parser.add_argument('--expected-project')
    parser.add_argument('--expected-images', type=int)
    args = parser.parse_args()
    result = inspect_book(args.xlsx, args.cutoff, expected_project=args.expected_project,
                          expected_images=args.expected_images)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
