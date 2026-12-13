"""Compare synthetic BOE diagnoses with a response fixture in TEST_ONLY."""
import argparse
from copy import deepcopy
from datetime import date
import json
from pathlib import Path

from w05_boe_address_demo import PROCEDURE_EVIDENCE, diagnose_procedure
from w05_boe_reconciliation_dashboard import render_dashboard
from w05_boe_qa_links import review_links


DEFAULT_PROCEDURES = ('LA-BOE-03', 'LA-BOE-04')
DISPOSITIONS = {'required', 'not_required', 'modified', 'clarification'}


def _snapshot(path, cutoff, revision, procedure_ids):
    reports = [diagnose_procedure(path, cutoff, identifier, test_only=True) for identifier in procedure_ids]
    metadata = ('project', 'jurisdiction', 'w05_sha256')
    snapshot = {key: reports[0][key] for key in metadata}
    if any(report[key] != snapshot[key] for report in reports for key in metadata):
        raise RuntimeError('W05 changed during evaluation')
    snapshot.update(revision=revision, results={r['procedure_id']: r for r in reports})
    return snapshot


def reconcile_revisions(before_path, after_path, cutoff, response, *, procedure_ids=DEFAULT_PROCEDURES,
                        test_only=False):
    if test_only is not True or response.get('kind') != 'SYNTHETIC_AUTHORITY_RESPONSE':
        raise ValueError('An explicit TEST_ONLY synthetic response is required')
    if (not procedure_ids or len(set(procedure_ids)) != len(procedure_ids)
            or any(identifier not in PROCEDURE_EVIDENCE for identifier in procedure_ids)):
        raise ValueError('Select one or more distinct synthetic W05 procedures')
    before = _snapshot(before_path, cutoff, 'before', procedure_ids)
    after = _snapshot(after_path, cutoff, 'after', procedure_ids)
    context_keys = ('project', 'jurisdiction')
    if any(before[key] != after[key] for key in context_keys):
        raise ValueError('Revisions must share the project and jurisdiction')
    if before['w05_sha256'] == after['w05_sha256']:
        raise ValueError('Two distinct W05 revisions are required')
    if any(response.get(key) != after[key] for key in (*context_keys, 'revision', 'w05_sha256')):
        raise ValueError('Response fixture must identify the current W05 revision')
    if not response.get('response_id') or not response.get('agency'):
        raise ValueError('Response fixture requires an identifier and an agency')
    if date.fromisoformat(response['received_on']) > cutoff:
        raise ValueError('Response fixture cannot be dated after the cutoff')

    items = {}
    for item in response['items']:
        identifier = item['procedure_id']
        if (not identifier or identifier in items or item['disposition'] not in DISPOSITIONS
                or not item.get('evidence_ref') or not item.get('reason')):
            raise ValueError('Each response item requires a unique ID, disposition, evidence and reason')
        items[identifier] = deepcopy(item)

    differences = []
    for identifier in sorted(after['results'].keys() | items.keys()):
        previous = before['results'].get(identifier, {}).get('result')
        current = after['results'].get(identifier, {}).get('result')
        item = items.get(identifier)
        disposition = item['disposition'] if item else None
        if disposition == 'required' and current == 'EXCLUDED_IN_SIMULATION':
            classification = 'CONFLICT_REQUIRES_QA'
        elif disposition == 'required' and current == 'POTENTIAL_REVIEW':
            classification = 'EXPECTED_CONFIRMED_IN_FIXTURE'
        elif disposition == 'required' and current is None:
            classification = 'NEW_IN_FIXTURE'
        elif disposition == 'not_required':
            classification = 'NOT_REQUIRED_IN_FIXTURE'
        elif disposition == 'modified':
            classification = 'MODIFIED_IN_FIXTURE'
        else:
            classification = 'CLARIFICATION_REQUIRED'
        differences.append({
            'procedure_id': identifier,
            'previous_applicability': previous,
            'current_applicability': current,
            'applicability_changed': previous != current,
            'comparison': classification,
            'fixture_item': item,
            'qa_review_required': True,
            'municipal_disposition': None,
        })

    return {'mode': 'TEST_ONLY', 'publication': 'BLOCKED', 'municipal_disposition': None,
            'history': [before, after], 'fixture': deepcopy(response), 'differences': differences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_workbook')
    parser.add_argument('after_workbook')
    parser.add_argument('response_fixture', type=Path)
    parser.add_argument('--cutoff', type=date.fromisoformat, required=True)
    parser.add_argument('--test-only', action='store_true', required=True)
    parser.add_argument('--format', choices=('json', 'html'), default='json')
    parser.add_argument('--procedure', action='append', choices=PROCEDURE_EVIDENCE,
                        help='Select a procedure; repeat to evaluate several')
    parser.add_argument('--clearance-id', action='append', default=[],
                        help='Add explicit QA links for a synthetic clearance instance to HTML')
    args = parser.parse_args()
    if args.clearance_id and args.format != 'html':
        parser.error('--clearance-id requires --format html')
    response = json.loads(args.response_fixture.read_text(encoding='utf-8'))
    report = reconcile_revisions(args.before_workbook, args.after_workbook, args.cutoff, response,
                                 procedure_ids=args.procedure or DEFAULT_PROCEDURES, test_only=args.test_only)
    if args.format == 'html':
        links = [review_links(args.after_workbook, args.cutoff, identifier, test_only=True)
                 for identifier in args.clearance_id]
        print(render_dashboard(report, qa_links=links))
    else:
        print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
