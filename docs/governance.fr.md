# Contexte et gouvernance des tâches

Harpia sépare à dessein deux choses qui finissent souvent en désordre : ce qui
est vrai **maintenant** sur le projet, et l'historique de ce qui s'est déjà
passé. Le premier vit dans `.harpia/context/` ; le second, dans
`.harpia/tasks/`.

```text
.harpia/
├── context/
│   ├── index.md          <- le routeur : dit quoi lire, et quand
│   ├── current_state.md  <- l'état courant, vérifié
│   ├── architecture.md
│   ├── modules.md
│   ├── decisions.md
│   ├── objectives.md
│   └── observability.md
└── tasks/
    ├── current.md        <- la tâche active (état local, hors PR)
    ├── past/             <- tâches promues et archivées
    │   └── findings/     <- bundles de findings par tâche
    ├── backlog/
    └── future/
```

L'index du contexte est la porte d'entrée : il oriente agents et humains vers
les faits pertinents et maintenus, sans tout déverser d'un coup. La tâche
active définit le périmètre courant et conserve les preuves du travail.
Ensemble, ils racontent l'histoire complète : le contexte dit ce qui vaut
aujourd'hui ; l'historique des tâches dit ce qui s'est passé, pourquoi chaque
décision a été prise et quelles exceptions ont été autorisées.

Une conséquence pratique pour vous, en contribuant : seul ce qui se trouve
dans `.harpia/tasks/past/` (tâches archivées et leurs bundles de findings)
voyage dans la pull request. La tâche active et l'identité locale de votre
instance sont l'état de votre machine — elles restent dehors, comme le prévoit
le [guide de contribution](../CONTRIBUTING.fr.md).

Qui maintient le contexte après l'implémentation et la révision ? Le
`context-reviewer`. Sa règle est simple : le contexte se maintient, il ne
s'accumule pas — rien de transformer les documents en journal d'activité sans
fin. Chaque rafraîchissement lance aussi un audit de santé du contexte : les
tailles des documents suivent des lignes d'alerte indicatives enregistrées dans
l'index du contexte, pas des règles rigides — franchir une ligne déclenche une
revue sémantique documentée, jamais une division automatique, et un document
cohérent au-dessus de sa ligne est légitime. La réorganisation se fait par
couture de domaine avec une justification enregistrée (couture de domaine,
pattern d'accès, test d'absorption) ; `decisions.md` ne garde que les décisions
à impact prospectif déclarant décision, motivation et validité ; et les
documents d'état croissent par nécessité, chaque ajout remplaçant un texte
obsolète ou enregistrant un fait genuinement nouveau.
