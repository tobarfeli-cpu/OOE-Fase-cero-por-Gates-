"""Physical synthetic W05 coverage for bicycles, storm drains and watercourses."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from openpyxl import load_workbook

from test_w05_boe_street_drainage_demo import CUTOFF, write_street_drainage_w05
from w05_boe_address_demo import diagnose_procedure


CASES = (
    ('LA-BOE-11', 'bicycle_parking_in_public_row', 'SIM-BICYCLE-ROW'),
    ('LA-BOE-13', 'proposed_drainage_to_storm_drain_easement', 'SIM-STORM-DRAIN-EASEMENT'),
    ('LA-BOE-17', 'actual_or_possible_watercourse_encroachment', 'SIM-WATERCOURSE'),
)


def write_case(path, procedure_id, evidence_id, finding, *, csw=True):
    write_street_drainage_w05(path, None)
    book = load_workbook(path)
    try:
        number = procedure_id[-2:]
        book['Project Control']['B2'] = f'SYNTHETIC-BOE-{number}'
        requirements = book['Design Requirements']
        requirements['B2'] = f'Synthetic screening for {procedure_id}'
        requirements['C2'] = f'SIM-CSW-{number}' if csw else None
        evidence = book['Evidence Register']
        evidence.delete_rows(2)
        if csw:
            evidence.append((f'SIM-CSW-{number}', 'Verified', f'Synthetic CSW · item {number}', 'Yes'))
        if finding is not None:
            evidence.append((evidence_id, 'Verified', 'Synthetic plan review', finding))
        book.save(path)
    finally:
        book.close()


class AdditionalProcedureTests(unittest.TestCase):
    def test_additional_rules_keep_evidence_and_distinguish_unknown_from_no(self):
        with TemporaryDirectory() as root:
            for procedure_id, field, evidence_id in CASES:
                for finding, expected in (
                    ('Yes', 'POTENTIAL_REVIEW'),
                    ('No', 'EXCLUDED_IN_SIMULATION'),
                    (None, 'INSUFFICIENT_INFORMATION'),
                ):
                    with self.subTest(procedure=procedure_id, finding=finding):
                        path = Path(root) / 'synthetic.xlsx'
                        write_case(path, procedure_id, evidence_id, finding)
                        before = sha256(path.read_bytes()).hexdigest()
                        report = diagnose_procedure(path, CUTOFF, procedure_id, test_only=True)
                        self.assertEqual(report['result'], expected)
                        self.assertEqual(report['publication'], 'BLOCKED')
                        self.assertEqual(report['mode'], 'TEST_ONLY')
                        self.assertIsNone(report['municipal_disposition'])
                        self.assertEqual(report['source']['id'], procedure_id)
                        self.assertEqual(report['w05_sha256'], before)
                        self.assertEqual(sha256(path.read_bytes()).hexdigest(), before)
                        self.assertEqual(report['missing_facts'], [field] if finding is None else [])
                        expected_location = None if finding is None else {'sheet': 'Evidence Register', 'row': 3}
                        self.assertEqual(report['evidence_trace'][1]['location'], expected_location)

    def test_positive_plan_finding_preserves_unknown_csw_status(self):
        with TemporaryDirectory() as root:
            path = Path(root) / 'synthetic.xlsx'
            for procedure_id, _, evidence_id in CASES:
                with self.subTest(procedure=procedure_id):
                    write_case(path, procedure_id, evidence_id, 'Yes', csw=False)
                    report = diagnose_procedure(path, CUTOFF, procedure_id, test_only=True)
                    self.assertEqual(report['result'], 'INSUFFICIENT_INFORMATION')
                    self.assertEqual(report['missing_facts'], ['csw_item_present'])

    def test_undocumented_procedure_has_no_simulation_mapping(self):
        with self.assertRaisesRegex(ValueError, 'no synthetic W05 mapping'):
            diagnose_procedure('unused.xlsx', CUTOFF, 'LA-BOE-05', test_only=True)
