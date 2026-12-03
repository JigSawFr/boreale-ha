"""Communication scenarios on a real broker: a simulated agent on one side,
Home Assistant's own MQTT client on the other. The retained messages, the
last will and the broker restarts are the broker's, not a mock's."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import timedelta
import json
from typing import Any
from unittest.mock import patch

from homeassistant.components import persistent_notification
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.boreale.bridge import GONE_AFTER
from custom_components.boreale.const import (
    CONF_BRIDGE_ID,
    CONF_BRIDGE_PREFIX,
    CONF_CONSOLE_ID,
    CONF_KEEP_VALUES,
    CONF_KIND,
    CONF_PREFIX,
    CONF_TAKE_OVER,
    CONF_TREE,
    DOMAIN,
    KIND_BRIDGE,
)
from custom_components.boreale.entities import ENTITIES

from ..conftest import CONSOLE_ID, fixture, stamped
from .conftest import Agent, Broker, fake_agent

TREE = f"boreale/{CONSOLE_ID}"
SHELF = "playshelf"
SHELF_STATE = fake_agent.SHELF_STATE  # the documents are tools/fake_agent.py's
UID = fake_agent.BRIDGE_UID
BRIDGE_STATE = fake_agent.BRIDGE_STATE


async def until(
    hass: HomeAssistant, check: Callable[[], Any], what: str, seconds: float = 8, settle: bool = True
) -> None:
    """Waits for the broker to deliver: the real network takes a few ms."""
    try:
        async with asyncio.timeout(seconds):
            while True:
                if settle:  # not while an action waits for an answer: it would wait with it
                    await hass.async_block_till_done()
                if check():
                    return
                await asyncio.sleep(0.02)
    except TimeoutError:
        pytest.fail(f"never: {what}")


def uid(platform: str, key: str, console: bool = True) -> str:
    return f"{CONSOLE_ID}_{key}" if console else f"bridge_{UID}_bridge_{key}"


def value(hass: HomeAssistant, platform: str, key: str, console: bool = True) -> str | None:
    entity_id = er.async_get(hass).async_get_entity_id(platform, DOMAIN, uid(platform, key, console))
    state = hass.states.get(entity_id) if entity_id else None
    return state.state if state else None


capabilities = fake_agent.capabilities


def issues(hass: HomeAssistant) -> set[str]:
    return {i for (d, i) in ir.async_get(hass).issues if d == DOMAIN}


@pytest.fixture
def agent(broker: Broker) -> Agent:
    return Agent(broker, TREE)


def console_entry(**options: Any) -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="Salon",
        unique_id=CONSOLE_ID,
        data={CONF_CONSOLE_ID: CONSOLE_ID, CONF_PREFIX: "boreale", CONF_TREE: 2},
        options={CONF_TAKE_OVER: True, **options},
        minor_version=3,
    )


def agent_publishes_everything(agent: Agent, state: dict, with_shelf: bool = True) -> None:
    agent.connect()
    docs = fake_agent.console_documents(with_shelf=with_shelf)
    docs["playguard/state"] = state  # the `state` fixture, which a scenario may change
    for sub, doc in docs.items():
        agent.publish(sub, doc)
    agent.online()


async def set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """The entry set up, every entity on; then a moment for the broker to get
    the subscriptions (Home Assistant batches them: a message published before
    they arrive is delivered as a retained one)."""
    registry = er.async_get(hass)
    for d in ENTITIES:
        if not d.enabled and entry.data.get(CONF_KIND) != KIND_BRIDGE:
            registry.async_get_or_create(str(d.platform), DOMAIN, f"{CONSOLE_ID}_{d.key}", disabled_by=None)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    await asyncio.sleep(0.5)


# ---- 1. start-up, in both orders ----


async def test_agent_first_then_home_assistant(hass, mqtt_up, agent, state) -> None:
    """The agent published before Home Assistant started: everything comes from the retained messages."""
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "PlayShelf's figures")
    await until(hass, lambda: value(hass, "binary_sensor", "parental_controls_enabled") == "on", "PlayGuard's state")
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    assert console.online is True and console.has_playshelf
    # Retained at connection: older than our listening, so not "seen now".
    assert console.last_seen is None


async def test_home_assistant_first_then_agent(hass, mqtt_up, agent, state) -> None:
    await set_up(hass, console_entry())
    await asyncio.sleep(1.5)  # the broker has HA's subscriptions: what follows is live, not retained
    assert value(hass, "binary_sensor", "parental_controls_enabled") in (None, "unavailable")
    agent_publishes_everything(agent, state)
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "PlayShelf's figures")
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    assert console.last_seen is not None  # live messages


async def test_the_integration_tells_the_agent_its_version(hass, mqtt_up, agent, state) -> None:
    agent.connect()
    agent.client.subscribe(f"{TREE}/#", qos=1)
    seen: list[str] = []
    agent.client.on_message = lambda _c, _u, m: seen.append(m.topic)
    await set_up(hass, console_entry())
    await until(hass, lambda: any(t.endswith("/integration") for t in seen), "the integration's version")


# ---- 2. the agent vanishes and comes back ----


async def test_agent_crash_last_will_and_return(hass, mqtt_up, agent, state) -> None:
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    agent.crash()  # the broker publishes its will
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    await until(hass, lambda: console.online is False, "the will")
    assert value(hass, "sensor", "shelf_pending") == "3"  # the last values are kept (the option)
    agent_publishes_everything(agent, state)
    await until(hass, lambda: console.online is True, "back online")
    assert value(hass, "sensor", "shelf_pending") == "3"


async def test_agent_crash_without_keeping_values(hass, mqtt_up, agent, state) -> None:
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry(**{CONF_KEEP_VALUES: False}))
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    agent.crash()
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "unavailable", "unavailable")
    agent_publishes_everything(agent, state)
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "values back")


async def test_playguard_closed_but_the_agent_stays(hass, mqtt_up, agent, state) -> None:
    """workbench#620: PlayGuard's app is closed, the agent stays on the broker.
    The agent says so in `capabilities` (no `playguard` module): HA knows."""
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    assert not console.playguard_absent
    assert value(hass, "binary_sensor", "parental_controls_enabled") == "on"
    agent.publish("capabilities", capabilities("playshelf"))
    await until(hass, lambda: console.playguard_absent, "PlayGuard absent")
    # What needs PlayGuard's documents stays in the registry, unavailable (dashboards and
    # automations keep their entities)...
    await until(hass, lambda: value(hass, "binary_sensor", "parental_controls_enabled") == "unavailable", "unavailable")
    # ... PlayShelf's work.
    assert value(hass, "sensor", "shelf_pending") == "3"
    agent.publish("capabilities", capabilities("playguard", "playshelf"))
    await until(hass, lambda: not console.playguard_absent, "PlayGuard back")
    # They have their values again at once, without reloading the entry.
    await until(hass, lambda: value(hass, "binary_sensor", "parental_controls_enabled") == "on", "its values are back")
    assert hass.config_entries.async_entries(DOMAIN)[0].state is ConfigEntryState.LOADED


async def test_playguard_closed_survives_a_broker_restart(hass, broker, mqtt_up, agent, state) -> None:
    """PlayGuard closed, then the broker forgets everything and the agent says it again:
    the entities are still there and unavailable, then back with PlayGuard."""
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    agent.publish("capabilities", capabilities("playshelf"))
    await until(hass, lambda: console.playguard_absent, "PlayGuard absent")
    broker.stop()
    broker.start()
    await asyncio.sleep(1)
    agent_publishes_everything(agent, state, with_shelf=True)  # (a new client: the old one is gone)
    agent.publish("capabilities", capabilities("playshelf"))
    await until(hass, lambda: console.playguard_absent, "still absent", 15)
    assert value(hass, "binary_sensor", "parental_controls_enabled") == "unavailable"
    agent.publish("capabilities", capabilities("playguard", "playshelf"))
    await until(hass, lambda: value(hass, "binary_sensor", "parental_controls_enabled") == "on", "back", 15)


async def test_playguard_closed_for_a_day_then_opened(hass, mqtt_up, agent, state) -> None:
    """The agent notes PlayGuard's sessions (boreale-link#64) and keeps publishing while the app
    is closed: a day later a repair says so, the sensors show when, and opening it clears both."""
    now = int(dt_util.utcnow().timestamp())
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    closed_state = {
        **state,
        "console": {**state["console"], "app_launched": now - 40 * 3600, "app_closed": now - 30 * 3600},
    }
    agent.publish("capabilities", capabilities("playshelf"))
    agent.publish("playguard/state", closed_state)
    await until(hass, lambda: f"app_closed_{CONSOLE_ID}" in issues(hass), "the repair")
    assert value(hass, "sensor", "app_last_close") == dt_util.utc_from_timestamp(now - 30 * 3600).isoformat()
    opened = {**state, "console": {**state["console"], "app_launched": now, "app_closed": now - 30 * 3600}}
    agent.publish("capabilities", capabilities("playguard", "playshelf"))
    agent.publish("playguard/state", opened)
    await until(hass, lambda: f"app_closed_{CONSOLE_ID}" not in issues(hass), "the repair gone")
    assert value(hass, "sensor", "app_last_launch") == dt_util.utc_from_timestamp(now).isoformat()


async def test_the_player_follows_the_game_and_the_agent(hass, mqtt_up, agent, state) -> None:
    """The console's media player: the game with its icon, idle between games, off with the agent."""
    played = "0100000000010000"
    agent_publishes_everything(agent, state)
    icon = f"{TREE}/icon/{played.lower()}"
    agent.client.publish(icon, b"\xff\xd8 an icon", qos=1, retain=True).wait_for_publish(5)
    await set_up(hass, console_entry())
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    await until(hass, lambda: value(hass, "media_player", "console") == "playing", "the game is shown")
    entity_id = er.async_get(hass).async_get_entity_id("media_player", DOMAIN, uid("media_player", "console"))
    assert hass.states.get(entity_id).attributes["media_content_id"] == played
    await until(hass, lambda: "entity_picture" in hass.states.get(entity_id).attributes, "its icon")
    state["activity_today"]["now_playing"] = None
    agent.publish("playguard/state", state)
    await until(hass, lambda: value(hass, "media_player", "console") == "idle", "the game is closed")
    agent.crash()
    await until(hass, lambda: console.online is False, "the will")
    assert value(hass, "media_player", "console") == "off"
    agent_publishes_everything(agent, state)
    await until(hass, lambda: value(hass, "media_player", "console") == "idle", "back online")


