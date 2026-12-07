# Prise en main

Retour au [README](../../README.fr.md).

## 🎮 Appareils pris en charge

- Les consoles **Nintendo Switch** (le modèle d'origine, le modèle OLED, la
  Lite) sous Atmosphère, avec un PlayGuard qui a *Console › Accès à
  distance*. Ce que PlayGuard lui-même prend en charge est sur sa page
  [compatibilité](https://github.com/boreale-labs/PlayGuard/blob/main/docs/fr/compatibility.md) :
  testé sur les firmwares 22.0.0 à 23.0.1 (Atmosphère 1.11.x à 1.12.1) ; sur un firmware
  plus récent, il s'ouvre en lecture seule, et chaque ordre est refusé jusqu'à
  ce qu'une version de PlayGuard le prenne en charge ; avant le firmware 21.0.0,
  il n'a pas de minuteur (limites, heure du coucher, temps en plus, verrou de
  console).
- La **sysMMC et l'emuMMC** d'une console sont deux appareils : chacune a son
  propre contrôle parental et son propre identifiant de console.
- Un **pont Lantern** ([lantern-bridge](https://github.com/boreale-labs/lantern-bridge), 0.1 ou plus récent) : son état, sa version et ses compteurs, poussés par MQTT. Voir *Configuration › Un pont Lantern*.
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
   [guide Home Assistant](https://github.com/boreale-labs/PlayGuard/blob/main/docs/home-assistant.fr.md)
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
   `https://github.com/boreale-labs/boreale-ha`, type *Intégration* ; ou le
   premier bouton en haut de cette page (My Home Assistant ouvre le dépôt dans
   votre Marketplace, et propose de l'ajouter). Ajouter un dépôt depuis un
   lien demande de connecter un compte GitHub, une fois. Dans PlayGuard,
   *Accès à distance › Home Assistant › Installer l'intégration Home
   Assistant* affiche les deux mêmes boutons en QR codes, pour un téléphone.
2. Ouvrez **Boréale**, puis *Installer* : la Marketplace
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
*Pré-version* de l'appareil du dépôt Boréale dans
*Paramètres › Appareils et services › Marketplace* (désactivé par défaut :
activez-le d'abord sur la page de l'appareil) ; la mise à jour propose alors
aussi les pré-versions, et la version une fois publiée. Désactivez-le pour
rester sur les versions : la prochaine remplace la pré-version.

À la main : téléchargez `boreale.zip` depuis la
[dernière version](https://github.com/boreale-labs/boreale-ha/releases/latest),
extrayez-le dans un dossier `custom_components/boreale` de votre
configuration, et redémarrez Home Assistant. Le zip de chaque version porte une
attestation de provenance de build : `gh attestation verify boreale.zip -R boreale-labs/boreale-ha`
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

1. Sélectionnez **Boréale** sous *Découvertes*.
2. Confirmez la console (son nom et son identifiant sont affichés). Rien à saisir.

**À la main** (une console qui n'est pas trouvée, ou un préfixe autre que
`playguard`) :

1. *Paramètres › Appareils et services › Ajouter une intégration › Boréale*.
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
*Ajouter une intégration › Boréale › Un pont Lantern*, et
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

*Paramètres › Appareils et services › Boréale › ⚙ (Configurer)* :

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
