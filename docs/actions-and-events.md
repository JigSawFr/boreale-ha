# Actions, events and automations

Back to the [README](../README.md).

## ⚡ Actions

Each action takes a **target**: consoles (devices), their entities, or an area,
floor or label that holds consoles (`device_id`, `entity_id`, `area_id`,
`floor_id`, `label_id`). It reaches every console the target designates, so
*15 minutes for every console* is one call; a target that designates none is
refused. A console that refuses does not keep the others from being reached,
and `apply_profile` checks the profile on all of them before changing any. Each
action sends a retained
order: when the console is asleep, it waits on the broker and is carried out
when the console wakes up. An order the console would refuse is refused at
once, with the reason (read-only mode, orders refused, timer writes off, an
unknown profile, a device that is not a loaded PlayGuard console).

An automation that loops cannot flood the broker and the console: the same value
sent again within a second is ignored (except bonus time, which adds up), and a
setting takes at most 5 orders in 10 seconds, the next ones failing with "This
setting just changed: wait a second…" (and a warning in the log).

While the console is online, the action (and a change made to an entity)
waits up to 10 seconds for its answer. Refused, it fails with the console's
reason (*Salon refused this order: the bedtime alarm is off.*), shown under the
control, and an automation sees the error. Applied, waiting for PlayGuard's
confirmation, or no answer in time: it returns; a refusal that comes later
raises a notification (option *Notify an order refused later*).

