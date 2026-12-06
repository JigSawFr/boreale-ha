"""Snapshots: the whole shape of what the integration shows (names, device
classes, categories, icons, units, attributes, disabled by default) and of its
diagnostics, so that a drift in any of them shows in the review.

A snapshot is the contract with PlayGuard's `entities.json`: when it changes on
purpose, `python -m pytest tests/test_snapshots.py --snapshot-update` rewrites
`tests/__snapshots__/` and the diff is read in the PR."""

from __future__ import annotations

import json
from typing import Any

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_mqtt_message
from pytest_homeassistant_custom_component.components.diagnostics import get_diagnostics_for_config_entry
from syrupy.assertion import SnapshotAssertion

from . import test_bridge, test_playshelf
from .test_playshelf import tree_entry  # noqa: F401  (the fixture)

# What describes an entity once and for all (not its ids, nor when it was made).
REGISTRY_FIELDS = (
    "entity_id", "unique_id", "translation_key", "original_name", "original_device_class", "original_icon",
    "entity_category", "disabled_by", "capabilities", "unit_of_measurement", "supported_features", "has_entity_name",
)  # fmt: skip
# What differs from one run to the next.
VOLATILE = {"entry_id", "last_changed", "last_reported", "last_updated", "context", "access_token"}


def _plain(value: Any) -> Any:
    """Plain JSON data: enums and the like as text, volatile keys left out, so
    that a snapshot reads (and diffs) as the integration's own documents."""
    return json.loads(
        json.dumps(value, default=str, sort_keys=True),
        object_hook=lambda d: {k: v for k, v in d.items() if k not in VOLATILE},
    )


@pytest.fixture(autouse=True)
def frozen_clock(freezer: FrozenDateTimeFactory) -> None:
    """Calendars and countdowns read the clock: the same day in every run."""
    freezer.move_to("2026-12-06 12:00:00+00:00")


def _entries(hass: HomeAssistant, entry: MockConfigEntry) -> list[er.RegistryEntry]:
    return sorted(er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id), key=lambda e: e.entity_id)


def _registry(hass: HomeAssistant, entry: MockConfigEntry, only: str = "") -> list[dict]:
    return [
        _plain({f: getattr(e, f) for f in REGISTRY_FIELDS} | {"device": e.device_id is not None})
        for e in _entries(hass, entry)
        if only in e.unique_id
    ]


def _states(hass: HomeAssistant, entry: MockConfigEntry, only: str = "") -> list[dict]:
    return [
        _plain(
            {
                "entity_id": s.entity_id,
                "state": s.state,
                "attributes": {
                    k: v.split("?token=")[0] if k == "entity_picture" else v for k, v in s.attributes.items()
                },
            }
        )
        for e in _entries(hass, entry)
        if only in e.unique_id and (s := hass.states.get(e.entity_id))
    ]


async def test_console_entity_registry(hass: HomeAssistant, setup_defaults, snapshot: SnapshotAssertion) -> None:
    """The console's entities as a new entry has them: what is off by default stays off."""
    assert _registry(hass, setup_defaults) == snapshot


async def test_console_states(hass: HomeAssistant, setup, snapshot: SnapshotAssertion) -> None:
    """Every console entity on, from PlayGuard's example state: state and attributes."""
    assert _states(hass, setup) == snapshot


async def test_console_diagnostics(hass: HomeAssistant, setup, hass_client, snapshot: SnapshotAssertion) -> None:
    assert _plain(await get_diagnostics_for_config_entry(hass, hass_client, setup)) == snapshot


async def _playshelf(hass: HomeAssistant, entry: MockConfigEntry, state: dict) -> None:
    await test_playshelf._start(hass, entry, state)
    async_fire_mqtt_message(hass, f"{test_playshelf.SHELF}/state", json.dumps(test_playshelf.STATE), retain=True)
    async_fire_mqtt_message(
        hass, f"{test_playshelf.TREE}/capabilities", test_playshelf._capabilities("playguard", "playshelf"), retain=True
    )
    await hass.async_block_till_done()


async def test_playshelf_entity_registry(
    hass: HomeAssistant,
    mqtt_mock,
    tree_entry: MockConfigEntry,  # noqa: F811
    state: dict,
    snapshot: SnapshotAssertion,
) -> None:
    """PlayShelf's entities, under the console's device."""
    await _playshelf(hass, tree_entry, state)
    assert _registry(hass, tree_entry, "_shelf_") == snapshot


async def test_playshelf_states(
    hass: HomeAssistant,
    mqtt_mock,
    tree_entry: MockConfigEntry,  # noqa: F811
    state: dict,
    snapshot: SnapshotAssertion,
) -> None:
    await _playshelf(hass, tree_entry, state)
    assert _states(hass, tree_entry, "_shelf_") == snapshot


async def test_bridge_entity_registry(hass: HomeAssistant, mqtt_mock, snapshot: SnapshotAssertion) -> None:
    entry = await test_bridge._set_up(hass, mqtt_mock)
    assert _registry(hass, entry) == snapshot
    assert _states(hass, entry) == snapshot


async def test_bridge_diagnostics(hass: HomeAssistant, mqtt_mock, hass_client, snapshot: SnapshotAssertion) -> None:
    entry = await test_bridge._set_up(hass, mqtt_mock)
    assert _plain(await get_diagnostics_for_config_entry(hass, hass_client, entry)) == snapshot
