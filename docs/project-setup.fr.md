# Configuration de projet

Deux chemins préparent un dépôt pour Harpia : `harpia init`, pour les projets
en général, et `harpia dev setup`, pour celles et ceux qui vont travailler sur
Harpia lui-même. Pour compléter le tableau : `harpia reconcile` maintient
l'index central de coordination aligné sur les identités locales, et les
worktrees Git peuvent naître comme instances dérivées.

## Créer un projet : `harpia init`

Sous le capot, c'est un flux typé de la CLI vers l'engine :

```text
harpia init
  -> valide le répertoire courant et cherche les conflits
  -> vous demande le nom du dépôt et les modèles
  -> vous choisissez la politique du dépôt
  -> confirmation explicite
  -> requête typée vers l'engine
  -> squelette de contexte et de tâches
  -> matérialise planner ou adopter, context-reviewer et les réviseurs
  -> écrit les fichiers via le writer borné
  -> tente l'enregistrement dans l'index central (au mieux)
```

Concrètement :

- tout se passe dans le répertoire où vous vous trouvez ;
- en présence d'un conflit dur (par exemple un `.harpia` déjà existant), il
  s'arrête **avant** toute interaction ou écriture ;
- crée `.harpia/project.yml` et le squelette de contexte/tâches ;
- matérialise les agents canoniques dans le harness configuré ;
- préserve les fichiers natifs sans rapport qui étaient déjà là ;
- demande confirmation avant de remplacer une cible exacte de Harpia ;
- n'écrit que via le writer borné, avec validation de chemins et rollback ;
- ne génère pas de code d'application et ne devine pas la stack complète.

Harnesses pris en charge : OpenCode, Codex et Claude Code.

## Se préparer à contribuer : `harpia dev setup`

C'est la commande de celles et ceux qui vont toucher à Harpia lui-même :

```text
harpia dev setup
  -> valide le checkout et le cœur installé
  -> charge le harness global configuré
  -> normalise les métadonnées locales
  -> planifie le profil de contributeur curaté
  -> matérialise agents et skills enregistrés
  -> tente l'enregistrement dans l'index central (au mieux)
```

Un détail important : si l'enregistrement dans l'index central échoue, **rien
n'est défait** — les fichiers locaux restent tels quels. Le writer borné ne
fait de rollback que de ses propres échecs d'écriture/de matérialisation.

Le profil de contributeur donne au travail d'implémentation un périmètre
restreint au dépôt, et à l'architect une autorité typée d'inspection et de
coordination Git. Là où le harness ne peut pas appliquer une règle pour de
vrai, c'est dit ouvertement comme une limite au mieux — jamais vendue comme une
garantie.

## Réconciliation : `harpia reconcile`

`harpia reconcile [DIRECTORY]` compare le graphe local d'instances avec
l'index central de coordination. Réservée à la CLI (aucun outil MCP
correspondant), elle s'applique par défaut — utilisez `--check` pour simplement
regarder — et ne corrige que ce qui peut l'être sans risque : les localisateurs
déplacés et les arêtes de dérivation divergentes, et uniquement pour les
instances présentées localement. Elle n'enregistre jamais les instances en
attente d'elle-même, ne supprime jamais les entrées obsolètes et ne réécrit
jamais les entrées en conflit.

## Worktrees Git

`harpia worktree` crée des worktrees Git avec une préparation Harpia optionnelle
(`--prepare none|recreate|copy`) ; lorsqu'il est préparé, le destinaire naît
comme instance dérivée, avec sa propre identité. La même capacité existe via MCP
sous le nom `create_worktree`.
