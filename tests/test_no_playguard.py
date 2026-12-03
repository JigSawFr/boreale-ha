"""A console that runs without PlayGuard's module (an agent installed by
itself, or PlayGuard removed): the entities that need PlayGuard's documents
stay but are unavailable, the console's own ones work, and everything is
back with PlayGuard (workbench#620). Nothing leaves the registry nor reloads."""

from __future__ import annotations

import json
from unittest.mock import patch

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_mqtt_message

from custom_components.boreale.const import (
    CONF_CONSOLE_ID,
    CONF_PREFIX,
    CONF_TAKE_OVER,
    CONF_TREE,
    CONF_UNPUBLISHED,
    DOMAIN,
)

from .conftest import CONSOLE_ID, fixture

CLOSED_MARKER = "no_playguard"  # what entries below 1.4 kept

TREE = f"boreale/{CONSOLE_ID}"
# Of PlayGuard's documents, and of the console's own.
PLAYGUARD = (
    (Platform.LOCK, "parental_controls"),
    (Platform.SENSOR, "now_playing"),
    (Platform.SENSOR, "current_app"),
    (Platform.UPDATE, "playguard_update"),
)
CONSOLE = ((Platform.SENSOR, "battery"), (Platform.SENSOR, "last_seen"), (Platform.SENSOR, "homebrew_notices"))


@pytest.fixture
def tree_entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="Salon",
        unique_id=CONSOLE_ID,
        data={CONF_CONSOLE_ID: CONSOLE_ID, CONF_PREFIX: "boreale", CONF_TREE: 2},
        options={CONF_TAKE_OVER: True},
        minor_version=3,
    )


def _capabilities(*modules: str) -> str:
    known = {"playguard": {"schema": 1, "version": "1.4.0"}, "playshelf": {"version": "1.2.0"}}
    return json.dumps({"schema": 1, "platform": "switch", "modules": {m: known[m] for m in modules}})


def _id(hass: HomeAssistant, platform: Platform, key: str) -> str | None:
    return er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"{CONSOLE_ID}_{key}")


async def _start(hass: HomeAssistant, entry: MockConfigEntry, state: dict) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    async_fire_mqtt_message(hass, f"{TREE}/playguard/state", json.dumps(state), retain=True)
    async_fire_mqtt_message(hass, f"{TREE}/system", json.dumps(fixture("system.json")), retain=True)
    async_fire_mqtt_message(hass, f"{TREE}/availability", "online", retain=True)
    await hass.async_block_till_done()


async def test_playguard_closes_and_opens_again(hass: HomeAssistant, mqtt_mock, tree_entry, state: dict) -> None:
    await _start(hass, tree_entry, state)
    async_fire_mqtt_message(hass, f"{TREE}/capabilities", _capabilities("playguard"), retain=True)
    await hass.async_block_till_done()
    ids = {key: _id(hass, platform, key) for platform, key in PLAYGUARD + CONSOLE}
    assert all(ids.values()), ids
    assert hass.states.get(ids["now_playing"]).state != "unavailable"

    # Announced without it: its entities stay, unavailable; the console's work.
    with patch.object(hass.config_entries, "async_schedule_reload") as reload:
        async_fire_mqtt_message(
            hass, f"{TREE}/capabilities", _capabilities("playshelf")
        )  # live: a retained one counts once
        await hass.async_block_till_done()
        for platform, key in PLAYGUARD:
            assert _id(hass, platform, key) == ids[key], key
            assert hass.states.get(ids[key]).state == "unavailable", key
        for key in ("battery", "last_seen"):  # (the notices have no document here)
            assert hass.states.get(ids[key]).state != "unavailable", key
        assert CONF_UNPUBLISHED not in tree_entry.data

        # Back: the same entities have their values again, without a reload.
        async_fire_mqtt_message(hass, f"{TREE}/capabilities", _capabilities("playguard", "playshelf"))
        await hass.async_block_till_done()
    reload.assert_not_called()
    assert hass.states.get(ids["now_playing"]).state != "unavailable"
    assert {key: _id(hass, platform, key) for platform, key in PLAYGUARD} == {k: ids[k] for _, k in PLAYGUARD}


