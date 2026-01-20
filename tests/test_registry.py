import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine.registry import get_registry


def test_registry_metadata():
    registry = get_registry()
    assert registry.metadata["version"] == "1.0"
    assert registry.metadata["total_rules"] == len(registry.rules)
    assert len(set(registry.metadata["rule_ids"])) == len(registry.rules)


def test_registry_rule_lookup():
    registry = get_registry()
    rule = registry.get_rule("planning.fatal.refused")
    assert rule is not None
    assert rule.id == "planning.fatal.refused"
