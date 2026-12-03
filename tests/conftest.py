"""Fixtures: a console on a mocked broker."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_mqtt_message

from custom_components.boreale.const import CONF_CONSOLE_ID, CONF_PREFIX, CONF_TAKE_OVER, DOMAIN
from custom_components.boreale.entities import ENTITIES

pytest_plugins = "pytest_homeassistant_custom_component"

FIXTURES = Path(__file__).parent / "fixtures"
CONSOLE_ID = "a1b2c3d4"  # the id in PlayGuard's state example
BASE = f"playguard/{CONSOLE_ID}"


def fixture(name: str) -> Any:
    """A JSON file of tests/fixtures (PlayGuard's own examples)."""
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


async def start_console_flow(hass: HomeAssistant) -> Any:
    """The user's flow, past its menu: a console (not a bridge)."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] == "menu" and result["menu_options"] == ["console", "bridge"]
    return await hass.config_entries.flow.async_configure(result["flow_id"], {"next_step_id": "console"})


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Loads custom_components/."""


@pytest.fixture(autouse=True)
def no_answer_wait():
    """An order's action does not wait for the console's answer, but in the
    tests of that wait (tests/test_orders.py)."""
    with patch("custom_components.boreale.coordinator.ORDER_TIMEOUT", 0):
        yield


ORDER_TS = 1764797000


def stamped(value: str, ts: int = ORDER_TS) -> str:
    """A one-shot order as it goes on the broker: its value and when it was sent."""
    return f'{{"schema":1,"ts":{ts},"value":"{value}"}}'


@pytest.fixture(autouse=True)
def order_clock():
    """The stamp of a one-shot order is the same in every test."""
    with patch("custom_components.boreale.coordinator.order_time", return_value=ORDER_TS + 0.4):
        yield


@pytest.fixture(autouse=True)
def latest_release():
    """PlayGuard's latest release, as GitHub's API gives it (no network in the tests)."""
    release = {"tag_name": "v1.4.0", "name": "PlayGuard 1.4.0", "html_url": "https://github.com/JigSawFr/PlayGuard/releases/tag/v1.4.0", "body": "## What changed"}  # fmt: skip
    with patch("custom_components.boreale.update.async_latest_release", return_value=release) as mock:
        yield mock


@pytest.fixture
async def mqtt_mock(mqtt_mock, mqtt_client_mock):
    """Home Assistant's MQTT mock, its socket closed at the end: the mocked
    client opens one but never closes it, which leaves MQTT's one-second
    housekeeping timer behind (a lingering timer fails the test)."""
    yield mqtt_mock
    mqtt_client_mock.on_socket_close(mqtt_client_mock, None, Mock(fileno=Mock(return_value=-1)))


@pytest.fixture
def state() -> dict:
    """PlayGuard's example state, orders allowed to change the timer, with profiles."""
    doc = fixture("state.json")
    doc["link"]["remote_timer_writes"] = True
    doc["link"]["publishes"] = dict.fromkeys(doc["link"]["publishes"], True)  # everything, the serial number too
    doc["profiles"] = ["School week", "Holidays"]
    return doc


@pytest.fixture
def entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="Salon",
        unique_id=CONSOLE_ID,
        data={CONF_CONSOLE_ID: CONSOLE_ID, CONF_PREFIX: "playguard"},
        options={CONF_TAKE_OVER: True},
        minor_version=3,
    )


def publish(hass: HomeAssistant, sub: str, doc: Any, retain: bool = False) -> None:
    """The console publishes `doc` on its topic `sub`. A broker hands a retained
    message over with the retain flag only to a new subscription (Home
    Assistant's client takes one per topic): live ones come without it."""
    payload = doc if isinstance(doc, str) else json.dumps(doc)
    async_fire_mqtt_message(hass, f"{BASE}/{sub}", payload, retain=retain)


@pytest.fixture
async def setup(hass: HomeAssistant, mqtt_mock, entry: MockConfigEntry, state: dict):
    """The integration set up, the console online with its state and activity,
    every entity on (those off by default turned on beforehand)."""
    registry = er.async_get(hass)
    for d in ENTITIES:
        if not d.enabled:
            registry.async_get_or_create(str(d.platform), DOMAIN, f"{CONSOLE_ID}_{d.key}", disabled_by=None)
    return await _async_setup(hass, entry, state)


@pytest.fixture
async def setup_defaults(hass: HomeAssistant, mqtt_mock, entry: MockConfigEntry, state: dict):
    """The same, with the entities as a new entry has them."""
    return await _async_setup(hass, entry, state)


async def _async_setup(hass: HomeAssistant, entry: MockConfigEntry, state: dict) -> MockConfigEntry:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    publish(hass, "availability", "online", retain=True)
    publish(hass, "state", state, retain=True)
    publish(hass, "activity", fixture("activity.json"), retain=True)
    names = {"0100000000010000": "Moonhop Odyssey", "01000A10041EA000": "Kart Rally Deluxe"}
    publish(hass, "names", {"schema": 1, "ts": 1, "games": names}, retain=True)
    await hass.async_block_till_done()
    return entry
