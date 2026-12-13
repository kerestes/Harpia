# Architecture

L'idée centrale de Harpia est simple : séparer qui reçoit la demande, qui
décide et qui écrit sur le disque. Cette page montre comment le code
s'organise et comment agents et skills sont choisis et combinés. Pour l'état
vivant de l'ingénierie de ce dépôt, le bon endroit est l'[index du contexte de projet](../.harpia/context/index.md).

```text
Adaptateur CLI -----\
                      -> requête typée -> cas d'usage engine
Adaptateur MCP -----/                          |
                                    catalogue / décodeur
                                    agents / skills
                                              |
                               plan approuvé -> writer borné
```

Les frontières principales :

| Frontière | Responsabilité |
|---|---|
| `adapters/cli` | Syntaxe, interaction et présentation dans le terminal |
| `adapters/mcp` | Schémas MCP, traduction des entrées et présentation des résultats |
| `engine` | Requêtes typées, dispatch et cas d'usage de l'application |
| `decider` | Aide structurée à la décision (Ollaya, Jev ou aucun fournisseur) |
| `catalog` | Technologies et questions déclaratives, en YAML versionné |
| `agents` | Registre d'agents, planification de rôles et matérialisation native |
| `skills` | Registre de skills, composition, chargement et matérialisation |
| `permissions` | Résolution des capacités et périmètres effectifs |
| `scaffolding` | Application contrôlée de fichiers du projet, avec rollback |
| `config` | Configuration projet/globale, résolution d'instance locale et index central de coordination |
| `install` | Onboarding Linux, staging, continuation, enregistrement, mise à jour et suppression |

Deux règles valent pour tout : le décodeur propose des décisions et des plans,
mais n'écrit jamais de fichier du projet — c'est le writer de scaffolding qui
écrit, toujours dans le cadre d'un plan approuvé. Et tout repose sur des
fichiers : configuration, contexte, tâches et catalogue. Ni base de données, ni
système générique de plugins dynamiques à ce stade.

## Comment agents et skills sont choisis

Rien n'est ici « tout balancer dans le prompt ». Qui entre dans chaque tâche
résulte d'une résolution explicite :

```text
Rôles d'agents enregistrés
          +
Plan de catalogue approuvé
          +
Contexte de la tâche ou de l'invocation
          +
Exigences de vérification
          |
          v
Plan de skills résolu
          |
          v
Plan d'agents résolu
          |
          v
Matérialisation native (optionnelle)
```

Ce plan peut combiner :

- des skills liées au rôle de chaque agent ;
- des skills exigées par le plan technologique approuvé ;
- des skills contextuelles choisies pour cette tâche-là ;
- des skills de vérification, pour l'étape finale de révision.

Le registre contrôle métadonnées, règles d'activation, relations, conflits,
dépendances et chemins sources. Harpia ne devine pas les skills à partir de
texte libre, d'alias ou de la sortie d'un modèle.

Et un point qui prête souvent à confusion : choisir une skill n'accorde **pas**
la permission d'exécuter quoi que ce soit. Les permissions se résolvent
séparément et sont restreintes par les protections systémiques, la politique du
projet, le périmètre de la tâche, du composant et de l'invocation, et par ce
que le harness peut réellement appliquer.
