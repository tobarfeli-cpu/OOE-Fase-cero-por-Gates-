"""TEST_ONLY documentary reconciliation before Property Brief generation."""
import argparse
from collections import defaultdict
from contextlib import closing
from datetime import date
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import unicodedata

from openpyxl import load_workbook

from w05_preflight import DR, ER, TABLES, first_sheet, inspect_book, table
from property_brief import code_identifiers

DR_TOKEN = re.compile(r'(?<![\w-])DR-\d+(?![\w-])', re.I)
SOURCE_TOKEN = re.compile(r'(?<![\w-])(?:F\d+|(?:SD|Q2)-\d+)(?![\w-])', re.I)
SHORT_SOURCE = re.compile(r'(?<![\w-])((?:SD|Q2)-\d+)\s*/\s*(\d+)(?![\w-])', re.I)
REVIEW_ID = 'Finding / Review ID (Sheet Review)'
REVIEW_REFS = 'Evidence Register IDs / related DR IDs'


def terms(value):
    decomposed = unicodedata.normalize('NFKD', value.casefold())
    return ' '.join(''.join(c for c in decomposed if not unicodedata.combining(c)).split())


def sheet_findings(sheet):
    """Read independently named columns and retain exact row locations."""
    headers = {
        'id': {terms(REVIEW_ID), 'review id', 'finding id'},
        'related': {terms(REVIEW_REFS), 'evidence ids', 'related dr ids'},
        'corrective': {'corrective action', 'accion correctiva'},
    }
    rows = enumerate(sheet.values, 1)
    result = defaultdict(list)
    for number, row in rows:
        labels = [terms(str(v or '')) for v in row]
        indexes = {key: [i for i, label in enumerate(labels) if label in names]
                   for key, names in headers.items()}
        if not indexes['id']:
            continue
        if any(len(matches) > 1 for matches in indexes.values()):
            raise ValueError('Ambiguous Sheet Review columns')
        break
    else:
        raise ValueError('Missing Sheet Review identifier header')
    for number, row in rows:
        fields = {key: str(row[matches[0]] or '').strip() if matches else ''
                  for key, matches in indexes.items()}
        if SOURCE_TOKEN.fullmatch(fields['id']):
            fields['row'] = number
            result[fields['id'].upper()].append(fields)
    return dict(result)


def relation(forward, backward, *, proposed=False, ambiguous=False, contradictory=False):
    if contradictory:
        return 'Contradictorio'
    if ambiguous:
        return 'Ambiguo'
    if forward and backward:
        return 'Explícito bidireccional'
    if forward or backward:
        return 'Explícito unidireccional'
    return 'Propuesto' if proposed else 'Inexistente'


def explain_sources(requirement, findings, evidence, evidence_reverse=None):
    raw, identifier = requirement['evidence_raw'], requirement['dr_id'].upper()
    evidence_reverse = evidence_reverse or {}
    out, explicit, excluded = [], set(), set()
    for match in SHORT_SOURCE.finditer(raw):
        token, suffix = match.groups()
        base = token.upper()
        alternate = base.rsplit('-', 1)[0] + '-' + suffix
        excluded.add(base)
        locations = [{'id': key, 'row': source['row'],
                      'reverse': identifier in {m.upper() for m in DR_TOKEN.findall(source['related'] + ' ' + source['corrective'])}}
                     for key in (base, alternate) for source in findings.get(key, [])]
        out.append({'namespace': 'Sheet Review', 'reference': match[0], 'status': 'Ambiguo',
                    'locations': locations, 'note': 'Abreviatura; las ubicaciones exactas son pistas, no una expansión aprobada.'})
    for index, block in enumerate(raw.split('|')):
        tagged_review = bool(re.match(r'\s*Sheet Review\s*/', block, re.I))
        tagged_evidence = bool(re.match(r'\s*Evidence Register\s*/', block, re.I))
        for token in dict.fromkeys(m.upper() for m in SOURCE_TOKEN.findall(block)):
            if token in excluded or tagged_evidence or (index and not tagged_review and token.startswith('F')):
                continue
            explicit.add(token)
            locations = findings.get(token, [])
            if not locations and token in evidence and token.startswith('F') and not tagged_review:
                continue
            if locations and token in evidence and token.startswith('F') and not tagged_review:
                out.append({'namespace': 'Sheet Review / Evidence Register', 'reference': token,
                            'status': 'Ambiguo', 'locations': [x['row'] for x in locations],
                            'note': 'El mismo ID existe en registros distintos; falta calificador de origen.'})
                continue
            reverse = {m.upper() for item in locations for m in
                       DR_TOKEN.findall(item['related'] + ' ' + item['corrective'])}
            out.append({'namespace': 'Sheet Review', 'reference': token,
                        'status': relation(bool(locations), identifier in reverse,
                                           ambiguous=len(locations) > 1,
                                           contradictory=bool(reverse and identifier not in reverse)),
                        'locations': [item['row'] for item in locations]})
    for token, locations in findings.items():
        if token in explicit or token in excluded:
            continue
        reverse = [item['row'] for item in locations if identifier in {
            m.upper() for m in DR_TOKEN.findall(item['related'] + ' ' + item['corrective'])}]
        if reverse:
            out.append({'namespace': 'Sheet Review', 'reference': token,
                        'status': relation(False, True, ambiguous=len(locations) > 1), 'locations': reverse})
    reverse_refs = [key for key, ids in evidence_reverse.items() if identifier in ids]
    for token in dict.fromkeys([*requirement['evidence'], *reverse_refs]):
        if token in excluded or any(row['reference'] == token and row['namespace'].startswith('Sheet Review') for row in out):
            continue
        out.append({'namespace': 'Evidence Register', 'reference': token,
                    'status': relation(token in evidence and token in requirement['evidence'], token in reverse_refs,
                                       ambiguous=len(evidence.get(token, [])) > 1),
                    'locations': evidence.get(token, [])})
    return out


