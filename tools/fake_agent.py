#!/usr/bin/env python3
"""A made-up Boréale agent, to try the integration without a console.

It speaks MQTT like the console's agent (PlayGuard, PlayShelf) or like a
Lantern bridge: the same topics, the same documents (the examples of
`tests/fixtures/`, with made-up games and names), the same last will. Point
it at the broker a real Home Assistant uses, add the integration there, and
the entities come alive. The broker scenarios of `tests/broker/` use the very
same documents.

    python3 tools/fake_agent.py --host 192.168.1.10 --scenario both
    python3 tools/fake_agent.py --scenario bridge --username ha --password '…'

While it runs, type a command on its input: `crash` (vanish, the broker
publishes the will), `return`, `leave` (clean goodbye), `online`, `bump`
(more PlayShelf downloads, a minute more of play), `reject` (refuse the next
order), `quit`. Orders from Home Assistant are logged, and accepted unless
`reject` was typed. Needs `paho-mqtt` (installed with the test requirements).
"""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys
import threading
import time
from typing import Any

import paho.mqtt.client as paho

FIXTURES = Path(__file__).resolve().parent.parent / "tests" / "fixtures"
CONSOLE_ID = "a1b2c3d4"  # the id in PlayGuard's state example
BRIDGE_UID = "0c9c2a8e-5d3a-4c7e-8b0a-6f1d2e3c4b5a"

SHELF_STATE: dict[str, Any] = {
    "schema": 1,
    "version": "1.2.0",
    "downloads": {"pending": 3, "running": 1, "paused": 0, "failed": 0, "progress": 42},
    "last_installed": "Pixel Cats",
    "storage": {"free": 5368709120},
}
BRIDGE_STATE: dict[str, Any] = {
    "schema": 1,
    "ts": 1_000_000,
    "bridge": {"uid": BRIDGE_UID, "name": "Shelf", "version": "0.1.0"},
    "status": "ok",
    "checks": [{"name": "disk", "status": "ok"}],
    "library": {"titles": 12, "apps": 14},
    "files": {"hashed": 30, "pending": 3, "pending_bytes": 100},
    "traffic": {"requests": 9, "sent_bytes": 1000, "errors": 4, "refused": 0, "transfers": 1},
    "sources": [{"id": "games", "kind": "folder", "up": True}],
    "uptime": 60,
}
MODULES = {"playguard": {"schema": 1, "version": "1.4.0"}, "playshelf": {"version": "1.2.0"}}


def fixture(name: str) -> Any:
    """A JSON example of tests/fixtures (PlayGuard's own)."""
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def playguard_state() -> dict[str, Any]:
    """PlayGuard's example state, with orders allowed to change the timer, everything published and two profiles."""
    doc = fixture("state.json")
    doc["link"]["remote_timer_writes"] = True
    doc["link"]["publishes"] = dict.fromkeys(doc["link"]["publishes"], True)  # everything, the serial number too
    doc["profiles"] = ["School week", "Holidays"]
    return doc


def capabilities(*modules: str) -> dict[str, Any]:
    return {"schema": 1, "platform": "switch", "modules": {m: MODULES[m] for m in modules}}


def console_documents(with_playguard: bool = True, with_shelf: bool = True) -> dict[str, Any]:
    """The documents a console's agent keeps on the broker, by sub-topic (all retained)."""
    modules = [m for m, wanted in (("playguard", with_playguard), ("playshelf", with_shelf)) if wanted]
    docs: dict[str, Any] = {"capabilities": capabilities(*modules)}
    if with_playguard:
        docs["playguard/state"] = playguard_state()
        docs["playguard/activity"] = fixture("activity.json")
        docs["system"] = fixture("system.json")
    if with_shelf:
        docs["playshelf/state"] = copy.deepcopy(SHELF_STATE)
    return docs