| Action | Fields | What it does |
|---|---|---|
| `boreale.set_limits` | `minutes` (0 to 1440; 1440 = no limit), `day` (`all`, the default, `today`, or `sun` … `sat`), or `week` (seven limits, Sunday first, in place of `minutes` and `day`) | Sets a day's limit, every day's, today's only, or the whole week's. |
| `boreale.update_daily_restrictions` | `day_of_week` (`monday` … `sunday`), `max_play_time` (0 to 1440; 1440 = no limit), `bedtime_start` and `bedtime_end` (both, or neither) | The fields of Home Assistant's own `nintendo_parental_controls.update_daily_restrictions` action: an automation written for one runs on the other with the device changed. Differences: a field left out stays as it is (the native action turns it off), and the bedtime is the console's, the same every day. |
| `boreale.add_bonus_time` | `minutes` (5 to 180, default 30) | Extra minutes today; the usual limit comes back tomorrow. |
| `boreale.apply_profile` | `profile` (its name in PlayGuard) | Applies the limits of a saved profile. |
| `boreale.stop_today` | | 0 minutes today; the usual limit comes back tomorrow. |
| `boreale.lock_now` | | Turns parental controls back on after a temporary unlock. |
| `boreale.sync_now` | | The console publishes everything again. |
| `boreale.request_report` | | The console saves a diagnostic report on its SD card, and publishes it when *Remote access* allows it (then in the device's diagnostics). |
| `boreale.get_play_time` | `period` (`today`, the default, or `week`) | Returns the play time as the action's response (*Response variable* in a script; for several consoles, `consoles` holds one answer each): today's (`date`, `minutes`, `games` with each one's `app_id`, `name`, `minutes`, `accounts`, `now_playing`, `limit_minutes`, `remaining_minutes`, `extra_minutes`, `blocked`, `blocked_by`, `bedtime`, `parental_controls`, `homebrew_minutes`, `activity`), or the last seven days' (`days`, `minutes`, `homebrew_minutes`, `games` with each one's `per_day`, `accounts`); the games come most played first. Sends nothing to the console. |

```yaml
actions:
  - action: boreale.add_bonus_time
    target:
      label_id: kids_consoles
    data:
      minutes: 15
  - action: boreale.get_play_time
    target:
      device_id: 0123456789abcdef0123456789abcdef
    data:
      period: week
    response_variable: week
  - action: notify.notify
    data:
      message: "{{ week.minutes }} minutes this week, {{ week.games[0].name }} first."
```

`set_limits`, `update_daily_restrictions`, `add_bonus_time`, `apply_profile` and `stop_today` need
*Orders may change the play timer*.

## 🔔 Events

The *Events* entity fires once per order the console handled, and once per
thing the console does on its own (sent by its agent, in a PlayGuard that has
them), with one of these event types:

| Event type | When |
|---|---|
| `command_applied` | The order was carried out. |
| `command_rejected` | The order was refused; `reason` says why (`policy_off`, `timer_writes_disabled`, `read_only`, `not_confirmed`, `out_of_range`, `no_such_profile` …, see PlayGuard's [protocol](https://github.com/boreale-labs/PlayGuard/blob/main/docs/sync-protocol.md)). |
| `command_waiting` | The order waits for PlayGuard (the agent keeps it until PlayGuard confirms it, under *Ask on the console*). |
| `play_started` | A game started (`game`, `app_id`). |
| `play_stopped` | The game stopped: closed, suspended, or another one started (`play_stopped` comes first). |
| `time_warning` | 10 minutes or fewer left of today's limit while a game is played (`minutes_left`); once, and again after extra time takes it back above 10. |
| `play_blocked` | Games are blocked: `blocked_by` is `limit` (the day's limit, or *No more play today*) or `bedtime`. |
| `time_added` | Extra time was given for today (`minutes`, the minutes just added; `extended_today_min`, the day's total). Worked out here from the console's state, which publishes no event for it. |

Attributes: `entity` (the order's entity), `payload` (its value), `reason`,
`rc` (the console's result code, `0x…`, when it answered), `source` (`app`
or `agent`), `ts` (when, POSIX time); and for what the console did on its
own, `app_id`, `game` (its name), `minutes_left`, `blocked_by`. The console
builds its state every 30 seconds while a game is played, so these come
within that. Events are not retained: one sent while
Home Assistant was away is not seen; *Last order* keeps the last result.

Each event is also fired on Home Assistant's event bus as `playguard_event`
(`device_id`, `console_id`, `event_type` and the attributes above), which the
**logbook** shows on the console's device: *Salon started Comet Kart
Racers*, *Salon refused Limit Monday: 5000: value out of range*.

## 🎯 Triggers and conditions

In the automation editor, *Add trigger* and *Add condition* offer the
console's own, under PlayGuard; their target is the console's device (or its
area, or the entity itself).

| Trigger | When |
|---|---|
| `boreale.game_started` | A game starts. |
| `boreale.game_stopped` | The game stops: closed, suspended, or another one started. |
| `boreale.time_running_out` | 10 minutes or fewer are left of today's limit while a game is played. |
| `boreale.time_added` | Extra time was given for today. |
| `boreale.games_blocked` | Games are blocked; `blocked_by`: `limit` (the day's limit, or *No more play today*), `bedtime`, or both (the default). |
| `boreale.order_refused` | The console refuses an order. |

The trigger's `trigger.to_state` is the *Events* entity's state, with the
event's attributes (`game`, `minutes_left`, `reason` …, see [events](#-events)).

| Condition | Passes when |
|---|---|
| `boreale.is_playing` | A game is played (*Now playing* names one). |
| `boreale.limit_reached` | Games are blocked (*Playing blocked* is on): today's limit is reached, or it is bedtime. |
| `boreale.parental_controls_on` | Parental controls are on, not unlocked for now. |

```yaml
triggers:
  - trigger: boreale.time_running_out
    target:
      device_id: 0123456789abcdef0123456789abcdef
conditions:
  - condition: boreale.is_playing
    target:
      device_id: 0123456789abcdef0123456789abcdef
    options:
      behavior: any
```

## 💬 Assist and AI assistants

Three intents: `PlayGuardPlayTime` (today's play time, the game played, what
is left of the limit), `PlayGuardAddTime` (`minutes`, 5 to 180: extra time
today) and `PlayGuardStopToday` (no more play today); each takes the
console's `name` when there are several. An assistant that uses Home
Assistant's LLM API (*Assist* in its settings) gets them as tools as soon as
one of the console's entities is exposed to it (*Settings › Voice assistants
› Expose*): "how long did they play today?", "give them 30 more minutes".
They answer in Home Assistant's language. Orders go through the same checks
as the actions, and a refusal is said.

Home Assistant's own Assist (without an LLM) needs the sentences, in
`custom_sentences/en/playguard.yaml` of the configuration folder:

```yaml
language: en
intents:
  PlayGuardPlayTime:
    data:
      - sentences:
          - "how long [did they play|have they played] [on the Switch] [today]"
          - "[how much] time left on the Switch"
  PlayGuardAddTime:
    data:
      - sentences:
          - "(give|add) {minutes} [more] minutes [on the Switch]"
  PlayGuardStopToday:
    data:
      - sentences:
          - "no more [Switch] games today"
lists:
  minutes:
    range:
      from: 5
      to: 180
      step: 5
```

## 🔄 Data updates

Nothing is polled: a console pushes over MQTT, and Home Assistant only
listens. (A Lantern bridge pushes its state the same way, every 30 seconds.)
A document that is too big (over 256 KiB, 1 MiB for the games list) or nested
too deep is ignored, the last good one stays; see [Securing the broker](https://github.com/boreale-labs/boreale-ha/blob/main/docs/broker-security.md).

- The console publishes its **state** when it changes, and every `poll_s`
  seconds for a fresh time stamp (30 by default, 10 to 300, in its
  `sync.conf`). While PlayGuard is closed, the agent reads the console every
  `poll_s` seconds.
- Everything but the events is **retained** on the broker: after a restart of
  Home Assistant, the last documents arrive at once, even from a sleeping
  console.
- **Availability** is the console's last will: a console that falls asleep or
  drops off the network is marked offline within about 45 seconds (keep-alive
  30 s). The integration logs it once when it goes, once when it is back.
- Today's **play log** (`activity`) comes with the state; a finished day
  (`activity/<date>`) at the first cycle after midnight, the console keeping
  the last 14. The **game names** and the **week** table come when PlayGuard
  itself runs (not the agent); *Play time this week* moves on without it, day
  by day, from the play log and the finished days (each account's time too,
  from an agent that reads it).
- **Last seen** is the time of the last document the console published while
  Home Assistant listened (its state comes every `poll_s` seconds while it is
  awake), else, after a restart, the time of its last state.
- **What is published** (the state's `link.publishes`): the entities of what
  PlayGuard stops publishing go at once; those of what it publishes again come
  back with a reload of the entry.
- **Statistics**: the finished days are imported 5 seconds after the last one
  arrives (they come in a burst); importing a day again replaces it.
- **Orders** are retained until the console handles them; it then clears
  them, publishes an event and its new state.
- **The integration's version**: at each set-up of a console's entry (so at
  each start of Home Assistant), and each time the agent comes back (or the
  broker, having lost its retained messages, hears it say it is online), the
  integration publishes its version and Home Assistant's, retained, on `playguard/<id>/integration`. PlayGuard
  shows it in *Remote access › Home Assistant* and, when it checks for
  updates, says in its notifications that a newer release of the integration
  is out, with what changed and the QR code that opens it in the Marketplace.
