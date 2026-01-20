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
from engine.validation import validate_input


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


def test_invalid_postcode():
    data = _base_input()
    data.site.postcode = "INVALID"
    result = validate_input(data)
    assert not result.is_valid
    assert any(err.field == "site.postcode" for err in result.errors)


def test_budget_out_of_range():
    data = _base_input()
    data.financial.budget_total = 40_000
    result = validate_input(data)
    assert not result.is_valid
    assert any(err.field == "financial.budget_total" for err in result.errors)


def test_cost_plan_professional_required_when_exists():
    data = _base_input()
    data.technical.cost_plan_professional = None
    result = validate_input(data)
    assert not result.is_valid
    assert any(err.field == "technical.cost_plan_professional" for err in result.errors)


def test_ground_tested_contamination_unknown_invalid():
    data = _base_input()
    data.land.contamination_risk = ContaminationRisk.UNKNOWN
    result = validate_input(data)
    assert not result.is_valid
    assert any(err.field == "land.contamination_risk" for err in result.errors)


def test_title_number_warning_not_blocking():
    data = _base_input()
    data.land.title_number = ""
    result = validate_input(data)
    assert result.is_valid
    assert any(err.field == "land.title_number" and err.severity == "warning" for err in result.errors)


def test_self_employed_missing_trading_years_warning():
    data = _base_input()
    data.financial.self_employed = True
    data.financial.trading_years = None
    result = validate_input(data)
    assert result.is_valid
    assert any(err.field == "financial.trading_years" and err.severity == "warning" for err in result.errors)


def test_credit_score_range_validation():
    data = _base_input()
    data.financial.credit_score = 900
    result = validate_input(data)
    assert not result.is_valid
    assert any(err.field == "financial.credit_score" for err in result.errors)


def test_debt_to_income_ratio_range_validation():
    data = _base_input()
    data.financial.debt_to_income_ratio = 3.0
    result = validate_input(data)
    assert not result.is_valid
    assert any(err.field == "financial.debt_to_income_ratio" for err in result.errors)