# ---- 3. the broker itself restarts ----


async def restart(broker: Broker) -> None:
    broker.stop()
    await asyncio.sleep(0.2)
    broker.start()


async def test_broker_restart_clients_come_back(hass, broker, mqtt_up, agent, state) -> None:
    """A broker without persistence restarts: both clients reconnect by themselves,
    HA's subscriptions are made again, and what the agent says next is read."""
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    await restart(broker)
    await asyncio.sleep(3)  # the clients' reconnection delay
    assert value(hass, "sensor", "shelf_pending") == "3"  # nothing lost on HA's side
    agent.publish(f"{SHELF}/state", {**SHELF_STATE, "downloads": {**SHELF_STATE["downloads"], "pending": 7}})
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "7", "a state read after the restart", 15)


async def test_the_version_is_told_again_after_a_broker_restart(hass, broker, mqtt_up, agent, state) -> None:
    """After a restart without persistence the retained `integration` document is lost:
    the integration publishes it again when the agent says it is online."""
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    await until(hass, lambda: console.online is True, "online")
    broker.stop()
    broker.start()
    await asyncio.sleep(1)
    agent.connect()
    got: list[dict] = []
    agent.client.on_message = lambda _c, _u, m: (
        got.append(json.loads(m.payload)) if m.topic.endswith("/integration") else None
    )
    agent.client.subscribe(f"{TREE}/integration", qos=1)
    agent.online()
    await until(hass, lambda: bool(got), "the integration's version, told again", 15)
    assert got[0]["version"] and got[0]["schema"] == 1


