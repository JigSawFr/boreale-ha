"""Why a sensor has no value, when the console's state says so.

A sensor with a unit cannot show text, and `unknown` says nothing: a play
time left with no limit set is not a value that is missing, it is a value
that does not apply. For those sensors the state tells the reason, and the
sensor shows it as a state of its own (an enum sensor, translated) for as
long as it lasts, then goes back to its number.

The reason is read from the state alone: the same rules tell, later on,
which functions the console has off.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from .const import NOT_ACTIVATED, NOT_APPLICABLE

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
    return NOT_ACTIVATED if not breaks["interval_min"] else None


# The sensors that can say why they are empty, by key.
REASONS: dict[str, Reason] = {
    "screen_time_remaining": _timer,
    "extended_screen_time": _timer,
    "week_played": _week,
    "week_left": _week,
    "next_break": _breaks,
}


def empty_reason(key: str, state: dict[str, Any] | None) -> str | None:
    """Why `key` has no value in `state`, None when that is not known."""
    rule = REASONS.get(key)
    return rule(state) if rule and isinstance(state, dict) else None
