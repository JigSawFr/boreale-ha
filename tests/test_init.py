"""A console on the broker: its entities, its orders, its events."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from homeassistant.components.diagnostics import REDACTED
from homeassistant.components.repairs import repairs_flow_manager
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import (
    STATE_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    EntityCategory,
    __version__ as HA_VERSION,
)
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr, entity_registry as er, issue_registry as ir
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
import probatio
import pytest
from pytest_homeassistant_custom_component.components.diagnostics import get_diagnostics_for_config_entry

from custom_components.boreale.const import CONF_APP_CLOSED_HOURS, CONF_KEEP_VALUES, CONF_TAKE_OVER, DOMAIN
from custom_components.boreale.entities import ENTITIES

from .conftest import BASE, CONSOLE_ID, fixture, publish, stamped


def _published(mqtt_mock) -> list[tuple]:
    """What was published: (topic, payload, qos, retain) per message."""
    return [c.args for c in mqtt_mock.async_publish.call_args_list]


def _id(platform: str, key: str, hass: HomeAssistant) -> str:
    entity_id = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"{CONSOLE_ID}_{key}")
    assert entity_id, key
    return entity_id


async def test_entities_from_the_state(hass: HomeAssistant, setup) -> None:
    def state(platform: str, key: str) -> str:
        return hass.states.get(_id(platform, key, hass)).state

    assert state("binary_sensor", "parental_controls_enabled") == STATE_ON
    assert state("binary_sensor", "limit_reached") == STATE_OFF
    assert state("binary_sensor", "online") == STATE_ON
    assert state("sensor", "used_screen_time") == "75"
    used = hass.states.get(_id("sensor", "used_screen_time", hass))
    assert used.attributes["state_class"] == "total_increasing"  # back to 0 at midnight
    assert state("sensor", "screen_time_remaining") == "45"
    assert state("sensor", "now_playing") == "Moonhop Odyssey"
    assert state("sensor", "firmware") == "23.0.1"
    assert state("number", "limit_mon") == "120"
    assert state("number", "limit_sat") == "1440"
    assert state("number", "limit_uniform") == STATE_UNKNOWN  # the days differ
    assert state("number", "break_interval") == "30"
    assert state("number", "break_pause") == "5"
    assert state("sensor", "next_break") == "2026-09-21T14:13:20+00:00"  # POSIX seconds
    assert state("number", "week_budget") == "300"
    assert state("sensor", "week_played") == "190"
    assert state("sensor", "week_left") == "110"
    assert state("time", "bedtime_alarm") == "21:30:00"
    assert state("time", "bedtime_end_time") == "06:00:00"
    assert state("switch", "bedtime_enabled") == STATE_ON
    assert state("switch", "vr_restricted") == STATE_UNKNOWN  # null: not read
    assert state("select", "restriction_level") == "child"
    profile = hass.states.get(_id("select", "profile", hass))
    assert profile.attributes["options"] == ["School week", "Holidays"]

    log = hass.states.get(_id("sensor", "used_screen_time_log", hass))
    assert log.state == "74"
    assert log.attributes["games"] == {"Moonhop Odyssey": 60, "Kart Rally Deluxe": 14}

    # The integration's own diagnostics: the link, and the agent.
    registry = er.async_get(hass)
    assert registry.async_get(_id("binary_sensor", "online", hass)).entity_category is EntityCategory.DIAGNOSTIC
    assert registry.async_get(_id("binary_sensor", "agent", hass)).entity_category is EntityCategory.DIAGNOSTIC
    assert registry.async_get(_id("button", "sync_now", hass)).entity_category is EntityCategory.DIAGNOSTIC

    # The device is the console as Nintendo names it, its system as its
    # software (the model comes with the system document).
    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, CONSOLE_ID), setup.entry_id)
    assert (device.name, device.manufacturer, device.model, device.model_id) == (
        "Salon",
        "Nintendo",
        "Nintendo Switch",
        None,
    )
    assert device.sw_version == "23.0.1 · Atmosphère 1.12.0" and device.hw_version is None


async def test_what_few_dashboards_need_is_off(hass: HomeAssistant, setup_defaults) -> None:
    """As in PlayGuard's own discovery: the rarely needed and the private are
    off until turned on on the device page, the rest is on."""
    registry = er.async_get(hass)
    entries = er.async_entries_for_config_entry(registry, setup_defaults.entry_id)
    off = {e.unique_id.removeprefix(f"{CONSOLE_ID}_") for e in entries if e.disabled_by}
    assert off == {d.key for d in ENTITIES if not d.enabled}
    assert {"serial", "ssid", "agent", "model", "ip_address", "last_order", "used_screen_time", "limit_mon"} <= off
    assert not {"battery", "sd_free", "used_screen_time_log", "console_lock", "games_installed", "last_seen"} & off
    assert hass.states.get(_id("sensor", "battery", hass)) is not None
    assert hass.states.get(_id("sensor", "model", hass)) is None


async def test_last_values_while_offline(
    hass: HomeAssistant, setup, mqtt_mock, caplog: pytest.LogCaptureFixture
) -> None:
    """The console's last will, logged once: its entities keep their last
    values (the option's default), controls included, whose orders wait on
    the broker, as the actions' do."""
    used = hass.states.get(_id("sensor", "used_screen_time", hass)).state
    asleep = hass.states.get(_id("binary_sensor", "pin_set", hass)).state
    publish(hass, "availability", "offline")
    publish(hass, "availability", "offline")
    await hass.async_block_till_done()
    assert hass.states.get(_id("binary_sensor", "online", hass)).state == STATE_OFF
    assert hass.states.get(_id("number", "limit_mon", hass)).state == "120"
    for platform, key in (("switch", "console_lock"), ("button", "sync_now")):
        assert hass.states.get(_id(platform, key, hass)).state != STATE_UNAVAILABLE, key
    assert hass.states.get(_id("sensor", "used_screen_time", hass)).state == used != STATE_UNAVAILABLE
    assert hass.states.get(_id("binary_sensor", "pin_set", hass)).state == asleep != STATE_UNAVAILABLE
    assert hass.states.get(_id("event", "events", hass)).state != STATE_UNAVAILABLE
    assert caplog.text.count("Salon is offline") == 1
    assert "its entities keep their last values" in caplog.text

    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, CONSOLE_ID), setup.entry_id)
    mqtt_mock.async_publish.reset_mock()
    await hass.services.async_call(DOMAIN, "add_bonus_time", {"device_id": device.id, "minutes": 15}, blocking=True)
    await hass.services.async_call(
        "number", "set_value", {"entity_id": _id("number", "limit_mon", hass), "value": 90}, blocking=True
    )
    published = _published(mqtt_mock)
    assert published[0] == (f"{BASE}/add_bonus_time/set", stamped("15"), 1, True)
    assert len(published) == 2 and published[1][1:] == ("90", 1, True)  # retained: it waits for the console

    publish(hass, "availability", "online")
    publish(hass, "availability", "online")
    await hass.async_block_till_done()
    assert hass.states.get(_id("number", "limit_mon", hass)).state == "120"
    assert caplog.text.count("Salon is back online") == 1


