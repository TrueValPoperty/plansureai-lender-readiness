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
from engine.rules.land import LAND_RULES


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
    return next(rule for rule in LAND_RULES if rule.id == rule_id)


def test_land_fatal_no_access():
    data = _base_input()
    data.land.access_rights = AccessRights.NONE
    assert _rule("land.fatal.no_access").evaluate(data) is not None


def test_land_fatal_high_contamination_no_plan():
    data = _base_input()
    data.land.contamination_risk = ContaminationRisk.HIGH
    data.land.remediation_plan = False
    assert _rule("land.fatal.contamination_high_no_plan").evaluate(data) is not None


def test_land_fatal_flood_zone_3():
    data = _base_input()
    data.land.flood_zone = FloodZone.ZONE_3
    assert _rule("land.fatal.flood_zone_3_residential").evaluate(data) is not None


def test_land_gating_ownership_unconfirmed():
    data = _base_input()
    data.land.ownership_confirmed = False
    assert _rule("land.gating.ownership_unconfirmed").evaluate(data) is not None


def test_land_gating_title_missing():
    data = _base_input()
    data.land.title_number = ""
    assert _rule("land.gating.title_number_missing").evaluate(data) is not None


def test_land_gating_access_unclear():
    data = _base_input()
    data.land.access_rights = AccessRights.UNCLEAR
    assert _rule("land.gating.access_unclear").evaluate(data) is not None


def test_land_gating_ground_unknown():
    data = _base_input()
    data.land.ground_conditions = GroundConditions.UNKNOWN
    assert _rule("land.gating.ground_unknown").evaluate(data) is not None


def test_land_fixable_flood_zone_2_no_mitigation():
    data = _base_input()
    data.land.flood_zone = FloodZone.ZONE_2
    data.land.flood_mitigation = False
    assert _rule("land.fixable.flood_zone_2_no_mitigation").evaluate(data) is not None


def test_land_fixable_contamination_medium():
    data = _base_input()
    data.land.contamination_risk = ContaminationRisk.MEDIUM
    data.land.remediation_plan = False
    assert _rule("land.fixable.contamination_medium").evaluate(data) is not None


def test_land_fixable_contamination_unknown():
    data = _base_input()
    data.land.contamination_risk = ContaminationRisk.UNKNOWN
    assert _rule("land.fixable.contamination_unknown").evaluate(data) is not None
