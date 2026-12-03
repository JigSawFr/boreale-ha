"""The console as a read-only media player: the game being played."""

from __future__ import annotations

import hashlib

from homeassistant.components.media_player import MediaPlayerState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import async_fire_mqtt_message

from custom_components.boreale.const import DOMAIN

from .conftest import BASE, CONSOLE_ID, publish

JPEG = b"\xff\xd8\xff\xe0 an icon"
PLAYED = "0100000000010000"  # the fixture's game being played


def _player(hass: HomeAssistant):
    entity_id = er.async_get(hass).async_get_entity_id("media_player", DOMAIN, f"{CONSOLE_ID}_console")
    assert entity_id
    return entity_id, hass.data["entity_components"]["media_player"].get_entity(entity_id)


async def test_game_playing_idle_and_off(hass: HomeAssistant, setup, state) -> None:
    entity_id, entity = _player(hass)
    async_fire_mqtt_message(hass, f"{BASE}/icon/{PLAYED.lower()}", JPEG, retain=True)
    await hass.async_block_till_done()

    # The fixture's game is being played: its title, id and icon; nothing to control.
    shown = hass.states.get(entity_id)
    assert shown.state == MediaPlayerState.PLAYING
    assert shown.attributes["media_title"] == entity.media_title
    assert shown.attributes["media_content_type"] == "game"
    assert shown.attributes["media_content_id"] == PLAYED
    assert shown.attributes["supported_features"] == 0
    assert entity.media_image_hash == hashlib.sha256(JPEG).hexdigest()[:16]
    assert await entity.async_get_media_image() == (JPEG, "image/jpeg")

    # A homebrew in front is not a game: idle, no title, no picture.
    state["activity_today"]["now_playing"] = {"app_id": "050537E2542E2000", "kind": "homebrew", "since": 1}
    publish(hass, "state", state)
    await hass.async_block_till_done()
    shown = hass.states.get(entity_id)
    assert shown.state == MediaPlayerState.IDLE
    assert "media_title" not in shown.attributes and "entity_picture" not in shown.attributes
    assert await entity.async_get_media_image() == (None, None)

    # Nothing in front at all: idle.
    state["activity_today"]["now_playing"] = None
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == MediaPlayerState.IDLE

    # A game without its icon yet: playing, with no picture.
    state["activity_today"]["now_playing"] = {"app_id": "01000A10041EA000", "since": 2}
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == MediaPlayerState.PLAYING
    assert entity.media_image_hash is None and await entity.async_get_media_image() == (None, None)

    # The console leaves the broker: off (still shown, so as to say so).
    publish(hass, "availability", "offline")
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == MediaPlayerState.OFF


async def test_player_not_published(hass: HomeAssistant, setup, state) -> None:
    state["link"]["publishes"]["activity"] = False
    publish(hass, "state", state)
    await hass.async_block_till_done()
    assert er.async_get(hass).async_get_entity_id("media_player", DOMAIN, f"{CONSOLE_ID}_console") is None
