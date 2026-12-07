"""The blueprints (blueprints/automation/boreale): each one set up as an
automation from its file, then run against the console, its notification
caught on its way to the phone."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
import json
from pathlib import Path
from typing import Any
from unittest.mock import patch
from urllib.parse import quote

from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.blueprint.models import DomainBlueprints
from homeassistant.components.device_automation import action as device_action
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv, device_registry as dr, entity_registry as er, template
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from homeassistant.util.yaml import load_yaml_dict
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_mqtt_message,
    async_fire_time_changed,
    async_mock_service,
)
import yaml

from custom_components.boreale.const import CONF_CONSOLE_ID, CONF_PREFIX, CONF_TAKE_OVER, CONF_TREE, DOMAIN

from .conftest import BASE, CONSOLE_ID, fixture, publish, stamped
from .test_bridge import (
    BASE as BRIDGE_BASE,
    STATE as BRIDGE_STATE,
    UID as BRIDGE_UID,
    _publish as bridge_publish,
    _set_up as set_up_bridge,
)
from .test_playshelf import (
    STATE as SHELF_STATE,
    TREE as SHELF_TREE,
    _capabilities as shelf_capabilities,
    _id as shelf_id,
)

ROOT = Path(__file__).resolve().parent.parent
BLUEPRINTS = ROOT / "blueprints"
FILES = sorted((BLUEPRINTS / "automation" / "boreale").glob("*.yaml"))
READMES = [(ROOT / name).read_text(encoding="utf-8") for name in ("docs/examples.md", "docs/fr/examples.md")]


@pytest.fixture(autouse=True)
def blueprint_folder():
    """The automations' blueprints are the repository's."""
    folder = property(lambda self: BLUEPRINTS / self.domain)
    with patch.object(DomainBlueprints, "blueprint_folder", folder):
        yield


@pytest.fixture(autouse=True)
async def automations_off(hass: HomeAssistant):
    """The automations turned off at the end: their time triggers' timers go."""
    yield
    if hass.services.has_service("automation", "turn_off"):
        await hass.services.async_call("automation", "turn_off", {"entity_id": "all"}, blocking=True)


@pytest.fixture
def phone(hass: HomeAssistant) -> str:
    """A phone with the Home Assistant app: its device's id."""
    entry = MockConfigEntry(domain="mobile_app", data={"webhook_id": "phone"})
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("mobile_app", "phone")}
    )
    return device.id


@pytest.fixture
def notified():
    """What the phone is sent: each notification's title, message and data.
    The Home Assistant app's own action (mobile_app's) needs more than the
    tests install: its check, and its sending, are done here."""
    sent: list[dict[str, Any]] = []

    async def _validate(hass: HomeAssistant, config: dict) -> dict:
        assert config["domain"] == "mobile_app" and config["type"] == "notify"
        assert set(config) <= {"device_id", "domain", "type", "message", "title", "data"}
        assert dr.async_get(hass).async_get(config["device_id"])
        templates = {"message": cv.template, "title": cv.template, "data": cv.template_complex}
        return {key: templates[key](value) if key in templates else value for key, value in config.items()}

    async def _send(hass: HomeAssistant, config: dict, variables: dict, context) -> None:
        sent.append({key: template.render_complex(config.get(key), variables) for key in ("title", "message", "data")})

    with (
        patch.object(device_action, "async_validate_action_config", _validate),
        patch.object(device_action, "async_call_action_from_config", _send),
    ):
        yield sent


def _id(hass: HomeAssistant, platform: str, key: str) -> str:
    entity_id = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"{CONSOLE_ID}_{key}")
    assert entity_id, key
    return entity_id


def _orders(mqtt_mock, order: str) -> list[str]:
    return [c.args[1] for c in mqtt_mock.async_publish.call_args_list if c.args[0] == f"{BASE}/{order}/set"]


async def _automation(hass: HomeAssistant, blueprint: str, inputs: dict[str, Any], alias: str = "test") -> None:
    config = {"alias": alias, "use_blueprint": {"path": f"boreale/{blueprint}", "input": inputs}}
    assert await async_setup_component(hass, "automation", {"automation": [config]})
    await hass.async_block_till_done()
    assert hass.states.get(f"automation.{alias}").state == STATE_ON


async def _soon(done) -> None:
    """Lets the loop run until `done()`: an automation waiting on a trigger
    keeps hass.async_block_till_done() waiting with it."""
    for _ in range(200):
        if done():
            return
        await asyncio.sleep(0)
    raise AssertionError("not done")