def classify(description, instruction, *, agency='', jurisdiction='', scope='', project='', official_requirement=None):
    """Categorize purpose and action; confirmation is a separate verified input."""
    combined = terms(description + ' ' + instruction)
    action = terms(instruction)
    external = bool(re.search(r'\b(?:obtener|solicitar|consultar|confirmar|verificar|tramitar|gestionar|presentar|request|submit|confirm)\b', action))
    transaction = bool(re.search(r'\b(?:permiso|autorizacion|aprobacion|clearance|entitlement|permit|approval|encroachment|lot merger|dedicacion|merger)\b', combined))
    agency_named = bool(agency and terms(agency) != 'otras agencias')
    authoritative_action = bool(re.search(r'\b(?:ciudad|municipal|planning|building|fire|autoridad|agencia|utility|jurisdiccion)\b', action))
    internal = bool(re.search(r'\b(?:custodia|control documental|registro operativo|w05|gate|decision interna|control interno)\b', combined))
    uncertain = bool(re.search(r'\b(?:confirmar|verificar|cotejar|conciliar|resolver|justificar|evaluar|determinar|pendiente|aplicabilidad|discrepancia|contradice|no demuestra)\b', action))
    document = official_requirement or {}
    if (document.get('verified') is True and agency_named and jurisdiction and scope and project == document.get('case')
            and all(document.get(k) for k in ('case', 'source', 'scope', 'agency', 'condition'))
            and terms(document['agency']) == terms(agency) and terms(document['scope']) == terms(scope)
            and terms(document.get('jurisdiction', '')) == terms(jurisdiction)):
        return 'CLEARANCE_CONFIRMED', 'Determinación oficial específica verificada para el mismo alcance y organismo.'
    if internal and not (external and authoritative_action):
        return 'INTERNAL_QA_CONTROL', 'La acción trata custodia, revisión o decisión interna.'
    if external and transaction and agency_named and jurisdiction and scope and authoritative_action:
        return 'CLEARANCE_POTENTIAL', 'La acción contempla una gestión identificable y aún necesita confirmación oficial.'
    if external or uncertain or not action:
        return 'VERIFICATION_REQUIRED', 'La acción pide obtener, conciliar o comprobar una condición.'
    return 'TECHNICAL_REQUIREMENT', 'La acción disponible se refiere a diseño o coordinación técnica.'


def compare_requirements(before, after):
    """Compare revisions of one project without discarding either record."""
    old, new = ({item['dr_id']: item for item in data} for data in (before, after))
    fields = ('requirement', 'instruction', 'evidence_raw', 'controls', 'source_status',
              'drawing_issue', 'owner', 'verification')
    for identifier in sorted(old.keys() | new.keys()):
        a, b = old.get(identifier), new.get(identifier)
        changed = [] if not a or not b else [f for f in fields if a.get(f) != b.get(f)]
        contradiction = bool(a and b and
                             {terms(a.get('source_status', '')), terms(b.get('source_status', ''))}
                             in ({'applicable', 'not applicable'}, {'aplica', 'no aplica'}))
        status = ('Nuevo' if not a else 'Retirado' if not b else 'Contradictorio' if contradiction
                  else 'Modificado' if changed else 'Duplicado exacto')
        yield {'id': identifier, 'status': status, 'changed': changed,
               'before': a['location'] if a else None, 'after': b['location'] if b else None}


