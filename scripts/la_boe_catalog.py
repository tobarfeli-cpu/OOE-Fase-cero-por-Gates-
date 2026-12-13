"""Read and simulate disabled LA City BOE catalog entries. This module performs no I/O except loading JSON."""
import json
from pathlib import Path

DEFAULT_PATH = (Path(__file__).resolve().parents[1] / '01_Project_Execution' /
                'clearance_agent' / 'la_city_boe_REV00.json')
STATES = {'DISCOVERED', 'SOURCE_ACCESSED', 'CONTENT_VERIFIED', 'APPLICABILITY_REVIEWED',
          'HUMAN_APPROVED', 'SUPERSEDED', 'UNAVAILABLE'}


def load_catalog(path=DEFAULT_PATH):
    with Path(path).open(encoding='utf-8') as stream:
        data = json.load(stream)
    if data.get('publication') != 'BLOCKED' or data.get('mode') != 'TEST_ONLY':
        raise ValueError('Catalog must be TEST_ONLY and blocked')
    sources = {item['id']: item for item in data['sources']}
    if len(sources) != len(data['sources']):
        raise ValueError('Duplicate source ID')
    processes = {item['id'] for item in data['related_processes']}
    ids = {item['id'] for item in data['procedures']}
    if len(ids) != len(data['procedures']) or processes & ids:
        raise ValueError('Duplicate procedure ID')
    if any(not set(x['states']) <= STATES or 'DISCOVERED' not in x['states'] for x in sources.values()):
        raise ValueError('Unknown source state')
    for item in data['procedures']:
        if item['enabled'] is not False or item['source_id'] not in sources or not set(item['review_status']) <= STATES:
            raise ValueError('Catalog rule must remain disabled with a known source')
        if any(dep['id'] not in ids | processes for dep in item['dependencies']):
            raise ValueError('Unknown dependency')
        rule = item['trigger_conditions']
        if 'any_conditions' in rule:
            states = sources[item['source_id']]['states']
            if 'CONTENT_VERIFIED' not in states or 'SUPERSEDED' in states or rule['mode'] != 'TEST_ONLY':
                raise ValueError('Simulation requires a reviewed body and an active manual item')
            for condition in rule['prerequisites'] + rule['any_conditions']:
                if condition['operator'] != 'eq' or condition['source_id'] not in sources:
                    raise ValueError('Unsupported condition or missing source')
    if any(item['enabled'] is not False for item in data['related_processes']):
        raise ValueError('Related permits must remain disabled')
    return data


def _compare(condition, evidence):
    fact = evidence.get(condition['field'])
    if fact == 'CONFLICTING':
        return 'CONFLICTING'
    if fact is None or fact == 'UNKNOWN' or type(fact) is not type(condition['value']):
        return 'UNKNOWN'
    return fact == condition['value']


def simulate(procedure, jurisdiction, evidence, *, test_only=False):
    """Screen a recorded CSW item. Potential review is not a municipal disposition."""
    if not test_only or procedure['enabled'] is not False:
        raise ValueError('Disabled catalog may only run explicitly in TEST_ONLY')
    rule = procedure['trigger_conditions']
    if jurisdiction is None or jurisdiction in ('UNKNOWN', 'CONFLICTING'):
        status = 'INSUFFICIENT_INFORMATION' if jurisdiction != 'CONFLICTING' else 'VERIFICATION_REQUIRED'
    elif jurisdiction != procedure['jurisdiction']:
        status = 'OUTSIDE_JURISDICTION'
    elif 'any_conditions' not in rule:
        status = 'HUMAN_REVIEW_REQUIRED'
    else:
        prerequisites = [_compare(c, evidence) for c in rule['prerequisites']]
        conditions = [_compare(c, evidence) for c in rule['any_conditions']]
        if 'CONFLICTING' in prerequisites + conditions:
            status = 'VERIFICATION_REQUIRED'
        elif False in prerequisites or all(flag is False for flag in conditions):
            status = 'EXCLUDED_IN_SIMULATION'
        elif 'UNKNOWN' in prerequisites or not any(flag is True for flag in conditions):
            status = 'INSUFFICIENT_INFORMATION'
        else:
            status = 'POTENTIAL_REVIEW'
    return {'procedure_id': procedure['id'], 'rule_version': procedure['rule_version'],
            'result': status, 'municipal_disposition': None, 'publication': 'BLOCKED'}