class FakeAgent:
    """One agent on one tree (`<base>`): documents, availability and a last will."""

    def __init__(self, base: str, docs: dict[str, Any], host: str, port: int, auth: tuple[str, str] | None) -> None:
        self.base, self.docs = base, docs
        self.host, self.port = host, port
        self.orders: list[tuple[str, str]] = []
        self.reject_next = False
        self.up = False
        self._client = self._new_client(auth)
        self._auth = auth

    def _new_client(self, auth: tuple[str, str] | None) -> paho.Client:
        client = paho.Client(paho.CallbackAPIVersion.VERSION2)
        if auth:
            client.username_pw_set(*auth)
        client.will_set(f"{self.base}/availability", "offline", qos=1, retain=True)
        client.on_connect = self._on_connect
        client.on_message = self._on_message
        return client

    # -- the broker's side --

    def _on_connect(self, client: paho.Client, _u: Any, _f: Any, reason: Any, _p: Any = None) -> None:
        if getattr(reason, "is_failure", False):
            log(f"connection refused: {reason}")
            return
        log(f"connected to {self.host}:{self.port}, tree {self.base}")
        client.subscribe(f"{self.base}/+/set", qos=1)
        client.subscribe(f"{self.base}/+/+/set", qos=1)
        client.subscribe(f"{self.base}/order/#", qos=1)
        self.publish_all()

    def _on_message(self, _c: paho.Client, _u: Any, msg: paho.MQTTMessage) -> None:
        payload = msg.payload.decode(errors="replace")
        self.orders.append((msg.topic, payload))
        log(f"order {msg.topic[len(self.base) + 1 :]} = {payload!r}")
        if self.reject_next and msg.topic.endswith("/set") and "/playguard/" in msg.topic:
            self.reject_next = False
            entity = msg.topic.removesuffix("/set").rsplit("/", 1)[-1]
            self.event("playguard/event", entity, payload, reason="busy")
            log(f"  refused ({entity})")

    def event(self, sub: str, entity: str, payload: str, reason: str) -> None:
        self.publish(
            sub,
            {
                "schema": 1,
                "source": "agent",
                "ts": int(time.time()),
                "event_type": "command_rejected",
                "entity": entity,
                "payload": payload,
                "reason": reason,
                "rc": None,
            },
            retain=False,
        )

    # -- what the agent says --

    def publish(self, sub: str, doc: Any, retain: bool = True) -> None:
        payload = doc if isinstance(doc, str) else json.dumps(doc)
        self._client.publish(f"{self.base}/{sub}", payload, qos=1, retain=retain)

    def publish_all(self) -> None:
        for sub, doc in self.docs.items():
            self.publish(sub, doc)
        self.publish("availability", "online")

    def connect(self) -> None:
        self._client.connect(self.host, self.port)
        self._client.loop_start()
        self.up = True

    def crash(self) -> None:
        """Vanishes without a goodbye: the broker publishes the last will."""
        if not self.up:
            return
        self._client.loop_stop()
        self._client._sock.close()  # noqa: SLF001
        self.up = False
        log("crashed: waiting for the broker's will")

    def comes_back(self) -> None:
        if self.up:
            return
        self._client = self._new_client(self._auth)
        self.connect()

    def leave(self) -> None:
        if not self.up:
            return
        self._client.publish(f"{self.base}/availability", "offline", qos=1, retain=True).wait_for_publish(5)
        self._client.disconnect()
        self._client.loop_stop()
        self.up = False
        log("left (offline published)")

    def bump(self) -> None:
        """Something moved: more downloads, one more minute of play, a newer timestamp."""
        shelf = self.docs.get("playshelf/state")
        if shelf:
            shelf["downloads"]["pending"] += 1
            self.publish("playshelf/state", shelf)
        activity = self.docs.get("playguard/activity")
        if activity:
            activity["total_s"] += 60
            activity["total_min"] = activity["total_s"] // 60
            self.publish("playguard/activity", activity)
        if "state" in self.docs:  # a bridge
            self.docs["state"]["ts"] += 60
            self.docs["state"]["library"]["titles"] += 1
            self.publish("state", self.docs["state"])
        log("bumped")


def log(text: str) -> None:
    print(f"[fake agent] {text}", flush=True)


def build(args: argparse.Namespace) -> list[FakeAgent]:
    auth = (args.username, args.password) if args.username else None
    agents: list[FakeAgent] = []
    if args.scenario in ("playguard", "playshelf", "both"):
        docs = console_documents(with_playguard=args.scenario != "playshelf", with_shelf=args.scenario != "playguard")
        agents.append(FakeAgent(f"{args.prefix}/{args.console_id}", docs, args.host, args.port, auth))
    if args.scenario == "bridge":
        uid = args.bridge_uid
        docs = {"state": {**copy.deepcopy(BRIDGE_STATE), "bridge": {**BRIDGE_STATE["bridge"], "uid": uid}}}
        agents.append(FakeAgent(f"{args.bridge_prefix}/{uid}", docs, args.host, args.port, auth))
    return agents


def parse(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="A made-up Boréale agent for a real Home Assistant and broker.")
    p.add_argument("--host", default="127.0.0.1", help="the MQTT broker (default 127.0.0.1)")
    p.add_argument("--port", type=int, default=1883)
    p.add_argument("--username")
    p.add_argument("--password", default="")
    p.add_argument(
        "--scenario",
        choices=("playguard", "playshelf", "both", "bridge"),
        default="both",
        help="what the agent is: PlayGuard, PlayShelf, a console with both (default) or a Lantern bridge",
    )
    p.add_argument("--prefix", default="boreale", help="the console's topic prefix (default boreale)")
    p.add_argument("--console-id", default=CONSOLE_ID)
    p.add_argument("--bridge-prefix", default="lantern-bridge")
    p.add_argument("--bridge-uid", default=BRIDGE_UID)
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    agents = build(args)
    for agent in agents:
        agent.connect()
    log("commands: crash, return, leave, online, bump, reject, quit")
    try:
        for line in sys.stdin:
            command = line.strip()
            for agent in agents:
                if command == "crash":
                    agent.crash()
                elif command == "return":
                    agent.comes_back()
                elif command == "leave":
                    agent.leave()
                elif command == "online":
                    agent.publish_all()
                elif command == "bump":
                    agent.bump()
                elif command == "reject":
                    agent.reject_next = True
                    log("the next order will be refused")
            if command == "quit":
                break
        else:  # no input (a service, a pipe that closed): stay up until interrupted
            threading.Event().wait()
    except KeyboardInterrupt:
        pass
    for agent in agents:
        agent.leave()
    return 0


if __name__ == "__main__":
    sys.exit(main())
