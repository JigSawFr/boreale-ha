# Exemples et blueprints

Retour au [README](../../README.fr.md).

## 💡 Exemples

Les identifiants d'entités dépendent du nom de la console (ici *Living room*) :
vérifiez-les sur la page de l'appareil. L'appareil des actions se choisit dans
l'interface ; en YAML, c'est l'identifiant de l'appareil (sur la page de
l'appareil, *⋮ › Informations sur l'appareil*, ou dans l'URL).

Une notification quand un ordre est refusé :

```yaml
alias: Ordre PlayGuard refusé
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
        PlayGuard a refusé {{ trigger.to_state.attributes.entity }} :
        {{ trigger.to_state.attributes.reason }}
```

Le temps est écoulé : le dire sur le téléphone (pas à l'heure du coucher, qui bloque aussi les jeux).

```yaml
alias: Temps de Switch écoulé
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
      message: "Plus de Switch aujourd'hui : la limite est atteinte."
```

Les limites des vacances depuis un calendrier, celles de la semaine scolaire
ensuite :

```yaml
alias: Limites des vacances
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
      profile: "{{ 'Vacances' if trigger.event == 'start' else 'Semaine scolaire' }}"
```

Du temps en plus pour les tâches faites :

```yaml
alias: Tâches faites, 30 minutes de plus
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

Un bouton de tableau de bord pour 30 minutes de plus :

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

Un tableau de bord familial : le temps de jeu du jour et ce qui reste, le jeu
en cours, du temps en plus d'un geste, le blocage de tous les jeux, les 14
derniers jours, et les derniers jeux joués (depuis *Jeux installés*).
Remplacez `living_room` et `a1b2c3d4` (l'identifiant de la
console, *Paramètres › Appareils et services › Boréale*) par les vôtres :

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

Un tableau de bord pour un pont Lantern : sa santé, la bibliothèque et le
trafic, les sources qui ne répondent pas (affichées seulement s'il y en a), la
mise à jour, et un bouton qui relit les sources. Remplacez `shelf` par le nom
de votre pont (*Paramètres › Appareils et services › Boréale*, l'appareil du pont) :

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

Des automatisations toutes prêtes : importez-en une, puis *Créer une
automatisation* depuis elle et choisissez les entités de la console et le
téléphone (l'application Home Assistant).

| Blueprint | Ce qu'il fait | Importer |
|---|---|---|
| **Time is up, extra time from the notification** | Quand la limite du jour est atteinte (pas à l'heure du coucher), une notification sur le téléphone avec un bouton qui donne du temps en plus (*+15 min*, ou ce que vous choisissez). | [![Importer le blueprint de fin de temps](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Ftime_is_up.yaml) |
| **A few minutes left, extra time from the notification** | Quand il reste 10 minutes de jeu avant la limite du jour (l'événement *Temps de jeu bientôt écoulé*), une notification sur le téléphone avec le jeu, les minutes restantes et un bouton qui donne du temps en plus. | [![Importer le blueprint des dernières minutes](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Ftime_warning.yaml) |
| **Extra time when…** | Du temps en plus quand quelque chose arrive : une entrée activée (les tâches faites), un bouton ou une télécommande pressés, un tag scanné ; puis ce que vous voulez (désactiver l'entrée). | [![Importer le blueprint de temps en plus](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fextra_time.yaml) |
| **Bedtime reminder** | Une notification quelques minutes avant *Coucher*, pendant qu'un jeu est joué (ou chaque jour). | [![Importer le blueprint de rappel du coucher](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fbedtime_reminder.yaml) |
| **Still playing after bedtime** | Quand un jeu est joué entre *Coucher* et *Lever* : le coucher est arrivé avec un jeu en cours, ou un jeu a été lancé dans la nuit. Pour quand le minuteur de jeu est désactivé, ou que l'alarme ne fait que prévenir. | [![Importer le blueprint still playing after bedtime](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fafter_bedtime.yaml) |
| **Play ends in X minutes** | Une notification quelques minutes avant que le jeu doive s'arrêter (la fin de la limite du jour ou le coucher, le premier des deux), avec le jeu en cours ; quand c'est la limite, un bouton donne du temps en plus. | [![Importer le blueprint de fin de jeu](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Ftime_left.yaml) |
| **The console stopped answering** | Quand la console (ou son agent) est hors ligne depuis un moment (30 minutes, ou ce que vous réglez), pendant les heures que vous choisissez : une notification sur le téléphone. | [![Importer le blueprint de console hors ligne](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fconsole_offline.yaml) |
| **Evening summary** | Le temps de jeu du jour à une heure fixe : le total, celui de chaque enfant (quand la console a lu les comptes) et les jeux les plus joués ; rien un jour sans jeu, sauf si vous le demandez. | [![Importer le blueprint evening summary](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fevening_summary.yaml) |
| **Weekly summary** | Une fois par semaine, le temps de jeu des sept derniers jours et les jeux les plus joués. | [![Importer le blueprint de résumé de la semaine](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fweekly_summary.yaml) |
| **Annonce vocale avant la fin du jeu** | Quelques minutes avant que le jeu doive s'arrêter (fin de la limite du jour ou coucher, le premier des deux), un satellite Assist le dit à voix haute avec le jeu en cours, avec un carillon en option. Le message se modifie. | [![Importer le blueprint d'annonce vocale](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fannounce.yaml) |
| **Une autre limite les jours fériés et les vacances** | Les jours qu'une entité déclare libres (calendrier des vacances scolaires, capteur *Jour ouvré*, planning, interrupteur), la limite du jour de la console prend la valeur choisie tôt le matin, et quand l'entité change. Les autres jours gardent les limites de la semaine de la console. | [![Importer le blueprint des jours libres](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fholidays.yaml) |
| **Pont Lantern : une source ne répond plus** | Quand une source d'un pont Lantern ne répond pas depuis un moment (5 minutes, ou ce que vous réglez), une notification sur le téléphone avec un bouton qui demande au pont de relire ses sources. | [![Importer le blueprint de source du pont hors service](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fbridge_source_down.yaml) |
| **Pont Lantern : relire quand une machine revient** | Quand la machine qui contient vos jeux s'allume ou revient sur le réseau, le pont relit ses sources au bout d'une minute (ou ce que vous réglez). | [![Importer le blueprint de relecture au retour d'une machine](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fbridge_rescan_when_back.yaml) |
| **PlayShelf : un téléchargement terminé, en échec, ou la file vide** | Une notification sur le téléphone quand PlayShelf termine un téléchargement (avec le titre du jeu), qu'un échoue (avec la raison) ou que sa file est vide ; vous choisissez lesquels. | [![Importer le blueprint des téléchargements PlayShelf](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fboreale-labs%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fshelf_download_done.yaml) |

Ceux qui donnent du temps en plus, et celui qui règle une limite les jours libres, demandent *Les ordres peuvent changer le
temps de jeu* activé sur la console. Leurs notifications et l'annonce vocale sont en anglais :
changez le texte dans l'automatisation (le message de *Time is up* est l'une
de ses entrées), ou dans la copie du blueprint dans
`blueprints/automation/boreale/`.

Un tableau de bord tout prêt (aujourd'hui, temps en plus, coucher et les
14 derniers jours, en sections) est dans
[`dashboards/boreale.yaml`](../../dashboards/boreale.yaml) : collez-le dans l'éditeur
de configuration brute d'un tableau de bord et changez le nom de la console.

## 🏡 Cas d'usage

- Voir d'un coup d'œil combien de temps les enfants ont joué aujourd'hui et ce
  qui reste, sur le tableau de bord familial ou un téléphone.
- Donner du temps en plus, arrêter le jeu pour aujourd'hui ou bloquer tous
  les jeux depuis le canapé ou le travail, sans prendre la console ni le code PIN.
- Passer d'un profil semaine scolaire à un profil vacances depuis un calendrier,
  ou régler les limites du week-end le vendredi soir.
- Récompenser les tâches ménagères ou les devoirs par du temps en plus, avec un
  bouton ou une entrée.
- Être prévenu quand le temps est écoulé, quand un ordre est refusé, ou quand la
  console est restée allumée après l'heure du coucher.
- Garder des mois d'historique de jeu, par jour et par jeu, dans une carte
  *Graphique des statistiques*, longtemps après que la console les a oubliés.
