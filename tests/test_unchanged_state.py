"""A state that says nothing new (same document, only its time moved) does
not re-evaluate every entity: only those that follow the clock."""

from __future__ import annotations

import copy
from unittest.mock import patch

from homeassistant.core import HomeAssistant

from custom_components.boreale.calendar import PlayRules, PlaySessions
from custom_components.boreale.entity import PlayGuardEntity
from custom_components.boreale.sensor import LastSeenSensor, PlayEndsSensor
from custom_components.boreale.update import PlayGuardUpdate

from .conftest import publish

CLOCK_FOLLOWERS = {c.__name__ for c in (LastSeenSensor, PlayEndsSensor, PlayRules, PlaySessions, PlayGuardUpdate)}


class _Writes:
    """Counts the state writes of the console's entities, by class."""

    def __init__(self) -> None:
        self.by_class: dict[str, int] = {}

    def __enter__(self):
        real = PlayGuardEntity.async_write_ha_state
        counts = self.by_class

        def counting(entity) -> None:
            counts[type(entity).__name__] = counts.get(type(entity).__name__, 0) + 1
            real(entity)

        self._patch = patch.object(PlayGuardEntity, "async_write_ha_state", counting)
        self._patch.start()
        return self

    def __exit__(self, *exc) -> None:
        self._patch.stop()

    @property
    def total(self) -> int:
        return sum(self.by_class.values())


async def test_only_the_time_moved(hass: HomeAssistant, setup, state) -> None:
    """The same state with a newer `ts`: only the clock followers write."""
    later = copy.deepcopy(state)
    later["ts"] += 60
    with _Writes() as writes:
        publish(hass, "state", later)
        await hass.async_block_till_done()
    assert writes.total > 0
    assert set(writes.by_class) <= CLOCK_FOLLOWERS


async def test_identical_state_still_moves_last_seen(hass: HomeAssistant, setup, state) -> None:
    """The very same document, said again: the console spoke, so `last_seen` moves."""
    with _Writes() as writes:
        publish(hass, "state", state)
        await hass.async_block_till_done()
    assert LastSeenSensor.__name__ in writes.by_class
    assert set(writes.by_class) <= CLOCK_FOLLOWERS


async def test_a_real_change_writes_everything(hass: HomeAssistant, setup, state) -> None:
    changed = copy.deepcopy(state)
    changed["ts"] += 60
    changed["timer"]["limit_today_min"] = 45
    with _Writes() as writes:
        publish(hass, "state", changed)
        await hass.async_block_till_done()
    assert len(writes.by_class) > 2
    assert writes.total > 20
