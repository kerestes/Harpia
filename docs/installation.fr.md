# Installation, mise à jour et suppression

L'installation de Harpia sous Linux se déroule en étapes, avec un runtime
jetable reconstruit à chaque installation. Cette page raconte le cycle complet :
installer, mettre à jour le runtime depuis le dépôt, et supprimer. Pour les
commandes rapides, revenez au [README](../README.fr.md).

## Comment l'installation se déroule

```text
install.sh
  -> validation des prérequis
  -> détection des harnesses et autorisation d'écriture de la configuration
  -> environnement virtuel de staging
  -> copie propre des sources
  -> build et installation de la wheel
  -> test rapide d'import dans le runtime géré
  -> onboarding du fournisseur (Ollaya, Jev ou aucun décodeur)
  -> continuation gérée
  -> validation de la configuration en staging
  -> promotion
  -> finalisation des lanceurs et enregistrement MCP de chaque harness compatible
  -> reprise en cas d'échec
```

Comptez deux phases. La première, légère, tourne avec votre Python et se
contente de valider l'environnement pendant qu'elle prépare une racine de
staging jetable. La seconde tourne avec l'interpréteur géré et fait le travail
qui dépend des dépendances. Le runtime n'est promu qu'après la réussite de la
wheel, de l'installation, de l'import et des vérifications de configuration en
staging. L'enregistrement a lieu après la promotion ; l'échec d'un
enregistrement déclaré déclenche une reprise.

`./install.sh --dry-run` valide et montre le plan, sans réseau et sans rien
toucher. `--apply` installe pour de vrai — et seulement avec votre autorisation.
Le workflow local `install.sh` est réservé à Linux et part d'un clone Harpia.
Sans clone, utilisez le bootstrap distant fixé :

```bash
curl -fsSL https://raw.githubusercontent.com/kerestes/Harpia/v0.1.2/remote-install.sh | bash
```

Le bootstrap distant lie les métadonnées et les deux fichiers à une même
release stable, vérifie `SHA256SUMS`, extrait un arbre temporaire sûr et délègue
à l'installeur existant. Son origine réseau n'est pas authentifiée
indépendamment et les étapes qui demandent des réponses ne sont pas totalement
non interactives.

Une installation locale ou distante laisse System One indécis (« undecided ») ;
configurez-le plus tard avec `harpia systemone set` et gérez les préférences de
modèles avec `harpia models`. Une réinstallation préserve les réglages de
décideur et les préférences de modèles existants valides ; une configuration
invalide ou dangereuse n'est pas remplacée. L'installateur n'accède pas aux
credentials. Il tente l'enregistrement auprès de chaque harness compatible
détecté et signale les échecs partiels.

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
promeut que si tout passe — avec tentative de nettoyage et de restauration en
cas d'interruption ou d'échec, dont les problèmes sont signalés séparément.
Configuration, lanceurs, projets et fichiers de harness ne sont pas modifiés ;
le runtime actualisé peut servir ses propres schémas MCP.
Les modifications concurrentes pendant la mise à jour sortent de la garantie
de cette phase initiale sous Linux.
Après une mise à jour réussie, lancez manuellement `harpia dev setup` dans le
checkout si vous devez actualiser les ressources de contribution ; update ne
le lance pas. Prévisualisez avec `harpia dev setup --check` ; consultez
[Configuration de projet](project-setup.fr.md) pour les limites de réparation et
d'actualisation.

## Supprimer

Pour voir ce qui serait supprimé, sans rien effacer :

```bash
./uninstall.sh --dry-run
```

Pour supprimer réellement :

```bash
./uninstall.sh --apply
```

Via la CLI, utilisez `harpia uninstall --dry-run` pour prévisualiser ou
`harpia uninstall --apply` pour appliquer ; choisissez exactement un mode.
La prévisualisation ne supprime pas d'artefacts, mais le démarrage de la CLI
peut créer la racine gérée et écrire un journal.

La désinstallation demande une confirmation explicite et supprime la
configuration globale gérée, notamment les paramètres globaux des modèles des
réviseurs et du decider. Elle préserve les configurations de harness sans
rapport, les projets, les credentials, les artefacts externes de modèles et
les ressources Ollaya.
