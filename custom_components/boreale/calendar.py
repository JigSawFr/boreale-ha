"""A calendar of play sessions: when each game was played, from the
recorder's history of *Now playing* while the console was online."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, tzinfo
from typing import Any

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN, Platform
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.translation import async_get_cached_translations
from homeassistant.util import dt as dt_util

from . import PlayGuardConfigEntry
from .const import DOMAIN
from .entities import for_platform
from .entity import PlayGuardEntity

PARALLEL_UPDATES = 0

# What *Now playing* reads when no game is played, or nothing is known.
NOT_PLAYING = frozenset({STATE_UNKNOWN, STATE_UNAVAILABLE, "", "None"})
# How far ahead the session going on ends, until the next state says more.
ONGOING = timedelta(minutes=5)
# The keys of the state's `timer.limits`, by weekday (Monday is 0).
WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
# A limit of a whole day is no limit.
NO_LIMIT = 1440


async def async_setup_entry(
    hass: HomeAssistant, entry: PlayGuardConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    console = entry.runtime_data
    async_add_entities(
        (PlayRules if d.key == "play_rules" else PlaySessions)(console, d)
        for d in for_platform(Platform.CALENDAR, console.unpublished)
    )


def sessions(
    history: dict[str, list[State]], playing_id: str, online_id: str | None, until: datetime
) -> list[CalendarEvent]:
    """The sessions in a history: a game shown in *Now playing* while
    *Online* is on (asleep, the console plays nothing: the play log stops
    too), one event per stretch, the last one up to `until` if not over."""
    changes = sorted(
        ((s.last_changed, entity_id, s.state) for entity_id in (playing_id, online_id) if entity_id
         for s in history.get(entity_id, [])),
        key=lambda change: change[0],
    )  # fmt: skip
    game: str | None = None
    online = online_id is None or not history.get(online_id)  # no history of it: taken as online
    out: list[CalendarEvent] = []
    open_at: tuple[datetime, str] | None = None
    for when, entity_id, state in [*changes, (until, None, None)]:
        if entity_id == playing_id:
            game = None if state in NOT_PLAYING else state
        elif entity_id == online_id:
            online = state == "on"
        now = game if online else None
        if open_at and (entity_id is None or open_at[1] != now):
            if when > open_at[0]:
                out.append(CalendarEvent(start=open_at[0], end=when, summary=open_at[1]))
            open_at = None
        if now and entity_id and not open_at:
            open_at = (when, now)
    return out


class PlaySessions(PlayGuardEntity, CalendarEntity):
    """The console's play sessions, game by game."""

    follows_clock = True  # counted from the current time

    def _ids(self) -> tuple[str | None, str | None]:
        registry = er.async_get(self.hass)
        cid = self.console.console_id
        return (
            registry.async_get_entity_id("sensor", DOMAIN, f"{cid}_now_playing"),
            registry.async_get_entity_id("binary_sensor", DOMAIN, f"{cid}_online"),
        )

    @property
    def available(self) -> bool:
        return self.shown

    @property
    def event(self) -> CalendarEvent | None:
        """The session going on, from the console's state: the game played
        now, since when it got the focus."""
        playing = ((self.console.state or {}).get("activity_today") or {}).get("now_playing") or {}
        app_id = playing.get("app_id")
        if not app_id or self.console.online is False:
            return None
        now = dt_util.utcnow()
        since = playing.get("since")
        start = dt_util.utc_from_timestamp(since) if isinstance(since, int) and 0 < since < now.timestamp() else now
        name = playing.get("name") or self.console.game_name(app_id) or app_id
        # Not over: its end a little ahead, moved on by every state (the
        # console sends one each poll_s while awake), so that it reads on.
        return CalendarEvent(start=start, end=now + ONGOING, summary=name)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        playing_id, online_id = self._ids()
        if playing_id is None or "recorder" not in hass.config.components:
            return []
        from homeassistant.components.recorder import history  # noqa: PLC0415
        from homeassistant.helpers.recorder import get_instance  # noqa: PLC0415

        ids = [i for i in (playing_id, online_id) if i]
        found: dict[str, list[Any]] = await get_instance(hass).async_add_executor_job(
            lambda: history.get_significant_states(
                hass, start_date, end_date, ids, significant_changes_only=False, no_attributes=True
            )
        )
        until = min(end_date, dt_util.utcnow())
        return [
            e
            for e in sessions(found, playing_id, online_id, until)
            if e.end_datetime_local > start_date and e.start_datetime_local < end_date
        ]


