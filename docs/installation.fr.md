# Installation, mise à jour et suppression

L'installation de Harpia sous Linux se déroule en étapes, avec un runtime
jetable reconstruit à chaque installation. Cette page raconte le cycle complet :
installer, mettre à jour le runtime depuis le dépôt, et supprimer. Pour les
commandes rapides, revenez au [README](../README.fr.md).

## Comment l'installation se déroule

```text
install.sh
  -> validation des prérequis
  -> onboarding du fournisseur (Ollaya, Jev ou aucun décodeur)
  -> environnement virtuel de staging
  -> copie propre des sources
  -> build et installation de la wheel
  -> test rapide d'import dans le runtime géré
  -> continuation gérée
  -> finalisation de la configuration et des lanceurs
  -> enregistrement du MCP dans le harness
  -> vérification de santé du harness choisi
  -> promotion ou reprise
```

Comptez deux phases. La première, légère, tourne avec votre Python et se
contente de valider l'environnement pendant qu'elle prépare une racine de
staging jetable. La seconde tourne avec l'interpréteur géré et fait le travail
qui dépend des dépendances. Rien ne devient « l'installation officielle » avant
que la wheel, l'installation, l'import, la configuration et l'enregistrement
aient passé toutes les vérifications.

`./install.sh --dry-run` valide et montre le plan, sans réseau et sans rien
toucher. `--apply` installe pour de vrai — et seulement avec votre autorisation.

L'onboarding du fournisseur est toujours votre choix explicite : Ollaya, Jev ou
aucun décodeur, chacun avec sa propre autorisation. Les credentials vivent
uniquement dans le magasin de secrets local protégé de Harpia — ni variable
d'environnement ni keyring comme raccourci.

## Mettre à jour depuis le dépôt

Depuis le dépôt Harpia lui-même, vous pouvez ne mettre à jour que le runtime
Python géré :

```bash
cd /path/to/Harpia
harpia update
```

La commande exige que vous soyez dans le clone canonique de Harpia (avec ses
métadonnées et marqueurs) et valide l'interpréteur géré actif. Elle construit
ensuite un candidat dans un répertoire neutre, lance les vérifications de
dépendances et d'import sans hériter de `PYTHONPATH`/`PYTHONHOME`, et ne le
promeut que si tout passe — avec nettoyage et restauration en cas
d'interruption ou d'échec, toujours signalés séparément. Configuration,
lanceurs, projets, fichiers de harness et schémas MCP ne sont pas touchés.
Les modifications concurrentes pendant la mise à jour sortent de la garantie
de cette phase initiale sous Linux.

## Supprimer

Pour voir ce qui serait supprimé, sans rien effacer :

```bash
./uninstall.sh --dry-run
```

Pour supprimer réellement :

```bash
./uninstall.sh --apply
```

Via la CLI, l'équivalent est `harpia uninstall --apply`.

La désinstallation demande une confirmation explicite et reste chirurgicale :
elle préserve les configurations de harness sans rapport, vos projets, vos
modèles et les ressources Ollaya.