def _local(freezer: FrozenDateTimeFactory, hass: HomeAssistant, when: str) -> datetime:
    """Moves to `when` (a local time on Sunday 25 October 2026), and says so."""
    moment = datetime.fromisoformat(f"2026-10-25T{when}").replace(tzinfo=dt_util.get_default_time_zone())
    freezer.move_to(moment)
    async_fire_time_changed(hass, moment)
    return moment


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_blueprint_file(path: Path) -> None:
    """Its source is its own file on main, and both example pages link to it."""
    data = load_yaml_dict(path)
    url = f"https://github.com/boreale-labs/boreale-ha/blob/main/blueprints/automation/boreale/{path.name}"
    assert data["blueprint"]["source_url"] == url
    assert data["blueprint"]["domain"] == "automation"
    for readme in READMES:
        assert f"/redirect/blueprint_import/?blueprint_url={quote(url, safe='')})" in readme


def _entities(node: Any) -> list[str]:
    """The entity ids a dashboard card (and the cards in it) names."""
    if isinstance(node, dict):
        return [v for k, v in node.items() if k in ("entity_id", "entity")] + [
            i for v in node.values() for i in _entities(v)
        ]
    return [i for v in node for i in _entities(v)] if isinstance(node, list) else []


@pytest.mark.parametrize("readme", READMES, ids=("en", "fr"))
async def test_dashboard_example(hass: HomeAssistant, setup, readme: str) -> None:
    """The examples' dashboard: its entities are the console's, its list renders."""
    block = readme[readme.index("type: vertical-stack") :]
    block = block[: block.index("```")].replace("living_room", "salon").replace("a1b2c3d4", CONSOLE_ID)
    dashboard = yaml.safe_load(block)
    publish(hass, "games", fixture("games.json"))
    await hass.async_block_till_done()

    ids = _entities(dashboard)
    assert len(ids) == 7
    for entity_id in ids:
        assert hass.states.get(entity_id), entity_id
    [graph] = [c for c in dashboard["cards"] if c["type"] == "statistics-graph"]
    assert graph["entities"] == [f"playguard:{CONSOLE_ID}_play_time"]
    [markdown] = [c for c in dashboard["cards"] if c["type"] == "markdown"]
    text = template.Template(markdown["content"], hass).async_render(parse_result=False)
    assert text.split("\n") == [
        "- **Moonhop Odyssey** 20 h 34",
        "- **Kart Rally Deluxe** 16 h 20",
        "- **Starblade Chronicles 2** 3 h 06",
    ]


async def test_dashboard_file(hass: HomeAssistant, setup) -> None:
    """dashboards/boreale.yaml: a valid view whose entities are the console's."""
    text = (ROOT / "dashboards" / "boreale.yaml").read_text(encoding="utf-8")
    dashboard = yaml.safe_load(text.replace("living_room", "salon").replace("a1b2c3d4", CONSOLE_ID))
    [view] = dashboard["views"]
    assert view["type"] == "sections"
    ids = _entities(dashboard)
    assert len(ids) == 10
    for entity_id in ids:
        assert hass.states.get(entity_id), entity_id


async def test_time_is_up(hass: HomeAssistant, setup, mqtt_mock, state, phone, notified) -> None:
    await _automation(
        hass, "time_is_up.yaml", {"time_is_up": _id(hass, "binary_sensor", "limit_reached"), "phone": phone}
    )
    # Bedtime: extra time would not lift it, nobody is told.
    state["timer"]["limit_reached"] = True
    state["timer"]["blocked_by"] = "bedtime"
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert notified == []
    state["timer"]["limit_reached"] = False
    state["timer"]["blocked_by"] = None
    publish(hass, "state", state)
    await hass.async_block_till_done()
    # The day's limit.
    state["timer"]["limit_reached"] = True
    state["timer"]["blocked_by"] = "limit"
    publish(hass, "state", state)
    await _soon(lambda: notified)

    # The phone is told, with a button for 15 minutes more.
    assert len(notified) == 1
    sent = notified[0]
    assert sent["title"] == "Salon"
    assert sent["message"] == "Time is up: today's limit is reached."
    assert sent["data"]["tag"].startswith("playguard_time_is_up_")
    [button] = sent["data"]["actions"]
    assert button["title"] == "+15 min" and button["action"].startswith("PLAYGUARD_MORE_")
    assert _orders(mqtt_mock, "add_bonus_time") == []

    # Another notification's button does nothing; this one's gives the time.
    hass.bus.async_fire("mobile_app_notification_action", {"action": "PLAYGUARD_MORE_other"})
    for _ in range(20):
        await asyncio.sleep(0)
    assert _orders(mqtt_mock, "add_bonus_time") == []
    hass.bus.async_fire("mobile_app_notification_action", {"action": button["action"]})
    await hass.async_block_till_done()
    assert _orders(mqtt_mock, "add_bonus_time") == [stamped("15")]


