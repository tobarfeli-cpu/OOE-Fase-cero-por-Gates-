"""Test the disabled catalog and six synthetic cases per simulation rule."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from la_boe_catalog import load_catalog, simulate


class BOECatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()
        cls.procedures = cls.catalog['procedures']
        cls.rules = [p for p in cls.procedures if 'any_conditions' in p['trigger_conditions']]

    def test_structure_and_inventory(self):
        self.assertEqual(len(self.procedures), 22)
        self.assertFalse(any(p['enabled'] for p in self.procedures))
        self.assertEqual(len(self.rules), 5)
        self.assertNotIn('LA-BOE-19', {p['id'] for p in self.procedures})

    def fixture(self, procedure, value):
        rule = procedure['trigger_conditions']
        fields = {c['field']: value for c in rule['any_conditions']}
        return fields | {'csw_item_present': True}

    def run_rule(self, procedure, data, jurisdiction=None):
        result = simulate(procedure, jurisdiction or procedure['jurisdiction'], data, test_only=True)
        self.assertEqual(result['publication'], 'BLOCKED')
        self.assertIsNone(result['municipal_disposition'])
        return result['result']

    def test_activation(self):
        for item in self.rules:
            with self.subTest(item=item['id']):
                self.assertEqual(self.run_rule(item, self.fixture(item, True)), 'POTENTIAL_REVIEW')

    def test_exclusion_when_known(self):
        for item in self.rules:
            with self.subTest(item=item['id']):
                self.assertEqual(self.run_rule(item, self.fixture(item, False)), 'EXCLUDED_IN_SIMULATION')

    def test_unknown_and_or(self):
        for item in self.rules:
            with self.subTest(item=item['id']):
                self.assertEqual(self.run_rule(item, self.fixture(item, 'UNKNOWN')), 'INSUFFICIENT_INFORMATION')
                self.assertEqual(self.run_rule(item, self.fixture(item, True) | {'csw_item_present': 'UNKNOWN'}),
                                 'INSUFFICIENT_INFORMATION')
        address = next(p for p in self.rules if p['id']=='LA-BOE-03')
        self.assertEqual(self.run_rule(address, {'csw_item_present': True, 'new_or_unrecognized_address': True}),
                         'POTENTIAL_REVIEW')

    def test_conflicting(self):
        for item in self.rules:
            with self.subTest(item=item['id']):
                self.assertEqual(self.run_rule(item, self.fixture(item, 'CONFLICTING')), 'VERIFICATION_REQUIRED')

    def test_scope_change_recalculates(self):
        for item in self.rules:
            with self.subTest(item=item['id']):
                first = self.fixture(item, True)
                self.assertEqual(self.run_rule(item, first), 'POTENTIAL_REVIEW')
                self.assertEqual(self.run_rule(item, self.fixture(item, False)), 'EXCLUDED_IN_SIMULATION')
                self.assertEqual(self.run_rule(item, first), 'POTENTIAL_REVIEW')

    def test_other_jurisdictions(self):
        for item in self.rules:
            for place in ('Los Angeles County', 'City of Long Beach, CA', 'City of La Verne, CA', 'Synthetic City'):
                with self.subTest(item=item['id'], place=place):
                    self.assertEqual(self.run_rule(item, self.fixture(item, True), place), 'OUTSIDE_JURISDICTION')

    def test_test_only_gate_and_historical_item(self):
        item = self.rules[0]
        with self.assertRaises(ValueError):
            simulate(item, item['jurisdiction'], self.fixture(item, True))
        active = deepcopy(item)
        active['enabled'] = True
        with self.assertRaises(ValueError):
            simulate(active, item['jurisdiction'], self.fixture(item, True), test_only=True)
        old = next(p for p in self.procedures if p['id']=='LA-BOE-18')
        self.assertEqual(self.run_rule(old, {}), 'HUMAN_REVIEW_REQUIRED')
