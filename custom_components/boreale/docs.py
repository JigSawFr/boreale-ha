"""Where the documentation of a repair is: its section on ha.boreale.dev, in
the language Home Assistant is set to."""

from __future__ import annotations

from typing import Final

from homeassistant.core import HomeAssistant

SITE: Final = "https://ha.boreale.dev/"
# The site's languages (English is at the root), by their folder.
FOLDERS: Final = frozenset(
    {"de", "es", "es-419", "fr", "fr-ca", "it", "ja", "ko", "nl", "pt", "pt-br", "ru", "zh-hans", "zh-hant"}
)
# Home Assistant's names for the Chinese scripts, and for the regions it has no folder for.
ALIASES: Final = {"zh": "zh-hans", "zh-cn": "zh-hans", "zh-sg": "zh-hans", "zh-tw": "zh-hant", "zh-hk": "zh-hant"}


def site_folder(language: str) -> str:
    """The folder of the site's page in a language (``""`` for English, also for a language it has not)."""
    code = language.replace("_", "-").lower()
    code = ALIASES.get(code, code)
    if code in FOLDERS:
        return f"{code}/"
    base = code.split("-")[0]
    return f"{base}/" if base in FOLDERS else ""


def learn_more(hass: HomeAssistant, key: str) -> str:
    """The section of the repairs page that explains the repair of translation key ``key``."""
    return f"{SITE}{site_folder(hass.config.language)}repairs/#{key}"
