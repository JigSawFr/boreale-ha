# Entités

Retour au [README](../../README.fr.md).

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

**Événement** : *Événements*, voir [événements](actions-and-events.md#-événements).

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
