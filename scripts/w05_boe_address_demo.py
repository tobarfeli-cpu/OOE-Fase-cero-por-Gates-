"""Run the LA-BOE-03 TEST_ONLY demonstration from a synthetic W05."""
import argparse
from datetime import date
import json

from la_boe_catalog import load_catalog, simulate
from w05_progressive_adapter import Use, project_evidence, read_property_brief


USES = (
    Use('csw_item_present', 'SIM-CSW-03'),
    Use('residential_addition_or_alteration_with_extra_units', 'SIM-SCOPE'),
    Use('new_or_unrecognized_address', 'SIM-ADDRESS'),
)


def diagnose_address(path, cutoff, *, test_only=False):
    if test_only is not True:
        raise ValueError('TEST_ONLY must be explicit')
    view = read_property_brief(path, cutoff, test_only=True)
    if not view['project'].startswith('SYNTHETIC-BOE-'):
        raise ValueError('A synthetic BOE demonstration workbook is required')
    errors = view['errors'] + view['adapter_errors'] + view['reconciliation_errors']
    if errors:
        raise ValueError(f'Invalid synthetic W05: {errors}')

    catalog = load_catalog()
    procedure = next(item for item in catalog['procedures'] if item['id'] == 'LA-BOE-03')
    projected, trace = project_evidence(view, USES)
    facts = {}
    for use in USES:
        records = projected.get(use.field, [])
        if any(record.state == 'CONFLICTING' for record in records):
            facts[use.field] = 'CONFLICTING'
        elif len(records) == 1:
            record = records[0]
            # The fixture contract uses explicit Yes/No findings with a reference.
            if record.state == 'VERIFIED' and record.sufficient:
                facts[use.field] = {'yes': True, 'no': False}.get(record.value.casefold())

    outcome = simulate(procedure, view['context']['jurisdiction'] or None, facts, test_only=True)
    missing = [use.field for use in USES if facts.get(use.field) is None]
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
            'POTENTIAL_REVIEW': 'El CSW sintético registra el ítem 03 y la evidencia cumple una condición de revisión.',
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
    args = parser.parse_args()
    print(json.dumps(diagnose_address(args.workbook, args.cutoff, test_only=args.test_only), indent=2))


if __name__ == '__main__':
    main()
