"""Read existing Property Brief records for the progressive TEST_ONLY diagnostic."""
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from openpyxl import load_workbook

from clearance_progressive import Evidence, Event, REUSE, decide, process_event
from w05_preflight import TABLES, first_sheet, table
from w05_reconciliation import REVIEW_ID, reconcile_book

SHEETS = {
    'Project Control': ('Field', 'Value'),
    'Evidence Register': TABLES['Evidence Register'],
    'PB Sources': ('ID PB',),
    'PB Hazards': ('Evidence IDs', 'Tema'),
    'PB Issue': (),
    'PB Pending': TABLES['PB Pending'],
    'PB Actions': ('ID',),
    'PB Guidance': TABLES['PB Guidance'],
    'PB History': TABLES['PB History'],
    'PB Codes': TABLES['PB Codes'],
    'Request Log': ('Request ID', 'Evidence ID', 'Status'),
    'Sheet Review': (),
    'Design Requirements': TABLES['Design Requirements'],
    'Permit Readiness': ('Check ID', 'Status'),
    'Gate Control': ('Gate',),
}
OPEN = {'open', 'pending', 'in progress', 'research', 'agency confirmation', 'received', 'abierto', 'pendiente'}
SCOPE_KEYS = ('project', 'jurisdiction', 'apn', 'agency', 'subject', 'evidence',
              'request', 'permit', 'scope', 'revision')


@dataclass(frozen=True)
class Use:
    """Explicit mapping of an Evidence Register row to a diagnostic input."""
    field: str
    evidence_id: str
    allow_documentary_finding: bool = False


def read_property_brief(path, cutoff, *, test_only=False):
    if not test_only:
        raise ValueError('TEST_ONLY must be explicit')
    source = Path(path)
    raw = source.read_bytes()
    digest = sha256(raw).hexdigest()
    report = reconcile_book(source, cutoff, test_only=True)
    errors, sheets, missing = set(), {}, []
    with closing(load_workbook(BytesIO(raw), read_only=True, keep_links=False)) as book:
        for title, fields in SHEETS.items():
            name = first_sheet(book, title, errors)
            if name is None:
                missing.append(title)
                continue
            if title == 'PB Issue':
                sheets[title] = [
                    {'Field': str(values[0]), 'Value': str(values[1] or ''),
                     'location': {'sheet': name, 'row': row}}
                    for row, values in enumerate(book[name].values, 1)
                    if len(values) > 1 and values[0]
                ]
            elif title == 'Sheet Review':
                source_headers = {'Review ID', REVIEW_ID, 'Finding ID'}
                header = next((str(value) for row in book[name].values for value in row if value in source_headers), None)
                sheets[title] = table(book[name], title, (header,), errors) if header else []
                if not header:
                    errors.add('SCHEMA:Sheet Review')
            else:
                sheets[title] = table(book[name], title, fields, errors)
    control = {row.get('Field'): row.get('Value') for row in sheets.get('Project Control', [])}
    issue = {row['Field']: row['Value'] for row in sheets.get('PB Issue', [])}
    report['source_revision'] = issue.get('Revision') or control.get('Current issue') or control.get('Mode') or ''
    # Keep compound parcel identity verbatim when the source combines address and APNs.
    report['context']['apn'] = control.get('APN') or control.get('Address/APN') or ''
    report['source_rows'] = sheets
    report['unavailable_sheets'] = missing
    report['adapter_errors'] = sorted(errors)
    if report['sha256'] != digest or source.read_bytes() != raw:
        raise RuntimeError('SOURCE_CHANGED')
    return report


def iso_date(text):
    value = (text or '').removesuffix(' 00:00:00')
    try:
        return value if date.fromisoformat(value).isoformat() == value else None
    except ValueError:
        return None


def _date_issue(raw_dates, parsed_dates, cutoff):
    if any(raw and not parsed for raw, parsed in zip(raw_dates, parsed_dates)):
        return 'INVALID_DATE'
    consulted, effective, expires = parsed_dates
    if effective and expires and effective > expires:
        return 'INVALID_DATE_RANGE'
    if consulted and consulted > cutoff:
        return 'FUTURE_ACCESS'
    if effective and effective > cutoff:
        return 'NOT_YET_EFFECTIVE'
    if expires and expires < cutoff:
        return 'EXPIRED'
    return None


