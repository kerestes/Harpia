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
  -> sélectionne un harness enregistré et traite System One et les modèles locaux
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
- il ne sélectionne que les harness enregistrés ; les harness détectés ou
  compatibles mais non enregistrés restent informatifs, et l'absence de harness
  enregistré arrête le flux avant toute écriture ;
- si System One est `undecided`, il demande s'il faut le configurer maintenant ;
  un refus applique explicitement l'état `none` et affiche l'indication
  `harpia systemone set` ;
- le flux interactif recueille toujours les modèles locaux du projet ; les
  préférences globales ne servent que de suggestions ou de repli ;
- crée `.harpia/project.yml` et le squelette de contexte/tâches ;
- matérialise planner ou adopter selon le mode, context-reviewer et la paire de
  réviseurs dans le harness configuré, pas le profil canonique complet, et
  persiste le harness sélectionné dans le projet ;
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
  -> sélectionne un harness enregistré
  -> traite System One en attente et les modèles locaux du projet
  -> normalise les métadonnées locales
  -> planifie le profil de contributeur curaté
  -> matérialise agents et skills enregistrés
  -> tente l'enregistrement dans l'index central (au mieux)
```

Un détail important : si l'enregistrement dans l'index central échoue, **rien
n'est défait** — les fichiers locaux restent tels quels. Le writer borné ne
fait de rollback que de ses propres échecs d'écriture/de matérialisation.

Dans le checkout Harpia, `harpia dev setup --check` prévisualise sans écrire
dans le checkout ni l'index ; `--check --json` produit du JSON. `--json` exige
`--check`. Le démarrage de la CLI peut néanmoins créer la racine gérée et
écrire un journal. `--repair` répare explicitement les métadonnées invalides
éligibles seulement si leur identité est valide indépendamment et si leur
version entière de schéma n'est pas plus récente ; il crée un
`project.yml.bak` identique aux octets d'origine sans écraser un fichier
existant. Chemins dangereux, identité invalide, versions plus récentes ou non
ordonnables et conflits du graphe sont refusés. Les éventuels orphelins
anciens sont signalés, pas supprimés. `--refresh` préautorise le remplacement
des cibles générées modifiées et annoncées ; sinon, une confirmation est
nécessaire. Prévisualisez ces modes avec `--check` avant application. La
vérification des snapshots n'est pas un compare-and-swap atomique et le
rollback n'est pas une récupération durable après panne.

## Modèles et diagnostics

`harpia models show` affiche les affectations actuelles des réviseurs et les
paramètres System One en lecture seule ; `--global` ou `--local` affiche aussi
la portée brute correspondante, et `--json` produit du JSON. Les déclarations du
projet pour le harness configuré priment sur les préférences de l'installation ;
un seul modèle est partagé par les deux réviseurs. Prévisualisez les changements
avec `harpia models set --global --dry-run provider/model` ou
`harpia models clear --local --dry-run`. Set accepte un ou deux identifiants ;
set et clear exigent exactement une option parmi `--global` et `--local`. Sans
`--dry-run`, ils écrivent dans cette portée sans rematérialiser les agents.
Les paramètres System One sont seulement affichés ici. Le masquage des
identifiants en forme d'URL peut les rendre indiscernables ; n'y mettez pas
d'identifiants secrets.

`harpia status --directory . --json` présente les éléments de l'installation,
du projet, de l'index et des réviseurs ; `harpia doctor --directory . --json`
vérifie aussi la santé et la réconciliation sans l'appliquer. Certains
contrôles peuvent être indisponibles. Status renvoie 0 pour les constats
signalés ; doctor renvoie 1 pour les erreurs. Les deux peuvent échouer et le
démarrage de la CLI peut écrire un journal géré. Les identifiants en forme
d'URL non HTTP peuvent exposer des secrets dans les diagnostics : évitez d'y
placer des secrets.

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