async def test_the_version_is_told_again_when_the_agent_comes_back(hass, mqtt_up, agent, state) -> None:
    """The agent crashed (its will) and returns: the version is on the broker for it."""
    agent_publishes_everything(agent, state)
    agent.client.subscribe(f"{TREE}/integration", qos=1)
    seen: list[str] = []
    agent.client.on_message = lambda _c, _u, m: seen.append(m.topic)
    await set_up(hass, console_entry())
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    await until(hass, lambda: len(seen) >= 1, "told at start")
    agent.crash()
    await until(hass, lambda: console.online is False, "the will")
    agent.connect()
    agent.client.subscribe(f"{TREE}/integration", qos=1)
    got: list[str] = []
    agent.client.on_message = lambda _c, _u, m: got.append(m.topic)
    agent.online()
    await until(hass, lambda: console.online is True and bool(got), "told again", 10)


# ---- 4. orders ----


async def test_an_order_reaches_the_agent_and_a_refusal_comes_back(hass, mqtt_up, agent, state) -> None:
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    entity_id = er.async_get(hass).async_get_entity_id("number", DOMAIN, f"{CONSOLE_ID}_limit_mon")
    with patch("custom_components.boreale.coordinator.ORDER_TIMEOUT", 5):
        call = asyncio.ensure_future(
            hass.services.async_call("number", "set_value", {"entity_id": entity_id, "value": 90}, blocking=True)
        )
        await until(
            hass, lambda: any("limit_mon/set" in t for t, _ in agent.orders), "the order at the agent", settle=False
        )
        agent.publish(
            "playguard/event",
            {
                "schema": 1,
                "source": "agent",
                "ts": 1,
                "event_type": "command_rejected",
                "entity": "limit_mon",
                "payload": "90",
                "reason": "busy",
                "rc": None,
            },  # fmt: skip
            retain=False,
        )
        with pytest.raises(HomeAssistantError):
            await call


