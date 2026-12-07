# Contributing to PlayGuard for Home Assistant

## No code needed

A bug report with the console's diagnostics, a feature request, a fix in the French or
English text: all welcome. [Getting help](.github/SUPPORT.md) says where each one goes,
and what belongs to [PlayGuard](https://github.com/boreale-labs/PlayGuard) itself (what the
console does with an order, its *Remote access* settings, its own Home Assistant device).

## Set-up

Python 3.14, as Home Assistant 2026.10:

```sh
python3.14 -m venv .venv && . .venv/bin/activate
pip install -r requirements_test.txt    # Home Assistant 2026.10.1 and its test harness
pip install ruff==0.17.0
```

To try it in a real Home Assistant, the quickest way is the development environment below
(one command, Docker). Or copy (or link) `custom_components/boreale` into the
`custom_components` folder of a test configuration, with an MQTT broker and a console
running PlayGuard with *Remote access* on, or the made-up agent after it.

### Try it in one command

```sh
scripts/dev.sh up
```

starts, with Docker, a throw-away Home Assistant (<http://localhost:8123>) with this
integration mounted from the working tree, a Mosquitto that enforces the ACL of
[`docs/broker-security.md`](docs/broker-security.md) (users `homeassistant`, `playguard`,
`lantern-bridge`, password `dev`, port 1883 on `127.0.0.1` only), and two made-up agents
(`tools/fake_agent.py`): a console with PlayGuard and PlayShelf, and a Lantern bridge.
Once, in Home Assistant: create the user, add the *MQTT* integration (broker `mosquitto`,
port 1883, user `homeassistant`, password `dev`), then *Boréale* (*Console*, id `a1b2c3d4`,
then *Bridge*). The entities appear; blueprints are mounted too.

| Command | |
|---|---|
| `scripts/dev.sh logs [service]` | follow the logs (Home Assistant by default; `console`, `bridge`, `mosquitto`) |
| `scripts/dev.sh agent [console\|bridge]` | type the agent's commands (`bump`, `crash`, `return`, `leave`, `online`, `reject`, `quit`; detach with Ctrl-P Ctrl-Q) |
| `scripts/dev.sh restart` | restart Home Assistant after a change in `custom_components/` |
| `scripts/dev.sh down` / `reset` | stop / stop and forget the configuration |

`dev/mosquitto/acl` is the page's ACL; `tests/test_dev_environment.py` checks that every
rule is in the page, so change both together.

### Try it without a console

`tools/fake_agent.py` is an agent that speaks MQTT like the console's (PlayGuard,
PlayShelf) or like a Lantern bridge, with the examples of
[`tests/fixtures/`](tests/fixtures/) (made-up games and names), a last will and
retained documents. Add the integration to a Home Assistant with an MQTT broker, then:

```sh
pip install paho-mqtt        # already there with the test requirements
python3 tools/fake_agent.py --host <broker> [--username … --password …] --scenario both
```

`--scenario` is `playguard`, `playshelf`, `both` (a console with the two, the default) or
`bridge`. Add the integration in Home Assistant (*Console*, its id is `a1b2c3d4`; *Bridge*
for the bridge) and its entities appear. While it runs, type `bump` (the figures move),
`crash` then `return` (the last will, then the agent back), `leave` (a clean goodbye),
`online` (publishes everything again), `reject` (the next order is refused) or `quit`;
Home Assistant's orders are logged as they arrive. The broker scenarios of `tests/broker/`
publish the same documents, so what you see is what they check.

`tests/broker/test_real_agent.py` plays the PlayGuard and PlayShelf scenarios with the
console's **real** agent instead, and checks that the examples above are what it publishes
(the Lantern bridge stays made-up). The agent is boreale-link's `agent/host` (the console's
code built for Linux, with boreale-kit beside it at the commit of `agent/KIT_REF`): build it
with `make -C agent/host` there and run
`BOREALE_AGENT_BIN=…/agent/host/out/boreale-link-host python -m pytest tests/broker/test_real_agent.py`.
CI does it in the `real-agent` job; without the variable the tests are skipped.

## Tests and CI

`tests/broker/` runs scenarios against a real Mosquitto (`apt install mosquitto`; they
are skipped without it): a simulated agent with a last will, retained documents, broker
restarts, orders, PlayShelf and the Lantern bridge, with Home Assistant's own MQTT client.

```sh
ruff check custom_components tests scripts
ruff format --check custom_components tests scripts
python -m pytest --cov=custom_components.boreale --cov-branch --cov-report=term --cov-report=json
python scripts/coverage_per_module.py coverage.json   # more than 95% of every module
python scripts/package.py                             # dist/boreale.zip, as a release builds it
```