async def test_all_unavailable_while_offline_without_the_last_values(
    hass: HomeAssistant, setup, caplog: pytest.LogCaptureFixture
) -> None:
    """With the option off, every entity but *Online* is unavailable while
    the console is off the broker."""
    hass.config_entries.async_update_entry(setup, options={CONF_TAKE_OVER: True, CONF_KEEP_VALUES: False})
    publish(hass, "availability", "offline")
    await hass.async_block_till_done()
    assert hass.states.get(_id("binary_sensor", "online", hass)).state == STATE_OFF
    for platform, key in (
        ("number", "limit_mon"),
        ("event", "events"),
        ("sensor", "used_screen_time"),
        ("binary_sensor", "pin_set"),
    ):
        assert hass.states.get(_id(platform, key, hass)).state == STATE_UNAVAILABLE, key
    assert "its entities are unavailable" in caplog.text


async def test_unavailable_before_the_state(hass: HomeAssistant, mqtt_mock, entry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(_id("number", "limit_uniform", hass)).state == STATE_UNAVAILABLE
    assert hass.states.get(_id("binary_sensor", "online", hass)).state == STATE_UNAVAILABLE


async def test_waits_for_mqtt(hass: HomeAssistant, entry) -> None:
    entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    assert entry.error_reason_translation_key == "mqtt_not_ready"


async def test_takes_over_the_native_discovery(hass: HomeAssistant, setup, mqtt_mock) -> None:
    assert (f"{BASE}/discovery/set", "OFF", 1, True) in _published(mqtt_mock)
    count = mqtt_mock.async_publish.call_count
    # Once: the console clears it, its next state says so.
    publish(hass, "state", fixture("state.json"))
    await hass.async_block_till_done()
    assert mqtt_mock.async_publish.call_count == count


async def test_tells_the_console_its_version(hass: HomeAssistant, setup, mqtt_mock) -> None:
    """Retained, once at set-up: PlayGuard warns of a newer release of the integration."""
    manifest = json.loads((Path(__file__).parents[1] / "custom_components/boreale/manifest.json").read_text())
    told = [p for p in _published(mqtt_mock) if p[0] == f"{BASE}/integration"]
    assert len(told) == 1
    _topic, payload, qos, retain = told[0]
    assert (qos, retain) == (1, True)
    assert json.loads(payload) == {"schema": 1, "version": manifest["version"], "homeassistant": HA_VERSION}


async def test_version_not_told(hass: HomeAssistant, mqtt_mock, entry, caplog: pytest.LogCaptureFixture) -> None:
    """The broker refusing it does not fail the set-up."""
    entry.add_to_hass(hass)
    with patch(
        "custom_components.boreale.coordinator.mqtt.async_publish", side_effect=HomeAssistantError("MQTT is gone")
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert "could not tell the console the integration's version" in caplog.text


async def test_orders(hass: HomeAssistant, setup, mqtt_mock) -> None:
    mqtt_mock.async_publish.reset_mock()
    await hass.services.async_call(
        "number", "set_value", {"entity_id": _id("number", "limit_mon", hass), "value": 90}, blocking=True
    )
    await hass.services.async_call(
        "time", "set_value", {"entity_id": _id("time", "bedtime_alarm", hass), "time": "21:00:00"}, blocking=True
    )
    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": _id("switch", "console_lock", hass)}, blocking=True
    )
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": _id("select", "restriction_level", hass), "option": "teen"},
        blocking=True,
    )
    await hass.services.async_call(
        "button", "press", {"entity_id": _id("button", "add_bonus_time_30", hass)}, blocking=True
    )
    assert _published(mqtt_mock) == [
        (f"{BASE}/limit_mon/set", "90", 1, True),
        (f"{BASE}/bedtime_alarm/set", "21:00", 1, True),
        (f"{BASE}/console_lock/set", "OFF", 1, True),
        (f"{BASE}/restriction_level/set", "teen", 1, True),
        (f"{BASE}/add_bonus_time_30/set", stamped("PRESS"), 1, True),
    ]


