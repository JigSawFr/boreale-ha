"""Diagnostics: what the console last published, its last report included."""

from __future__ import annotations

from typing import Any, cast

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntry

from . import PlayGuardConfigEntry, is_bridge
from .bridge import BridgeHub

# What may name someone: the console's name and nickname (often a child's),
# the saved profiles' names, the accounts' ids; the serial number, the
# Wi-Fi network's name and the console's address. Game names go too (the ids
# stay), PlayShelf's last installed game with them.
TO_REDACT = {"name", "nickname", "profiles", "uid", "serial", "ssid", "ip", "last_installed"}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: PlayGuardConfigEntry) -> dict[str, Any]:
    """The documents as received, less what may name or locate someone.
    PlayGuard never publishes the PIN or the broker's credentials, and the
    serial number only when asked to; the report is the one the console
    published (Remote access › Publish the diagnostic reports)."""
    if is_bridge(entry):
        hub = cast("BridgeHub", entry.runtime_data)
        return async_redact_data(
            {"entry": {"data": dict(entry.data)}, "online": hub.online, "state": hub.state},
            {"bridge_id", "uid", "name", "id"},
        )
    console = entry.runtime_data
    return async_redact_data(
        {
            "entry": {"data": dict(entry.data), "options": dict(entry.options)},
            "online": console.online,
            "state": console.state,
            "system": console.system,
            "capabilities": console.capabilities,
            # PlayShelf's state as the agent relays it (its games are named by
            # `last_installed` only, redacted), and what the integration told the
            # console and still waits for.
            "playshelf": {"announced": console.has_playshelf, "state": console.playshelf},
            "integration": {"published_version": console.published_version},
            "orders_waiting": console.orders_waiting,
            "games": {
                "installed": (console.games or {}).get("installed"),
                "listed": len((console.games or {}).get("games") or {}),
            },
            "activity": console.activity,
            "week": console.week,
            "names": {
                "games": len((console.names or {}).get("games") or {}),
                "accounts": len((console.names or {}).get("accounts") or {}),
            },
            "finished_days": sorted(console.finals),
            "last_event": console.last_event,
            "report": console.report,
        },
        TO_REDACT,
    )


async def async_get_device_diagnostics(
    hass: HomeAssistant, entry: PlayGuardConfigEntry, device: DeviceEntry
) -> dict[str, Any]:
    """The console's device: the same as its entry (one console per entry)."""
    return await async_get_config_entry_diagnostics(hass, entry)
