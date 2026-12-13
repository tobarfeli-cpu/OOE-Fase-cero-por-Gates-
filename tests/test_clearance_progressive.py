"""Synthetic acceptance scenarios for the progressive TEST_ONLY bridge."""
from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from clearance_progressive import CONFLICT, REFRESH, REQUEST, RESEARCH, REUSE, Event, Evidence, Rule, process_event


PROJECT = 'SIM-OOE'
CONTEXT = {'apn': 'SIM-PARCEL', 'jurisdiction': 'Synthetic Jurisdiction', 'scope': 'Synthetic scope'}
RULES = (
    Rule('SIM-FIRE', 'Synthetic Fire Team', 'Synthetic review', ('fire',), 'fire', True, ('fire_procedure',)),
    Rule('SIM-HIST', 'Synthetic Heritage Team', 'Synthetic review', ('historic',), 'historic', True),
    Rule('SIM-SEWER', 'Synthetic Services Team', 'Synthetic review', ('sewer',), 'sewer', True),
)
FIRE = RULES[:1]


def fact(name, value=True, **changes):
    data = dict(project_id=PROJECT, evidence_id='SIM-EV-'+name.upper(), category='Property Brief',
                field=name, value=value, state='VERIFIED', source='Synthetic map', reference='SIM-DOC',
                consulted_on='2026-12-10', source_revision='SYN-1', sufficient=True,
                dependencies=('apn',), applicability={'apn': CONTEXT['apn']})
    return Evidence(**(data | changes))


def step(kind='PROJECT_INTAKE_RECEIVED', *, context=None, evidence=None, previous=None, rules=RULES,
         number=1, pending=(), cutoff='2026-12-12', test_only=True):
    event = Event('E'+str(number), kind, PROJECT, 'SYN-'+str(number), 'Synthetic update',
                  (CONTEXT if previous is None else {}) if context is None else context,
                  {key: tuple(items) for key, items in (evidence or {}).items()})
    return process_event(event, rules, cutoff=cutoff, previous=previous, pending_requests=pending, test_only=test_only)