async def test_a_one_shot_order_says_when_it_was_sent_and_an_expired_one_comes_back(
    hass, mqtt_up, agent, state
) -> None:
    """The envelope reaches a real broker as JSON, the agent's refusal `expired`
    (an order too old for its delay) comes back as a notification, translated;
    a setting stays plain text."""
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    registry = er.async_get(hass)
    stop = registry.async_get_entity_id("button", DOMAIN, f"{CONSOLE_ID}_stop_today")
    limit = registry.async_get_entity_id("number", DOMAIN, f"{CONSOLE_ID}_limit_mon")
    await hass.services.async_call("button", "press", {"entity_id": stop}, blocking=True)
    await hass.services.async_call("number", "set_value", {"entity_id": limit, "value": 90}, blocking=True)
    await until(hass, lambda: any("limit_mon/set" in t for t, _ in agent.orders), "the orders", settle=False)
    sent = dict(agent.orders)
    topic = next(t for t in sent if t.endswith("stop_today/set"))
    envelope = json.loads(sent[topic])
    assert envelope == json.loads(stamped("PRESS"))
    assert next(p for t, p in sent.items() if t.endswith("limit_mon/set")) == "90"
    agent.publish(
        "playguard/event",
        {
            "schema": 1,
            "source": "agent",
            "ts": 1,
            "event_type": "command_rejected",
            "entity": "stop_today",
            "payload": "PRESS",
            "reason": "expired",
            "rc": None,
        },  # fmt: skip
        retain=False,
    )
    notifications = persistent_notification._async_get_or_create_notifications
    await until(
        hass,
        lambda: any("waited too long" in n["message"] for n in notifications(hass).values()),
        "the expired order told",
    )


async def test_an_order_waits_for_an_agent_that_is_gone(hass, mqtt_up, agent, state) -> None:
    """The order is retained: the agent reads it when it reconnects, possibly much later."""
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    agent.crash()
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    await until(hass, lambda: console.online is False, "the will")
    entity_id = er.async_get(hass).async_get_entity_id("number", DOMAIN, f"{CONSOLE_ID}_limit_mon")
    await hass.services.async_call("number", "set_value", {"entity_id": entity_id, "value": 45}, blocking=True)
    agent.orders.clear()
    agent_publishes_everything(agent, state)
    await until(hass, lambda: any("limit_mon/set" in t and p == "45" for t, p in agent.orders), "the retained order")


