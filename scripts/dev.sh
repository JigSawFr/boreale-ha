#!/bin/sh
# One command for a development Home Assistant: `scripts/dev.sh up`.
# Home Assistant (with this integration), Mosquitto (with the ACL of
# docs/broker-security.md) and made-up agents (tools/fake_agent.py), in Docker.
set -e
cd "$(dirname "$0")/.."
compose="docker compose -f dev/compose.yaml"

case "${1:-up}" in
  up)
    $compose up -d --build
    cat <<'MSG'

Home Assistant:  http://localhost:8123   (first start: create a user, a minute or two)
Then, once: Settings > Devices & services > Add integration > MQTT
            broker `mosquitto`, port 1883, user `homeassistant`, password `dev`
and:        Add integration > Boréale > Console (id a1b2c3d4), then Boréale > Bridge.

Logs: scripts/dev.sh logs        Agent commands: scripts/dev.sh agent [console|bridge]
Integration changed? scripts/dev.sh restart      Start over: scripts/dev.sh reset
MSG
    ;;
  down) $compose down ;;
  restart) $compose restart homeassistant ;;
  logs) shift; $compose logs -f "${@:-homeassistant}" ;;
  agent) $compose attach "${2:-console}" ;; # crash, return, leave, online, bump, reject, quit; Ctrl-P Ctrl-Q to detach
  reset) $compose down -v ;;
  *) echo "usage: $0 [up|down|restart|logs [service]|agent [console|bridge]|reset]" >&2; exit 2 ;;
esac