async def test_restriction_level_unrestricted(hass: HomeAssistant, setup, mqtt_mock, state) -> None:
    """PlayGuard's level "none" is the option "unrestricted"; its order is still "none"."""
    state["controls"]["level"] = "none"
    publish(hass, "state", state)
    await hass.async_block_till_done()
    entity_id = _id("select", "restriction_level", hass)
    select = hass.states.get(entity_id)
    assert select.state == "unrestricted" and "none" not in select.attributes["options"]
    mqtt_mock.async_publish.reset_mock()
    await hass.services.async_call(
        "select", "select_option", {"entity_id": entity_id, "option": "unrestricted"}, blocking=True
    )
    assert _published(mqtt_mock) == [(f"{BASE}/restriction_level/set", "none", 1, True)]


async def test_orders_the_console_would_refuse(hass: HomeAssistant, setup, mqtt_mock, state) -> None:
    state["link"]["remote_timer_writes"] = False
    publish(hass, "state", state)
    await hass.async_block_till_done()
    mqtt_mock.async_publish.reset_mock()
    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            "number", "set_value", {"entity_id": _id("number", "limit_mon", hass), "value": 90}, blocking=True
        )
    assert err.value.translation_key == "timer_writes_disabled"
    # Unlocking needs them; locking again and the restrictions do not.
    lock = _id("lock", "parental_controls", hass)
    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call("lock", "unlock", {"entity_id": lock}, blocking=True)
    assert err.value.translation_key == "timer_writes_disabled"
    await hass.services.async_call("lock", "lock", {"entity_id": lock}, blocking=True)
    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": _id("switch", "vr_restricted", hass)}, blocking=True
    )
    assert _published(mqtt_mock) == [
        (f"{BASE}/parental_controls/set", stamped("LOCK"), 1, True),
        (f"{BASE}/vr_restricted/set", "ON", 1, True),
    ]

    state["console"]["read_only"] = True
    publish(hass, "state", state)
    await hass.async_block_till_done()
    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call("button", "press", {"entity_id": _id("button", "sync_now", hass)}, blocking=True)
    assert err.value.translation_key == "read_only"


