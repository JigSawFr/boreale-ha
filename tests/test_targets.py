"""The actions' target: devices, entities, and the areas, floors or labels that
hold them, for one console or several."""

from __future__ import annotations

import json

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
    label_registry as lr,
)
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_mqtt_message

from custom_components.boreale.const import CONF_CONSOLE_ID, CONF_PREFIX, CONF_TAKE_OVER, DOMAIN

from .conftest import BASE, CONSOLE_ID

SECOND_ID = "e5f6a7b8"
SECOND_BASE = f"playguard/{SECOND_ID}"


@pytest.fixture
async def two(hass: HomeAssistant, setup, state: dict) -> MockConfigEntry:
    """A second console, online next to the first."""
    second = MockConfigEntry(
        domain=DOMAIN,
        title="Chambre",
        unique_id=SECOND_ID,
        data={CONF_CONSOLE_ID: SECOND_ID, CONF_PREFIX: "playguard"},
        options={CONF_TAKE_OVER: True},
        minor_version=3,
    )
    second.add_to_hass(hass)
    assert await hass.config_entries.async_setup(second.entry_id)
    await hass.async_block_till_done()
    async_fire_mqtt_message(hass, f"{SECOND_BASE}/availability", "online", retain=True)
    second_state = {**state, "console": {**state["console"], "name": "Chambre"}}
    async_fire_mqtt_message(hass, f"{SECOND_BASE}/state", json.dumps(second_state), retain=True)
    await hass.async_block_till_done()
    return second


def _device(hass: HomeAssistant, console_id: str, entry: MockConfigEntry) -> dr.DeviceEntry:
    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, console_id), entry.entry_id)
    assert device
    return device


def _sent(mqtt_mock, order: str) -> list[str]:
    return [c.args[0] for c in mqtt_mock.async_publish.call_args_list if c.args[0].endswith(f"/{order}/set")]


async def test_area_reaches_every_console_in_it(hass: HomeAssistant, setup, two, mqtt_mock) -> None:
    """« 15 minutes for every console »: one area (or label) holding them."""
    area = ar.async_get(hass).async_create("Étage")
    label = lr.async_get(hass).async_create("Enfants")
    registry = dr.async_get(hass)
    for console_id, entry in ((CONSOLE_ID, setup), (SECOND_ID, two)):
        device = _device(hass, console_id, entry)
        registry.async_update_device(device.id, area_id=area.id, labels={label.label_id})
    mqtt_mock.async_publish.reset_mock()
    await hass.services.async_call(DOMAIN, "add_bonus_time", {"area_id": area.id, "minutes": 15}, blocking=True)
    await hass.services.async_call(DOMAIN, "sync_now", {"label_id": label.label_id}, blocking=True)
    assert sorted(_sent(mqtt_mock, "add_bonus_time")) == [
        f"{BASE}/add_bonus_time/set",
        f"{SECOND_BASE}/add_bonus_time/set",
    ]
    assert sorted(_sent(mqtt_mock, "sync_now")) == [f"{BASE}/sync_now/set", f"{SECOND_BASE}/sync_now/set"]


async def test_an_entity_or_a_list_of_devices(hass: HomeAssistant, setup, two, mqtt_mock) -> None:
    entity_id = er.async_get(hass).async_get_entity_id("number", DOMAIN, f"{SECOND_ID}_limit_mon")
    assert entity_id
    mqtt_mock.async_publish.reset_mock()
    await hass.services.async_call(DOMAIN, "set_limits", {"entity_id": entity_id, "minutes": 30}, blocking=True)
    assert _sent(mqtt_mock, "limit_uniform") == [f"{SECOND_BASE}/limit_uniform/set"]
    mqtt_mock.async_publish.reset_mock()
    devices = [_device(hass, CONSOLE_ID, setup).id, _device(hass, SECOND_ID, two).id]
    await hass.services.async_call(DOMAIN, "set_limits", {"device_id": devices, "minutes": 45}, blocking=True)
    assert len(_sent(mqtt_mock, "limit_uniform")) == 2  # another value: 30 again would be dropped as a repeat


async def test_nothing_targeted(hass: HomeAssistant, setup, mqtt_mock) -> None:
    """No target, a device that does not exist, or an area without a console."""
    area = ar.async_get(hass).async_create("Cuisine")
    for data in ({}, {"device_id": "not-a-device"}, {"area_id": area.id}):
        with pytest.raises(ServiceValidationError) as err:
            await hass.services.async_call(DOMAIN, "sync_now", data, blocking=True)
        assert err.value.translation_key == "no_console_targeted"


async def test_profile_checked_on_every_console_first(hass: HomeAssistant, setup, two, mqtt_mock, state: dict) -> None:
    """A profile one console lacks changes none of them."""
    publishing = {**state, "profiles": ["Weekdays"]}
    async_fire_mqtt_message(hass, f"{SECOND_BASE}/state", json.dumps(publishing))
    await hass.async_block_till_done()
    devices = [_device(hass, CONSOLE_ID, setup).id, _device(hass, SECOND_ID, two).id]
    mqtt_mock.async_publish.reset_mock()
    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN, "apply_profile", {"device_id": devices, "profile": "Holidays"}, blocking=True
        )
    assert err.value.translation_key == "no_such_profile"
    assert _sent(mqtt_mock, "profile") == []


async def test_one_refusal_does_not_stop_the_others(hass: HomeAssistant, setup, two, mqtt_mock) -> None:
    """Orders refused on the first console (the order check): the second is still sent."""
    first = setup.runtime_data
    original = first.check_order

    def refuse(*args, **kwargs):
        raise HomeAssistantError("nope")

    first.check_order = refuse
    try:
        devices = [_device(hass, CONSOLE_ID, setup).id, _device(hass, SECOND_ID, two).id]
        mqtt_mock.async_publish.reset_mock()
        with pytest.raises(HomeAssistantError):
            await hass.services.async_call(DOMAIN, "sync_now", {"device_id": devices}, blocking=True)
    finally:
        first.check_order = original
    assert _sent(mqtt_mock, "sync_now") == [f"{SECOND_BASE}/sync_now/set"]


async def test_play_time_one_or_several(hass: HomeAssistant, setup, two) -> None:
    one = await hass.services.async_call(
        DOMAIN, "get_play_time", {"device_id": _device(hass, CONSOLE_ID, setup).id}, blocking=True, return_response=True
    )
    assert one["console"] == "Salon"
    both = await hass.services.async_call(
        DOMAIN,
        "get_play_time",
        {"device_id": [_device(hass, CONSOLE_ID, setup).id, _device(hass, SECOND_ID, two).id], "period": "week"},
        blocking=True,
        return_response=True,
    )
    assert sorted(c["console"] for c in both["consoles"]) == ["Chambre", "Salon"]
