<p align="center">
  <img src="./logo_harpia.jpeg" alt="Logo Harpia" width="720">
</p>

<p align="center">
  🇬🇧 <a href="README.md">English</a> ·
  🇧🇷 <a href="README.pt-BR.md">Português</a> ·
  🇫🇷 <a href="README.fr.md"><strong>Français</strong></a>
</p>

# Harpia

### Hybrid Agent Routing & Pruned Index Architecture

**Un framework d'ingénierie logicielle assistée par IA, pensé pour connaître le contexte de votre projet.**

Plutôt que de traiter agents, skills et flux de travail comme trois mondes séparés — une simple collection de prompts, une simple bibliothèque de compétences ou un simple exécuteur de tâches —, Harpia les réunit en un seul système : il part du contexte du projet, choisit les agents et les skills pertinents pour chaque tâche, et construit un plan clair, dans le respect du périmètre approuvé et des vérifications exigées.

Concrètement, chaque pièce a son rôle : les agents enquêtent, implémentent, testent, révisent et entretiennent le contexte ; les skills apportent la connaissance technique ciblée ; les pipelines coordonnent qui fait quoi, et quand ; et l'humain garde la main sur les autorisations, les exceptions, les décisions d'architecture et la promotion finale. MCP assure la connexion avec les harnesses et outils compatibles, tandis que le contexte structuré de `.harpia` conserve ce qui fait foi, pourquoi chaque décision a été prise et sur quelle preuve repose chaque changement.

Par-dessus tout cela, Harpia ajoute une couche d'aide à la décision volontairement sobre, **System One** : elle aide à classer le contexte, à évaluer les propositions technologiques à partir du catalogue et à suggérer des gates optionnelles, pendant que des agents System Two — plus puissants — prennent en charge l'architecture, l'implémentation, les tests et la révision. System One donne un avis, il aide à décider ; l'autorisation reste toujours humaine. Il n'approuve jamais rien de son côté.

> **L'IA propose. Les preuves guident. Les humains autorisent.**

## Sommaire

