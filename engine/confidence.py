from __future__ import annotations

from enum import Enum
from typing import Any

from .models import (
    ConfidenceLevel,
    ConfidenceResult,
    DataGap,
    DataQualityMetadata,
    DataQualityScore,
    PlanningStatus,
    SiteInput,
    iter_site_fields,
)

UNKNOWN_PENALTY = 15
INFERRED_PENALTY = 10
STALE_PENALTY = 5
CRITICAL_UNKNOWN_PENALTY = 20


def calculate_data_quality_score(
    site_input: SiteInput, metadata: DataQualityMetadata | None = None
) -> DataQualityScore:
    meta = metadata or DataQualityMetadata()
    total_penalty = 0
    gaps: list[DataGap] = []
    unknown_count = 0

    for path, value in iter_site_fields(site_input):
        if _is_unknown(value):
            unknown_count += 1
            total_penalty += UNKNOWN_PENALTY
            gaps.append(
                DataGap(
                    field=path,
                    impact="Field value is UNKNOWN.",
                    confidence_penalty=UNKNOWN_PENALTY,
                )
            )
        if path in meta.inferred_fields:
            total_penalty += INFERRED_PENALTY
            gaps.append(
                DataGap(
                    field=path,
                    impact="Field value inferred from other data.",
                    confidence_penalty=INFERRED_PENALTY,
                )
            )
        if path in meta.stale_fields:
            total_penalty += STALE_PENALTY
            gaps.append(
                DataGap(
                    field=path,
                    impact="Field value is stale (>6 months).",
                    confidence_penalty=STALE_PENALTY,
                )
            )

    if site_input.planning.status == PlanningStatus.UNKNOWN:
        total_penalty += CRITICAL_UNKNOWN_PENALTY
        gaps.append(
            DataGap(
                field="planning.status",
                impact="Critical field is UNKNOWN.",
                confidence_penalty=CRITICAL_UNKNOWN_PENALTY,
            )
        )

    score = max(100 - total_penalty, 0)
    return DataQualityScore(score=score, gaps=gaps, unknown_count=unknown_count)


def calculate_rule_confidence_penalty(blocking_items: list[Any]) -> int:
    return sum(getattr(item, "confidence_penalty", 0) for item in blocking_items)


def calculate_final_confidence(
    data_quality_score: int, rule_penalty: int
) -> ConfidenceResult:
    final_score = max(data_quality_score - rule_penalty, 0)
    if final_score >= 85:
        level = ConfidenceLevel.HIGH
    elif final_score >= 70:
        level = ConfidenceLevel.MEDIUM
    else:
        level = ConfidenceLevel.LOW
    return ConfidenceResult(score=final_score, level=level)


def _is_unknown(value: Any) -> bool:
    if isinstance(value, Enum):
        return value.name == "UNKNOWN" or value.value == "UNKNOWN"
    return False
