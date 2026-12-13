"""Run LA-BOE-03 and LA-BOE-04 TEST_ONLY demonstrations from synthetic W05s."""
import argparse
from datetime import date
import json

from la_boe_catalog import load_catalog, simulate
from w05_progressive_adapter import Use, project_evidence, read_property_brief


ADDRESS_USES = (
    Use('csw_item_present', 'SIM-CSW-03'),
    Use('residential_addition_or_alteration_with_extra_units', 'SIM-SCOPE'),
    Use('new_or_unrecognized_address', 'SIM-ADDRESS'),
)


DRAINAGE_USES = (
    Use('csw_item_present', 'SIM-CSW-04'),
    Use('proposed_roof_or_site_drainage_to_street', 'SIM-STREET-DRAINAGE'),
)


def diagnose_address(path, cutoff, *, test_only=False):
    return _diagnose(path, cutoff, 'LA-BOE-03', ADDRESS_USES, test_only=test_only)


def diagnose_street_drainage(path, cutoff, *, test_only=False):
    return _diagnose(path, cutoff, 'LA-BOE-04', DRAINAGE_USES, test_only=test_only)


def _diagnose(path, cutoff, procedure_id, uses, *, test_only):
    if test_only is not True:
        raise ValueError('TEST_ONLY must be explicit')
    view = read_property_brief(path, cutoff, test_only=True)
    if not view['project'].startswith('SYNTHETIC-BOE-'):
        raise ValueError('A synthetic BOE demonstration workbook is required')
    errors = view['errors'] + view['adapter_errors'] + view['reconciliation_errors']
    if errors:
        raise ValueError(f'Invalid synthetic W05: {errors}')

    catalog = load_catalog()
    procedure = next(item for item in catalog['procedures'] if item['id'] == procedure_id)
    projected, trace = project_evidence(view, uses, cutoff=cutoff.isoformat())
    facts = {}
    for use in uses:
        records = projected.get(use.field, [])
        if any(record.state == 'CONFLICTING' for record in records):
            facts[use.field] = 'CONFLICTING'
        elif len(records) == 1:
            record = records[0]
            # The fixture contract uses explicit Yes/No findings with a reference.
            if record.state == 'VERIFIED' and record.sufficient:
                facts[use.field] = {'yes': True, 'no': False}.get(record.value.casefold())

    outcome = simulate(procedure, view['context']['jurisdiction'] or None, facts, test_only=True)
    missing = [use.field for use in uses if facts.get(use.field) is None]
    return {
        **outcome,
        'mode': catalog['mode'],
        'project': view['project'],
        'w05_sha256': view['sha256'],
        'jurisdiction': view['context']['jurisdiction'],
        'facts': facts,
        'evidence_trace': trace,
        'missing_facts': missing,
        'justification': {
            'POTENTIAL_REVIEW': (f'El CSW sintético registra el ítem {procedure_id[-2:]} y la evidencia '
                                 'cumple una condición de revisión.'),
            'INSUFFICIENT_INFORMATION': 'Faltan datos verificados para completar la simulación.',
            'EXCLUDED_IN_SIMULATION': 'Los hechos registrados excluyen el caso en esta simulación.',
            'OUTSIDE_JURISDICTION': 'La jurisdicción registrada queda fuera del alcance de la ficha.',
            'VERIFICATION_REQUIRED': 'Se requiere resolver un dato contradictorio.',
            'HUMAN_REVIEW_REQUIRED': 'Se requiere revisión humana.',
        }[outcome['result']],
        'source': {'id': procedure['source_id'], 'url': procedure['source_url'],
                   'section': procedure['section']},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook')
    parser.add_argument('--cutoff', type=date.fromisoformat, required=True)
    parser.add_argument('--test-only', action='store_true', required=True)
    parser.add_argument('--procedure', choices=('LA-BOE-03', 'LA-BOE-04'), default='LA-BOE-03')
    args = parser.parse_args()
    diagnose = {'LA-BOE-03': diagnose_address, 'LA-BOE-04': diagnose_street_drainage}[args.procedure]
    print(json.dumps(diagnose(args.workbook, args.cutoff, test_only=args.test_only), indent=2))


if __name__ == '__main__':
    main()
