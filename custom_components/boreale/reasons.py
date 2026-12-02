"""Why a sensor has no value, when the console's state says so.

A sensor with a unit cannot show text, and `unknown` says nothing: a play
time left with no limit set is not a value that is missing, it is a value
that does not apply. For those sensors the state tells the reason, and the
sensor shows it as a state of its own (an enum sensor, translated) for as
long as it lasts, then goes back to its number.

The reason is read from the state alone: the same rules tell which functions
the console has off (`inactive_keys`), and so which sensors the integration
disables by default (coordinator.py).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from .const import FAILED, NOT_ACTIVATED, NOT_APPLICABLE

Reason = Callable[[dict[str, Any]], str | None]


def _timer(state: dict[str, Any]) -> str | None:
    """The play timer's counts: off is not activated, and with no limit to
    count against (none set today) they do not apply."""
    timer = state.get("timer")
    if not isinstance(timer, dict):
        return None
    if timer.get("enabled") is False:
        return NOT_ACTIVATED
    return NOT_APPLICABLE


def _week(state: dict[str, Any]) -> str | None:
    """The week's budget: 0 is none, so there is nothing to count against."""
    week = state.get("week")
    if not isinstance(week, dict) or "budget_min" not in week:
        return None
    return NOT_ACTIVATED if not week["budget_min"] else None


def _breaks(state: dict[str, Any]) -> str | None:
    """The eye-care breaks: an interval of 0 is no breaks."""
    breaks = state.get("breaks")
    if not isinstance(breaks, dict) or "interval_min" not in breaks:
        return None
    if not breaks["interval_min"]:
        return NOT_ACTIVATED
    # On, but none armed: breaks are counted from continuous play, so with
    # nobody playing there is none to wait for.
    return NOT_APPLICABLE if breaks.get("next_ts") is None else None


def _play_ends(state: dict[str, Any]) -> str | None:
    """When play has to stop: with the play timer off there is no limit nor
    bedtime to count to; otherwise nothing is due (no game played, games
    already blocked, neither a limit nor bedtime)."""
    timer = state.get("timer")
    if not isinstance(timer, dict) or not timer.get("supported"):
        return None
    return NOT_ACTIVATED if timer.get("enabled") is False else NOT_APPLICABLE


# What a sensor shows in place of unknown without that function being on or
# off for the integration to follow (no entities disabled for it).
DISPLAY_ONLY: dict[str, Reason] = {"play_ends": _play_ends}

# The sensors that can say why they are empty, by key.
REASONS: dict[str, Reason] = {
    "screen_time_remaining": _timer,
    "extended_screen_time": _timer,
    "week_played": _week,
    "week_left": _week,
    "next_break": _breaks,
}


def inactive_keys(state: dict[str, Any] | None) -> tuple[set[str], set[str]]:
    """The sensors of a function the console has off, and those of one it has
    on: (inactive, active). A function the state does not speak of is in
    neither. Only "not activated" counts (a timer with no limit today is on)."""
    inactive: set[str] = set()
    active: set[str] = set()
    if not isinstance(state, dict):
        return inactive, active
    for key, rule in REASONS.items():
        reason = rule(state)
        if reason == NOT_ACTIVATED:
            inactive.add(key)
        elif _known(key, state):
            active.add(key)
    return inactive, active


# Where a sensor's function says whether it is on: (document, field).
_FIELDS = {
    "screen_time_remaining": ("timer", "enabled"),
    "extended_screen_time": ("timer", "enabled"),
    "week_played": ("week", "budget_min"),
    "week_left": ("week", "budget_min"),
    "next_break": ("breaks", "interval_min"),
}


def _known(key: str, state: dict[str, Any]) -> bool:
    """Whether the state says, for `key`'s function, if it is on or off."""
    section, field = _FIELDS[key]
    doc = state.get(section)
    return isinstance(doc, dict) and field in doc


def empty_reason(key: str, state: dict[str, Any] | None) -> str | None:
    """Why `key` has no value in `state`, None when that is not known."""
    rule = REASONS.get(key) or DISPLAY_ONLY.get(key)
    return rule(state) if rule and isinstance(state, dict) else None


# The clocks' sensors: the `clock` block's drift and the agent's error code
# (its Result, "0x..."), for the network clock and the user clock.
_CLOCKS = {
    "clock_network_drift": ("network_drift_s", "network_error"),
    "clock_user_drift": ("user_drift_s", "user_error"),
}


def clock_error(key: str, system: dict[str, Any] | None) -> str | None:
    """The agent's error code for the clock `key`, None when it read it, did
    not say, or an older agent does not publish it."""
    clock = system.get("clock") if isinstance(system, dict) else None
    if key not in _CLOCKS or not isinstance(clock, dict):
        return None
    code = clock.get(_CLOCKS[key][1])
    return code if isinstance(code, str) and code else None


def clock_reason(key: str, system: dict[str, Any] | None) -> str | None:
    """Why a clock's offset has no value, from the system document: no `clock`
    block is the agent's check off (it publishes the block when it checks);
    a code with no offset is a clock that could not be read. Neither: not
    measured yet, or an agent that does not give the code, so still unknown."""
    if key not in _CLOCKS or not isinstance(system, dict):
        return None
    clock = system.get("clock")
    if not isinstance(clock, dict):
        return NOT_ACTIVATED if "versions" in system else None
    return FAILED if clock_error(key, system) else None
