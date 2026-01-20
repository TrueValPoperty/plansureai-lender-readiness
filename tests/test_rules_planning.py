import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine.models import (
    AccessRights,
    ContaminationRisk,
    DrawingsSet,
    FloodZone,
    GroundConditions,
    PlanningDetails,
    PlanningStatus,
    SiteDetails,
    SiteInput,
    TechnicalDetails,
    FinancialDetails,
    LandDetails,
)
from engine.rules.planning import PLANNING_RULES


def _base_input() -> SiteInput:
    return SiteInput(
        site=SiteDetails(
            address="1 Test Street",
            postcode="SW1A 1AA",
            local_authority="Westminster",
        ),
        planning=PlanningDetails(
            status=PlanningStatus.GRANTED,
            reference="PP/123",
            conditions=[],
            restrictions=[],
            planning_refused=False,
            aonb=False,
            tpo=False,
            agricultural_restriction=False,
            section_106="none",
        ),
        land=LandDetails(
            ownership_confirmed=True,
            title_number="AB123",
            access_rights=AccessRights.CONFIRMED,
            contamination_risk=ContaminationRisk.LOW,
            flood_zone=FloodZone.ZONE_1,
            ground_conditions=GroundConditions.TESTED,
            remediation_plan=True,
            flood_mitigation=True,
        ),
        technical=TechnicalDetails(
            cost_plan_exists=True,
            cost_plan_professional=True,
            drawings_set=DrawingsSet.FULL,
            spec_document=True,
            cost_plan_age_months=6,
            drawings_complete=True,
        ),
        financial=FinancialDetails(
            budget_total=400000,
            equity_available=120000,
            income_verified=True,
            credit_check_passed=True,
            self_employed=False,
            trading_years=None,
            credit_score=700,
            debt_to_income_ratio=0.3,
        ),
    )


def _rule(rule_id: str):
    return next(rule for rule in PLANNING_RULES if rule.id == rule_id)


def test_planning_fatal_refused():
    data = _base_input()
    data.planning.planning_refused = True
    assert _rule("planning.fatal.refused").evaluate(data) is not None


def test_planning_fatal_aonb():
    data = _base_input()
    data.planning.aonb = True
    data.planning.status = PlanningStatus.PENDING
    assert _rule("planning.fatal.aonb_no_permission").evaluate(data) is not None


def test_planning_fatal_tpo():
    data = _base_input()
    data.planning.tpo = True
    data.planning.status = PlanningStatus.NONE
    assert _rule("planning.fatal.tpo_no_approval").evaluate(data) is not None


def test_planning_fatal_agricultural():
    data = _base_input()
    data.planning.agricultural_restriction = True
    assert _rule("planning.fatal.agricultural_restriction").evaluate(data) is not None


def test_planning_gating_pending():
    data = _base_input()
    data.planning.status = PlanningStatus.PENDING
    assert _rule("planning.gating.pending").evaluate(data) is not None


def test_planning_gating_none():
    data = _base_input()
    data.planning.status = PlanningStatus.NONE
    assert _rule("planning.gating.none").evaluate(data) is not None


def test_planning_gating_unknown():
    data = _base_input()
    data.planning.status = PlanningStatus.UNKNOWN
    assert _rule("planning.gating.unknown_status").evaluate(data) is not None


def test_planning_gating_conditions_unknown():
    data = _base_input()
    data.planning.conditions = ["materials approval"]
    assert _rule("planning.gating.conditions_unknown").evaluate(data) is not None


def test_planning_fixable_minor_conditions():
    data = _base_input()
    data.planning.conditions = ["materials"]
    assert _rule("planning.fixable.minor_conditions").evaluate(data) is not None


def test_planning_fixable_section_106():
    data = _base_input()
    data.planning.section_106 = "pending"
    assert _rule("planning.fixable.section_106_unclear").evaluate(data) is not None
