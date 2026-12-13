"""Acceptance coverage with synthetic rules and documentary records."""
from datetime import date
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from clearance_applicability import Condition, Rule, audit_evidence, coverage, evaluate_rules, suppress_equivalent

CUTOFF = date(2026, 12, 12)
CONTEXT = dict(project='SIM', jurisdiction='Synthetic City', scope='Synthetic permit scope')
RULE = Rule('SIM-1', '1.0', 'CLEARANCE', 'Synthetic procedure', (Condition('work'),),
            evidence_ids=('EV-01',), agency='Synthetic Authority')


def record(identifier='EV-01', **overrides):
    result = {'Evidence ID': identifier, 'Status': 'Verified', 'Access date': '2026-11-01',
              'Parcel finding / result': 'Synthetic recorded finding', 'File / path': 'Synthetic source',
              'location': {'sheet': 'Evidence Register', 'row': 2}}
    return result | overrides


def audit(rows=None, sufficient=True):
    rows = [record()] if rows is None else rows
    return audit_evidence(rows, cutoff=CUTOFF, relevance={
        r['Evidence ID']: {'relevance': 'RELEVANT', 'sufficient': sufficient, 'contextual_reuse': True}
        for r in rows})


def evaluate(rule=RULE, facts=None, evidence=None, disposition=None, context=None):
    return evaluate_rules([rule], facts={'work': True} if facts is None else facts,
                          context=CONTEXT if context is None else context, audit=audit() if evidence is None else evidence,
                          dispositions={'SIM-1': disposition} if disposition else None, test_only=True)


class ApplicabilityTests(unittest.TestCase):
    def test_01_register_coverage_includes_previously_unselected(self):
        rows = [record(), record('EV-02')]
        result = audit_evidence(rows, cutoff=CUTOFF, relevance={})
        self.assertEqual(set(result), {'EV-01', 'EV-02'})
        self.assertEqual(result['EV-02']['relevance'], 'UNASSESSED')

    def test_02_current_reusable(self):
        row = audit()['EV-01']
        self.assertTrue(row['eligible'] and row['sufficient'])
        self.assertIn('REUSABLE', row['classifications'])

    def test_03_partially_sufficient(self):
        row = audit(sufficient=False)['EV-01']
        self.assertTrue(row['eligible'])
        self.assertFalse(row['sufficient'])
        self.assertIn('PARTIALLY_REUSABLE', row['classifications'])

    def test_04_conflicting_and_expired_can_coexist(self):
        row = audit([record(Status='Conflict', **{'Valid until': '2026-12-01'})])['EV-01']
        self.assertEqual(set(row['classifications']), {'CONFLICTING', 'EXPIRED'})
        self.assertFalse(row['eligible'])

    def test_05_condition_is_not_a_clearance(self):
        rule = Rule('R', '1', 'TECHNICAL_REQUIREMENT', 'Technical', (Condition('work'),), ('EV-01',))
        row = evaluate(rule)['results']['R']
        self.assertEqual((row['nature'], row['action']), ('TECHNICAL_REQUIREMENT', 'REUSE_EVIDENCE'))

    def test_06_specialized_study_independent(self):
        rule = Rule('R', '1', 'SPECIALIZED_STUDY', 'Study', (Condition('work'),))
        self.assertEqual(evaluate(rule)['results']['R']['nature'], 'SPECIALIZED_STUDY')

    def test_07_same_agency_distinct_permits(self):
        a = dict(project='SIM', jurisdiction='CITY', apn='SIM-APN', agency='A', subject='Route',
                 evidence='EV', request='Q', permit='PERMIT-A', scope='S', revision='R1')
        self.assertEqual(suppress_equivalent([a | {'permit': 'PERMIT-B'}], [a])[0]['permit'], 'PERMIT-B')

    def test_08_explicit_exception_only(self):
        rule = Rule('R', '1', 'CLEARANCE', 'Route', (Condition('work'),), exceptions=(Condition('exempt'),))
        self.assertEqual(evaluate(rule, {'work': True, 'exempt': True})['results']['R']['applicability'], 'NOT_APPLICABLE')
        self.assertEqual(evaluate(rule, {'work': True})['results']['R']['applicability'], 'INSUFFICIENT_INFORMATION')

    def test_09_unknown_is_not_false(self):
        row = evaluate(facts={'work': None})['results']['SIM-1']
        self.assertEqual((row['applicability'], row['action']), ('INSUFFICIENT_INFORMATION', 'REQUEST_INFORMATION'))

    def test_10_identical_requests_only(self):
        a = dict(project='SIM', jurisdiction='CITY', apn='APN', agency='A', subject='Eligibility',
                 evidence='EV', request='Q', permit='P', scope='S', revision='R1')
        self.assertEqual(suppress_equivalent([a, a | {'subject': 'Merger'}], [a]), [a | {'subject': 'Merger'}])

    def test_11_scope_change_invalidates_disposition(self):
        doc = CONTEXT | dict(agency=RULE.agency, rule_id=RULE.rule_id, verified=True, source='SYN',
                             document_id='SIM-OFFICIAL', disposition='required')
        self.assertEqual(evaluate(disposition=doc)['results']['SIM-1']['applicability'], 'CONFIRMED')
        self.assertEqual(evaluate(disposition=doc, context=CONTEXT | {'scope': 'new'})['results']['SIM-1']['applicability'], 'POTENTIAL')

    def test_12_verified_evidence_is_not_approval(self):
        row = evaluate()['results']['SIM-1']
        self.assertEqual((row['applicability'], row['management']), ('POTENTIAL', 'NOT_STARTED'))

    def test_13_idempotent_and_zero_denominator(self):
        self.assertEqual(evaluate(), evaluate())
        self.assertEqual(evaluate()['publication'], 'BLOCKED')
        self.assertIsNone(coverage({}, evaluate(), registered=0)['reuse_rate']['rate'])