async def test_events(hass: HomeAssistant, setup) -> None:
    entity_id = _id("event", "events", hass)
    publish(
        hass,
        "event",
        {
            "schema": 1,
            "source": "app",
            "ts": 1,
            "event_type": "command_rejected",
            "entity": "limit_mon",
            "payload": "5000",
            "reason": "out_of_range",
            "rc": None,
        },
        retain=False,
    )
    await hass.async_block_till_done()
    event = hass.states.get(entity_id)
    assert event.attributes["event_type"] == "command_rejected"
    assert event.attributes["reason"] == "out_of_range" and event.attributes["entity"] == "limit_mon"
    assert "game" not in event.attributes  # an order's event: no game

    # What the console did on its own: the game by its name.
    warning = {"schema": 1, "source": "agent", "ts": 2, "event_type": "time_warning", "app_id": "0100000000010000"}
    publish(hass, "event", {**warning, "minutes_left": 10, "blocked_by": None})
    await hass.async_block_till_done()
    event = hass.states.get(entity_id)
    assert event.attributes["event_type"] == "time_warning" and event.attributes["minutes_left"] == 10
    assert event.attributes["game"] == "Moonhop Odyssey" and event.attributes["app_id"] == "0100000000010000"
    blocked = {"schema": 1, "source": "agent", "ts": 3, "event_type": "play_blocked", "app_id": None}
    publish(hass, "event", {**blocked, "minutes_left": None, "blocked_by": "bedtime"})
    await hass.async_block_till_done()
    event = hass.states.get(entity_id)
    assert event.attributes["blocked_by"] == "bedtime" and event.attributes["game"] is None


async def test_week_and_names(hass: HomeAssistant, setup) -> None:
    activity = fixture("activity.json")  # the agent's play log: today's, until the app writes the week
    activity["local_date"] = "2026-10-04"
    activity["per_app"] = [{"app_id": "0100000000010000", "min": 70}, {"app_id": "01000A10041EA000", "min": 5}]
    activity["per_app"] += [{"app_id": "0100000000020000", "min": 12}, {"app_id": "0100000000010000", "min": "x"}]
    publish(hass, "activity", activity)
    publish(
        hass,
        "week",
        {
            "schema": 1,
            "ts": 1,
            "days": ["2026-10-03", "2026-10-04"],
            "games": [{"app_id": "0100000000010000", "min": [30, 60]}, {"app_id": "01000A10041EA000", "min": [0, 15]}],
        },
    )
    await hass.async_block_till_done()
    week = hass.states.get(_id("sensor", "week_play_time", hass))
    assert week.attributes["unit_of_measurement"] == "h"  # minutes, shown in hours
    assert week.attributes["days"] == {"2026-10-03": 30, "2026-10-04": 97}  # 70 + 15 (the week's is more) + 12
    assert week.attributes["games"] == {"Moonhop Odyssey": 100, "Kart Rally Deluxe": 15, "0100000000020000": 12}

    # The app no longer runs: the agent's finished day and today's log move the week on.
    final = fixture("activity.json") | {"local_date": "2026-10-05", "final": True}
    final["per_app"] = [{"app_id": "0100000000010000", "min": 40}]
    publish(hass, "activity/2026-10-05", final)
    activity["local_date"] = "2026-10-06"
    activity["per_app"] = [{"app_id": "01000A10041EA000", "min": 20}]
    publish(hass, "activity", activity)
    await hass.async_block_till_done()
    week = hass.states.get(_id("sensor", "week_play_time", hass))
    days = week.attributes["days"]
    assert list(days) == [f"2026-09-{d}" for d in (30,)] + [f"2026-10-0{d}" for d in range(1, 7)]
    assert days == {"2026-09-30": 0, "2026-10-01": 0, "2026-10-02": 0, "2026-10-03": 30, "2026-10-04": 75,
                    "2026-10-05": 40, "2026-10-06": 20}  # fmt: skip
    assert week.state == "2.75"
    assert week.attributes["games"]["Moonhop Odyssey"] == 130

    publish(hass, "activity/2026-10-05", "")  # cleared by the console
    await hass.async_block_till_done()
    assert hass.states.get(_id("sensor", "week_play_time", hass)).attributes["days"]["2026-10-05"] == 0


async def test_break_orders(hass: HomeAssistant, setup, mqtt_mock) -> None:
    mqtt_mock.async_publish.reset_mock()
    for key, value in (("break_interval", 45), ("break_pause", 10)):
        await hass.services.async_call(
            "number", "set_value", {"entity_id": _id("number", key, hass), "value": value}, blocking=True
        )
    assert _published(mqtt_mock) == [
        (f"{BASE}/break_interval/set", "45", 1, True),
        (f"{BASE}/break_pause/set", "10", 1, True),
    ]


