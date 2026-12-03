"""A real Mosquitto broker, a real MQTT client in Home Assistant, and a
simulated agent on the other end: what the mocked broker of the other tests
cannot show (retained messages, last will, reconnection, ordering)."""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import threading
import time
from typing import Any
from unittest.mock import patch

from homeassistant.core import HomeAssistant
import paho.mqtt.client as paho
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.boreale.const import DOMAIN


def _load_fake_agent() -> Any:
    """tools/fake_agent.py, the agent the tests and a hand-run try share (tools/ is not a package)."""
    path = Path(__file__).resolve().parents[2] / "tools" / "fake_agent.py"
    spec = importlib.util.spec_from_file_location("fake_agent", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


fake_agent = _load_fake_agent()


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Broker:
    """A Mosquitto that can be stopped and started again (retained messages are
    kept in memory only: a restart forgets them, as a small broker does)."""

    def __init__(self, tmp: Path) -> None:
        self.port = _free_port()
        self.log = tmp / "mosquitto.log"
        self.proc: subprocess.Popen | None = None
        self.restarts = 0
        self.clients: list[paho.Client] = []  # every agent's client, stopped with the broker

    def start(self) -> None:
        with self.log.open("ab") as log:
            # No config file: the distribution's AppArmor profile cannot read /tmp.
            self.proc = subprocess.Popen(["mosquitto", "-p", str(self.port)], stdout=subprocess.DEVNULL, stderr=log)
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


@pytest.fixture
async def mqtt_up(hass: HomeAssistant, mqtt_entry: MockConfigEntry):
    mqtt_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mqtt_entry.entry_id)
    await hass.async_block_till_done()
    yield
    # Home Assistant's client leaves before the broker does (after a moment: one
    # that has just reconnected is still telling the broker it is born).
    await asyncio.sleep(1)
    await hass.async_block_till_done()
    for entry in hass.config_entries.async_entries(DOMAIN):
        await hass.config_entries.async_unload(entry.entry_id)
    await hass.config_entries.async_unload(mqtt_entry.entry_id)
    await hass.async_block_till_done()


class RealAgent:
    """The console's own agent, built for Linux (boreale-link's `agent/host`) and run
    against a made-up console: what it really publishes, and how it really reacts.
    Its control channel is stdin (`relay open …`, `crash`…); `ORDER …` lines come back."""

    ID = "a1b2c3d4"

    def __init__(self, binary: str, broker: Broker, work: Path) -> None:
        self.binary, self.broker, self.work = binary, broker, work
        self.proc: subprocess.Popen | None = None
        self.lines: list[str] = []

    def prepare(self, console_commands: str = "") -> None:
        sd = self.work / "console" / "sdmc:"
        for d in ("config/boreale/apps", "switch", "config/playguard/nand/sysmmc/sync"):
            (sd / d).mkdir(parents=True)
        (sd / "config/boreale/link.conf").write_text(
            f"schema=1\nenabled=1\nhost=127.0.0.1\nport={self.broker.port}\ntls=0\nallow_anonymous=1\n"
            f"console_id={self.ID}\nconsole_name=Salon\ntopic_prefix=boreale\ndiscovery_prefix=homeassistant\n"
        )
        (sd / "config/boreale/agent.conf").write_text("schema=1\ncheck_versions=0\ncheck_clock=0\nlog_level=debug\n")
        (sd / "config/boreale/apps/playguard.conf").write_text(
            "schema=1\nname=PlayGuard\nversion=1.4.0\nnro=switch/PlayGuard.nro\npublish=1\n"
        )
        (sd / "switch/PlayGuard.nro").write_text("")
        sync = sd / "config/playguard/nand/sysmmc/sync"
        (sync / "nro_state.txt").write_text(
            "schema=1\nread_only=0\nfirmware=22.0.0\n"
        )  # PlayGuard lets the agent write
        (sd / "config/playguard/sync.conf").write_text("schema=1\npolicy=auto\n")
        (self.work / "console.init").write_text(console_commands)

    def start(self) -> None:
        self.proc = subprocess.Popen(
            [self.binary, str(self.work / "console"), str(self.work / "console.init")],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        threading.Thread(target=self._read, daemon=True).start()
        self.wait_for("READY")

    def _read(self) -> None:
        assert self.proc and self.proc.stdout
        for line in self.proc.stdout:
            self.lines.append(line.rstrip("\n"))

    def wait_for(self, prefix: str, seconds: float = 10) -> str:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            for line in self.lines:
                if line.startswith(prefix):
                    return line
            time.sleep(0.05)
        raise AssertionError(f"the agent never said {prefix!r}: {self.lines[-10:]}")

    def say(self, command: str) -> None:
        assert self.proc and self.proc.stdin
        self.proc.stdin.write(command + "\n")
        self.proc.stdin.flush()

    def crash(self) -> None:
        self.say("crash")
        assert self.proc
        self.proc.wait(5)

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait(5)


@pytest.fixture
def real_agent(broker: Broker, tmp_path: Path) -> Iterator[RealAgent]:
    """BOREALE_AGENT_BIN names the host agent (CI builds it; locally `make -C agent/host` in boreale-link)."""
    binary = os.environ.get("BOREALE_AGENT_BIN", "")
    if not binary or not Path(binary).is_file():
        pytest.skip("needs the real agent: set BOREALE_AGENT_BIN (boreale-link's agent/host/out/boreale-link-host)")
    agent = RealAgent(binary, broker, tmp_path / "agent")
    (tmp_path / "agent").mkdir()
    yield agent
    agent.stop()