`validate.yml` runs the same on every pull request, plus Home Assistant's hassfest and
the HACS action (the checks of the catalog the Marketplace reads), and `codeql.yml` the static analysis. A new code path comes with its test:
the coverage gate is per module, not the total.

`tests/test_snapshots.py` keeps the whole shape of the entities (names, device classes,
categories, icons, units, disabled by default, attributes) and of the diagnostics in
`tests/__snapshots__/`. When a change of those is on purpose, run
`python -m pytest tests/test_snapshots.py --snapshot-update` and read the diff in the pull request.

The website, [ha.boreale.dev](https://ha.boreale.dev/?utm_source=github&utm_medium=docs) (`site/`), is built on
`library/boreale-site`, a submodule that Boréale's sites share (`git submodule update
--init` after a clone):

```sh
python3 tools/build_site.py build && python3 tools/check_site.py build
```

`site.yml` runs them on every pull request, with every page on phones, a tablet and a
desktop and axe's accessibility checks ([`site/README.md`](site/README.md)).

- **The quality scale.** [`quality_scale.yaml`](custom_components/boreale/quality_scale.yaml)
  says where the integration stands on Home Assistant's
  [Integration Quality Scale](https://contributors.home-assistant.io/core/quality-scale/rules/)
  (Platinum): each rule *done*, or *exempt* with the reason. hassfest skips that file for a
  custom integration, so `tests/test_quality_scale.py` checks it. A change that breaks a
  rule (an untranslated error, an entity without a category it needs, a module under 95%)
  is fixed, not marked *todo*.
- **The entities follow PlayGuard's table.** `custom_components/boreale/entities.py`,
  with the names in `translations/` and the icons in `icons.json`, mirrors PlayGuard's
  entity table (`source/sync/sync_entities.c`). PlayGuard's host tests export it as
  `build/host-tests/sync/entities.json` (`make test`); copy that file to
  `tests/fixtures/entities.json` when it changes: `tests/test_parity.py` fails until the
  integration follows. `tests/fixtures/state.json` and `activity.json` are PlayGuard's own
  examples, from the same folder. A change the console must make first goes to PlayGuard
  (label `playguard` here).
- **Translations.** `translations/en.json` is the source (there is no `strings.json`), and
  `translations/fr.json` follows it in the same pull request: entity names, options,
  errors, repairs, actions. The other languages (those of PlayGuard's catalogs that Home
  Assistant has: de, es, es-419, it, ja, ko, nl, pt, pt-BR, ru, zh-Hans, zh-Hant) follow
  too, their console labels as PlayGuard's catalogs word them; `tests/test_translations.py`
  checks that each has every key, no other, and the same placeholders.
- **Icons** live in `icons.json`, never in the Python.

## Code layout

| Path | Content |
|---|---|
| `custom_components/boreale/__init__.py` | Set-up and unload of a console's entry, the actions registered once |
| `coordinator.py` | The console's push coordinator: MQTT subscriptions, its documents, orders, the take-over of the console's own discovery, repair issues |
| `entities.py`, `const.py` | The entity table, mirrored from PlayGuard's; the topics, schema and option names |
| `entity.py` and one module per platform | The entities (`binary_sensor`, `button`, `calendar`, `event`, `image`, `lock`, `number`, `select`, `sensor`, `switch`, `time`, `update`) |
| `play.py` | Today's and the week's play time, per game and per account, as the sensors, `get_play_time` and Assist read them |
| `trigger.py`, `condition.py`, `automation.py`, `triggers.yaml`, `conditions.yaml` | The console's own triggers and conditions in the automation editor |
| `intent.py`, `llm.py` | The intents for Assist, and the same as tools of Home Assistant's LLM API |
| `logbook.py` | The console's events (`playguard_event`) in the logbook |
| `config_flow.py` | MQTT discovery, adding by hand, options, reconfigure |
| `services.py`, `services.yaml` | The actions (`get_play_time` with a response) |
| `statistics.py` | Finished days into the recorder's long-term statistics |
| `repairs.py`, `diagnostics.py` | The fixable repair, the redacted diagnostics |
| `brand/` | The integration's icon (from Boréale's brand kit) and logos (rendered from `branding/` by `scripts/render_branding.mjs`), for Home Assistant 2026.3+ |
| `blueprints/automation/boreale/` | The blueprints the docs offer to import (`tests/test_blueprints.py` sets each one up) |
| `tests/` | One test module per part, PlayGuard's fixtures, the parity, translation and quality-scale checks |
| `tools/` | The site's build and check (`build_site.py`, `check_site.py`), and `fake_agent.py`, the made-up console and bridge agent (shared with `tests/broker/`) |
| `scripts/` | The per-module coverage gate, the release zip, the pre-release's version (`prerelease.py`), the Home Assistant logos (`render_branding.mjs`) |
| `branding/` | The icon (a house around the aurora's night and a console) and the mark, from Boréale's brand kit (`branding/ha/` in boreale-labs/boreale, with the README's banner and icon, the social preview and the site's icons, copied by its `tools/sync_branding.py`: change them there); the logos, this repository's own, which `node scripts/render_branding.mjs` (Node and Playwright) renders to `brand/` |
| `.github/readme/` | The README's images: the banner, the social preview (uploaded by hand in *Settings › General*), the screenshots (a demo console in a real Home Assistant) |

## Formats

What crosses a version boundary carries a version. A document of a newer `schema` is not
read (the last one known stays, a repair says so), one without `schema` is schema 1, and
a field the integration does not know is skipped; `tests/test_init.py`,
`test_published.py` and `test_statistics.py` cover each case.

| Format | Version | Writer → reader |
|---|---|---|
| MQTT `state`, `system`, `games`, `activity`, `activity/<date>`, `names`, `week`, `event` | `schema`, `SCHEMA` 1 in `const.py` | PlayGuard → `coordinator.py` (`_readable`), then the entities and `statistics.py` |
| MQTT `integration` | `schema`, `SCHEMA` 1 | `coordinator.py` → PlayGuard |
| The config entry | `VERSION` 1, `MINOR_VERSION` 3 (`config_flow.py`) | migrated by `async_migrate_entry` (`__init__.py`) |

## Pull requests and releases

Releases are automated with [release-please](https://github.com/googleapis/release-please),
which reads [conventional commits](https://www.conventionalcommits.org/), as PlayGuard's:

- Give each pull request a conventional title with a scope, the part of the integration it
  changes (`feat(config-flow): …`, `fix(statistics): …`, `docs(readme): …`,
  `feat(entities)!: …` for a breaking change); CI checks it (`pr-title.yml`).
  release-please sorts each section of the changelog by scope, so a title without one
  lands apart from the rest. Scopes in use: `integration`, `config-flow`, `coordinator`,
  `entities`, `sensors`, `events`, `accounts`, `week`, `availability`, `device`,
  `calendar`, `blueprints`, `native`, `services`, `statistics`, `repairs`,
  `diagnostics`, `translations`, `brand`, `readme`, `release`, `repo`, `deps`.
- **Squash-merge** pull requests, so each one lands as a single commit carrying that title.
- release-please keeps a `chore(main): release X.Y.Z` PR open
  ([`CHANGELOG.md`](CHANGELOG.md), `version` in `manifest.json`); merging it tags
  `vX.Y.Z` and publishes the release. `release-please.yml` then attaches **`boreale.zip`**
  (what the Marketplace installs, `hacs.json`'s `zip_release`), `SHA256SUMS.txt` and a
  [build provenance attestation](https://docs.github.com/actions/security-for-github-actions/using-artifact-attestations):
  `gh attestation verify boreale.zip -R boreale-labs/boreale-ha` checks that a download was
  built by this repository's CI. `scripts/package.py` gives the zip fixed dates (the tag's
  commit), order and modes, so the same tag gives the same bytes, and refuses a tag that is
  not `manifest.json`'s version.
- **Pre-releases**: each update of the release PR is also published, by `release-please.yml`'s
  `prerelease` job, as a GitHub pre-release `vX.Y.Z-dev.N` of the PR's head: the next
  version, `manifest.json` stamped with it (`scripts/prerelease.py stamp`), the PR's
  changelog section as its notes, the same zip, checksum and attestation. The Marketplace offers it to
  whoever turns the repository's *Pre-release* switch on. A head already published is not
  published again; the 5 newest of a version are kept, and all of them are deleted once
  `vX.Y.Z` is released. Nothing to merge for a pre-release: merging the release PR stays the
  only way to a release.
- release-please runs with a token of the *PlayGuard Release* GitHub App when the
  repository has it (variable `RELEASE_APP_CLIENT_ID`, secret `RELEASE_APP_PRIVATE_KEY`;
  permissions Contents, Pull requests and Issues: write): its pushes to the release PR run
  the checks. Without it, `GITHUB_TOKEN`: releases still work, the release PR just gets no
  CI run.
- Dependabot moves the pinned actions and the test harness (`requirements_test.txt`, one
  per Home Assistant release) with `ci(deps)` titles. The minimum Home Assistant
  (`hacs.json`, the docs) moves by hand, when the integration needs it.

When a change is visible to users, update the docs and the site too: the README
stays short (features, install, links), the detail lives in [`docs/`](docs/)
and [`docs/fr/`](docs/fr/) (both languages), and in `site/`. Examples and
blueprints are in `docs/examples.md` and `docs/fr/examples.md`
(`tests/test_blueprints.py` reads them).
