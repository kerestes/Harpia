# Contribuer à Harpia

🇬🇧 [English](CONTRIBUTING.md) · 🇧🇷 [Português](CONTRIBUTING.pt-BR.md) · 🇫🇷 [Français](CONTRIBUTING.fr.md)

Pour contribuer à Harpia, il vous faut une installation fonctionnelle de
Harpia — et ce n'est pas un détail : les pull requests ne sont acceptées que
si elles pointent vers une tâche Harpia signée et promue dans votre copie du
projet, dans le respect du protocole de tâches décrit ci-dessous.

## Préparer votre copie

Installez le runtime géré et préparez votre checkout :

    ./install.sh --dry-run
    ./install.sh --apply
    harpia dev setup

`harpia dev setup` met tout en place pour travailler : il matérialise le
profil d'agents contributeurs curaté (et leurs skills) dans le harness de
votre configuration globale, et crée l'identité locale de cette copie. Cette
identité est un état propre à votre machine — elle est ignorée par git à
escient et ne doit jamais entrer dans une pull request.

Ce qu'il vous faut : Linux, Python 3.11–3.15 et un harness pris en charge
(OpenCode, Codex ou Claude Code).

## Les règles du jeu

- Tout en anglais : code, commentaires, tests, tâches, contexte et messages
  de commit.
- Une tâche par changement — et le diff doit tenir dans le périmètre et les
  fichiers déclarés par la tâche.
- Une décision confirmée ne se modifie pas en silence. Si votre changement
  doit toucher quelque chose dans `.harpia/context/decisions.md`, déclarez-le
  dans la pull request comme une proposition de changement de décision.
- Aucun secret, aucune credential réelle, aucun appel réel à un fournisseur
  externe dans les tests : utilisez des transports simulés ou injectés.

## Comment fonctionne le cycle

Vous ne pilotez pas ce cycle à la main. Le profil installé par
`harpia dev setup` fournit déjà les agents qui le font pour vous : ouvrez une
session dans votre harness avec l'agent architect, décrivez ce que vous voulez
contribuer — et il conduit le processus : il signe la tâche, sélectionne les
gates, délègue l'implémentation, lance les révisions indépendantes et mène le
cycle jusqu'à la promotion, en s'arrêtant uniquement là où votre décision est
nécessaire : autoriser la tâche, choisir les gates lorsque la sélection vous
le demande, et trancher le sort des findings de révision à la fin.

Et le détail qui relie tout cela à la pull request : seule une tâche promue
produit le fichier archivé et le bundle de findings auxquels la PR doit faire
référence.

## Ouvrir la pull request

- Nommez la branche `task/<task-id>` — une tâche par branche.
- La PR doit contenir : les changements de code et de tests, dans le
  périmètre ; la tâche archivée sous
  `.harpia/tasks/past/<date>-<task_id>.md` ; le bundle de findings sous
  `.harpia/tasks/past/findings/<task_id>/` ; et les mises à jour de
  `.harpia/context/**` issues de votre révision finale du contexte.
- La PR ne doit **pas** contenir l'état local de votre machine :
  `.harpia/project.yml`, `.harpia/tasks/current.md`,
  `.harpia/tasks/future/*`, ni les répertoires de matérialisation du harness.
- Remplissez le modèle de PR, et c'est tout. Le reste — statut, périmètre,
  fichiers autorisés, vérification, findings, disposition — est déjà consigné
  dans la signature et l'archive de la tâche ; le modèle ne répète rien de
  tout cela.

## Ce que le mainteneur vérifie avant le merge

Soyons transparents sur une limite : l'enregistrement de tâche que vous
envoyez a été produit par votre instance locale, et le mainteneur ne peut pas
le vérifier par rapport à la sienne. Avant tout merge, il doit donc :

1. valider l'en-tête de la tâche et le statut `promoted` ;
2. vérifier que le diff tient dans le périmètre déclaré ;
3. relire les changements de décisions et de contexte — une décision confirmée
   ne change qu'avec un enregistrement explicite du mainteneur ;
4. **relancer la suite complète de tests** sur le candidat au merge. Les
   preuves venues avec la PR ne remplacent jamais ce passage ;
5. enregistrer la disposition et merger — ou demander des ajustements.

## Des questions ?

Ouvrez une issue GitHub avant de commencer, plutôt que de vous lancer
directement dans l'implémentation.
