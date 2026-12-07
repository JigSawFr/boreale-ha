# Actions, événements et automatisations

Retour au [README](../../README.fr.md).

## ⚡ Actions

Chaque action prend une **cible** : des consoles (appareils), leurs entités, ou
une zone, un étage ou une étiquette qui en contient (`device_id`, `entity_id`,
`area_id`, `floor_id`, `label_id`). Elle atteint toutes les consoles désignées,
donc « 15 minutes pour toutes les consoles » tient en un appel ; une cible qui
n'en désigne aucune est refusée. Une console qui refuse n'empêche pas d'atteindre
les autres, et `apply_profile` vérifie le profil sur toutes avant d'en changer
une. Chaque action envoie un
ordre retenu : quand la console est en veille, il attend sur le broker et est
exécuté quand elle sort de veille. Un ordre que la console refuserait est refusé
aussitôt, avec la raison (mode lecture seule, ordres refusés, écriture du
minuteur désactivée, profil inconnu, appareil qui n'est pas une console
PlayGuard chargée).

Une automatisation qui boucle ne peut pas inonder le broker ni la console : la
même valeur renvoyée dans la seconde est ignorée (sauf le temps bonus, qui
s'additionne), et un réglage reçoit au plus 5 ordres en 10 secondes, les
suivants échouant avec « Ce réglage vient de changer : attendez une seconde… »
(et un avertissement dans le journal).

Tant que la console est en ligne, l'action (et un changement fait sur une
entité) attend sa réponse jusqu'à 10 secondes. Refusé, elle échoue avec la
raison de la console (*Salon a refusé cet ordre : l'alarme du coucher est
désactivée.*), affichée sous le contrôle, et une automatisation voit l'erreur.
Exécuté, en attente de la confirmation de PlayGuard, ou sans réponse à temps :
elle se termine ; un refus qui arrive plus tard crée une notification (option
*Notifier un ordre refusé plus tard*).