async def test_the_pause_order_of_playshelf_is_not_retained(hass, mqtt_up, agent, state) -> None:
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    entity_id = er.async_get(hass).async_get_entity_id("button", DOMAIN, f"{CONSOLE_ID}_shelf_pause")
    await hass.services.async_call("button", "press", {"entity_id": entity_id}, blocking=True)
    await until(hass, lambda: any(t.endswith("pause_downloads/set") for t, _ in agent.orders), "the pause")
    # A later session of the agent does not receive it again.
    agent.crash()
    agent.orders.clear()
    agent.connect()
    await asyncio.sleep(0.5)
    assert not any(t.endswith("pause_downloads/set") for t, _ in agent.orders)


async def test_playshelf_events_come_through_and_are_not_told_twice(hass, mqtt_up, agent, state) -> None:
    """The agent relays PlayShelf's event (not retained) and the entity says it; one a
    broker kept (a publisher that retained it by mistake) is not told again after a restart."""
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    assert value(hass, "event", "shelf_events") == "unknown"
    agent.publish(
        f"{SHELF}/event", {"schema": 1, "event_type": "download_finished", "title": "Pixel Cats"}, retain=False
    )
    await until(hass, lambda: value(hass, "event", "shelf_events") not in ("unknown", None), "the event")
    entity_id = er.async_get(hass).async_get_entity_id("event", DOMAIN, f"{CONSOLE_ID}_shelf_events")
    attributes = hass.states.get(entity_id).attributes
    assert (attributes["event_type"], attributes["title"]) == ("download_finished", "Pixel Cats")

    # One kept by the broker (a publisher that retained it) comes live without the flag, so it is
    # told; handed over at the next subscription it is old news, and is not told again.
    agent.publish(f"{SHELF}/event", {"schema": 1, "event_type": "queue_empty"}, retain=True)
    await until(hass, lambda: hass.states.get(entity_id).attributes["event_type"] == "queue_empty", "queue empty")
    told = hass.states.get(entity_id).state  # the event's time
    assert await hass.config_entries.async_reload(hass.config_entries.async_entries(DOMAIN)[0].entry_id)
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "back")
    await asyncio.sleep(0.5)
    assert hass.states.get(entity_id).state == told  # the entity's own last state, not a new event


# ---- 5. data that is not what it should be ----


@pytest.mark.parametrize(
    "bad",
    [
        "",
        "garbage",
        "[]",
        "null",
        "42",
        '{"schema": "x"}',
        '{"schema": true}',
        "{" * 5000,
        "\u0000\u0001",
        '{"timer": 5}',
    ],
)
async def test_invalid_documents_do_not_break_anything(hass, mqtt_up, agent, state, bad) -> None:
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    for sub in ("playguard/state", "playguard/system", "playguard/games", "playguard/activity", "playguard/week",
                "playguard/names", "playguard/event", "capabilities", "notices", f"{SHELF}/state"):  # fmt: skip
        agent.publish(sub, bad, retain=False)
    agent.publish("availability", "online", retain=False)
    await asyncio.sleep(0.3)
    await hass.async_block_till_done()
    assert hass.config_entries.async_entries(DOMAIN)[0].state.value == "loaded"
    assert value(hass, "sensor", "shelf_pending") in ("3", "unknown", "unavailable")


async def test_a_burst_of_states_keeps_the_last_one(hass, mqtt_up, agent, state) -> None:
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    for n in range(300):
        agent.client.publish(
            f"{TREE}/{SHELF}/state",
            json.dumps({**SHELF_STATE, "downloads": {**SHELF_STATE["downloads"], "pending": n}}),
            qos=1,
        )
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "299", "the last of 300")


