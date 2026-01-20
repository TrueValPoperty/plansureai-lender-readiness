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
from engine.rules.financial import FINANCIAL_RULES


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
    return next(rule for rule in FINANCIAL_RULES if rule.id == rule_id)


def test_financial_fatal_ltv_over_75():
    data = _base_input()
    data.financial.equity_available = 80000
    assert _rule("financial.fatal.ltv_over_75").evaluate(data) is not None


def test_financial_fatal_self_employed_short_history():
    data = _base_input()
    data.financial.income_verified = False
    data.financial.self_employed = True
    data.financial.trading_years = 2
    assert _rule("financial.fatal.self_employed_short_history").evaluate(data) is not None


def test_financial_gating_income_unverified():
    data = _base_input()
    data.financial.income_verified = False
    assert _rule("financial.gating.income_unverified").evaluate(data) is not None


def test_financial_gating_no_credit_check():
    data = _base_input()
    data.financial.credit_check_passed = None
    assert _rule("financial.gating.no_credit_check").evaluate(data) is not None


def test_financial_fixable_borderline_credit_score():
    data = _base_input()
    data.financial.credit_score = 600
    assert _rule("financial.fixable.borderline_credit_score").evaluate(data) is not None


def test_financial_fixable_debt_to_income_elevated():
    data = _base_input()
    data.financial.debt_to_income_ratio = 0.5
    assert _rule("financial.fixable.debt_to_income_elevated").evaluate(data) is not None


def test_financial_fixable_credit_check_failed():
    data = _base_input()
    data.financial.credit_check_passed = False
    assert _rule("financial.fixable.credit_check_failed").evaluate(data) is not None


def test_ltv_boundary_not_fatal():
    data = _base_input()
    data.financial.equity_available = 100000
    assert data.ltv == 0.75
    assert _rule("financial.fatal.ltv_over_75").evaluate(data) is None
