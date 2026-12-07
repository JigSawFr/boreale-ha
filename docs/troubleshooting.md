# Limits, troubleshooting and removal

Back to the [README](../README.md).

## 🚧 Known limitations

- PlayGuard runs on a console with custom firmware (Atmosphère); there is
  none for the Nintendo Switch 2.
- Some things are never possible from Home Assistant, by PlayGuard's design:
  reading, setting or changing the PIN, deleting parental controls, unlinking
  the phone app.
- While the console is offline, a control shows its last value until the
  console wakes up and carries out what was changed (the order waits on the
  broker). Under *Ask
  on the console*, an order also waits for someone to confirm it on the
  console (event `command_waiting`); under *Refuse them*, nothing is applied.
- Without *Orders may change the play timer*, the limits, bedtime, extra time,
  blocking all games and the profiles are refused (the console's own device
  hides these entities instead).
- Only the default prefixes are discovered (`playguard`, and `boreale` on
  Boréale's tree); a console under another prefix is added by hand.
- *Now playing* is unknown while PlayGuard is open (and filled by the agent
  otherwise); the week and the game names need PlayGuard itself to have run.
- The statistics only have the finished days the console still held (the
  last 14) once the integration was set up. Each account's come from
  PlayGuard's week (its last 7 days, PlayGuard itself must have run): a week
  without PlayGuard leaves a gap.
- The entity ids may differ from those of the console's own MQTT device.

## 🩺 Troubleshooting

<details>
<summary>No PlayGuard console in <em>Discovered</em></summary>

The console publishes nothing on the broker Home Assistant uses, or under
another prefix. On the console, *Console › Remote access › Status* must
read *Online* (PlayGuard open, or its agent running), with the same broker as
Home Assistant's MQTT integration. A prefix other than `playguard` (or
`boreale`, on Boréale's tree) is never discovered: add the console by hand,
where it is listed (a prefix of one or two levels) or added by its id.
</details>

<details>
<summary>"This console has published nothing on the broker under this prefix."</summary>

When adding by hand or reconfiguring, no state came from that console id
under that prefix. Check the id (*Remote access › Console id*: the emuMMC's
differs from the sysMMC's), the prefix (`topic_prefix` in `sync.conf`), and
that the console's link was online at least once on this broker.
</details>

<details>
<summary>"The MQTT integration is not set up yet"</summary>

PlayGuard talks to Home Assistant through the MQTT integration: set it up
first, on the same broker as the console, then add PlayGuard.
</details>

<details>
<summary>Every entity is unavailable</summary>

The console is offline (*Online* is off): asleep, turned off, out of Wi-Fi,
or PlayGuard closed without its agent. The entities come back when it is
online again. Orders sent through the actions meanwhile wait on the broker.
</details>

<details>
<summary>"Orders may not change the play timer …" / "The console refuses orders …" / "PlayGuard is in read-only mode on this console …"</summary>

The console would refuse the order, so Home Assistant does not send it. Turn
on *Orders may change the play timer*, or set *Orders received* to something
other than *Refuse them*, in PlayGuard › *Console › Remote access*.
Read-only mode means a firmware PlayGuard does not support yet: update
PlayGuard.
</details>

<details>
<summary>An order is sent but nothing happens</summary>

Under *Ask on the console*, PlayGuard asks on the console before carrying it
out (event `command_waiting` when the agent keeps it). A sleeping console
carries it out when it wakes up. *Last order* and the *Events* entity say
what became of it; a refusal then raises a notification.
</details>

<details>
<summary>Repair: "… publishes its own Home Assistant device again"</summary>

The console's own MQTT device is back next to this integration's, so every
entity is there twice. The repair asks the console again to turn it off. If
it comes back, update PlayGuard, or turn off *Create the device in Home
Assistant (MQTT discovery)* in PlayGuard › *Console › Remote access*. To
keep the console's own device instead, turn off the option *Replace the
console's own Home Assistant device*.
</details>

<details>
<summary>Repair: "… a function is back on"</summary>

The console had a function off (the play timer, the week's limit or the
eye-care breaks), so the integration disabled the sensors that showed nothing.
The function is on again: pick *Enable them* or *Leave them disabled*. Either
way you are not asked again for these sensors, and the integration never
disables one you enabled yourself.
</details>

<details>
<summary>Repair: "… runs an older PlayGuard agent"</summary>

PlayGuard was updated on the console, but its agent was not: the offer to
update it at start-up was put off. Update it in PlayGuard › *Console ›
Optional modules › Link agent*. The repair goes once both versions match.
</details>

<details>
<summary>Repair: "PlayGuard has been closed on … for N h"</summary>

The console is on but PlayGuard has not been open for the delay set in the
options (*Alert when PlayGuard stays closed*, 24 hours by default): only its
agent works meanwhile. Open PlayGuard on the console. The repair goes once it
is open, or when the delay is raised or set to 0.
</details>

<details>
<summary>Repair: "… speaks a newer PlayGuard protocol"</summary>

The console's PlayGuard is newer than this integration: update it
(*Settings › Updates*). Until then, a document of that newer schema is not read:
its entities keep what the last document it knew said (or stay unknown), no
entity is removed, no statistic is imported from it, and an action does not
wait for the answer to its order (the order stays on the broker).
</details>

<details>
<summary>Repair: "… refuses Home Assistant's orders" / "… does not let orders change the play timer" / "PlayGuard is read-only on …"</summary>

An order was refused because of a setting on the console (here, before
sending it, or by the console). The repair says which setting to change in
PlayGuard › *Console › Remote access*, or to update PlayGuard; it goes away
by itself once the console's state shows the change.
</details>

<details>
<summary>The statistics graph is empty</summary>

The statistics need the recorder (on by default), and only hold finished
days: the first appears after the console's first cycle past midnight. Pick
the statistic `playguard:<console id>_play_time` (or a game's, or an
account's) in a
*Statistics graph* card.
</details>

For anything else, download the diagnostics (*Settings › Devices & services
› PlayGuard › ⋮ › Download diagnostics*: the console's last documents and
report, names left out) and open an
[issue](https://github.com/boreale-labs/boreale-ha/issues).

## 🧹 Removal

1. *Settings › Devices & services › Boréale*, then for each console *⋮ ›
   Delete*. Removing a console's entry asks the console to publish its own
   Home Assistant device again (a sleeping console does it when it wakes up),
   and clears the integration's version on the broker (PlayGuard no longer
   warns of its releases); to do without the console's own device, turn off
   *Create the device in Home Assistant* in PlayGuard.
2. *Settings › Marketplace › Boréale › ⋮ › Uninstall*
   (deleting the last console's entry offers it too); by hand: delete
   `custom_components/boreale`. Restart Home Assistant.
3. The long-term statistics stay in the recorder: delete them in *Settings ›
   Tools › Statistics* if you do not want them any more.

Nothing else is left on the broker: the console clears each order once
handled. To stop the console publishing at all, turn *Remote link* off in
PlayGuard.

## 📡 What it does on the broker

It reads `playguard/<id>/state`, `system`, `games`, `availability`, `activity`,
`activity/<date>`, `names`, `week`, `event`, `report` and `icon/+`, and publishes the
same retained scalar orders as the native entities on
`playguard/<id>/<entity>/set` (the console clears each one once handled), and
its version, retained, on `playguard/<id>/integration`. On Boréale's tree, the
console's own topics (`availability`, `capabilities`, `system`, `icon/+`,
`integration`) are under `boreale/<id>/`, the rest under
`boreale/<id>/playguard/`. Outside the broker, it reads PlayGuard's latest
release on `api.github.com` (the *PlayGuard* update entity). Adding a console by
hand listens to `+/+/state`, `+/+/+/state` and `+/+/+/+/state` for a few
seconds, to list the consoles there. Every document carries a `schema` (none is 1): one newer than
the integration's is not read (a repair says so), a field it does not know is
skipped. The contract is PlayGuard's
[`docs/sync-protocol.md`](https://github.com/boreale-labs/PlayGuard/blob/main/docs/sync-protocol.md).

**Documents are bounded.** A retained document heavier than 256 KiB (1 MiB for
the games list, the one that grows with the library) or nested deeper than 32
levels is not read: the integration keeps the last good one and logs a warning
the first time (then at debug level), so a broker client gone wrong cannot
exhaust Home Assistant's memory. A console's own documents are far below both.

**What the broker protects.** Anyone who can publish on a console's topics can
send it an order or make up its state: the broker decides who may. Refuse
anonymous clients, use TLS, let Home Assistant write only the `…/set` orders
and its version, and the console only its own tree. A ready-to-copy Mosquitto
`acl_file` is in [Securing the broker](https://github.com/boreale-labs/boreale-ha/blob/main/docs/broker-security.md).
