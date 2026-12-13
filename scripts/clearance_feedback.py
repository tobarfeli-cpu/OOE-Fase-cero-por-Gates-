"""Adaptive research and proposed Property Brief feedback. No I/O or publication."""
from dataclasses import dataclass
from hashlib import sha256
from json import dumps

from w05_progressive_adapter import research_key

DOMAINS = ('identity', 'planning', 'existing', 'structure', 'historic', 'fire',
           'flood', 'geotechnical', 'drainage', 'utilities', 'title', 'demolition')
OWNERS = {
    'identity': 'PROPERTY_BRIEF_RESEARCH', 'planning': 'CLEARANCE_AGENT_RESEARCH',
    'existing': 'PROPERTY_BRIEF_RESEARCH', 'structure': 'STRUCTURAL_ENGINEERING',
    'historic': 'CLEARANCE_AGENT_RESEARCH', 'fire': 'CLEARANCE_AGENT_RESEARCH',
    'flood': 'SPECIALIZED_CONSULTANT', 'geotechnical': 'SPECIALIZED_CONSULTANT',
    'drainage': 'CIVIL_ENGINEERING', 'utilities': 'CLEARANCE_AGENT_RESEARCH',
    'title': 'SURVEYOR', 'demolition': 'ARCHITECTURE',
}
RESPONSIBILITIES = frozenset(OWNERS.values()) | {'PROJECT_COORDINATOR', 'OWNER_CLIENT', 'PUBLIC_AGENCY'}
STAGES = {
    1: 'Viabilidad', 2: 'Antes de diseño', 3: 'Submittal',
    4: 'Emisión del permiso', 5: 'Construcción y cierre',
}
LEVELS = {1: 'Identificación predial', 2: 'Investigación según alcance',
          3: 'Investigación especializada', 4: 'Confirmación oficial'}


@dataclass(frozen=True)
class Scope:
    structural: bool = False
    conversion: bool = False
    new_building: bool = False
    addition: bool = False
    demolition: bool = False
    new_units: int = 0
    lot_action: bool = False
    fire_recovery: bool = False
    interior: bool = False
    sb9: bool = False


def research_plan(scope, *, current=None, risks=None, official_domains=()):
    """Prioritize questions, not assumed municipal requirements."""
    current, risks = current or {}, risks or {}
    by_scope = {'existing'} if any((scope.interior, scope.conversion, scope.addition, scope.demolition,
                                     scope.structural, scope.fire_recovery)) else set()
    if scope.structural or scope.conversion or scope.addition or scope.new_building or scope.fire_recovery:
        by_scope.add('structure')
    if scope.conversion or scope.new_building or scope.addition or scope.lot_action or scope.new_units:
        by_scope.add('planning')
    if scope.new_building or scope.addition or scope.lot_action or scope.new_units:
        by_scope.add('drainage')
    if scope.new_building or scope.conversion or scope.new_units:
        by_scope.add('utilities')
    if scope.demolition:
        by_scope.add('demolition')
    if scope.lot_action or scope.sb9:
        by_scope.add('title')
    if scope.fire_recovery or scope.new_units > 1:
        by_scope.add('fire')
    result = []
    for domain in DOMAINS:
        if domain in official_domains:
            required, reason = 4, 'Falta determinación oficial específica para la decisión.'
        elif risks.get(domain):
            required, reason = 3, risks[domain]
        elif domain in by_scope:
            required, reason = 2, 'La intervención propuesta depende de esta condición.'
        elif domain == 'identity':
            required, reason = 1, 'Establecer predio y jurisdicción.'
        else:
            required, reason = 0, 'Sin disparador en el alcance evaluado; reabrir si cambia el predio o la obra.'
        owner = OWNERS[domain]
        result.append({'domain': domain, 'current': current.get(domain, 0), 'required': required,
                       'trigger': 'official' if required == 4 else 'risk' if required == 3 else
                                  'scope' if required == 2 else 'identity' if required else 'none',
                       'reason': reason, 'decision': f'Determinar {domain}' if required else '',
                       'exit_criterion': ('Obtener y cotejar disposición escrita' if required == 4 else
                                          'Documentar condición, fuente y limitación' if required else ''),
                       'owner': owner, 'remaining': current.get(domain, 0) < required})
    return result