def _time(value: Any) -> time | None:
    if not isinstance(value, str):
        return None
    try:
        return time.fromisoformat(value)
    except ValueError:
        return None


def rules(timer: dict[str, Any], first: date, last: date, tz: tzinfo, bedtime: str, limit: str) -> list[CalendarEvent]:
    """The rules of the days from `first` to `last`: each day's limit (a whole-day
    event, none when there is none) and the bedtime that starts that evening
    (up to the morning after, when it ends before it starts)."""
    out: list[CalendarEvent] = []
    nap: dict[str, Any] = timer["bedtime"] if isinstance(timer.get("bedtime"), dict) else {}
    start, end = _time(nap.get("start")), _time(nap.get("end"))
    limits: dict[str, Any] = timer["limits"] if isinstance(timer.get("limits"), dict) else {}
    day = first
    while day <= last:
        minutes = limits.get(WEEKDAYS[day.weekday()], timer.get("uniform_min"))
        if isinstance(minutes, int) and not isinstance(minutes, bool) and 0 <= minutes < NO_LIMIT:
            out.append(CalendarEvent(start=day, end=day + timedelta(days=1), summary=limit.format(minutes=minutes)))
        if nap.get("enabled") and start and end and start != end:
            stop_day = day + timedelta(days=1) if end <= start else day
            out.append(
                CalendarEvent(
                    start=datetime.combine(day, start, tz),
                    end=datetime.combine(stop_day, end, tz),
                    summary=bedtime,
                )
            )
        day += timedelta(days=1)
    return out


class PlayRules(PlayGuardEntity, CalendarEntity):
    """What the console allows, day by day: the limit of each day and the
    bedtime, from its state (the limits of the week and the bedtime hours)."""

    follows_clock = True  # counted from the current time

    @property
    def available(self) -> bool:
        return self.shown

    def _texts(self) -> tuple[str, str]:
        texts = async_get_cached_translations(self.hass, self.hass.config.language, "exceptions", DOMAIN)
        return (
            texts.get(f"component.{DOMAIN}.exceptions.calendar_bedtime.message", "Bedtime"),
            texts.get(f"component.{DOMAIN}.exceptions.calendar_limit.message", "Limit: {minutes} min"),
        )

    def _rules(self, first: date, last: date) -> list[CalendarEvent]:
        timer = (self.console.state or {}).get("timer")
        if not isinstance(timer, dict):
            return []
        return rules(timer, first, last, dt_util.get_default_time_zone(), *self._texts())

    @property
    def event(self) -> CalendarEvent | None:
        """The bedtime going on, else the next one; else today's limit."""
        now = dt_util.now()
        found = self._rules(now.date() - timedelta(days=1), now.date() + timedelta(days=1))
        bedtimes = sorted(
            (e for e in found if isinstance(e.start, datetime) and e.end_datetime_local > now),
            key=lambda e: e.start_datetime_local,
        )
        if bedtimes:
            return bedtimes[0]
        return next((e for e in found if e.start == now.date()), None)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        first, last = dt_util.as_local(start_date).date() - timedelta(days=1), dt_util.as_local(end_date).date()
        return [
            e
            for e in self._rules(first, last)
            if e.end_datetime_local > start_date and e.start_datetime_local < end_date
        ]