| Action | Champs | Ce qu'elle fait |
|---|---|---|
| `boreale.set_limits` | `minutes` (0 à 1440 ; 1440 = pas de limite), `day` (`all`, par défaut, `today`, ou `sun` … `sat`), ou `week` (sept limites, dimanche d'abord, à la place de `minutes` et `day`) | Règle la limite d'un jour, de tous les jours, d'aujourd'hui seulement, ou de toute la semaine. |
| `boreale.update_daily_restrictions` | `day_of_week` (`monday` … `sunday`), `max_play_time` (0 à 1440 ; 1440 = pas de limite), `bedtime_start` et `bedtime_end` (les deux, ou aucun) | Les champs de l'action `nintendo_parental_controls.update_daily_restrictions` de Home Assistant : une automatisation écrite pour l'une tourne sur l'autre en changeant l'appareil. Différences : un champ omis reste inchangé (l'action native le désactive), et le coucher est celui de la console, le même chaque jour. |
| `boreale.add_bonus_time` | `minutes` (5 à 180, 30 par défaut) | Des minutes en plus aujourd'hui ; la limite habituelle revient demain. |
| `boreale.apply_profile` | `profile` (son nom dans PlayGuard) | Applique les limites d'un profil enregistré. |
| `boreale.stop_today` | | 0 minute aujourd'hui ; la limite habituelle revient demain. |
| `boreale.lock_now` | | Réactive le contrôle parental après un déverrouillage temporaire. |
| `boreale.sync_now` | | La console republie tout. |
| `boreale.request_report` | | La console enregistre un rapport de diagnostic sur sa carte SD, et le publie quand *Accès à distance* le permet (il est alors dans les diagnostics de l'appareil). |
| `boreale.get_play_time` | `period` (`today`, par défaut, ou `week`) | Renvoie le temps de jeu comme réponse de l'action (*Variable de réponse* dans un script) : celui du jour (`date`, `minutes`, `games` avec pour chacun `app_id`, `name`, `minutes`, `accounts`, `now_playing`, `limit_minutes`, `remaining_minutes`, `extra_minutes`, `blocked`, `blocked_by`, `bedtime`, `parental_controls`, `homebrew_minutes`, `activity`), ou celui des sept derniers jours (`days`, `minutes`, `homebrew_minutes`, `games` avec pour chacun `per_day`, `accounts`) ; les jeux viennent du plus joué au moins joué. N'envoie rien à la console. |

```yaml
actions:
  - action: boreale.add_bonus_time
    target:
      label_id: consoles_enfants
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
      message: "{{ week.minutes }} minutes cette semaine, {{ week.games[0].name }} en tête."
```

`set_limits`, `update_daily_restrictions`, `add_bonus_time`, `apply_profile` et `stop_today` demandent
*Les ordres peuvent changer le temps de jeu*.

## 🔔 Événements

L'entité *Événements* se déclenche une fois par ordre traité par la console,
et une fois par chose que la console fait d'elle-même (envoyée par son agent,
dans un PlayGuard qui les a), avec l'un de ces types d'événements :

| Type d'événement | Quand |
|---|---|
| `command_applied` | L'ordre a été exécuté. |
| `command_rejected` | L'ordre a été refusé ; `reason` dit pourquoi (`policy_off`, `timer_writes_disabled`, `read_only`, `not_confirmed`, `out_of_range`, `no_such_profile`…, voir le [protocole](https://github.com/boreale-labs/PlayGuard/blob/main/docs/sync-protocol.md) de PlayGuard, en anglais). |
| `command_waiting` | L'ordre attend PlayGuard (l'agent le garde jusqu'à ce que PlayGuard le confirme, avec *Demander sur la console*). |
| `play_started` | Un jeu est lancé (`game`, `app_id`). |
| `play_stopped` | Le jeu s'arrête : fermé, suspendu, ou un autre lancé (`play_stopped` vient d'abord). |
| `time_warning` | 10 minutes ou moins restantes sur la limite du jour pendant une partie (`minutes_left`) ; une fois, puis de nouveau quand du temps en plus la fait repasser au-dessus de 10. |
| `play_blocked` | Les jeux sont bloqués : `blocked_by` vaut `limit` (la limite du jour, ou *Fin du jeu pour aujourd'hui*) ou `bedtime` (le coucher). |
| `time_added` | Du temps en plus a été accordé pour aujourd'hui (`minutes`, les minutes qui viennent d'être ajoutées ; `extended_today_min`, le total du jour). Déduit ici de l'état de la console, qui ne publie pas d'événement pour cela. |

Attributs : `entity` (l'entité de l'ordre), `payload` (sa valeur), `reason`,
`rc` (le code de résultat de la console, `0x…`, quand elle a répondu), `source`
(`app` ou `agent`), `ts` (quand, en temps POSIX) ; et pour ce que la console a
fait d'elle-même, `app_id`, `game` (son nom), `minutes_left`, `blocked_by`. La
console construit son état toutes les 30 secondes pendant une partie : ils
arrivent dans ce délai. Les événements ne sont pas
retenus : un événement envoyé pendant que Home Assistant était absent n'est pas
vu ; *Dernier ordre* garde le dernier résultat.

Chaque événement est aussi émis sur le bus d'événements de Home Assistant sous
le nom `playguard_event` (`device_id`, `console_id`, `event_type` et les
attributs ci-dessus), que le **journal** affiche sur l'appareil de la console :
*Salon a lancé Comet Kart Racers*, *Salon a refusé Limite lundi : 5000 :
valeur hors limites*.

## 🎯 Déclencheurs et conditions

Dans l'éditeur d'automatisations, *Ajouter un déclencheur* et *Ajouter une
condition* proposent ceux de la console, sous PlayGuard ; leur cible est
l'appareil de la console (ou sa pièce, ou l'entité elle-même).

