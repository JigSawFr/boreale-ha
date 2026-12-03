"""The real agent (boreale-link's `agent/host`, the console's own code built for
Linux) on one side, Home Assistant on the other: the scenarios of PlayGuard and
PlayShelf played with what the agent really publishes, and a parity check of
the examples the other tests (and `tools/fake_agent.py`) use against it. The
Lantern bridge stays simulated. Skipped without BOREALE_AGENT_BIN."""

from __future__ import annotations

import json
import time
from typing import Any

from homeassistant.helpers import entity_registry as er
import paho.mqtt.client as paho

from custom_components.boreale.const import DOMAIN

from ..conftest import CONSOLE_ID
from .conftest import Broker, RealAgent, fake_agent
from .test_scenarios import SHELF_STATE, console_entry, set_up, until, value

TREE = f"boreale/{CONSOLE_ID}"
CONSOLE = "game 0100aaaa00001000 1800\nspent 1800\nplaying 0100aaaa00001000\n"


def start_console(agent: RealAgent) -> None:
    agent.prepare(CONSOLE)
    agent.start()
    agent.say("relay open playshelf 1.2.0")
    agent.wait_for("OK open playshelf")
    agent.say(f"relay publish playshelf state retained {json.dumps(SHELF_STATE, separators=(',', ':'))}")


def entity(hass, platform: str, key: str) -> str:
    return er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"{CONSOLE_ID}_{key}")


async def test_the_real_console_playguard_and_playshelf(hass, mqtt_up, real_agent) -> None:
    start_console(real_agent)
    await set_up(hass, console_entry())
    await until(hass, lambda: value(hass, "sensor", "shelf_pending") == "3", "PlayShelf's figures, relayed")
    await until(hass, lambda: value(hass, "binary_sensor", "parental_controls_enabled") == "on", "PlayGuard's state")
    console = hass.config_entries.async_entries(DOMAIN)[0].runtime_data
    await until(hass, lambda: console.online is True, "the agent online")

    # An order for PlayGuard: the agent carries it out, its next state says so.
    limit = entity(hass, "number", "limit_mon")
    await hass.services.async_call("number", "set_value", {"entity_id": limit, "value": 90}, blocking=True)
    await until(hass, lambda: value(hass, "number", "limit_mon") == "90", "the limit the agent applied")

    # An order for PlayShelf reaches it through the relay.
    await hass.services.async_call(
        "button", "press", {"entity_id": entity(hass, "button", "shelf_pause")}, blocking=True
    )
    real_agent.wait_for("ORDER playshelf")

    # It vanishes: the broker's last will.
    real_agent.crash()
    await until(hass, lambda: console.online is False, "the last will")
    assert value(hass, "sensor", "shelf_pending") == "3"  # the last values are kept


def shapes(doc: Any, path: str = "") -> dict[str, set[str]]:
    """Every key path of a document with the JSON types seen there (null is no type)."""
    out: dict[str, set[str]] = {}
    if isinstance(doc, dict):
        for key, value in doc.items():
            out.setdefault(f"{path}.{key}", set()).add(_type(value))
            for sub, types in shapes(value, f"{path}.{key}").items():
                out.setdefault(sub, set()).update(types)
    elif isinstance(doc, list):
        for item in doc:
            for sub, types in shapes(item, f"{path}[]").items():
                out.setdefault(sub, set()).update(types)
    return out


def _type(value: Any) -> str:
    return {bool: "bool", int: "number", float: "number", str: "string", list: "list", dict: "object"}.get(
        type(value), "null"
    )


def test_the_examples_are_what_the_agent_publishes(real_agent: RealAgent, broker: Broker) -> None:
    """Every key the examples have, the real agent writes, with the same type: what the
    simulated agent publishes is not an invention. (The agent may write more.)"""
    seen: dict[str, str] = {}
    client = paho.Client(paho.CallbackAPIVersion.VERSION2)
    client.on_message = lambda _c, _u, m: seen.__setitem__(m.topic[len(TREE) + 1 :], m.payload.decode())
    client.connect("127.0.0.1", broker.port)
    client.subscribe(f"{TREE}/#")
    client.loop_start()
    broker.clients.append(client)
    start_console(real_agent)

    for _ in range(100):
        if {"capabilities", "playguard/state", "playguard/activity", "system", "playshelf/state"} <= seen.keys():
            break
        time.sleep(0.1)
    problems: list[str] = []
    for sub, example in fake_agent.console_documents().items():
        assert sub in seen, f"the agent never published {sub}"
        real, ours = shapes(json.loads(seen[sub])), shapes(example)
        for path, types in ours.items():
            if path not in real:
                problems.append(f"{sub}{path}: in the example, never written by the agent")
            elif types - {"null"} and real[path] - {"null"} and not (types & real[path]):
                problems.append(f"{sub}{path}: {sorted(types)} in the example, {sorted(real[path])} from the agent")
    assert not problems, "\n".join(problems)
