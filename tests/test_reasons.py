"""A sensor with no value for a reason the state gives shows the reason, not `unknown`."""

from __future__ import annotations

from copy import deepcopy

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.boreale.const import CONF_AUTO_HANDLED, DOMAIN
from custom_components.boreale.reasons import REASONS, empty_reason

from .conftest import CONSOLE_ID, _async_setup, fixture, publish


def _keep_enabled(hass: HomeAssistant, entry) -> None:
    """As if the user had these entities on: the integration does not disable them (tests/test_functions.py)."""
    handled = [*REASONS]
    hass.config_entries.async_update_entry(entry, data={**entry.data, CONF_AUTO_HANDLED: handled})


def _state(hass: HomeAssistant, key: str):
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{CONSOLE_ID}_{key}")
    assert entity_id, key
    state = hass.states.get(entity_id)
    assert state is not None
    return state


async def test_reason_then_number_again(hass: HomeAssistant, setup) -> None:
    state = fixture("state.json")
    _keep_enabled(hass, setup)
    remaining = _state(hass, "screen_time_remaining")
    assert remaining.state == "45" and remaining.attributes["unit_of_measurement"] == "min"

    off = deepcopy(state)
    off["timer"].update(enabled=False, remaining_min=None, extended_today_min=None)
    off["week"].update(budget_min=0, played_min=None, left_min=None)
    off["breaks"].update(interval_min=0, next_ts=None)
    publish(hass, "state", off)
    await hass.async_block_till_done()
    for key, reason in (
        ("screen_time_remaining", "not_activated"),
        ("extended_screen_time", "not_activated"),
        ("week_left", "not_activated"),
        ("week_played", "not_activated"),
        ("next_break", "not_activated"),
    ):
        s = _state(hass, key)
        assert s.state == reason, key
        assert s.attributes["device_class"] == "enum", key
        assert "unit_of_measurement" not in s.attributes and "state_class" not in s.attributes, key

    no_limit = deepcopy(state)
    no_limit["timer"].update(remaining_min=None, extended_today_min=None, limit_today_min=None)
    publish(hass, "state", no_limit)
    await hass.async_block_till_done()
    assert _state(hass, "screen_time_remaining").state == "not_applicable"

    nobody = deepcopy(state)
    nobody["breaks"].update(next_ts=None)  # on, but none armed
    publish(hass, "state", nobody)
    await hass.async_block_till_done()
    assert _state(hass, "next_break").state == "not_applicable"

    publish(hass, "state", state)
    await hass.async_block_till_done()
    back = _state(hass, "screen_time_remaining")
    assert back.state == "45" and back.attributes["unit_of_measurement"] == "min"
    assert back.attributes["device_class"] == "duration" and back.attributes["state_class"] == "measurement"
    assert _state(hass, "next_break").attributes["device_class"] == "timestamp"


async def test_unknown_when_the_state_does_not_say(hass: HomeAssistant, setup) -> None:
    """An older agent that says nothing of the week: still unknown."""
    state = fixture("state.json")
    del state["week"]
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert _state(hass, "week_left").state == "unknown"


def test_rules() -> None:
    assert empty_reason("screen_time_remaining", None) is None
    assert empty_reason("battery", {"timer": {}}) is None
    assert empty_reason("screen_time_remaining", {"timer": {"enabled": True}}) == "not_applicable"
    assert empty_reason("week_left", {"week": {"budget_min": None}}) == "not_activated"
    assert empty_reason("week_left", {"week": {"budget_min": 60}}) is None


async def test_first_seen_with_a_reason(hass: HomeAssistant, mqtt_mock, entry) -> None:
    """Added while empty, the sensor still turns into its number later."""
    off = fixture("state.json")
    off["timer"].update(enabled=False, remaining_min=None)
    registry = er.async_get(hass)
    registry.async_get_or_create("sensor", DOMAIN, f"{CONSOLE_ID}_screen_time_remaining", disabled_by=None)
    entry.add_to_hass(hass)
    _keep_enabled(hass, entry)
    await _async_setup(hass, entry, off)
    assert _state(hass, "screen_time_remaining").state == "not_activated"
    publish(hass, "state", fixture("state.json"))
    await hass.async_block_till_done()
    back = _state(hass, "screen_time_remaining")
    assert back.state == "45" and back.attributes["unit_of_measurement"] == "min"
    assert back.attributes["state_class"] == "measurement"


def test_rules_without_the_documents() -> None:
    assert empty_reason("screen_time_remaining", {}) is None
    assert empty_reason("week_left", {}) is None
    assert empty_reason("next_break", {}) is None
    assert empty_reason("next_break", {"breaks": {"interval_min": 0}}) == "not_activated"
    assert empty_reason("next_break", {"breaks": {"interval_min": 30}}) == "not_applicable"
    assert empty_reason("next_break", {"breaks": {"interval_min": 30, "next_ts": 1}}) is None


def test_inactive_keys() -> None:
    from custom_components.boreale.reasons import inactive_keys

    state = fixture("state.json")
    inactive, active = inactive_keys(state)
    assert not inactive and "week_left" in active
    off = deepcopy(state)
    off["timer"]["enabled"] = False
    off["week"]["budget_min"] = 0
    inactive, active = inactive_keys(off)
    assert inactive == {"screen_time_remaining", "extended_screen_time", "week_played", "week_left"}
    assert active == {"next_break"}
    # A timer with no limit today is on; what the state does not speak of is neither.
    no_limit = deepcopy(state)
    no_limit["timer"]["limit_today_min"] = None
    assert "screen_time_remaining" in inactive_keys(no_limit)[1]
    assert inactive_keys({"timer": {}}) == (set(), set())
    assert inactive_keys(None) == (set(), set())
