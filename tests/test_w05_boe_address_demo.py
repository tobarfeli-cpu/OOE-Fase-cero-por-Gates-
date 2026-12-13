"""Exercise LA-BOE-03 from physical synthetic workbooks through the adapter."""
from contextlib import closing
from datetime import date
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from w05_boe_address_demo import diagnose_address


CUTOFF = date(2026, 12, 13)


def write_synthetic_w05(path, *, address_evidence):
    with closing(Workbook()) as workbook:
        control = workbook.active
        control.title = 'Project Control'
        for row in [('Field', 'Value'), ('Project ID', 'SYNTHETIC-BOE-03'),
                    ('Jurisdiction', 'City of Los Angeles, CA'), ('Mode', 'TEST_ONLY')]:
            control.append(row)
        requirements = workbook.create_sheet('Design Requirements')
        requirements.append(('DR ID', 'Requirement', 'Evidence ID'))
        requirements.append(('DR-01', 'Screen synthetic address approval', 'SIM-CSW-03'))
        evidence = workbook.create_sheet('Evidence Register')
        evidence.append(('Evidence ID', 'Status', 'File / path', 'Parcel finding / result'))
        evidence.append(('SIM-CSW-03', 'Verified', 'Synthetic CSW · item 03', 'Yes'))
        evidence.append(('SIM-SCOPE', 'Verified', 'Synthetic scope · no additional units', 'No'))
        if address_evidence:
            evidence.append(('SIM-ADDRESS', 'Verified', 'Synthetic address record · new address', 'Yes'))
        workbook.save(path)


class AddressDemoTests(unittest.TestCase):
    def check_workbook(self, address_evidence):
        with TemporaryDirectory() as root:
            path = Path(root) / 'synthetic.xlsx'
            write_synthetic_w05(path, address_evidence=address_evidence)
            before = sha256(path.read_bytes()).hexdigest()
            report = diagnose_address(path, CUTOFF, test_only=True)
            self.assertEqual(report['w05_sha256'], before)
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), before)
            self.assertEqual(report['mode'], 'TEST_ONLY')
            self.assertEqual(report['publication'], 'BLOCKED')
            self.assertIsNone(report['municipal_disposition'])
            self.assertEqual(report['source']['id'], 'LA-BOE-03')
            self.assertTrue(report['source']['url'].endswith('/03-address'))
            self.assertTrue(report['facts']['csw_item_present'])
            self.assertFalse(report['facts']['residential_addition_or_alteration_with_extra_units'])
            return report

    def test_explicit_new_address_is_candidate_with_trace(self):
        report = self.check_workbook(True)
        self.assertEqual(report['result'], 'POTENTIAL_REVIEW')
        self.assertEqual(report['missing_facts'], [])
        self.assertTrue(report['facts']['new_or_unrecognized_address'])
        self.assertEqual(report['evidence_trace'][-1]['location'], {'sheet': 'Evidence Register', 'row': 4})

    def test_missing_address_is_insufficient_with_missing_fact(self):
        report = self.check_workbook(False)
        self.assertEqual(report['result'], 'INSUFFICIENT_INFORMATION')
        self.assertEqual(report['missing_facts'], ['new_or_unrecognized_address'])
        self.assertIsNone(report['evidence_trace'][-1]['location'])

    def test_requires_explicit_test_only(self):
        with self.assertRaisesRegex(ValueError, 'TEST_ONLY'):
            diagnose_address('unused.xlsx', CUTOFF)