async def test_week_budget_order(hass: HomeAssistant, setup, mqtt_mock) -> None:
    mqtt_mock.async_publish.reset_mock()
    await hass.services.async_call(
        "number", "set_value", {"entity_id": _id("number", "week_budget", hass), "value": 420}, blocking=True
    )
    assert _published(mqtt_mock) == [(f"{BASE}/week_budget/set", "420", 1, True)]


async def test_update_daily_restrictions(hass: HomeAssistant, setup, mqtt_mock) -> None:
    """The fields of Home Assistant's own action: a day's limit, then the bedtime."""
    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, CONSOLE_ID), setup.entry_id)
    mqtt_mock.async_publish.reset_mock()
    await hass.services.async_call(
        DOMAIN,
        "update_daily_restrictions",
        {
            "device_id": device.id,
            "day_of_week": "friday",
            "max_play_time": 120,
            "bedtime_start": "21:00:00",
            "bedtime_end": "07:00:00",
        },
        blocking=True,
    )
    await hass.services.async_call(
        DOMAIN,
        "update_daily_restrictions",
        {"device_id": device.id, "day_of_week": "sunday", "max_play_time": 0},
        blocking=True,
    )
    assert _published(mqtt_mock) == [
        (f"{BASE}/limit_fri/set", "120", 1, True),
        (f"{BASE}/bedtime_alarm/set", "21:00", 1, True),
        (f"{BASE}/bedtime_end_time/set", "07:00", 1, True),
        (f"{BASE}/bedtime_enabled/set", "ON", 1, True),
        (f"{BASE}/limit_sun/set", "0", 1, True),
    ]


async def test_update_daily_restrictions_needs_both_bedtimes(hass: HomeAssistant, setup, mqtt_mock) -> None:
    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, CONSOLE_ID), setup.entry_id)
    mqtt_mock.async_publish.reset_mock()
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN,
            "update_daily_restrictions",
            {"device_id": device.id, "day_of_week": "monday", "max_play_time": 60, "bedtime_start": "21:00:00"},
            blocking=True,
        )
    assert _published(mqtt_mock) == []


async def test_services(hass: HomeAssistant, setup, mqtt_mock) -> None:
    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, CONSOLE_ID), setup.entry_id)
    mqtt_mock.async_publish.reset_mock()
    await hass.services.async_call(DOMAIN, "set_limits", {"device_id": device.id, "minutes": 60}, blocking=True)
    await hass.services.async_call(
        DOMAIN, "set_limits", {"device_id": device.id, "minutes": 45, "day": "today"}, blocking=True
    )
    await hass.services.async_call(
        DOMAIN, "set_limits", {"device_id": device.id, "week": [60, 60, 60, 60, 60, 120, 120]}, blocking=True
    )
    await hass.services.async_call(DOMAIN, "add_bonus_time", {"device_id": device.id, "minutes": 20}, blocking=True)
    await hass.services.async_call(
        DOMAIN, "apply_profile", {"device_id": device.id, "profile": "Holidays"}, blocking=True
    )
    await hass.services.async_call(DOMAIN, "request_report", {"device_id": device.id}, blocking=True)
    assert _published(mqtt_mock) == [
        (f"{BASE}/limit_uniform/set", "60", 1, True),
        (f"{BASE}/max_screentime_today/set", "45", 1, True),
        (f"{BASE}/limits_week/set", "60,60,60,60,60,120,120", 1, True),
        (f"{BASE}/add_bonus_time/set", stamped("20"), 1, True),
        (f"{BASE}/profile/set", "Holidays", 1, True),
        (f"{BASE}/export_report/set", stamped("PRESS"), 1, True),
    ]
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "apply_profile", {"device_id": device.id, "profile": "Nope"}, blocking=True
        )
    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(DOMAIN, "sync_now", {"device_id": "not-a-device"}, blocking=True)
    assert err.value.translation_key == "service_device_not_found"
    with pytest.raises(probatio.Invalid):  # out of bounds: the schema refuses it
        await hass.services.async_call(
            DOMAIN, "add_bonus_time", {"device_id": device.id, "minutes": 500}, blocking=True
        )


