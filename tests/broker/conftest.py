"""A real Mosquitto broker, a real MQTT client in Home Assistant, and a
simulated agent on the other end: what the mocked broker of the other tests
cannot show (retained messages, last will, reconnection, ordering)."""

from __future__ import annotations

from collections.abc import Iterator
import json
from pathlib import Path
import shutil
import socket
import subprocess
import time
from typing import Any
from unittest.mock import patch

import paho.mqtt.client as paho
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Broker:
    """A Mosquitto that can be stopped and started again (retained messages are
    kept in memory only: a restart forgets them, as a small broker does)."""

    def __init__(self, tmp: Path) -> None:
        self.port = _free_port()
        self.conf = tmp / "mosquitto.conf"
        self.conf.write_text(
            f"listener {self.port} 127.0.0.1\nallow_anonymous true\npersistence false\nlog_dest stderr\n"
        )
        self.log = tmp / "mosquitto.log"
        self.proc: subprocess.Popen | None = None
        self.restarts = 0
        self.clients: list[paho.Client] = []  # every agent's client, stopped with the broker

    def start(self) -> None:
        with self.log.open("ab") as log:
            self.proc = subprocess.Popen(["mosquitto", "-c", str(self.conf)], stdout=subprocess.DEVNULL, stderr=log)
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", self.port), 0.1).close()
                return
            except OSError:
                time.sleep(0.05)
        code = self.proc.poll()
        self.proc.terminate()
        raise RuntimeError(f"mosquitto did not start (exit {code}): {self.log.read_text(errors='replace')[-500:]}")

    def stop(self) -> None:
        self.restarts += 1
        if self.proc:
            self.proc.terminate()
            self.proc.wait(5)
            self.proc = None


class Agent:
    """The console's agent, as a client: publishes documents, has a last will
    on `availability` (what the broker says when it vanishes)."""

    def __init__(self, broker: Broker, base: str) -> None:
        self.broker, self.base = broker, base
        self.client: paho.Client | None = None
        self.orders: list[tuple[str, str]] = []

    def connect(self) -> None:
        self.client = paho.Client(paho.CallbackAPIVersion.VERSION2)
        self.client.will_set(f"{self.base}/availability", "offline", qos=1, retain=True)
        self.client.on_message = lambda _c, _u, m: self.orders.append((m.topic, m.payload.decode(errors="replace")))
        self.client.connect("127.0.0.1", self.broker.port)
        self.broker.clients.append(self.client)
        self.client.loop_start()
        self.client.subscribe(f"{self.base}/+/set", qos=1)
        self.client.subscribe(f"{self.base}/+/+/set", qos=1)

    def publish(self, sub: str, doc: Any, retain: bool = True) -> None:
        payload = doc if isinstance(doc, str) else json.dumps(doc)
        self.client.publish(f"{self.base}/{sub}", payload, qos=1, retain=retain).wait_for_publish(5)

    def online(self) -> None:
        self.publish("availability", "online")

    def crash(self) -> None:
        """Vanishes without a goodbye: the broker publishes the last will."""
        self.client._sock.close()  # noqa: SLF001
        self.client.loop_stop()
        self.client = None

    def leave(self) -> None:
        """A clean stop: the agent says it is off, then disconnects."""
        self.publish("availability", "offline")
        self.client.disconnect()
        self.client.loop_stop()
        self.client = None


@pytest.fixture(autouse=True)
def _sockets(socket_enabled: None) -> None:
    """Home Assistant's tests forbid sockets; these ones talk to a broker."""


@pytest.fixture
def broker(tmp_path: Path) -> Iterator[Broker]:
    if shutil.which("mosquitto") is None:
        pytest.skip("needs mosquitto (apt install mosquitto)")
    b = Broker(tmp_path)
    b.start()
    yield b
    for client in b.clients:
        client.loop_stop()
        client.disconnect()
    b.stop()


@pytest.fixture
def mqtt_entry(broker: Broker) -> Iterator[MockConfigEntry]:
    from homeassistant.components.mqtt.client import MQTT
    from homeassistant.exceptions import HomeAssistantError

    birth = MQTT._async_resubscribe_and_publish_birth_message  # noqa: SLF001

    async def _birth(self: MQTT, message: Any) -> None:
        """Home Assistant's birth message, which fails (in a task nobody awaits) when
        the broker goes away just then: the restart scenarios do exactly that."""
        try:
            await birth(self, message)
        except HomeAssistantError:
            pass

    with (
        patch.object(MQTT, "_async_resubscribe_and_publish_birth_message", _birth),
        patch("homeassistant.config.load_yaml_config_file", return_value={}),
        patch("homeassistant.components.mqtt.client.DISCOVERY_COOLDOWN", 0.1),  # 5 s: the birth message waits it out
    ):
        yield MockConfigEntry(domain="mqtt", data={"broker": "127.0.0.1", "port": broker.port})
