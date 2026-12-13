"""Check what existing W05 registers can express in a synthetic QA review."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from openpyxl import load_workbook

from test_w05_boe_street_drainage_demo import CUTOFF, DRAINAGE, write_street_drainage_w05
from w05_boe_address_demo import diagnose_street_drainage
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
