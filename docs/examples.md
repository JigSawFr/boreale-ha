# Examples and blueprints

Back to the [README](../README.md).

## 💡 Examples

Entity ids depend on the console's name (here *Living room*): check them on
the device's page. The actions' device is picked in the UI; in YAML, it is the
device's id (on the device page, *⋮ › Device info*, or in the URL).

A notification when an order is refused:

```yaml
alias: PlayGuard order refused
triggers:
  - trigger: state
    entity_id: event.living_room_events
conditions:
  - condition: state
    entity_id: event.living_room_events
    attribute: event_type
    state: command_rejected
actions:
  - action: notify.notify
    data:
      message: >-
        PlayGuard refused {{ trigger.to_state.attributes.entity }}:
        {{ trigger.to_state.attributes.reason }}
```

Time is up: say so on the phone (not at bedtime, which blocks games too).

```yaml
alias: Switch time is up
triggers:
  - trigger: state
    entity_id: binary_sensor.living_room_playing_blocked
    to: "on"
conditions:
  - condition: state
    entity_id: binary_sensor.living_room_playing_blocked
    attribute: reason
    state: limit
actions:
  - action: notify.notify
    data:
      message: "No more Switch today: the limit is reached."
```

The holidays' limits from a calendar, the school week's after:

```yaml
alias: Holidays limits
triggers:
  - trigger: calendar
    event: start
    entity_id: calendar.school_holidays
  - trigger: calendar
    event: end
    entity_id: calendar.school_holidays
actions:
  - action: boreale.apply_profile
    data:
      device_id: 0123456789abcdef0123456789abcdef
      profile: "{{ 'Holidays' if trigger.event == 'start' else 'School week' }}"
```

Extra time for the chores done:

```yaml
alias: Chores done, 30 minutes more
triggers:
  - trigger: state
    entity_id: input_boolean.chores_done
    to: "on"
actions:
  - action: boreale.add_bonus_time
    data:
      device_id: 0123456789abcdef0123456789abcdef
      minutes: 30
  - action: input_boolean.turn_off
    target:
      entity_id: input_boolean.chores_done
```

A dashboard button for 30 minutes more:

```yaml
type: button
name: +30 min
icon: mdi:timer-plus-outline
tap_action:
  action: perform-action
  perform_action: button.press
  target:
    entity_id: button.living_room_extra_time_30_min
```

A family dashboard: today's play time and what is left, the game being
played, extra time in one tap, blocking all games, the last 14 days, and the
games played last (from *Games installed*). Change
`living_room` and `a1b2c3d4` (the console's id, *Settings › Devices &
services › PlayGuard*) to yours:

```yaml
type: vertical-stack
cards:
  - type: tile
    entity: sensor.living_room_play_time_today
  - type: tile
    entity: sensor.living_room_screen_time_remaining
  - type: tile
    entity: sensor.living_room_now_playing
  - type: grid
    columns: 3
    square: false
    cards:
      - type: button
        name: +15 min
        icon: mdi:timer-plus-outline
        tap_action:
          action: perform-action
          perform_action: button.press
          target:
            entity_id: button.living_room_extra_time_15_min
      - type: button
        name: +30 min
        icon: mdi:timer-plus-outline
        tap_action:
          action: perform-action
          perform_action: button.press
          target:
            entity_id: button.living_room_extra_time_30_min
      - type: button
        name: +1 h
        icon: mdi:timer-plus-outline
        tap_action:
          action: perform-action
          perform_action: button.press
          target:
            entity_id: button.living_room_extra_time_1_h
  - type: tile
    entity: switch.living_room_block_all_games
  - type: statistics-graph
    entities:
      - playguard:a1b2c3d4_play_time
    period: day
    days_to_show: 14
    stat_types:
      - mean
    chart_type: bar
  - type: markdown
    content: |-
      {%- set games = state_attr('sensor.living_room_games_installed', 'games') or [] -%}
      {%- for g in games[:5] %}
      - **{{ g.name }}** {{ (g.minutes or 0) // 60 }} h {{ '%02d' % ((g.minutes or 0) % 60) }}
      {%- endfor %}
```

A dashboard for a Lantern bridge: its health, the library and the traffic, the
sources that do not answer (shown only when there are some), the update, and a
button that reads the sources again. Change `shelf` to your bridge's name
(*Settings › Devices & services › Boréale*, the bridge's
device):

```yaml
type: vertical-stack
cards:
  - type: tile
    entity: sensor.shelf_status
  - type: grid
    columns: 3
    square: false
    cards:
      - type: tile
        entity: sensor.shelf_titles
      - type: tile
        entity: sensor.shelf_files_to_hash
      - type: tile
        entity: sensor.shelf_transfers
  - type: conditional
    conditions:
      - condition: numeric_state
        entity: sensor.shelf_sources_down
        above: 0
    card:
      type: tile
      entity: sensor.shelf_sources_down
      icon: mdi:alert-circle-outline
  - type: tile
    entity: update.shelf_lantern_bridge
  - type: button
    name: Rescan
    icon: mdi:folder-refresh-outline
    tap_action:
      action: perform-action
      perform_action: button.press
      target:
        entity_id: button.shelf_rescan
  - type: entities
    entities:
      - entity: sensor.shelf_errors
      - entity: sensor.shelf_version
      - entity: binary_sensor.shelf_reachable
```

