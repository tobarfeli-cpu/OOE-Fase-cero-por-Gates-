"""Physical synthetic XLSX fixtures for the experimental W05 reader."""
from contextlib import closing
from datetime import date
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from openpyxl import Workbook
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from w05_preflight import inspect_book


CUTOFF = date(2026, 12, 12)
CASE = 'SYNTHETIC-DEMO'


class PreflightTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def book(self, adapted=True, total=1):
        book = Workbook()
        book.remove(book.active)
        sheets = {
            'Project Control': [('Project ID', CASE)],
            'Design Requirements': [('Synthetic title',), (), ('Synthetic note',),
                                    ('DR ID', 'Design instruction', 'Evidence IDs', 'Source',
                                     'Drawing / issue', 'Verification', 'Disposition', 'Rationale')],
            'Evidence Register': [('Evidence ID', 'Status'), ('EV-SYN', 'Verified')],
        }
        sheets['Design Requirements'].extend(
            (f'DR-{n:02}', 'Synthetic requirement', 'EV-SYN', 'CODE-01' if adapted and n == 1 else '',
             'SHEET-SYN', 'Synthetic check')
            for n in range(1, total + 1))
        if adapted:
            sheets.update({
                'PB Issue': [('Case', CASE), ('Revision', 'REV01'), ('Date', '2026-12-10')],
                'PB Pending': [('ID', 'Revision', 'Status', 'Evidence'), ('PB-01', 'REV01', 'Open', 'EV-SYN')],
                'PB History': [('ID', 'Revision', 'Status'), ('PB-01', 'REV01', 'Open')],
                'PB Guidance': [('ID', 'Revision', 'Checked on'), ('PB-01', 'REV01', '2026-12-10')],
                'PB Codes': [('ID', 'DR ID', 'Evidence ID', 'Consulted', 'Pending ID'),
                             ('CODE-01', 'DR-01', 'EV-SYN', '2026-12-10', 'PB-01')],
                'PB Figures': [('Image',)],
            })
            for number in range(6):
                name = f'synthetic-{number}.png'
                with Image.new('RGB', (4, 4)) as image:
                    image.save(self.root / name)
                sheets['PB Figures'].append((name,))
        for name, rows in sheets.items():
            sheet = book.create_sheet(name)
            for row in rows:
                sheet.append(row)
        return book

    def run_case(self, change=lambda book: None, *, adapted=True, total=1, images=None, project=CASE):
        path = self.root / 'synthetic.xlsx'
        with closing(self.book(adapted, total)) as book:
            change(book)
            book.save(path)
        snapshot = {p.name: p.read_bytes() for p in self.root.iterdir()}
        result = inspect_book(path, CUTOFF, expected_project=project, expected_images=images)
        self.assertEqual(result['publication'], 'BLOCKED')
        self.assertEqual(result, inspect_book(path, CUTOFF, expected_project=project, expected_images=images))
        self.assertEqual(snapshot, {p.name: p.read_bytes() for p in self.root.iterdir()})
        return result

    def test_control(self):
        result = self.run_case(images=6)
        self.assertEqual(result['errors'], [])
        self.assertEqual(len(result['images']), 6)
        row, = result['requirements']
        self.assertEqual(row['status'], 'linked')
        self.assertEqual(row['location']['row'], 5)
        self.assertEqual(row['drawing_issue'], 'SHEET-SYN')
        self.assertEqual(row['verification'], 'Synthetic check')

    def test_missing_link(self):
        def change(book):
            book['PB Codes']['B2'] = ''
            book['Design Requirements']['D5'] = ''
        result = self.run_case(change)
        self.assertEqual(result['pending_mapping'], 1)
        self.assertEqual(result['requirements'][0]['missing'], ['PB_CODE_LINK'])

    def test_history(self):
        result = self.run_case(lambda b: b['PB History'].append(('PB-01', 'REV02', 'Closed')))
        self.assertIn('HISTORY:PB-01', result['errors'])

    def test_duplicate_case(self):
        result = self.run_case(lambda b: b['PB Issue'].append(('Case', 'OTHER-SYN')))
        self.assertIn('DUPLICATE_OR_INVALID_KEY:PB Issue', result['errors'])

    def test_closed_without_verified_evidence(self):
        def change(book):
            book['PB Pending']['C2'] = book['PB History']['C2'] = 'Closed'
            book['Evidence Register']['B2'] = 'Pending'
        self.assertIn('CLOSURE:PB-01', self.run_case(change)['errors'])

    def test_inconsistent_case(self):
        result = self.run_case(lambda b: b['Project Control'].__setitem__('B1', 'OTHER-SYN'))
        self.assertIn('CASE', result['errors'])
        self.assertIn('PROJECT_MISMATCH', result['errors'])

    def test_bad_consulted_date(self):
        result = self.run_case(lambda b: b['PB Codes'].__setitem__('D2', '2026-02-30'))
        self.assertIn('DATE:Consulted', result['errors'])

    def test_future_guidance(self):
        result = self.run_case(lambda b: b['PB Guidance'].__setitem__('C2', '2026-12-13'))
        self.assertIn('DATE:Guidance', result['errors'])

    def test_unknown_evidence(self):
        result = self.run_case(lambda b: b['PB Codes'].__setitem__('C2', 'EV-SYN / EV-OTHER'))
        self.assertIn('EVIDENCE:CODE-01', result['errors'])
        self.assertIn('UNKNOWN_EVIDENCE:EV-OTHER', result['requirements'][0]['inconsistencies'])

    def test_orphan_code_dr(self):
        result = self.run_case(lambda b: b['PB Codes'].__setitem__('B2', 'DR-99'))
        self.assertIn('DR:CODE-01', result['errors'])

    def test_missing_figure(self):
        result = self.run_case(lambda b: b['PB Figures'].__setitem__('A2', 'absent.png'))
        self.assertIn('IMAGE', result['errors'])

    def test_figure_path_escape(self):
        result = self.run_case(lambda b: b['PB Figures'].__setitem__('A2', '../absent.png'))
        self.assertIn('IMAGE_PATH', result['errors'])

    def test_native_diagnostics(self):
        result = self.run_case(adapted=False, total=22)
        self.assertEqual((result['profile'], result['total'], result['pending_mapping']), ('native', 22, 22))
        self.assertEqual(result['errors'], [])
        self.assertNotIn('PB Issue', result['missing_sheets'])

    def test_known_aliases_and_justified_exclusion(self):
        def change(book):
            sheet = book['Design Requirements']
            sheet['A4'] = 'Design Requirement ID'
            sheet['C4'] = 'Evidence / Source'
            sheet['G5'] = 'N/A'
            sheet['H5'] = 'Synthetic exclusion rationale'
        result = self.run_case(change, adapted=False)
        self.assertEqual(result['requirements'][0]['status'], 'excluded')
        self.assertEqual(result['requirements'][0]['evidence'], ['EV-SYN'])

    def test_missing_justification_is_pending(self):
        def change(book):
            book['Design Requirements']['G5'] = 'Excluded'
        result = self.run_case(change, adapted=False)
        self.assertIn('EXCLUSION_RATIONALE', result['requirements'][0]['missing'])
        self.assertEqual(result['requirements'][0]['status'], 'pending')

    def test_duplicate_dr(self):
        def change(book):
            book['Design Requirements'].append(('DR-01', 'Duplicate'))
        self.assertIn('INVALID_ID:DR ID', self.run_case(change)['errors'])

    def test_missing_header_and_partial_profile(self):
        def change(book):
            book['Design Requirements']['A4'] = 'Unexpected'
            book.remove(book['PB Issue'])
        errors = self.run_case(change)['errors']
        self.assertIn('SCHEMA:Design Requirements', errors)
        self.assertIn('EMPTY_DR', errors)
        self.assertIn('MISSING_SHEET:PB Issue', errors)

    def test_multiple_codes_and_older_history(self):
        def change(book):
            book['PB History'].append(('PB-01', 'REV00', 'Received'))
            book['PB Codes'].append(('CODE-02', 'DR-01', 'EV-SYN', '2026-12-10', 'PB-01'))
            book['Design Requirements']['D5'] = 'CODE-01 / CODE-02'
        result = self.run_case(change, total=34, images=6)
        self.assertEqual(result['errors'], [])
        self.assertEqual((result['total'], result['pending_mapping']), (34, 33))
        self.assertEqual(result['code_links_by_dr']['DR-01'], ['CODE-01', 'CODE-02'])

    def test_native_with_auxiliary_pb_tabs_and_dual_requirement_columns(self):
        def change(book):
            book.create_sheet('PB Sources')
            sheet = book['Design Requirements']
            sheet['B4'] = 'Requirement'
            sheet['I4'] = 'Design instruction'
            sheet['I5'] = 'Separate instruction'
            sheet['C4'] = 'Evidence / finding / decision references'
            sheet['C5'] = 'Evidence Register / EV-SYN | Sheet Review / F99'
            sheet['J4'] = 'AR / P controls'
            sheet['J5'] = 'AR-01; P05'
        result = self.run_case(change, adapted=False)
        self.assertEqual(result['profile'], 'native')
        self.assertEqual(result['errors'], [])
        row, = result['requirements']
        self.assertEqual(row['requirement'], 'Synthetic requirement')
        self.assertEqual(row['instruction'], 'Separate instruction')
        self.assertEqual(row['evidence_found'], ['EV-SYN'])
        self.assertEqual(row['controls'], 'AR-01; P05')

    def test_annotated_code_refs_and_narrative_pending_evidence(self):
        def change(book):
            book['PB Codes']['C2'] = 'EV-SYN (reference only)'
            book['PB Pending']['D2'] = 'Obtain the written agency response.'
        result = self.run_case(change)
        self.assertEqual(result['errors'], [])
        self.assertEqual(result['code_evidence']['CODE-01']['ids'], ['EV-SYN'])