@pytest.fixture
def shelf_entry() -> MockConfigEntry:
    """A console on Boréale's tree, where PlayShelf publishes."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Salon",
        unique_id=CONSOLE_ID,
        data={CONF_CONSOLE_ID: CONSOLE_ID, CONF_PREFIX: "boreale", CONF_TREE: 2},
        options={CONF_TAKE_OVER: True},
        minor_version=3,
    )


async def _shelf_events(hass: HomeAssistant, shelf_entry: MockConfigEntry, state: dict) -> str:
    """A console with PlayShelf announced: its events entity."""
    shelf_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(shelf_entry.entry_id)
    await hass.async_block_till_done()
    async_fire_mqtt_message(hass, f"{SHELF_TREE}/availability", "online", retain=True)
    async_fire_mqtt_message(hass, f"{SHELF_TREE}/playguard/state", json.dumps(state), retain=True)
    async_fire_mqtt_message(hass, f"{SHELF_TREE}/playshelf/state", json.dumps(SHELF_STATE))
    async_fire_mqtt_message(
        hass, f"{SHELF_TREE}/capabilities", shelf_capabilities("playguard", "playshelf"), retain=True
    )
    await hass.async_block_till_done()
    return shelf_id(hass, "event", "shelf_events")


def _shelf_say(hass: HomeAssistant, doc: dict[str, Any]) -> None:
    async_fire_mqtt_message(hass, f"{SHELF_TREE}/playshelf/event", json.dumps(doc))


async def test_shelf_download_done(hass: HomeAssistant, mqtt_mock, shelf_entry, state: dict, phone, notified) -> None:
    events = await _shelf_events(hass, shelf_entry, state)
    await _automation(hass, "shelf_download_done.yaml", {"events": events, "phone": phone})

    _shelf_say(hass, {"event_type": "download_finished", "title": "Pixel Cats", "pending": 1})
    await _soon(lambda: len(notified) == 1)
    assert notified[0]["title"] == "Salon"
    assert notified[0]["message"].strip() == "Pixel Cats finished downloading."
    assert notified[0]["data"]["tag"].startswith("playshelf_download_finished_") and notified[0]["data"][
        "tag"
    ].endswith("_pixel_cats")

    _shelf_say(hass, {"event_type": "download_failed", "title": "Pixel Cats", "reason": "no space left"})
    await _soon(lambda: len(notified) == 2)
    assert notified[1]["message"].strip() == "Pixel Cats did not download: no space left."

    _shelf_say(hass, {"event_type": "queue_empty"})
    await _soon(lambda: len(notified) == 3)
    assert notified[2]["message"].strip() == "The download queue is empty."

    # Without a title or a reason, the message still reads.
    _shelf_say(hass, {"event_type": "download_failed"})
    await _soon(lambda: len(notified) == 4)
    assert notified[3]["message"].strip() == "A download did not download."


async def test_shelf_download_done_only_what_is_asked(
    hass: HomeAssistant, mqtt_mock, shelf_entry, state: dict, phone, notified
) -> None:
    events = await _shelf_events(hass, shelf_entry, state)
    await _automation(
        hass,
        "shelf_download_done.yaml",
        {"events": events, "phone": phone, "tell_me": ["download_failed"]},
    )
    _shelf_say(hass, {"event_type": "download_finished", "title": "Pixel Cats"})
    _shelf_say(hass, {"event_type": "queue_empty"})
    await hass.async_block_till_done()
    assert notified == []
    _shelf_say(hass, {"event_type": "download_failed", "title": "Pixel Cats"})
    await _soon(lambda: notified)
    assert len(notified) == 1


async def test_time_warning(hass: HomeAssistant, setup, mqtt_mock, phone, notified) -> None:
    publish(hass, "names", {"schema": 1, "ts": 1, "games": {"0100000000010000": "Moonhop Odyssey"}})
    await _automation(hass, "time_warning.yaml", {"events": _id(hass, "event", "events"), "phone": phone})
    started = {"schema": 1, "source": "agent", "ts": 1, "event_type": "play_started", "app_id": "0100000000010000"}
    publish(hass, "event", started)
    await hass.async_block_till_done()
    assert notified == []  # another event
    publish(hass, "event", started | {"ts": 2, "event_type": "time_warning", "minutes_left": 10})
    await _soon(lambda: notified)

    [sent] = notified
    assert sent["title"] == "Salon"
    assert sent["message"] == "10 min left on Moonhop Odyssey."
    assert sent["data"]["tag"].startswith("playguard_time_warning_")
    [button] = sent["data"]["actions"]
    assert button["title"] == "+15 min" and button["action"].startswith("PLAYGUARD_MORE_")
    hass.bus.async_fire("mobile_app_notification_action", {"action": button["action"]})
    await hass.async_block_till_done()
    assert _orders(mqtt_mock, "add_bonus_time") == [stamped("15")]


async def test_time_left(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, state, mqtt_mock, phone, notified
) -> None:
    state["timer"]["remaining_min"] = 20  # the limit ends play, before bedtime
    publish(hass, "state", state)
    await hass.async_block_till_done()
    play_ends = _id(hass, "sensor", "play_ends")
    ends = dt_util.parse_datetime(hass.states.get(play_ends).state)
    assert ends and hass.states.get(play_ends).attributes["ends_by"] == "limit"
    inputs = {"play_ends": play_ends, "now_playing": _id(hass, "sensor", "now_playing"), "phone": phone}
    freezer.move_to(ends - timedelta(minutes=12))
    await _automation(hass, "time_left.yaml", inputs)
    _later(freezer, hass, 1)
    await hass.async_block_till_done()
    assert notified == []
    _later(freezer, hass, 1)  # 10 minutes left
    await _soon(lambda: notified)
    [sent] = notified
    assert sent["title"] == "Salon" and sent["message"] == "10 min left on Moonhop Odyssey."
    assert sent["data"]["tag"].startswith("playguard_time_left_")
    [button] = sent["data"]["actions"]
    assert button["title"] == "+15 min" and button["action"].startswith("PLAYGUARD_MORE_")
    hass.bus.async_fire("mobile_app_notification_action", {"action": button["action"]})
    await hass.async_block_till_done()
    assert _orders(mqtt_mock, "add_bonus_time") == [stamped("15")]


async def test_time_left_bedtime(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, state, phone, notified
) -> None:
    """Bedtime before the limit: the message says so and no button gives extra time."""
    state["timer"]["remaining_min"] = 900  # the limit is far off: bedtime comes first
    publish(hass, "state", state)
    await hass.async_block_till_done()
    play_ends = _id(hass, "sensor", "play_ends")
    assert hass.states.get(play_ends).attributes["ends_by"] == "bedtime"
    ends = dt_util.parse_datetime(hass.states.get(play_ends).state)
    inputs = {"play_ends": play_ends, "now_playing": _id(hass, "sensor", "now_playing"), "phone": phone, "before": 5}
    freezer.move_to(ends - timedelta(minutes=10))
    await _automation(hass, "time_left.yaml", inputs)
    _later(freezer, hass, 5)
    await hass.async_block_till_done()
    assert [n["message"] for n in notified] == ["5 min left on Moonhop Odyssey before bedtime."]
    assert notified[0]["data"]["actions"] == []


async def test_announce(hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, state, mqtt_mock) -> None:
    """Some minutes before play ends, the satellite says it, with the game."""
    said = async_mock_service(hass, "assist_satellite", "announce")
    state["timer"]["remaining_min"] = 20
    publish(hass, "state", state)
    await hass.async_block_till_done()
    play_ends = _id(hass, "sensor", "play_ends")
    ends = dt_util.parse_datetime(hass.states.get(play_ends).state)
    inputs = {
        "play_ends": play_ends,
        "now_playing": _id(hass, "sensor", "now_playing"),
        "satellite": "assist_satellite.kitchen",
    }
    freezer.move_to(ends - timedelta(minutes=12))
    await _automation(hass, "announce.yaml", inputs)
    _later(freezer, hass, 1)
    await hass.async_block_till_done()
    assert said == []
    _later(freezer, hass, 1)  # 10 minutes left
    await _soon(lambda: said)
    [call] = said
    assert call.data["entity_id"] == ["assist_satellite.kitchen"]
    assert call.data["message"].startswith("10 minutes left on Moonhop Odyssey.")
    assert call.data["preannounce"] is True


@pytest.mark.parametrize(
    ("free_when", "day_off", "limited"),
    [("on", "on", True), ("on", "off", False), ("off", "off", True), ("off", "on", False)],
)
async def test_holidays(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, mqtt_mock, free_when, day_off, limited
) -> None:
    """On a day off the limit for today is set at the set time; other days, nothing."""
    hass.states.async_set("calendar.holidays", day_off)
    inputs = {
        "console": _id(hass, "sensor", "now_playing"),
        "free_day": "calendar.holidays",
        "free_when": free_when,
        "minutes": 240,
    }
    _local(freezer, hass, "05:59:00")
    await _automation(hass, "holidays.yaml", inputs)
    assert _orders(mqtt_mock, "max_screentime_today") == []
    _local(freezer, hass, "06:00:01")
    await hass.async_block_till_done()
    assert _orders(mqtt_mock, "max_screentime_today") == (["240"] if limited else [])


async def test_holidays_when_the_entity_changes(hass: HomeAssistant, setup, mqtt_mock) -> None:
    hass.states.async_set("calendar.holidays", "off")
    inputs = {"console": _id(hass, "sensor", "now_playing"), "free_day": "calendar.holidays", "minutes": 120}
    await _automation(hass, "holidays.yaml", inputs)
    hass.states.async_set("calendar.holidays", "unavailable")
    hass.states.async_set("calendar.holidays", "on")
    await hass.async_block_till_done()
    assert _orders(mqtt_mock, "max_screentime_today") == []  # coming back from unavailable is not a change
    hass.states.async_set("calendar.holidays", "off")
    hass.states.async_set("calendar.holidays", "on")
    await hass.async_block_till_done()
    assert _orders(mqtt_mock, "max_screentime_today") == ["120"]


async def test_console_offline(hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, phone, notified) -> None:
    inputs = {"online": _id(hass, "binary_sensor", "online"), "phone": phone}
    _local(freezer, hass, "14:00:00")
    await _automation(hass, "console_offline.yaml", inputs)
    publish(hass, "availability", "offline")
    await hass.async_block_till_done()
    _later(freezer, hass, 20)
    await hass.async_block_till_done()
    assert notified == []
    # Back before the 30 minutes: nobody is told.
    publish(hass, "availability", "online")
    await hass.async_block_till_done()
    _later(freezer, hass, 40)
    await hass.async_block_till_done()
    assert notified == []
    publish(hass, "availability", "offline")
    await hass.async_block_till_done()
    _later(freezer, hass, 31)
    await _soon(lambda: notified)
    assert notified == [
        {
            "title": "Salon",
            "message": "The console does not answer.",
            "data": {"tag": notified[0]["data"]["tag"]},
        }
    ]
    assert notified[0]["data"]["tag"].startswith("playguard_offline_")


async def test_console_offline_at_night(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, phone, notified
) -> None:
    """Offline in the night: nothing then, and told when the hours begin."""
    inputs = {"online": _id(hass, "binary_sensor", "online"), "phone": phone}
    _local(freezer, hass, "23:00:00")
    await _automation(hass, "console_offline.yaml", inputs)
    publish(hass, "availability", "offline")
    await hass.async_block_till_done()
    _local(freezer, hass, "23:40:00")
    await hass.async_block_till_done()
    assert notified == []
    _local(freezer, hass, "07:00:00")
    freezer.tick(86400)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert len(notified) == 1


async def test_extra_time(hass: HomeAssistant, setup, mqtt_mock) -> None:
    assert await async_setup_component(hass, "input_boolean", {"input_boolean": {"chores": {}, "homework": {}}})
    console = er.async_get(hass).async_get(_id(hass, "binary_sensor", "limit_reached")).device_id
    chores = {"trigger": "state", "entity_id": "input_boolean.chores", "to": "on"}
    homework = {"trigger": "state", "entity_id": "input_boolean.homework", "to": "on"}
    off = {"action": "input_boolean.turn_off", "target": {"entity_id": "input_boolean.chores"}}
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": [
                {
                    "alias": "chores",
                    "use_blueprint": {
                        "path": "boreale/extra_time.yaml",
                        "input": {"console": console, "when": [chores], "then": [off]},
                    },
                },
                {
                    "alias": "homework",
                    "use_blueprint": {
                        "path": "boreale/extra_time.yaml",
                        "input": {"console": console, "when": [homework], "minutes": 15},
                    },
                },
            ]
        },
    )
    await hass.async_block_till_done()

    await hass.services.async_call("input_boolean", "turn_on", {"entity_id": "input_boolean.chores"}, blocking=True)
    await hass.async_block_till_done()
    assert _orders(mqtt_mock, "add_bonus_time") == [stamped("30")]
    assert hass.states.get("input_boolean.chores").state == STATE_OFF  # then: turned off again

    await hass.services.async_call("input_boolean", "turn_on", {"entity_id": "input_boolean.homework"}, blocking=True)
    await hass.async_block_till_done()
    assert _orders(mqtt_mock, "add_bonus_time") == [stamped("30"), stamped("15")]
    assert hass.states.get("input_boolean.homework").state == STATE_ON  # nothing after


async def test_bedtime_reminder(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, state, phone, notified
) -> None:
    # Bedtime at 21:30 (the state's), a game played.
    _local(freezer, hass, "21:00:00")
    inputs = {
        "bedtime": _id(hass, "time", "bedtime_alarm"),
        "now_playing": _id(hass, "sensor", "now_playing"),
        "phone": phone,
    }
    await _automation(hass, "bedtime_reminder.yaml", inputs)
    _local(freezer, hass, "21:14:00")
    await hass.async_block_till_done()
    assert notified == []
    _local(freezer, hass, "21:15:00")
    await hass.async_block_till_done()
    assert notified == [
        {"title": "Salon", "message": "Bedtime in 15 minutes: Moonhop Odyssey is still on.", "data": None}
    ]

    # Once a day.
    _local(freezer, hass, "21:20:00")
    await hass.async_block_till_done()
    assert len(notified) == 1


async def test_bedtime_reminder_nobody_playing(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, state, phone, notified
) -> None:
    state["activity_today"]["now_playing"] = None
    publish(hass, "state", state)
    _local(freezer, hass, "21:00:00")
    bedtime, now_playing = _id(hass, "time", "bedtime_alarm"), _id(hass, "sensor", "now_playing")
    await _automation(hass, "bedtime_reminder.yaml", {"bedtime": bedtime, "now_playing": now_playing, "phone": phone})
    _local(freezer, hass, "21:15:00")
    await hass.async_block_till_done()
    assert notified == []


async def test_bedtime_reminder_every_day(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, state, phone, notified
) -> None:
    state["activity_today"]["now_playing"] = None
    publish(hass, "state", state)
    _local(freezer, hass, "20:50:00")
    inputs = {
        "bedtime": _id(hass, "time", "bedtime_alarm"),
        "now_playing": _id(hass, "sensor", "now_playing"),
        "phone": phone,
        "before": 30,
        "only_playing": False,
    }
    await _automation(hass, "bedtime_reminder.yaml", inputs)
    await hass.async_block_till_done()
    assert notified == []
    _local(freezer, hass, "21:00:00")
    await hass.async_block_till_done()
    assert [n["message"] for n in notified] == ["Bedtime in 30 minutes."]


async def test_after_bedtime(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, state, phone, notified
) -> None:
    """Bedtime at 21:30, wake-up at 06:00 (the state's), a game on."""
    _local(freezer, hass, "21:00:00")
    inputs = {
        "bedtime": _id(hass, "time", "bedtime_alarm"),
        "wake": _id(hass, "time", "bedtime_end_time"),
        "now_playing": _id(hass, "sensor", "now_playing"),
        "phone": phone,
    }
    await _automation(hass, "after_bedtime.yaml", inputs)
    _local(freezer, hass, "21:29:00")
    await hass.async_block_till_done()
    assert notified == []
    _local(freezer, hass, "21:30:00")  # bedtime, the game still on
    await hass.async_block_till_done()
    assert notified == [
        {"title": "Salon", "message": "Moonhop Odyssey is still being played after bedtime (21:30).", "data": None}
    ]
    _local(freezer, hass, "21:45:00")
    await hass.async_block_till_done()
    assert len(notified) == 1  # once while it lasts

    playing = state["activity_today"]["now_playing"]
    state["activity_today"]["now_playing"] = None  # stopped
    publish(hass, "state", state)
    await hass.async_block_till_done()
    state["activity_today"]["now_playing"] = playing  # and started again in the night
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert len(notified) == 2


async def test_after_bedtime_not_at_night(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, phone, notified
) -> None:
    """In the day, and without a wake-up time: the night ends at midnight."""
    _local(freezer, hass, "12:00:00")
    inputs = {"bedtime": _id(hass, "time", "bedtime_alarm"), "now_playing": _id(hass, "sensor", "now_playing")}
    await _automation(hass, "after_bedtime.yaml", inputs | {"phone": phone})
    _local(freezer, hass, "12:30:00")
    await hass.async_block_till_done()
    assert notified == []
    _local(freezer, hass, "23:00:00")
    await hass.async_block_till_done()
    assert len(notified) == 1


async def test_evening_summary(hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, phone, notified) -> None:
    activity = fixture("activity.json")
    activity["per_account"] = [
        {"uid": "00112233445566778899AABBCCDDEEFF", "min": 64},
        {"uid": "FFEEDDCCBBAA99887766554433221100", "min": 10},
    ]
    publish(hass, "activity", activity)
    names = {"accounts": {"00112233445566778899AABBCCDDEEFF": "Léa", "FFEEDDCCBBAA99887766554433221100": "Tom"}}
    names["games"] = {"0100000000010000": "Moonhop Odyssey", "01000A10041EA000": "Kart Rally Deluxe"}
    publish(hass, "names", {"schema": 1, "ts": 1, **names})
    _local(freezer, hass, "20:00:00")
    inputs = {"today": _id(hass, "sensor", "used_screen_time_log"), "phone": phone, "top": 1}
    await _automation(hass, "evening_summary.yaml", inputs)
    _local(freezer, hass, "20:30:00")
    await hass.async_block_till_done()
    assert notified == [
        {
            "title": "Salon",
            "message": "Play today: 1 h 14. Léa 1 h 04, Tom 10 min. Most played: Moonhop Odyssey 1 h 00.",
            "data": None,
        }
    ]


@pytest.mark.parametrize(("skip_idle", "sent"), [(True, []), (False, ["Play today: 0 min."])])
async def test_evening_summary_idle(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, phone, notified, skip_idle: bool, sent: list[str]
) -> None:
    """Nothing played: no notification, unless asked for."""
    activity = fixture("activity.json") | {"per_app": [], "total_min": 0}
    state = fixture("state.json")
    state["activity_today"]["used_min"] = 0
    publish(hass, "state", state)
    publish(hass, "activity", activity)
    _local(freezer, hass, "20:00:00")
    today = _id(hass, "sensor", "used_screen_time_log")
    await _automation(hass, "evening_summary.yaml", {"today": today, "phone": phone, "skip_idle": skip_idle})
    _local(freezer, hass, "20:30:00")
    await hass.async_block_till_done()
    assert [n["message"] for n in notified] == sent


async def test_weekly_summary(hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, phone, notified) -> None:
    week = {
        "schema": 1,
        "ts": 1,
        "days": ["2026-10-19", "2026-10-20"],
        "games": [{"app_id": "0100000000010000", "min": [30, 60]}, {"app_id": "01000A10041EA000", "min": [0, 15]}],
    }
    publish(hass, "week", week)
    _local(freezer, hass, "18:00:00")
    await _automation(hass, "weekly_summary.yaml", {"week": _id(hass, "sensor", "week_play_time"), "phone": phone})
    _local(freezer, hass, "19:00:00")  # a Sunday, the default
    await hass.async_block_till_done()
    assert notified == [
        {
            "title": "Salon",
            "message": "Play this week: 1 h 45. Most played: Moonhop Odyssey 1 h 30, Kart Rally Deluxe 15 min.",
            "data": None,
        }
    ]


async def test_weekly_summary_other_days(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, setup, phone, notified
) -> None:
    _local(freezer, hass, "08:00:00")
    inputs = {"week": _id(hass, "sensor", "week_play_time"), "phone": phone, "days": ["sat"], "at": "09:00:00"}
    await _automation(hass, "weekly_summary.yaml", inputs)
    _local(freezer, hass, "09:00:00")
    await hass.async_block_till_done()
    assert notified == []  # Sunday


def _bridge_id(hass: HomeAssistant, platform: str, key: str) -> str:
    entity_id = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"bridge_{BRIDGE_UID}_bridge_{key}")
    assert entity_id, key
    return entity_id


