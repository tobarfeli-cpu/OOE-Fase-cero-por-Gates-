"""Local TEST_ONLY processing of Property Brief evidence references."""
from dataclasses import asdict, dataclass, field
from datetime import date
from hashlib import sha256
from json import dumps
from time import perf_counter
from typing import Any

VERSION = '1.0'
EVENTS = {
    'PROJECT_INTAKE_RECEIVED', 'JURISDICTION_VERIFIED', 'PARCEL_VERIFIED',
    'ZONING_UPDATED', 'HAZARDS_UPDATED', 'EXISTING_CONDITIONS_UPDATED',
    'PERMIT_HISTORY_UPDATED', 'SCOPE_UPDATED', 'EVIDENCE_UPDATED', 'PROPERTY_BRIEF_REVISED',
}
STATES = {'VERIFIED', 'PENDING', 'UNKNOWN', 'CONFLICTING', 'EXPIRED', 'NOT_APPLICABLE'}
REUSE = 'REUSE_EXISTING_EVIDENCE'
REQUEST = 'REQUEST_MISSING_INFORMATION'
REFRESH = 'REFRESH_EXPIRED_EVIDENCE'
CONFLICT = 'RESOLVE_CONFLICT'
RESEARCH = 'SPECIALIZED_RESEARCH_REQUIRED'


@dataclass(frozen=True)
class Evidence:
    project_id: str
    evidence_id: str | None
    category: str
    field: str
    value: Any
    state: str
    source: str = ''
    reference: str = ''
    document: str = ''
    page: str = ''
    consulted_on: str | None = None
    effective_on: str | None = None
    valid_until: str | None = None
    unit: str | None = None
    researcher: str = ''
    source_revision: str = ''
    dependencies: tuple[str, ...] = ()
    consumers: tuple[str, ...] = ()
    update_reason: str = ''
    applicability: dict = field(default_factory=dict)
    sufficient: bool = False

    def __post_init__(self):
        if self.state not in STATES or not self.project_id or not self.field:
            raise ValueError('Invalid evidence state or identity')
        for key in ('consulted_on', 'effective_on', 'valid_until'):
            value = getattr(self, key)
            if value is not None and date.fromisoformat(value).isoformat() != value:
                raise ValueError('Evidence dates must use YYYY-MM-DD')
        if self.effective_on and self.valid_until and self.effective_on > self.valid_until:
            raise ValueError('Invalid evidence validity range')


@dataclass(frozen=True)
class Rule:
    clearance_id: str
    agency: str
    procedure: str
    property_fields: tuple[str, ...]
    trigger_field: str
    trigger_value: Any
    specialized_fields: tuple[str, ...] = ()
    context_dependencies: tuple[str, ...] = ('apn', 'jurisdiction', 'scope')
    permit_id: str | None = None
    official_source: str | None = None
    owner: str = 'Project Coordinator'
    priority: int = 2
    dependencies: tuple[str, ...] = ()
    documents: tuple[str, ...] = ()
    documented_cost: dict | None = None
    documented_time: dict | None = None
    design_impact: str = ''

    def __post_init__(self):
        fields = self.property_fields + self.specialized_fields
        if self.trigger_field not in self.property_fields or len(set(fields)) != len(fields):
            raise ValueError('Trigger must be a unique declared property input')


@dataclass(frozen=True)
class Event:
    event_id: str
    kind: str
    project_id: str
    revision: str
    reason: str
    context_updates: dict = field(default_factory=dict)
    evidence_updates: dict[str, tuple[Evidence, ...]] = field(default_factory=dict)


