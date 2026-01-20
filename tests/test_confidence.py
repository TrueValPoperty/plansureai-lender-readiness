import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine.confidence import (
    calculate_data_quality_score,
    calculate_final_confidence,
    calculate_rule_confidence_penalty,
)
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
    BlockingItem,
    RuleCategory,
    Severity,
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


def test_data_quality_unknown_penalties():
    data = _base_input()
    data.land.contamination_risk = ContaminationRisk.UNKNOWN
    data.land.ground_conditions = GroundConditions.UNKNOWN
    data.land.access_rights = AccessRights.UNCLEAR
    data.land.title_number = ""
    score = calculate_data_quality_score(data)
    assert score.score == 50
    assert len(score.gaps) >= 4


def test_rule_confidence_penalty_sum():
    items = [
        BlockingItem(
            category=RuleCategory.LAND,
            severity=Severity.GATING,
            issue="",
            action_required="",
            estimated_time="",
            estimated_cost="",
            confidence_penalty=15,
        ),
        BlockingItem(
            category=RuleCategory.TECHNICAL,
            severity=Severity.GATING,
            issue="",
            action_required="",
            estimated_time="",
            estimated_cost="",
            confidence_penalty=10,
        ),
    ]
    assert calculate_rule_confidence_penalty(items) == 25


def test_confidence_thresholds():
    high = calculate_final_confidence(90, 0)
    assert high.level.name == "HIGH"
    medium = calculate_final_confidence(80, 0)
    assert medium.level.name == "MEDIUM"
    low = calculate_final_confidence(60, 0)
    assert low.level.name == "LOW"