async def _yield() -> None:
    """Lets the loop run a little: an automation in a delay keeps hass.async_block_till_done() waiting."""
    for _ in range(50):
        await asyncio.sleep(0)


def _rescans(mqtt_mock) -> int:
    return sum(1 for c in mqtt_mock.async_publish.call_args_list if c.args[0] == f"{BRIDGE_BASE}/order/rescan")


def _later(freezer: FrozenDateTimeFactory, hass: HomeAssistant, minutes: int) -> None:
    freezer.tick(minutes * 60)
    async_fire_time_changed(hass)


ALL_UP = {**BRIDGE_STATE, "sources": [{"id": "games", "kind": "folder", "up": True}]}
ONE_DOWN = {**BRIDGE_STATE, "sources": [{"id": "games", "kind": "folder", "up": False}]}


async def test_bridge_source_down(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, mqtt_mock, phone, notified
) -> None:
    await set_up_bridge(hass, mqtt_mock, ALL_UP)
    inputs = {
        "sources_down": _bridge_id(hass, "sensor", "sources_down"),
        "rescan": _bridge_id(hass, "button", "rescan"),
        "phone": phone,
    }
    await _automation(hass, "bridge_source_down.yaml", inputs)
    # A source that is back before the wait is over tells nobody.
    bridge_publish(hass, "state", ONE_DOWN)
    await hass.async_block_till_done()
    _later(freezer, hass, 2)
    bridge_publish(hass, "state", ALL_UP)
    await hass.async_block_till_done()
    _later(freezer, hass, 10)
    await hass.async_block_till_done()
    assert notified == []
    # One that stays down does, once the wait is over.
    bridge_publish(hass, "state", ONE_DOWN)
    await hass.async_block_till_done()
    assert notified == []
    _later(freezer, hass, 6)
    await _soon(lambda: notified)
    [sent] = notified
    assert sent["title"] == "Shelf" and sent["message"] == "A source of the bridge does not answer."
    assert sent["data"]["tag"].startswith("lantern_bridge_source_down_")
    [button] = sent["data"]["actions"]
    assert button["title"] == "Read again" and button["action"].startswith("LANTERN_BRIDGE_RESCAN_")
    # Another notification's button does nothing; this one's asks for a new read.
    assert _rescans(mqtt_mock) == 0
    hass.bus.async_fire("mobile_app_notification_action", {"action": "LANTERN_BRIDGE_RESCAN_other"})
    for _ in range(20):
        await asyncio.sleep(0)
    assert _rescans(mqtt_mock) == 0
    hass.bus.async_fire("mobile_app_notification_action", {"action": button["action"]})
    await hass.async_block_till_done()
    assert _rescans(mqtt_mock) == 1


