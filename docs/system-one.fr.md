# System One : une aide à la décision, dans des limites claires

Un point que Harpia prend au sérieux dès la conception : responsabilité de
l'agent et identité du modèle sont deux choses différentes. Un projet peut
utiliser un modèle pour implémenter, un autre pour architecturer, d'autres
encore pour réviser — et la configuration de révision préférée utilise
justement des familles différentes quand l'environnement le permet, pour ne
pas répéter les mêmes angles morts.

```text
Tâche approuvée
      |
      v
Modèle qui implémente
      |
      v
Changements vérifiés
      |
      +-------------------+
      v                   v
Modèle réviseur A     Modèle réviseur B
      \                   /
       +-----------------+
               v
   Preuves consolidées
```

System One est le côté sobre et structuré de ce dessin hybride. Au lieu de
demander à un grand modèle de faire toute l'ingénierie, il répond à de petites
questions bien formées. Aujourd'hui (et en évolution), il soutient :

- la découverte de technologies à partir du catalogue ;
- la classification du projet et du contexte ;
- la recommandation de gates optionnelles ;
- la révision de la révision — l'analyse des findings ;
- le signalement de preuves manquantes ou d'un périmètre qui cherche à
  grandir sans que personne ne s'en aperçoive.

Le travail lourd, qui demande un raisonnement contextuel profond —
architecture, implémentation, conception de tests, révision indépendante et
consolidation des preuves — reste aux agents System Two.

## Comment System One tourne aujourd'hui

Une installation neuve commence avec `decider.provider: undecided`. Il s'agit
d'un état d'attente sûr : endpoint, modèle et référence d'authentification sont
nuls, sans création de client ni lecture de credential. Configurez ensuite le
fournisseur avec `harpia systemone set`.

Trois façons de tourner, toutes explicites dans votre configuration :

- **Ollaya**, le service compatible configuré (local ou distant, selon
  l'endpoint) ;
- **Jev/TypeSafe**, authentifié, avec un endpoint fixe ;
- **aucun** (`decider.provider: none`) — dans ce mode, aucun client HTTP n'est
  créé, aucune credential n'est consultée, et le reste du MCP continue de
  fonctionner normalement.

Harpia ne change jamais de fournisseur de lui-même et ne bascule pas de l'un à
l'autre. Les credentials Jev vivent à un seul endroit : le fichier local
protégé `<platformdirs user data path>/harpia/secrets/jev`, hors de la racine
gérée jetable, avec un répertoire en mode `0700` et un fichier en `0600`.
Chemin dangereux, lien symbolique, fichier non régulier ou mauvais propriétaire ?
Échec fermé, sans tenter un autre chemin. Le fichier est lu une fois par
processus MCP, à la première décision nécessitant Jev, et relu au redémarrage
du processus. Ni keyring, ni variable d'environnement en plan B, ni CLI de
gestion de secrets.

### Tentatives, attentes et timeouts

Chaque client fournisseur essaie au plus trois fois. Il ne réessaie que les
échecs de connexion/pré-transmission et les réponses HTTP 408, 429 et 5xx — un
timeout de lecture, une erreur d'authentification, une réponse malformée et
compagnie sont terminaux, sans nouvel essai. Un `Retry-After` valide est
respecté jusqu'au plafond de cinq secondes par attente ; sans lui, le repli est
de 0,5 s puis 1 s. Comme réessayer peut coûter du temps et de l'argent, les
diagnostics restent assainis : ni credential ni corps de réponse ne fuient.

Par défaut : Ollaya garde le timeout de requête configuré (120 s dans le modèle
généré) ; Jev nouvellement généré utilise 30 s pour les requêtes et 5 s pour la
connexion.

### Deux détails à connaître

La découverte de modèles Jev peut retourner un alias, pendant qu'une réponse
signale le modèle réellement utilisé. C'est un comportement connu et préservé.
Et la politique de confiance de la révision de findings est neutre vis-à-vis du
fournisseur : la calibration observée chez Jev et chez Ollaya n'est pas supposée
équivalente.

Pour finir, la limite qui ne change jamais : System One peut recommander et
classifier — jamais écarter des findings en silence, autoriser une
implémentation, approuver un changement d'architecture ni promouvoir une tâche.

Pendant `harpia init` ou `harpia dev setup` en mode interactif, l'état
`undecided` demande s'il faut configurer System One. Un refus choisit
explicitement `none` et affiche l'indication `harpia systemone set` ; il ne
s'agit pas d'un basculement implicite. Les modèles du projet sont recueillis
séparément ; les préférences globales ne sont que des suggestions ou un repli
pour la matérialisation des réviseurs.
