<div align="center">

<img src="https://raw.githubusercontent.com/boreale-labs/boreale-ha/main/.github/readme/banner.png" alt="Boréale for Home Assistant" width="100%">

### Boréale pour Home Assistant — Vos homebrews Switch, à la maison

**Temps&nbsp;de&nbsp;jeu · Limites · Temps&nbsp;en&nbsp;plus · Coucher · Statistiques · MQTT&nbsp;local**

[![validate](https://github.com/boreale-labs/boreale-ha/actions/workflows/validate.yml/badge.svg)](https://github.com/boreale-labs/boreale-ha/actions/workflows/validate.yml)
[![latest release](https://img.shields.io/github/v/release/boreale-labs/boreale-ha)](https://github.com/boreale-labs/boreale-ha/releases/latest)
[![status: early preview](https://img.shields.io/badge/status-early%20preview-orange.svg)](https://boreale.dev/?utm_source=github&utm_medium=readme)
[![Marketplace: custom](https://img.shields.io/badge/Marketplace-custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/#custom-repositories)
[![quality scale: platinum](https://img.shields.io/badge/quality%20scale-platinum-a8b5c5.svg)](https://github.com/boreale-labs/boreale-ha/blob/main/custom_components/boreale/quality_scale.yaml)
[![license: GPLv3](https://img.shields.io/badge/license-GPLv3-blue.svg)](https://github.com/boreale-labs/boreale-ha/blob/main/LICENSE)

[English](https://github.com/boreale-labs/boreale-ha/blob/main/README.md) · **Français**

[![Ouvrez votre instance Home Assistant et ouvrez un dépôt dans la Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=boreale-labs&repository=boreale-ha&category=integration)
[![Ouvrez votre instance Home Assistant et commencez à configurer une nouvelle intégration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=boreale)

[**Installer**](#-installer) ·
[**Essayer**](#-essayer-dabord) ·
[**Documentation**](#-documentation) ·
[**Entités**](docs/fr/entities.md) ·
[**ha.boreale.dev**](https://ha.boreale.dev/fr/?utm_source=github&utm_medium=readme) ·
[**PlayGuard**](https://github.com/boreale-labs/PlayGuard)

<img src="https://raw.githubusercontent.com/boreale-labs/boreale-ha/main/.github/readme/dashboard.png" alt="La carte d'une console sur un tableau de bord : le temps restant aujourd'hui, le temps joué face à la limite, le jeu en cours, du temps en plus en un geste, l'heure du coucher et la semaine" width="100%">

</div>

---

**Boréale for Home Assistant** est l'intégration Home Assistant de [Boréale](https://boreale.dev/fr/?utm_source=github&utm_medium=readme).
Elle commence par [PlayGuard](https://github.com/boreale-labs/PlayGuard),
le homebrew Nintendo Switch qui gère le contrôle parental de la console hors
ligne : limites de temps de jeu, heure du coucher, restrictions, temps en plus,
verrou de console. PlayGuard publie l'état de la console, son temps de jeu et
ses événements sur un broker MQTT de votre réseau local, et reçoit des ordres
par lui (*Console › Accès à distance*, et son agent facultatif qui garde le
lien quand PlayGuard est fermé). Cette intégration fait de chaque console un
appareil Home Assistant : voir le temps restant, changer les limites, donner du
temps en plus, bloquer tous les jeux, depuis un tableau de bord ou une
automatisation.

> [!WARNING]
> **Préversion.** L'intégration fonctionne et est testée, mais elle suit les
> entités de PlayGuard et prend encore forme : noms d'entités, actions et
> options peuvent changer d'une version à l'autre (le changelog le dit).

> [!NOTE]
> Il faut une Nintendo Switch sous Atmosphère avec
> [PlayGuard](https://github.com/boreale-labs/PlayGuard), Home Assistant 2026.11 ou
> plus récent et un broker MQTT. La Nintendo Switch 2 n'est pas prise en charge.

## ✨ Fonctionnalités

- 🔎 **Trouvée toute seule** : une console qui publie sur le broker est proposée à la configuration. [Configuration](docs/fr/getting-started.md)
- 🧩 **Les entités de la console** : temps de jeu, limites, coucher, jeux, comptes, calendrier, mise à jour. [Entités](docs/fr/entities.md)
- 📊 **Statistiques à long terme** : chaque jour, jeu et compte, dans une carte *Graphique de statistiques*. [Détails](docs/fr/features.md)
- ⏱️ **Temps en plus, verrou, limites** : des actions pour scripts, voix et automatisations. [Actions](docs/fr/actions-and-events.md)
- 💤 **Ordres pendant que la console dort** : gardés sur le broker, exécutés au réveil. [Détails](docs/fr/features.md)
- 🔔 **Événements, déclencheurs et conditions** à elle dans l'éditeur d'automatisations. [Événements](docs/fr/actions-and-events.md)
- 🗣️ **Assist et assistants IA** : temps de jeu du jour et temps en plus, à la voix ou au clavier. [Assist](docs/fr/actions-and-events.md)
- 🛠️ **Réparations et diagnostics** quand il faut agir. [Dépannage](docs/fr/troubleshooting.md)
- 📘 **Blueprints** et une carte de tableau de bord, prêts à importer. [Exemples](docs/fr/examples.md)
- 🌍 **14 langues**, avec les libellés de la console. [Site](https://ha.boreale.dev/fr/?utm_source=github&utm_medium=readme)
- 🌉 **Un pont Lantern** comme second type d'appareil. [Configuration](docs/fr/getting-started.md)

<details>
<summary><b>📸 Captures d'écran</b></summary>
<br>

<p align="center">
  <img src="https://raw.githubusercontent.com/boreale-labs/boreale-ha/main/.github/readme/device.png" alt="La page de l'appareil de la console : ses contrôles, ses capteurs et son activité" width="72%">
  <br><sub><b>L'appareil de la console</b></sub>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/boreale-labs/boreale-ha/main/.github/readme/discovered.png" alt="Une console trouvée sur le broker, proposée sous Découvertes" width="72%">
  <br><sub><b>Trouvée sur le broker</b></sub>
</p>

<sub>Une console de démonstration dans Home Assistant 2026.10, thème sombre. La carte du haut est dessinée, avec des noms fictifs, pas capturée.</sub>

</details>

## 🎮 Essayer d'abord

Pas de console sous la main ? `scripts/dev.sh up` lance dans Docker un Home
Assistant, un broker et des consoles simulées (jeux et prénoms fictifs), avec
l'intégration montée depuis votre copie. Voir [CONTRIBUTING.md](https://github.com/boreale-labs/boreale-ha/blob/main/CONTRIBUTING.md) (en anglais).

## 📦 Installer

Depuis la [Marketplace](https://www.home-assistant.io/integrations/marketplace/)
de Home Assistant (2026.11 ou plus récent) : ouvrez le dépôt avec le premier
bouton en haut de cette page, *Installez* **Boréale**, puis suivez la
configuration. À la main, préversions et passage depuis l'ancienne intégration
PlayGuard : [Prise en main](docs/fr/getting-started.md).

## 📖 Documentation

- **[ha.boreale.dev](https://ha.boreale.dev/fr/?utm_source=github&utm_medium=readme)** : l'intégration en 14 langues.
- [Prise en main](docs/fr/getting-started.md) : appareils, prérequis, installation, configuration, options.
- [Fonctionnalités en détail](docs/fr/features.md) · [Entités](docs/fr/entities.md) · [Actions, événements et automatisations](docs/fr/actions-and-events.md).
- [Exemples et blueprints](docs/fr/examples.md) · [Limites, dépannage et désinstallation](docs/fr/troubleshooting.md).
- [Sécuriser le broker](docs/broker-security.md) (en anglais).

## 🤝 Contribuer

- Un problème : [Obtenir de l'aide](https://github.com/boreale-labs/boreale-ha/blob/main/.github/SUPPORT.md) (en anglais) ; un rapport de bug demande les diagnostics de la console.
- [CONTRIBUTING.md](https://github.com/boreale-labs/boreale-ha/blob/main/CONTRIBUTING.md) · [CHANGELOG.md](https://github.com/boreale-labs/boreale-ha/blob/main/CHANGELOG.md) · [CODE_OF_CONDUCT.md](https://github.com/boreale-labs/boreale-ha/blob/main/CODE_OF_CONDUCT.md) · [SECURITY.md](https://github.com/boreale-labs/boreale-ha/blob/main/SECURITY.md) (une faille s'y signale en privé, jamais dans un ticket public), tous en anglais.
- Soutenir PlayGuard : [GitHub Sponsors](https://github.com/sponsors/JigSawFr) ou [Ko-fi](https://ko-fi.com/jigsawfr).

## 🧭 Comment c'est fait

[![Human-led, AI-assisted](https://raw.githubusercontent.com/boreale-labs/boreale/main/branding/badge-ai.svg)](https://boreale.dev/fr/how/?utm_source=github&utm_medium=readme)

Boréale pour Home Assistant est fait par [JigSawFr](https://github.com/JigSawFr),
ingénieur full stack qui fait tourner du logiciel en production depuis des
années, avec des assistants de code IA parmi ses outils.

- **Je décide** : l'architecture, le périmètre, ce qui sort et ce qui ne sort pas.
- **L'IA aide à écrire** : des premiers jets de code et de tests, la doc, les traductions.
- **Je relis tout** : chaque changement est lu, testé et signé avant d'arriver
  sur `main`.

L'intégration n'appelle elle-même aucun service d'IA. Si vous exposez les
entités d'une console à l'assistant de Home Assistant, elle lui propose ses
actions comme outils, avec l'assistant que vous avez choisi. Plus de détails
sur [boreale.dev](https://boreale.dev/fr/how/?utm_source=github&utm_medium=readme).

## 📜 Licence et crédits

**GPLv3** (voir [`LICENSE`](https://github.com/boreale-labs/boreale-ha/blob/main/LICENSE)), comme PlayGuard. Maintenu par [JigSawFr](https://github.com/JigSawFr).

<sub>Ni affilié à Nintendo ni au projet Home Assistant, ni approuvé par eux. Nintendo Switch est une marque de Nintendo.</sub>