| Déclencheur | Quand |
|---|---|
| `boreale.game_started` | Un jeu démarre. |
| `boreale.game_stopped` | Le jeu s'arrête : fermé, suspendu, ou un autre lancé. |
| `boreale.time_running_out` | Il reste 10 minutes ou moins de la limite du jour pendant qu'un jeu est lancé. |
| `boreale.time_added` | Du temps en plus a été accordé pour aujourd'hui. |
| `boreale.games_blocked` | Les jeux sont bloqués ; `blocked_by` : `limit` (la limite du jour, ou *Fin du jeu pour aujourd'hui*), `bedtime`, ou les deux (par défaut). |
| `boreale.order_refused` | La console refuse un ordre. |

Le `trigger.to_state` du déclencheur est l'état de l'entité *Événements*, avec
les attributs de l'événement (`game`, `minutes_left`, `reason`…, voir
[événements](#-événements)).

| Condition | Remplie quand |
|---|---|
| `boreale.is_playing` | Un jeu est lancé (*Jeu en cours* en nomme un). |
| `boreale.limit_reached` | Les jeux sont bloqués (*Jeu bloqué* est activé) : la limite du jour est atteinte, ou c'est l'heure du coucher. |
| `boreale.parental_controls_on` | Le contrôle parental est activé, pas déverrouillé pour le moment. |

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

## 💬 Assist et assistants IA

Trois intents : `PlayGuardPlayTime` (le temps de jeu du jour, le jeu en cours,
ce qu'il reste de la limite), `PlayGuardAddTime` (`minutes`, 5 à 180 : du
temps en plus aujourd'hui) et `PlayGuardStopToday` (plus de jeu aujourd'hui) ;
chacun prend le `name` de la console quand il y en a plusieurs. Un assistant
qui utilise l'API LLM de Home Assistant (*Assist* dans ses réglages) les
reçoit comme outils dès qu'une entité de la console lui est exposée
(*Paramètres › Assistants vocaux › Exposer*) : « combien de temps ont-ils joué
aujourd'hui ? », « donne-leur 30 minutes de plus ». Ils répondent dans la
langue de Home Assistant. Les ordres passent par les mêmes vérifications que
les actions, et un refus est dit.

L'Assist de Home Assistant (sans LLM) a besoin des phrases, dans
`custom_sentences/fr/playguard.yaml` du dossier de configuration :

```yaml
language: fr
intents:
  PlayGuardPlayTime:
    data:
      - sentences:
          - "combien de temps [ont-ils|a-t-il|a-t-elle] joué [à la Switch] [aujourd'hui]"
          - "combien de temps reste-t-il [sur la Switch]"
  PlayGuardAddTime:
    data:
      - sentences:
          - "(donne|ajoute) {minutes} minutes [de plus] [sur la Switch]"
  PlayGuardStopToday:
    data:
      - sentences:
          - "plus de [jeux|Switch] aujourd'hui"
lists:
  minutes:
    range:
      from: 5
      to: 180
      step: 5
```

## 🔄 Mise à jour des données

Rien n'est interrogé : une console pousse par MQTT, et Home Assistant ne fait
qu'écouter. (Le pont Lantern fait exception : il est lu toutes les 60 secondes en
HTTP.)
Un document trop gros (plus de 256 Kio, 1 Mio pour la liste des jeux) ou trop imbriqué est ignoré, le dernier bon reste ; voir [Securing the broker](https://github.com/boreale-labs/boreale-ha/blob/main/docs/broker-security.md).

- La console publie son **état** quand il change, et toutes les `poll_s`
  secondes pour un horodatage frais (30 par défaut, de 10 à 300, dans son
  `sync.conf`). Quand PlayGuard est fermé, l'agent lit la console toutes les
  `poll_s` secondes.
- Tout sauf les événements est **retenu** sur le broker : après un redémarrage
  de Home Assistant, les derniers documents arrivent aussitôt, même d'une
  console en veille.
- La **disponibilité** est le message de testament de la console : une console
  qui se met en veille ou quitte le réseau est marquée hors ligne en
  45 secondes environ (keep-alive de 30 s). L'intégration le journalise une
  fois quand elle part, une fois quand elle revient.
- Le **journal de jeu** du jour (`activity`) arrive avec l'état ; une journée
  terminée (`activity/<date>`) au premier cycle après minuit, la console
  gardant les 14 dernières. Les **noms des jeux** et le tableau de la **semaine**
  arrivent quand PlayGuard lui-même tourne (pas l'agent) ; *Temps de jeu cette
  semaine* avance sans lui, jour après jour, avec le journal de jeu et les
  journées terminées (le temps de chaque compte aussi, avec un agent qui le
  lit).
- **Vu pour la dernière fois** est l'heure du dernier document publié par la
  console pendant que Home Assistant écoutait (son état arrive toutes les
  `poll_s` secondes tant qu'elle est réveillée), sinon, après un redémarrage,
  l'heure de son dernier état.
- **Ce qui est publié** (le `link.publishes` de l'état) : les entités de ce que
  PlayGuard cesse de publier partent aussitôt ; celles de ce qu'il publie de
  nouveau reviennent avec un rechargement de l'entrée.
- **Statistiques** : les journées terminées sont importées 5 secondes après
  l'arrivée de la dernière (elles arrivent en rafale) ; importer de nouveau une
  journée la remplace.
- Les **ordres** sont retenus jusqu'à ce que la console les traite ; elle les
  efface alors, publie un événement et son nouvel état.
- **La version de l'intégration** : à chaque configuration de l'entrée d'une
  console (donc à chaque démarrage de Home Assistant) et chaque fois que
  l'agent revient (ou qu'un broker qui a perdu ses messages retenus l'entend se
  dire en ligne), l'intégration publie sa version et celle de Home Assistant, retenues, sur
  `playguard/<id>/integration`. PlayGuard l'affiche dans *Accès à distance ›
  Home Assistant* et, quand il cherche les mises à jour, signale dans ses
  notifications qu'une nouvelle version de l'intégration est sortie, avec ce
  qui change et le QR code qui l'ouvre dans la Marketplace.
