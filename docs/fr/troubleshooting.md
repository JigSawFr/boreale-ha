# Limites, dépannage et désinstallation

Retour au [README](../../README.fr.md).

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
services › Boréale › ⋮ › Télécharger les diagnostics* : les derniers documents
et le dernier rapport de la console, sans les noms) et ouvrez un
[ticket](https://github.com/boreale-labs/boreale-ha/issues).

## 🧹 Désinstallation

1. *Paramètres › Appareils et services › Boréale*, puis pour chaque console
   *⋮ › Supprimer*. Supprimer l'entrée d'une console demande à la console de
   publier de nouveau son propre appareil Home Assistant (une console en veille
   le fait quand elle sort de veille), et efface la version de l'intégration
   sur le broker (PlayGuard ne signale plus ses nouvelles versions) ; pour vous
   passer de l'appareil de la console, désactivez *Créer l'appareil dans Home
   Assistant* dans PlayGuard.
2. *Paramètres › Marketplace › Boréale › ⋮ › Désinstaller*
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
[`docs/sync-protocol.md`](https://github.com/boreale-labs/PlayGuard/blob/main/docs/sync-protocol.md)
de PlayGuard (en anglais).

**Ce que le broker protège.** Quiconque peut publier sur les topics d'une
console peut lui envoyer un ordre ou inventer son état : c'est le broker qui
décide qui le peut. Refuser les clients anonymes, passer par TLS, laisser Home
Assistant n'écrire que les ordres `…/set` et sa version, et la console que son
propre arbre. Un `acl_file` Mosquitto prêt à copier est dans
[Securing the broker](https://github.com/boreale-labs/boreale-ha/blob/main/docs/broker-security.md)
(en anglais).

**Les documents sont bornés.** Un document retenu de plus de 256 Kio (1 Mio pour
la liste des jeux, la seule qui grandit avec la bibliothèque) ou imbriqué sur
plus de 32 niveaux n'est pas lu : l'intégration garde le dernier bon et écrit
un avertissement dans le journal la première fois (ensuite en debug), pour
qu'un client du broker qui déraille ne puisse pas épuiser la mémoire de Home
Assistant. Les documents d'une console sont très en dessous des deux limites.
