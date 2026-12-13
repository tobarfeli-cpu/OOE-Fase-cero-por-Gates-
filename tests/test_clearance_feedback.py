"""Synthetic scope isolation, documentary levels and feedback."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from clearance_feedback import Gap, Scope, decision_support, proposed_feedback, research_plan

SCENARIOS = [
    ('Interior',Scope(interior=True),{'existing'}),
    ('Structural',Scope(interior=True,structural=True),{'existing','structure'}),
    ('Conversion',Scope(conversion=True),{'existing','structure','planning','utilities'}),
    ('New ADU',Scope(new_building=True,new_units=1),{'planning','structure','drainage','utilities'}),
    ('Addition',Scope(addition=True),{'existing','planning','structure','drainage'}),
    ('Porch',Scope(addition=True),{'existing','planning','structure','drainage'}),
    ('Demolition',Scope(demolition=True),{'existing','demolition'}),
    ('New SFD',Scope(new_building=True,new_units=1),{'planning','structure','drainage','utilities'}),
    ('Multifamily',Scope(new_building=True,new_units=4),{'planning','structure','drainage','utilities','fire'}),
    ('SB9',Scope(sb9=True,new_units=2),{'planning','drainage','utilities','title','fire'}),
    ('Merger',Scope(lot_action=True),{'planning','drainage','title'}),
    ('Fire recovery',Scope(fire_recovery=True),{'existing','structure','fire'}),
]


class FeedbackTests(unittest.TestCase):
    def test_twelve_scopes_keep_site_risk_constant(self):
        for name, scope, want in SCENARIOS:
            with self.subTest(name=name):
                result=research_plan(scope)
                self.assertEqual({row['domain'] for row in result if row['required']==2},want)
                self.assertEqual({row['domain'] for row in result if row['required']==1},{'identity'})

    def test_small_work_can_require_specialized_risk_review(self):
        result={r['domain']:r for r in research_plan(Scope(interior=True),risks={'historic':'Synthetic overlay'},
                                                     official_domains=('flood',))}
        self.assertEqual((result['historic']['required'],result['flood']['required']),(3,4))
        self.assertEqual(result['geotechnical']['required'],0)

    def test_independent_sufficiency(self):
        levels=decision_support(finding=True,documented=True,risk=True,investigation_trigger=True)
        self.assertEqual({k for k,v in levels.items() if v},{'A','B','C'})
        self.assertFalse(decision_support(approval_record=True)['G'])

    def test_one_question_reuses_existing_without_merging_another_project(self):
        base=dict(project='SIM',evidence='EV',subject='Need proof',available='Map',reason='Gap',
                  decision='Route',consequence='Open',source='Case file',owner='PROJECT_COORDINATOR',
                  priority=1,closure='Written finding',user_input_needed=True,blocking=True)
        a=Gap(**base,existing_request='Q-SIM')
        b=Gap(**(base|{'project':'OTHER'}),existing_request='Q-SIM')
        independent=Gap(**(base|{'evidence':'EV2','subject':'Technical review','user_input_needed':False,'priority':2}))
        a_other_decision=Gap(**(base|{'evidence':'EV3','decision':'Submittal'}),existing_request='Q-SIM')
        result=proposed_feedback([a,b,a,a_other_decision,independent],
                                 existing=[{'project':'SIM','request':'Q-SIM','status':'PENDING'}],test_only=True)
        self.assertEqual(len(result['actions']),3)
        self.assertEqual(result['active_user_question'],'Q-SIM')
        self.assertEqual(result['actions'][0]['status'],'REUSE_EXISTING_REQUEST')
        self.assertEqual(result['actions'][0]['evidence_ids'],['EV','EV3'])
        self.assertEqual(result['actions'][0]['dependent_decisions'],['Route','Submittal'])
        self.assertEqual(result['publication'],'BLOCKED')
        self.assertEqual(result,proposed_feedback([a,b,a,a_other_decision,independent],
                         existing=[{'project':'SIM','request':'Q-SIM','status':'PENDING'}],test_only=True))
        with self.assertRaises(ValueError):
            proposed_feedback([a])
