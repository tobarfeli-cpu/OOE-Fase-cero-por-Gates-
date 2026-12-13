"""Synthetic coverage for documentary relations and triage."""
from contextlib import closing
from datetime import date
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from w05_reconciliation import (classify, compare_requirements, explain_sources,
                                group_transactions, reconcile_book, relation, sheet_findings)


class ReconciliationTests(unittest.TestCase):
    def test_headers_can_move_and_q2_can_cite_in_action(self):
        with closing(Workbook()) as book:
            sheet = book.active
            sheet.append(['Title'])
            sheet.append(['Corrective action', 'Related DR IDs', 'Review ID'])
            sheet.append(['Requisitos DR-01', '', 'Q2-04'])
            findings = sheet_findings(sheet)
        row = {'dr_id': 'DR-01', 'evidence_raw': 'Q2-04', 'evidence': ['Q2-04']}
        self.assertEqual(explain_sources(row, findings, {})[0]['status'], 'Explícito bidireccional')

    def test_namespaces_and_abbreviation(self):
        findings = {'SD-04': [{'row': 5, 'related': 'DR-40', 'corrective': ''}],
                    'SD-12': [{'row': 6, 'related': 'DR-01', 'corrective': ''}],
                    'F02': [{'row': 7, 'related': '', 'corrective': ''}]}
        row = {'dr_id': 'DR-01', 'evidence_raw': 'F02 / SD-04/12', 'evidence': ['F02', 'SD-04']}
        links = explain_sources(row, findings, {'F02': [2]})
        self.assertEqual(links[0]['status'], 'Ambiguo')
        self.assertEqual([x['reverse'] for x in links[0]['locations']], [False, True])
        self.assertEqual(next(x for x in links if x['reference'] == 'F02')['status'], 'Ambiguo')

    def test_tagged_evidence_and_sheet_review_are_distinct(self):
        row = {'dr_id': 'DR-01', 'evidence_raw': 'Evidence Register / F03 | Sheet Review / F02',
               'evidence': ['F03']}
        findings = {'F02': [{'row': 8, 'related': 'DR-02', 'corrective': ''}]}
        result = explain_sources(row, findings, {'F03': [4]})
        self.assertEqual({x['namespace']: x['status'] for x in result},
                         {'Sheet Review': 'Contradictorio', 'Evidence Register': 'Explícito unidireccional'})
        self.assertEqual(relation(False, False, proposed=True), 'Propuesto')

    def test_context_and_official_evidence(self):
        kwargs = {'agency': 'Planning', 'jurisdiction': 'Synthetic City', 'scope': 'Synthetic scope', 'project': 'SIM'}
        self.assertEqual(classify('Fire', 'Detail the assembly', **kwargs)[0], 'TECHNICAL_REQUIREMENT')
        self.assertEqual(classify('Permit', 'Consultar a Planning', **kwargs)[0], 'CLEARANCE_POTENTIAL')
        self.assertEqual(classify('Permit', 'Consultar a Planning')[0], 'VERIFICATION_REQUIRED')
        self.assertEqual(classify('Custodia W05', 'Conservar historial')[0], 'INTERNAL_QA_CONTROL')
        doc = dict(verified=True, case='SIM', source='SYN', scope='Synthetic scope', agency='Planning',
                   jurisdiction='Synthetic City', condition='Synthetic trigger')
        self.assertEqual(classify('Permit', 'Consultar', official_requirement=doc, **kwargs)[0],
                         'CLEARANCE_CONFIRMED')
        self.assertNotEqual(classify('Permit', 'Consultar', official_requirement={**doc, 'case': 'OTHER'}, **kwargs)[0],
                            'CLEARANCE_CONFIRMED')

    def test_version_history_and_grouped_tramites(self):
        def dr(i, desc, status=''):
            return {'dr_id': i, 'requirement': desc, 'source_status': status, 'location': {'row': 4}}
        old = [dr('1', 'a'), dr('2', 'b'), dr('3', 'c'), dr('5', 'x', 'aplica')]
        new = [dr('1', 'a'), dr('2', 'changed'), dr('4', 'd'), dr('5', 'x', 'no aplica')]
        self.assertEqual([r['status'] for r in compare_requirements(old, new)],
                         ['Duplicado exacto', 'Modificado', 'Retirado', 'Nuevo', 'Contradictorio'])
        base = dict(project='SIM', jurisdiction='City', agency='Agency', permit='P', procedure='Route', trigger='Trigger')
        self.assertEqual([len(g['sources']) for g in group_transactions(
            [{**base, 'dr': '1'}, {**base, 'dr': '2'}, {**base, 'trigger': 'other'}, {'dr': '4'}])], [2, 1])

    def test_physical_read_requires_test_only_and_conserves_workbook(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'synthetic.xlsx'
            with closing(Workbook()) as book:
                book.active.title = 'Project Control'
                book.active.append(['Project ID', 'SIM'])
                book.create_sheet('Evidence Register').append(['Evidence ID'])
                dr = book.create_sheet('Design Requirements')
                dr.append(['DR ID', 'Requirement', 'Evidence / decision IDs'])
                dr.append(['DR-01', 'Synthetic', 'Q2-04'])
                review = book.create_sheet('Sheet Review')
                review.append(['Review ID', 'Corrective action'])
                review.append(['Q2-04', 'Review DR-01'])
                book.save(path)
            before = path.read_bytes()
            with self.assertRaisesRegex(ValueError, 'TEST_ONLY'):
                reconcile_book(path, date(2026, 12, 12))
            result = reconcile_book(path, date(2026, 12, 12), test_only=True)
            self.assertEqual(result['publication'], 'BLOCKED')
            self.assertEqual(result['requirements'][0]['source_relations'][0]['status'], 'Explícito bidireccional')
            self.assertEqual(path.read_bytes(), before)
