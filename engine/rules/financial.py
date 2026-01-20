from __future__ import annotations

from ..models import Rule, RuleCategory, Severity, SiteInput


def _ltv_over_75(site_input: SiteInput) -> bool:
    budget = site_input.financial.budget_total
    equity = site_input.financial.equity_available
    if budget <= 0:
        return False
    ltv = (budget - equity) / budget
    return ltv > 0.75


def _credit_check_missing(site_input: SiteInput) -> bool:
    return site_input.financial.credit_check_passed is None


def _self_employed_short_history(site_input: SiteInput) -> bool:
    years_trading = site_input.financial.trading_years
    return site_input.financial.self_employed and isinstance(years_trading, (int, float)) and years_trading < 3


def _credit_score_borderline(site_input: SiteInput) -> bool:
    score = site_input.financial.credit_score
    return isinstance(score, (int, float)) and 580 <= score <= 620


def _debt_to_income_elevated(site_input: SiteInput) -> bool:
    dti = site_input.financial.debt_to_income_ratio
    return isinstance(dti, (int, float)) and 0.4 <= dti <= 0.5


RULES: list[Rule] = [
    Rule(
        id="financial.fatal.ltv_over_75",
        category=RuleCategory.FINANCIAL,
        severity=Severity.FATAL,
        predicate=_ltv_over_75,
        issue="Loan-to-value exceeds 75%.",
        action_required="Increase equity contribution or reduce total budget.",
        estimated_time="2-4 weeks",
        estimated_cost="Varies",
    ),
    Rule(
        id="financial.fatal.self_employed_unverified_income",
        category=RuleCategory.FINANCIAL,
        severity=Severity.FATAL,
        predicate=lambda data: (not data.financial.income_verified)
        and _self_employed_short_history(data),
        issue="Income not verified with under 3 years of self-employed trading history.",
        action_required="Provide verified income history or extend trading history before applying.",
        estimated_time="12-36 months",
        estimated_cost="N/A",
    ),
    Rule(
        id="financial.gating.income_not_verified",
        category=RuleCategory.FINANCIAL,
        severity=Severity.GATING,
        predicate=lambda data: not data.financial.income_verified,
        issue="Income not verified.",
        action_required="Provide verified income documentation.",
        estimated_time="1-2 weeks",
        estimated_cost="£0-£300",
    ),
    Rule(
        id="financial.gating.credit_check_missing",
        category=RuleCategory.FINANCIAL,
        severity=Severity.GATING,
        predicate=_credit_check_missing,
        issue="Credit check not performed.",
        action_required="Run a full credit check.",
        estimated_time="1-2 days",
        estimated_cost="£30-£60",
    ),
    Rule(
        id="financial.fixable.credit_score_borderline",
        category=RuleCategory.FINANCIAL,
        severity=Severity.FIXABLE,
        predicate=_credit_score_borderline,
        issue="Credit score is borderline.",
        action_required="Improve credit profile before applying.",
        estimated_time="4-12 weeks",
        estimated_cost="£0-£500",
    ),
    Rule(
        id="financial.fixable.dti_elevated",
        category=RuleCategory.FINANCIAL,
        severity=Severity.FIXABLE,
        predicate=_debt_to_income_elevated,
        issue="Debt-to-income ratio is slightly elevated.",
        action_required="Reduce outstanding debt or increase income evidence.",
        estimated_time="4-8 weeks",
        estimated_cost="£0-£500",
    ),
]