async def test_a_large_report_is_cut(hass, mqtt_up, agent, state) -> None:
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    agent.publish("playguard/report", "x" * 500_000)
    await until(hass, lambda: console.report is not None, "the report")
    assert len(console.report) <= 128 * 1024


# ---- 6. versions ----


async def test_agent_behind_the_app_then_updated(hass, mqtt_up, agent, state) -> None:
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    system = fixture("system.json")
    system["versions"].update(app="1.5.0", agent="1.2.0")
    agent.publish("system", system)
    await until(hass, lambda: f"agent_version_{CONSOLE_ID}" in issues(hass), "the repair")
    system["versions"].update(agent="1.5.0")
    agent.publish("system", system)
    await until(hass, lambda: f"agent_version_{CONSOLE_ID}" not in issues(hass), "the repair gone")


async def test_a_newer_schema_then_the_integration_catches_up(hass, mqtt_up, agent, state) -> None:
    agent_publishes_everything(agent, state)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "start")
    agent.publish(f"{SHELF}/state", {**SHELF_STATE, "schema": 99}, retain=False)
    await until(hass, lambda: f"newer_schema_{CONSOLE_ID}" in issues(hass), "newer schema repair")
    assert value(hass, "sensor", "shelf_pending") == "3"  # the last known stays
    agent.publish(f"{SHELF}/state", SHELF_STATE, retain=False)
    await until(hass, lambda: f"newer_schema_{CONSOLE_ID}" not in issues(hass), "repair gone")


async def test_the_console_moves_from_the_old_tree_to_the_new_one(hass, mqtt_up, broker, state) -> None:
    old = Agent(broker, f"playguard/{CONSOLE_ID}")
    old.connect()
    old.publish("state", state)
    old.online()
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Salon",
        unique_id=CONSOLE_ID,
        data={CONF_CONSOLE_ID: CONSOLE_ID, CONF_PREFIX: "playguard"},
        options={CONF_TAKE_OVER: True},
        minor_version=3,
    )
    await set_up(hass, entry)
    await until(hass, lambda: value(hass, "binary_sensor", "parental_controls_enabled") == "on", "old tree")
    new = Agent(broker, TREE)
    agent_publishes_everything(new, state)
    await until(hass, lambda: entry.runtime_data.tree == 2, "the move")
    assert entry.data[CONF_PREFIX] == "boreale"


# ---- 7. Lantern bridge ----


def bridge_entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="Shelf",
        unique_id=f"bridge_{UID}",
        data={CONF_KIND: KIND_BRIDGE, CONF_BRIDGE_ID: UID, CONF_BRIDGE_PREFIX: "lantern-bridge"},
        minor_version=3,
    )


def bridge_agent(broker: Broker) -> Agent:
    return Agent(broker, f"lantern-bridge/{UID}")


async def test_bridge_state_will_and_repair(hass, mqtt_up, broker) -> None:
    bridge = bridge_agent(broker)
    bridge.connect()
    bridge.publish("state", BRIDGE_STATE)
    bridge.online()
    await set_up(hass, bridge_entry())
    await until(hass, lambda: value(hass, "sensor", "status", False) == "ok", "the bridge's state")
    bridge.crash()
    await until(hass, lambda: value(hass, "binary_sensor", "reachable", False) == "off", "the will")
    assert value(hass, "sensor", "status", False) == "unavailable"
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=GONE_AFTER + 5))
    await until(hass, lambda: f"bridge_gone_{UID}" in issues(hass), "the repair")
    bridge = bridge_agent(broker)
    bridge.connect()
    bridge.publish("state", BRIDGE_STATE)
    bridge.online()
    await until(hass, lambda: f"bridge_gone_{UID}" not in issues(hass), "the repair gone")
    await until(hass, lambda: value(hass, "sensor", "status", False) == "ok", "values back")


