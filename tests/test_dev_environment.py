"""The development environment (dev/, scripts/dev.sh) stays true to the docs."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def test_dev_acl_is_the_documented_one() -> None:
    """Every rule of the development broker is in docs/broker-security.md."""
    docs = (ROOT / "docs" / "broker-security.md").read_text()
    rules = [
        line.strip()
        for line in (ROOT / "dev" / "mosquitto" / "acl").read_text().splitlines()
        if line.strip() and not line.startswith("#")
    ]
    assert rules
    missing = [rule for rule in rules if rule not in docs]
    assert not missing


def test_dev_compose_services() -> None:
    """Home Assistant, the broker and both made-up agents are there, the integration mounted."""
    compose = yaml.safe_load((ROOT / "dev" / "compose.yaml").read_text())
    assert set(compose["services"]) == {"mosquitto", "homeassistant", "console", "bridge"}
    mounts = compose["services"]["homeassistant"]["volumes"]
    assert any(m.startswith("../custom_components/boreale:") for m in mounts)
    for rel in (m.split(":")[0] for m in mounts if m.startswith(".")):
        assert (ROOT / "dev" / rel).exists(), rel
