"""Services: the same scalar orders as the entities, with the same bounds;
and the play time, as a response. Each one takes a target (devices, entities,
areas, floors, labels) and reaches every PlayGuard console it designates."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
import logging
from typing import cast

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv, service
from homeassistant.util.json import JsonValueType
import probatio

from . import play
from .const import DAYS, DOMAIN, WRITE_FREE, WRITE_TIMER
from .coordinator import PlayGuardConsole

ATTR_MINUTES = "minutes"
ATTR_DAY = "day"
ATTR_WEEK = "week"
ATTR_PROFILE = "profile"
ATTR_DAY_OF_WEEK = "day_of_week"
ATTR_MAX_PLAY_TIME = "max_play_time"
ATTR_BEDTIME_START = "bedtime_start"
ATTR_BEDTIME_END = "bedtime_end"
ATTR_PERIOD = "period"

_LOGGER = logging.getLogger(__name__)

# The target keys Home Assistant puts in the call's data (`device_id`,
# `entity_id`, `area_id`, `floor_id`, `label_id`). A call written with the old
# `device_id` field alone is the same call, so it keeps working.
_TARGET = dict(cv.TARGET_SERVICE_FIELDS)

_LIMIT = probatio.All(probatio.Coerce(int), probatio.Range(min=0, max=1440))

SET_LIMITS_SCHEMA = probatio.All(
    probatio.Schema(
        {
            **_TARGET,
            probatio.Optional(ATTR_MINUTES): _LIMIT,
            probatio.Optional(ATTR_DAY, default="all"): probatio.In(("all", "today", *DAYS)),
            probatio.Optional(ATTR_WEEK): probatio.All(cv.ensure_list, [_LIMIT], probatio.Length(min=7, max=7)),
        }
    ),
    cv.has_at_least_one_key(ATTR_MINUTES, ATTR_WEEK),
)
# Same field names as Home Assistant's own Nintendo parental controls action,
# so an automation written for one runs on the other with the device changed.
DAY_OF_WEEK = {
    day: DAYS[i] for i, day in enumerate(("sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"))
}
DAILY_RESTRICTIONS_SCHEMA = probatio.Schema(
    {
        **_TARGET,
        probatio.Required(ATTR_DAY_OF_WEEK): probatio.In(tuple(DAY_OF_WEEK)),
        probatio.Optional(ATTR_MAX_PLAY_TIME): _LIMIT,
        probatio.Optional(ATTR_BEDTIME_START): cv.time,
        probatio.Optional(ATTR_BEDTIME_END): cv.time,
    }
)
BONUS_SCHEMA = probatio.Schema(
    {
        **_TARGET,
        probatio.Required(ATTR_MINUTES): probatio.All(probatio.Coerce(int), probatio.Range(min=5, max=180)),
    }
)
PROFILE_SCHEMA = probatio.Schema(
    {
        **_TARGET,
        probatio.Required(ATTR_PROFILE): probatio.All(cv.string, probatio.Length(min=1, max=32)),
    }
)
DEVICE_SCHEMA = probatio.Schema({**_TARGET})
PLAY_TIME_SCHEMA = probatio.Schema(
    {
        **_TARGET,
        probatio.Optional(ATTR_PERIOD, default="today"): probatio.In(("today", "week")),
    }
)

# Service -> (order, write class) for the ones that take no value.
PRESS = {
    "stop_today": ("stop_today", WRITE_TIMER),
    "lock_now": ("lock_now", WRITE_FREE),
    "sync_now": ("sync_now", WRITE_FREE),
    "request_report": ("export_report", WRITE_FREE),
}


async def _consoles(hass: HomeAssistant, call: ServiceCall) -> list[PlayGuardConsole]:
    """The loaded PlayGuard consoles the call's target designates, whether it
    names their devices, their entities, or an area, a floor or a label that
    holds them; what belongs to another integration, or to a Lantern bridge, is
    left out. A target that designates no console is refused, saying so."""
    consoles: list[PlayGuardConsole] = []
    for entry_id in sorted(await service.async_extract_config_entry_ids(call)):
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry is None or entry.domain != DOMAIN or entry.state is not ConfigEntryState.LOADED:
            continue
        if isinstance(entry.runtime_data, PlayGuardConsole):
            consoles.append(entry.runtime_data)
    if not consoles:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_console_targeted")
    _LOGGER.debug("%s reaches %d console(s): %s", call.service, len(consoles), [c.name for c in consoles])
    return consoles


async def _each(consoles: list[PlayGuardConsole], act: Callable[[PlayGuardConsole], Awaitable[None]]) -> None:
    """Runs the action on each console: one that refuses does not keep the
    others from being reached, and the first refusal is raised at the end."""
    first: HomeAssistantError | None = None
    for console in consoles:
        try:
            await act(console)
        except HomeAssistantError as err:
            _LOGGER.warning("%s: %s", console.name, err)
            first = first or err
    if first is not None:
        raise first


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Registers the services."""

    async def set_limits(call: ServiceCall) -> None:
        consoles = await _consoles(hass, call)
        if ATTR_WEEK in call.data:
            value = ",".join(str(m) for m in call.data[ATTR_WEEK])
            await _each(consoles, lambda console: console.async_order("limits_week", WRITE_TIMER, value))
            return
        day, minutes = call.data[ATTR_DAY], str(call.data[ATTR_MINUTES])
        key = {"all": "limit_uniform", "today": "max_screentime_today"}.get(day, f"limit_{day}")
        await _each(consoles, lambda console: console.async_order(key, WRITE_TIMER, minutes))

    async def update_daily_restrictions(call: ServiceCall) -> None:
        # Unlike the native action, an omitted field is left as it is, and the
        # bedtime is the console's one, for every day (it has no per-day bedtime).
        consoles = await _consoles(hass, call)
        start, end = call.data.get(ATTR_BEDTIME_START), call.data.get(ATTR_BEDTIME_END)
        if (start is None) != (end is None):
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="bedtime_both")

        async def apply(console: PlayGuardConsole) -> None:
            if ATTR_MAX_PLAY_TIME in call.data:
                day = DAY_OF_WEEK[call.data[ATTR_DAY_OF_WEEK]]
                await console.async_order(f"limit_{day}", WRITE_TIMER, str(call.data[ATTR_MAX_PLAY_TIME]))
            if start is not None and end is not None:
                await console.async_order("bedtime_alarm", WRITE_TIMER, start.strftime("%H:%M"))
                await console.async_order("bedtime_end_time", WRITE_TIMER, end.strftime("%H:%M"))
                await console.async_order("bedtime_enabled", WRITE_TIMER, "ON")

        await _each(consoles, apply)

    async def add_bonus_time(call: ServiceCall) -> None:
        minutes = str(call.data[ATTR_MINUTES])
        await _each(
            await _consoles(hass, call), lambda console: console.async_order("add_bonus_time", WRITE_TIMER, minutes)
        )

    async def apply_profile(call: ServiceCall) -> None:
        consoles = await _consoles(hass, call)
        profile = call.data[ATTR_PROFILE]
        # Every console is checked before any is changed: a profile one of them
        # does not know leaves them all as they were.
        for console in consoles:
            known = (console.state or {}).get("profiles")
            if isinstance(known, list) and profile not in known:
                raise ServiceValidationError(
                    translation_domain=DOMAIN,
                    translation_key="no_such_profile",
                    translation_placeholders={"profile": profile},
                )
        await _each(consoles, lambda console: console.async_order("profile", WRITE_TIMER, profile))

    async def press(call: ServiceCall) -> None:
        key, write = PRESS[call.service]
        await _each(await _consoles(hass, call), lambda console: console.async_order(key, write, "PRESS"))

    async def get_play_time(call: ServiceCall) -> ServiceResponse:
        consoles = await _consoles(hass, call)
        week = call.data[ATTR_PERIOD] == "week"
        answers: list[JsonValueType] = [
            {"console": c.name, **(play.week(c) if week else play.today(c))} for c in consoles
        ]
        # One console: its answer as it always was; several: one answer each.
        if len(answers) == 1:
            return cast("ServiceResponse", answers[0])
        return {"consoles": answers}

    hass.services.async_register(DOMAIN, "set_limits", set_limits, schema=SET_LIMITS_SCHEMA)
    hass.services.async_register(
        DOMAIN, "update_daily_restrictions", update_daily_restrictions, schema=DAILY_RESTRICTIONS_SCHEMA
    )
    hass.services.async_register(DOMAIN, "add_bonus_time", add_bonus_time, schema=BONUS_SCHEMA)
    hass.services.async_register(DOMAIN, "apply_profile", apply_profile, schema=PROFILE_SCHEMA)
    hass.services.async_register(
        DOMAIN, "get_play_time", get_play_time, schema=PLAY_TIME_SCHEMA, supports_response=SupportsResponse.ONLY
    )
    for name in PRESS:
        hass.services.async_register(DOMAIN, name, press, schema=DEVICE_SCHEMA)
