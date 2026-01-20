from __future__ import annotations

from ..models import PlanningStatus, Rule, RuleCategory, Severity, SiteInput


def _section_106_unclear(site_input: SiteInput) -> bool:
    status = (site_input.planning.section_106 or "").strip().lower()
    if not status:
        return False
    return status not in {"clear", "cleared", "resolved", "none"}


RULES: list[Rule] = [
    Rule(
        id="planning.fatal.refused",
        category=RuleCategory.PLANNING,
        severity=Severity.FATAL,
        predicate=lambda data: data.planning.planning_refused,
        issue="Planning permission has been explicitly refused.",
        action_required="Do not proceed without a successful appeal or new approval.",
        estimated_time="N/A",
        estimated_cost="N/A",
    ),
    Rule(
        id="planning.fatal.aonb_without_permission",
        category=RuleCategory.PLANNING,
        severity=Severity.FATAL,
        predicate=lambda data: data.planning.aonb and data.planning.status != PlanningStatus.GRANTED,
        issue="Site is in an Area of Outstanding Natural Beauty without permission.",
        action_required="Obtain planning approval or seek alternative sites.",
        estimated_time="N/A",
        estimated_cost="N/A",
    ),
    Rule(
        id="planning.fatal.tpo_without_approval",
        category=RuleCategory.PLANNING,
        severity=Severity.FATAL,
        predicate=lambda data: data.planning.tpo and data.planning.status != PlanningStatus.GRANTED,
        issue="Site is subject to a Tree Preservation Order without approval.",
        action_required="Secure TPO approval or revise plans.",
        estimated_time="N/A",
        estimated_cost="N/A",
    ),
    Rule(
        id="planning.fatal.agricultural_restriction",
        category=RuleCategory.PLANNING,
        severity=Severity.FATAL,
        predicate=lambda data: data.planning.agricultural_restriction,
        issue="Agricultural occupancy restriction with no removal plan.",
        action_required="Remove restriction or do not proceed.",
        estimated_time="N/A",
        estimated_cost="N/A",
    ),
    Rule(
        id="planning.gating.pending",
        category=RuleCategory.PLANNING,
        severity=Severity.GATING,
        predicate=lambda data: data.planning.status == PlanningStatus.PENDING,
        issue="Planning permission is still pending.",
        action_required="Wait for planning decision or secure approval before applying for finance.",
        estimated_time="8-12 weeks",
        estimated_cost="N/A",
    ),
    Rule(
        id="planning.gating.none",
        category=RuleCategory.PLANNING,
        severity=Severity.GATING,
        predicate=lambda data: data.planning.status == PlanningStatus.NONE,
        issue="No planning permission in place.",
        action_required="Submit a planning application and secure approval.",
        estimated_time="8-12 weeks",
        estimated_cost="£500-£2000",
    ),
    Rule(
        id="planning.gating.conditions_unknown",
        category=RuleCategory.PLANNING,
        severity=Severity.GATING,
        predicate=lambda data: bool(data.planning.conditions),
        issue="Planning conditions exist but discharge status is UNKNOWN.",
        action_required="Confirm discharge status for all planning conditions.",
        estimated_time="2-6 weeks",
        estimated_cost="£300-£1000",
        confidence_penalty=10,
    ),
    Rule(
        id="planning.gating.unknown",
        category=RuleCategory.PLANNING,
        severity=Severity.GATING,
        predicate=lambda data: data.planning.status == PlanningStatus.UNKNOWN,
        issue="Planning status is UNKNOWN.",
        action_required="Confirm the current planning status with the local authority.",
        estimated_time="1-2 weeks",
        estimated_cost="£0-£200",
        confidence_penalty=15,
    ),
    Rule(
        id="planning.fixable.section106",
        category=RuleCategory.PLANNING,
        severity=Severity.FIXABLE,
        predicate=_section_106_unclear,
        issue="Section 106 obligations require clarification.",
        action_required="Review Section 106 requirements with a planning consultant.",
        estimated_time="2-4 weeks",
        estimated_cost="£500-£1500",
    ),
]
