"""Constants of the Boréale integration (PlayGuard's module for now).

The wire contract (topics, documents, orders) is PlayGuard's
docs/sync-protocol.md: https://github.com/boreale-labs/PlayGuard
"""

from __future__ import annotations

import re
from typing import Final

DOMAIN: Final = "boreale"
# The integration before Boréale: its entries are taken over once
# (__init__.py, config_flow.py), nothing of it is kept. The take-over goes
# with the release after the one that ships it (workbench's suivi).
LEGACY_DOMAIN: Final = "playguard"
# The imported statistics' source and id prefix ("playguard:<id>_play_time"):
# kept from before Boréale, so their history stays (Home Assistant cannot
# rename an external statistic).
STATISTICS_SOURCE: Final = "playguard"
# In an entry's data until its set-up took over the entry it was imported
# from (the integration before Boréale): that entry's id.
CONF_IMPORTED: Final = "imported_from"

# The documents' schema this integration understands, on every topic. A
# document of a newer one is not read (the last one known stays) and raises a
# repair issue; one without `schema` is schema 1.
SCHEMA: Final = 1

DEFAULT_PREFIX: Final = "playguard"
CONF_CONSOLE_ID: Final = "console_id"
CONF_PREFIX: Final = "topic_prefix"
# Which topic tree the console publishes on. 1: everything under
# <prefix>/<id>/ (PlayGuard before Boréale, default prefix "playguard").
# 2: Boréale's, shared by its homebrews: the device's topics under
# <prefix>/<id>/, PlayGuard's under <prefix>/<id>/playguard/ (default prefix
# "boreale"). An entry on tree 1 listens to both and follows the console to
# tree 2 at its first message there, then listens to tree 2 alone. Tree 1
# goes with the release after PlayGuard's that moves to tree 2.
CONF_TREE: Final = "tree"
BOREALE_PREFIX: Final = "boreale"
MODULE: Final = "playguard"
# The device's topics on tree 2 (and "icon/<APP_ID>"); the rest is the module's.
# PlayShelf's module (the homebrew relays through the agent): its topics are
# `<prefix>/<id>/playshelf/…`, at the device's level, not under PlayGuard's.
PLAYSHELF: Final = "playshelf"
DEVICE_TOPICS: Final = frozenset(
    {"availability", "capabilities", "system", "notices", "integration", "icon", PLAYSHELF}
)
# Turn the console's own Home Assistant discovery off (the integration's
# entities replace it).
CONF_TAKE_OVER: Final = "take_over_discovery"
# While the console is off the broker (asleep, off, out of reach), what it last
# said keeps showing: its sensors keep their last values, its controls are
# unavailable.
CONF_KEEP_VALUES: Final = "keep_values_asleep"
# A refusal that comes after the order's action returned (the console was
# asleep, or the order waited for PlayGuard) raises a notification.
CONF_NOTIFY_REFUSED: Final = "notify_refused"
# Hours PlayGuard may stay closed on a console that is on before a repair says
# so (0: never). The agent publishes `console.app_closed` and `app_launched`.
CONF_APP_CLOSED_HOURS: Final = "app_closed_hours"
DEFAULT_APP_CLOSED_HOURS: Final = 24
# What PlayGuard last said it does not publish (in the entry's data, kept
# across restarts): those entities are not created.
CONF_UNPUBLISHED: Final = "unpublished"
# The sensors of a function the console has off (reasons.py) that the
# integration disabled by itself and waits to hear about when the function is
# back (a repair offers to enable them), and those it is done with: answered,
# or enabled or disabled by the user (never disabled, nor asked about, again).
CONF_AUTO_DISABLED: Final = "auto_disabled"
CONF_AUTO_HANDLED: Final = "auto_handled"

CONSOLE_ID_RE: Final = re.compile(r"^[0-9a-f]{8}$")

DAYS: Final = ("sun", "mon", "tue", "wed", "thu", "fri", "sat")
# 1440 minutes means "no limit" on every topic and order.
NO_LIMIT: Final = 1440

# The restriction level's options. PlayGuard's level "none" is shown as
# "unrestricted", as in its own discovery (where Home Assistant would read
# "None" as unknown); the order still sends "none", which every PlayGuard
# version accepts.
RESTRICTION_OPTIONS: Final = ("unrestricted", "young_child", "child", "teen", "custom")
RESTRICTION_RENAMED: Final = (("none", "unrestricted"),)
# The events PlayGuard sends (sync_engine.c's event_type(), the ones its
# discovery declares).
EVENT_TYPES: Final = (
    "command_applied",
    "command_rejected",
    "command_waiting",
    # What the console does on its own (PlayGuard's sync_watch, from its agent).
    "play_started",
    "play_stopped",
    "time_warning",
    "play_blocked",
    # Derived here, from the state: the day's extended time went up.
    "time_added",
)

# What PlayShelf says on `playshelf/event` (not retained), through the agent:
# the ones this integration reads. Any other type (a newer PlayShelf) is skipped.
SHELF_EVENT_TYPES: Final = ("download_finished", "download_failed", "queue_empty")

