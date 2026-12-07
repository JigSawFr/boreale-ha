# Changelog

## [0.11.0](https://github.com/boreale-labs/boreale-ha/compare/v0.10.0...v0.11.0) (2026-12-07)


### 🚀 Features

* **blueprints:** a bridge's source that stopped answering, and a read when a machine is back ([#67](https://github.com/boreale-labs/boreale-ha/issues/67)) ([d9f5fd6](https://github.com/boreale-labs/boreale-ha/commit/d9f5fd64613d6173ef0537aaf2c58958d0e46201))
* **blueprints:** add play-ends and console-offline blueprints, and a dashboard example ([#96](https://github.com/boreale-labs/boreale-ha/issues/96)) ([0c78dc1](https://github.com/boreale-labs/boreale-ha/commit/0c78dc1cbf7c42832e94c2e3cb91757ad2f87357))
* **blueprints:** spoken announcement and days-off limit ([#121](https://github.com/boreale-labs/boreale-ha/issues/121)) ([96d57d8](https://github.com/boreale-labs/boreale-ha/commit/96d57d86a90a9fd12bf653526679d8d20b417b65))
* **branding:** redraw the icon as a console in a house, after Boréale's marks ([#53](https://github.com/boreale-labs/boreale-ha/issues/53)) ([3783243](https://github.com/boreale-labs/boreale-ha/commit/37832434179491cb383a6b6d0cb078d6985d53a9))
* **bridge:** a problems sensor and an event for each journal line ([#71](https://github.com/boreale-labs/boreale-ha/issues/71)) ([c4ec985](https://github.com/boreale-labs/boreale-ha/commit/c4ec98588d17fd8367e2995d06190cec650d1b7b))
* **bridge:** add a Lantern bridge as a device, its state pushed over MQTT ([#64](https://github.com/boreale-labs/boreale-ha/issues/64)) ([e2be578](https://github.com/boreale-labs/boreale-ha/commit/e2be5782137862e67078af7a1121cc5c589d439d))
* **bridge:** add an update entity to the bridge, from its own release check ([#65](https://github.com/boreale-labs/boreale-ha/issues/65)) ([deb1ed9](https://github.com/boreale-labs/boreale-ha/commit/deb1ed95e0d1b1e62c35b8b691dde0fc001d0072))
* **bridge:** repairs for a source that does not answer, the disk, a bridge gone, a newer protocol ([#66](https://github.com/boreale-labs/boreale-ha/issues/66)) ([82e87cf](https://github.com/boreale-labs/boreale-ha/commit/82e87cf4ac90e2ad65abeb57db72c46c4186f7db))
* **calendar:** add a limits and bedtime calendar ([#98](https://github.com/boreale-labs/boreale-ha/issues/98)) ([c27b42a](https://github.com/boreale-labs/boreale-ha/commit/c27b42a4649ce2ec4df0f6a11eef1237dac95d3e))
* **coordinator:** serve a console that runs without PlayGuard's module ([#74](https://github.com/boreale-labs/boreale-ha/issues/74)) ([ff1809d](https://github.com/boreale-labs/boreale-ha/commit/ff1809d8940961be554bce0d36789ef8f20aacdc))
* **dev:** one-command development environment ([#120](https://github.com/boreale-labs/boreale-ha/issues/120)) ([fc165a7](https://github.com/boreale-labs/boreale-ha/commit/fc165a7467484e13a386fc28162b3e0db28047c0))
* **diagnostics:** add PlayShelf's state and log by level ([#101](https://github.com/boreale-labs/boreale-ha/issues/101)) ([b802d20](https://github.com/boreale-labs/boreale-ha/commit/b802d2097d7b68bb8341c7f042905e0a9b835acc))
* **entities:** add eye-care break interval, break length and next break ([#83](https://github.com/boreale-labs/boreale-ha/issues/83)) ([a14f3bb](https://github.com/boreale-labs/boreale-ha/commit/a14f3bba126e0c594b8fae914aa1dbcd899f28f1))
* **entities:** add the weekly limit, played this week and left this week ([#84](https://github.com/boreale-labs/boreale-ha/issues/84)) ([5555093](https://github.com/boreale-labs/boreale-ha/commit/55550930aff82ccfeabdcab299c3a1af7e1563e7))
* **event:** add a time-added event ([#97](https://github.com/boreale-labs/boreale-ha/issues/97)) ([301fa08](https://github.com/boreale-labs/boreale-ha/commit/301fa0897ee602cacf8ee005e5c49b80c6d23ca3))
* **media-player:** add a read-only Console media player ([#102](https://github.com/boreale-labs/boreale-ha/issues/102)) ([04721a4](https://github.com/boreale-labs/boreale-ha/commit/04721a4f55e8c0d2cba14f6b4f5b53d598a0435e))
* **orders:** drop repeated orders and cap their pace per setting ([#115](https://github.com/boreale-labs/boreale-ha/issues/115)) ([584ab27](https://github.com/boreale-labs/boreale-ha/commit/584ab275a4664d8c965033cc5181efafd78a7375))
* **orders:** stamp one-shot orders and show the expired reason ([#110](https://github.com/boreale-labs/boreale-ha/issues/110)) ([af12b06](https://github.com/boreale-labs/boreale-ha/commit/af12b0693a279686d3588de5a904ce9ed932d125))
* **playshelf:** events for finished and failed downloads and the empty queue ([#103](https://github.com/boreale-labs/boreale-ha/issues/103)) ([848a080](https://github.com/boreale-labs/boreale-ha/commit/848a080d26ca5ab4cacfb5fc3ec7ee13ad4dd71f))
* **playshelf:** the entities of PlayShelf's module, once the console announces it ([#73](https://github.com/boreale-labs/boreale-ha/issues/73)) ([304283b](https://github.com/boreale-labs/boreale-ha/commit/304283bbdd2d3411ac0426c6fbd20c5d25fdaedd))
* **repairs:** link each repair to its documentation section ([#119](https://github.com/boreale-labs/boreale-ha/issues/119)) ([ea2c8c7](https://github.com/boreale-labs/boreale-ha/commit/ea2c8c721a14264529f3ce6fe51239ab9cfafa01))
* **sensor:** add a Current app sensor and its icon for every app type ([#78](https://github.com/boreale-labs/boreale-ha/issues/78)) ([7f53f51](https://github.com/boreale-labs/boreale-ha/commit/7f53f514bc690991eaea2706ca1ad502892b8a56))
* **sensor:** disable the sensors of a function the console has off ([#90](https://github.com/boreale-labs/boreale-ha/issues/90)) ([a359c01](https://github.com/boreale-labs/boreale-ha/commit/a359c013276e449f7135dbc004f92ead9f55ffc5))
* **sensor:** say why Play ends and Next break have no value ([#94](https://github.com/boreale-labs/boreale-ha/issues/94)) ([ba82656](https://github.com/boreale-labs/boreale-ha/commit/ba82656909fdaa3f1fae0c5ab8bc1726e09672b3))
* **sensor:** show a failed clock check and its code instead of unknown ([#95](https://github.com/boreale-labs/boreale-ha/issues/95)) ([1252d2a](https://github.com/boreale-labs/boreale-ha/commit/1252d2a8a5b9950d6486b7d785bc5e469845587d))
* **sensor:** show why a sensor is empty instead of unknown ([#89](https://github.com/boreale-labs/boreale-ha/issues/89)) ([7a1ee42](https://github.com/boreale-labs/boreale-ha/commit/7a1ee422817a36a9721f3a0da00c46cf86d8ab50))
* **sensors:** show when PlayGuard last opened and closed, and repair a long closure ([#108](https://github.com/boreale-labs/boreale-ha/issues/108)) ([4bde657](https://github.com/boreale-labs/boreale-ha/commit/4bde657bd48eb173007c5bd690418e7c2799d9d2))
* **sensor:** the agent's memory and uptime as diagnostics ([#75](https://github.com/boreale-labs/boreale-ha/issues/75)) ([e59ddce](https://github.com/boreale-labs/boreale-ha/commit/e59ddce5a3443b3c55addc8465b9543a7fc1a616))
* **services:** align update_daily_restrictions with Home Assistant's Nintendo action ([#87](https://github.com/boreale-labs/boreale-ha/issues/87)) ([87cadfc](https://github.com/boreale-labs/boreale-ha/commit/87cadfc77550e9a812e6a19751dae460507a3081))
* **services:** target consoles by device, entity, area, floor or label ([#116](https://github.com/boreale-labs/boreale-ha/issues/116)) ([6f62d39](https://github.com/boreale-labs/boreale-ha/commit/6f62d3923be7b81721c0476a159b8abc819aa41c))
* **site:** bump boreale-site for the menu's status badges ([#109](https://github.com/boreale-labs/boreale-ha/issues/109)) ([ff73b42](https://github.com/boreale-labs/boreale-ha/commit/ff73b42cb782820895bef894e18c894f61a5d406))
* **update:** add system update entities and clock drift sensors ([#79](https://github.com/boreale-labs/boreale-ha/issues/79)) ([2bc2ecc](https://github.com/boreale-labs/boreale-ha/commit/2bc2ecc65952ea116652ea9e2f40b0fc28a58a50))


### 🐞 Bug Fixes

* **branding:** favicon drawn from the kit's small mark ([#60](https://github.com/boreale-labs/boreale-ha/issues/60)) ([78b52a4](https://github.com/boreale-labs/boreale-ha/commit/78b52a4acfbddae564c7bfe946ac95c4f45aefc6))
* **bridge:** cap the size and depth of what the bridge readers accept ([#118](https://github.com/boreale-labs/boreale-ha/issues/118)) ([2dbc08b](https://github.com/boreale-labs/boreale-ha/commit/2dbc08bce8df38ef173b2e0a99d85d55a7f9e153))
* **bridge:** log why a Lantern bridge state is not read ([#104](https://github.com/boreale-labs/boreale-ha/issues/104)) ([01a42f4](https://github.com/boreale-labs/boreale-ha/commit/01a42f429b5574b8183126c12e8d0f375dd5231e))
* **conditions:** describe limit_reached as playing blocked, and use fictional games in the tests ([#62](https://github.com/boreale-labs/boreale-ha/issues/62)) ([4f40973](https://github.com/boreale-labs/boreale-ha/commit/4f409739e20ef07e9f13f6ea8c3416e63af1e42e))
* **coordinator:** cap the size and depth of broker documents ([#113](https://github.com/boreale-labs/boreale-ha/issues/113)) ([2e1e84f](https://github.com/boreale-labs/boreale-ha/commit/2e1e84fc381993750ba41a26660e0e65cfeeb159))
* **coordinator:** do not wait out the delay for an answer of a newer schema ([#76](https://github.com/boreale-labs/boreale-ha/issues/76)) ([e51c089](https://github.com/boreale-labs/boreale-ha/commit/e51c0894f019133a6d9e2c812a141c89794aca97))
* **entities:** keep PlayGuard's entities when it closes and republish the version when the agent returns ([#100](https://github.com/boreale-labs/boreale-ha/issues/100)) ([25afef5](https://github.com/boreale-labs/boreale-ha/commit/25afef54d3b0b7c0f0f56b1171a068cae180a911))
* **install:** require Home Assistant 2026.11 and link the Marketplace directly ([#61](https://github.com/boreale-labs/boreale-ha/issues/61)) ([543005b](https://github.com/boreale-labs/boreale-ha/commit/543005bea690a85dc440824341d758d3611b69a1))
* **release:** name pre-releases after their tag ([#85](https://github.com/boreale-labs/boreale-ha/issues/85)) ([9ef61b6](https://github.com/boreale-labs/boreale-ha/commit/9ef61b653f119ac6345028b9c7a433c1211698e8))
* **repairs:** close the taken-over repair once the old integration is gone ([#92](https://github.com/boreale-labs/boreale-ha/issues/92)) ([3586730](https://github.com/boreale-labs/boreale-ha/commit/3586730be28e15ad90b405f34b383675b1f2e61f))
* **sensor:** fall back on the play log for used screen time without the timer ([#88](https://github.com/boreale-labs/boreale-ha/issues/88)) ([4241ffe](https://github.com/boreale-labs/boreale-ha/commit/4241ffe2b5a89e45f05b670317784ca704a28c58))
* **site:** bump boreale-site to v1.2.0 ([#86](https://github.com/boreale-labs/boreale-ha/issues/86)) ([f7f3c9e](https://github.com/boreale-labs/boreale-ha/commit/f7f3c9e11be41b312d0e55a2bf9bd80da6a932e3))
* **update:** accept the app's full build as its version ([#91](https://github.com/boreale-labs/boreale-ha/issues/91)) ([9746f00](https://github.com/boreale-labs/boreale-ha/commit/9746f003e93579a2bdbbe9ab3de53c882e7dff7d))


### ✨ Polish

* **coordinator:** skip entity writes when a state only moved in time ([#122](https://github.com/boreale-labs/boreale-ha/issues/122)) ([071f384](https://github.com/boreale-labs/boreale-ha/commit/071f38455f47d3620fda202a697d36f59f8895cf))
* **setup:** subscribe to the console topics all at once ([#93](https://github.com/boreale-labs/boreale-ha/issues/93)) ([d8e718d](https://github.com/boreale-labs/boreale-ha/commit/d8e718dd85f0ac3b5884bb38c07d526989f89e69))
* **site:** the header and page chrome come from boreale-site ([#55](https://github.com/boreale-labs/boreale-ha/issues/55)) ([9f1f75b](https://github.com/boreale-labs/boreale-ha/commit/9f1f75b1639357988c191d1791609a0e85df0d11))


### 🧰 Other

* **branding:** take the icon, banner, social preview and site icons from Boréale's kit ([#58](https://github.com/boreale-labs/boreale-ha/issues/58)) ([bab3822](https://github.com/boreale-labs/boreale-ha/commit/bab3822130a5263262439d5a36366ea1ecfe3cc2))
* **repo:** point repository references at boreale-labs ([#125](https://github.com/boreale-labs/boreale-ha/issues/125)) ([3e3d6d3](https://github.com/boreale-labs/boreale-ha/commit/3e3d6d3b43169572cc91c37263935c54523d7392))
* **site:** bump boreale-site and use an em dash in the title ([#124](https://github.com/boreale-labs/boreale-ha/issues/124)) ([d70aa65](https://github.com/boreale-labs/boreale-ha/commit/d70aa6566dc40de9117e8031afdd9cf456ea456e))
* **site:** bump boreale-site pin to 2e36bfd ([#127](https://github.com/boreale-labs/boreale-ha/issues/127)) ([fb6b219](https://github.com/boreale-labs/boreale-ha/commit/fb6b219684076727718444cf2cb2333ea6a7c193))
* **site:** move boreale-site to the new ha mark ([#54](https://github.com/boreale-labs/boreale-ha/issues/54)) ([f572873](https://github.com/boreale-labs/boreale-ha/commit/f5728737f81abb264d96443bdeeb4e9d7c46da17))


### 🧪 Tests

* **agent:** run a made-up agent by hand and the real agent in CI ([#106](https://github.com/boreale-labs/boreale-ha/issues/106)) ([f5111c8](https://github.com/boreale-labs/boreale-ha/commit/f5111c86366b0c5a6a37b6848dd0aa8c56ced0ff))
* **broker:** scenarios on a real Mosquitto with a simulated agent ([#99](https://github.com/boreale-labs/boreale-ha/issues/99)) ([f044fc1](https://github.com/boreale-labs/boreale-ha/commit/f044fc143b5fdcc45337bd1cb1907a5af4bf9cbc))
* **entities:** snapshot the entities and the diagnostics ([#114](https://github.com/boreale-labs/boreale-ha/issues/114)) ([254dc84](https://github.com/boreale-labs/boreale-ha/commit/254dc84de600b2a24bc1993b7e8f6b7c73ad1c86))


### 📚 Documentation

* **branding:** rename the README and brand images to Boréale for Home Assistant ([#50](https://github.com/boreale-labs/boreale-ha/issues/50)) ([c3962ee](https://github.com/boreale-labs/boreale-ha/commit/c3962ee19f077cd8d24a5979b4666ca5a2bc8699))
* **broker:** add a ready-to-copy Mosquitto ACL ([#112](https://github.com/boreale-labs/boreale-ha/issues/112)) ([f71e721](https://github.com/boreale-labs/boreale-ha/commit/f71e7211c7e3847339d5d6682b99b0fec6eea051))
* **github:** adopt the new pull request template ([#77](https://github.com/boreale-labs/boreale-ha/issues/77)) ([af4b8f5](https://github.com/boreale-labs/boreale-ha/commit/af4b8f584c6a968418ab785df9a6cf1eb30bccfb))
* **readme:** a dashboard for a Lantern bridge, tested against the bridge's entities ([#68](https://github.com/boreale-labs/boreale-ha/issues/68)) ([1c02375](https://github.com/boreale-labs/boreale-ha/commit/1c0237533d4cc24512d79f953c754df659f82fc1))
* **readme:** align the README on the common grid ([#123](https://github.com/boreale-labs/boreale-ha/issues/123)) ([7b08617](https://github.com/boreale-labs/boreale-ha/commit/7b08617f7d77503447e978867bc7e618e13b891e))
* **readme:** install from the Marketplace, which replaces HACS in Home Assistant 2026.11 ([#59](https://github.com/boreale-labs/boreale-ha/issues/59)) ([c4f9dd3](https://github.com/boreale-labs/boreale-ha/commit/c4f9dd3b30448de488f942ca32d93c6ec7171c7e))
* **site:** document the broker ACL, bounded documents, order limits and targets ([#117](https://github.com/boreale-labs/boreale-ha/issues/117)) ([6b1fd21](https://github.com/boreale-labs/boreale-ha/commit/6b1fd21b3ec90e5de81a3d404c82bebacf959208))
* **site:** name Boréale for Home Assistant in the home page's lede and use fictional captures in the README ([#52](https://github.com/boreale-labs/boreale-ha/issues/52)) ([b5ff4a6](https://github.com/boreale-labs/boreale-ha/commit/b5ff4a66488cdb2a9b6919cf0812f615b252ac6d))
* **site:** say how the integration is made, in the READMEs and the site's footer ([#57](https://github.com/boreale-labs/boreale-ha/issues/57)) ([644bdcd](https://github.com/boreale-labs/boreale-ha/commit/644bdcd32008a0dd8d69a8bd19b683420f5b4188))

## [0.10.0](https://github.com/JigSawFr/boreale-ha/compare/v0.9.0...v0.10.0) (2026-10-31)


### 🚀 Features

* **sensor:** the Boréale homebrews' notifications, from their shared bell ([#45](https://github.com/JigSawFr/boreale-ha/issues/45)) ([77330be](https://github.com/JigSawFr/boreale-ha/commit/77330be16f4d5c0be174a88befc6ba20977afb55))
* **site:** build on boreale-site, with Boréale's header and a dashboard hero ([#47](https://github.com/JigSawFr/boreale-ha/issues/47)) ([4ba613d](https://github.com/JigSawFr/boreale-ha/commit/4ba613d4d28d166af9fe93b698ce325e2974887c))

## [0.9.0](https://github.com/JigSawFr/boreale-ha/compare/v0.8.0...v0.9.0) (2026-10-30)


### ⚠ BREAKING CHANGES

* **init:** the domain is boreale; automations using the triggers and conditions playguard.* must use boreale.*.

### 🚀 Features

* **activity:** what the console is doing, and the homebrews counted ([387c4c0](https://github.com/JigSawFr/boreale-ha/commit/387c4c02740aa20e74670fc22be4f549e008a775))
* **assist:** the play time as an action's response, and intents for Assist and AI assistants ([387c4c0](https://github.com/JigSawFr/boreale-ha/commit/387c4c02740aa20e74670fc22be4f549e008a775))
* **automation:** the console's own triggers and conditions in the automation editor ([387c4c0](https://github.com/JigSawFr/boreale-ha/commit/387c4c02740aa20e74670fc22be4f549e008a775))
* **coordinator:** follow the console to Boréale's topic tree ([#40](https://github.com/JigSawFr/boreale-ha/issues/40)) ([3392446](https://github.com/JigSawFr/boreale-ha/commit/3392446ceb93fc00eb22236968dd456f5ebb563c))
* **i18n:** German, Spanish, Italian, Japanese, Korean, Dutch, Portuguese, Russian and Chinese ([387c4c0](https://github.com/JigSawFr/boreale-ha/commit/387c4c02740aa20e74670fc22be4f549e008a775))
* **image:** the icon of the game being played ([387c4c0](https://github.com/JigSawFr/boreale-ha/commit/387c4c02740aa20e74670fc22be4f549e008a775))
* **init:** Boréale for Nintendo Switch, domain boreale, taking over playguard ([#41](https://github.com/JigSawFr/boreale-ha/issues/41)) ([0035a13](https://github.com/JigSawFr/boreale-ha/commit/0035a13044e754df1e0e432786ea2d0613de3b70))
* **native:** the console's answers, triggers and conditions, Assist, update, game icon, activity, 14 languages ([#33](https://github.com/JigSawFr/boreale-ha/issues/33)) ([387c4c0](https://github.com/JigSawFr/boreale-ha/commit/387c4c02740aa20e74670fc22be4f549e008a775))
* **orders:** a refused order fails with the console's reason, and a refusal that comes later raises a notification ([387c4c0](https://github.com/JigSawFr/boreale-ha/commit/387c4c02740aa20e74670fc22be4f549e008a775))
* **repairs:** the settings that refuse orders as repairs, the console's events in the logbook, the device's diagnostics ([387c4c0](https://github.com/JigSawFr/boreale-ha/commit/387c4c02740aa20e74670fc22be4f549e008a775))
* **site:** ha.boreale.dev, the integration's site in fifteen languages ([#43](https://github.com/JigSawFr/boreale-ha/issues/43)) ([a7e5c2b](https://github.com/JigSawFr/boreale-ha/commit/a7e5c2b4832de0f6ffcafadf2dfc5f08e4b71c57))
* **update:** PlayGuard's version against its latest release ([387c4c0](https://github.com/JigSawFr/boreale-ha/commit/387c4c02740aa20e74670fc22be4f549e008a775))


### 🐞 Bug Fixes

* **coordinator:** a document of a newer schema is no longer read ([#38](https://github.com/JigSawFr/boreale-ha/issues/38)) ([cfd748e](https://github.com/JigSawFr/boreale-ha/commit/cfd748e053a25f90348f16ecb3ca9383301edab3))
* **release:** the pre-release found from the release PR's branch ([#36](https://github.com/JigSawFr/boreale-ha/issues/36)) ([9fea093](https://github.com/JigSawFr/boreale-ha/commit/9fea09349e0ffc902dc5fc017c79b788db1f81d4))
* **services:** the playguard.* actions no longer answer, nothing of the old integration kept ([#44](https://github.com/JigSawFr/boreale-ha/issues/44)) ([9231826](https://github.com/JigSawFr/boreale-ha/commit/92318268635762443f11f3fb1d6c217515edaab0))


### 📚 Documentation

* **readme:** the READMEs and CONTRIBUTING caught up with what the integration does ([#37](https://github.com/JigSawFr/boreale-ha/issues/37)) ([ce9c956](https://github.com/JigSawFr/boreale-ha/commit/ce9c9562ce418d1118432728397b5cb67bf5cb55))

## [0.8.0](https://github.com/JigSawFr/playguard-ha/compare/v0.7.0...v0.8.0) (2026-10-26)


### 🚀 Features

* **entities:** Firmware and Atmosphère off by default, as on the console ([#31](https://github.com/JigSawFr/playguard-ha/issues/31)) ([710e65e](https://github.com/JigSawFr/playguard-ha/commit/710e65ee21e119c9b2fa0fcad799fdd500d5692e))

## [0.7.0](https://github.com/JigSawFr/playguard-ha/compare/v0.6.0...v0.7.0) (2026-10-26)


### 🚀 Features

* **accounts:** a play time sensor per account, today and this week ([#28](https://github.com/JigSawFr/playguard-ha/issues/28)) ([073b51e](https://github.com/JigSawFr/playguard-ha/commit/073b51e09927893b491d452e6c4ae18a5002e98d))
* **blueprints:** still playing after bedtime, and an evening summary ([#30](https://github.com/JigSawFr/playguard-ha/issues/30)) ([b79557f](https://github.com/JigSawFr/playguard-ha/commit/b79557f673441e1af4c22930826723a7b4a98712))
* **calendar:** the play sessions as a calendar ([#29](https://github.com/JigSawFr/playguard-ha/issues/29)) ([723dd39](https://github.com/JigSawFr/playguard-ha/commit/723dd39326a4ef6fa3fe8b5396b36262422b7bdf))
* **device:** a 10-minute warning blueprint, a repair for an older agent, truer agent and play ends ([#26](https://github.com/JigSawFr/playguard-ha/issues/26)) ([9274447](https://github.com/JigSawFr/playguard-ha/commit/927444744cd4f48d0a3625f0b84b2b8f2c924b98))


### 🐞 Bug Fixes

* **availability:** keep the controls while the console sleeps ([#24](https://github.com/JigSawFr/playguard-ha/issues/24)) ([61d3a68](https://github.com/JigSawFr/playguard-ha/commit/61d3a6814e688c14d8618bdabeeba21682546dd2))
* **week:** count today's play since PlayGuard last wrote the week ([#23](https://github.com/JigSawFr/playguard-ha/issues/23)) ([008274a](https://github.com/JigSawFr/playguard-ha/commit/008274a8a64a067ef54962547728da8ff6846697))
* **week:** move the week on from the agent's play log and finished days, accounts included ([#27](https://github.com/JigSawFr/playguard-ha/issues/27)) ([824ac5b](https://github.com/JigSawFr/playguard-ha/commit/824ac5b1b7c1c198adc07f1db7b6ce00e5332765))

## [0.6.0](https://github.com/JigSawFr/playguard-ha/compare/v0.5.0...v0.6.0) (2026-10-26)


### 🚀 Features

* **brand:** Aurore's aurora, a house for an icon, and a README with screenshots ([#22](https://github.com/JigSawFr/playguard-ha/issues/22)) ([4ccdb3e](https://github.com/JigSawFr/playguard-ha/commit/4ccdb3e3197227438e8c5d0cc8135228866a2a0c))
* **events:** a game started or stopped, 10 minutes left, games blocked ([#21](https://github.com/JigSawFr/playguard-ha/issues/21)) ([2c160ef](https://github.com/JigSawFr/playguard-ha/commit/2c160ef4fe3746ccf942484d5d6d83d49daf428f))
* **sensors:** each account's play time, and when play ends ([#19](https://github.com/JigSawFr/playguard-ha/issues/19)) ([3500ba6](https://github.com/JigSawFr/playguard-ha/commit/3500ba6e013696854bbec97bc478add511d12148))


### 📚 Documentation

* **readme:** links that work in HACS, how to get an update at once, the profile in effect ([#18](https://github.com/JigSawFr/playguard-ha/issues/18)) ([d40f3df](https://github.com/JigSawFr/playguard-ha/commit/d40f3df203f30f9565b7c45417be954ec7eadd9d))

## [0.5.0](https://github.com/JigSawFr/playguard-ha/compare/v0.4.0...v0.5.0) (2026-10-26)


### ⚠ BREAKING CHANGES

* **entities:** Unlocked, Turn parental controls back on and Temporarily unlocked are gone, replaced by the lock Parental controls; Time is up is named Playing blocked (its entity id stays); Used screen time and each day's limit are disabled by default for new entries.

### 🚀 Features

* **entities:** the console as Nintendo names it, a lock for parental controls, what PlayGuard publishes, platinum ([#16](https://github.com/JigSawFr/playguard-ha/issues/16)) ([a6ad3fe](https://github.com/JigSawFr/playguard-ha/commit/a6ad3fec8ed914345eaba7406c5bfc78ef60f4a0))

## [0.4.0](https://github.com/JigSawFr/playguard-ha/compare/v0.3.0...v0.4.0) (2026-10-25)


### ⚠ BREAKING CHANGES

* **entities:** the sensors "Play time · <game>" and the option "Game sensors" are removed; an automation on one of them reads the games attribute instead.

### ⚠️ Changes

* **entities:** no sensor per game, every game stays on one entity ([#14](https://github.com/JigSawFr/playguard-ha/issues/14)) ([3830d8f](https://github.com/JigSawFr/playguard-ha/commit/3830d8f27c5d457ea013e040580b2859f01319db))

## [0.3.0](https://github.com/JigSawFr/playguard-ha/compare/v0.2.0...v0.3.0) (2026-10-25)


### 🚀 Features

* **blueprints:** time is up with extra time from the notification, extra time on any trigger, a bedtime reminder, a weekly summary ([72465eb](https://github.com/JigSawFr/playguard-ha/commit/72465eb262a8c66416b09fe94ee0290616fe9de4))
* **config-flow:** adding a console by hand lists the consoles found on the broker ([72465eb](https://github.com/JigSawFr/playguard-ha/commit/72465eb262a8c66416b09fe94ee0290616fe9de4))
* **entities:** a sensor only for the games played lately (an option: none, recent, every game), and every game listed on Games installed ([72465eb](https://github.com/JigSawFr/playguard-ha/commit/72465eb262a8c66416b09fe94ee0290616fe9de4))
* **entities:** the sensors keep their last values while the console sleeps ([#11](https://github.com/JigSawFr/playguard-ha/issues/11)) ([f087913](https://github.com/JigSawFr/playguard-ha/commit/f0879136da7b8b93f59305176619dc61e2a85819))
* **entities:** what few dashboards need is off by default, as in PlayGuard's own discovery ([72465eb](https://github.com/JigSawFr/playguard-ha/commit/72465eb262a8c66416b09fe94ee0290616fe9de4))


### 📚 Documentation

* **readme:** a family dashboard example ([72465eb](https://github.com/JigSawFr/playguard-ha/commit/72465eb262a8c66416b09fe94ee0290616fe9de4))

## [0.2.0](https://github.com/JigSawFr/playguard-ha/compare/v0.1.0...v0.2.0) (2026-10-25)


### 🚀 Features

* **entities:** the console's information and one sensor per game ([#3](https://github.com/JigSawFr/playguard-ha/issues/3)) ([8263a4e](https://github.com/JigSawFr/playguard-ha/commit/8263a4efd7ecc1e2959565f530015a3b56a4f969))

## 0.1.0 (2026-10-25)


### 🚀 Features

* **integration:** the PlayGuard integration — consoles found on the broker, entities, statistics, services ([#1](https://github.com/JigSawFr/playguard-ha/issues/1)) ([1a206d8](https://github.com/JigSawFr/playguard-ha/commit/1a206d8447479e534bc57122dc802ba2b24aca5f))