class ProgressiveScenarios(unittest.TestCase):
    def test_01_address_only(self):
        result = step(context={'address': 'Synthetic Address'}, rules=FIRE)
        self.assertEqual(result['publication'], 'BLOCKED')
        self.assertEqual(result['results']['SIM-FIRE']['applicability'], 'INSUFFICIENT_INFORMATION')
        self.assertTrue(result['active_user_request'])
        self.assertIn('apn', {r['field'] for r in result['requests']})

    def test_02_verified_jurisdiction(self):
        initial = step(context={'address': 'Synthetic Address'}, rules=FIRE)
        result = step('JURISDICTION_VERIFIED', previous=initial, rules=FIRE, number=2,
                      context={'jurisdiction': CONTEXT['jurisdiction']})
        self.assertEqual(result['evaluated_rules'], ['SIM-FIRE'])
        self.assertNotIn('jurisdiction', {r['field'] for r in result['requests']})

    def test_03_verified_zoning(self):
        rule = replace(FIRE[0], property_fields=('zoning',), trigger_field='zoning', trigger_value='SIM-Z',
                       specialized_fields=())
        result = step('ZONING_UPDATED', rules=(rule,), evidence={'zoning': [fact('zoning', 'SIM-Z')]})
        self.assertEqual(result['results']['SIM-FIRE']['decisions']['zoning']['decision'], REUSE)

    def test_04_historic_negative_is_known(self):
        result = step(evidence={'historic': [fact('historic', False)]})
        self.assertEqual(result['results']['SIM-HIST']['applicability'], 'PRELIMINARILY_NOT_APPLICABLE')

    def test_05_fire_hazard_reused_specialized_research(self):
        result = step(evidence={'fire': [fact('fire')]}, rules=FIRE)
        fire = result['results']['SIM-FIRE']
        self.assertEqual(fire['reused_evidence'], ['SIM-EV-FIRE'])
        self.assertEqual(fire['decisions']['fire_procedure']['decision'], RESEARCH)
        self.assertEqual((fire['applicability'], fire['approval']), ('POTENTIAL', 'NOT_VERIFIED'))

    def test_06_valid_evidence(self):
        result = step(evidence={'fire': [fact('fire', valid_until='2026-12-12')]}, rules=FIRE)
        self.assertEqual(result['metrics']['evidence_reused'], {'numerator': 1, 'denominator': 1})

    def test_07_expired_evidence_and_date_boundary(self):
        result = step(evidence={'fire': [fact('fire', valid_until='2026-12-12')]}, rules=FIRE)
        result = step('EVIDENCE_UPDATED', previous=result, rules=FIRE, number=2, cutoff='2026-12-13')
        self.assertEqual(result['results']['SIM-FIRE']['decisions']['fire']['decision'], REFRESH)
        self.assertEqual(result['metrics']['refresh_checks']['numerator'], 1)

    def test_08_marked_conflict(self):
        result = step(evidence={'fire': [fact('fire', state='CONFLICTING')]}, rules=FIRE)
        self.assertEqual(result['results']['SIM-FIRE']['decisions']['fire']['decision'], CONFLICT)

    def test_09_missing_and_unknown_are_not_negative(self):
        for inputs in ({}, {'fire': [fact('fire', None, state='UNKNOWN')]}):
            with self.subTest(inputs=inputs):
                result = step(evidence=inputs, rules=FIRE)
                self.assertEqual(result['results']['SIM-FIRE']['applicability'], 'INSUFFICIENT_INFORMATION')
                self.assertEqual(result['results']['SIM-FIRE']['decisions']['fire']['decision'], REQUEST)

    def test_10_scope_change_invalidates_scoped_evidence(self):
        result = step(evidence={'fire': [fact('fire', applicability=CONTEXT)]}, rules=FIRE)
        result = step('SCOPE_UPDATED', context={'scope': 'Changed'}, previous=result, rules=FIRE, number=2)
        self.assertEqual(result['results']['SIM-FIRE']['applicability'], 'INSUFFICIENT_INFORMATION')
        self.assertEqual(result['history'][0]['status'], 'REVIEW_REQUIRED')

    def test_11_jurisdiction_change(self):
        result = step(evidence={'historic': [fact('historic', applicability=CONTEXT)]})
        result = step('JURISDICTION_VERIFIED', context={'jurisdiction': 'Different synthetic jurisdiction'},
                      previous=result, number=2)
        self.assertEqual(len(result['evaluated_rules']), 3)
        self.assertFalse(result['results']['SIM-HIST']['reused_evidence'])

    def test_12_apn_change(self):
        result = step(evidence={'fire': [fact('fire')]}, rules=FIRE)
        result = step('PARCEL_VERIFIED', context={'apn': 'OTHER-PARCEL'}, previous=result, rules=FIRE, number=2)
        self.assertEqual(result['results']['SIM-FIRE']['decisions']['fire']['decision'], REQUEST)

    def test_13_fire_change_only_reevaluates_fire(self):
        prev = step(evidence={'fire': [fact('fire', False)], 'historic': [fact('historic')],
                              'sewer': [fact('sewer')]})
        result = step('HAZARDS_UPDATED', previous=prev, number=2, evidence={'fire': [fact('fire')]})
        self.assertEqual(result['evaluated_rules'], ['SIM-FIRE'])
        for key in ('SIM-HIST', 'SIM-SEWER'):
            self.assertEqual(result['results'][key], prev['results'][key])
        self.assertEqual(result['metrics']['rules_preserved']['numerator'], 2)

    def test_14_historic_change_only_reevaluates_historic(self):
        result = step('EVIDENCE_UPDATED', previous=step(),
                      number=2, evidence={'historic': [fact('historic')]})
        self.assertEqual(result['evaluated_rules'], ['SIM-HIST'])

    def test_15_previously_requested(self):
        existing = dict(field='fire', project_id=PROJECT, context=CONTEXT, status='OPEN')
        result = step(rules=FIRE, pending=(existing,))
        self.assertEqual(result['requests'], [])
        self.assertEqual(result['metrics']['requests_pending'], {'numerator': 1, 'denominator': 1})

    def test_16_multiple_agencies_reuse_same_evidence_id(self):
        rules = (*FIRE, replace(FIRE[0], clearance_id='SIM-B', agency='Synthetic Team B'))
        result = step(rules=rules, evidence={'fire': [fact('fire')]})
        self.assertEqual(result['metrics']['evidence_reused'], {'numerator': 1, 'denominator': 1})
        self.assertEqual({tuple(r['reused_evidence']) for r in result['results'].values()}, {('SIM-EV-FIRE',)})

    def test_17_multiple_clearances_share_request(self):
        rules = (*FIRE, replace(FIRE[0], clearance_id='SIM-B'))
        result = step(rules=rules)
        self.assertEqual(len(result['requests']), 1)
        self.assertEqual(result['requests'][0]['clearances'], ['SIM-FIRE', 'SIM-B'])

    def test_18_two_revisions_keep_source_and_prior_decision(self):
        first = step(evidence={'fire': [fact('fire', False)]}, rules=FIRE)
        second = step('PROPERTY_BRIEF_REVISED', previous=first, rules=FIRE, number=2,
                      evidence={'fire': [fact('fire', source_revision='SYN-2')]})
        self.assertEqual(second['history'][0]['previous_result']['revision'], 'SYN-1')
        self.assertEqual(second['evidence']['fire'][0]['source_revision'], 'SYN-2')
        self.assertEqual(second['results']['SIM-FIRE']['revision'], 'SYN-2')

    def test_19_without_plans_or_design_requirements(self):
        result = step(evidence={'fire': [fact('fire')]}, rules=FIRE)
        self.assertEqual(result['results']['SIM-FIRE']['applicability'], 'POTENTIAL')
        self.assertNotIn('Design Requirements', result['evidence'])

    def test_20_without_w05(self):
        result = step(context={}, rules=FIRE)
        self.assertEqual(result['metrics']['evidence_available'], 0)
        self.assertEqual(result['publication'], 'BLOCKED')
        with self.assertRaises(ValueError):
            step(test_only=False)

    def test_21_reexecution_no_change_and_event_collision(self):
        first = step(rules=FIRE)
        repeat = step(rules=FIRE, previous=first, context=CONTEXT)
        self.assertEqual(repeat['results'], first['results'])
        self.assertEqual(repeat['requests'], first['requests'])
        self.assertEqual(repeat['history'], [])
        self.assertEqual(repeat['evaluated_rules'], [])
        with self.assertRaises(ValueError):
            step(rules=FIRE, previous=first, context={'apn': 'UNEXPECTED'})

    def test_22_pending_evidence_and_deduplication(self):
        result = step(rules=FIRE, evidence={'fire': [fact('fire', None, state='PENDING')]})
        self.assertEqual(result['requests'], [])
        self.assertTrue(result['results']['SIM-FIRE']['decisions']['fire']['already_pending'])

    def test_23_foreign_project(self):
        result = step(rules=FIRE, evidence={'fire': [fact('fire', project_id='FOREIGN')]})
        self.assertFalse(result['results']['SIM-FIRE']['reused_evidence'])
        self.assertEqual(result['metrics']['evidence_available'], 0)

    def test_24_interruption_resume_from_serialized_snapshot(self):
        first = step(rules=FIRE)
        snapshot = json.loads(json.dumps(first))
        result = step('HAZARDS_UPDATED', rules=FIRE, previous=snapshot, number=2, evidence={'fire': [fact('fire')]})
        self.assertEqual(len(result['event_history']), 2)
        self.assertEqual(result['evaluated_rules'], ['SIM-FIRE'])

    def test_25_disagreement_between_sources(self):
        result = step(rules=FIRE, evidence={'fire': [fact('fire', True), fact('fire', False, source='Other source',
                                                                            evidence_id='SIM-OTHER')]})
        self.assertEqual(result['results']['SIM-FIRE']['decisions']['fire']['decision'], CONFLICT)
        self.assertEqual(result['results']['SIM-FIRE']['approval'], 'NOT_VERIFIED')
