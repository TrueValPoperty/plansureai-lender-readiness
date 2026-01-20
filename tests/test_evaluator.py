import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine.evaluator import evaluate, evaluate_to_dict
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
    VerdictOutput,
)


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


def test_pass_verdict():
    result = evaluate(_base_input())
    assert isinstance(result, VerdictOutput)
    assert result.verdict.value == "PASS"


def test_gating_verdict():
    data = _base_input()
    data.technical.cost_plan_exists = False
    result = evaluate(data)
    assert isinstance(result, VerdictOutput)
    assert result.verdict.value == "GATING"


def test_fixable_verdict():
    data = _base_input()
    data.technical.cost_plan_age_months = 13
    result = evaluate(data)
    assert isinstance(result, VerdictOutput)
    assert result.verdict.value == "FIXABLE"


def test_fatal_verdict():
    data = _base_input()
    data.land.flood_zone = FloodZone.ZONE_3
    result = evaluate(data)
    assert isinstance(result, VerdictOutput)
    assert result.verdict.value == "FATAL"


def test_low_confidence_rejection():
    data = _base_input()
    data.planning.status = PlanningStatus.UNKNOWN
    data.land.contamination_risk = ContaminationRisk.UNKNOWN
    data.land.ground_conditions = GroundConditions.UNKNOWN
    data.land.access_rights = AccessRights.UNCLEAR
    data.land.title_number = ""
    result = evaluate(data)
    assert isinstance(result, dict)
    assert result.get("error") == "insufficient_confidence"


def test_evaluate_to_dict_serializes_output():
    data = _base_input()
    result = evaluate_to_dict(data)
    assert isinstance(result, dict)
    assert result["verdict"] == "PASS"
