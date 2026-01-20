from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .models import Rule, Severity
from .rules.financial import RULES as FINANCIAL_RULES
from .rules.land import RULES as LAND_RULES
from .rules.planning import RULES as PLANNING_RULES
from .rules.technical import RULES as TECHNICAL_RULES


@dataclass(frozen=True)
class RuleRegistry:
    rules: list[Rule]
    metadata: dict[str, Any]

    @property
    def fatal_rules(self) -> list[Rule]:
        return [rule for rule in self.rules if rule.severity == Severity.FATAL]

    @property
    def gating_rules(self) -> list[Rule]:
        return [rule for rule in self.rules if rule.severity == Severity.GATING]

    @property
    def fixable_rules(self) -> list[Rule]:
        return [rule for rule in self.rules if rule.severity == Severity.FIXABLE]

    def get_rule(self, rule_id: str) -> Rule | None:
        return next((rule for rule in self.rules if rule.id == rule_id), None)


ALL_RULES = [
    *PLANNING_RULES,
    *LAND_RULES,
    *TECHNICAL_RULES,
    *FINANCIAL_RULES,
]

REGISTRY = RuleRegistry(
    rules=ALL_RULES,
    metadata={
        "version": "1.0",
        "last_updated": "2026-01-20",
        "total_rules": len(ALL_RULES),
        "rule_ids": [rule.id for rule in ALL_RULES],
    },
)
