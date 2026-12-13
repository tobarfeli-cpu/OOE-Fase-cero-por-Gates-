"""Reevaluate a synthetic W05 revision and compare a response fixture."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from openpyxl import load_workbook

from test_w05_boe_street_drainage_demo import CUTOFF, write_street_drainage_w05
from w05_boe_reconciliation_demo import reconcile_revisions
from w05_boe_reconciliation_dashboard import render_dashboard
from w05_boe_address_demo import PROCEDURE_EVIDENCE


def write_revisions(before, after):
    for path, finding in ((before, 'Yes'), (after, 'No')):
        write_street_drainage_w05(path, finding)
        book = load_workbook(path)
        try:
            evidence = book['Evidence Register']
            evidence.append(('SIM-CSW-03', 'Verified', 'Synthetic CSW · item 03', 'Yes'))
            evidence.append(('SIM-ADDRESS', 'Verified', 'Synthetic new address', 'Yes'))
            book.save(path)
        finally:
            book.close()


def response_fixture(after):
    return {
        'kind': 'SYNTHETIC_AUTHORITY_RESPONSE',
        'project': 'SYNTHETIC-BOE-04',
        'jurisdiction': 'City of Los Angeles, CA',
        'revision': 'after',
        'w05_sha256': sha256(after.read_bytes()).hexdigest(),
        'response_id': 'SIM-RESPONSE-01',
        'agency': 'SIM Bureau of Engineering',
        'received_on': CUTOFF.isoformat(),
        'items': [
            {'procedure_id': 'LA-BOE-03', 'disposition': 'required',
             'evidence_ref': 'SIM-RESPONSE-01#1', 'reason': 'Fixture: address review remains in scope'},
            {'procedure_id': 'LA-BOE-04', 'disposition': 'not_required',
             'evidence_ref': 'SIM-RESPONSE-01#2', 'reason': 'Fixture: revised drainage omits street discharge'},
            {'procedure_id': 'LA-BOE-17', 'disposition': 'required',
             'evidence_ref': 'SIM-RESPONSE-01#3', 'reason': 'Fixture: authority list adds a candidate'},
        ],
    }


class ReconciliationDemoTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.before = Path(work.name) / 'before.xlsx'
        self.after = Path(work.name) / 'after.xlsx'
        write_revisions(self.before, self.after)
        self.response = response_fixture(self.after)

    def reconcile(self, response):
        return reconcile_revisions(self.before, self.after, CUTOFF, response, test_only=True)

    def test_scope_change_preserves_history_and_compares_fixture(self):
        initial = [p.read_bytes() for p in (self.before, self.after)]
        original = deepcopy(self.response)
        report = self.reconcile(self.response)
        self.assertEqual(report, self.reconcile(self.response))
        self.assertEqual(self.response, original)
        self.assertEqual([p.read_bytes() for p in (self.before, self.after)], initial)
        before, after = report['history']
        self.assertNotEqual(before['w05_sha256'], after['w05_sha256'])
        self.assertEqual(before['results']['LA-BOE-04']['result'], 'POTENTIAL_REVIEW')
        self.assertEqual(after['results']['LA-BOE-04']['result'], 'EXCLUDED_IN_SIMULATION')
        self.assertEqual(after['results']['LA-BOE-04']['evidence_trace'][1]['location']['row'], 3)
        rows = {row['procedure_id']: row for row in report['differences']}
        self.assertEqual(rows['LA-BOE-03']['comparison'], 'EXPECTED_CONFIRMED_IN_FIXTURE')
        self.assertFalse(rows['LA-BOE-03']['applicability_changed'])
        self.assertEqual(rows['LA-BOE-04']['comparison'], 'NOT_REQUIRED_IN_FIXTURE')
        self.assertTrue(rows['LA-BOE-04']['applicability_changed'])
        self.assertEqual(rows['LA-BOE-17']['comparison'], 'NEW_IN_FIXTURE')
        self.assertEqual(rows['LA-BOE-17']['fixture_item']['evidence_ref'], 'SIM-RESPONSE-01#3')
        self.assertTrue(all(row['qa_review_required'] and row['municipal_disposition'] is None
                            for row in rows.values()))
        self.assertEqual(report['publication'], 'BLOCKED')
        self.assertEqual(report['mode'], 'TEST_ONLY')
        self.assertIsNone(report['municipal_disposition'])

    def test_omitted_and_modified_items_do_not_imply_approval(self):
        response = deepcopy(self.response)
        response['items'] = [dict(response['items'][1], disposition='modified')]
        rows = self.reconcile(response)['differences']
        self.assertEqual([r['comparison'] for r in rows],
                         ['CLARIFICATION_REQUIRED', 'MODIFIED_IN_FIXTURE'])
        self.assertTrue(all(r['municipal_disposition'] is None for r in rows))

    def test_fixture_requirement_that_disagrees_with_exclusion_requires_qa(self):
        response = deepcopy(self.response)
        response['items'][1]['disposition'] = 'required'
        row = self.reconcile(response)['differences'][1]
        self.assertEqual(row['comparison'], 'CONFLICT_REQUIRES_QA')
        self.assertTrue(row['qa_review_required'])
        self.assertIsNone(row['municipal_disposition'])

    def test_rejects_stale_unscoped_or_non_synthetic_response(self):
        for key, value in (
            ('project', 'Other project'), ('jurisdiction', 'Other jurisdiction'),
            ('revision', 'before'), ('w05_sha256', 'wrong hash'),
            ('kind', 'AUTHORITY_RESPONSE'), ('received_on', '2026-12-14'),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.reconcile(dict(self.response, **{key: value}))

    def test_rejects_duplicate_or_unsupported_fixture_items(self):
        for items in (
            self.response['items'] * 2,
            [dict(self.response['items'][0], disposition='approved')],
            [dict(self.response['items'][0], evidence_ref='')],
        ):
            with self.subTest(items=items), self.assertRaises(ValueError):
                self.reconcile(dict(self.response, items=items))

    def test_selected_procedures_distinguish_unresolved_from_new(self):
        report = reconcile_revisions(self.before, self.after, CUTOFF, self.response,
                                     procedure_ids=tuple(PROCEDURE_EVIDENCE), test_only=True)
        rows = {row['procedure_id']: row for row in report['differences']}
        self.assertEqual(set(rows), set(PROCEDURE_EVIDENCE))
        self.assertEqual(rows['LA-BOE-17']['current_applicability'], 'INSUFFICIENT_INFORMATION')
        self.assertEqual(rows['LA-BOE-17']['comparison'], 'CLARIFICATION_REQUIRED')
        self.assertEqual(rows['LA-BOE-04']['comparison'], 'NOT_REQUIRED_IN_FIXTURE')
        self.assertEqual(render_dashboard(report).count('data-item='), 5)

    def test_rejects_invalid_procedure_selection(self):
        for selection in ((), ('LA-BOE-03', 'LA-BOE-03'), ('LA-BOE-05',)):
            with self.subTest(selection=selection), self.assertRaisesRegex(ValueError, 'distinct'):
                reconcile_revisions(self.before, self.after, CUTOFF, self.response,
                                    procedure_ids=selection, test_only=True)

    def test_dashboard_preserves_trace_and_escapes_fixture_text(self):
        self.response['items'][2]['reason'] = '<img src=x onerror=alert(1)>'
        markup = render_dashboard(self.reconcile(self.response))
        self.assertEqual(markup.count('data-item='), 3)
        self.assertIn('Evidence Register, fila 3', markup)
        self.assertIn('SIM-RESPONSE-01#3', markup)
        self.assertIn('Fuente BOE · LA-BOE-04', markup)
        self.assertIn('Sin evaluación en esta revisión.', markup)
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;', markup)
        self.assertNotIn('<img src=x onerror=alert(1)>', markup)
        self.assertIn('Publicación bloqueada', markup)

    def test_dashboard_rejects_unblocked_report_and_unsafe_source(self):
        report = self.reconcile(self.response)
        with self.assertRaisesRegex(ValueError, 'blocked synthetic'):
            render_dashboard(dict(report, publication='ENABLED'))
        report['history'][0]['results']['LA-BOE-03']['source']['url'] = 'javascript:alert(1)'
        with self.assertRaisesRegex(ValueError, 'HTTPS'):
            render_dashboard(report)
