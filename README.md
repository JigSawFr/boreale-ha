<div align="center">

<img src="https://raw.githubusercontent.com/boreale-labs/boreale-ha/main/.github/readme/banner.png" alt="Boréale for Home Assistant" width="100%">

### Boréale for Home Assistant — Your Switch homebrews, at home

**Play&nbsp;time · Limits · Extra&nbsp;time · Bedtime · Statistics · Local&nbsp;MQTT**

[![validate](https://github.com/boreale-labs/boreale-ha/actions/workflows/validate.yml/badge.svg)](https://github.com/boreale-labs/boreale-ha/actions/workflows/validate.yml)
[![latest release](https://img.shields.io/github/v/release/boreale-labs/boreale-ha)](https://github.com/boreale-labs/boreale-ha/releases/latest)
[![status: early preview](https://img.shields.io/badge/status-early%20preview-orange.svg)](https://boreale.dev/?utm_source=github&utm_medium=readme)
[![Marketplace: custom](https://img.shields.io/badge/Marketplace-custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/#custom-repositories)
[![quality scale: platinum](https://img.shields.io/badge/quality%20scale-platinum-a8b5c5.svg)](https://github.com/boreale-labs/boreale-ha/blob/main/custom_components/boreale/quality_scale.yaml)
[![license: GPLv3](https://img.shields.io/badge/license-GPLv3-blue.svg)](https://github.com/boreale-labs/boreale-ha/blob/main/LICENSE)

**English** · [Français](https://github.com/boreale-labs/boreale-ha/blob/main/README.fr.md)

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=boreale-labs&repository=boreale-ha&category=integration)
[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=boreale)

[**Install**](#-install) ·
[**Try it**](#-try-it-first) ·
[**Documentation**](#-documentation) ·
[**Entities**](docs/entities.md) ·
[**ha.boreale.dev**](https://ha.boreale.dev/?utm_source=github&utm_medium=readme) ·
[**PlayGuard**](https://github.com/boreale-labs/PlayGuard)

<img src="https://raw.githubusercontent.com/boreale-labs/boreale-ha/main/.github/readme/dashboard.png" alt="A console's card on a dashboard: time left today, time played against the limit, the game being played, extra time in one tap, bedtime and the week" width="100%">

</div>

---

**Boréale for Home Assistant** is [Boréale](https://boreale.dev/?utm_source=github&utm_medium=readme)'s
integration for Home Assistant. It starts with [PlayGuard](https://github.com/boreale-labs/PlayGuard),
the Nintendo Switch homebrew that manages the console's parental controls
offline: play-time limits, bedtime, restrictions, extra time, the console
lock. PlayGuard publishes the console's state, play time and events on an MQTT
broker on your local network and takes orders from it (*Console › Remote
access*, and its optional agent that keeps the link up while PlayGuard is
closed). This integration turns each console into a Home Assistant device:
see the time left, change the limits, give extra time, lock the console, from
a dashboard or an automation.

> [!WARNING]
> **Early preview.** The integration works and is tested, but it follows
> PlayGuard's entities and is still taking shape: entity names, actions and
> options can change between versions (the changelog says when).

> [!NOTE]
> It needs a Nintendo Switch running Atmosphère with
> [PlayGuard](https://github.com/boreale-labs/PlayGuard), Home Assistant 2026.11 or
> newer and an MQTT broker. The Nintendo Switch 2 is not supported.

## ✨ Features

- 🔎 **Found by itself**: a console that publishes on the broker is offered for set-up. [Set-up](docs/getting-started.md)
- 🧩 **The console's entities**: play time, limits, bedtime, games, accounts, calendar, update. [Entities](docs/entities.md)
- 📊 **Long-term statistics**: each day, game and account, in a *Statistics graph* card. [Details](docs/features.md)
- ⏱️ **Extra time, lock, limits**: actions for scripts, voice and automations. [Actions](docs/actions-and-events.md)
- 💤 **Orders while the console sleeps**: kept on the broker, carried out on wake-up. [Details](docs/features.md)
- 🔔 **Events, triggers and conditions** of its own in the automation editor. [Events](docs/actions-and-events.md)
- 🗣️ **Assist and AI assistants**: today's play time and extra time, by voice or chat. [Assist](docs/actions-and-events.md)
- 🛠️ **Repairs and diagnostics** when you need to act. [Troubleshooting](docs/troubleshooting.md)
- 📘 **Blueprints** and a dashboard card, ready to import. [Examples](docs/examples.md)
- 🌍 **14 languages**, with the console's own labels. [Site](https://ha.boreale.dev/?utm_source=github&utm_medium=readme)
- 🌉 **A Lantern bridge** as a second kind of device. [Set-up](docs/getting-started.md)

<details>
<summary><b>📸 Screenshots</b></summary>
<br>

<p align="center">
  <img src="https://raw.githubusercontent.com/boreale-labs/boreale-ha/main/.github/readme/device.png" alt="The console's device page: its controls, sensors and activity" width="72%">
  <br><sub><b>The console's device</b></sub>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/boreale-labs/boreale-ha/main/.github/readme/discovered.png" alt="A console found on the broker, offered under Discovered" width="72%">
  <br><sub><b>Found on the broker</b></sub>
</p>

<sub>A demo console in Home Assistant 2026.10, dark theme. The card at the top is drawn, with fictional names, not captured.</sub>

</details>

## 🎮 Try it first

No console at hand? `scripts/dev.sh up` starts a Home Assistant, a broker and
simulated consoles (fictional games and names) in Docker, with the integration
mounted from your checkout. See [CONTRIBUTING.md](https://github.com/boreale-labs/boreale-ha/blob/main/CONTRIBUTING.md).

## 📦 Install

From Home Assistant's [Marketplace](https://www.home-assistant.io/integrations/marketplace/)
(Home Assistant 2026.11 or newer): open the repository with the first button
at the top of this page, *Install* **Boréale**, then follow the set-up. By hand,
pre-releases and the move from the old PlayGuard integration:
[Getting started](docs/getting-started.md).

## 📖 Documentation

- **[ha.boreale.dev](https://ha.boreale.dev/?utm_source=github&utm_medium=readme)**: the integration in 14 languages.
- [Getting started](docs/getting-started.md): devices, prerequisites, installation, set-up, options.
- [Features in detail](docs/features.md) · [Entities](docs/entities.md) · [Actions, events and automations](docs/actions-and-events.md).
- [Examples and blueprints](docs/examples.md) · [Limits, troubleshooting and removal](docs/troubleshooting.md).
- [Securing the broker](docs/broker-security.md).

## 🤝 Contributing

- A problem: [Getting help](https://github.com/boreale-labs/boreale-ha/blob/main/.github/SUPPORT.md); a bug report wants the console's diagnostics.
- [CONTRIBUTING.md](https://github.com/boreale-labs/boreale-ha/blob/main/CONTRIBUTING.md) · [CHANGELOG.md](https://github.com/boreale-labs/boreale-ha/blob/main/CHANGELOG.md) · [CODE_OF_CONDUCT.md](https://github.com/boreale-labs/boreale-ha/blob/main/CODE_OF_CONDUCT.md) · [SECURITY.md](https://github.com/boreale-labs/boreale-ha/blob/main/SECURITY.md) (a security problem goes there, privately, never in a public issue).
- Support PlayGuard: [GitHub Sponsors](https://github.com/sponsors/JigSawFr) or [Ko-fi](https://ko-fi.com/jigsawfr).

## 🧭 How it's made

[![Human-led, AI-assisted](https://raw.githubusercontent.com/boreale-labs/boreale/main/branding/badge-ai.svg)](https://boreale.dev/how/?utm_source=github&utm_medium=readme)

Boréale for Home Assistant is built by [JigSawFr](https://github.com/JigSawFr), a full-stack
engineer who has shipped production software for years, with AI coding
assistants as part of the toolbox.

- **I decide**: architecture, scope, what ships and what doesn't.
- **AI helps write**: first drafts of code and tests, docs, and the translations.
- **I review everything**: every change is read, tested and signed before it reaches
  `main`.

The integration calls no AI service itself. If you expose a console's entities to Home Assistant's assistant, it offers its actions as tools to the assistant you chose. More on [boreale.dev](https://boreale.dev/how/?utm_source=github&utm_medium=readme).

## 📜 License and credits

**GPLv3** (see [`LICENSE`](https://github.com/boreale-labs/boreale-ha/blob/main/LICENSE)), as PlayGuard. Maintained by [JigSawFr](https://github.com/JigSawFr).

<sub>Not affiliated with or endorsed by Nintendo or the Home Assistant project. Nintendo Switch is a trademark of Nintendo.</sub>