def decision_support(*, finding=False, documented=False, risk=False, investigation_trigger=False,
                     applicability_verified=False, preparation_basis=False, official_requirement=False,
                     approval_record=False):
    """Independent levels A–G. A map or lead cannot silently escalate to an approval."""
    return {
        'A': bool(finding and documented),
        'B': bool(finding and documented and risk),
        'C': bool(documented and investigation_trigger),
        'D': bool(finding and documented and applicability_verified),
        'E': bool(documented and preparation_basis),
        'F': bool(documented and official_requirement),
        'G': bool(documented and approval_record),
    }


@dataclass(frozen=True)
class Gap:
    project: str
    evidence: str
    subject: str
    available: str
    reason: str
    decision: str
    consequence: str
    source: str
    owner: str
    priority: int
    closure: str
    dependencies: tuple[str, ...] = ()
    existing_request: str = ''
    user_input_needed: bool = False
    blocking: bool = False
    identity: dict | None = None


def proposed_feedback(gaps, existing=(), *, test_only=False):
    """Propose follow-up without creating or sending any operational request."""
    if not test_only:
        raise ValueError('TEST_ONLY must be explicit')
    pending = {(item.get('project'), item.get('request')): item for item in existing
               if item.get('request') and item.get('status') in {'OPEN', 'PENDING', 'IN_PROGRESS'}}
    exact = {key: item for item in pending.values() if (key := research_key(item)) is not None}
    ordered = sorted(gaps, key=lambda gap: (gap.priority, not gap.blocking,
                                            (gap.project, gap.existing_request) not in pending,
                                            gap.project, gap.evidence, gap.subject))
    proposals = {}
    for gap in ordered:
        if gap.owner not in RESPONSIBILITIES or gap.priority not in STAGES:
            raise ValueError('Unknown responsibility or priority')
        previous = pending.get((gap.project, gap.existing_request))
        if previous is None and gap.identity:
            identity = research_key(gap.identity)
            if identity is not None and gap.identity.get('project') == gap.project:
                previous = exact.get(identity)
        signature = (gap.project, gap.evidence, gap.subject, gap.decision, dumps(gap.identity, sort_keys=True))
        key = signature if previous is None else ('existing', gap.project, previous['request'])
        if key in proposals:
            item = proposals[key]
            item['evidence_ids'] = list(dict.fromkeys([*item['evidence_ids'], gap.evidence]))
            item['dependent_decisions'] = list(dict.fromkeys([*item['dependent_decisions'], gap.decision]))
            item['dependencies'] = list(dict.fromkeys([*item['dependencies'], *gap.dependencies]))
            continue
        identifier = previous['request'] if previous else 'TEST-'+sha256(dumps(signature).encode()).hexdigest()[:20]
        proposals[key] = {
            'id': identifier, 'project': gap.project, 'evidence_ids': [gap.evidence],
            'information_required': gap.subject, 'information_available': gap.available,
            'reason': gap.reason, 'blocked_decision': gap.decision, 'dependent_decisions': [gap.decision], 'consequence': gap.consequence,
            'source': gap.source, 'owner': gap.owner, 'priority': gap.priority,
            'moment': STAGES[gap.priority], 'closure': gap.closure, 'dependencies': list(gap.dependencies),
            'existing_request': previous['request'] if previous else gap.existing_request,
            'blocking': gap.blocking, 'requires_user': gap.user_input_needed,
            'status': 'REUSE_EXISTING_REQUEST' if previous else 'PROPOSED_TEST_ONLY',
        }
    actions = list(proposals.values())
    return {'publication': 'BLOCKED', 'mode': 'TEST_ONLY', 'actions': actions,
            'active_user_question': next((x['id'] for x in actions if x['requires_user']), None)}