async def test_accounts_stay_unavailable_with_playguard_closed(
    hass: HomeAssistant, mqtt_mock, tree_entry, state: dict
) -> None:
    tree_entry.add_to_hass(hass)
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "sensor", DOMAIN, f"{CONSOLE_ID}_account_0123456789abcdef_today", config_entry=tree_entry
    )
    await _start(hass, tree_entry, state)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{CONSOLE_ID}_account_0123456789abcdef_today")
    assert entity_id is not None
    async_fire_mqtt_message(hass, f"{TREE}/capabilities", _capabilities("playshelf"))
    await hass.async_block_till_done()
    assert registry.async_get_entity_id("sensor", DOMAIN, f"{CONSOLE_ID}_account_0123456789abcdef_today") == entity_id
    assert hass.states.get(entity_id).state == "unavailable"


async def test_unknown_modules_remove_nothing(hass: HomeAssistant, mqtt_mock, tree_entry, state: dict) -> None:
    """No `modules` (a document we do not know the shape of): PlayGuard stays."""
    await _start(hass, tree_entry, state)
    async_fire_mqtt_message(hass, f"{TREE}/capabilities", json.dumps({"schema": 1, "platform": "switch"}), retain=True)
    await hass.async_block_till_done()
    for platform, key in PLAYGUARD:
        assert _id(hass, platform, key), key
    assert CONF_UNPUBLISHED not in tree_entry.data


async def test_the_marker_of_older_entries_is_dropped(hass: HomeAssistant, mqtt_mock, tree_entry) -> None:
    """An entry below 1.4 that kept PlayGuard closed in `unpublished`: the marker
    goes (what the user turned off in PlayGuard stays), the entities are created."""
    tree_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        tree_entry, data={**tree_entry.data, CONF_UNPUBLISHED: [CLOSED_MARKER, "icons"]}, minor_version=3
    )
    assert await hass.config_entries.async_setup(tree_entry.entry_id)
    await hass.async_block_till_done()
    assert tree_entry.minor_version == 4
    assert tree_entry.data[CONF_UNPUBLISHED] == ["icons"]
    for platform, key in PLAYGUARD:
        if key != "now_playing_icon":
            assert _id(hass, platform, key), key


async def test_the_marker_alone_leaves_no_key(hass: HomeAssistant, mqtt_mock, tree_entry) -> None:
    tree_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        tree_entry, data={**tree_entry.data, CONF_UNPUBLISHED: [CLOSED_MARKER]}, minor_version=3
    )
    assert await hass.config_entries.async_setup(tree_entry.entry_id)
    await hass.async_block_till_done()
    assert CONF_UNPUBLISHED not in tree_entry.data


async def test_the_agent_says_how_it_is_doing(hass: HomeAssistant, mqtt_mock, tree_entry, state: dict) -> None:
    """The agent's own diagnostics, from the system document's `agent` block."""
    registry = er.async_get(hass)
    for key in ("agent_memory", "agent_uptime"):
        registry.async_get_or_create("sensor", DOMAIN, f"{CONSOLE_ID}_{key}", disabled_by=None)
    tree_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(tree_entry.entry_id)
    await hass.async_block_till_done()
    system = {
        **fixture("system.json"),
        "agent": {
            "uptime_s": 7200,
            "heap_used": 409600,
            "heap_total": 1572864,
            "protocols": {"relay": 1, "ipc": 3},
            "module": False,
        },
    }
    async_fire_mqtt_message(hass, f"{TREE}/system", json.dumps(system), retain=True)
    await hass.async_block_till_done()
    memory = hass.states.get(_id(hass, Platform.SENSOR, "agent_memory") or "")
    uptime = hass.states.get(_id(hass, Platform.SENSOR, "agent_uptime") or "")
    assert (
        memory is not None and float(memory.state) == 409600.0
    )  # bytes (the suggested unit is the registry's, for a new entity)
    assert uptime is not None and float(uptime.state) == 7200.0  # seconds
