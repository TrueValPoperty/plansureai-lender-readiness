from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .confidence import (
    calculate_data_quality_score,
    calculate_final_confidence,
    calculate_rule_confidence_penalty,
)
from .models import (
    BlockingItem,
    ConfidenceLevel,
    DataGap,
    DataQualityMetadata,
    EvaluationError,
    Rule,
    Severity,
    SiteInput,
    ValidationError,
    VerdictOutput,
    VerdictState,
    parse_site_input,
)
from .registry import REGISTRY
from .validation import validate_input


def evaluate(payload: SiteInput | dict[str, Any], metadata: DataQualityMetadata | None = None) -> dict[str, Any]:
    try:
        site_input = _coerce_input(payload)
    except ValueError as exc:
        error = EvaluationError(
            message="Invalid input payload.",
            errors=[ValidationError(field="input", message=str(exc), severity="error")],
        )
        return error.to_dict()

    validation = validate_input(site_input)
    if not validation.is_valid:
        error = EvaluationError(
            message="Input validation failed.",
            errors=validation.errors,
        )
        return error.to_dict()

    fatal_items = _apply_rules(REGISTRY.fatal_rules, site_input)
    if fatal_items:
        verdict = VerdictState.FATAL
        blocking_items = fatal_items
    else:
        gating_items = _apply_rules(REGISTRY.gating_rules, site_input)
        fixable_items = _apply_rules(REGISTRY.fixable_rules, site_input)
        if gating_items:
            verdict = VerdictState.GATING
            blocking_items = gating_items + fixable_items
        elif fixable_items:
            verdict = VerdictState.FIXABLE
            blocking_items = fixable_items
        else:
            verdict = VerdictState.PASS
            blocking_items = []

    data_quality = calculate_data_quality_score(site_input, metadata)
    rule_penalty = calculate_rule_confidence_penalty(blocking_items)
    confidence_result = calculate_final_confidence(data_quality.score, rule_penalty)

    if data_quality.unknown_count > 5 and confidence_result.score >= 50:
        confidence_result = _force_low_confidence(confidence_result)

    if confidence_result.score < 50:
        return _reject_low_confidence(site_input, data_quality)

    output = VerdictOutput(
        verdict=verdict,
        confidence=confidence_result.score,
        confidence_level=confidence_result.level,
        summary=_build_summary(verdict, blocking_items),
        blocking_items=blocking_items,
        data_gaps=data_quality.gaps,
        timestamp=_timestamp_now(),
    )
    return output.to_dict()


def _coerce_input(payload: SiteInput | dict[str, Any]) -> SiteInput:
    if isinstance(payload, SiteInput):
        return payload
    return parse_site_input(payload)


def _apply_rules(rules: list[Rule], site_input: SiteInput) -> list[BlockingItem]:
    triggered: list[BlockingItem] = []
    for rule in rules:
        if rule.predicate(site_input):
            triggered.append(
                BlockingItem(
                    category=rule.category,
                    severity=rule.severity,
                    issue=rule.issue,
                    action_required=rule.action_required,
                    estimated_time=rule.estimated_time,
                    estimated_cost=rule.estimated_cost,
                    confidence_penalty=rule.confidence_penalty,
                )
            )
    return triggered


def _build_summary(verdict: VerdictState, blocking_items: list[BlockingItem]) -> str:
    count = len(blocking_items)
    if verdict == VerdictState.FATAL:
        return "This site is not fundable by mainstream lenders."
    if verdict == VerdictState.GATING:
        item_word = "item" if count == 1 else "items"
        return f"You're blocked by {count} critical missing {item_word}."
    if verdict == VerdictState.FIXABLE:
        item_word = "issue" if count == 1 else "issues"
        return f"There are {count} fixable {item_word} to resolve."
    return "This site appears lender-ready."


def _timestamp_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _force_low_confidence(confidence_result) -> Any:
    return confidence_result.__class__(
        score=min(confidence_result.score, 49),
        level=ConfidenceLevel.LOW,
    )


def _reject_low_confidence(site_input: SiteInput, data_quality) -> dict[str, Any]:
    missing_fields = _missing_critical_fields(site_input, data_quality.gaps)
    message = (
        "We don't have enough information to give you a reliable verdict. "
        f"Please provide: {', '.join(missing_fields)}."
    )
    error = EvaluationError(
        message=message,
        errors=[
            ValidationError(
                field=field,
                message="Missing or UNKNOWN critical field.",
                severity="error",
            )
            for field in missing_fields
        ],
    )
    return error.to_dict()


def _missing_critical_fields(site_input: SiteInput, gaps: list[DataGap]) -> list[str]:
    critical_fields = []
    if site_input.planning.status.name == "UNKNOWN":
        critical_fields.append("planning.status")
    if site_input.land.ownership_confirmed is None:
        critical_fields.append("land.ownership_confirmed")
    if not critical_fields:
        gap_fields = [gap.field for gap in gaps if "UNKNOWN" in gap.impact]
        critical_fields = gap_fields[:3] if gap_fields else ["additional critical fields"]
    return critical_fields