async def test_agent_version(hass: HomeAssistant, setup) -> None:
    """PlayGuard updated, its agent not (the update put off): a repair issue."""
    issue_id = f"agent_version_{CONSOLE_ID}"
    system = fixture("system.json")
    system["versions"]["app"] = "1.5.0"
    publish(hass, "system", system)
    await hass.async_block_till_done()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert issue and issue.translation_placeholders == {"name": "Salon", "app": "1.5.0", "agent": "1.2.0"}
    system["versions"]["app"] = "1.2.0+abc1234"  # the full build of the agent's release: no issue
    publish(hass, "system", system)
    await hass.async_block_till_done()
    assert not ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    system["versions"]["app"] = "1.5.0-dev.3+abc1234"  # a development build of a later release
    publish(hass, "system", system)
    await hass.async_block_till_done()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert issue and issue.translation_placeholders["app"] == "1.5.0-dev.3+abc1234"
    # A development build leads to the next release: the agent's version is the last one, its build says.
    system["versions"].update(app="1.4.1-dev.653+21b2899", agent="1.4.0", agent_build="1.4.1-dev.653+21b2899")
    publish(hass, "system", system)
    await hass.async_block_till_done()
    assert not ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    system["versions"]["agent_build"] = "1.4.1-dev.650+0123abc"  # a real lag: the same version, an older build
    publish(hass, "system", system)
    await hass.async_block_till_done()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert issue and issue.translation_placeholders["agent"] == "1.4.1-dev.650+0123abc"
    system["versions"]["agent"] = None  # no agent: nothing to update
    system["versions"]["agent_build"] = None
    publish(hass, "system", system)
    await hass.async_block_till_done()
    assert not ir.async_get(hass).async_get_issue(DOMAIN, issue_id)


async def test_app_last_launch_and_close(hass: HomeAssistant, setup, state) -> None:
    """The agent notes when PlayGuard last opened and closed: two timestamps (null: unknown)."""
    launched, closed = _id("sensor", "app_last_launch", hass), _id("sensor", "app_last_close", hass)
    assert hass.states.get(launched).state == STATE_UNKNOWN
    state["console"].update(app_launched=1_780_000_000, app_closed=1_780_003_600)
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert hass.states.get(launched).state == "2026-05-28T20:26:40+00:00"
    assert hass.states.get(closed).state == "2026-05-28T21:26:40+00:00"
    state["console"].update(app_launched=None, app_closed=0)
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert hass.states.get(launched).state == hass.states.get(closed).state == STATE_UNKNOWN


async def test_app_closed_for_hours(hass: HomeAssistant, setup, state) -> None:
    """PlayGuard closed for a day on a console that is on: a repair issue, gone once it is open."""
    issue_id = f"app_closed_{CONSOLE_ID}"
    now = int(dt_util.utcnow().timestamp())
    state["console"].update(app_launched=now - 30 * 3600, app_closed=now - 26 * 3600)
    publish(hass, "state", state)
    await hass.async_block_till_done()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert issue and issue.translation_placeholders == {"name": "Salon", "hours": "26"}
    assert not issue.is_fixable
    # Closed less than the delay: nothing. Opened since: nothing. Unknown: nothing.
    for launched, closed in ((now - 5 * 3600, now - 2 * 3600), (now, now - 26 * 3600), (None, None), (None, 0)):
        state["console"].update(app_launched=now - 30 * 3600, app_closed=now - 26 * 3600)
        publish(hass, "state", state)
        await hass.async_block_till_done()
        assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
        state["console"].update(app_launched=launched, app_closed=closed)
        publish(hass, "state", state)
        await hass.async_block_till_done()
        assert not ir.async_get(hass).async_get_issue(DOMAIN, issue_id)


async def test_app_closed_off_the_broker_or_off(hass: HomeAssistant, setup, state) -> None:
    """A console off the broker keeps its last state: no new alert; the option 0 turns it off."""
    issue_id = f"app_closed_{CONSOLE_ID}"
    now = int(dt_util.utcnow().timestamp())
    publish(hass, "availability", "offline")
    await hass.async_block_till_done()
    state["console"].update(app_launched=None, app_closed=now - 60 * 3600)
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert not ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    publish(hass, "availability", "online")
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    hass.config_entries.async_update_entry(setup, options={**setup.options, CONF_APP_CLOSED_HOURS: 0})
    await hass.async_block_till_done()
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert not ir.async_get(hass).async_get_issue(DOMAIN, issue_id)


