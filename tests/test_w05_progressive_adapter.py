"""Synthetic adapter and progressive update scenarios."""
from contextlib import closing
from datetime import date
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from clearance_progressive import CONFLICT, REUSE, Event, Rule, process_event
from test_clearance_progressive import CONTEXT, PROJECT, RULES, fact, step
from w05_progressive_adapter import Use, diagnose_progressively, find_duplicates, read_property_brief


CUTOFF = date(2026, 12, 12)


class AdapterTests(unittest.TestCase):
    def test_physical_native_inventory_trace_and_pending(self):
        with TemporaryDirectory() as root:
            path = Path(root) / 'synthetic.xlsx'
            with closing(Workbook()) as book:
                book.active.title = 'Project Control'
                for row in [('Field', 'Value'), ('Project ID', PROJECT), ('APN', CONTEXT['apn']),
                            ('Jurisdiction', CONTEXT['jurisdiction']), ('Scope', CONTEXT['scope']),
                            ('Current issue', 'SIM-R1')]:
                    book.active.append(row)
                evidence = book.create_sheet('Evidence Register')
                evidence.append(('Evidence ID', 'Status', 'File / path', 'Parcel finding / result', 'Access date'))
                evidence.append(('SIM-01', 'Verified', 'SIM DOC', 'Synthetic finding', '2026-12-10'))
                evidence.append(('SIM-02', 'Pending', None, None, None))
                dr = book.create_sheet('Design Requirements')
                dr.append(('DR ID', 'Requirement'))
                dr.append(('DR-01', 'Synthetic requirement'))
                request = book.create_sheet('Request Log')
                request.append(('Request ID', 'Evidence ID', 'Status', 'Active Item'))
                request.append(('SIM-Q', 'SIM-02', 'Agency confirmation', 'Yes'))
                book.save(path)
            before = path.read_bytes()
            view = read_property_brief(path, CUTOFF, test_only=True)
            self.assertIn('PB Issue', view['unavailable_sheets'])
            self.assertEqual(view['total'], 1)
            rules = (
                Rule('SIM-A', 'Synthetic', 'Synthetic check', ('map',), 'map', 'Synthetic finding'),
                Rule('SIM-B', 'Synthetic', 'Synthetic check', ('pending',), 'pending', True),
            )
            report = diagnose_progressively(view, [
                Use('map', 'SIM-01'), Use('pending', 'SIM-02'), Use('absent', 'MISSING')
            ], rules, CUTOFF, test_only=True)
            self.assertEqual(report['adapter_metrics']['eligible'], 1)
            self.assertEqual(report['adapter_metrics']['reused'], 1)
            self.assertEqual(report['source_trace'][0]['location']['row'], 2)
            self.assertEqual(report['source_trace'][0]['revision'], 'SIM-R1')
            self.assertEqual(report['source_trace'][2]['projected_state'], 'UNKNOWN')
            self.assertEqual(report['existing_pending'][0]['request_id'], 'SIM-Q')
            self.assertEqual(report['requests'], [])
            self.assertEqual(report['publication'], 'BLOCKED')
            self.assertEqual(path.read_bytes(), before)

    def test_deduplicate_full_identity_and_preserve_separate_mergers(self):
        record = dict(project=PROJECT, jurisdiction='SIM', apn='SIM-P', agency='Synthetic',
                      subject='Eligibility', evidence='EV-SYN', request='SIM-Q', permit='OK',
                      scope='Synthetic', revision='SIM-R1')
        self.assertEqual(len(find_duplicates([record, record, {**record, 'subject': 'Merger'}])), 1)
        for field in record:
            with self.subTest(field=field):
                self.assertEqual(find_duplicates([record, {**record, field: 'other'}]), [])
                self.assertEqual(find_duplicates([{**record, field: ''}] * 2), [])


class UpdateScenarios(unittest.TestCase):
    def test_a_planning_response(self):
        planning = Rule('SIM-PLAN', 'Synthetic Planning', 'Synthetic applicability', ('planning',), 'planning', True)
        rules = (*RULES, planning)
        initial = step(rules=rules)
        result = step('EVIDENCE_UPDATED', previous=initial, rules=rules, number=2, evidence={'planning': [fact('planning')]})
        self.assertEqual(result['evaluated_rules'], ['SIM-PLAN'])
        self.assertEqual(result['results']['SIM-PLAN']['approval'], 'NOT_VERIFIED')

    def test_b_scope_change(self):
        initial = step(evidence={'fire': [fact('fire', applicability=CONTEXT)]})
        result = step('SCOPE_UPDATED', previous=initial, number=2, context={'scope': 'Changed synthetic scope'})
        self.assertFalse(result['results']['SIM-FIRE']['reused_evidence'])

    def test_c_fire_update(self):
        initial = step()
        result = step('HAZARDS_UPDATED', previous=initial, number=2, evidence={'fire': [fact('fire')]})
        self.assertEqual(result['evaluated_rules'], ['SIM-FIRE'])
        self.assertEqual(result['results']['SIM-SEWER'], initial['results']['SIM-SEWER'])

    def test_d_historic_update(self):
        initial = step()
        result = step('EVIDENCE_UPDATED', previous=initial, number=2, evidence={'historic': [fact('historic')]})
        self.assertEqual(result['evaluated_rules'], ['SIM-HIST'])
        self.assertEqual(result['results']['SIM-FIRE'], initial['results']['SIM-FIRE'])

    def test_e_apn_correction(self):
        initial = step(evidence={'fire': [fact('fire')]})
        result = step('PARCEL_VERIFIED', previous=initial, number=2, context={'apn': 'OTHER-SYNTHETIC'})
        self.assertFalse(result['results']['SIM-FIRE']['reused_evidence'])

    def test_f_revision_without_delta(self):
        initial = step()
        result = step('PROPERTY_BRIEF_REVISED', previous=initial, number=2)
        self.assertEqual(result['evaluated_rules'], [])
        self.assertEqual(result['results'], initial['results'])

    def test_g_partial_response_keeps_request_open(self):
        initial = step()
        result = step('EVIDENCE_UPDATED', previous=initial, number=2, evidence={
            'fire': [fact('fire', sufficient=False, state='PENDING')]
        })
        self.assertTrue(result['results']['SIM-FIRE']['decisions']['fire']['already_pending'])

    def test_h_conflicting_response(self):
        initial = step()
        result = step('EVIDENCE_UPDATED', previous=initial, number=2, evidence={
            'fire': [fact('fire', True), fact('fire', False, evidence_id='OTHER')]
        })
        self.assertEqual(result['results']['SIM-FIRE']['decisions']['fire']['decision'], CONFLICT)

    def test_i_reexecute_identical_event(self):
        first = step()
        result = step(previous=first, context=CONTEXT)
        self.assertEqual(result['evaluated_rules'], [])
        self.assertEqual(result['history'], [])

    def test_j_valid_closure_supplied_as_evidence(self):
        initial = step(evidence={'fire': [fact('fire', state='PENDING')]})
        event = Event('SIM-CLOSED', 'EVIDENCE_UPDATED', PROJECT, 'REV2', 'Synthetic verified response',
                      evidence_updates={'fire': (fact('fire', False),)})
        result = process_event(event, RULES, cutoff=CUTOFF.isoformat(), previous=initial, test_only=True)
        self.assertEqual(result['results']['SIM-FIRE']['decisions']['fire']['decision'], REUSE)
        self.assertFalse(any(r['field']=='fire' for r in result['requests']))
        self.assertEqual(result['results']['SIM-FIRE']['approval'], 'NOT_VERIFIED')
