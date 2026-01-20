import re

from .models import (
    ContaminationRisk,
    GroundConditions,
    PlanningStatus,
    ValidationError,
    ValidationResult,
    SiteInput,
)

_POSTCODE_RE = re.compile(r"^[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}$", re.IGNORECASE)


def validate_input(site_input: SiteInput) -> ValidationResult:
    errors: list[ValidationError] = []

    postcode = site_input.site.postcode.strip()
    if not postcode or not _POSTCODE_RE.match(postcode):
        errors.append(
            ValidationError(
                field="site.postcode",
                message="Postcode must be a valid UK format.",
                severity="error",
            )
        )

    budget_total = site_input.financial.budget_total
    if budget_total <= 0:
        errors.append(
            ValidationError(
                field="financial.budget_total",
                message="Budget total must be greater than 0.",
                severity="error",
            )
        )
    elif budget_total < 50_000 or budget_total > 5_000_000:
        errors.append(
            ValidationError(
                field="financial.budget_total",
                message="Budget total must be between 50,000 and 5,000,000.",
                severity="error",
            )
        )

    equity_available = site_input.financial.equity_available
    if equity_available < 0:
        errors.append(
            ValidationError(
                field="financial.equity_available",
                message="Equity available must be non-negative.",
                severity="error",
            )
        )
    elif budget_total > 0:
        equity_percentage = (equity_available / budget_total) * 100
        if equity_percentage < 0 or equity_percentage > 100:
            errors.append(
                ValidationError(
                    field="financial.equity_available",
                    message="Equity percentage must be between 0 and 100.",
                    severity="error",
                )
            )

    if (
        site_input.planning.status == PlanningStatus.GRANTED
        and not site_input.planning.reference
    ):
        errors.append(
            ValidationError(
                field="planning.reference",
                message="Planning reference is required when status is GRANTED.",
                severity="error",
            )
        )

    if site_input.technical.cost_plan_exists and site_input.technical.cost_plan_professional is None:
        errors.append(
            ValidationError(
                field="technical.cost_plan_professional",
                message="Cost plan professional status is required when cost plan exists.",
                severity="error",
            )
        )

    if (
        site_input.land.ground_conditions == GroundConditions.TESTED
        and site_input.land.contamination_risk == ContaminationRisk.UNKNOWN
    ):
        errors.append(
            ValidationError(
                field="land.contamination_risk",
                message="Contamination risk cannot be UNKNOWN when ground conditions are TESTED.",
                severity="error",
            )
        )

    if not site_input.land.ownership_confirmed and site_input.land.title_number:
        errors.append(
            ValidationError(
                field="land.title_number",
                message="Title number should be empty when ownership is not confirmed.",
                severity="error",
            )
        )

    return ValidationResult(is_valid=not errors, errors=errors)