async def test_agent_asleep(hass: HomeAssistant, setup, state) -> None:
    """The agent sleeps with the console, whatever its last state said."""
    agent = _id("binary_sensor", "agent", hass)
    state["link"]["agent"] = True
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert hass.states.get(agent).state == STATE_ON
    publish(hass, "availability", "offline")
    await hass.async_block_till_done()
    assert hass.states.get(agent).state == STATE_OFF
    publish(hass, "availability", "online")
    await hass.async_block_till_done()
    assert hass.states.get(agent).state == STATE_ON


async def test_newer_schema(hass: HomeAssistant, setup, state) -> None:
    """A state of a newer schema is not read: the last one stays, a repair issue says why."""
    console = setup.runtime_data
    known = console.state
    remaining = _id("sensor", "screen_time_remaining", hass)
    assert hass.states.get(remaining).state == "45"
    newer = {**state, "schema": 2, "console": {**state["console"], "name": "Grenier"}, "timer": "junk"}
    publish(hass, "state", newer)
    await hass.async_block_till_done()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, f"newer_schema_{CONSOLE_ID}")
    assert issue and issue.translation_placeholders == {"name": "Salon", "schema": "2", "known": "1"}
    assert console.state is known and hass.states.get(remaining).state == "45"
    state["schema"] = 1
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert not ir.async_get(hass).async_get_issue(DOMAIN, f"newer_schema_{CONSOLE_ID}")
    assert console.state is not known


async def test_newer_schema_first(hass: HomeAssistant, mqtt_mock, entry, state) -> None:
    """The first state of a newer schema: none known, the console's entities wait."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    publish(hass, "state", {**state, "schema": 2}, retain=True)
    await hass.async_block_till_done()
    assert entry.runtime_data.state is None
    assert ir.async_get(hass).async_get_issue(DOMAIN, f"newer_schema_{CONSOLE_ID}")


@pytest.mark.parametrize(
    ("topic", "attribute", "doc"),
    [
        ("system", "system", fixture("system.json")),
        ("games", "games", fixture("games.json")),
        ("activity", "activity", fixture("activity.json")),
        ("names", "names", {"schema": 1, "ts": 2, "games": {"0100000000010000": "Lantern Tides"}}),
        ("week", "week", {"schema": 1, "ts": 2, "days": ["2026-10-04"], "games": []}),
    ],
)
async def test_newer_schema_every_topic(hass: HomeAssistant, setup, topic: str, attribute: str, doc: dict) -> None:
    """Every topic checks its schema the same way: a newer document is not read."""
    console = setup.runtime_data
    publish(hass, topic, doc)
    await hass.async_block_till_done()
    known = getattr(console, attribute)
    assert known == doc
    publish(hass, topic, {**doc, "schema": 3, "ts": 9})
    await hass.async_block_till_done()
    assert getattr(console, attribute) is known
    issue = ir.async_get(hass).async_get_issue(DOMAIN, f"newer_schema_{CONSOLE_ID}")
    assert issue and issue.translation_placeholders["schema"] == "3"
    # The state, still of a schema it knows, does not take the issue away: that topic's next document does.
    publish(hass, "state", fixture("state.json"))
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, f"newer_schema_{CONSOLE_ID}")
    publish(hass, topic, doc)
    await hass.async_block_till_done()
    assert not ir.async_get(hass).async_get_issue(DOMAIN, f"newer_schema_{CONSOLE_ID}")


async def test_newer_schema_event(hass: HomeAssistant, setup) -> None:
    """An event of a newer schema is not fired."""
    fired = []
    hass.bus.async_listen("playguard_event", fired.append)
    event = {"schema": 2, "source": "agent", "ts": 2, "event_type": "time_warning", "app_id": "0100000000010000"}
    publish(hass, "event", event)
    await hass.async_block_till_done()
    assert not fired and setup.runtime_data.last_event is None
    publish(hass, "event", {**event, "schema": 1})
    await hass.async_block_till_done()
    assert len(fired) == 1


async def test_schema_absent_and_unknown_fields(hass: HomeAssistant, setup, state) -> None:
    """A document without `schema` is schema 1; a field it does not know is skipped."""
    console = setup.runtime_data
    del state["schema"]
    state["console"]["name"] = "Grenier"
    state["something_new"] = {"rings": 3}
    publish(hass, "state", state)
    publish(hass, "names", {"ts": 2, "games": {"0100000000010000": "Lantern Tides"}, "colours": ["teal"]})
    await hass.async_block_till_done()
    assert console.name == "Grenier" and console.game_name("0100000000010000") == "Lantern Tides"
    assert not ir.async_get(hass).async_get_issue(DOMAIN, f"newer_schema_{CONSOLE_ID}")
    assert hass.states.get(_id("sensor", "screen_time_remaining", hass)).state == "45"


async def test_native_discovery_repair(hass: HomeAssistant, setup, mqtt_mock, state) -> None:
    """Asked off, the console's own discovery stays on: a repair asks again."""
    assert await async_setup_component(hass, "repairs", {})
    issue_id = f"native_discovery_{CONSOLE_ID}"
    publish(hass, "state", state)  # may have been published before the order
    await hass.async_block_till_done()
    assert not ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    publish(hass, "state", state)
    await hass.async_block_till_done()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert issue and issue.is_fixable and issue.translation_placeholders == {"name": "Salon"}

    mqtt_mock.async_publish.reset_mock()
    flows = repairs_flow_manager(hass)
    result = await flows.async_init(DOMAIN, context={"issue_id": issue_id})
    assert result["step_id"] == "confirm"
    result = await flows.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert _published(mqtt_mock) == [(f"{BASE}/discovery/set", "OFF", 1, True)]
    assert not ir.async_get(hass).async_get_issue(DOMAIN, issue_id)

    # Back again, then gone for good.
    publish(hass, "state", state)
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    state["link"]["ha_discovery"] = False
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert not ir.async_get(hass).async_get_issue(DOMAIN, issue_id)


