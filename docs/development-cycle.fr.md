# Le cycle de développement

Harpia possède deux flux d'agents bien distincts — l'amorçage d'un projet et
le développement au quotidien — et un cycle canonique unique, centré sur la
tâche. Vous trouverez ici les deux flux, les commandes de niveau architect qui
font tourner le cycle et les commandes de développement utilisées dans le
dépôt lui-même.

## Les deux flux d'agents

### Amorçage de projet

`planner` et `adopter` n'apparaissent qu'à l'initialisation. Ils ne font pas
partie du parcours de développement normal.

Si le dépôt est vide :

```text
Dépôt vide
      |
      v
Planner
      |
      v
Contexte initial et plan du projet
```

S'il contient déjà du code :

```text
Dépôt avec du code
      |
      v
Adopter
      |
      v
Cartographie du dépôt et contexte initial
```

En résumé : le `planner` comprend et planifie un projet à partir de zéro ;
l'`adopter` inspecte une base de code existante et y monte le contexte Harpia.
Tous deux sont appelés lors de l'initialisation, quand c'est pertinent — ce ne
sont pas le chemin d'implémentation du quotidien.

### Développement normal

Le cycle du quotidien démarre toujours du même endroit : vous, l'architect et
une tâche approuvée.

```text
Opérateur humain
      |
      v
Architect et tâche approuvée
      |
      v
Agent d'implémentation — tests d'abord
      |
      v
Vérification centralisée
      |
      +------------------+------------------+
      v                  v                  v
  Réviseur 1        Réviseur 2       Gates spécialisés choisis
      \                  |                  /
       +-----------------+-----------------+
                         v
          Rapport de déviations consolidé
                         |
                         v
        Analyse des findings via MCP Harpia
                         |
                         v
                 Votre disposition
                   /            \
                  v              v
            Correction        Réviseur de contexte
                                     |
                                     v
                              Promotion finale
```

Quelques précautions sont intégrées à ce dessin : les réviseurs indépendants
font leur première évaluation sans lire le rapport l'un de l'autre ; les gates
spécialisés sont choisis selon le périmètre de la tâche et votre autorisation ;
et, après consolidation, l'architect lance l'analyse consultative via
`harpia_review_findings` **avant** de demander votre disposition. Consultative
pour de vrai : un résultat en attente, incertain ou indisponible reste visible
comme tel — il ne corrige pas les findings, ne change pas la sévérité et ne
promeut pas la tâche de son côté. Et la paire de réviseurs obligatoire reste
hors de la sélection des gates optionnelles, toujours. La revue finale de
contexte lance aussi l'audit de santé du contexte : alertes de taille contre
les lignes indicatives de l'index, cycle de vie des décisions, conditions de
création et dérive d'accumulation ; les divisions, retraites et consolidations
justifiées sont appliquées dans le même passage, et l'audit ne réécrit jamais
le contexte automatiquement.

## Le cycle canonique, en un schéma

```mermaid
flowchart TD
    O[Opérateur humain] --> A[Architect]
    A --> T[Tâche active approuvée]
    T --> D[Agent d'implémentation : tests et code]
    D --> V[Architect : vérification]
    V --> R1[Réviseur indépendant 1]
    V --> R2[Réviseur indépendant 2]
    V --> G[Gates spécialisés autorisés]
    R1 --> F[Findings consolidés]
    R2 --> F
    G --> F
    F --> A2[MCP Harpia : analyse de findings]
    A2 --> H{Votre disposition}
    H -->|Travail correctif| D
    H -->|Continuer| C[Réviseur de contexte]
    C --> P[Validation de l'architect]
    P --> E[Promotion autorisée]
```

La tâche active est le contrat que tout le monde partage. Y sont consignés :
objectif, périmètre et ce qui est hors périmètre ; fichiers autorisés ;
critères d'acceptation ; commandes de vérification et preuves ; qui révise
quoi ; la lignée des tâches correctives ; vos décisions et les contournements
autorisés ; et, à la fin, la preuve d'achèvement et le statut.

Un détail qui compte : les preuves de vérification doivent correspondre à
l'état du dépôt sous révision. Du code a changé après la vérification ? Il faut
revérifier avant la prochaine révision.

## Commandes de l'architect

Attention : ce ne sont pas des commandes de terminal. Ce sont des instructions
que vous donnez à l'agent architect.

### Mettre le cycle en marche

```text
Proceed with the canonical cycle.
```

À utiliser uniquement une fois le plan et le périmètre approuvés. À partir de
là, l'architect crée ou active la tâche, délègue l'implémentation au rôle nommé
dedans, lance la vérification déclarée, démarre la révision indépendante,
consolide les findings, lance l'analyse consultative et s'arrête à votre
disposition — sans rien approuver de son côté.

### Vérifier s'il reste des questions ouvertes

```text
Are there any open questions remaining?
```

C'est la dernière vérification avant d'implémenter, et c'est l'architect qui la
fait : il relit le plan, les décisions, le contexte, le dépôt et les tests
pertinents, et ne signale que ce qui reste réellement ouvert et peut peser sur
l'implémentation.

Ce que cette instruction ne fait **pas** :

- elle n'autorise pas l'implémentation ;
- elle ne délègue pas d'agents ;
- elle ne lance pas de révisions ;
- elle ne crée ni ne modifie la tâche active ;
- elle ne promeut aucune tâche.

Et le rappel qui va avec : un « continue » générique ne remplace pas
l'autorisation explicite de démarrer le cycle canonique.

## Commandes de développement

Harpia cible Python 3.11–3.15 et utilise `uv` :

```bash
uv sync --group dev
uv run harpia --version
```

Les vérifications du projet :

```bash
uv run pytest
uv run ruff check .
uv run mypy
uv build --wheel
```

Et pour voir tout ce que la CLI propose aujourd'hui :

```bash
uv run harpia --help
```

Pour contribuer — installer, préparer sa copie et ouvrir une PR pointant vers
une tâche promue — le pas-à-pas est dans le [guide de contribution](../CONTRIBUTING.fr.md).