async def test_bridge_rescan_when_back(hass: HomeAssistant, freezer: FrozenDateTimeFactory, mqtt_mock) -> None:
    await set_up_bridge(hass, mqtt_mock, ALL_UP)
    hass.states.async_set("binary_sensor.nas", "off")
    await _automation(
        hass,
        "bridge_rescan_when_back.yaml",
        {"machine": "binary_sensor.nas", "rescan": _bridge_id(hass, "button", "rescan")},
    )
    hass.states.async_set("binary_sensor.nas", "on")
    await _yield()
    assert _rescans(mqtt_mock) == 0  # it waits for the services to start
    _later(freezer, hass, 2)
    await _soon(lambda: _rescans(mqtt_mock) == 1)
    hass.states.async_set("binary_sensor.nas", "off")  # going away asks for nothing
    await _yield()
    _later(freezer, hass, 5)
    await _yield()
    assert _rescans(mqtt_mock) == 1


async def test_bridge_rescan_when_a_tracker_is_home(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, mqtt_mock
) -> None:
    await set_up_bridge(hass, mqtt_mock, ALL_UP)
    hass.states.async_set("device_tracker.nas", "not_home")
    await _automation(
        hass,
        "bridge_rescan_when_back.yaml",
        {"machine": "device_tracker.nas", "state": "home", "rescan": _bridge_id(hass, "button", "rescan")},
    )
    hass.states.async_set("device_tracker.nas", "home")
    await _yield()
    _later(freezer, hass, 2)
    await _soon(lambda: _rescans(mqtt_mock) == 1)


