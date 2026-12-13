"""Read explicit QA and coordination links from a synthetic W05."""
import argparse
from collections import Counter
from datetime import date
import json
import re

from w05_boe_address_demo import PROCEDURE_EVIDENCE, diagnose_procedure
from w05_progressive_adapter import read_property_brief
from w05_reconciliation import REVIEW_ID


def _links(rows, clearance_id, revision, *, identifiers, status_column, review=False):
    linked = []
    entries = [(row, next((row[key] for key in identifiers if row.get(key)), '')) for row in rows]
    counts = Counter(identifier for _, identifier in entries)
    for row, identifier in entries:
        if row.get('Clearance ID') != clearance_id:
            continue
        linked_revision = row.get('Clearance revision', '')
        scope = row.get('QA scope', '') if review else None
        status = row.get(status_column, '')
        rechecked_issue = row.get('Rechecked issue', '') if review else ''
        if not identifier or counts[identifier] > 1:
            raise ValueError('Ambiguous linked QA or request identifier')
        if not linked_revision or (review and scope not in {'QA1', 'QA2'}):
            alignment = 'INCOMPLETE_LINK'
        elif linked_revision != revision:
            alignment = 'OTHER_REVISION'
        elif rechecked_issue and rechecked_issue != linked_revision:
            alignment = 'REVISION_CONFLICT'
        elif (review and status.casefold() == 'verified' and not all((
                rechecked_issue, row.get('Reviewer / date'), row.get('Closure evidence')))):
            alignment = 'MISSING_VERIFICATION_EVIDENCE'
        else:
            alignment = 'CURRENT'
        linked.append({
            'record_id': identifier, 'location': row['location'],
            'clearance_revision': linked_revision, 'qa_scope': scope, 'alignment': alignment,
            'recorded_status': status, 'reviewer': row.get('Reviewer / date', ''),
            'rechecked_issue': rechecked_issue,
        })
    return linked


def review_links(path, cutoff, clearance_id, *, test_only=False):
    if test_only is not True:
        raise ValueError('TEST_ONLY must be explicit')
    procedure_id, separator, instance = clearance_id.partition(':')
    if not separator or procedure_id not in PROCEDURE_EVIDENCE or not re.fullmatch(r'SIM-[A-Z0-9-]+', instance):
        raise ValueError('Expected a mapped procedure with a synthetic clearance instance')
    report = diagnose_procedure(path, cutoff, procedure_id, test_only=True)
    view = read_property_brief(path, cutoff, test_only=True)
    if view['sha256'] != report['w05_sha256']:
        raise RuntimeError('SOURCE_CHANGED')

    sources = view['source_rows']
    issue = {row['Field']: row['Value'] for row in sources.get('PB Issue', [])}
    control = {row['Field']: row['Value'] for row in sources.get('Project Control', [])}
    revision = issue.get('Revision') or control.get('Current issue')
    if not revision or revision.startswith('='):
        raise ValueError('An explicit W05 issue or revision is required')
    reviews = _links(sources.get('Sheet Review', []), clearance_id, revision,
                     identifiers=(REVIEW_ID, 'Review ID', 'Finding ID'), status_column='Task status', review=True)
    requests = _links(sources.get('Request Log', []), clearance_id, revision,
                      identifiers=('Request ID',), status_column='Status')
    return {
        'mode': report['mode'], 'publication': report['publication'],
        'project': report['project'], 'w05_sha256': report['w05_sha256'],
        'clearance_id': clearance_id, 'revision': revision, 'diagnosis': report,
        'qa_reviews': reviews, 'coordination_requests': requests,
        'municipal_disposition': report['municipal_disposition'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook')
    parser.add_argument('clearance_id')
    parser.add_argument('--cutoff', required=True, type=date.fromisoformat)
    parser.add_argument('--test-only', action='store_true', required=True)
    args = parser.parse_args()
    report = review_links(args.workbook, args.cutoff, args.clearance_id, test_only=args.test_only)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
