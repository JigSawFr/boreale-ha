# Getting started

Back to the [README](../README.md).

## 🎮 Supported devices

- **Nintendo Switch** consoles (the original, the OLED model, the Lite)
  running Atmosphère and a PlayGuard that has *Console › Remote access*.
  What PlayGuard itself supports is in its
  [compatibility](https://github.com/boreale-labs/PlayGuard/blob/main/docs/compatibility.md)
  page: tested on firmware 22.0.0 to 23.0.1 (Atmosphère 1.11.x to 1.12.1); on a newer
  firmware it opens read-only, and every order is refused until a release of
  PlayGuard supports it; before firmware 21.0.0, it has no play timer
  (limits, bedtime, extra time, blocking all games).
- A console's **sysMMC and emuMMC** are two devices: each has its own
  parental controls and its own console id.
- A **Lantern bridge** ([lantern-bridge](https://github.com/boreale-labs/lantern-bridge), with an MQTT broker in its settings): its status, counters and a rescan button. See *Set-up › A Lantern bridge*.
- **Not supported**: the Nintendo Switch 2 (there is no Atmosphère for it),
  and a console without PlayGuard. For Nintendo's own Parental Controls app
  and account, see Home Assistant's *Nintendo Switch Parental Controls*
  integration instead.
- **Home Assistant 2026.11 or newer**, and an MQTT broker in version 5.0 or
  3.1.1: the Mosquitto app, or EMQX, HiveMQ, NanoMQ, VerneMQ and others.
  The console speaks 5.0 and falls back to 3.1.1. Home Assistant's MQTT
  integration moves to 5.0 by itself when the broker takes it, else it raises
  a repair, *MQTT protocol migration failed* (Home Assistant drops 3.1.1 in
  2027.1).

## ✅ Prerequisites

1. An MQTT broker, and Home Assistant's **MQTT** integration set up on it
   (*Settings › Devices & services › Add integration › MQTT*; with the
   Mosquitto app, it is offered by itself).
2. A broker user for the console (with the Mosquitto app, any Home
   Assistant user can log in: create one named `playguard`).
3. On the console, PlayGuard's link set up on that broker: *Console ›
   Remote access › MQTT / Home Assistant* (broker address, port, user name
   and password, the name in Home Assistant), then *Remote link* on. Its
   *Status* reads *Online*. PlayGuard's
   [Home Assistant guide](https://github.com/boreale-labs/PlayGuard/blob/main/docs/home-assistant.md)
   has the details, and the optional agent that keeps the link up while
   PlayGuard is closed.
4. To change the limits, bedtime or extra time from Home Assistant: *Orders
   may change the play timer* on, in the same screen. *Orders received* says
   whether the console asks before carrying an order out (the default), does
   it at once, or refuses it.

## 📦 Installation

From Home Assistant's [Marketplace](https://www.home-assistant.io/integrations/marketplace/)
(*Settings › Marketplace*, Home Assistant 2026.11 and later):

1. *Settings › Marketplace › Add from link*: enter
   `https://github.com/boreale-labs/boreale-ha`, type *Integration*; or the
   first button at the top of this page (My Home Assistant opens the
   repository in your Marketplace, and offers to add it). Adding a repository
   from a link asks you to connect a GitHub account, once. In PlayGuard,
   *Remote access › Home Assistant › Install the Home Assistant integration*
   shows the same two buttons as QR codes, for a phone.
2. Open **Boréale** and *Install* it: the Marketplace
   installs the `boreale.zip` of the latest release (*⋮ › Install another
   version* for another one), then opens the [set-up](#-set-up) at once,
   without a restart.

A new release shows up in *Settings › Updates*, next to Home Assistant's own,
with its notes: the Marketplace checks a repository added from a link every
48 hours, through the GitHub account you connected. *Install* it, then
restart Home Assistant (a repair offers to).

**Pre-releases**: what the next version holds so far, published as
`X.Y.Z-dev.N` each time it changes (the changelog of the coming release in
its notes). To get them, turn on the *Pre-release* switch of the Boréale for
Nintendo Switch repository's device in *Settings › Devices & services ›
Marketplace* (disabled by default: enable it on the device's page first); the
update then offers the pre-releases too, and the release once it is out. Turn
it back off to stay on releases: the next release replaces the pre-release.

By hand: download `boreale.zip` from the
[latest release](https://github.com/boreale-labs/boreale-ha/releases/latest),
extract it into a `custom_components/boreale` folder of your configuration,
and restart Home Assistant. Each release's zip carries a build provenance
attestation: `gh attestation verify boreale.zip -R boreale-labs/boreale-ha`
checks that it was built by this repository's CI (`SHA256SUMS.txt`, next to
it, has its checksum).

**From the PlayGuard integration.** This integration was called *PlayGuard*
(domain `playguard`) before it became Boréale's (domain `boreale`). Once
updated, each console set up with it is taken over at Home Assistant's next
start, as soon as the console's state is read: its device, its entities with
their ids, names, areas and history, and its statistics move over, without
asking. A repair then says what is left to you:

- the actions, triggers and conditions are `boreale.…` now
  (`boreale.add_bonus_time`, `boreale.game_started`, `boreale.is_playing`):
  change the `playguard.…` ones in your automations and scripts, the old
  names no longer answer;
- the blueprints are in `blueprints/automation/boreale/`: import them again;
- the old integration, if still there, is uninstalled in the Marketplace
  (or delete `custom_components/playguard`), then Home Assistant restarted.

## 🔌 Set-up

**Found on the broker.** Each console that publishes (PlayGuard open, or its
agent running) shows up in *Settings › Devices & services › Discovered*:

1. Select **Boréale** under *Discovered*.
2. Confirm the console (its name and id are shown). Nothing to type.

**By hand** (a console that is not found, or a prefix other than
`playguard`):

1. *Settings › Devices & services › Add integration › Boréale*.
2. The integration listens to the broker for a few seconds, and lists the
   consoles whose state is there and that are not set up yet (their name, id,
   and prefix when it is not `playguard`; under a prefix of one or two
   levels). Pick one: it is added.
3. None found, or *Another console, by its id*: fill in the fields below,
   then *Submit*. The integration waits up to 10 seconds for the console's
   state on the broker, and creates the entry with the console's name;
   nothing there, it says so and lets you correct the fields.

| Field | What to put |
|---|---|
| **Console id** | The console's 8 characters (0 to 9, a to f), from PlayGuard › *Console › Remote access › Console id*. |
| **Topic prefix** | `playguard`, unless `topic_prefix` in the console's `sync.conf` says otherwise. |

Each console is one entry and one device; the same console cannot be added
twice.

**A Lantern bridge.** Give the bridge an MQTT broker (its *Settings › MQTT
broker*, on the same broker as Home Assistant's). It then publishes under
`lantern-bridge/<its id>`, and shows up in *Settings › Devices & services ›
Discovered* like a console: confirm it. By hand: *Add integration › Boréale
for Nintendo Switch › A Lantern bridge*, and the topic prefix (`lantern-bridge`
unless its settings say otherwise); the first bridge on the broker not set up
yet is added. It is one entry and one device, known by the bridge's own id: if
its prefix changes, it follows by discovery, or *Reconfigure* gives it.

| Entity | What it is |
|---|---|
| **Status** | `ok`, `warn` or `fail`, the bridge's own health (sources reachable, recent scans, disk, index). |
| **Titles**, **Files to hash**, **Transfers**, **Errors**, **Sources down** | The library and the traffic, pushed with the state (every 30 seconds). |
| **Problems** | How many of the bridge's checks are not good (the bridge counts them). |
| **Journal** (event) | One event per line of the bridge's journal as it happens (`started`, `scan`, `source_down`, `source_up`, `update`, `settings`, `paired`, `pairing_refused`, `revoked`, `restored`), with `subject` and `detail`. Not kept: an automation reacts when it happens. |
| **Version**, **Reachable** | Diagnostics: the bridge's version, and whether it is on the broker (its last will). |
| **Rescan** (button) | Orders the bridge to read all its sources again now. |
| **Lantern bridge** (update) | The bridge's version, and `on` when the bridge's own check (daily, GitHub's latest release; it can be turned off in the bridge) found a newer one, with the release page. Nothing is installed from Home Assistant. |

Everything is unavailable while the bridge is off the broker, except
*Reachable*, which says so.

Four **repairs** (*Settings › Repairs*) say what needs a look, and go by
themselves once it is fixed: a source of the bridge does not answer (one repair
per source; *Fix* asks the bridge to read its sources again), its disk is
nearly full (a warning, an error when the index can no longer be written), the
bridge has been gone from the broker for ten minutes (a restart is not worth
one), and the bridge speaks a newer protocol than this integration reads.

## 🔧 Options and reconfiguration

*Settings › Devices & services › Boréale › ⚙ (Configure)*:

| Option | Default | What it does |
|---|---|---|
| **Replace the console's own Home Assistant device** | on | Turns the console's MQTT discovery off, so its entities are not there twice. Off: the console publishes its own device again (next to this one). The entry reloads when it changes. |
| **Keep the last values while the console sleeps** | on | While the console is offline (asleep, off, out of reach), its entities keep showing what it last said, controls included: a change made to one waits on the broker and is carried out when the console wakes up. Off: every entity but *Online* is unavailable then. |
| **Alert when PlayGuard stays closed (hours)** | 24 | Raises a repair once PlayGuard has been closed this long on a console that is on, as the agent notes it. 0: never. |
| **Notify an order refused later** | on | An order whose answer comes after its action returned (sent while the console slept, or waiting for PlayGuard's confirmation) and that the console refuses raises a notification, with the reason; the next order applied takes it away. A refusal that comes while the action still waits makes the action fail, whatever this option. |

*⋮ › Reconfigure* changes the **Topic prefix**, when `topic_prefix` in the
console's `sync.conf` changes. As when adding a console by hand, the console
must answer under the new prefix; the entry then reloads.

A console moved back to the prefix `playguard` is found again by discovery,
and its entry follows it (and reloads) once the console publishes a state
newer than the last one the entry read; a state left on the broker under the
former prefix does not move it back.

**Boréale's topic tree.** From the PlayGuard release that moves to it, the
console publishes under `boreale/<id>/` (its availability, `capabilities`,
system, icons) and `boreale/<id>/playguard/` (the rest), and clears its old
topics. An entry on the old tree listens to both, and follows the console at
its first message on the new one: nothing to do, the entities, their history
and the statistics stay. A prefix of one's own stays the same; only the tree
under it changes.
