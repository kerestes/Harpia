# Interface MCP

Harpia tourne comme un serveur MCP local, parlant `stdio` avec le harness. En
dessous, c'est simple : l'adaptateur MCP traduit chaque appel dans les mêmes
requêtes typées que la CLI, les envoie à l'engine et retourne le résultat déjà
formaté. À l'installation, le serveur est enregistré globalement dans le harness
que vous avez choisi (OpenCode, Codex ou Claude Code) — vous n'avez rien à
lancer à la main ; `harpia-mcp` ne se lance manuellement que pour déboguer.

| Outil | À quoi il sert | Écrit sur le disque ? |
|---|---|---|
| `harpia_status` | Version installée et statut du service | Non |
| `decide_stack` | Suggère des technologies à partir d'une description de projet, à partir du catalogue. Indépendant du projet : ni `directory`, ni enregistrement | Non |
| `list_stack_catalog` | Liste les quatre catégories du catalogue (entrées canoniques id/label) | Non |
| `check_stack_compatibility` | Vérifie une technologie précise dans le catalogue déclaratif | Non |
| `implement_stack` | Matérialise agents et skills à partir d'un plan explicite et approuvé | Oui, écritures bornées dans le projet |
| `sign_task` | Crée l'en-tête signé de la tâche courante de l'instance exacte ; avec un consentement d'écrasement, archive d'abord le prédécesseur | Oui, écritures bornées dans le projet |
| `select_gates` | Classe les gates optionnelles disponibles que la tâche appelle, à l'aide de l'en-tête courant et de l'aide à la décision configurée | Non |
| `harpia_review_findings` | Analyse des findings (mode consultatif) ou enregistre le lot complet de révision d'un participant déclaré (mode participant) | Consultatif : non. Participant : oui, écritures bornées |
| `resume_findings` | Retourne les résumés (front matter) des rapports des participants qui ont réellement envoyé | Non |
| `promote_task` | Archive la tâche courante signée et le bundle de findings sous `past/` | Oui, écritures bornées dans le projet |
| `search_past_tasks` | Recherche par mots-clés dans les archives de tâches passées de l'instance (v2 stricte uniquement) | Non |
| `resolve_reviewer_models` | Résout, en direct, quels modèles la paire de réviseurs doit utiliser — avec source par slot et divulgation de dérive | Non |
| `create_worktree` | Crée un worktree Git générique, avec préparation Harpia optionnelle | Effets Git ; écritures bornées si préparé |
| `search_skills` | Cherche dans les descriptions de skills contextuelles et retourne les métadonnées | Non |
| `load_skill` | Charge les métadonnées et le corps complet d'une skill contextuelle | Non |
| `list_skills` | Liste les métadonnées des skills sans leurs corps, indépendamment du projet | Non |
| `bind_skills` | Lie des skills explicites à l'instance locale et les matérialise | Écritures bornées dans le projet |

Les frontières qui comptent le plus :

- **`decide_stack` propose, il n'approuve pas.** Il ne valide pas la
  compatibilité complète de la stack et ne génère pas de code d'application.
- **`check_stack_compatibility` regarde une technologie à la fois.** Les
  combinaisons entières de stack sont hors de son périmètre.
- **`implement_stack` n'applique que des plans approuvés.** Matérialiser agents
  et skills, oui ; scaffolder votre application, non.
- **`sign_task` ne crée que l'en-tête.** Il n'accepte jamais le corps de la
  tâche et n'autorise aucune implémentation. Avec un écrasement consenti, le
  prédécesseur écrit est archivé tel quel avant d'être remplacé.
- **`select_gates` ne devine jamais tout ou rien.** Sans aide à la décision
  disponible, le résultat est en attente/manuel — pour que vous décidiez, pas
  pour que l'outil décide à votre place.
- **`harpia_review_findings` a deux modes.** Le consultatif n'écrit rien. Celui
  de participant est la frontière contrôlée de soumission : il enregistre
  exactement un rapport par participant déclaré, sous
  `.harpia/tasks/findings/<task_id>/`. Aucun des deux ne corrige les findings,
  ne change la sévérité ni ne remplace la disposition de l'architect/de
  l'opérateur.
- **`resume_findings` ne parle que de ceux qui ont réellement envoyé.** Un
  rapport présent est la preuve ; un participant absent n'apparaît simplement
  pas.
