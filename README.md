![CI](https://github.com/Lynxquou/vincitasks/actions/workflows/ci.yml/badge.svg)
![CD](https://github.com/Lynxquou/vincitasks/actions/workflows/cd.yml/badge.svg)

# VinciTasks

API de gestion de tâches utilisée comme fil rouge du module **CI/CD – M1** (Mastère DevOps, Sup de Vinci 2026-2027).

L'objectif du projet est de mettre en place progressivement une chaîne CI/CD complète : contrôle des contributions, tests automatisés, conteneurisation, publication des images Docker, déploiement en recette et en production, puis retour arrière en cas d'incident.

**Dépôt GitHub :** [Lynxquou/vincitasks](https://github.com/Lynxquou/vincitasks)  
**Registre Docker :** `ghcr.io/lynxquou/vincitasks`

## Sommaire

- [Lancer en local](#lancer-en-local)
- [Points d'entrée de l'API](#points-dentrée-de-lapi)
- [TP 1 – Intégration continue](#tp-1--intégration-continue)
- [TP 2 – Livraison et déploiement continus](#tp-2--livraison-et-déploiement-continus)
- [Bilan](#bilan)

## Lancer en local

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest                           # tests
ruff check .                     # analyse de style
python wsgi.py                   # API sur http://localhost:8000
```

### Lancer avec Docker

```bash
docker build --build-arg APP_VERSION=0.0.1-local -t vincitasks:local .
docker run -d --name vt -p 8000:8000 vincitasks:local
curl http://localhost:8000/health
```

L'application est accessible sur `http://localhost:8000`. Pour supprimer le conteneur de test : `docker rm -f vt`.

## Points d'entrée de l'API

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/health` | État et version de l'application |
| GET | `/tasks` | Liste des tâches |
| POST | `/tasks` | Crée une tâche `{"title": "..."}` |
| GET | `/tasks/<id>` | Détail d'une tâche |
| POST | `/tasks/<id>/done` | Marque une tâche comme terminée |
| GET | `/tasks/search?q=` | Recherche par titre |
| POST | `/tasks/import` | Import YAML d'une liste de titres |

---

## TP 1 – Intégration continue

### TP 1A · Dépôt et règles de contribution

#### Étape 1 · Créer le dépôt

Le code de départ de VinciTasks a été importé dans le dépôt GitHub. La branche `main` constitue la branche de référence du projet et contient notamment le code de l'application, les tests et les fichiers de dépendances.

![Dépôt GitHub après import du code de départ](<preuve/tp1/Capture d'écran 2026-11-30 120530.png>)

#### Étape 2 · CODEOWNERS et modèle de Pull Request

Le fichier `CODEOWNERS` permet de désigner les responsables de la relecture du code. Le modèle de Pull Request permet de standardiser les demandes de fusion en précisant l'objectif des modifications, les tests à réaliser et les impacts sur la sécurité.

Le fichier `.github/CODEOWNERS` désigne `@Lynxquou` et `@Flae-Flo` comme responsables du dépôt. Les modifications de `.github/workflows/` sont attribuées à `@Lynxquou`.

![Contenu du fichier CODEOWNERS](<preuve/tp1/image(20261202-083629).png>)

Le modèle de Pull Request contient les rubriques « Pourquoi », « Quoi », « Comment tester » et « Impact sécurité », avec des cases à cocher pour les tests, la CI, les secrets et les dépendances.

![Modèle de Pull Request](<preuve/tp1/image(20261202-083655).png>)

#### Étape 3 · Protéger la branche main

L'objectif est d'éviter l'intégration de code non vérifié dans la branche principale. Les protections observées au cours du TP sont les suivantes :

| Contrôle | Utilité |
|---|---|
| Restrict deletions | Protège `main` contre la suppression. |
| Require a pull request before merging | Empêche les modifications directes de `main` et impose le passage par une PR. |
| Require status checks to pass (étape 12) | Empêche la fusion si les contrôles automatisés échouent. |
| Block force pushes | Empêche la réécriture forcée de l'historique de `main`. |

![Règles de protection activées sur main](<preuve/tp1/image(20261202-085004).png>)

Les paramètres détaillés des approbations et des checks ne sont pas dépliés sur cette capture.

#### Étape 4 · Prouver que le contrôle fonctionne

Un push direct sur `main` a été tenté afin de vérifier les règles de protection. GitHub a refusé le push en raison d'une violation des règles du dépôt.

![Refus du push direct sur main](<preuve/tp1/Capture d'écran 2026-11-30 121651.png>)

#### Étape 5 · Une vraie Pull Request

Une Pull Request a été créée pour intégrer les modifications liées aux tests du champ priorité. La fusion était bloquée tant que la relecture n'avait pas été effectuée. Après l'approbation du binôme, GitHub a autorisé la fusion.

![Pull Request en attente de relecture](preuve/tp1/image.png)

![Pull Request approuvée par le binôme](preuve/tp1/image-1.png)

Deux tests du champ `priorite` sont présentés :

| Test | Résultat attendu |
|---|---|
| `test_priorite_haute` | Création avec la priorité `haute` (HTTP 201) et contrôle de la valeur retournée. |
| `test_priorite_invalide_refusee` | Refus de la priorité `critique` (HTTP 400). |

Les valeurs prévues par le sujet sont `basse`, `normale` et `haute`, avec `normale` par défaut. La capture montre les deux tests ci-dessus, mais pas de test spécifique de la valeur par défaut.

![Tests de validation du champ priorite](<preuve/tp1/image(20261202-083507).png>)

#### Étape 6 · Rapport

Le tableau de l'étape 3 justifie les règles de protection observées et la capture de l'étape 4 démontre le refus d'un push direct.

### TP 1B · Premier pipeline d'intégration continue

#### Étape 7 · Écrire le workflow

Le workflow `.github/workflows/ci.yml` se déclenche lors d'un push sur `main` ou d'une Pull Request vers `main`. Il récupère le code, configure Python, installe les dépendances, analyse le code avec Ruff et lance les tests avec Pytest. Les résultats des tests sont générés au format JUnit XML.

#### Étape 8 · Observer l'exécution

Le premier pipeline a réussi. Même lorsque les checks sont au vert, la fusion reste bloquée tant que la relecture obligatoire n'a pas été effectuée.

![Pipeline CI réussi et fusion en attente d'approbation](<preuve/tp1/Capture d'écran 2026-11-30 140250.png>)

| Indicateur | Durée observée |
|---|---:|
| Job CI | 13 s |
| Installation des dépendances (`pip install`) | 7 s |

![Détail des durées du premier pipeline](<preuve/tp1/Capture d'écran 2026-11-30 140305.png>)

#### Étape 9 · Casser volontairement un test

Le test de l'endpoint `/health` a été volontairement modifié pour attendre le statut `ko` au lieu de `ok`. Pytest a détecté l'erreur : un test a échoué et huit ont réussi. Le pipeline s'est terminé avec le code de sortie `1`.

Le délai entre le push et la détection de l'échec est estimé à **environ 2 minutes**. Ce retour rapide permet à l'équipe d'identifier une régression, de corriger le code avant sa fusion et de limiter le temps passé à rechercher l'origine du problème. Cette durée est une estimation, pas un chronométrage exact.

![Échec volontaire du test health dans Pytest](<preuve/tp1/Capture d'écran 2026-11-30 140728.png>)

### TP 1C · Industrialiser le pipeline

#### Étape 10 · Deux jobs et une matrice

Le workflow a été séparé en deux jobs :

- `lint` : vérifie la qualité du code avec Ruff.
- `test` : dépend de `lint` avec `needs: lint` et exécute les tests sur Python 3.11 et 3.12 grâce à une matrice.

Le rapport JUnit est archivé avec `actions/upload-artifact@v4` et `if: always()` afin de conserver les résultats lorsqu'un test échoue, si le rapport a été généré. Chaque version de Python possède son propre artefact.

#### Étape 11 · Mettre en cache les dépendances

Le cache pip permet de réutiliser les dépendances déjà téléchargées lors des exécutions précédentes. Les logs montrent les téléchargements puis l'utilisation de fichiers en cache.

| Exécution observée | Durée de `pip install` |
|---|---:|
| Premier pipeline (étape 8) | 7 s |
| Job Python 3.11 – téléchargements | 4 s |
| Job Python 3.12 – fichiers en cache | 4 s |

Sur les deux dernières captures, aucune différence de durée d'installation n'est visible. Les dépendances sont relativement légères. De plus, les deux jobs utilisent des versions de Python différentes : cette comparaison ne permet donc pas de mesurer précisément le gain du cache à conditions identiques.

![Installation des dépendances sur Python 3.11](<preuve/tp1/Capture d'écran 2026-11-30 150425.png>)

![Réutilisation du cache pip sur Python 3.12](<preuve/tp1/Capture d'écran 2026-11-30 150439.png>)

#### Étape 12 · Rendre le pipeline obligatoire

Les trois contrôles (`lint`, `test (3.11)` et `test (3.12)`) sont définis comme obligatoires. La capture montre que Ruff passe, mais que les deux jobs de tests échouent. GitHub bloque donc la fusion ; une approbation et une mise à jour de la branche sont également requises sur cette Pull Request.

![Fusion bloquée par les contrôles CI obligatoires](<preuve/tp1/Capture d'écran 2026-11-30 154638.png>)

#### Étape 13 · Badge et annulation des exécutions obsolètes

Le badge CI, placé en haut du README, permet de consulter rapidement l'état du dernier pipeline. Le paramètre `concurrency` avec `cancel-in-progress` permet quant à lui d'annuler les exécutions devenues obsolètes après un nouveau push sur la même référence.

La capture ci-dessous confirme l'affichage du badge au vert ; elle ne montre pas le test d'annulation d'une ancienne exécution.

![Badge CI au vert dans le README](preuve/tp1/image-2.png)

---

## TP 2 – Livraison et déploiement continus

### TP 2A · Construire et publier l'image

#### Étape 1 · Écrire le Dockerfile

Le Dockerfile utilise une construction **multi-stage** avec deux étapes basées sur `python:3.12-slim` : la première installe les dépendances dans `/install`, tandis que la seconde récupère uniquement les dépendances installées et ajoute le code source de l'application.

| Élément | Rôle |
|---|---|
| `COPY --from=build` | Transfère les dépendances dans l'image finale. |
| `USER 10001` | Exécute l'application avec un utilisateur non root. |
| `gunicorn` | Démarre le serveur applicatif sur le port 8000. |
| `APP_VERSION` | Transmet la version du build à l'application. |
| `VINCITASKS_DB` | Place la base SQLite dans `/tmp/vincitasks.db`. |
| `HEALTHCHECK` | Contrôle régulièrement la disponibilité de `/health`. |
| `.dockerignore` | Exclut notamment `.git`, `.venv`, `tests` et `*.db` du contexte de build. |

L'installation des dépendances avant la copie du code source permet de réutiliser les couches Docker si `requirements.txt` n'a pas changé.

![Dockerfile multi-stage de VinciTasks](preuve/tp2/image-3.png)

#### Étape 2 · Tester en local

Après la construction de l'image, le conteneur a été démarré localement sur le port 8000. L'endpoint `/health` a répondu :

```json
{"status":"ok","version":"0.0.1-local"}
```

La commande `docker exec vt id` confirme que l'application fonctionne avec l'utilisateur `appuser` (UID 10001 et GID 10001), et non avec root.

![Démarrage local et vérification de la version et de l'utilisateur](<preuve/tp2/Capture d'écran 2026-12-01 114944.png>)

##### Comparaison des images Docker

Trois images ont été construites pour observer l'impact du choix de l'image de base et du multi-stage.

| Image | Étape build | Image finale | Espace disque | Taille du contenu |
|---|---|---|---:|---:|
| `vincitasks:local` | Slim | Slim | 290 MB | 72,3 MB |
| `vincitasksbuildfat:local` | Classique | Slim | 290 MB | 72,3 MB |
| `vincitasksfat:local` | Classique | Classique | 1,72 GB | 441 MB |

![Comparaison des tailles des trois images Docker](preuve/tp2/image-4.png)

Les deux premières images occupent la même taille malgré une étape de build différente. Cela illustre l'intérêt du multi-stage : l'image de construction complète n'est pas conservée dans l'image finale. L'utilisation de Slim pour l'exécution réduit ici l'espace disque d'environ 83 % par rapport à l'image classique.

#### Étape 3 · Publier l'image depuis le pipeline

Le workflow `.github/workflows/cd.yml` construit et publie automatiquement l'image sur GHCR lors d'un push sur `main` ou d'un tag Git `v*.*.*`.

Le job `image` utilise Buildx, s'authentifie avec le `GITHUB_TOKEN`, génère les tags SHA et SemVer, transmet la version au Dockerfile et utilise le cache de build GitHub Actions. Ses permissions sont limitées à `contents: read` et `packages: write`.

![Consignes de publication de l'image depuis le pipeline](<preuve/tp2/Capture d'écran 2026-12-01 115753.png>)

La première image illustrée ci-dessous est disponible dans le registre `ghcr.io/lynxquou/vincitasks` avec le tag `sha-a91459d`.

![Image Docker publiée sur GitHub Container Registry](<preuve/tp2/Capture d'écran 2026-12-01 121148.png>)

#### Étape 4 · Première version

La création du tag Git `v1.0.0` a permis de publier l'image Docker avec les tags `1.0.0`, `latest` et `sha-a91459d`.

Un tag peut être déplacé vers une autre image. Le digest, en revanche, identifie le contenu exact d'une image : il permet de s'assurer que la même image est utilisée en recette et en production.

**Digest de l'image `1.0.0` :**

```text
sha256:350fdd14ea2ee4d7601ffad3060f58d690841d0de4ba61fb9d1a757a1cff9ee5
```

![Première version 1.0.0 publiée avec son digest](preuve/tp2/image-5.png)

### TP 2B · Déploiement continu en recette et en production

#### Étape 5 · Créer les environnements

Deux environnements ont été créés dans les paramètres GitHub afin de distinguer la recette de la production.

| Configuration | Recette | Production |
|---|---|---|
| Branche autorisée | `main` | `main` |
| Tags autorisés | `v*` | `v*` |
| Required reviewers (configuration capturée) | Non | Oui : les deux membres du binôme |
| Contournement par les administrateurs (configuration capturée) | Non | Non |

La recette permet de tester automatiquement une image avant son déploiement en production. Les captures documentent la configuration des environnements pendant le TP.

![Environnements recette et production dans GitHub](preuve/tp2/image-7.png)

![Configuration de l'environnement recette](<preuve/tp2/image(20261202-083807).png>)

![Configuration de l'environnement production](<preuve/tp2/image(20261202-083753).png>)

#### Étape 6 · Jobs de déploiement

Le job `image` expose deux sorties : la version de l'application et la référence immuable de l'image (`ghcr.io/lynxquou/vincitasks@sha256:...`).

- `deploy-recette` récupère cette image par digest, démarre le conteneur et lance le smoke test.
- `deploy-production` dépend de la construction et de la recette. Il déploie exactement la même image et produit un résumé avec la version, le commit, l'image et l'auteur.

Les jobs de déploiement utilisent la permission `packages: read`. L'image est construite une seule fois puis réutilisée par les deux environnements.

Les déploiements sont simulés sur les runners temporaires de GitHub Actions. Ils ne correspondent pas à des serveurs permanents de recette ou de production.

#### Étape 7 · Dérouler le processus complet

```mermaid
flowchart TD
    A[Push sur main ou tag Git] --> B[Build et publication GHCR]
    B --> C[Déploiement en recette par digest]
    C --> D{Smoke test réussi ?}
    D -->|Non| E[Arrêt du pipeline]
    D -->|Oui| G[Déploiement du même digest en production]
    G --> H[Smoke test production]
```

La capture montre le pipeline après la réussite du job `image` (57 s) et de la recette (24 s). Le déploiement en production reste en attente de validation manuelle.

![Pipeline CD en attente d'approbation de la production](preuve/tp2/image-6.png)

##### Résumé du déploiement en production

Le job de production a exécuté avec succès l'étape qui écrit dans `$GITHUB_STEP_SUMMARY` la référence de l'image, la version, le commit et l'auteur. La capture des logs confirme la version `1.1.0` et le digest de l'image déployée :

```text
sha256:43fd8791031167fb88d31481727638f6a0f03868c6d72f11bd0565dbe6d0d583
```

![Exécution réussie de la génération du résumé de production](<preuve/tp2/image(20261202-085049).png>)

##### Difficulté rencontrée : test de fumée

Lors d'une première requête, Curl a retourné l'erreur `56 – Connection reset by peer`. L'application était probablement encore en cours de démarrage. L'ajout de `--retry-all-errors` permet de relancer la requête même lorsque la connexion est réinitialisée.

```bash
curl --fail --retry 10 --retry-delay 2 \
  --retry-all-errors --max-time 5 \
  http://127.0.0.1:8000/health
```

La tentative suivante a réussi et a retourné `{"status":"ok","version":"sha-034b484"}`. La correction évite qu'un simple délai de démarrage fasse échouer le pipeline.

![Smoke test réussi après une nouvelle tentative de connexion](<preuve/tp2/Capture d'écran 2026-12-01 160925.png>)

### TP 2C · Release versionnée et retour arrière

#### Étape 8 · Release automatique

Le job `release` a été ajouté au pipeline CD. Il dépend du déploiement en production et n'est exécuté que lorsque la référence Git commence par `refs/tags/v`. La permission `contents: write` permet de créer la release GitHub avec les notes de version générées automatiquement.

```bash
gh release create "$GITHUB_REF_NAME" --generate-notes --verify-tag
```

Une difficulté a été rencontrée lors du déploiement du tag `v1.1.0` : les règles des environnements autorisaient `V*` au lieu de `v*`. La règle a dû être adaptée aux tags en minuscules pour autoriser le déploiement.

L'image `1.1.0` apparaît dans GHCR avec les tags `latest` et `sha-7934288`. Cette capture atteste la publication de l'image Docker versionnée.

![Version Docker 1.1.0 disponible dans GHCR](<preuve/tp2/Capture d'écran 2026-12-02 090223.png>)

##### Justification du versionnement

Le versionnement sémantique (SemVer) repose sur trois niveaux : majeur pour les changements incompatibles, mineur pour les fonctionnalités rétrocompatibles, correctif pour les corrections rétrocompatibles.

Le sujet demande de passer de `1.0.0` à `1.1.0` pour livrer le champ priorité développé au TP 1. Cet ajout représente une fonctionnalité rétrocompatible et justifie donc un incrément mineur dans le cadre du TP. Si le champ était déjà inclus dans l'image `1.0.0`, il ne constitue toutefois pas à lui seul une nouveauté entre les deux versions ; l'incrément correspond alors à la version demandée par l'exercice et aux évolutions de la chaîne de livraison.

#### Étape 9 · Workflow de retour arrière

Le workflow `.github/workflows/rollback.yml` est déclenché manuellement avec `workflow_dispatch`. Il demande une version obligatoire à restaurer et utilise l'environnement `production`.

Le workflow se connecte à GHCR, télécharge l'image demandée, démarre le conteneur et exécute le smoke test. Il réutilise une image existante sans la reconstruire.

Un premier test a été réalisé avec `v1.0.0` au lieu de `1.0.0`. Le registre utilise des tags Docker sans le préfixe `v`, contrairement aux tags Git. Le téléchargement a échoué avec un message explicite indiquant que l'image était inexistante ou inaccessible. Ce contrôle évite de poursuivre un déploiement avec une référence incorrecte.

![Échec explicite du rollback pour le tag Docker inexistant v1.0.0](<preuve/tp2/Capture d'écran 2026-12-02 090340.png>)

#### Étape 10 · Exercice d'incident

Le scénario considère que la version `1.1.0` est défectueuse. Un retour à la version `1.0.0` a été déclenché manuellement via **Actions → Rollback production → Run workflow**, puis approuvé par le binôme.

Le workflow a réussi et son résumé confirme la restauration de l'image `ghcr.io/lynxquou/vincitasks:1.0.0`.

![Rollback réussi vers la version 1.0.0](preuve/tp2/image-8.png)

##### Temps de restauration

| Événement | Heure / durée |
|---|---|
| Décision de rollback (capture de préparation) | 16h50 |
| Approbation du binôme | 16h51 |
| Smoke test réussi (estimé d'après les logs et la capture) | Vers 16h51 |
| Heure affichée dans le résumé du rollback | 16h51m28s (CET) |
| Durée du workflow affichée dans GitHub Actions | 2 min 24 s |
| Durée du job rollback | 13 s |
| Durée du smoke test (relevé du TP) | 2 s |

D'après les heures relevées, le temps entre la décision et la réussite du test est estimé à **environ une minute**. Les heures de décision et d'approbation n'ayant pas été relevées à la seconde, cette estimation ne constitue pas un chronométrage exact. GitHub affiche une durée totale de 2 min 24 s pour le workflow ; ces deux relevés ne concordent pas précisément. Le job technique, lui, dure 13 secondes et ne représente pas tout le délai de restauration, qui comprend également l'attente de validation.

Deux pistes pour réduire ce temps :

- Notifier automatiquement le reviewer lors d'une demande de déploiement afin de réduire le délai d'approbation tout en conservant la validation humaine.
- Conserver les dernières images stables en cache sur le serveur de production afin d'éviter de devoir les télécharger lors d'un incident réel.

---

## Bilan

Le TP 1 a permis de sécuriser les contributions au dépôt et d'automatiser la validation du code avec Ruff et Pytest sur plusieurs versions de Python. Le TP 2 a étendu cette chaîne à la construction des images Docker, à leur publication dans GHCR et au déploiement par digest en recette puis en production.

Le retour arrière a montré qu'il est possible de réutiliser une version précédente sans relancer de build. Dans un environnement réel, il resterait à prévoir un serveur de déploiement permanent ainsi qu'une stratégie de sauvegarde et de restauration de la base de données SQLite.