# How long an order's action waits for the console's answer while it is on
# the broker: refused, the action fails, saying why; no answer by then (or
# waiting for PlayGuard), the order stays on the broker and the action returns.
ORDER_TIMEOUT: Final = 10.0
# The pace of orders (an automation that loops would flood the broker and the
# console): the same value again within ORDER_DUPLICATE_WINDOW seconds is dropped
# (not for a one-shot order, which adds up), and a key takes at most ORDER_BURST
# orders per ORDER_WINDOW seconds, the next ones being refused.
ORDER_DUPLICATE_WINDOW: Final = 1.0
ORDER_WINDOW: Final = 10.0
ORDER_BURST: Final = 5
# The orders that carry the time they were sent at (an envelope, `schema` 1):
# a one-shot order retained on the broker while the console was away must not
# be carried out days later, so the agent drops one older than its delay
# (`order_ttl_min`, 30 min by default) as "expired". The settings (limits,
# bedtime, switches), the profile and unlocking stay plain: they are
# retained for as long as they stand. A lock is one-shot, but only LOCK.
ONE_SHOT_ORDERS: Final = frozenset(
    {
        "add_bonus_time",
        "add_bonus_time_15",
        "add_bonus_time_30",
        "add_bonus_time_60",
        "stop_today",
        "sync_now",
        "export_report",
    }
)
ORDER_SCHEMA: Final = 1
# Why the console refuses an order (sync_apply.c's sync_reason_name()), each
# with its translation (exceptions.reason_<reason>); any other is shown as is.
REFUSAL_REASONS: Final = (
    "unknown_entity",
    "invalid",
    "out_of_range",
    "policy_off",
    "timer_writes_disabled",
    "read_only",
    "not_confirmed",
    "gated",
    "unlock_failed",
    "not_custom",
    "no_such_profile",
    "no_limit_today",
    "console_locked",
    "unsupported",
    "bedtime_off",
    "pctl_error",
    "busy",
    "expired",
)

# Each of the console's events, also on Home Assistant's event bus (with the
# console's device), for the logbook.
EVENT_PLAYGUARD: Final = "playguard_event"

# What the console is doing (the state's activity_today.now, PlayGuard 1.5),
# and "offline" while it is off the broker (asleep, off, out of reach).
# What a sensor shows in place of `unknown` when the state says why it has no
# value (reasons.py).
NOT_APPLICABLE: Final = "not_applicable"
NOT_ACTIVATED: Final = "not_activated"
EMPTY_OPTIONS: Final = (NOT_APPLICABLE, NOT_ACTIVATED)
# A check that ran and could not read what it measures (the clocks): its own state.
FAILED: Final = "failed"
CLOCK_OPTIONS: Final = (NOT_ACTIVATED, FAILED)

ACTIVITY_OPTIONS: Final = ("game", "homebrew", "playguard", "home", "suspended", "offline")

# The name of the app in front when it is Boréale's own applet (the console's
# state gives it no name: it has no title id).
APPLET_NAME: Final = "Boréale"

# Write classes of the entity table (source/sync/sync_entities.c).
WRITE_NONE: Final = "none"
WRITE_FREE: Final = "free"  # an order, refused only in read-only mode or under the "off" policy
WRITE_TIMER: Final = "timer"  # also needs "Orders may change the play timer" on the console

# What an entity shows (PlayGuard's sync.conf publish_* switches, the state's
# link.publishes): the parental controls always, the rest while published.
PUBLISH_CONTROLS: Final = "controls"
PUBLISH_ACTIVITY: Final = "activity"
PUBLISH_GAMES: Final = "games"
PUBLISH_ICONS: Final = "icons"
PUBLISH_CONSOLE: Final = "console"
PUBLISH_NETWORK: Final = "network"
PUBLISH_HARDWARE: Final = "hardware"
PUBLISH_SERIAL: Final = "serial"

# The device is the console as Nintendo names it (PlayGuard's discovery):
# hardware.model -> (model, model number).
MANUFACTURER: Final = "Nintendo"
MODEL: Final = "Nintendo Switch"
MODEL_NAMES: Final = {
    "erista": ("Nintendo Switch", "HAC-001"),
    "mariko": ("Nintendo Switch", "HAC-001(-01)"),
    "lite": ("Nintendo Switch Lite", "HDH-001"),
    "oled": ("Nintendo Switch \u2013 OLED Model", "HEG-001"),
}

# States that may still say the console's own discovery is on after it was
# asked off (one published before the order was handled): more mean the
# same entities twice, and a repair issue.
NATIVE_STATES_MAX: Final = 2

# Finished days are imported as long-term statistics a moment after the last
# one arrives (the broker hands the retained ones over in a burst).
STATISTICS_DELAY: Final = 5.0

# Entities an earlier version had, removed by the migration to 1.3 (the
# lock Parental controls does all three): (platform, key).
RETIRED: Final = (("binary_sensor", "temp_unlocked"), ("switch", "unlocked"), ("button", "lock_now"))

# Where the integration tells the console which version runs (retained, at
# every set-up; cleared when the entry is removed): PlayGuard warns of a
# newer release of the integration.
TOPIC_INTEGRATION: Final = "integration"


def tree_prefix(prefix: str) -> str:
    """Where a console on tree 1 under `prefix` publishes once on tree 2: the
    old default moves to Boréale's, a prefix of one's own stays."""
    return BOREALE_PREFIX if prefix == DEFAULT_PREFIX else prefix


def tree_topic(prefix: str, console_id: str, tree: int, sub: str) -> str:
    """A console's topic: `sub` ("state", "icon/+", "limit_mon/set") on its tree."""
    if tree >= 2 and sub.split("/", 1)[0] not in DEVICE_TOPICS:
        return f"{prefix}/{console_id}/{MODULE}/{sub}"
    return f"{prefix}/{console_id}/{sub}"


# A Lantern bridge (lantern-bridge) is the other kind of entry: it publishes its
# state on the broker under `<prefix>/<bridge id>`, and is told apart by its own id.
CONF_KIND: Final = "kind"
KIND_BRIDGE: Final = "bridge"
CONF_BRIDGE_ID: Final = "bridge_id"
CONF_BRIDGE_PREFIX: Final = "bridge_prefix"
DEFAULT_BRIDGE_PREFIX: Final = "lantern-bridge"