- **`promote_task` ne décide de rien.** Il archive uniquement la finalisation
  déclarée par l'appelant (`promoted` ou `deprecated`) et ne valide aucun
  participant.
- **`search_past_tasks` reste dans l'instance.** Les mots-clés sont obligatoires
  et l'évaluation couvre une fenêtre bornée de candidats.
- **`resolve_reviewer_models` ne fait que lire.** Il n'écrit rien et ne lance
  aucun réviseur ; les champs `model:` matérialisés sont des preuves générées,
  et les divergences sont divulguées, pas masquées.
- **Les skills ne sont pas des permissions.** Chercher et charger une skill est
  une opération de consultation de ressources — cela n'accorde aucun droit
  d'exécution.
- `list_skills` découvre les métadonnées sans les corps ; `bind_skills` lie des
  identifiants explicites non identitaires à un agent après confirmation, en
  préservant la composition de la stack. Une répétition identique est admise,
  mais une reconfiguration divergente ou un `implement_stack` ultérieur est
  refusé. Après liaison, redémarrez le harness et sélectionnez `architect` ;
  les cibles générées modifiées ou dangereuses sont refusées.

## Findings : ce que c'est et ce que la révision des révisions en fait

Un **finding** est une observation née de la révision : cela peut être un bug
réel, un écart par rapport à un critère d'acceptation, une violation de
périmètre, un manque de test ou de preuve, ou un problème structurel, de
sécurité ou d'architecture possible. Parce qu'un réviseur l'a signalé, ce n'est
pas automatiquement vrai.

`harpia_review_findings` reçoit ces signalements et les croise avec la tâche
courante et le contexte du projet. Il aide à répondre à des questions comme :
la preuve soutient-elle l'affirmation ? L'affirmation est-elle dans ou hors du
périmètre ? Le comportement décrit est-il atteignable dans les contrats
actuels ? La solution proposée est-elle proportionnée ? L'affirmation
correspond-elle aux critères d'acceptation ?

Le retour vient sous forme de signaux structurés — par exemple
`alert_detected`, `human_review_required` ou `no_suspicion_detected` — en
préservant les findings d'origine intacts. C'est un System One qui révise la
révision : utile pour attirer l'attention, incapable de trancher la vérité, la
sévérité, la correction, l'acceptation du risque résiduel ou la promotion. Un
résultat incertain ou conflictuel reste visible, pour disposition de
l'architect ou de l'opérateur.

## Les outils du catalogue de stacks

Les quatre outils de stack travaillent sur les mêmes identifiants canoniques du
catalogue validé — et ont été dessinés pour ne pas se confondre :

- `list_stack_catalog` ne fait que découvrir : sans argument, il ne liste que
  `language`, `framework`, `storage` et `frontend_technology` sous forme de
  paires `id`/`label`. Les axes optionnels sont représentés par leur absence,
  sans sentinelles.
- `check_stack_compatibility` vérifie **une** technologie, dans **une seule**
  catégorie. Il accepte les identifiants canoniques et les alias connus et
  répond aux noms non pris en charge avec la liste déterministe
  `available_ids`. Versions et combinaisons complètes : hors périmètre.
- `decide_stack` propose et pointe ce qui manque : il utilise le catalogue à
  partir d'une description de projet. Il est indépendant du projet — sans
  `directory`, sans instance, sans enregistrement. Il n'approuve pas de stack
  et n'écrit aucun fichier.
- `implement_stack` applique : il consomme des identifiants canoniques
  explicites et approuvés pour matérialiser agents et skills via le writer
  borné. Il ne génère pas de code d'application et n'approuve pas la
  compatibilité. Il reçoit un `directory` absolu, un `technology_ids` non vide
  et un `component_agent_ids` explicite, tous deux confirmés par l'utilisateur.
  Les dépendances déclarées de langage sont vérifiées, pas choisies
  automatiquement ; une skill sélectionnée sans destinataire éligible fait
  échouer l'opération avant les écritures.

En résumé : découverte, décision et application sont trois frontières distinctes.
Un identifiant du catalogue peut voyager d'un outil à l'autre — mais aucun
d'eux n'en appelle ni ne remplace un autre en silence.