@pytest.mark.parametrize("readme", READMES, ids=("en", "fr"))
async def test_bridge_dashboard_example(hass: HomeAssistant, mqtt_mock, readme: str) -> None:
    """The examples' dashboard for a bridge: every entity it names is the bridge's, and its conditions are met."""
    block = readme[readme.rindex("type: vertical-stack") :]
    dashboard = yaml.safe_load(block[: block.index("```")])
    await set_up_bridge(hass, mqtt_mock, ONE_DOWN)  # the bridge is named Shelf: its entities are `shelf_…`
    ids = _entities(dashboard)
    assert len(ids) == 11 and len(set(ids)) == 10  # the sources-down sensor is the condition and the card
    for entity_id in ids:
        assert hass.states.get(entity_id), entity_id
    [shown] = [c for c in dashboard["cards"] if c["type"] == "conditional"]
    [condition] = shown["conditions"]
    assert float(hass.states.get(condition["entity"]).state) > condition["above"]  # a source down: the card shows
    bridge_publish(hass, "state", ALL_UP)
    await hass.async_block_till_done()
    assert float(hass.states.get(condition["entity"]).state) <= condition["above"]  # none: it goes
    [press] = [c for c in dashboard["cards"] if c["type"] == "button"]
    assert press["tap_action"]["target"]["entity_id"] == _bridge_id(hass, "button", "rescan")
