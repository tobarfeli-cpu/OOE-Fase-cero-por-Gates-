"""Exercise LA-BOE-04 using physical synthetic W05 workbooks."""
from contextlib import closing
from datetime import date
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from w05_boe_address_demo import diagnose_street_drainage


CUTOFF = date(2026, 12, 13)
DRAINAGE = 'proposed_roof_or_site_drainage_to_street'


def write_street_drainage_w05(path, finding, *, dates=None):
    dates = dates or {}
    with closing(Workbook()) as workbook:
        control = workbook.active
        control.title = 'Project Control'
        control.append(('Field', 'Value'))
        control.append(('Project ID', 'SYNTHETIC-BOE-04'))
        control.append(('Jurisdiction', 'City of Los Angeles, CA'))
        control.append(('Mode', 'TEST_ONLY'))
        requirements = workbook.create_sheet('Design Requirements')
        requirements.append(('DR ID', 'Requirement', 'Evidence ID'))
        requirements.append(('DR-01', 'Screen synthetic drainage to street', 'SIM-CSW-04'))
        evidence = workbook.create_sheet('Evidence Register')
        evidence.append(('Evidence ID', 'Status', 'File / path', 'Parcel finding / result', *dates))
        evidence.append(('SIM-CSW-04', 'Verified', 'Synthetic CSW · item 04', 'Yes'))
        if finding is not None:
            evidence.append(('SIM-STREET-DRAINAGE', 'Verified', 'Synthetic roof drainage plan', finding, *dates.values()))
        workbook.save(path)


class StreetDrainageDemoTests(unittest.TestCase):
    def check_workbook(self, finding, *, dates=None):
        with TemporaryDirectory() as root:
            path = Path(root) / 'synthetic.xlsx'
            write_street_drainage_w05(path, finding, dates=dates)
            original = sha256(path.read_bytes()).hexdigest()
            report = diagnose_street_drainage(path, CUTOFF, test_only=True)
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), original)
            self.assertEqual(report['w05_sha256'], original)
            self.assertEqual(report['mode'], 'TEST_ONLY')
            self.assertEqual(report['publication'], 'BLOCKED')
            self.assertIsNone(report['municipal_disposition'])
            self.assertEqual(report['source']['id'], 'LA-BOE-04')
            self.assertTrue(report['source']['url'].endswith('/04-roofwaste'))
            self.assertEqual(report['evidence_trace'][0]['location'], {'sheet': 'Evidence Register', 'row': 2})
            return report

    def test_documented_street_discharge_is_candidate(self):
        report = self.check_workbook('Yes')
        self.assertEqual(report['result'], 'POTENTIAL_REVIEW')
        self.assertIs(report['facts'][DRAINAGE], True)
        self.assertEqual(report['missing_facts'], [])
        self.assertEqual(report['evidence_trace'][1]['location'], {'sheet': 'Evidence Register', 'row': 3})

    def test_missing_discharge_is_insufficient(self):
        report = self.check_workbook(None)
        self.assertEqual(report['result'], 'INSUFFICIENT_INFORMATION')
        self.assertEqual(report['missing_facts'], [DRAINAGE])
        self.assertIsNone(report['evidence_trace'][1]['location'])

    def test_explicit_no_is_excluded(self):
        report = self.check_workbook('No')
        self.assertEqual(report['result'], 'EXCLUDED_IN_SIMULATION')
        self.assertIs(report['facts'][DRAINAGE], False)
        self.assertEqual(report['missing_facts'], [])

    def test_ineligible_dates_do_not_supply_drainage_fact(self):
        for dates, reason in (
            ({'Valid until': '2026-12-12'}, 'EXPIRED'),
            ({'Effective date': '2026-12-14'}, 'NOT_YET_EFFECTIVE'),
            ({'Access date': '2026-12-14'}, 'FUTURE_ACCESS'),
            ({'Valid until': '2026-99-99'}, 'INVALID_DATE'),
            ({'Effective date': '2026-12-12', 'Valid until': '2026-12-11'}, 'INVALID_DATE_RANGE'),
        ):
            with self.subTest(dates=dates):
                report = self.check_workbook('Yes', dates=dates)
                self.assertEqual(report['result'], 'INSUFFICIENT_INFORMATION')
                self.assertEqual(report['missing_facts'], [DRAINAGE])
                trace = report['evidence_trace'][1]
                self.assertEqual(trace['location'], {'sheet': 'Evidence Register', 'row': 3})
                self.assertEqual(trace['date_issue'], reason)

    def test_evidence_is_eligible_on_exact_expiration_date(self):
        today = CUTOFF.isoformat()
        report = self.check_workbook('Yes', dates={
            'Access date': today, 'Effective date': today, 'Valid until': today,
        })
        self.assertEqual(report['result'], 'POTENTIAL_REVIEW')
