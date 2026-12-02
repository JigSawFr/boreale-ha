"""The sensors of a function the console has off are disabled once; a repair
offers to enable them when the function is back."""

from __future__ import annotations

from copy import deepcopy

from homeassistant.components.repairs import repairs_flow_manager
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.entity_registry import RegistryEntryDisabler
from homeassistant.setup import async_setup_component

from custom_components.boreale.const import CONF_AUTO_DISABLED, CONF_AUTO_HANDLED, DOMAIN

from .conftest import CONSOLE_ID, fixture, publish

OFF = ("screen_time_remaining", "extended_screen_time", "week_played", "week_left", "next_break")
ISSUE = f"functions_back_{CONSOLE_ID}"


def _off_state() -> dict:
    off = deepcopy(fixture("state.json"))
    off["timer"].update(enabled=False, remaining_min=None, extended_today_min=None)
    off["week"].update(budget_min=0, played_min=None, left_min=None)
    off["breaks"].update(interval_min=0, next_ts=None)
    return off


def _reg(hass: HomeAssistant, key: str) -> er.RegistryEntry:
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{CONSOLE_ID}_{key}")
    assert entity_id, key
    entry = registry.async_get(entity_id)
    assert entry is not None
    return entry


async def _publish(hass: HomeAssistant, doc: dict) -> None:
    publish(hass, "state", doc)
    await hass.async_block_till_done()


async def test_disabled_while_off_then_asked(hass: HomeAssistant, setup_defaults) -> None:
    entry = setup_defaults
    assert await async_setup_component(hass, "repairs", {})
    for key in OFF:
        assert _reg(hass, key).disabled_by is None, key

    await _publish(hass, _off_state())
    for key in OFF:
        assert _reg(hass, key).disabled_by is RegistryEntryDisabler.INTEGRATION, key
    assert set(entry.data[CONF_AUTO_DISABLED]) == set(OFF)
    assert not ir.async_get(hass).async_get_issue(DOMAIN, ISSUE)
    # Other entities are left alone: the controls that turn the function on stay.
    for key in ("week_budget", "break_interval"):
        entity_id = er.async_get(hass).async_get_entity_id("number", DOMAIN, f"{CONSOLE_ID}_{key}")
        assert er.async_get(hass).async_get(entity_id).disabled_by is None, key

    # The function is back on: a repair, nothing enabled by itself.
    await _publish(hass, fixture("state.json"))
    issue = ir.async_get(hass).async_get_issue(DOMAIN, ISSUE)
    assert issue and issue.is_fixable and issue.translation_key == "functions_back"
    assert issue.translation_placeholders["name"] == "Salon"
    assert _reg(hass, "next_break").disabled_by is RegistryEntryDisabler.INTEGRATION

    flows = repairs_flow_manager(hass)
    result = await flows.async_init(DOMAIN, context={"issue_id": ISSUE})
    assert result["type"] is FlowResultType.MENU and result["menu_options"] == ["enable", "ignore"]
    result = await flows.async_configure(result["flow_id"], {"next_step_id": "enable"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    for key in OFF:
        assert _reg(hass, key).disabled_by is None, key
    assert not ir.async_get(hass).async_get_issue(DOMAIN, ISSUE)
    assert set(entry.data[CONF_AUTO_HANDLED]) == set(OFF) and not entry.data[CONF_AUTO_DISABLED]

    # Never disabled again.
    await _publish(hass, _off_state())
    for key in OFF:
        assert _reg(hass, key).disabled_by is None, key


async def test_ignore_keeps_them_disabled(hass: HomeAssistant, setup_defaults) -> None:
    assert await async_setup_component(hass, "repairs", {})
    await _publish(hass, _off_state())
    await _publish(hass, fixture("state.json"))
    flows = repairs_flow_manager(hass)
    result = await flows.async_init(DOMAIN, context={"issue_id": ISSUE})
    result = await flows.async_configure(result["flow_id"], {"next_step_id": "ignore"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    for key in OFF:
        assert _reg(hass, key).disabled_by is RegistryEntryDisabler.INTEGRATION, key
    assert not ir.async_get(hass).async_get_issue(DOMAIN, ISSUE)
    await _publish(hass, _off_state())
    await _publish(hass, fixture("state.json"))
    assert not ir.async_get(hass).async_get_issue(DOMAIN, ISSUE)  # not asked again


async def test_the_users_choices_are_kept(hass: HomeAssistant, setup_defaults) -> None:
    entry = setup_defaults
    registry = er.async_get(hass)
    mine = _reg(hass, "week_left")
    registry.async_update_entity(mine.entity_id, disabled_by=RegistryEntryDisabler.USER)
    await hass.async_block_till_done()

    await _publish(hass, _off_state())
    assert _reg(hass, "week_left").disabled_by is RegistryEntryDisabler.USER
    assert "week_left" in entry.data[CONF_AUTO_HANDLED] and "week_left" not in entry.data[CONF_AUTO_DISABLED]

    # Turned on again by the user while the function is off: not disabled again, nor asked about.
    registry.async_update_entity(_reg(hass, "next_break").entity_id, disabled_by=None)
    await hass.async_block_till_done()
    await _publish(hass, _off_state())
    assert _reg(hass, "next_break").disabled_by is None
    await _publish(hass, fixture("state.json"))
    await _publish(hass, _off_state())
    assert _reg(hass, "next_break").disabled_by is None
    issue = ir.async_get(hass).async_get_issue(DOMAIN, ISSUE)
    assert not issue or "Next break" not in issue.translation_placeholders["entities"]
