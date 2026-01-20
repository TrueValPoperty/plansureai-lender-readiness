from __future__ import annotations

from ..models import (
    AccessRights,
    ContaminationRisk,
    FloodZone,
    GroundConditions,
    Rule,
    RuleCategory,
    Severity,
    SiteInput,
)


RULES: list[Rule] = [
    Rule(
        id="land.fatal.no_access",
        category=RuleCategory.LAND,
        severity=Severity.FATAL,
        predicate=lambda data: data.land.access_rights == AccessRights.NONE,
        issue="No legal access to the site.",
        action_required="Secure legal access rights before proceeding.",
        estimated_time="4-12 weeks",
        estimated_cost="£1000-£5000",
    ),
    Rule(
        id="land.fatal.high_contamination_no_plan",
        category=RuleCategory.LAND,
        severity=Severity.FATAL,
        predicate=lambda data: data.land.contamination_risk == ContaminationRisk.HIGH
        and not data.land.remediation_plan,
        issue="High contamination risk with no remediation plan.",
        action_required="Commission remediation plan and reassess viability.",
        estimated_time="8-16 weeks",
        estimated_cost="£5000-£25000",
    ),
    Rule(
        id="land.fatal.flood_zone_3",
        category=RuleCategory.LAND,
        severity=Severity.FATAL,
        predicate=lambda data: data.land.flood_zone == FloodZone.THREE,
        issue="Site is in Flood Zone 3.",
        action_required=(
            "Residential builds in Flood Zone 3 are rejected by most lenders; "
            "consider alternative sites or non-residential use."
        ),
        estimated_time="N/A",
        estimated_cost="N/A",
    ),
    Rule(
        id="land.gating.ownership_unconfirmed",
        category=RuleCategory.LAND,
        severity=Severity.GATING,
        predicate=lambda data: not data.land.ownership_confirmed,
        issue="Ownership not confirmed.",
        action_required="Provide proof of ownership and title documentation.",
        estimated_time="2-4 weeks",
        estimated_cost="£200-£1000",
    ),
    Rule(
        id="land.gating.title_missing",
        category=RuleCategory.LAND,
        severity=Severity.GATING,
        predicate=lambda data: data.land.ownership_confirmed and not data.land.title_number,
        issue="Title number missing or unclear.",
        action_required="Obtain the title number from Land Registry.",
        estimated_time="1-2 weeks",
        estimated_cost="£50-£200",
    ),
    Rule(
        id="land.gating.access_unclear",
        category=RuleCategory.LAND,
        severity=Severity.GATING,
        predicate=lambda data: data.land.access_rights == AccessRights.UNCLEAR,
        issue="Access rights are unclear.",
        action_required="Clarify access rights via legal review.",
        estimated_time="2-4 weeks",
        estimated_cost="£300-£1200",
    ),
    Rule(
        id="land.gating.ground_conditions_unknown",
        category=RuleCategory.LAND,
        severity=Severity.GATING,
        predicate=lambda data: data.land.ground_conditions == GroundConditions.UNKNOWN,
        issue="Ground conditions are UNKNOWN.",
        action_required="Commission a ground conditions survey.",
        estimated_time="3-6 weeks",
        estimated_cost="£800-£2000",
        confidence_penalty=15,
    ),
    Rule(
        id="land.fixable.flood_zone_2",
        category=RuleCategory.LAND,
        severity=Severity.FIXABLE,
        predicate=lambda data: data.land.flood_zone == FloodZone.TWO
        and not data.land.flood_mitigation,
        issue="Site is in Flood Zone 2 without mitigation evidence.",
        action_required="Provide flood mitigation evidence to lenders.",
        estimated_time="4-8 weeks",
        estimated_cost="£1000-£4000",
    ),
    Rule(
        id="land.fixable.contamination_medium",
        category=RuleCategory.LAND,
        severity=Severity.FIXABLE,
        predicate=lambda data: data.land.contamination_risk == ContaminationRisk.MEDIUM,
        issue="Medium contamination risk requires survey.",
        action_required="Commission a contamination survey and mitigation plan.",
        estimated_time="4-6 weeks",
        estimated_cost="£1500-£5000",
    ),
]
