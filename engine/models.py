from __future__ import annotations

from dataclasses import dataclass, field, fields, is_dataclass
from enum import Enum
from typing import Any, Callable, Iterable, Optional


class PlanningStatus(str, Enum):
    GRANTED = "GRANTED"
    PENDING = "PENDING"
    NONE = "NONE"
    UNKNOWN = "UNKNOWN"


class AccessRights(str, Enum):
    CONFIRMED = "CONFIRMED"
    UNCLEAR = "UNCLEAR"
    NONE = "NONE"


class ContaminationRisk(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    UNKNOWN = "UNKNOWN"


class FloodZone(str, Enum):
    ONE = "1"
    TWO = "2"
    THREE = "3"
    UNKNOWN = "UNKNOWN"


class GroundConditions(str, Enum):
    TESTED = "TESTED"
    SURVEYED = "SURVEYED"
    UNKNOWN = "UNKNOWN"


class DrawingsSet(str, Enum):
    FULL = "FULL"
    PARTIAL = "PARTIAL"
    NONE = "NONE"


class RuleCategory(str, Enum):
    PLANNING = "planning"
    LAND = "land"
    TECHNICAL = "technical"
    FINANCIAL = "financial"


class Severity(str, Enum):
    FATAL = "fatal"
    GATING = "gating"
    FIXABLE = "fixable"


class VerdictState(str, Enum):
    PASS = "PASS"
    GATING = "GATING"
    FIXABLE = "FIXABLE"
    FATAL = "FATAL"


class ConfidenceLevel(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


@dataclass(frozen=True)
class Site:
    address: str
    postcode: str
    local_authority: str


@dataclass(frozen=True)
class Planning:
    status: PlanningStatus
    reference: Optional[str]
    conditions: Optional[list[str]]
    restrictions: Optional[list[str]]
    planning_refused: bool
    aonb: bool
    tpo: bool
    agricultural_restriction: bool
    section_106: Optional[str]


@dataclass(frozen=True)
class Land:
    ownership_confirmed: bool
    title_number: Optional[str]
    access_rights: AccessRights
    contamination_risk: ContaminationRisk
    flood_zone: FloodZone
    ground_conditions: GroundConditions
    remediation_plan: bool
    flood_mitigation: bool


@dataclass(frozen=True)
class Technical:
    cost_plan_exists: bool
    cost_plan_professional: Optional[bool]
    drawings_set: DrawingsSet
    spec_document: bool
    cost_plan_age_months: Optional[int] = None
    drawings_complete: bool = True


@dataclass(frozen=True)
class Financial:
    budget_total: float
    equity_available: float
    income_verified: bool
    credit_check_passed: Optional[bool]
    credit_score: Optional[int] = None
    debt_to_income_ratio: Optional[float] = None
    self_employed: bool = False
    trading_years: Optional[int] = None


@dataclass(frozen=True)
class SiteInput:
    site: Site
    planning: Planning
    land: Land
    technical: Technical
    financial: Financial


@dataclass(frozen=True)
class Rule:
    id: str
    category: RuleCategory
    severity: Severity
    predicate: Callable[[SiteInput], bool]
    issue: str
    action_required: str
    estimated_time: str
    estimated_cost: str
    confidence_penalty: int = 0


@dataclass(frozen=True)
class BlockingItem:
    category: RuleCategory
    severity: Severity
    issue: str
    action_required: str
    estimated_time: str
    estimated_cost: str
    confidence_penalty: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "category": self.category.value,
            "severity": self.severity.value,
            "issue": self.issue,
            "action_required": self.action_required,
            "estimated_time": self.estimated_time,
            "estimated_cost": self.estimated_cost,
        }


@dataclass(frozen=True)
class DataGap:
    field: str
    impact: str
    confidence_penalty: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "field": self.field,
            "impact": self.impact,
            "confidence_penalty": self.confidence_penalty,
        }


@dataclass(frozen=True)
class DataQualityScore:
    score: int
    gaps: list[DataGap]
    unknown_count: int


@dataclass(frozen=True)
class ConfidenceResult:
    score: int
    level: ConfidenceLevel


@dataclass(frozen=True)
class ValidationError:
    field: str
    message: str
    severity: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "field": self.field,
            "message": self.message,
            "severity": self.severity,
        }


@dataclass(frozen=True)
class ValidationResult:
    is_valid: bool
    errors: list[ValidationError]


@dataclass(frozen=True)
class EvaluationError:
    message: str
    errors: list[ValidationError]

    def to_dict(self) -> dict[str, Any]:
        return {
            "error": {
                "message": self.message,
                "details": [error.to_dict() for error in self.errors],
            }
        }


