"""The console as a read-only media player: the game being played, with its
title and its icon. Nothing here is a control: the console is not stopped from
Home Assistant, so the player has no feature, and the *Current app* sensor and
the icon image stay for the rest."""

from __future__ import annotations

import hashlib
from typing import Any

from homeassistant.components.media_player import MediaPlayerEntity
from homeassistant.components.media_player.const import MediaPlayerState, MediaType
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PlayGuardConfigEntry
from .coordinator import PlayGuardConsole
from .entities import EntityDef, for_platform
from .entity import PlayGuardEntity
from .sensor import current_app

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: PlayGuardConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    console = entry.runtime_data
    async_add_entities(ConsolePlayer(console, d) for d in for_platform(Platform.MEDIA_PLAYER, console.unpublished))


class ConsolePlayer(PlayGuardEntity, MediaPlayerEntity):
    """`playing` while a game runs (its name, `app_id` and icon), `idle` while
    something else is in front or nothing is, `off` while the console is off
    the broker."""

    _attr_media_content_type = MediaType.GAME
    _attr_media_image_remotely_accessible = False

    def __init__(self, console: PlayGuardConsole, definition: EntityDef) -> None:
        PlayGuardEntity.__init__(self, console, definition)

    def _game(self) -> dict[str, Any] | None:
        app = current_app(self.console.state, self.console.game_name)
        return app if app and app["type"] == "game" else None

    def _icon(self) -> bytes | None:
        game = self._game()
        return self.console.icons.get(game["app_id"].upper()) if game else None

    @property
    def available(self) -> bool:
        """Known as soon as the state is: `off` is its answer while the console is gone."""
        return self.console.state is not None

    @property
    def state(self) -> MediaPlayerState:
        if self.console.online is False:
            return MediaPlayerState.OFF
        return MediaPlayerState.PLAYING if self._game() else MediaPlayerState.IDLE

    @property
    def media_title(self) -> str | None:
        game = self._game()
        return game["name"] if game else None

    @property
    def media_content_id(self) -> str | None:
        game = self._game()
        return game["app_id"] if game else None

    @property
    def media_image_hash(self) -> str | None:
        icon = self._icon()
        return hashlib.sha256(icon).hexdigest()[:16] if icon else None

    async def async_get_media_image(self) -> tuple[bytes | None, str | None]:
        icon = self._icon()
        return (icon, "image/jpeg") if icon else (None, None)