def project_evidence(view, uses, *, cutoff=None):
    """Project only selected rows; retain the original Evidence ID and cell address."""
    index = {}
    for row in view['source_rows'].get('Evidence Register', []):
        key = row.get('Evidence ID')
        if key:
            index.setdefault(key, []).append(row)
    context = view['context']
    bindings = {key: val for key, val in context.items() if val}
    projected, trace = {}, []
    for use in uses:
        candidates = index.get(use.evidence_id, [])
        for row in candidates:
            status = row.get('Status', '').casefold()
            finding = row.get('Parcel finding / result', '')
            raw_reference = row.get('Starter / actual URL') or row.get('File / path')
            state = 'UNKNOWN'
            if len(candidates) != 1 or status in {'conflicting', 'conflict', 'contradictorio'}:
                state = 'CONFLICTING'
            elif status == 'expired':
                state = 'EXPIRED'
            elif status == 'verified' or (use.allow_documentary_finding
                                          and status in {'received', 'no mapped constraint', 'agency confirmation'}
                                          and finding and raw_reference):
                state = 'VERIFIED'
            elif status in OPEN:
                state = 'PENDING'
            trace_row = {'field': use.field, 'evidence_id': use.evidence_id, 'location': row['location'],
                         'source_field': 'Parcel finding / result', 'revision': view['source_revision'],
                         'recorded_status': row.get('Status', ''), 'projected_state': state,
                         'observation_only': status != 'verified' and state == 'VERIFIED'}
            trace.append(trace_row)
            raw_dates = tuple(row.get(column) for column in ('Access date', 'Effective date', 'Valid until'))
            dates = tuple(iso_date(value) for value in raw_dates)
            if cutoff is not None and (issue := _date_issue(raw_dates, dates, cutoff)):
                if state == 'CONFLICTING':
                    dates = (None, None, None)
                else:
                    trace_row.update(date_issue=issue,
                                     projected_state='EXPIRED' if issue == 'EXPIRED' else 'UNKNOWN')
                    continue
            # There is no inference of exclusion from N/A or a negative map finding.
            evidence = Evidence(
                project_id=view['project'], evidence_id=use.evidence_id, category=row.get('Category', ''),
                field=use.field, value=finding or None, state=state, source='Evidence Register',
                reference=raw_reference or '', document=row.get('File / path') or '',
                consulted_on=dates[0], effective_on=dates[1], valid_until=dates[2], researcher=row.get('Owner') or '',
                source_revision=view['source_revision'], applicability=bindings,
                dependencies=('apn', 'jurisdiction', 'scope'), sufficient=bool(finding and raw_reference),
                consumers=('Clearance Agent',), update_reason='Read-only W05 projection',
            )
            projected.setdefault(use.field, []).append(evidence)
        if not candidates:
            trace.append({'field': use.field, 'evidence_id': use.evidence_id, 'location': None,
                          'source_field': None, 'revision': view['source_revision'],
                          'recorded_status': None, 'projected_state': 'UNKNOWN'})
    return projected, trace


def research_key(record):
    """Deduplicate only the whole documented identity, never just an agency."""
    if any(not record.get(key) for key in SCOPE_KEYS):
        return None
    return tuple(str(record[key]).strip().casefold() for key in SCOPE_KEYS)


def find_duplicates(records):
    groups = {}
    for record in records:
        key = research_key(record)
        if key is not None:
            groups.setdefault(key, []).append(record)
    return [values for values in groups.values() if len(values) > 1]


def existing_pending(view, field_by_evidence):
    """Reuse explicit Evidence ID links from an active Request Log row."""
    items = []
    for row in view['source_rows'].get('Request Log', []):
        if (row.get('Active Item', '').casefold() != 'yes'
                or row.get('Status', '').casefold() not in OPEN):
            continue
        for key in field_by_evidence.get(row.get('Evidence ID'), ()):
            items.append({'field': key, 'project_id': view['project'], 'context': view['context'],
                          'status': 'PENDING', 'recorded_status': row.get('Status', ''),
                          'request_id': row.get('Request ID'), 'evidence_id': row.get('Evidence ID'),
                          'location': row['location']})
    return items


def diagnose_progressively(view, uses, rules, cutoff, *, test_only=False):
    if not test_only:
        raise ValueError('TEST_ONLY must be explicit')
    projected, trace = project_evidence(view, uses)
    fields = {}
    for use in uses:
        fields.setdefault(use.evidence_id, set()).add(use.field)
    pending = existing_pending(view, fields)
    event = Event('W05-'+view['sha256'], 'PROPERTY_BRIEF_REVISED', view['project'],
                  view['source_revision'] or 'Unrecorded revision', 'Read-only private pilot',
                  view['context'], {k: tuple(v) for k, v in projected.items()})
    result = process_event(event, rules, cutoff=cutoff.isoformat(), pending_requests=pending, test_only=True)
    eligible, insufficient, conflicting = set(), set(), set()
    counts = Counter()
    for key, items in projected.items():
        action, _, ids, _, _ = decide(view['project'], view['context'], items, cutoff.isoformat())
        counts[action] += 1
        if action == REUSE:
            eligible.update(ids)
        elif action == 'RESOLVE_CONFLICT':
            conflicting.update(x.evidence_id for x in items)
        else:
            insufficient.update(x.evidence_id for x in items)
    consumed = {identifier for rule in result['results'].values() for identifier in rule['reused_evidence']}
    result['adapter_metrics'] = {
        'evidence_found': len({r.get('Evidence ID') for r in view['source_rows'].get('Evidence Register', []) if r.get('Evidence ID')}),
        'eligible': len(eligible), 'reused': len(consumed & eligible),
        'insufficient_selected_ids': len(insufficient), 'conflicting_selected_ids': len(conflicting),
        'selected_field_decisions': dict(counts),
    }
    result['source_trace'] = trace
    result['existing_pending'] = pending
    return result