def _key(value):
    return dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def decide(project_id, context, records, cutoff, *, specialized=False):
    candidates = []
    pending = False
    expired = False
    conflict = False
    for item in records:
        if item.project_id != project_id or any(
                key not in context or context[key] != value for key, value in item.applicability.items()):
            continue
        if any(not context.get(key) or key not in item.applicability for key in item.dependencies):
            continue
        if item.state == 'CONFLICTING':
            conflict = True
        elif item.state == 'PENDING':
            pending = True
        elif item.state == 'EXPIRED' or (item.valid_until and item.valid_until < cutoff):
            expired = True
        elif (item.state in {'VERIFIED', 'NOT_APPLICABLE'} and item.sufficient and item.evidence_id
              and item.source and item.source_revision and (item.reference or item.document)
              and item.consulted_on and item.consulted_on <= cutoff
              and (not item.effective_on or item.effective_on <= cutoff)
              and (item.value is not None if item.state == 'VERIFIED' else bool(item.update_reason))):
            candidates.append(item)
    if conflict or len({_key([x.state, x.value, x.unit]) for x in candidates}) > 1:
        return CONFLICT, 'Las fuentes aplicables discrepan o están marcadas en conflicto.', [], pending, None
    if candidates:
        return REUSE, 'Evidencia suficiente y aplicable al proyecto en la fecha de corte.', sorted({
            x.evidence_id for x in candidates}), False, candidates[0]
    if pending:
        return REQUEST, 'La investigación ya está pendiente. Reutilizar la solicitud existente.', [], True, None
    if expired:
        return REFRESH, 'La evidencia aplicable venció y requiere actualización.', [], pending, None
    if specialized:
        return RESEARCH, 'Las condiciones preliminares justifican verificar el trámite con una fuente oficial.', [], False, None
    return REQUEST, 'Falta evidencia general suficiente, vigente y aplicable.', [], False, None


def _evaluate(rule, project_id, context, evidence, cutoff, revision):
    decisions, selected = {}, {}
    for name in rule.property_fields:
        action, reason, ids, pending, record = decide(project_id, context, evidence.get(name, ()), cutoff)
        decisions[name] = {'decision': action, 'reason': reason, 'evidence_ids': ids, 'already_pending': pending}
        selected[name] = record
    for name in rule.context_dependencies:
        if not context.get(name) and name not in decisions:
            decisions[name] = {'decision': REQUEST, 'reason': 'Falta el dato de contexto del Property Brief.',
                               'evidence_ids': [], 'already_pending': False}
    trigger = selected[rule.trigger_field]
    known = all(selected.values()) and all(context.get(key) for key in rule.context_dependencies)
    if trigger and all(context.get(key) for key in rule.context_dependencies) and (trigger.state == 'NOT_APPLICABLE' or _key(trigger.value) != _key(rule.trigger_value)):
        applicability = 'PRELIMINARILY_NOT_APPLICABLE'
    elif not known:
        applicability = 'INSUFFICIENT_INFORMATION'
    else:
        applicability = 'POTENTIAL'
        for name in rule.specialized_fields:
            action, reason, ids, pending, _ = decide(
                project_id, context, evidence.get(name, ()), cutoff, specialized=True)
            decisions[name] = {'decision': action, 'reason': reason, 'evidence_ids': ids, 'already_pending': pending}
    return {
        'clearance_id': rule.clearance_id, 'project_id': project_id, 'permit_id': rule.permit_id,
        'jurisdiction': context.get('jurisdiction'), 'agency': rule.agency, 'procedure': rule.procedure,
        'trigger': {'field': rule.trigger_field, 'value': rule.trigger_value}, 'revision': revision,
        'reused_evidence': sorted({i for d in decisions.values() for i in d['evidence_ids']}),
        'missing_evidence': sorted(k for k, d in decisions.items() if d['decision'] != REUSE),
        'specialized_research': sorted(k for k in rule.specialized_fields
                                       if k in decisions and decisions[k]['decision'] != REUSE),
        'rationale': {k: v['reason'] for k, v in decisions.items()}, 'official_source': rule.official_source,
        'applicability': applicability, 'management': 'DIAGNOSTIC_ONLY', 'approval': 'NOT_VERIFIED',
        'owner': rule.owner, 'priority': rule.priority, 'dependencies': list(rule.dependencies),
        'required_documents': list(rule.documents), 'documented_cost': rule.documented_cost,
        'documented_time': rule.documented_time, 'design_impact': rule.design_impact,
        'next_action': ('Review proposed actions' if any(d['decision'] != REUSE for d in decisions.values())
                        else 'Review applicability with the Project Coordinator'),
        'decisions': decisions,
    }


