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
from engine.rules.technical import TECHNICAL_RULES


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
    return next(rule for rule in TECHNICAL_RULES if rule.id == rule_id)


def test_technical_gating_no_cost_plan():
    data = _base_input()
    data.technical.cost_plan_exists = False
    assert _rule("technical.gating.no_cost_plan").evaluate(data) is not None


def test_technical_gating_cost_plan_not_professional():
    data = _base_input()
    data.technical.cost_plan_professional = False
    assert _rule("technical.gating.cost_plan_not_professional").evaluate(data) is not None


def test_technical_gating_no_drawings():
    data = _base_input()
    data.technical.drawings_set = DrawingsSet.NONE
    assert _rule("technical.gating.no_drawings").evaluate(data) is not None


def test_technical_gating_partial_drawings():
    data = _base_input()
    data.technical.drawings_set = DrawingsSet.PARTIAL
    assert _rule("technical.gating.partial_drawings").evaluate(data) is not None


def test_technical_gating_no_spec_document():
    data = _base_input()
    data.technical.spec_document = False
    assert _rule("technical.gating.no_spec_document").evaluate(data) is not None


def test_technical_fixable_cost_plan_stale():
    data = _base_input()
    data.technical.cost_plan_age_months = 13
    assert _rule("technical.fixable.cost_plan_stale").evaluate(data) is not None


def test_technical_fixable_drawings_incomplete():
    data = _base_input()
    data.technical.drawings_complete = False
    assert _rule("technical.fixable.drawings_incomplete_details").evaluate(data) is not None