## 📘 Blueprints

Ready-made automations: import one, then *Create automation* from it and pick
the console's entities and the phone (the Home Assistant app).

| Blueprint | What it does | Import |
|---|---|---|
| **Time is up, extra time from the notification** | When the day's limit is reached (not at bedtime), a notification on the phone with a button that gives extra time (*+15 min*, or what you set). | [![Import the time is up blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Ftime_is_up.yaml) |
| **A few minutes left, extra time from the notification** | When a game has 10 minutes left before the day's limit (the event *Play time almost over*), a notification on the phone with the game, the minutes left and a button that gives extra time. | [![Import the time warning blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Ftime_warning.yaml) |
| **Extra time when…** | Extra time when something happens: a helper turned on (the chores done), a button or a remote pressed, a tag scanned; then what you like (turn the helper off again). | [![Import the extra time blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fextra_time.yaml) |
| **Bedtime reminder** | A notification some minutes before *Bedtime*, while a game is played (or every day). | [![Import the bedtime reminder blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fbedtime_reminder.yaml) |
| **Still playing after bedtime** | When a game is played between *Bedtime* and *Wake-up time*: bedtime came with a game on, or one started in the night. For when the play timer is off, or the alarm only warns. | [![Import the still playing after bedtime blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fafter_bedtime.yaml) |
| **Play ends in X minutes** | A notification some minutes before play has to stop (the end of today's limit or bedtime, whichever comes first), with the game being played; when it is the limit, a button gives extra time. | [![Import the play ends blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Ftime_left.yaml) |
| **The console stopped answering** | When the console (or its agent) has been offline for a while (30 minutes, or what you set), during the hours you choose: a notification on the phone. | [![Import the console offline blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fconsole_offline.yaml) |
| **Evening summary** | Today's play time at a set time: the total, each child's (when the console read the accounts) and the games played the most; nothing on a day without play, unless you ask for it. | [![Import the evening summary blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fevening_summary.yaml) |
| **Weekly summary** | Once a week, the last seven days' play time and the games played the most. | [![Import the weekly summary blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fweekly_summary.yaml) |
| **Spoken announcement before play ends** | Some minutes before play has to stop (the end of today's limit or bedtime, whichever comes first), an Assist satellite says it out loud with the game being played, with an optional chime. You edit the message. | [![Import the spoken announcement blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fannounce.yaml) |
| **Another limit on days off and holidays** | On the days an entity says are free (a school holidays calendar, the *Workday* sensor, a schedule, a switch), the console's limit for today is set to what you choose early in the morning, and when the entity changes. Other days keep the console's weekly limits. | [![Import the days off blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fholidays.yaml) |
| **Lantern bridge: a source stopped answering** | When a source of a Lantern bridge has not answered for a while (5 minutes, or what you set), a notification on the phone with a button that asks the bridge to read its sources again. | [![Import the bridge source down blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fbridge_source_down.yaml) |
| **Lantern bridge: read again when a machine is back** | When the machine that holds your games turns on or is back on the network, the bridge reads its sources again after a minute (or what you set). | [![Import the bridge rescan when back blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fbridge_rescan_when_back.yaml) |
| **PlayShelf: a download finished, failed, or the queue is empty** | A notification on the phone when PlayShelf finishes a download (with the game's title), when one fails (with the reason), or when its queue is empty; you choose which. | [![Import the PlayShelf downloads blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fshelf_download_done.yaml) |

The ones that give extra time, and the one that sets a limit on days off, need *Orders may change the play timer* on the
console. Their notifications and the spoken announcement are in English: change the text in the
automation (*Time is up*'s message is one of its inputs), or the blueprint's
copy in `blueprints/automation/boreale/`.

A ready-made dashboard (today, extra time, bedtime and the last 14 days, in
sections) is in [`dashboards/boreale.yaml`](../dashboards/boreale.yaml): paste it
in a dashboard's raw configuration editor and change the console's name.

## 🏡 Use cases

- See at a glance how long the children played today and what is left, on
  the family dashboard or a phone.
- Give extra time, stop play for today or lock the console from the sofa or
  from work, without picking up the console or the PIN.
- Switch between a school-week and a holidays profile from a calendar, or
  set the weekend limits on Friday evening.
- Reward chores or homework with extra time, through a button or a helper.
- Get told when the time is up, when an order is refused, or when the
  console has been on past bedtime.
- Keep months of play history, per day and per game, in a *Statistics graph*
  card, long after the console forgot them.