def process_event(event, rules, *, cutoff, previous=None, pending_requests=(), test_only=False):
    """Return a serializable diagnostic snapshot. No files, network, or requests are written."""
    if not test_only:
        raise ValueError('TEST_ONLY must be explicit')
    cutoff = date.fromisoformat(cutoff).isoformat()
    if event.kind not in EVENTS or not all((event.event_id, event.project_id, event.revision, event.reason)):
        raise ValueError('Invalid event')
    start = perf_counter()
    previous = previous or {}
    if previous and (previous['project_id'] != event.project_id or previous['contract_version'] != VERSION):
        raise ValueError('Snapshot project or contract mismatch')
    rules = tuple(rules)
    definitions = {rule.clearance_id: _key(asdict(rule)) for rule in rules}
    if len(definitions) != len(rules):
        raise ValueError('Duplicate clearance ID')
    event_key = _key(asdict(event))
    events = dict(previous.get('events', {}))
    event_signature = sha256(event_key.encode()).hexdigest()
    if event.event_id in events and events[event.event_id] != event_signature:
        raise ValueError('Event ID already used with different content')
    replay = event.event_id in events
    context = dict(previous.get('context', {}))
    evidence = {key: tuple(Evidence(**record) for record in values)
                for key, values in previous.get('evidence', {}).items()}
    old_context = context.copy()
    changed_fields = set()
    if not replay:
        context.update(event.context_updates)
        for key, items in event.evidence_updates.items():
            if any(item.field != key for item in items):
                raise ValueError('Evidence assigned to a different field')
            if _key([asdict(x) for x in items]) != _key([asdict(x) for x in evidence.get(key, ())]):
                changed_fields.add(key)
            evidence[key] = tuple(items)
        events[event.event_id] = event_signature
    changed_context = {key for key in old_context.keys() | context.keys()
                       if old_context.get(key) != context.get(key)}
    if changed_context:
        changed_fields.update(key for key, items in evidence.items()
                              if any(changed_context.intersection((*x.dependencies, *x.applicability)) for x in items))
    old_cutoff = previous.get('cutoff', cutoff)
    dated_fields = {key for key, items in evidence.items() if any(
        (x.valid_until and (x.valid_until < old_cutoff) != (x.valid_until < cutoff))
        or any(bound and (bound <= old_cutoff) != (bound <= cutoff)
               for bound in (x.effective_on, x.consulted_on))
        for x in items)}
    old_results = previous.get('results', {})
    history = list(previous.get('history', []))
    results, evaluated = {}, []
    revision = previous.get('revision') if replay else event.revision
    for rule in rules:
        key = rule.clearance_id
        dependencies = set(rule.property_fields + rule.specialized_fields)
        changed = dependencies & (changed_fields | dated_fields)
        changed |= set(rule.context_dependencies) & changed_context
        if key not in old_results or definitions[key] != previous['rules'].get(key) or changed:
            results[key] = _evaluate(rule, event.project_id, context, evidence, cutoff, revision)
            evaluated.append(key)
            if key in old_results:
                history.append({'event_id': event.event_id, 'clearance_id': key, 'reason': event.reason,
                                'changed_dependencies': sorted(changed), 'status': 'REVIEW_REQUIRED',
                                'previous_result': old_results[key]})
        else:
            results[key] = old_results[key]
    for key in sorted(old_results.keys() - definitions.keys()):
        history.append({'event_id': event.event_id, 'clearance_id': key, 'reason': event.reason,
                        'changed_dependencies': ['rule removed'], 'status': 'REVIEW_REQUIRED',
                        'previous_result': old_results[key]})

    scope = {key: context.get(key) for key in ('apn', 'jurisdiction', 'scope')}
    existing = {item['field']: item for item in pending_requests
                if item.get('project_id') == event.project_id and item.get('context') == scope
                and item.get('status') in {'OPEN', 'PENDING', 'IN_PROGRESS'}}
    rule_by_id = {r.clearance_id: r for r in rules}
    proposed, suppressed = {}, 0
    evaluation_keys = set(evaluated)
    for key in results:
        result = results[key]
        if result['applicability'] == 'PRELIMINARILY_NOT_APPLICABLE':
            continue
        for name, decision in result['decisions'].items():
            if decision['decision'] == REUSE:
                continue
            if name in existing or decision['already_pending']:
                suppressed += key in evaluation_keys
                continue
            if name in proposed:
                proposed[name]['clearances'].append(key)
                proposed[name]['priority'] = min(proposed[name]['priority'], result['priority'])
                if name not in rule_by_id[key].specialized_fields:
                    proposed[name]['route'] = 'Property Brief / Coordinator'
                suppressed += key in evaluation_keys
                continue
            rule = rule_by_id[key]
            proposed[name] = {
                'request_id': 'TEST-' + sha256(_key([event.project_id, scope, name]).encode()).hexdigest()[:20],
                'project_id': event.project_id, 'field': name, 'context': scope,
                'reason': decision['reason'], 'clearances': [key], 'expected_evidence': name,
                'blocked_decision': result['applicability'], 'priority': result['priority'],
                'suggested_owner': result['owner'], 'recommended_source': result['official_source'],
                'status': 'PROPOSED_TEST_ONLY',
                'route': 'Internal research' if name in rule.specialized_fields else 'Property Brief / Coordinator',
                'requires_user': name == 'scope' and not context.get('scope'),
            }
    requests = sorted(proposed.values(), key=lambda item: (item['priority'], item['field']))
    studied = [d for key in evaluated for d in results[key]['decisions'].values()]
    available = {item.evidence_id for items in evidence.values() for item in items
                 if item.project_id == event.project_id and item.evidence_id}
    reused = {i for d in studied for i in d['evidence_ids']}
    new_research = sum(any(results[key]['decisions'].get(item['field'], {}).get('decision') == RESEARCH
                           for key in evaluated if key in item['clearances']) for item in requests)
    return {
        'contract_version': VERSION, 'mode': 'TEST_ONLY', 'publication': 'BLOCKED', 'project_id': event.project_id,
        'revision': revision, 'cutoff': cutoff, 'context': context, 'events': events, 'rules': definitions,
        'evidence': {k: [asdict(x) for x in v] for k, v in evidence.items()}, 'results': results,
        'history': history, 'requests': requests,
        'event_history': previous.get('event_history', []) + ([] if replay else [{
            'event_id': event.event_id, 'kind': event.kind, 'revision': event.revision,
            'reason': event.reason, 'changed_fields': sorted(changed_fields),
            'changed_context': sorted(changed_context),
        }]),
        'active_user_request': next((r['request_id'] for r in requests if r['requires_user']), None),
        'evaluated_rules': evaluated,
        'metrics': {
            'evidence_available': len(available),
            'evidence_reused': {'numerator': len(reused), 'denominator': len(available)},
            'new_specialized_research': {'numerator': new_research, 'denominator': len(requests)},
            'duplicate_research_avoided': {'numerator': sum(d['decision'] == REUSE for d in studied)
                                           + suppressed if evaluated else 0,
                                           'denominator': len(studied)},
            'requests_pending': {'numerator': len(existing), 'denominator': len(existing) + len(requests)},
            'refresh_checks': {'numerator': sum(d['decision'] == REFRESH for d in studied), 'denominator': len(studied)},
            'rules_evaluated': {'numerator': len(evaluated), 'denominator': len(rules)},
            'rules_preserved': {'numerator': len(rules) - len(evaluated), 'denominator': len(rules)},
            'traceable_results': {'numerator': sum(bool(r['revision'] and r['rationale']) for r in results.values()),
                                  'denominator': len(results)},
            'processing_ms': round((perf_counter() - start) * 1000, 3),
        },
    }