@dataclass(frozen=True)
class VerdictOutput:
    verdict: VerdictState
    confidence: int
    confidence_level: ConfidenceLevel
    summary: str
    blocking_items: list[BlockingItem]
    data_gaps: list[DataGap]
    timestamp: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "verdict": self.verdict.value,
            "confidence": self.confidence,
            "confidence_level": self.confidence_level.value,
            "summary": self.summary,
            "blocking_items": [item.to_dict() for item in self.blocking_items],
            "data_gaps": [gap.to_dict() for gap in self.data_gaps],
            "timestamp": self.timestamp,
        }


@dataclass(frozen=True)
class DataQualityMetadata:
    inferred_fields: set[str] = field(default_factory=set)
    stale_fields: set[str] = field(default_factory=set)


def parse_site_input(payload: dict[str, Any]) -> SiteInput:
    site = Site(
        address=_required(payload, "site.address"),
        postcode=_required(payload, "site.postcode"),
        local_authority=_required(payload, "site.local_authority"),
    )
    planning = Planning(
        status=_enum_required(PlanningStatus, payload, "planning.status"),
        reference=_optional(payload, "planning.reference"),
        conditions=_optional_list(payload, "planning.conditions"),
        restrictions=_optional_list(payload, "planning.restrictions"),
        planning_refused=_required(payload, "planning.planning_refused"),
        aonb=_required(payload, "planning.aonb"),
        tpo=_required(payload, "planning.tpo"),
        agricultural_restriction=_required(payload, "planning.agricultural_restriction"),
        section_106=_optional(payload, "planning.section_106"),
    )
    land = Land(
        ownership_confirmed=_required(payload, "land.ownership_confirmed"),
        title_number=_optional(payload, "land.title_number"),
        access_rights=_enum_required(AccessRights, payload, "land.access_rights"),
        contamination_risk=_enum_required(ContaminationRisk, payload, "land.contamination_risk"),
        flood_zone=_enum_required(FloodZone, payload, "land.flood_zone"),
        ground_conditions=_enum_required(GroundConditions, payload, "land.ground_conditions"),
        remediation_plan=_required(payload, "land.remediation_plan"),
        flood_mitigation=_required(payload, "land.flood_mitigation"),
    )
    technical = Technical(
        cost_plan_exists=_required(payload, "technical.cost_plan_exists"),
        cost_plan_professional=_optional(payload, "technical.cost_plan_professional"),
        drawings_set=_enum_required(DrawingsSet, payload, "technical.drawings_set"),
        spec_document=_required(payload, "technical.spec_document"),
        cost_plan_age_months=_optional(payload, "technical.cost_plan_age_months"),
        drawings_complete=_required(payload, "technical.drawings_complete"),
    )
    financial = Financial(
        budget_total=float(_required(payload, "financial.budget_total")),
        equity_available=float(_required(payload, "financial.equity_available")),
        income_verified=_required(payload, "financial.income_verified"),
        credit_check_passed=_optional(payload, "financial.credit_check_passed"),
        credit_score=_optional(payload, "financial.credit_score"),
        debt_to_income_ratio=_optional(payload, "financial.debt_to_income_ratio"),
        self_employed=_required(payload, "financial.self_employed"),
        trading_years=_optional(payload, "financial.trading_years"),
    )
    return SiteInput(
        site=site,
        planning=planning,
        land=land,
        technical=technical,
        financial=financial,
    )


def _required(payload: dict[str, Any], path: str) -> Any:
    value = _get_path(payload, path)
    if value is None:
        raise ValueError(f"Missing required field: {path}")
    return value


def _optional(payload: dict[str, Any], path: str) -> Any:
    return _get_path(payload, path)


def _optional_list(payload: dict[str, Any], path: str) -> Optional[list[str]]:
    value = _get_path(payload, path)
    if value is None:
        return None
    if not isinstance(value, list):
        raise ValueError(f"Expected list at {path}")
    return [str(item) for item in value]


def _enum_required(enum_cls: type[Enum], payload: dict[str, Any], path: str) -> Enum:
    value = _get_path(payload, path)
    if value is None:
        raise ValueError(f"Missing required field: {path}")
    if isinstance(value, enum_cls):
        return value
    try:
        return enum_cls(str(value))
    except ValueError as exc:
        raise ValueError(f"Invalid value for {path}: {value}") from exc


def _get_path(payload: dict[str, Any], path: str) -> Any:
    parts = path.split(".")
    current: Any = payload
    for part in parts:
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def iter_site_fields(site_input: SiteInput) -> Iterable[tuple[str, Any]]:
    yield from _iter_fields(site_input)


def _iter_fields(value: Any, prefix: str = "") -> Iterable[tuple[str, Any]]:
    if is_dataclass(value):
        for field_info in fields(value):
            field_value = getattr(value, field_info.name)
            path = f"{prefix}.{field_info.name}" if prefix else field_info.name
            yield from _iter_fields(field_value, path)
    else:
        yield prefix, value