- [Nos principes](#nos-principes)
- [Ce que Harpia fait déjà](#ce-que-harpia-fait-déjà)
- [Premiers pas](#premiers-pas)
- [Structure du dépôt](#structure-du-dépôt)
- [Contribuer](#contribuer)
- [Documentation complémentaire](#documentation-complémentaire)
- [Licence](#licence)

## Nos principes

Harpia repose sur quelques principes d'ingénierie simples. Ils servent à réduire le risque, pas à garantir que tout réussira.

### Tester d'abord, c'est protéger l'intention

Les longues sessions avec une IA ont tendance à s'éloigner peu à peu des exigences de départ. Écrire les tests avant d'implémenter transforme le comportement convenu en une spécification exécutable — une spécification qui reste là même quand le contexte initial du modèle a changé.

Pour tout changement de comportement, Harpia fait de ce cycle « tests d'abord » une partie à part entière du processus d'ingénierie :

```text
Un contexte ciblé et sobre
      |
      v
Bien comprendre les exigences
      |
      v
Spécification exécutable — RED
      |
      v
Implémentation — GREEN
      |
      v
Refactorisation et vérification
```

### Des réviseurs différents voient ce que l'auteur ne voit pas

Celui qui révise son propre code a tendance à reproduire les mêmes hypothèses qui ont mené au défaut d'origine. Des réviseurs indépendants, travaillant avec des modèles différents, repèrent plus facilement les interprétations divergentes, les détails manqués et même les hallucinations qu'une révision homogène laisserait passer.

Harpia sépare donc, autant que possible, qui implémente et qui révise — idéalement avec des modèles de familles ou de fournisseurs différents. Cela ne crée ni indépendance statistique ni garantie de correction ; cela augmente simplement les chances qu'une erreur passe devant plusieurs regards.

### L'IA décide dans un cadre — et c'est le processus qui fixe le cadre

Requêtes typées, validation du catalogue, contrats de tâche bien définis, frontières de permissions claires, écritures contrôlées, tests et preuves consignées : c'est cet ensemble qui délimite l'endroit où le modèle peut agir seul. Les agents probabilistes travaillent à l'intérieur de ces frontières — ce sont elles, et non le modèle, qui constituent l'architecture de l'application.

## Ce que Harpia fait déjà

Harpia est encore un MVP en phase initiale, mais il fournit déjà beaucoup de choses :

- l'initialisation de projet, avec identité locale d'instance et enregistrement de coordination centrale au mieux (best-effort) ;
- un flux de configuration dédié pour contribuer au dépôt Harpia lui-même ;
- un contexte de projet structuré et des enregistrements de gouvernance des tâches ;
- la matérialisation canonique de planner, adopter, context-reviewer et de la paire de réviseurs indépendants ;
- un registre de 86 skills portables, indépendantes du harness ;
- une composition hiérarchique des skills, entièrement typée ;
- la matérialisation pour OpenCode, Codex et Claude Code ;
- la découverte déclarative de technologies à partir du catalogue ;
- une aide à la décision adossée à Ollaya ou à Jev — ou sans aucun décodeur, si vous préférez ;
- un serveur MCP doté d'outils de statut, catalogue, stack, cycle de vie des tâches, gates, findings, skills, modèles des réviseurs et worktrees ;
- un cycle complet d'installation, de mise à jour et de suppression sous Linux, avec staging et reprise.

À noter : l'interopérabilité réelle avec les CLI de Codex et de Claude Code dépend de la présence de ces exécutables dans l'environnement, et l'application native des permissions reste au mieux (best-effort) là où le harness ne propose pas de contrôles équivalents.

Les instructions des agents et les contrats de gouvernance décrivent le cycle d'ingénierie canonique, que l'agent architect conduit de bout en bout — en conservant l'autorisation, la disposition et la promotion comme des décisions humaines explicites, à dessein.

## Premiers pas

### Installer sous Linux

Sans clone local, installez la dernière version stable avec le bootstrap fixé :

```bash
curl -fsSL https://raw.githubusercontent.com/kerestes/Harpia/v0.1.2/remote-install.sh | bash
```

Le bootstrap lie les métadonnées et les deux fichiers à une même release GitHub,
vérifie `SHA256SUMS`, puis utilise l'installeur existant dans un répertoire
temporaire. Cette méthode dépend du réseau et l'origine curl n'est pas
authentifiée indépendamment ; le mode sans terminal reste limité et les étapes
interactives échouent clairement.

Depuis un clone du dépôt Harpia, commencez par visualiser ce qui serait fait :

```bash
./install.sh --dry-run
```

Puis appliquez réellement l'installation :

```bash
./install.sh --apply
```

L'installeur prend en charge Python 3.11–3.15. Une installation neuve laisse System One indécis (« undecided ») ; configurez-le plus tard avec `harpia systemone set`. Les réglages System One et les préférences de modèles valides existants sont préservés lors d'une réinstallation. Il ne touche pas à vos fichiers de démarrage du shell, n'installe pas de pilotes GPU et ne supprime ni Ollaya, ni ses modèles, ni vos fichiers de projet. Le cycle complet est décrit dans [Installation, mise à jour et suppression](docs/installation.fr.md).

### Mettre à jour depuis un clone Harpia

Depuis le dépôt Harpia lui-même, vous pouvez ne mettre à jour que le runtime Python géré :

```bash
cd /path/to/Harpia
harpia update
```

Après une mise à jour réussie, lancez manuellement `harpia dev setup` dans le
checkout Harpia si vous devez actualiser les ressources de contribution ;
update ne lance pas cette étape.

La commande vérifie le clone canonique et l'interpréteur géré, construit et teste un environnement virtuel candidat dans un répertoire neutre, puis le promeut en tentant une reprise en cas d'échec. Les détails sont dans [Installation, mise à jour et suppression](docs/installation.fr.md).

### Créer un nouveau projet

```bash
cd /path/to/your/project
harpia init
```

L'initialisation sélectionne un harness enregistré et recueille les informations
du projet, les modèles locaux et vos préférences de politique du dépôt. Si
System One est `undecided`, elle propose de le configurer ou de choisir
explicitement `none`, avec l'indication `harpia systemone set` pour plus tard.
Rien n'est écrit sans votre confirmation de la politique. Voir
[Configuration de projet](docs/project-setup.fr.md).

### Préparer votre copie pour contribuer à Harpia

Depuis le dépôt Harpia lui-même :

```bash
harpia dev setup
```

Prévisualisez avec `harpia dev setup --check` (ajoutez `--json` pour du JSON).
Le démarrage de la CLI peut néanmoins écrire un journal géré. Le guide de
configuration décrit la réparation et l'actualisation explicites.

Consultez les affectations des réviseurs avec `harpia models show`, l'état de
l'installation et du projet avec `harpia status`, et leur santé avec
`harpia doctor`. Ce sont des commandes CLI ; `harpia_status` est un outil MCP
distinct.

Ne confondez pas avec `harpia init` : cette commande prépare le clone Harpia comme projet de contributeur et y installe le profil d'agents curaté pour le harness que vous avez configuré. Détails dans [Configuration de projet](docs/project-setup.fr.md) et dans le [guide de contribution](CONTRIBUTING.fr.md).
Ne confondez pas avec `harpia init` : cette commande prépare le clone Harpia
comme projet de contributeur et y installe le profil d'agents curaté pour un
harness enregistré et sélectionné. Détails dans [Configuration de projet](docs/project-setup.fr.md) et dans le [guide de contribution](CONTRIBUTING.fr.md).

## Structure du dépôt

| Chemin | À quoi il sert |
|---|---|
| `src/harpia/` | L'application Python et ses adaptateurs |
| `catalog/stacks/` | Ressources déclaratives de découverte de technologies |
| `libraries/agents/` | Agents canoniques, indépendants du harness |
| `libraries/skills/` | Skills canoniques portables et leur registre |
| `templates/` | Modèles de projet, de configuration globale et de stacks |
| `docs/` | Documentation approfondie et rapports de tests |
| `.harpia/` | Le contexte de développement et la gouvernance propres à Harpia |
| `tests/` | Tests unitaires, d'intégration, de packaging et de cycle de vie isolé |

Le dossier `.harpia/` conserve le contexte de développement de Harpia lui-même. Les ressources distribuables — agents et skills — vivent, elles, sous `libraries/`.

## Contribuer

Contribuer à Harpia suit le protocole de tâches de Harpia lui-même : installez, lancez `harpia dev setup` dans votre copie, menez le cycle canonique complet, puis ouvrez une pull request référençant votre tâche promue, le bundle de findings et les mises à jour de contexte. Le pas-à-pas complet est dans le [guide de contribution](CONTRIBUTING.fr.md) ; les règles du dépôt sont dans [AGENTS.md](AGENTS.md).

## Documentation complémentaire

Pour aller plus loin :

- [Installation, mise à jour et suppression](docs/installation.fr.md)
- [Configuration de projet](docs/project-setup.fr.md)
- [Architecture](docs/architecture.fr.md)
- [Le cycle de développement](docs/development-cycle.fr.md)
- [Interface MCP](docs/mcp-interface.fr.md)
- [System One : aide à la décision](docs/system-one.fr.md)
- [Contexte et gouvernance des tâches](docs/governance.fr.md)

Rapports de tests :

- [Rapport de sélection de gates Ollaya](docs/reports/ollaya-gate-selection.md)
- [Rapport de triage d'alertes System One](docs/reports/system-one-alert-triage.md)
- [Rapport de révision de findings System One](docs/reports/system-one-finding-review.md)
- [Benchmark de recherche dans l'historique System One](docs/reports/system-one-history-query-benchmark.md)

Références :

- [Catalogue technologique](catalog/stacks/README.md)
- [Bibliothèque d'agents et de skills](libraries/skills/README.md)
- [Index du contexte du projet](.harpia/context/index.md)
- [Carte des modules](.harpia/context/modules.md)
- [Guide de contribution](CONTRIBUTING.fr.md)
- [Instructions pour contributeurs et agents](AGENTS.md)

## Licence

Harpia est distribué sous la [Licence MIT](LICENSE).

---

**L'intelligence peut être probabiliste. Le processus d'ingénierie, lui, doit rester responsable.**
