# Fonctionnalités en détail

Retour au [README](../../README.fr.md).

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