async def test_bridge_source_down_and_rescan_order(hass, mqtt_up, broker) -> None:
    bridge = bridge_agent(broker)
    bridge.connect()
    bridge.client.subscribe(f"lantern-bridge/{UID}/order/#", qos=1)
    bridge.publish("state", {**BRIDGE_STATE, "sources": [{"id": "shop", "kind": "tinfoil", "up": False}]})
    bridge.online()
    await set_up(hass, bridge_entry())
    await until(hass, lambda: f"bridge_source_{UID}_shop" in issues(hass), "source repair")
    entity_id = er.async_get(hass).async_get_entity_id("button", DOMAIN, f"bridge_{UID}_bridge_rescan")
    await hass.services.async_call("button", "press", {"entity_id": entity_id}, blocking=True)
    await until(hass, lambda: any(t.endswith("order/rescan") for t, _ in bridge.orders), "the rescan order")
    bridge.publish("state", BRIDGE_STATE, retain=False)
    await until(hass, lambda: f"bridge_source_{UID}_shop" not in issues(hass), "repair gone")


async def test_bridge_journal_lines_and_garbage(hass, mqtt_up, broker) -> None:
    bridge = bridge_agent(broker)
    bridge.connect()
    bridge.publish("state", BRIDGE_STATE)
    bridge.online()
    await set_up(hass, bridge_entry())
    await until(hass, lambda: value(hass, "sensor", "status", False) == "ok", "state")
    for bad in ("garbage", "[]", json.dumps({"schema": 9, "kind": "x"}), json.dumps({"schema": 1, "kind": 3})):
        bridge.publish("event", bad, retain=False)
    bridge.publish(
        "event", {"schema": 1, "kind": "scan", "subject": "games", "detail": "12 titles", "ts": 5}, retain=False
    )
    entity_id = er.async_get(hass).async_get_entity_id("event", DOMAIN, f"bridge_{UID}_bridge_journal")
    await until(hass, lambda: hass.states.get(entity_id).attributes.get("event_type") == "scan", "the journal line")


async def test_bridge_restarts_with_a_broker_restart(hass, broker, mqtt_up) -> None:
    bridge = bridge_agent(broker)
    bridge.connect()
    bridge.publish("state", BRIDGE_STATE)
    bridge.online()
    await set_up(hass, bridge_entry())
    await until(hass, lambda: value(hass, "sensor", "status", False) == "ok", "state")
    await restart(broker)
    await asyncio.sleep(3)
    bridge.publish("state", {**BRIDGE_STATE, "status": "warn"})
    bridge.online()
    await until(hass, lambda: value(hass, "sensor", "status", False) == "warn", "state after the restart", 15)


# ---- 6. tools/fake_agent.py, as someone runs it by hand ----


def hand_run(broker: Broker, scenario: str) -> Any:
    args = fake_agent.parse(["--port", str(broker.port), "--scenario", scenario])
    (made_up,) = fake_agent.build(args)
    made_up.connect()
    broker.clients.append(made_up._client)  # noqa: SLF001
    return made_up


async def test_fake_agent_console_crash_and_orders(hass, mqtt_up, broker) -> None:
    made_up = hand_run(broker, "both")
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "the made-up console's figures")
    made_up.bump()
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "4", "a figure that moved")
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    made_up.crash()
    await until(hass, lambda: console.online is False, "the will")
    made_up.comes_back()
    broker.clients.append(made_up._client)  # noqa: SLF001
    await until(hass, lambda: console.online is True, "the made-up console back")
    await asyncio.sleep(1)  # its subscriptions to the orders reach the broker
    entity_id = er.async_get(hass).async_get_entity_id("number", DOMAIN, f"{CONSOLE_ID}_limit_mon")
    with patch("custom_components.boreale.coordinator.ORDER_TIMEOUT", 5):
        made_up.reject_next = True
        call = asyncio.ensure_future(
            hass.services.async_call("number", "set_value", {"entity_id": entity_id, "value": 90}, blocking=True)
        )
        with pytest.raises(HomeAssistantError):
            await call
    assert any("limit_mon/set" in t for t, _ in made_up.orders)


async def test_fake_agent_bridge(hass, mqtt_up, broker) -> None:
    hand_run(broker, "bridge")
    await set_up(hass, bridge_entry())
    await until(hass, lambda: value(hass, "sensor", "status", False) == "ok", "the made-up bridge's state")
