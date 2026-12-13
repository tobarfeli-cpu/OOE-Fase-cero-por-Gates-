"""Configurable experimental applicability and evidence coverage, read-only."""
from dataclasses import dataclass
from datetime import date

from w05_progressive_adapter import iso_date, research_key

NATURES = {'CLEARANCE', 'TECHNICAL_REQUIREMENT', 'INTERNAL_QA', 'INFORMATION_REQUIREMENT', 'SPECIALIZED_STUDY'}


@dataclass(frozen=True)
class Condition:
    field: str
    equals: object = True

    def evaluate(self, facts):
        value = facts.get(self.field)
        return None if value is None else type(value) is type(self.equals) and value == self.equals


@dataclass(frozen=True)
class Rule:
    rule_id: str
    version: str
    nature: str
    subject: str
    conditions: tuple[Condition, ...]
    evidence_ids: tuple[str, ...] = ()
    exceptions: tuple[Condition, ...] = ()
    dependencies: tuple[str, ...] = ()
    agency: str = ''
    priority: int = 2

    def __post_init__(self):
        if not self.rule_id or not self.version or self.nature not in NATURES or not self.conditions:
            raise ValueError('A versioned rule needs a subject, nature, and explicit conditions')
        if not self.subject or self.priority not in range(1, 6):
            raise ValueError('A rule needs a subject and a valid priority')


def audit_evidence(rows, *, cutoff: date, relevance, review_revision=''):
    """Inventory each row. Relevance is a reviewed/explicit input, never a status inference."""
    if len({row['Evidence ID'] for row in rows}) != len(rows):
        raise ValueError('Evidence Register contains duplicate identifiers')
    result = {}
    for row in rows:
        key = row['Evidence ID']
        status = row.get('Status', '')
        state = status.strip().casefold()
        finding = row.get('Parcel finding / result', '').strip()
        reference = (row.get('File / path') or row.get('Starter / actual URL') or '').strip()
        consulted = iso_date(row.get('Access date'))
        effective = iso_date(row.get('Effective date'))
        expiry = iso_date(row.get('Valid until'))
        on = cutoff.isoformat()
        expired = state == 'expired' or bool(expiry and expiry < on)
        conflicts = state in {'conflicting', 'conflict', 'contradictorio'}
        availability = bool(finding)
        tagged = relevance.get(key, {})
        scope = tagged.get('relevance', 'UNASSESSED')
        if scope not in ('RELEVANT', 'NOT_RELEVANT', 'UNASSESSED'):
            raise ValueError('Invalid contextual relevance')
        quality = 'VERIFIED_AS_RECORDED' if state == 'verified' else 'DOCUMENTARY' if availability else 'UNESTABLISHED'
        dates_compatible = bool(consulted and consulted <= on and (not effective or effective <= on)
                                and (not row.get('Valid until') or expiry)
                                and (not row.get('Effective date') or effective))
        flags = set()
        if expired:
            flags.add('EXPIRED')
        if conflicts:
            flags.add('CONFLICTING')
        if scope == 'NOT_RELEVANT':
            flags.add('NOT_RELEVANT')
        if not availability:
            flags.add('MISSING')
        if tagged.get('specialized'):
            flags.add('REQUIRES_SPECIALIZED_RESEARCH')
        eligible = (scope == 'RELEVANT' and availability and bool(reference) and dates_compatible
                    and not conflicts and not expired and (
                        (state == 'verified' and tagged.get('sufficient') is True)
                        or tagged.get('contextual_reuse') is True))
        sufficient = eligible and state == 'verified' and tagged.get('sufficient') is True
        if eligible:
            flags.add('REUSABLE' if sufficient else 'PARTIALLY_REUSABLE')
        elif availability and not conflicts and scope != 'NOT_RELEVANT':
            flags.add('PARTIALLY_REUSABLE')
        result[key] = {
            'id': key, 'location': row['location'], 'revision': review_revision,
            'category': row.get('Category', ''), 'item': row.get('Required evidence / Item', ''),
            'source_status': status, 'found': availability, 'reference': reference, 'finding': finding,
            'consulted': consulted, 'effective': effective, 'valid_until': expiry,
            'validity': 'EXPIRED' if expired else 'DATED_NO_EXPIRY_RECORD' if dates_compatible and not expiry
                        else 'DATED_VALID' if dates_compatible else 'UNKNOWN_OR_FUTURE',
            'quality': quality, 'relevance': scope, 'sufficient': sufficient, 'eligible': eligible,
            'classifications': sorted(flags), 'agency': tagged.get('agency', '') or row.get('Expected authority', ''),
            'decision': tagged.get('decision', 'Preliminary review only' if availability else ''),
            'missing': tagged.get('missing', '') or row.get('Next action', ''),
            'reason': tagged.get('reason', 'Relevance requires scope review.'),
        }
    return result


def _official_match(document, rule, context):
    return bool(document and document.get('verified') is True and document.get('source')
                and document.get('document_id') and document.get('disposition') in {'required', 'approved'}
                and rule.agency and context.get('project') and context.get('jurisdiction')
                and context.get('scope') and document.get('rule_id') == rule.rule_id
                and document.get('agency') == rule.agency
                and all(document.get(key) == context[key] for key in ('project', 'jurisdiction', 'scope')))


