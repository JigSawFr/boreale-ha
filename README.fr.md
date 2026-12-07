<div align="center">

<img src="https://raw.githubusercontent.com/JigSawFr/boreale-ha/main/.github/readme/banner.png" alt="Boréale for Home Assistant" width="100%">

### Vos homebrews Nintendo Switch, dans Home Assistant

**Temps&nbsp;de&nbsp;jeu · Limites · Temps&nbsp;en&nbsp;plus · Coucher · Statistiques · MQTT&nbsp;local**

[![validate](https://github.com/JigSawFr/boreale-ha/actions/workflows/validate.yml/badge.svg)](https://github.com/JigSawFr/boreale-ha/actions/workflows/validate.yml)
[![latest release](https://img.shields.io/github/v/release/JigSawFr/boreale-ha)](https://github.com/JigSawFr/boreale-ha/releases/latest)
[![Marketplace: custom](https://img.shields.io/badge/Marketplace-custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/#custom-repositories)
[![quality scale: platinum](https://img.shields.io/badge/quality%20scale-platinum-a8b5c5.svg)](https://github.com/JigSawFr/boreale-ha/blob/main/custom_components/boreale/quality_scale.yaml)
[![license: GPLv3](https://img.shields.io/badge/license-GPLv3-blue.svg)](https://github.com/JigSawFr/boreale-ha/blob/main/LICENSE)

[English](https://github.com/JigSawFr/boreale-ha/blob/main/README.md) · **Français**

[![Ouvrez votre instance Home Assistant et ouvrez un dépôt dans la Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=JigSawFr&repository=boreale-ha&category=integration)
[![Ouvrez votre instance Home Assistant et commencez à configurer une nouvelle intégration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=boreale)

[**Installer**](#-installation) ·
[**Configurer**](#-configuration) ·
[**Entités**](#-entités) ·
[**Exemples**](#-exemples) ·
[**ha.boreale.dev**](https://ha.boreale.dev/fr/?utm_source=github&utm_medium=readme) ·
[**PlayGuard**](https://github.com/JigSawFr/PlayGuard)

<img src="https://raw.githubusercontent.com/JigSawFr/boreale-ha/main/.github/readme/dashboard.png" alt="La carte d'une console sur un tableau de bord : le temps restant aujourd'hui, le temps joué face à la limite, le jeu en cours, du temps en plus en un geste, l'heure du coucher et la semaine" width="100%">

</div>

---

**Boréale for Home Assistant** est l'intégration Home Assistant de [Boréale](https://boreale.dev/fr/?utm_source=github&utm_medium=readme).
Elle commence par [PlayGuard](https://github.com/JigSawFr/PlayGuard),
le homebrew Nintendo Switch qui gère le contrôle parental de la console hors
ligne : limites de temps de jeu, heure du coucher, restrictions, temps en plus,
verrou de console. PlayGuard publie l'état de la console, son temps de jeu et
ses événements sur un broker MQTT de votre réseau local, et reçoit des ordres
par lui (*Console › Accès à distance*, et son agent facultatif qui garde le
lien quand PlayGuard est fermé). Cette intégration fait de chaque console un
appareil Home Assistant : voir le temps restant, changer les limites, donner du
temps en plus, bloquer tous les jeux, depuis un tableau de bord ou une
automatisation.

## ✨ Fonctionnalités

La console fonctionne avec Home Assistant **sans** cette intégration : elle
publie elle-même la découverte MQTT de Home Assistant. L'intégration ajoute :

- **Trouvée toute seule** : chaque console qui publie sur le broker est
  proposée à la configuration, sans identifiant à saisir.
- **Les mêmes entités** que l'appareil MQTT d'origine de la console (noms,
  unités, options), à sa place (pas de doublons ; réactivez-le dans les
  options), plus **En ligne**, **Agent actif**, **Vu pour la dernière fois**,
  **Temps de jeu cette semaine**, **Fin de partie prévue**, **Activité**,
  **Homebrews**, **Forwarders** et **Notifications des homebrews**, le
  calendrier **Parties**, l'**Icône de l'app
  en cours**, le lecteur multimédia **Console** et une entité de mise à jour **PlayGuard** (la version de la
  console face à la dernière release de PlayGuard).
- **Les noms des jeux** sur *Jeu en cours*, et le temps de chaque jeu
  aujourd'hui et cette semaine en attributs ; tous les jeux sur *Jeux
  installés* (`games`), avec leur temps de jeu : une entité pour les jeux,
  pas une par jeu.
- **Le temps de jeu de chaque compte** (de chaque enfant) : un capteur pour
  aujourd'hui et un pour cette semaine par compte, au nom du compte sur la
  console, et les deux en attributs du temps de jeu de la console.
- **Des statistiques à long terme** : le total de chaque journée terminée,
  celui de chaque jeu et celui de chaque compte, importés dans l'enregistreur
  (`playguard:<console id>_play_time`,
  `playguard:<console id>_game_<application id>`,
  `playguard:<console id>_account_<account id>`), pour des mois d'historique
  dans une carte *Graphique des statistiques*.
- **Des ordres pendant que la console est en veille** : ses entités gardent
  leurs dernières valeurs (*En ligne* dit qu'elle est partie), et un
  changement fait sur un contrôle ou par une action attend sur le broker et
  est exécuté quand la console sort de veille.
  Un ordre qui ajoute ou appuie (temps en plus, plus de jeu aujourd'hui,
  verrouiller, synchroniser, exporter un rapport) dit quand il a été envoyé :
  s'il a attendu plus longtemps que le délai de l'agent (30 minutes par
  défaut, `order_ttl_min` de son `sync.conf`), l'agent l'abandonne et
  l'intégration le dit (*l'ordre a attendu trop longtemps et a été
  abandonné*). Les réglages (limites, coucher, interrupteurs, profil) et le
  déverrouillage restent retenus tant qu'ils valent.
- **Des actions** : `set_limits`, `update_daily_restrictions`, `add_bonus_time`, `apply_profile`,
  `stop_today`, `lock_now`, `sync_now`, `request_report`, `get_play_time`.
- Une **entité d'événement** pour chaque ordre traité (exécuté, refusé avec la
  raison, en attente de la confirmation de PlayGuard), pour les automatisations.
- Des **déclencheurs et conditions** propres dans l'éditeur d'automatisations :
  jeu lancé ou arrêté, temps bientôt écoulé, jeux bloqués, ordre refusé ; jeu
  en cours, limite atteinte, contrôle parental activé.
- **Assist et assistants IA** : le temps de jeu du jour, du temps en plus,
  plus de jeu aujourd'hui, à la voix ou par écrit ; `get_play_time` renvoie le
  temps de jeu du jour ou de la semaine à un script.
- Un ordre que la console refuserait (mode lecture seule, ordres refusés,
  écriture du minuteur non autorisée) est refusé ici, avec la raison.
- **La réponse de la console** : un ordre que la console refuse fait échouer
  son action, avec la raison de la console ; un ordre refusé plus tard (envoyé
  pendant sa veille, ou en attente de PlayGuard) crée une notification.
- **En 14 langues** : français, anglais, allemand, espagnol (Espagne et
  Amérique latine), italien, japonais, coréen, néerlandais, portugais (Portugal
  et Brésil), russe, chinois (simplifié et traditionnel), avec les libellés de
  la console.
- Des **réparations** quand vous devez agir (un réglage de la console qui
  refuse les ordres compris ; chacune renvoie à son [explication](https://ha.boreale.dev/fr/repairs/), dans la langue de Home Assistant), des **diagnostics** avec le dernier état de la
  console et son dernier rapport de diagnostic, l'état de PlayShelf quand il est annoncé, sans les noms (sur l'entrée et
  sur l'appareil), et les événements de la console dans le **journal**.
- Des **blueprints**, des automatisations toutes prêtes : temps écoulé ou
  bientôt écoulé avec du temps en plus depuis la notification, du temps en plus
  quand une entrée s'active, un rappel du coucher, une partie encore en cours
  après le coucher, un résumé du soir et un de la semaine.

<details>
<summary><b>📸 Captures d'écran</b></summary>
<br>

<p align="center">
  <img src="https://raw.githubusercontent.com/JigSawFr/boreale-ha/main/.github/readme/device.png" alt="La page de l'appareil de la console : ses contrôles, ses capteurs et son activité" width="72%">
  <br><sub><b>L'appareil de la console</b></sub>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/JigSawFr/boreale-ha/main/.github/readme/discovered.png" alt="Une console trouvée sur le broker, proposée sous Découvertes" width="72%">
  <br><sub><b>Trouvée sur le broker</b></sub>
</p>

<sub>Une console de démonstration dans Home Assistant 2026.10, thème sombre. La carte du haut est dessinée, avec des noms fictifs, pas capturée.</sub>

</details>

**Sommaire** : [appareils pris en charge](#-appareils-pris-en-charge) ·
[prérequis](#-prérequis) · [installation](#-installation) ·
[configuration](#-configuration) · [options et reconfiguration](#-options-et-reconfiguration) ·
[entités](#-entités) · [actions](#-actions) · [événements](#-événements) ·
[déclencheurs et conditions](#-déclencheurs-et-conditions) ·
[Assist et assistants IA](#-assist-et-assistants-ia) ·
[mise à jour des données](#-mise-à-jour-des-données) · [exemples](#-exemples) ·
[blueprints](#-blueprints) · [cas d'usage](#-cas-dusage) ·
[limites connues](#-limites-connues) ·
[dépannage](#-dépannage) · [désinstallation](#-désinstallation) ·
[ce qu'elle fait sur le broker](#-ce-quelle-fait-sur-le-broker) ·
[aide, sécurité et contribution](#-aide-sécurité-et-contribution)

## 🎮 Appareils pris en charge

- Les consoles **Nintendo Switch** (le modèle d'origine, le modèle OLED, la
  Lite) sous Atmosphère, avec un PlayGuard qui a *Console › Accès à
  distance*. Ce que PlayGuard lui-même prend en charge est sur sa page
  [compatibilité](https://github.com/JigSawFr/PlayGuard/blob/main/docs/fr/compatibility.md) :
  testé sur les firmwares 22.0.0 à 23.0.1 (Atmosphère 1.11.x à 1.12.1) ; sur un firmware
  plus récent, il s'ouvre en lecture seule, et chaque ordre est refusé jusqu'à
  ce qu'une version de PlayGuard le prenne en charge ; avant le firmware 21.0.0,
  il n'a pas de minuteur (limites, heure du coucher, temps en plus, verrou de
  console).
- La **sysMMC et l'emuMMC** d'une console sont deux appareils : chacune a son
  propre contrôle parental et son propre identifiant de console.
- Un **pont Lantern** ([lantern-bridge](https://github.com/JigSawFr/lantern-bridge), 0.1 ou plus récent) : son état, sa version et ses compteurs, poussés par MQTT. Voir *Configuration › Un pont Lantern*.
- **Non pris en charge** : la Nintendo Switch 2 (Atmosphère n'existe pas pour
  elle), et une console sans PlayGuard. Pour l'application et le compte
  Contrôle parental de Nintendo, voyez plutôt l'intégration *Nintendo Switch
  Parental Controls* de Home Assistant.
- **Home Assistant 2026.11 ou plus récent**, et un broker MQTT en version 5.0
  ou 3.1.1 : l'application Mosquitto, ou EMQX, HiveMQ, NanoMQ,
  VerneMQ et d'autres. La console parle 5.0 et se replie sur 3.1.1.
  L'intégration MQTT de Home Assistant passe d'elle-même à 5.0 quand le broker
  l'accepte, sinon elle signale une réparation, *Échec de la migration du
  protocole MQTT* (Home Assistant abandonne 3.1.1 avec la 2027.1).

## ✅ Prérequis

1. Un broker MQTT, et l'intégration **MQTT** de Home Assistant configurée
   dessus (*Paramètres › Appareils et services › Ajouter une intégration ›
   MQTT* ; avec l'application Mosquitto, elle est proposée d'elle-même).
2. Un utilisateur du broker pour la console (avec l'application Mosquitto, tout
   utilisateur de Home Assistant peut se connecter : créez-en un nommé `playguard`).
3. Sur la console, le lien de PlayGuard configuré sur ce broker : *Console ›
   Accès à distance › MQTT / Home Assistant* (adresse du broker, port, nom
   d'utilisateur et mot de passe, nom dans Home Assistant), puis *Lien à
   distance* activé. Son *État* affiche *En ligne*. Le
   [guide Home Assistant](https://github.com/JigSawFr/PlayGuard/blob/main/docs/home-assistant.fr.md)
   de PlayGuard donne les détails, et l'agent facultatif qui garde le lien quand
   PlayGuard est fermé.
4. Pour changer les limites, l'heure du coucher ou le temps en plus depuis Home
   Assistant : *Les ordres peuvent changer le temps de jeu* activé, dans le même
   écran. *Ordres reçus* dit si la console demande avant d'exécuter un ordre
   (par défaut), l'exécute aussitôt, ou le refuse.

## 📦 Installation

Depuis la [Marketplace](https://www.home-assistant.io/integrations/marketplace/)
de Home Assistant (*Paramètres › Marketplace*, Home Assistant 2026.11 et
suivants) :

1. *Paramètres › Marketplace › Ajouter depuis un lien* : saisissez
   `https://github.com/JigSawFr/boreale-ha`, type *Intégration* ; ou le
   premier bouton en haut de cette page (My Home Assistant ouvre le dépôt dans
   votre Marketplace, et propose de l'ajouter). Ajouter un dépôt depuis un
   lien demande de connecter un compte GitHub, une fois. Dans PlayGuard,
   *Accès à distance › Home Assistant › Installer l'intégration Home
   Assistant* affiche les deux mêmes boutons en QR codes, pour un téléphone.
2. Ouvrez **Boréale for Nintendo Switch**, puis *Installer* : la Marketplace
   installe le `boreale.zip` de la dernière version (*⋮ › Installer une autre
   version* pour une autre), puis ouvre aussitôt la
   [configuration](#-configuration), sans redémarrage.

Une nouvelle version apparaît dans *Paramètres › Mises à jour*, à côté de
celles de Home Assistant, avec ses notes : la Marketplace interroge un dépôt
ajouté depuis un lien toutes les 48 heures, par le compte GitHub connecté.
*Installez-la*, puis redémarrez Home Assistant (une réparation le propose).

**Pré-versions** : ce que contient la prochaine version à ce stade, publié en
`X.Y.Z-dev.N` à chaque changement (le journal des modifications de la version
à venir dans ses notes). Pour les recevoir, activez l'interrupteur
*Pré-version* de l'appareil du dépôt Boréale for Nintendo Switch dans
*Paramètres › Appareils et services › Marketplace* (désactivé par défaut :
activez-le d'abord sur la page de l'appareil) ; la mise à jour propose alors
aussi les pré-versions, et la version une fois publiée. Désactivez-le pour
rester sur les versions : la prochaine remplace la pré-version.

À la main : téléchargez `boreale.zip` depuis la
[dernière version](https://github.com/JigSawFr/boreale-ha/releases/latest),
extrayez-le dans un dossier `custom_components/boreale` de votre
configuration, et redémarrez Home Assistant. Le zip de chaque version porte une
attestation de provenance de build : `gh attestation verify boreale.zip -R JigSawFr/boreale-ha`
vérifie qu'il a été construit par la CI de ce dépôt (`SHA256SUMS.txt`, à côté,
donne sa somme de contrôle).

**Depuis l'intégration PlayGuard.** Cette intégration s'appelait *PlayGuard*
(domaine `playguard`) avant de devenir celle de Boréale (domaine `boreale`).
Une fois à jour, chaque console configurée avec elle est reprise au
démarrage suivant de Home Assistant, dès que l'état de la console est lu :
son appareil, ses entités avec leurs identifiants, noms, pièces et
historique, et ses statistiques passent de l'une à l'autre, sans rien
demander. Une réparation dit ensuite ce qui vous reste à faire :

- les actions, déclencheurs et conditions sont désormais `boreale.…`
  (`boreale.add_bonus_time`, `boreale.game_started`, `boreale.is_playing`) :
  remplacez les `playguard.…` dans vos automatisations et scripts, les
  anciens noms ne répondent plus ;
- les blueprints sont dans `blueprints/automation/boreale/` : importez-les
  de nouveau ;
- l'ancienne intégration, si elle est encore là, se désinstalle dans la
  Marketplace (ou supprimez `custom_components/playguard`), puis redémarrez
  Home Assistant.

## 🔌 Configuration

**Trouvée sur le broker.** Chaque console qui publie (PlayGuard ouvert, ou son
agent actif) apparaît dans *Paramètres › Appareils et services › Découvertes* :

1. Sélectionnez **Boréale for Nintendo Switch** sous *Découvertes*.
2. Confirmez la console (son nom et son identifiant sont affichés). Rien à saisir.

**À la main** (une console qui n'est pas trouvée, ou un préfixe autre que
`playguard`) :

1. *Paramètres › Appareils et services › Ajouter une intégration › Boréale for Nintendo Switch*.
2. L'intégration écoute le broker quelques secondes, et liste les consoles
   dont l'état y est et qui ne sont pas encore ajoutées (leur nom, leur
   identifiant, et leur préfixe quand ce n'est pas `playguard` ; sous un
   préfixe d'un ou deux niveaux). Choisissez-en une : elle est ajoutée.
3. Aucune trouvée, ou *Une autre console, par son identifiant* : remplissez
   les champs ci-dessous, puis *Valider*. L'intégration attend jusqu'à 10
   secondes l'état de la console sur le broker, et crée l'entrée avec le nom
   de la console ; s'il n'y a rien, elle le dit et vous laisse corriger les
   champs.

| Champ | Quoi mettre |
|---|---|
| **Identifiant de la console** | Les 8 caractères de la console (0 à 9, a à f), dans PlayGuard › *Console › Accès à distance › Identifiant de la console*. |
| **Préfixe des topics** | `playguard`, sauf si `topic_prefix` dans le `sync.conf` de la console dit autre chose. |

Chaque console est une entrée et un appareil ; la même console ne peut pas être
ajoutée deux fois.

**Un pont Lantern.** Donnez un broker MQTT au pont (ses *Réglages › Broker
MQTT*, le même que celui de Home Assistant). Il publie alors sous
`lantern-bridge/<son identifiant>` et apparaît dans *Paramètres › Appareils et
services › Découvertes* comme une console : confirmez-le. À la main :
*Ajouter une intégration › Boréale for Nintendo Switch › Un pont Lantern*, et
le préfixe de topic (`lantern-bridge` sauf réglage contraire) ; le premier pont
du broker pas encore configuré est ajouté. C'est une entrée et un appareil,
reconnu par l'identifiant du pont : si son préfixe change, il suit par la
découverte, ou *Reconfigurer* le donne.

| Entité | Ce que c'est |
|---|---|
| **État** | `ok`, `warn` ou `fail`, la santé du pont (sources joignables, scans récents, disque, index). |
| **Titres**, **Fichiers à hacher**, **Transferts**, **Erreurs**, **Sources hors service** | La bibliothèque et le trafic, poussés avec l'état (toutes les 30 secondes). |
| **Problèmes** | Le nombre de contrôles du pont qui ne sont pas bons (le pont les compte). |
| **Journal** (événement) | Un événement par ligne du journal du pont, au moment où elle s'écrit (`started`, `scan`, `source_down`, `source_up`, `update`, `settings`, `paired`, `pairing_refused`, `revoked`, `restored`), avec `subject` et `detail`. Rien n'est conservé : une automatisation réagit quand ça arrive. |
| **Version**, **Joignable** | Diagnostic : la version du pont, et s'il est sur le broker (son dernier testament). |
| **Rescanner** (bouton) | Ordonne au pont de relire toutes ses sources maintenant. |
| **Pont Lantern** (mise à jour) | La version du pont, et `on` quand la vérification du pont lui-même (quotidienne, dernière release GitHub ; elle se désactive dans le pont) en a trouvé une plus récente, avec la page de la release. Rien n'est installé depuis Home Assistant. |

Tout est indisponible tant que le pont est hors du broker, sauf *Joignable*, qui
le dit.

Quatre **réparations** (*Paramètres › Réparations*) disent ce qui demande un
coup d'œil, et disparaissent d'elles-mêmes une fois réglé : une source du pont
ne répond pas (une réparation par source ; *Corriger* demande au pont de relire
ses sources), son disque est presque plein (un avertissement, une erreur quand
l'index ne peut plus être écrit), le pont a quitté le broker depuis dix minutes
(un redémarrage n'en vaut pas une), et le pont parle un protocole plus récent
que celui que lit cette intégration.

## 🔧 Options et reconfiguration

*Paramètres › Appareils et services › Boréale for Nintendo Switch › ⚙ (Configurer)* :

| Option | Par défaut | Ce qu'elle fait |
|---|---|---|
| **Remplacer l'appareil Home Assistant d'origine de la console** | activée | Désactive la découverte MQTT de la console, pour que ses entités n'apparaissent pas deux fois. Désactivée : la console publie de nouveau son propre appareil (à côté de celui-ci). L'entrée se recharge quand elle change. |
| **Garder les dernières valeurs pendant la veille** | activée | Tant que la console est hors ligne (en veille, éteinte, hors de portée), ses entités gardent ce qu'elle a dit en dernier, contrôles compris : un changement fait sur l'un d'eux attend sur le broker et est exécuté quand la console sort de veille. Désactivée : toutes les entités sauf *En ligne* sont alors indisponibles. |
| **Alerter quand PlayGuard reste fermé (heures)** | 24 | Ouvre une réparation quand PlayGuard est fermé depuis ce temps sur une console allumée, selon l'agent. 0 : jamais. |
| **Notifier un ordre refusé plus tard** | activée | Un ordre dont la réponse arrive après la fin de son action (envoyé pendant la veille de la console, ou en attente de la confirmation de PlayGuard) et que la console refuse crée une notification, avec la raison ; le prochain ordre appliqué la retire. Un refus qui arrive pendant que l'action attend encore fait échouer l'action, quelle que soit cette option. |

*⋮ › Reconfigurer* change le **Préfixe des topics**, quand `topic_prefix` dans
le `sync.conf` de la console change. Comme pour l'ajout d'une console à la main,
la console doit répondre sous le nouveau préfixe ; l'entrée se recharge alors.

Une console revenue au préfixe `playguard` est de nouveau trouvée par la
découverte, et son entrée la suit (et se recharge) dès que la console publie un
état plus récent que le dernier lu par l'entrée ; un état resté sur le broker
sous l'ancien préfixe ne la fait pas revenir en arrière.

**L'arbre de topics de Boréale.** À partir de la release de PlayGuard qui y
passe, la console publie sous `boreale/<id>/` (sa disponibilité,
`capabilities`, le système, les icônes) et `boreale/<id>/playguard/` (le
reste), et efface ses anciens topics. Une entrée sur l'ancien arbre écoute
les deux et suit la console à son premier message sur le nouveau : rien à
faire, les entités, leur historique et les statistiques restent. Un préfixe
choisi reste le même ; seul l'arbre en dessous change.

## 🧩 Entités

Un appareil par console, au nom de la console (*Nom dans Home Assistant* dans
PlayGuard) : la console telle que Nintendo la nomme, son modèle et son numéro
de modèle (*Nintendo Switch – OLED Model*, HEG-001) et le système qu'elle fait
tourner comme logiciel (*23.0.1 · Atmosphère 1.12.1*). Les entités de
*configuration* et de *diagnostic* sont dans leurs propres sections de la page
de l'appareil et hors des tableaux de bord par défaut. Tant que la console est
hors ligne, ses entités gardent leurs dernières valeurs (*En ligne* dit
qu'elle est hors ligne) ; avec l'option *Garder les dernières valeurs pendant
la veille* désactivée, toutes sauf *En ligne* sont indisponibles.

Comme sur l'appareil d'origine de la console, ce dont peu de tableaux de bord
ont besoin est **désactivé par défaut** (indiqué ci-dessous) : activez-en un
depuis la page de l'appareil (*… entités non affichées*), et l'entrée se
recharge avec lui.

**Capteurs binaires**

| Entité | Ce qu'elle indique | Remarques |
|---|---|---|
| Contrôle parental configuré | Le contrôle parental est configuré sur la console. | |
| Application mobile liée | L'application mobile de Nintendo est liée à la console. | |
| Minuteur de jeu | La limite quotidienne de temps de jeu est activée. | |
| Jeu bloqué | Le minuteur bloque les jeux : la limite du jour est atteinte, ou c'est l'heure du coucher. | son `reason` : `limit` ou `bedtime` |
| Code PIN défini | Un code PIN est défini. | diagnostic |
| Horloge réseau exacte | L'horloge de la console est réglée depuis le réseau. | diagnostic, désactivé par défaut |
| En ligne | La console est sur le broker en ce moment (sinon : en veille, éteinte, hors de portée). | diagnostic, propre à cette intégration |
| Agent actif | L'agent de PlayGuard garde le lien (éteint tant que la console est hors ligne : il dort avec elle). | diagnostic, désactivé par défaut, propre à cette intégration |

**Verrou** : *Contrôle parental*, verrouillé tant qu'il s'applique.
Déverrouillez-le pour le suspendre avec le code PIN que PlayGuard garde (il
faut *Les ordres peuvent changer le temps de jeu*) ; verrouillez-le pour le
réactiver, toujours permis.

**Capteurs** (minutes ; la semaine et le total depuis toujours sont affichés
en heures)

| Entité | Ce qu'elle indique | Remarques |
|---|---|---|
| Temps de jeu aujourd'hui | Le temps de jeu du jour d'après le journal de jeu (chaque jeu, avec ou sans limite), avec les minutes de chaque jeu (`games`) et de chaque compte (`accounts`). | total quotidien, remis à 0 à minuit ; `accounts` seulement quand PlayGuard a lu les comptes (le filtre par compte de son onglet Activité), sinon aucun |
| Temps d'écran utilisé | Le temps de jeu du jour, tel que le minuteur le compte (seulement avec une limite) ; celui du journal de jeu quand le minuteur est éteint. | total quotidien, désactivé par défaut |
| Temps d'écran restant | Ce qui reste de la limite du jour. | *Sans objet* sans limite aujourd'hui, *Non activé* minuteur éteint |
| Temps d'écran prolongé | Le temps en plus accordé aujourd'hui. | *Sans objet* sans limite aujourd'hui, *Non activé* minuteur éteint |
| Temps de jeu cette semaine | Les 7 derniers jours, avec les minutes de chaque jour (`days`), de chaque jeu (`games`) et de chaque compte (`accounts`). | propre à cette intégration ; dès que PlayGuard ou son agent a publié du temps de jeu |
| Fin de partie prévue | Pendant une partie, l'heure où le jeu doit s'arrêter : la fin de la limite du jour ou le coucher, le premier des deux (attribut `ends_by` : `limit` ou `bedtime`). Pour un compte à rebours sur un tableau de bord, une montre ou une Live Activity. | propre à cette intégration ; *Non activé* avec le minuteur de jeu désactivé, *Non applicable* quand personne ne joue, quand les jeux sont déjà bloqués, ou sans limite ni coucher |
| Temps de jeu aujourd'hui de *Compte*, Temps de jeu cette semaine de *Compte* | Une paire par compte utilisateur, créée dès que la console en parle (son nom, ou son temps de jeu). En minutes, celui de la semaine affiché en heures. | propres à cette intégration ; inconnus tant que le temps des comptes n'a pas été lu (l'app lit les comptes à la demande, l'agent d'après le journal de jeu) |
| Prochaine pause | Quand la prochaine pause yeux est due : la console en demande une après l'*Intervalle de pause* de jeu continu (demande l'agent Boréale, avec les pauses réglées dans PlayGuard). | *Non activé* sans pauses (intervalle 0) ; *Non applicable* quand aucune pause n'est armée (personne ne joue) |
| Joué cette semaine, Reste cette semaine | Ce que la limite de la semaine a compté depuis le début de la semaine, et ce qu'il en reste, en minutes (la semaine commence le jour réglé dans PlayGuard). | *Non activé* sans limite de la semaine (budget 0) ; inconnu tant que l'agent n'a pas lu la semaine |
| Vu pour la dernière fois | Quand la console a parlé pour la dernière fois (son état arrive toutes les 30 s tant qu'elle est réveillée). | diagnostic, propre à cette intégration |
| Jeu en cours | Le jeu en cours, par son nom (attributs `app_id`, `since`). Les jeux seulement : un homebrew ou un programme système est *App en cours*. | inconnu tant que PlayGuard est ouvert, ou si aucun jeu n'est lancé |
| App en cours | L'app au premier plan, de tout type, par son nom ; attribut `type` : `game`, `homebrew`, `system` (un programme système, par son identifiant si son nom est inconnu) ou `applet` (l'applet de Boréale, nommée *Boréale*), plus `app_id` et `since`. L'agent donne le genre (un agent plus ancien ne donne que les jeux). | propre à cette intégration ; inconnue si aucune app n'est au premier plan (menu HOME) |
| Activité | Ce que fait la console : *Joue à un jeu*, *Dans un homebrew*, *Sur PlayGuard*, *Menu HOME* (ou une applet système par-dessus), *Jeu suspendu* (HOME appuyé dans un jeu, sans le fermer), *En veille ou éteinte* (absente du broker) ; attributs `title` et `app_id` du jeu ou du homebrew. Depuis le `activity_today.now` de PlayGuard 1.5, sous 30 s ; un PlayGuard plus ancien ne donne que jeu, PlayGuard et menu HOME. | propre à cette intégration ; affichée aussi pendant la veille |
| Âge de classification | L'âge de classification du niveau de restriction. | diagnostic, désactivé par défaut |
| Firmware, Atmosphère | Les versions de la console (les infos de l'appareil les montrent aussi). | diagnostic, désactivé par défaut |
| Dernier ordre | Le dernier ordre traité, et comment. | diagnostic, désactivé par défaut |
| Temps passé (1952) | Le décompte brut du minuteur. | diagnostic, désactivé par défaut |

Un capteur vide pour une raison que la console indique la montre (*Sans objet*, *Non activé*) à la place de *inconnu*, puis reprend son nombre. Il est alors un capteur à énumération : ni unité ni statistiques.

Les cinq capteurs d'une fonction que la console a désactivée (minuteur de jeu, limite de la semaine, pauses yeux) n'ont rien à afficher : l'intégration les désactive, une fois. Quand la fonction est de nouveau active, une réparation propose de les activer ou de les laisser désactivés. Ce que vous avez désactivé vous-même, ou réactivé, reste comme vous l'avez choisi.

**Nombres** (configuration, minutes, 0 à 1440 ; 1440 signifie pas de limite) :
*Limite tous les jours* (inconnue quand les jours diffèrent), *Temps d'écran
max aujourd'hui* (aujourd'hui seulement ; la limite habituelle revient demain),
*Limite dimanche* … *Limite samedi* (désactivées par défaut).

Aussi des nombres (configuration, minutes) : *Intervalle de pause* (0 à 240 ; 0 veut dire sans pauses : le jeu continu au bout duquel une pause est demandée) et *Durée de pause* (1 à 60 : combien de temps le jeu doit s'arrêter pour compter comme une pause). Ils passent par l'agent Boréale.

Et *Limite de la semaine* (configuration, 0 à 10080 minutes ; 0 veut dire sans limite de la semaine) : le plus que la semaine peut totaliser, en plus de la limite de chaque jour. Elle passe par l'agent Boréale, qui abaisse les limites du jour à mesure que la semaine se consomme.

**Heure** (configuration) : *Coucher* (quand l'alarme sonne), *Lever* (quand le
jeu est de nouveau permis).

**Interrupteurs** : *Bloquer tous les jeux* (plus de jeu du tout) ;
configuration : *Alarme du coucher*, *Alarme de fin de temps*, *Mode VR
restreint*, *Publication sur les réseaux sociaux restreinte*, *Communication
restreinte*.

**Sélecteurs** (configuration) : *Niveau de restriction* (sans restriction,
jeune enfant, enfant, adolescent, personnalisé), *Profil* (applique l'un des
profils enregistrés dans PlayGuard, et affiche celui qui s'applique : le profil
enregistré dont les limites sont celles de la console ; inconnu sinon).

**Boutons** : *Temps en plus +15 min*, *+30 min*, *+1 h*, *Fin du jeu pour
aujourd'hui*, *Retirer la limite* ; diagnostic : *Synchroniser maintenant* (la
console republie tout), *Exporter un rapport de diagnostic* (désactivé par
défaut).

**Événement** : *Événements*, voir [événements](#-événements).

**Calendrier** : *Parties*, chaque jeu joué et quand : un événement par
période où le jeu était au premier plan pendant que la console était en ligne,
au nom du jeu ; celui en cours met le calendrier à *activé*. Tiré de
l'historique de *Jeu en cours* et *En ligne* dans l'enregistreur, il remonte
donc aussi loin que l'enregistreur les garde (10 jours par défaut) ; vide sans
l'enregistreur ou avec *Jeu en cours* désactivé. Propre à cette intégration.

**Calendrier** : *Limites et coucher*, ce que la console autorise, jour par jour : un événement sur la journée avec la limite de chaque jour (aucun un jour sans limite) et l'heure du coucher qui commence chaque soir, jusqu'au matin. Lu dans l'état de la console (les limites de la semaine et les heures du coucher), il regarde donc aussi loin qu'on le lui demande ; le coucher en cours, sinon le prochain, met le calendrier à *activé*. Propre à cette intégration.

**Lecteur multimédia** : *Console*, en lecture seule : *en lecture* tant qu'un jeu tourne (son nom en titre, son icône en image, son identifiant en contenu), *inactif* quand une autre app est au premier plan ou aucune, *éteint* quand la console n'est plus sur le broker. Pour la carte média, la vue d'ensemble et l'exposition vocale ou HomeKit. Rien ne se commande : la console ne s'arrête pas depuis Home Assistant. *Jeu en cours*, *App en cours* et l'image de l'icône restent.

**Image** : *Icône de l'app en cours*, l'icône de l'app au premier plan, de
tout type (un homebrew aussi), depuis un PlayGuard qui publie les icônes des
jeux (*Accès à distance › Publier les icônes des jeux* : celles de tous les
jeux installés ou joués, et l'agent celle de l'app au premier plan quand
PlayGuard est fermé) : pour une carte image ou l'image d'une notification.
Celle de Boréale quand son applet est au premier plan. Inconnue tant qu'aucune
app n'est au premier plan, pour un programme système (il n'en a pas), ou avant
que son icône n'arrive (un jeu installé depuis la dernière ouverture de
PlayGuard : dès que PlayGuard s'ouvre).

**Mise à jour** : *PlayGuard*, configuration : la version installée sur la
console face à la dernière release sur GitHub, avec ses notes de version,
aussi dans *Paramètres › Mises à jour*. PlayGuard l'installe sur la console
(il la propose quand il cherche des mises à jour) ; rien ne s'installe depuis
Home Assistant. La release est lue à l'ajout de l'entité, puis de nouveau avec
les documents de la console une fois six heures passées (`api.github.com`, la
seule requête de l'intégration hors du broker).

**Mises à jour des contrôles de l'agent** : *Micrologiciel système*,
*Atmosphère*, *hekate* et *Intégration Boréale*, diagnostic : la version
installée (celle de la console, ou de cette intégration) face à la plus
récente trouvée par l'agent (`latest` du document système : les pages de
release et la table des micrologiciels de switchbrew, aucune requête depuis
Home Assistant). Rien ne s'installe depuis Home Assistant. Sans *Contrôler les
versions* dans l'agent (désactivé par défaut), la plus récente est inconnue et
l'entité affiche *inconnu*, pas *à jour*.

**La console elle-même** (`playguard/<id>/system`, tenu à jour par l'agent
quand PlayGuard est fermé) :

| Entité | Ce qu'elle indique | Notes |
|---|---|---|
| Batterie, En charge, Sur le dock | Sa charge, si un chargeur l'alimente, si elle est sur le dock. | |
| Espace libre de la carte SD, Espace libre du stockage interne | L'espace restant sur la carte SD et sur le stockage utilisateur du système (celui de l'emuMMC sur un emuMMC), affiché en Gio. | lus toutes les 5 minutes ; leurs tailles sont de diagnostic, désactivées par défaut |
| Modèle | Switch (2017), Switch (2019), Switch Lite, Switch OLED, Unité de développement. | diagnostic, désactivé par défaut |
| Surnom de la console, Région, Système, hekate | Le surnom des Paramètres de la console, la région, sysMMC ou emuMMC, hekate sur la carte SD. | diagnostic, désactivés par défaut |
| PRODINFO masqué | Atmosphère cache l'identité de la console. | diagnostic, désactivé par défaut |
| Température, Connexion, Adresse IP, Signal Wi-Fi | Le capteur interne, Wi-Fi ou ethernet, l'adresse de la console, 0 à 3 barres. | diagnostic, désactivés par défaut |
| Dernier démarrage | Quand la console a démarré (pas quand elle est sortie de veille). | diagnostic, désactivé par défaut |
| Mémoire utilisée par l'agent | Ce que l'agent occupe de son tas fixe (octets, affichés en Kio), d'après le bloc `agent` de son document système ; le budget à surveiller quand on ajoute un module. | diagnostic, désactivé par défaut |
| Dernier lancement de PlayGuard, Dernière fermeture de PlayGuard | Quand l'agent a vu PlayGuard s'ouvrir et se fermer pour la dernière fois, d'après le bloc `console` du document d'état (affichés aussi quand PlayGuard est fermé ; inconnus tant que l'agent n'a vu aucune session). | diagnostic |
| Durée de fonctionnement de l'agent | Depuis combien de temps l'agent tourne (secondes, affichées en heures). | diagnostic, désactivé par défaut |
| Écart de l'horloge réseau, Écart de l'horloge utilisateur | De combien les horloges de la console avancent sur celle d'un serveur de temps, en secondes (négatif : en retard) : l'horloge réseau (celle du minuteur de jeu) et celle réglée par l'utilisateur. Du bloc `clock` du document système. | diagnostic ; celle de l'utilisateur est désactivée par défaut ; seulement avec *Contrôler les horloges* dans l'agent (désactivé par défaut). Une horloge que l'agent n'a pas pu lire affiche *Échec*, avec le code d'erreur de l'agent dans l'attribut `error_code` (l'autre horloge garde son écart) ; la vérification désactivée, *Non activé* |
| Numéro de série | Le vrai numéro de série de la console (tiré de la sauvegarde d'Atmosphère quand le PRODINFO est masqué). | diagnostic, désactivé par défaut ; seulement avec *Publier le numéro de série* sur la console |
| Réseau Wi-Fi | Le nom du réseau. | diagnostic, désactivé par défaut |

**Jeux** (`playguard/<id>/games`, que PlayGuard publie après chaque lecture
du journal de jeu) : *Jeux installés*, avec chaque jeu que la console liste
dans `games` (le dernier joué en premier : `app_id`, `name`, `minutes`,
`installed`, `last_played` ; non enregistré), *Temps de jeu (depuis toujours)*
(tous les jeux, tous les comptes), *Comptes utilisateurs* (diagnostic,
désactivé par défaut), et depuis PlayGuard 1.5 *Homebrews* (les fichiers
`.nro` de la carte SD) et *Forwarders* (installés) : PlayGuard ne liste que
les jeux, les homebrews en nombre ; leur temps de jeu est dans l'attribut
`homebrew` de *Temps de jeu aujourd'hui* et de *Temps de jeu cette semaine*,
et dans les jours de la semaine (le minuteur de la console le compte).
*Notifications des homebrews* compte ce qui vous attend ou a échoué dans les
homebrews Boréale de la console (PlayGuard, PlayShelf…), d'après leur cloche
partagée (`boreale/<id>/notices`) : ses attributs donnent `to_do`, `failed`
et les notifications de chaque homebrew (`title`, `detail`, `level`,
`progress`) ; indisponible sur l'arbre des topics d'avant Boréale.

Il n'y a **pas de capteur par jeu** : le temps d'un jeu aujourd'hui est dans
l'attribut `games` du journal de jeu, celui de la semaine dans celui de *Temps
de jeu cette semaine*, celui depuis sa première partie dans celui de *Jeux
installés*, et son historique dans sa statistique à long terme (plus haut). La
0.3 avait un capteur par jeu ; la mise à jour les supprime (avec leur option),
et les statistiques restent. Pour une automatisation sur un jeu, un template
lit l'attribut :

```jinja
{{ (state_attr('sensor.living_room_play_time_today', 'games') or {})
   .get('Comet Kart Racers', 0) > 60 }}
```

Les entités qui changent le minuteur (limites, heure du coucher, temps en plus,
blocage de tous les jeux, profils) demandent *Les ordres peuvent changer le
temps de jeu* activé sur la console ; sans lui, elles sont refusées ici avec la
raison, tout comme le déverrouillage du verrou. Le verrouiller de nouveau et
les restrictions n'en ont pas besoin.

**Ce que PlayGuard publie** : son *Accès à distance › Ce qui est publié*
désactive le temps de jeu, les jeux, l'état de la console, le réseau, les
versions et le matériel, le numéro de série ou les rapports. Leurs entités
quittent alors Home Assistant (et ne sont pas recréées au prochain démarrage) ;
réactivé, l'entrée se recharge et elles reviennent. Le contrôle parental est
toujours publié.

**Une console sans PlayGuard.** L'agent peut tourner seul, PlayGuard n'étant
pas installé ou son lien distant pas autorisé : la console le dit dans
`capabilities` et ne publie que ses propres documents. Elle est trouvée par son
document système, sous son surnom ; le contrôle parental, le temps de jeu, les
jeux et la mise à jour de PlayGuard ne sont pas créés. Quand PlayGuard est
fermé et que l'agent reste, ces entités restent en place, *indisponibles* (vos
tableaux de bord et automatisations les gardent), et retrouvent leurs valeurs à
l'ouverture de PlayGuard ; celles de la console fonctionnent toujours (matériel,
alimentation, réseau, stockage, notifications, *Dernière activité*, *En ligne*).

**PlayShelf** (demande l'agent PlayGuard et un PlayShelf qui s'annonce) : tant
que PlayShelf est ouvert, l'agent publie son état et la console l'annonce comme
module ; ces entités apparaissent alors sur l'appareil de la console, et
deviennent indisponibles quand PlayShelf se ferme. *Téléchargements PlayShelf
restants* (le nombre non terminés), *Progression du téléchargement PlayShelf*
(celui en cours, en %), *Dernière installation PlayShelf* (le dernier jeu terminé
de sa file), *Espace libre de la carte SD (PlayShelf)*, *PlayShelf télécharge* et
*Problème de téléchargement PlayShelf* (actif quand un téléchargement tourne, ou
qu'un a échoué), et le bouton *Mettre en pause les téléchargements PlayShelf*, qui
met la file en pause tant que PlayShelf est ouvert (pressé quand il est fermé,
il ne fait rien ; reprenez depuis la console).

*Événements PlayShelf* dit ce que PlayShelf fait au moment où il le fait :
*Téléchargement terminé*, *Téléchargement en échec* et *File vide*, avec le titre du
jeu (`title`), la raison d'un échec (`reason`) et les téléchargements restants
(`pending`) en attributs. Un événement dit pendant que Home Assistant était éteint
n'est pas redit ensuite. Il demande un PlayShelf qui les publie ; avec un plus
ancien, l'entité reste sans valeur. Le blueprint *PlayShelf : un téléchargement
terminé* s'en sert.

La 0.5 remplace *Déverrouillé*, *Réactiver le contrôle parental* et
*Déverrouillé temporairement* par le verrou : la mise à jour les supprime,
vérifiez donc les automatisations qui les utilisaient.

Home Assistant construit lui-même les identifiants d'entités, à partir des noms
de l'appareil et des entités, lors de leur premier enregistrement, et vous
pouvez les changer : ils peuvent différer de ceux de l'appareil MQTT d'origine
de la console, vérifiez donc les automatisations qui utilisaient ceux-là.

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
| `command_rejected` | L'ordre a été refusé ; `reason` dit pourquoi (`policy_off`, `timer_writes_disabled`, `read_only`, `not_confirmed`, `out_of_range`, `no_such_profile`…, voir le [protocole](https://github.com/JigSawFr/PlayGuard/blob/main/docs/sync-protocol.md) de PlayGuard, en anglais). |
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
Un document trop gros (plus de 256 Kio, 1 Mio pour la liste des jeux) ou trop imbriqué est ignoré, le dernier bon reste ; voir [Securing the broker](https://github.com/JigSawFr/boreale-ha/blob/main/docs/broker-security.md).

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
console, *Paramètres › Appareils et services › Boréale for Nintendo Switch*) par les vôtres :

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
de votre pont (*Paramètres › Appareils et services › Boréale for Nintendo
Switch*, l'appareil du pont) :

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
| **Time is up, extra time from the notification** | Quand la limite du jour est atteinte (pas à l'heure du coucher), une notification sur le téléphone avec un bouton qui donne du temps en plus (*+15 min*, ou ce que vous choisissez). | [![Importer le blueprint de fin de temps](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Ftime_is_up.yaml) |
| **A few minutes left, extra time from the notification** | Quand il reste 10 minutes de jeu avant la limite du jour (l'événement *Temps de jeu bientôt écoulé*), une notification sur le téléphone avec le jeu, les minutes restantes et un bouton qui donne du temps en plus. | [![Importer le blueprint des dernières minutes](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Ftime_warning.yaml) |
| **Extra time when…** | Du temps en plus quand quelque chose arrive : une entrée activée (les tâches faites), un bouton ou une télécommande pressés, un tag scanné ; puis ce que vous voulez (désactiver l'entrée). | [![Importer le blueprint de temps en plus](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fextra_time.yaml) |
| **Bedtime reminder** | Une notification quelques minutes avant *Coucher*, pendant qu'un jeu est joué (ou chaque jour). | [![Importer le blueprint de rappel du coucher](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fbedtime_reminder.yaml) |
| **Still playing after bedtime** | Quand un jeu est joué entre *Coucher* et *Lever* : le coucher est arrivé avec un jeu en cours, ou un jeu a été lancé dans la nuit. Pour quand le minuteur de jeu est désactivé, ou que l'alarme ne fait que prévenir. | [![Importer le blueprint still playing after bedtime](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fafter_bedtime.yaml) |
| **Play ends in X minutes** | Une notification quelques minutes avant que le jeu doive s'arrêter (la fin de la limite du jour ou le coucher, le premier des deux), avec le jeu en cours ; quand c'est la limite, un bouton donne du temps en plus. | [![Importer le blueprint de fin de jeu](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Ftime_left.yaml) |
| **The console stopped answering** | Quand la console (ou son agent) est hors ligne depuis un moment (30 minutes, ou ce que vous réglez), pendant les heures que vous choisissez : une notification sur le téléphone. | [![Importer le blueprint de console hors ligne](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fconsole_offline.yaml) |
| **Evening summary** | Le temps de jeu du jour à une heure fixe : le total, celui de chaque enfant (quand la console a lu les comptes) et les jeux les plus joués ; rien un jour sans jeu, sauf si vous le demandez. | [![Importer le blueprint evening summary](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fevening_summary.yaml) |
| **Weekly summary** | Une fois par semaine, le temps de jeu des sept derniers jours et les jeux les plus joués. | [![Importer le blueprint de résumé de la semaine](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fweekly_summary.yaml) |
| **Annonce vocale avant la fin du jeu** | Quelques minutes avant que le jeu doive s'arrêter (fin de la limite du jour ou coucher, le premier des deux), un satellite Assist le dit à voix haute avec le jeu en cours, avec un carillon en option. Le message se modifie. | [![Importer le blueprint d'annonce vocale](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fannounce.yaml) |
| **Une autre limite les jours fériés et les vacances** | Les jours qu'une entité déclare libres (calendrier des vacances scolaires, capteur *Jour ouvré*, planning, interrupteur), la limite du jour de la console prend la valeur choisie tôt le matin, et quand l'entité change. Les autres jours gardent les limites de la semaine de la console. | [![Importer le blueprint des jours libres](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fholidays.yaml) |
| **Pont Lantern : une source ne répond plus** | Quand une source d'un pont Lantern ne répond pas depuis un moment (5 minutes, ou ce que vous réglez), une notification sur le téléphone avec un bouton qui demande au pont de relire ses sources. | [![Importer le blueprint de source du pont hors service](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fbridge_source_down.yaml) |
| **Pont Lantern : relire quand une machine revient** | Quand la machine qui contient vos jeux s'allume ou revient sur le réseau, le pont relit ses sources au bout d'une minute (ou ce que vous réglez). | [![Importer le blueprint de relecture au retour d'une machine](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fbridge_rescan_when_back.yaml) |
| **PlayShelf : un téléchargement terminé, en échec, ou la file vide** | Une notification sur le téléphone quand PlayShelf termine un téléchargement (avec le titre du jeu), qu'un échoue (avec la raison) ou que sa file est vide ; vous choisissez lesquels. | [![Importer le blueprint des téléchargements PlayShelf](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fboreale-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fboreale%2Fshelf_download_done.yaml) |

Ceux qui donnent du temps en plus, et celui qui règle une limite les jours libres, demandent *Les ordres peuvent changer le
temps de jeu* activé sur la console. Leurs notifications et l'annonce vocale sont en anglais :
changez le texte dans l'automatisation (le message de *Time is up* est l'une
de ses entrées), ou dans la copie du blueprint dans
`blueprints/automation/boreale/`.

Un tableau de bord tout prêt (aujourd'hui, temps en plus, coucher et les
14 derniers jours, en sections) est dans
[`dashboards/boreale.yaml`](dashboards/boreale.yaml) : collez-le dans l'éditeur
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

## 🚧 Limites connues

- PlayGuard tourne sur une console sous firmware personnalisé (Atmosphère) ; il
  n'y en a pas pour la Nintendo Switch 2.
- Certaines choses ne sont jamais possibles depuis Home Assistant, par
  conception de PlayGuard : lire, définir ou changer le code PIN, supprimer le
  contrôle parental, dissocier l'application mobile.
- Tant que la console est hors ligne, un contrôle montre sa dernière valeur
  jusqu'à ce que la console sorte de veille et exécute ce qui a été changé
  (l'ordre attend sur le broker).
  Avec *Demander sur la console*, un ordre attend aussi que quelqu'un le
  confirme sur la console (événement `command_waiting`) ; avec *Les refuser*,
  rien n'est appliqué.
- Sans *Les ordres peuvent changer le temps de jeu*, les limites, l'heure du
  coucher, le temps en plus, le blocage de tous les jeux et les profils sont
  refusés (l'appareil d'origine de la console masque plutôt ces entités).
- Seuls les préfixes par défaut sont découverts (`playguard`, et `boreale`
  sur l'arbre de Boréale) ; une console sous un autre préfixe s'ajoute à la
  main.
- *Jeu en cours* est inconnu tant que PlayGuard est ouvert (et renseigné par
  l'agent sinon) ; la semaine et les noms des jeux demandent que PlayGuard
  lui-même ait tourné.
- Les statistiques n'ont que les journées terminées que la console gardait
  encore (les 14 dernières) au moment où l'intégration a été configurée.
  Celles de chaque compte viennent de la semaine de PlayGuard (ses 7 derniers
  jours, PlayGuard lui-même doit avoir tourné) : une semaine sans PlayGuard
  laisse un trou.
- Les identifiants d'entités peuvent différer de ceux de l'appareil MQTT
  d'origine de la console.

## 🩺 Dépannage

<details>
<summary>Aucune console PlayGuard dans <em>Découvertes</em></summary>

La console ne publie rien sur le broker qu'utilise Home Assistant, ou publie
sous un autre préfixe. Sur la console, *Console › Accès à distance › État*
doit afficher *En ligne* (PlayGuard ouvert, ou son agent actif), avec le même
broker que l'intégration MQTT de Home Assistant. Un préfixe autre que
`playguard` (ou `boreale`, sur l'arbre de Boréale) n'est jamais découvert : ajoutez la console à la main, où elle est
listée (un préfixe d'un ou deux niveaux) ou ajoutée par son identifiant.
</details>

<details>
<summary>« Cette console n'a rien publié sur le broker sous ce préfixe. »</summary>

Lors d'un ajout à la main ou d'une reconfiguration, aucun état n'est venu de cet
identifiant de console sous ce préfixe. Vérifiez l'identifiant (*Accès à
distance › Identifiant de la console* : celui de l'emuMMC diffère de celui de la
sysMMC), le préfixe (`topic_prefix` dans `sync.conf`), et que le lien de la
console a été en ligne au moins une fois sur ce broker.
</details>

<details>
<summary>« L'intégration MQTT n'est pas encore configurée »</summary>

PlayGuard parle à Home Assistant par l'intégration MQTT : configurez-la
d'abord, sur le même broker que la console, puis ajoutez PlayGuard.
</details>

<details>
<summary>Toutes les entités sont indisponibles</summary>

La console est hors ligne (*En ligne* est désactivé) : en veille, éteinte, hors
du Wi-Fi, ou PlayGuard fermé sans son agent. Les entités reviennent quand elle
est de nouveau en ligne. Les ordres envoyés par les actions entre-temps
attendent sur le broker.
</details>

<details>
<summary>« Les ordres ne peuvent pas changer le temps de jeu… » / « La console refuse les ordres… » / « PlayGuard est en mode lecture seule sur cette console… »</summary>

La console refuserait l'ordre, donc Home Assistant ne l'envoie pas. Activez
*Les ordres peuvent changer le temps de jeu*, ou réglez *Ordres reçus* sur autre
chose que *Les refuser*, dans PlayGuard › *Console › Accès à distance*.
Le mode lecture seule signifie un firmware que PlayGuard ne prend pas encore en
charge : mettez PlayGuard à jour.
</details>

<details>
<summary>Un ordre est envoyé mais rien ne se passe</summary>

Avec *Demander sur la console*, PlayGuard demande sur la console avant de
l'exécuter (événement `command_waiting` quand l'agent le garde). Une console en
veille l'exécute quand elle sort de veille. *Dernier ordre* et l'entité
*Événements* disent ce qu'il est devenu ; un refus crée alors une notification.
</details>

<details>
<summary>Réparation : « … publie de nouveau son propre appareil Home Assistant »</summary>

L'appareil MQTT d'origine de la console est revenu à côté de celui de cette
intégration, donc chaque entité apparaît deux fois. La réparation demande de
nouveau à la console de le désactiver. S'il revient, mettez PlayGuard à jour, ou
désactivez *Créer l'appareil dans Home Assistant (découverte MQTT)* dans
PlayGuard › *Console › Accès à distance*. Pour garder plutôt l'appareil
d'origine de la console, désactivez l'option *Remplacer l'appareil Home
Assistant d'origine de la console*.
</details>

<details>
<summary>Réparation : « … une fonction est de nouveau active »</summary>

La console avait une fonction désactivée (le minuteur de jeu, la limite de la
semaine ou les pauses yeux) : l'intégration a donc désactivé les capteurs qui
n'affichaient rien. La fonction est de nouveau active : choisissez *Les
activer* ou *Les laisser désactivées*. Dans les deux cas, on ne vous le
redemande pas pour ces capteurs, et l'intégration ne désactive jamais un
capteur que vous avez activé vous-même.
</details>

<details>
<summary>Réparation : « … fait tourner un ancien agent PlayGuard »</summary>

PlayGuard a été mis à jour sur la console, mais pas son agent : sa mise à jour,
proposée au démarrage, a été remise à plus tard. Mettez-le à jour dans
PlayGuard › *Console › Modules facultatifs › Agent du lien*. La réparation
disparaît quand les deux versions sont les mêmes.
</details>

<details>
<summary>Réparation : « PlayGuard est fermé sur … depuis N h »</summary>

La console est allumée mais PlayGuard n'est pas ouvert depuis le délai réglé
dans les options (*Alerter quand PlayGuard reste fermé*, 24 heures par défaut) :
seul son agent travaille entre-temps. Ouvrez PlayGuard sur la console. La
réparation disparaît dès qu'il est ouvert, ou si le délai est allongé ou mis à 0.
</details>

<details>
<summary>Réparation : « … parle un protocole PlayGuard plus récent »</summary>

Le PlayGuard de la console est plus récent que cette intégration : mettez-la à
jour (*Paramètres › Mises à jour*). D'ici là, un document de ce schéma plus récent
n'est pas lu : ses entités gardent ce que disait le dernier document connu (ou
restent inconnues), aucune entité n'est supprimée, aucune statistique n'en
est importée et une action n'attend pas la réponse à son ordre (l'ordre reste
sur le broker).
</details>

<details>
<summary>Réparation : « … refuse les ordres de Home Assistant » / « … ne laisse pas les ordres changer le temps de jeu » / « PlayGuard est en lecture seule sur … »</summary>

Un ordre a été refusé à cause d'un réglage de la console (ici, avant de
l'envoyer, ou par la console). La réparation dit quel réglage changer dans
PlayGuard › *Console › Accès à distance*, ou de mettre PlayGuard à jour ; elle
disparaît d'elle-même dès que l'état de la console montre le changement.
</details>

<details>
<summary>Le graphique des statistiques est vide</summary>

Les statistiques demandent l'enregistreur (actif par défaut), et ne contiennent
que les journées terminées : la première apparaît après le premier cycle de la
console passé minuit. Choisissez la statistique `playguard:<console id>_play_time`
(ou celle d'un jeu, ou d'un compte) dans une carte *Graphique des statistiques*.
</details>

Pour tout le reste, téléchargez les diagnostics (*Paramètres › Appareils et
services › Boréale for Nintendo Switch › ⋮ › Télécharger les diagnostics* : les derniers documents
et le dernier rapport de la console, sans les noms) et ouvrez un
[ticket](https://github.com/JigSawFr/boreale-ha/issues).

## 🧹 Désinstallation

1. *Paramètres › Appareils et services › Boréale for Nintendo Switch*, puis pour chaque console
   *⋮ › Supprimer*. Supprimer l'entrée d'une console demande à la console de
   publier de nouveau son propre appareil Home Assistant (une console en veille
   le fait quand elle sort de veille), et efface la version de l'intégration
   sur le broker (PlayGuard ne signale plus ses nouvelles versions) ; pour vous
   passer de l'appareil de la console, désactivez *Créer l'appareil dans Home
   Assistant* dans PlayGuard.
2. *Paramètres › Marketplace › Boréale for Nintendo Switch › ⋮ › Désinstaller*
   (la suppression de l'entrée de la dernière console le propose aussi) ; à la
   main : supprimez `custom_components/boreale`. Redémarrez Home Assistant.
3. Les statistiques à long terme restent dans l'enregistreur : supprimez-les
   dans *Paramètres › Outils › Statistiques* si vous n'en voulez plus.

Rien d'autre ne reste sur le broker : la console efface chaque ordre une fois
traité. Pour que la console arrête complètement de publier, désactivez *Lien à
distance* dans PlayGuard.

## 📡 Ce qu'elle fait sur le broker

Elle lit `playguard/<id>/state`, `system`, `games`, `availability`, `activity`,
`activity/<date>`, `names`, `week`, `event`, `report` et `icon/+`, et publie les mêmes
ordres scalaires retenus que les entités natives sur
`playguard/<id>/<entity>/set` (la console efface chacun une fois traité), et
sa version, retenue, sur `playguard/<id>/integration`. Sur l'arbre de
Boréale, les topics de la console elle-même (`availability`, `capabilities`,
`system`, `icon/+`, `integration`) sont sous `boreale/<id>/`, le reste sous
`boreale/<id>/playguard/`. Hors du broker, elle
lit la dernière release de PlayGuard sur `api.github.com` (l'entité de mise à
jour *PlayGuard*). L'ajout d'une console à
la main écoute `+/+/state`, `+/+/+/state` et `+/+/+/+/state` quelques
secondes, pour lister les
consoles qui y sont. Chaque document porte un `schema` (absent : 1) : un
schéma plus récent que celui de l'intégration n'est pas lu (une réparation le
signale), un champ inconnu est ignoré. Le contrat est le
[`docs/sync-protocol.md`](https://github.com/JigSawFr/PlayGuard/blob/main/docs/sync-protocol.md)
de PlayGuard (en anglais).

**Ce que le broker protège.** Quiconque peut publier sur les topics d'une
console peut lui envoyer un ordre ou inventer son état : c'est le broker qui
décide qui le peut. Refuser les clients anonymes, passer par TLS, laisser Home
Assistant n'écrire que les ordres `…/set` et sa version, et la console que son
propre arbre. Un `acl_file` Mosquitto prêt à copier est dans
[Securing the broker](https://github.com/JigSawFr/boreale-ha/blob/main/docs/broker-security.md)
(en anglais).

**Les documents sont bornés.** Un document retenu de plus de 256 Kio (1 Mio pour
la liste des jeux, la seule qui grandit avec la bibliothèque) ou imbriqué sur
plus de 32 niveaux n'est pas lu : l'intégration garde le dernier bon et écrit
un avertissement dans le journal la première fois (ensuite en debug), pour
qu'un client du broker qui déraille ne puisse pas épuiser la mémoire de Home
Assistant. Les documents d'une console sont très en dessous des deux limites.

## 🤝 Aide, sécurité et contribution

- Un problème avec l'intégration : [Obtenir de l'aide](https://github.com/JigSawFr/boreale-ha/blob/main/.github/SUPPORT.md) (en
  anglais) dit où demander ; un rapport de bug demande les diagnostics de la
  console (la page de l'appareil, *⋮ › Télécharger les diagnostics* : sans les
  noms ni les identifiants de compte).
- Un problème de sécurité : en privé, comme le dit [SECURITY.md](https://github.com/JigSawFr/boreale-ha/blob/main/SECURITY.md)
  (en anglais), jamais dans un ticket public.
- Travailler sur l'intégration (tests, couverture, échelle de qualité, parité
  avec la table des entités de PlayGuard, traductions, versions) :
  [CONTRIBUTING.md](https://github.com/JigSawFr/boreale-ha/blob/main/CONTRIBUTING.md) (en anglais). Les changements sont listés
  dans [CHANGELOG.md](https://github.com/JigSawFr/boreale-ha/blob/main/CHANGELOG.md).
- Soutenir PlayGuard : [GitHub Sponsors](https://github.com/sponsors/JigSawFr)
  ou [Ko-fi](https://ko-fi.com/jigsawfr).

## 🧭 Comment c'est fait

[![Human-led, AI-assisted](https://raw.githubusercontent.com/JigSawFr/boreale/main/branding/badge-ai.svg)](https://boreale.dev/fr/how/?utm_source=github&utm_medium=readme)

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

## 📜 Licence

**GPLv3** (voir [`LICENSE`](https://github.com/JigSawFr/boreale-ha/blob/main/LICENSE)), comme PlayGuard. Maintenu par [JigSawFr](https://github.com/JigSawFr).

<sub>Ni affilié à Nintendo ni au projet Home Assistant, ni approuvé par eux. Nintendo Switch est une marque de Nintendo.</sub>
