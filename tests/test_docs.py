"""The repairs' documentation links: each repair leads to its section of ha.boreale.dev's repairs page."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import re
import sys

from homeassistant.core import HomeAssistant
import pytest

from custom_components.boreale.docs import learn_more, site_folder

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "custom_components" / "boreale"


@pytest.mark.parametrize(
    ("language", "folder"),
    [
        ("en", ""),
        ("en-GB", ""),
        ("fr", "fr/"),
        ("fr-CA", "fr-ca/"),
        ("pt-BR", "pt-br/"),
        ("pt_BR", "pt-br/"),
        ("zh-Hans", "zh-hans/"),
        ("zh-CN", "zh-hans/"),
        ("zh-TW", "zh-hant/"),
        ("es-MX", "es/"),
        ("es-419", "es-419/"),
        ("sv", ""),
    ],
)
def test_site_folder(language: str, folder: str) -> None:
    assert site_folder(language) == folder


async def test_learn_more_follows_home_assistants_language(hass: HomeAssistant) -> None:
    assert learn_more(hass, "bridge_gone") == "https://ha.boreale.dev/repairs/#bridge_gone"
    hass.config.language = "de"
    assert learn_more(hass, "bridge_gone") == "https://ha.boreale.dev/de/repairs/#bridge_gone"


def test_every_repair_is_documented() -> None:
    """Each translated repair has a learn_more_url, and the page has its section."""
    code = "".join(p.read_text(encoding="utf-8") for p in COMPONENT.glob("*.py"))
    created = len(re.findall(r"async_create_issue\(", code))
    assert created == len(re.findall(r"learn_more_url=learn_more\(", code))

    issues = json.loads((COMPONENT / "translations" / "en.json").read_text(encoding="utf-8"))["issues"]
    spec = importlib.util.spec_from_file_location("build_site", ROOT / "tools" / "build_site.py")
    assert spec and spec.loader
    if not (ROOT / "library" / "boreale-site" / "boreale_site").is_dir():
        pytest.skip("the boreale-site submodule is not checked out")
    sys.path.insert(0, str(ROOT / "library" / "boreale-site"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for language in ("en-US", "fr", "fr-CA", "zh-Hant"):
        page = module.repairs(language)
        for key in issues:
            assert f'id="{"taken_over" if key == "taken_over_installed" else key}"' in page, (language, key)
    anchors = set(re.findall(r'learn_more\([\w.]+, "(\w+)"\)', code))
    assert anchors <= {"taken_over" if k == "taken_over_installed" else k for k in issues}