def evaluate_rules(rules, *, facts, context, audit, dispositions=None, test_only=False):
    if not test_only:
        raise ValueError('TEST_ONLY must be explicit')
    results = {}
    dispositions = dispositions or {}
    for rule in rules:
        if rule.rule_id in results:
            raise ValueError('Duplicate rule ID')
        condition_results = {c.field: c.evaluate(facts) for c in rule.conditions}
        exception_results = {c.field: c.evaluate(facts) for c in rule.exceptions}
        missing_dependencies = [name for name in rule.dependencies if facts.get(name) is not True]
        used = [key for key in rule.evidence_ids if audit.get(key, {}).get('eligible')]
        available = [audit[key] for key in rule.evidence_ids if key in audit]
        official = _official_match(dispositions.get(rule.rule_id), rule, context)
        if True in exception_results.values() or False in condition_results.values():
            applicability = 'VERIFICATION_REQUIRED' if official else 'NOT_APPLICABLE'
        elif (None in condition_results.values() or None in exception_results.values()
              or not all(context.get(k) for k in ('project', 'jurisdiction', 'scope'))):
            applicability = 'INSUFFICIENT_INFORMATION'
        elif missing_dependencies or any('CONFLICTING' in e['classifications'] for e in available):
            applicability = 'VERIFICATION_REQUIRED'
        elif official and rule.nature == 'CLEARANCE':
            applicability = 'CONFIRMED'
        else:
            applicability = 'POTENTIAL' if rule.nature == 'CLEARANCE' else 'VERIFICATION_REQUIRED'
        if applicability == 'NOT_APPLICABLE':
            action = 'NO_ACTION'
        elif any('EXPIRED' in e['classifications'] for e in available):
            action = 'UPDATE_EVIDENCE'
        elif applicability == 'INSUFFICIENT_INFORMATION':
            action = 'REQUEST_INFORMATION'
        elif applicability == 'CONFIRMED':
            action = 'NO_ACTION' if dispositions[rule.rule_id]['disposition'] == 'approved' else 'PREPARE_CLEARANCE'
        elif rule.nature in {'CLEARANCE', 'SPECIALIZED_STUDY'}:
            action = 'RESEARCH_APPLICABILITY'
        else:
            action = 'REUSE_EVIDENCE' if used else 'REQUEST_INFORMATION'
        results[rule.rule_id] = {
            'rule_id': rule.rule_id, 'version': rule.version, 'nature': rule.nature, 'subject': rule.subject,
            'agency': rule.agency, 'applicability': applicability, 'action': action, 'priority': rule.priority,
            'management': ('APPROVED' if applicability == 'CONFIRMED' and dispositions[rule.rule_id]['disposition'] == 'approved'
                           else 'WAITING_INFORMATION' if action == 'REQUEST_INFORMATION' else 'NOT_STARTED'),
            'conditions': condition_results, 'exceptions': exception_results, 'missing_dependencies': missing_dependencies,
            'reused_evidence': used, 'missing_or_limited': [k for k in rule.evidence_ids
                                                           if not audit.get(k, {}).get('sufficient')],
        }
    return {'publication': 'BLOCKED', 'mode': 'TEST_ONLY', 'results': results}


def coverage(audit, evaluation, *, registered, duplicates_avoided=0, duplicates_checked=0):
    entries = list(audit.values())
    relevant = [row for row in entries if row['relevance'] == 'RELEVANT']
    eligible = {row['id'] for row in relevant if row['eligible']}
    used = {key for row in evaluation['results'].values() for key in row['reused_evidence']}
    def rate(numerator, denominator):
        return {'numerator': numerator, 'denominator': denominator,
                'rate': numerator / denominator if denominator else None}
    return {
        'registered': registered, 'reviewed': len(entries),
        'available': sum(r['found'] for r in entries), 'relevant': len(relevant),
        'unknown_relevance': sum(r['relevance'] == 'UNASSESSED' for r in entries),
        'eligible': len(eligible), 'reused': len(eligible & used),
        'relevant_missing': sum(not r['found'] for r in relevant),
        'conflicting': sum('CONFLICTING' in r['classifications'] for r in entries),
        'specialized_proposals': sum(r['action'] == 'RESEARCH_APPLICABILITY'
                                     and r['nature'] in {'CLEARANCE', 'SPECIALIZED_STUDY'}
                                     for r in evaluation['results'].values()),
        'human_review': sum(r['applicability'] in {'VERIFICATION_REQUIRED', 'INSUFFICIENT_INFORMATION', 'POTENTIAL'}
                            for r in evaluation['results'].values()),
        'review_coverage': rate(len(entries), registered),
        'relevant_information': rate(sum(r['found'] for r in relevant), len(relevant)),
        'reuse_rate': rate(len(eligible & used), len(eligible)),
        'documentary_sufficiency': rate(sum(r['sufficient'] for r in relevant), len(relevant)),
        'duplicate_rate': rate(duplicates_avoided, duplicates_checked),
    }


def suppress_equivalent(proposed, pending):
    """Suppress only a fully traceable equivalent research request."""
    keys = {key for request in pending if (key := research_key(request)) is not None}
    return [item for item in proposed if research_key(item) not in keys]
