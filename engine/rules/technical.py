from __future__ import annotations

from ..models import DrawingsSet, Rule, RuleCategory, Severity, SiteInput


def _cost_plan_stale(site_input: SiteInput) -> bool:
    age_months = site_input.technical.cost_plan_age_months
    return isinstance(age_months, (int, float)) and age_months > 12


def _drawings_incomplete(site_input: SiteInput) -> bool:
    return not site_input.technical.drawings_complete


RULES: list[Rule] = [
    Rule(
        id="technical.gating.no_cost_plan",
        category=RuleCategory.TECHNICAL,
        severity=Severity.GATING,
        predicate=lambda data: not data.technical.cost_plan_exists,
        issue="No cost plan provided.",
        action_required="Prepare a detailed cost plan.",
        estimated_time="1-2 weeks",
        estimated_cost="£500-£1200",
    ),
    Rule(
        id="technical.gating.cost_plan_not_professional",
        category=RuleCategory.TECHNICAL,
        severity=Severity.GATING,
        predicate=lambda data: data.technical.cost_plan_exists
        and data.technical.cost_plan_professional is False,
        issue="Cost plan is not professionally prepared.",
        action_required="Hire a quantity surveyor to prepare a professional cost plan.",
        estimated_time="1-2 weeks",
        estimated_cost="£500-£1200",
    ),
    Rule(
        id="technical.gating.drawings_none",
        category=RuleCategory.TECHNICAL,
        severity=Severity.GATING,
        predicate=lambda data: data.technical.drawings_set == DrawingsSet.NONE,
        issue="No drawings set provided.",
        action_required="Provide a full set of architectural drawings.",
        estimated_time="2-6 weeks",
        estimated_cost="£1500-£5000",
    ),
    Rule(
        id="technical.gating.drawings_partial",
        category=RuleCategory.TECHNICAL,
        severity=Severity.GATING,
        predicate=lambda data: data.technical.drawings_set == DrawingsSet.PARTIAL,
        issue="Drawings set is partial.",
        action_required="Complete the drawing package with missing plans and elevations.",
        estimated_time="2-4 weeks",
        estimated_cost="£800-£3000",
    ),
    Rule(
        id="technical.gating.no_spec_document",
        category=RuleCategory.TECHNICAL,
        severity=Severity.GATING,
        predicate=lambda data: not data.technical.spec_document,
        issue="No specification document provided.",
        action_required="Prepare a detailed specification document.",
        estimated_time="1-3 weeks",
        estimated_cost="£500-£2000",
    ),
    Rule(
        id="technical.fixable.cost_plan_stale",
        category=RuleCategory.TECHNICAL,
        severity=Severity.FIXABLE,
        predicate=_cost_plan_stale,
        issue="Cost plan is older than 12 months.",
        action_required="Update the cost plan to reflect current pricing.",
        estimated_time="1-2 weeks",
        estimated_cost="£300-£800",
    ),
    Rule(
        id="technical.fixable.drawings_incomplete",
        category=RuleCategory.TECHNICAL,
        severity=Severity.FIXABLE,
        predicate=_drawings_incomplete,
        issue="Drawings are incomplete (missing elevations/site plan).",
        action_required="Supply missing drawings and supporting documents.",
        estimated_time="1-3 weeks",
        estimated_cost="£500-£1500",
    ),
]
