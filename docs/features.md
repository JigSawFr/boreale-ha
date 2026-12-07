# Features in detail

Back to the [README](../README.md).

## ✨ Features

The console works with Home Assistant **without** this integration: it
publishes Home Assistant's MQTT discovery itself. The integration adds:

- **Found by itself**: every console that publishes on the broker is offered
  for set-up, no id to type.
- **The same entities** as the console's own MQTT device (names, units,
  options), replacing it (no duplicates; turn it back on in the options),
  plus **Online**, **Agent running**, **Last seen**, **Play time this week**,
  **Play ends**, **Activity**, **Homebrews**, **Forwarders** and **Homebrew
  notifications**, the **Play sessions** calendar, the **Current app icon**, the **Console** media player and a **PlayGuard** update
  entity (the console's version against PlayGuard's latest release).
- **Game names** on *Now playing*, and each game's time today and this week as
  attributes; every game on *Games installed* (`games`), with its play time:
  one entity for the games, not one per game.
- **Each account's play time** (each child's): a sensor for today and one
  for this week per account, named after the account on the console, and
  both as attributes of the console's play time.
- **Long-term statistics**: every finished day's total, each game's and each
  account's, imported into the recorder (`playguard:<console id>_play_time`,
  `playguard:<console id>_game_<application id>`,
  `playguard:<console id>_account_<account id>`), for months of history in a
  *Statistics graph* card.
- **Orders while the console sleeps**: its entities keep their last values
  (*Online* says it is gone), and a change made to a control or an action
  waits on the broker and is carried out when the console wakes up.
  An order that adds or presses (extra time, no more play today, lock now,
  sync now, export a report) says when it was sent: if it waited longer than
  the agent's delay (30 minutes by default, `order_ttl_min` in its
  `sync.conf`), the agent drops it and the integration says so (*the order
  waited too long and was dropped*). Settings (limits, bedtime, switches,
  profile) and unlocking stay retained as long as they stand.
- **Actions**: `set_limits`, `update_daily_restrictions`, `add_bonus_time`, `apply_profile`, `stop_today`,
  `lock_now`, `sync_now`, `request_report`, `get_play_time`.
- An **event entity** for every order handled (applied, refused with the
  reason, waiting for PlayGuard's confirmation), for automations.
- **Triggers and conditions** of its own in the automation editor: a game
  started or stopped, time running out, games blocked, an order refused; a
  game played, the limit reached, parental controls on.
- **Assist and AI assistants**: today's play time, extra time, no more play
  today, by voice or chat; `get_play_time` returns the day's or the week's
  play time to a script.
- An order the console would refuse (read-only mode, orders off, timer writes
  not allowed) is refused here, with the reason.
- **The console's answer**: an order the console refuses makes its action
  fail, with the console's reason; one refused later (sent while it slept, or
  waiting for PlayGuard) raises a notification.
- **In 14 languages**: English, French, German, Spanish (Spain and Latin
  America), Italian, Japanese, Korean, Dutch, Portuguese (Portugal and Brazil),
  Russian, Chinese (Simplified and Traditional), with the console's own labels.
- **Repairs** when you need to act (a setting on the console that refuses
  the orders included; each one links to its [explanation](https://ha.boreale.dev/repairs/), in Home Assistant's language), **diagnostics** with the console's last state and its
  last diagnostic report, PlayShelf's state when it is announced, names left out (on the entry and on the device), and
  the console's events in the **logbook**.
- **Blueprints**, ready-made automations: time is up or almost up with extra
  time from the notification, extra time when a helper turns on, a bedtime
  reminder, still playing after bedtime, an evening and a weekly summary.