async def test_issues_go_with_the_entry(hass: HomeAssistant, setup, state) -> None:
    state["schema"] = 2
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, f"newer_schema_{CONSOLE_ID}")
    assert await hass.config_entries.async_unload(setup.entry_id)
    assert not ir.async_get(hass).async_get_issue(DOMAIN, f"newer_schema_{CONSOLE_ID}")


async def test_diagnostics(hass: HomeAssistant, setup, hass_client) -> None:
    activity = fixture("activity.json")
    activity["per_account"] = [{"uid": "00112233445566778899AABBCCDDEEFF", "s": 600, "min": 10}]
    publish(hass, "activity", activity)
    publish(hass, "report", "=== PlayGuard report ===\nfirmware 23.0.1\n")
    system = fixture("system.json")
    system["hardware"]["serial"] = "XAW10012345678"
    publish(hass, "system", system)
    publish(hass, "games", fixture("games.json"))
    await hass.async_block_till_done()
    diag = await get_diagnostics_for_config_entry(hass, hass_client, setup)
    assert diag["system"]["hardware"]["model"] == "oled" and diag["games"] == {"installed": 2, "listed": 3}
    for key in ("serial", "nickname"):
        assert diag["system"]["hardware"][key] == REDACTED
    assert diag["system"]["network"]["ssid"] == REDACTED and diag["system"]["network"]["ip"] == REDACTED
    assert "XAW10012345678" not in json.dumps(diag) and "Maison" not in json.dumps(diag)
    assert diag["report"].startswith("=== PlayGuard report ===")
    assert diag["online"] is True
    assert diag["state"]["console"]["firmware"] == "23.0.1"
    # What may name someone is not there.
    assert diag["state"]["console"]["name"] == REDACTED
    assert diag["state"]["profiles"] == REDACTED
    assert diag["activity"]["per_account"][0]["uid"] == REDACTED
    assert "Salon" not in json.dumps(diag)


async def test_unload_and_remove(hass: HomeAssistant, setup, mqtt_mock) -> None:
    assert await hass.config_entries.async_unload(setup.entry_id)
    await hass.async_block_till_done()
    mqtt_mock.async_publish.reset_mock()
    await hass.config_entries.async_remove(setup.entry_id)
    await hass.async_block_till_done()
    # The console's own discovery comes back, and it forgets the integration's version.
    assert _published(mqtt_mock) == [(f"{BASE}/discovery/set", "ON", 1, True), (f"{BASE}/integration", "", 1, True)]


async def test_remove_without_mqtt(hass: HomeAssistant, setup, caplog: pytest.LogCaptureFixture) -> None:
    """MQTT may be gone when the entry is removed: the removal still goes through."""
    assert await hass.config_entries.async_unload(setup.entry_id)
    with patch(
        "custom_components.boreale.coordinator.mqtt.async_publish", side_effect=HomeAssistantError("MQTT is gone")
    ):
        await hass.config_entries.async_remove(setup.entry_id)
        await hass.async_block_till_done()
    assert hass.config_entries.async_get_entry(setup.entry_id) is None
    assert "could not be turned back on" in caplog.text
