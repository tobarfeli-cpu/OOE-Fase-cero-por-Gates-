"""Check what existing W05 registers can express in a synthetic QA review."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from openpyxl import load_workbook

from test_w05_boe_street_drainage_demo import CUTOFF, DRAINAGE, write_street_drainage_w05
from test_w05_boe_reconciliation_demo import response_fixture
from w05_boe_address_demo import diagnose_street_drainage
from w05_boe_qa_links import review_links
from w05_boe_reconciliation_demo import reconcile_revisions
from w05_boe_reconciliation_dashboard import render_dashboard
from w05_progressive_adapter import existing_pending, read_property_brief
from w05_reconciliation import REVIEW_ID, REVIEW_REFS


EVIDENCE_ID = 'SIM-STREET-DRAINAGE'


def write_qa_trial(path):
    write_street_drainage_w05(path, 'Yes')
    book = load_workbook(path)
    try:
        book['Project Control'].append(('Current issue', 'SIM-REV01'))
        dr = book['Design Requirements']
        for column, label, value in (
            ('D', 'Design instruction', 'Indicate the proposed roof discharge on the site plan'),
            ('E', 'Drawing / issue', 'SIM-A01 / SIM-REV01'),
            ('F', 'Verification', 'Match direction and destination to the site plan'),
            ('G', 'QA status', 'Verified for this design review'),
        ):
            dr[column + '1'] = label
            dr[column + '2'] = value
        dr['C2'] = 'Sheet Review / F01'
        review = book.create_sheet('Sheet Review')
        review.append((REVIEW_ID, 'Sheet / issue', REVIEW_REFS, 'Finding', 'Task status',
                       'Rechecked issue', 'Reviewer / date', 'Closure evidence'))
        review.append(('F01', 'SIM-A01 / SIM-REV01', f'DR-01; {EVIDENCE_ID}',
                       'Proposed outlet location matches the synthetic plan', 'Verified', 'SIM-REV01',
                       'Synthetic architecture reviewer / 2026-12-13', 'Synthetic marked site plan'))
        requests = book.create_sheet('Request Log')
        requests.append(('Request ID', 'Evidence ID', 'Item / reason', 'Status', 'Active Item',
                         'Blocking Decision', 'Request Owner', 'Closure Reference'))
        requests.append(('SIM-QA2-01', EVIDENCE_ID, 'Confirm public right-of-way dependency',
                         'Agency confirmation', 'Yes', 'Street discharge coordination',
                         'Synthetic coordination reviewer', None))
        gates = book.create_sheet('Gate Control')
        gates.append(('Gate', 'Criteria status', 'Decision', 'Municipal disposition'))
        gates.append(('G1', 'Pending', None, None))
        book.save(path)
    finally:
        book.close()


class ExistingQaRegistersTests(unittest.TestCase):
    def test_architecture_coordination_and_authority_stay_separate(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'synthetic-qa.xlsx'
            write_qa_trial(path)
            digest = sha256(path.read_bytes()).hexdigest()
            view = read_property_brief(path, CUTOFF, test_only=True)
            report = diagnose_street_drainage(path, CUTOFF, test_only=True)
            self.assertEqual(view['errors'] + view['adapter_errors'] + view['reconciliation_errors'], [])
            self.assertEqual(view['sha256'], report['w05_sha256'])
            self.assertEqual(view['source_revision'], 'SIM-REV01')
            self.assertEqual(report['evidence_trace'][1]['revision'], 'SIM-REV01')
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), digest)
            self.assertEqual(report['result'], 'POTENTIAL_REVIEW')
            self.assertEqual(report['publication'], 'BLOCKED')
            self.assertIsNone(report['municipal_disposition'])
            review, = view['source_rows']['Sheet Review']
            requirement, = view['source_rows']['Design Requirements']
            pending, = existing_pending(view, {EVIDENCE_ID: (DRAINAGE,)})
            gate, = view['source_rows']['Gate Control']
            self.assertEqual(review[REVIEW_ID], 'F01')
            self.assertEqual(review['Task status'], 'Verified')
            self.assertEqual(review['Rechecked issue'], 'SIM-REV01')
            self.assertEqual(requirement['QA status'], 'Verified for this design review')
            self.assertIn('F01', requirement['Evidence ID'])
            self.assertEqual(pending['request_id'], 'SIM-QA2-01')
            self.assertEqual(pending['status'], 'PENDING')
            self.assertEqual(pending['recorded_status'], 'Agency confirmation')
            self.assertEqual(gate['Criteria status'], 'Pending')
            self.assertEqual(gate['Decision'], '')
            self.assertEqual(gate['Municipal disposition'], '')
            self.assertNotIn('Clearance Log', view['sheets'])


CLEARANCE_ID = 'LA-BOE-04:SIM-01'


def write_linked_qa_trial(path):
    write_qa_trial(path)
    book = load_workbook(path)
    try:
        review = book['Sheet Review']
        review['I1'], review['J1'], review['K1'] = 'Clearance ID', 'Clearance revision', 'QA scope'
        review['I2'], review['J2'], review['K2'] = CLEARANCE_ID, 'SIM-REV01', 'QA1'
        review.append(('F02', None, EVIDENCE_ID, 'Coordination still open', 'Pending', None, None, None,
                       CLEARANCE_ID, 'SIM-REV01', 'QA2'))
        review.append(('F03', None, EVIDENCE_ID, 'Previous review', 'Verified', None, None, None,
                       CLEARANCE_ID, 'SIM-REV00', 'QA2'))
        review.append(('F04', None, EVIDENCE_ID, 'Other clearance instance', 'Verified', None, None, None,
                       'LA-BOE-04:SIM-02', 'SIM-REV01', 'QA1'))
        review.append(('F05', None, EVIDENCE_ID, 'Unscoped evidence', 'Verified'))
        review.append(('F06', None, EVIDENCE_ID, 'Missing revision', 'Verified', None, None, None,
                       CLEARANCE_ID, None, 'QA1'))
        requests = book['Request Log']
        requests['I1'], requests['J1'] = 'Clearance ID', 'Clearance revision'
        requests['I2'], requests['J2'] = CLEARANCE_ID, 'SIM-REV01'
        requests.append(('SIM-QA2-02', EVIDENCE_ID, None, 'Agency confirmation'))
        book.save(path)
    finally:
        book.close()


class QaClearanceLinkTests(unittest.TestCase):
    def test_only_explicit_instance_and_revision_links_are_current(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'linked-qa.xlsx'
            write_linked_qa_trial(path)
            before = sha256(path.read_bytes()).hexdigest()
            result = review_links(path, CUTOFF, CLEARANCE_ID, test_only=True)
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), before)
            self.assertEqual(result['w05_sha256'], before)
            self.assertEqual(result['revision'], 'SIM-REV01')
            self.assertEqual(result['diagnosis']['result'], 'POTENTIAL_REVIEW')
            reviews = {r['record_id']: r for r in result['qa_reviews']}
            self.assertEqual(set(reviews), {'F01', 'F02', 'F03', 'F06'})
            self.assertEqual((reviews['F01']['qa_scope'], reviews['F01']['alignment'],
                              reviews['F01']['recorded_status']), ('QA1', 'CURRENT', 'Verified'))
            self.assertEqual((reviews['F02']['qa_scope'], reviews['F02']['alignment'],
                              reviews['F02']['recorded_status']), ('QA2', 'CURRENT', 'Pending'))
            self.assertEqual(reviews['F03']['alignment'], 'OTHER_REVISION')
            self.assertEqual(reviews['F06']['alignment'], 'INCOMPLETE_LINK')
            request, = result['coordination_requests']
            self.assertEqual(request['record_id'], 'SIM-QA2-01')
            self.assertEqual(request['alignment'], 'CURRENT')
            self.assertIsNone(request['qa_scope'])
            self.assertIsNone(result['municipal_disposition'])
            self.assertEqual(result['publication'], 'BLOCKED')

    def test_rejects_ambiguous_ids_and_missing_revision(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'linked-qa.xlsx'
            for case in ('duplicate', 'missing revision'):
                with self.subTest(case=case):
                    write_linked_qa_trial(path)
                    book = load_workbook(path)
                    try:
                        if case == 'duplicate':
                            book['Sheet Review']['A3'] = 'F01'
                        else:
                            book['Project Control']['B5'] = None
                        book.save(path)
                    finally:
                        book.close()
                    with self.assertRaises(ValueError):
                        review_links(path, CUTOFF, CLEARANCE_ID, test_only=True)

    def test_dashboard_displays_only_qa_links_from_current_snapshot(self):
        with TemporaryDirectory() as directory:
            before = Path(directory) / 'before.xlsx'
            after = Path(directory) / 'after.xlsx'
            write_street_drainage_w05(before, 'No')
            write_linked_qa_trial(after)
            response = response_fixture(after)
            report = reconcile_revisions(before, after, CUTOFF, response, test_only=True)
            link = review_links(after, CUTOFF, CLEARANCE_ID, test_only=True)
            html = render_dashboard(report, qa_links=[link])
            for label in ('QA1 · F01 · Vigente', 'QA2 · F02 · Vigente', 'QA2 · F03 · Otra revisión',
                          'QA1 · F06 · Vínculo incompleto', 'Solicitud · SIM-QA2-01 · Vigente'):
                self.assertIn(label, html)
            self.assertNotIn('F04', html)
            self.assertNotIn('F05', html)
            self.assertNotIn('SIM-QA2-02', html)
            self.assertNotIn('QA1 · F01', render_dashboard(report))
            for links in ([dict(link, w05_sha256='stale')], [dict(link, municipal_disposition='approved')],
                          [link, link]):
                with self.subTest(links=len(links)), self.assertRaisesRegex(ValueError, 'current W05'):
                    render_dashboard(report, qa_links=links)

    def test_review_with_stale_recheck_or_missing_signoff_requires_attention(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'linked-qa.xlsx'
            write_linked_qa_trial(path)
            book = load_workbook(path)
            try:
                review = book['Sheet Review']
                review['F2'] = 'SIM-REV00'
                review['E3'] = 'Verified'
                review['F3'] = 'SIM-REV01'
                book.save(path)
            finally:
                book.close()
            result = review_links(path, CUTOFF, CLEARANCE_ID, test_only=True)
            rows = {row['record_id']: row for row in result['qa_reviews']}
            self.assertEqual(rows['F01']['alignment'], 'REVISION_CONFLICT')
            self.assertEqual(rows['F01']['rechecked_issue'], 'SIM-REV00')
            self.assertEqual(rows['F02']['alignment'], 'MISSING_VERIFICATION_EVIDENCE')
            self.assertEqual(rows['F02']['recorded_status'], 'Verified')
            self.assertIsNone(result['municipal_disposition'])

    def test_duplicate_identifier_across_clearance_instances_is_ambiguous(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'linked-qa.xlsx'
            write_linked_qa_trial(path)
            book = load_workbook(path)
            try:
                book['Sheet Review']['A5'] = 'F01'
                book.save(path)
            finally:
                book.close()
            with self.assertRaisesRegex(ValueError, 'Ambiguous linked'):
                review_links(path, CUTOFF, CLEARANCE_ID, test_only=True)