def group_transactions(records):
    """Group only explicitly scoped proposals for one project and jurisdiction."""
    grouped = {}
    fields = ('project', 'jurisdiction', 'agency', 'permit', 'procedure', 'trigger')
    for row in records:
        if not all(str(row.get(key, '')).strip() for key in fields):
            continue
        key = tuple(terms(row[field]) for field in fields)
        group = grouped.setdefault(key, {'key': key, 'sources': []})
        group['sources'].append(row)
    return list(grouped.values())


def reconcile_book(path, cutoff, *, test_only=False):
    if not test_only:
        raise ValueError('TEST_ONLY must be explicit')
    source = Path(path)
    raw = source.read_bytes()
    report = inspect_book(source, cutoff)
    errors = set()
    with closing(load_workbook(BytesIO(raw), read_only=True, keep_links=False)) as book:
        review = first_sheet(book, 'Sheet Review', errors)
        findings = sheet_findings(book[review]) if review else {}
        tables = {}
        for title in (DR, ER, 'PB Codes', 'PB Pending'):
            name = first_sheet(book, title, errors)
            tables[title] = table(book[name], title, TABLES[title], errors) if name else []
        pairs = {str(row[0]).strip(): str(row[1] or '').strip() for row in book['Project Control'].values
                 if len(row) > 1 and row[0]} if 'Project Control' in book else {}
    evidence, evidence_reverse, evidence_codes = defaultdict(list), defaultdict(set), defaultdict(set)
    for row in tables[ER]:
        identifier = row.get('Evidence ID', '')
        evidence[identifier].append(row['location'])
        for field in ('DR ID', 'DR IDs', 'Related DR IDs'):
            evidence_reverse[identifier].update(token.upper() for token in DR_TOKEN.findall(row.get(field, '')))
        for field in ('PB Code ID', 'PB Code IDs', 'Related PB Code IDs'):
            evidence_codes[identifier].update(code_identifiers(row.get(field, '')))
    codes = {row.get('ID'): row for row in tables['PB Codes']}
    pending = {row.get('ID'): row for row in tables['PB Pending']}
    dr_records = {row.get('DR ID'): row for row in tables[DR]}
    for row in report['requirements']:
        identifier = row['dr_id']
        row['source_relations'] = explain_sources(row, findings, evidence, evidence_reverse)
        declared = code_identifiers(dr_records[identifier].get('Source', ''))
        linked = set(row['pb_codes'])
        for code in sorted(declared | linked):
            target = codes.get(code, {})
            row['source_relations'].append({
                'namespace': 'PB Codes', 'reference': code,
                'status': relation(code in declared and bool(target), code in linked,
                                   contradictory=bool(target.get('DR ID') and code in declared and code not in linked)),
                'locations': [target['location']] if target else [],
            })
    report['code_relations'] = []
    for identifier, code in codes.items():
        target = code.get('Pending ID', '')
        reverse_pending = {key for key, item in pending.items() if any(
            identifier in code_identifiers(item.get(field, ''))
            for field in ('PB Code ID', 'PB Code IDs', 'Related PB Code IDs'))}
        for candidate in sorted(({target} if target else set()) | reverse_pending):
            report['code_relations'].append({'code': identifier, 'namespace': 'PB Pending', 'id': candidate,
                                             'status': relation(candidate == target and candidate in pending,
                                                                candidate in reverse_pending,
                                                                contradictory=bool(target and candidate != target)),
                                             'original_status': pending.get(candidate, {}).get('Status', '')})
        explicit_evidence = set(report['code_evidence'][identifier]['ids'])
        reverse_evidence = {key for key, ids in evidence_codes.items() if identifier in ids}
        for identifier_ref in sorted(explicit_evidence | reverse_evidence):
            report['code_relations'].append({'code': identifier, 'namespace': ER, 'id': identifier_ref,
                                             'status': relation(identifier_ref in evidence and identifier_ref in explicit_evidence,
                                                                identifier_ref in reverse_evidence,
                                                                ambiguous=len(evidence.get(identifier_ref, [])) > 1)})
    report['context'] = {'jurisdiction': pairs.get('Jurisdiction', ''),
                         'scope': pairs.get('Scope', '') or pairs.get('Project Scope', '')}
    report['reconciliation_errors'] = sorted(errors)
    if sha256(raw).hexdigest() != report['sha256'] or source.read_bytes() != raw:
        raise RuntimeError('SOURCE_CHANGED')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('xlsx', type=Path)
    parser.add_argument('--cutoff', type=date.fromisoformat, required=True)
    parser.add_argument('--test-only', action='store_true', required=True)
    args = parser.parse_args()
    result = reconcile_book(args.xlsx, args.cutoff, test_only=args.test_only)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
