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
- [TP 3 – Sécurité et DevSecOps](#tp-3--sécurité-et-devsecops)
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

#### Étape 4 · Prouver que le contrôle fonctionne

Un push direct sur `main` a été tenté afin de vérifier les règles de protection. GitHub a refusé le push en raison d'une violation des règles du dépôt.

![Refus du push direct sur main](<preuve/tp1/Capture d'écran 2026-11-30 121651.png>)

#### Étape 5 · Une vraie Pull Request

Une Pull Request a été créée pour intégrer les modifications liées aux tests du champ priorité. La fusion était bloquée tant que la relecture n'avait pas été effectuée. Après l'approbation du binôme, GitHub a autorisé la fusion.

![Pull Request en attente de relecture](preuve/tp1/image.png)

![Pull Request approuvée par le binôme](preuve/tp1/image-1.png)

Trois tests du champ `priorite` sont présentés :

| Test | Résultat attendu |
|---|---|
| `test_priorite_par_defaut` | Création sans priorité (HTTP 201) et contrôle de la valeur `normale` retournée. |
| `test_priorite_haute` | Création avec la priorité `haute` (HTTP 201) et contrôle de la valeur retournée. |
| `test_priorite_invalide_refusee` | Refus de la priorité `critique` (HTTP 400). |

Les valeurs prévues par le sujet sont `basse`, `normale` et `haute`, avec `normale` par défaut.

![Tests de validation du champ priorite](<preuve/tp1/image(20261202-090137).png>)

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

Le délai entre le push et la détection de l'échec est estimé à **environ 2 minutes**. Ce retour rapide permet à l'équipe d'identifier une régression, de corriger le code avant sa fusion et de limiter le temps passé à rechercher l'origine du problème.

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

Sur les deux dernières captures, aucune différence de durée d'installation n'est visible. Les dépendances sont relativement légères.

![Installation des dépendances sur Python 3.11](<preuve/tp1/Capture d'écran 2026-11-30 150425.png>)

![Réutilisation du cache pip sur Python 3.12](<preuve/tp1/Capture d'écran 2026-11-30 150439.png>)

#### Étape 12 · Rendre le pipeline obligatoire

Les trois contrôles (`lint`, `test (3.11)` et `test (3.12)`) sont définis comme obligatoires. La capture montre que Ruff passe, mais que les deux jobs de tests échouent. GitHub bloque donc la fusion ; une approbation et une mise à jour de la branche sont également requises sur cette Pull Request.

![Fusion bloquée par les contrôles CI obligatoires](<preuve/tp1/Capture d'écran 2026-11-30 154638.png>)

#### Étape 13 · Badge et annulation des exécutions obsolètes

Le badge CI, placé en haut du README, permet de consulter rapidement l'état du dernier pipeline. Le paramètre `concurrency` avec `cancel-in-progress` permet quant à lui d'annuler les exécutions devenues obsolètes après un nouveau push sur la même référence.

La capture ci-dessous confirme l'affichage du badge au vert.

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

![Configuration de l'environnement production](preuve/tp2/image%2820261202-083753%29.png)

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

## TP 3 – Sécurité et DevSecOps

### TP 3A · Chasse aux secrets et durcissement

Cette partie suit les six étapes du sujet **CI-CD_M1_Jour3_TP_PartieA** : inventaire, remédiation, externalisation des secrets, détection automatisée, durcissement des workflows et suivi des dépendances.

#### Étape 1 · Inventaire des secrets

Les outils ont été vérifiés avant l'analyse : Bandit 1.7.10, pip-audit 2.10.1 et pre-commit 4.2.0. La commande de version de Gitleaks retourne `version is set by build process` ; elle ne permet donc pas d'identifier une version locale précise.

![Vérification des outils de sécurité](<preuve/tp3/Capture d'écran 2026-12-02 115638.png>)

L'analyse locale a été lancée avec :

```bash
gitleaks detect --source . -v --redact
bandit -r app wsgi.py
```

Gitleaks a analysé 28 commits et signalé deux détections dans `app/config.py`. Les valeurs sont masquées dans la sortie grâce à `--redact`.

| Fichier et ligne dans la capture | Règle Gitleaks | Qualification | Justification |
|---|---|---|---|
| `app/config.py:9` – `STORAGE_ACCESS_KEY_ID` | `aws-access-token` | Identifiant du TP | Le format correspond à un identifiant AWS. |
| `app/config.py:10` – `STORAGE_SECRET_ACCESS_KEY` | `generic-api-key` | Clé du TP | Une valeur d'une clé d'accès est affectée directement dans la configuration. |


![Deux détections Gitleaks avec valeurs masquées](<preuve/tp3/Capture d'écran 2026-12-02 115814.png>)

##### Comparaison avec Bandit

Bandit remonte deux alertes `B105` : `SECRET_KEY` à la ligne 8 et `STORAGE_SECRET_ACCESS_KEY` à la ligne 10. Les outils se recoupent sur la clé secrète de stockage, mais ne trouvent pas exactement les mêmes éléments : Gitleaks recherche des motifs de secrets et peut parcourir l'historique Git, tandis que Bandit analyse les constructions du code Python et les affectations suspectes.

La sortie Bandit contient aussi `B104` dans `wsgi.py:6` (écoute sur toutes les interfaces), `B608` dans `app/routes.py:68` (construction d'une requête SQL par concaténation) et `B506` dans `app/routes.py:76` (chargement YAML non sûr). Le bilan affiché est de **2 alertes de sévérité faible et 3 de sévérité moyenne**. Ces constats sont documentés sans correction du code dans le cadre de cette mise à jour du README.

![Résultat Bandit sur les valeurs fictives du TP](<preuve/tp3/Capture d'écran 2026-12-02 120049.png>)

#### Étape 2 · Procédure de remédiation

L'équipe doit appliquer la procédure suivante :

1. **Révoquer immédiatement les accès exposés** auprès des services concernés, sans attendre la suppression du code. La PSSI R1 impose une révocation sous 24 heures ; il s'agit d'un délai maximal.
2. **Prévenir le RSSI, le responsable du dépôt et les responsables des services concernés.** Tracer l'incident, les identifiants concernés et les dates, sans recopier les valeurs secrètes dans un ticket ou une capture publique.
3. **Rechercher les usages suspects** dans les journaux du fournisseur, de GitHub et des services : opérations, adresses IP, dates, ressources consultées et éventuelles dépenses. Préserver les traces utiles à l'investigation. L'absence d'alerte ne suffit pas à démontrer l'absence d'abus.
4. **Créer des secrets de remplacement** avec les seuls droits nécessaires, les stocker dans un gestionnaire de secrets et mettre à jour les consommateurs autorisés. Selon le rôle de `SECRET_KEY`, prévoir aussi l'invalidation des sessions ou signatures reposant sur l'ancienne clé.
5. **Retirer les valeurs du code et vérifier le fonctionnement** : injection par environnement, tests, déploiement contrôlé et nouveau scan. Vérifier également les logs, artefacts et captures susceptibles d'avoir recopié les secrets.
6. **Décider du nettoyage de l'historique avec le RSSI**, coordonner les contributeurs, puis conserver les preuves de révocation et les résultats des contrôles.

Réécrire l'historique réduit l'exposition dans les références Git nettoyées et contribue à l'objectif R1. Cette opération change les identifiants des commits, perturbe les branches et les PR, et demande une resynchronisation des clones. Elle ne retire pas les copies déjà téléchargées, les forks ou les captures, et ne remplace jamais la révocation. Aucune réécriture de l'historique n'est présentée ici comme réalisée.

#### Étape 3 · Externaliser les secrets

La capture locale de `app/config.py` montre la suppression des trois affectations sensibles. Elle conserve `DATABASE` et `APP_VERSION`, avec une lecture de la variable `NOM` pour cette dernière.

![État local du fichier de configuration après retrait des valeurs](<preuve/tp3/Capture d'écran 2026-12-02 144119.png>)

Un secret d'environnement nommé `SECRET_KEY` a bien été ajouté à **production**, sans afficher sa valeur.

![Secret SECRET_KEY présent dans l'environnement production](<preuve/tp3/Capture d'écran 2026-12-02 144222.png>)

#### Étape 4 · Gitleaks en CI et en pre-commit

Le workflow `.github/workflows/security.yml` est présent dans le dépôt public. Il s'exécute sur les push vers `main` et les PR ciblant `main`. Le job `secrets`, nommé **Secrets (Gitleaks)**, récupère tout l'historique avec `fetch-depth: 0`, exécute l'action Gitleaks puis un scan de l'historique avec l'image `ghcr.io/gitleaks/gitleaks:v8.30.1`, l'option `--all` et la sortie masquée `--redact`.

La capture d'exécution montre **31 commits analysés**, une détection historique dans `app/config.py:10` et un arrêt avec le code `1`.

![Échec du scan CI sur un secret de l'historique Git](<preuve/tp3/Capture d'écran 2026-12-02 122900.png>)

Supprimer un secret du dernier état des fichiers ne le supprime pas des anciens commits. Un scan de l'historique peut donc continuer à échouer après son retrait du code courant.

Le fichier `.gitleaksignore` contient l'empreinte de la détection `generic-api-key` à la ligne 10, accompagnée du commentaire « Secret révoqué le 02/12/2026 ».
![Empreinte historique documentée dans gitleaksignore](<preuve/tp3/Capture d'écran 2026-12-02 144357.png>)

Le fichier `.pre-commit-config.yaml` utilise le hook `gitleaks` à la révision `v8.30.1`.

![Configuration du hook Gitleaks](<preuve/tp3/Capture d'écran 2026-12-02 144417.png>)

Le test de commit est refusé avec `exit code: 1`. Gitleaks identifie la règle `github-pat` dans `scripts/deploy.sh:8`, sans afficher le jeton. Cette capture démontre le blocage local du commit contenant le faux jeton utilisé pour le test.

![Commit refusé par le hook Gitleaks](<preuve/tp3/Capture d'écran 2026-12-02 135426.png>)

Le hook local ne remplace pas la protection côté serveur et peut être contourné ; la CI fournit un contrôle complémentaire.

#### Étape 5 · Durcir les workflows

La vérification a été effectuée le **2 décembre 2026** sur la branche publique `main`, au commit [`e470fcf`](https://github.com/Lynxquou/vincitasks/tree/e470fcfad5d37c1c000350fba18b7724786b51b5). Le commit [`c744f43` – Step 5$](https://github.com/Lynxquou/vincitasks/commit/c744f43c42d9dd3e89c5f7604cbb7dc439996223) permet de consulter les modifications correspondantes.

| Exigence du TP | Constat vérifié | Intérêt |
|---|---|---|
| `permissions: {}` au niveau du workflow | Présent dans `ci.yml`, `cd.yml`, `rollback.yml` et `security.yml`. Les droits sont ensuite déclarés par job. | Évite d'accorder des droits implicites à tous les jobs. |
| `persist-credentials: false` | Présent sur tous les appels à `actions/checkout` des workflows vérifiés. | Évite de conserver les identifiants du checkout dans la configuration Git du runner. |
| Épingler au minimum checkout et setup-python | Tous leurs appels utilisent un SHA complet de 40 caractères, avec une version en commentaire. | Fixe le contenu de l'action utilisé par le pipeline. |
| Éviter les expressions directes `github.event` dans `run:` | Aucun bloc `run:` vérifié n'en contient. L'auteur du résumé CD est transmis par `env: AUTHOR`, puis utilisé comme `"$AUTHOR"`. | Évite d'insérer directement des données de l'événement dans le code du shell. |

##### Permissions par job

| Workflow / job | Permissions déclarées |
|---|---|
| CI – `lint` et `test` | `contents: read` |
| CD – `image` | `contents: read`, `packages: write` |
| CD – `deploy-recette` et `deploy-production` | `packages: read` |
| Rollback – `rollback` | `packages: read` |
| Sécurité – `secrets` | `contents: read`, `pull-requests: write` |

L'écriture sur les packages est réservée à la publication de l'image. Le job de sécurité déclare l'écriture sur les PR pour l'intégration de l'action Gitleaks ; ce droit doit rester limité à ce besoin.

##### Actions épinglées

| Action / usage | SHA complet | Version commentée |
|---|---|---|
| `actions/checkout` dans CI et CD | `11bd71901bbe5b1630ceea73d27597364c9af683` | v4.2.2 |
| `actions/checkout` dans le workflow de sécurité | `08c6903cd8c0fde910a37f88322edcfb5dd907a8` | v5.0.0 |
| `actions/setup-python` dans CI | `a26af69be951a213d495a4c3e4e4022e16d87065` | v5.6.0 |
| `gitleaks/gitleaks-action` | `e0c47f4f8be36e29cdc102c57e68cb5cbf0e8d1e` | v3.0.0 |

Le commit apporte aussi le passage de la référence d'image par `env: IMAGE` dans CD, la validation de la version de rollback au format `nombre.nombre.nombre`, le montage du dépôt en lecture seule pour le scan Docker et le repositionnement de `concurrency` au niveau du workflow CI.

Les quatre exigences explicites de l'étape 5 sont présentes dans les fichiers vérifiés. Certaines autres actions, notamment Docker et `upload-artifact`, restent référencées par tags ; leur épinglage par SHA serait un durcissement complémentaire.

#### Étape 6 · Dependabot

Le fichier `.github/dependabot.yml` configure des vérifications **hebdomadaires** à la racine du dépôt pour les trois écosystèmes demandés :

| Écosystème | Composants suivis |
|---|---|
| `pip` | Dépendances Python |
| `github-actions` | Actions utilisées par les workflows |
| `docker` | Image de base du Dockerfile |

![Configuration hebdomadaire des trois écosystèmes](<preuve/tp3/Capture d'écran 2026-12-02 144550.png>)

La capture des paramètres montre **Dependabot alerts** et **Dependabot security updates** activés.

![Activation des alertes et mises à jour de sécurité Dependabot](<preuve/tp3/Capture d'écran 2026-12-02 143118.png>)

La consultation du dépôt public le 2 décembre 2026 confirme des PR ouvertes par `dependabot[bot]` pour les trois écosystèmes, notamment :

- [PR #35 – Jinja2, de 3.1.4 à 3.1.6](https://github.com/Lynxquou/vincitasks/pull/35) pour Python ;
- [PR #29 – actions/setup-python, de 5.6.0 à 7.1.0](https://github.com/Lynxquou/vincitasks/pull/29) pour GitHub Actions ;
- [PR #27 – Python, de 3.12 à 3.14](https://github.com/Lynxquou/vincitasks/pull/27) pour Docker.

### TP 3B · Pipeline de sécurité

#### Étape 7 · Compléter security.yml

Le workflow `.github/workflows/security.yml` regroupe cinq jobs indépendants, exécutés en parallèle : `secrets`, `sast`, `bandit`, `sca` et `image`.

Il est déclenché par un push sur `main`, une Pull Request vers `main`, un lancement manuel avec `workflow_dispatch` et une planification hebdomadaire `0 6 * * 1`, le lundi à 06h00 UTC.

| Job | Outil et configuration | Comportement |
|---|---|---|
| `secrets` – Secrets (Gitleaks) | Action Gitleaks, récupération de tout l'historique avec `fetch-depth: 0`, puis scan Docker Gitleaks v8.30.1 avec `--all` et `--redact`. | Bloquant. |
| `sast` – SAST (Semgrep) | Conteneur `semgrep/semgrep`, règles `p/python` et `p/owasp-top-ten`, rapport `semgrep.sarif` publié dans Code scanning. | Rapport non bloquant, avec `continue-on-error: true`. |
| `bandit` – Analyse Python (Bandit) | `bandit -r app wsgi.py --severity-level medium`. | Bloquant dès la sévérité moyenne. |
| `sca` – Analyse des dépendances (SCA) | `pip-audit -r requirements.txt`, puis Trivy sur le système de fichiers avec `severity: HIGH,CRITICAL`, `ignore-unfixed: true` et `exit-code: 1`. | Bloquant. L'étape Trivy est exécutée même après l'échec de pip-audit, si le checkout a réussi et que le workflow n'est pas annulé. |
| `image` – Analyse Docker et SBOM | Construction de `vincitasks:security`, analyse Trivy de l'image avec les mêmes seuils, puis génération du SBOM CycloneDX. | Le scan de l'image est bloquant. La génération et l'archivage du SBOM restent exécutés après son échec, si l'image a été construite et que le workflow n'est pas annulé. |

Les permissions sont définies job par job. Semgrep dispose de `contents: read`, `security-events: write` et `actions: read` pour publier le rapport SARIF. Bandit, SCA et l'analyse Docker disposent de `contents: read`. Le job Gitleaks conserve `contents: read` et `pull-requests: write`.

##### Résultats de l'exécution

| Contrôle | Résultat observé |
|---|---|
| Gitleaks sur les commits de la PR | 4 commits analysés, aucune détection non ignorée. |
| Gitleaks sur l'historique complet | 51 commits analysés, aucune détection non ignorée. |
| Semgrep | 187 règles exécutées sur 25 fichiers, 16 détections. Publication du rapport SARIF terminée. |
| Bandit | 3 alertes de sévérité moyenne ; arrêt avec le code `1`. |
| pip-audit | 25 signalements dans 4 paquets ; arrêt avec le code `1`. |
| Trivy sur les fichiers | Aucune vulnérabilité affichée pour `requirements.txt` avec les filtres configurés ; étape réussie. |
| Trivy sur l'image Docker | 2 détections de sévérité haute, aucune critique ; arrêt avec le code `1`. |
| SBOM | Fichier `sbom.cdx.json` généré, puis archivé sous le nom `sbom-vincitasks` avec une conservation de 90 jours. |

Le fichier `.gitleaksignore` est pris en compte.

Semgrep produit un rapport même lorsque le job est vert. Ses 16 détections sont enregistrées dans `semgrep.sarif`, dont la publication est effectuée par `github/codeql-action/upload-sarif@v3`. Le rapport est accessible depuis **Security → Code scanning**.

##### Bandit · Analyse du code Python

Les trois alertes atteignent le seuil de blocage configuré :

| Règle | Fichier et ligne | Sévérité | Confiance | Problème détecté |
|---|---|---|---|---|
| `B104` – `hardcoded_bind_all_interfaces` | `wsgi.py:6` | Moyenne | Moyenne | Écoute sur toutes les interfaces avec `host="0.0.0.0"`. |
| `B608` – `hardcoded_sql_expressions` | `app/routes.py:68` | Moyenne | Faible | Construction d'une requête SQL par concaténation de la valeur de recherche `q`. |
| `B506` – `yaml_load` | `app/routes.py:76` | Moyenne | Haute | Chargement des données de la requête avec `yaml.load(..., Loader=yaml.Loader)`. |

![Échec de Bandit sur trois alertes de sévérité moyenne](<preuve/tp3/Capture d'écran 2026-12-02 155102.png>)

##### SCA · Analyse des dépendances

pip-audit annonce 25 signalements pour Flask, Werkzeug, Jinja2 et Requests. Certaines lignes sont répétées : le tableau ci-dessous regroupe les **14 couples paquet/identifiant distincts**, sans dupliquer les entrées. Le fichier analysé est `requirements.txt`. La sévérité n'est pas indiquée dans ce résultat pip-audit.

| Paquet | Version analysée | Identifiant | Version corrigée indiquée |
|---|---|---|---|
| Flask | 3.0.3 | `PYSEC-2026-2151` | 3.1.3 |
| Werkzeug | 3.0.3 | `PYSEC-2026-2045` | 3.0.6 |
| Werkzeug | 3.0.3 | `PYSEC-2026-1860` | 3.0.6 |
| Werkzeug | 3.0.3 | `PYSEC-2026-2046` | 3.1.4 |
| Werkzeug | 3.0.3 | `PYSEC-2026-2044` | 3.1.5 |
| Werkzeug | 3.0.3 | `PYSEC-2026-2320` | 3.1.6 |
| Werkzeug | 3.0.3 | `PYSEC-2026-3417` | 3.0.6 |
| Werkzeug | 3.0.3 | `PYSEC-2026-4312` | 3.1.9 |
| Jinja2 | 3.1.4 | `PYSEC-2026-1475` | 3.1.5 |
| Jinja2 | 3.1.4 | `PYSEC-2026-1472` | 3.1.5 |
| Jinja2 | 3.1.4 | `PYSEC-2026-1471` | 3.1.6 |
| Requests | 2.31.0 | `PYSEC-2026-1873` | 2.32.0 |
| Requests | 2.31.0 | `PYSEC-2026-1872` | 2.32.4 |
| Requests | 2.31.0 | `PYSEC-2026-2275` | 2.33.0 |

![Échec de pip-audit sur les dépendances Python](<preuve/tp3/Capture d'écran 2026-12-02 155111.png>)

L'analyse Trivy du système de fichiers s'exécute ensuite et affiche zéro vulnérabilité pour `requirements.txt` avec les filtres `HIGH,CRITICAL` et `ignore-unfixed: true`. Ce résultat diffère de celui de pip-audit ; le job SCA reste en échec en raison du résultat de pip-audit.

##### Trivy · Analyse de l'image Docker

L'image `vincitasks:security`, identifiée comme Debian 13.8 par Trivy, présente deux détections de sévérité **HIGH** pour une même CVE, sur deux paquets système :

| Paquet dans l'image | CVE affichée | Sévérité | Version installée | Version corrigée indiquée |
|---|---|---|---|---|
| `libzstd-dev` | `CVE-2026-124851` | HIGH | `1.5.7+dfsg-1` | `1.5.7+dfsg-1+deb13u1` |
| `libzstd1` | `CVE-2026-124851` | HIGH | `1.5.7+dfsg-1` | `1.5.7+dfsg-1+deb13u1` |

Le statut `fixed` indique qu'une version corrigée est disponible ; la version installée reste celle signalée. Le scan se termine avec le code `1`.

![Analyse Trivy de l'image avec deux détections HIGH](<preuve/tp3/Capture d'écran 2026-12-02 155213.png>)

##### Génération et conservation du SBOM

Après le scan, Trivy génère l'inventaire des composants au format **CycloneDX** dans `sbom.cdx.json`. L'artefact `sbom-vincitasks` est téléversé avec succès, avec une taille compressée de **52 911 octets** et une conservation configurée à **90 jours**.

L'artefact est associé à l'[exécution du workflow de sécurité](https://github.com/Lynxquou/vincitasks/actions/runs/46911163819) et peut être téléchargé depuis la rubrique **Artifacts** : [sbom-vincitasks](https://github.com/Lynxquou/vincitasks/actions/runs/46911163819/artifacts/15622441049).

La génération du SBOM réussit malgré l'échec du scan de vulnérabilités de l'image. Le SBOM constitue l'inventaire des composants ; sa génération ne valide pas l'absence de vulnérabilités.

#### Étape 8 · Rendre les contrôles obligatoires

Les règles de `main` imposent les contrôles suivants :

- `lint`, `test (3.11)` et `test (3.12)` ;
- `Secrets (Gitleaks)` ;
- `Analyse Python (Bandit)` ;
- `Analyse des dépendances (SCA)` ;
- `Analyse Docker et SBOM` ;
- `SAST (Semgrep)`.

La mise à jour de la branche avec la branche de référence est également exigée.

![Contrôles requis et branche à jour exigés sur main](<preuve/tp3/Capture d'écran 2026-12-02 155655.png>)

Semgrep figure dans les contrôles requis, mais son job conserve `continue-on-error: true` : ses détections restent traitées sous forme de rapport non bloquant. Bandit, SCA et l'analyse de l'image échouent sur le code analysé, conformément à l'exercice de détection demandé à cette étape.

La capture de la PR montre trois checks en échec et cinq réussis. Elle montre également une revue CODEOWNERS attendue de `Flae-Flo`, une branche à mettre à jour et la fusion bloquée. Les checks de sécurité obligatoires sont visibles dans la capture des règles ci-dessus.

![État de la Pull Request avec trois contrôles de sécurité en échec](<preuve/tp3/Capture d'écran 2026-12-02 155254.png>)

### TP 3C · Remédiation, non-régression et conformité

#### Étape 9 · Corriger le code et vérifier la non-régression

Les tests de `tests/test_security.py` ont été écrits et exécutés avant de corriger le code : **9 cas ont échoué et 1 a réussi**. Après correction, la suite complète comprend **19 tests réussis** : les 9 tests existants et les 10 cas de sécurité.

| Contrôle | Constat avant correction | Correction | Résultat après correction |
|---|---|---|---|
| Injection SQL | Le terme `' OR '1'='1` fait ressortir les deux tâches créées par le test. | Paramètre SQLite `?` pour le terme de recherche. | HTTP 200 et liste vide. |
| Recherche avec apostrophe | Une erreur de syntaxe SQLite est déclenchée. | Même requête paramétrée. | Seule la tâche correspondant au terme est retournée. |
| YAML avec tag Python | Le document est accepté avec HTTP 201 et la fonction système remplacée par un témoin est appelée. | `yaml.safe_load` et traitement de `yaml.YAMLError`. | HTTP 400, témoin non appelé et aucune tâche créée. |
| YAML invalide ou mauvais type | Une erreur est propagée ou le document est accepté avec HTTP 201. | Validation d'une liste de chaînes avant toute écriture. | Quatre cas refusés avec HTTP 400, sans ajout de tâche. |
| Import valide | HTTP 201 et deux tâches importées. | Fonctionnement conservé. | HTTP 201 et deux tâches importées. |
| Debug du serveur local | `debug=True`. | `debug=False`. | Option vérifiée par le test. |
| Adresse du serveur local | `host="0.0.0.0"`. | `host="127.0.0.1"`. | Option vérifiée par le test. |

Le test YAML remplace `os.system` par un témoin afin de vérifier qu'il n'est pas appelé après correction, sans exécuter de commande système pendant le test.

##### Résultats des tests et analyses

Avant correction, sur les 10 cas de sécurité :

```text
9 failed, 1 passed in 0.67s
```

Après correction, sur la suite complète lors de la première vérification locale :

```text
...................                                                      [100%]
19 passed in 0.60s
```

Les tests sont conservés dans [tests/test_security.py](tests/test_security.py).

Bandit ne relève plus d’alerte sur `app/` et `wsgi.py` au seuil `medium` :

```text
No issues identified.
```

Résultat de Ruff :

```text
All checks passed!
```

Vérification du 3 décembre 2026 sur Debian : les 19 tests passent, Bandit ne relève aucune alerte et pip-audit affiche `No known vulnerabilities found`.

![Tests avant et après correction, Bandit et audit des dépendances](<preuve/tp3/Capture d'écran 2026-12-03 090239.png>)

Semgrep a également identifié des références d'actions modifiables et l'absence de délai d'attente dans Dependabot. Les actions restantes ont été épinglées par SHA complet. Un `cooldown` de 7 jours est configuré pour les mises à jour de versions des trois écosystèmes. Le scan avec `p/python` et `p/owasp-top-ten` passe de **16 détections avant correction à 0 après correction** sur le code et les configurations analysés.

##### Inventaire des détections Semgrep avant correction

Les emplacements ci-dessous correspondent au code avant correction. Les niveaux `error` et `warning` sont ceux du SARIF.

| Règle Semgrep | Fichier et ligne avant correction | Niveau SARIF | Correction |
|---|---|---|---|
| `dependabot-missing-cooldown` | `.github/dependabot.yml:5` | `warning` | Délai de 7 jours pour les mises à jour de versions. |
| `dependabot-missing-cooldown` | `.github/dependabot.yml:11` | `warning` | Délai de 7 jours pour les mises à jour de versions. |
| `dependabot-missing-cooldown` | `.github/dependabot.yml:17` | `warning` | Délai de 7 jours pour les mises à jour de versions. |
| `github-actions-mutable-action-tag` | `.github/workflows/cd.yml:33` | `warning` | Référence de l’action épinglée par SHA complet. |
| `github-actions-mutable-action-tag` | `.github/workflows/cd.yml:36` | `warning` | Référence de l’action épinglée par SHA complet. |
| `github-actions-mutable-action-tag` | `.github/workflows/cd.yml:44` | `warning` | Référence de l’action épinglée par SHA complet. |
| `github-actions-mutable-action-tag` | `.github/workflows/cd.yml:53` | `warning` | Référence de l’action épinglée par SHA complet. |
| `github-actions-mutable-action-tag` | `.github/workflows/cd.yml:74` | `warning` | Référence de l’action épinglée par SHA complet. |
| `github-actions-mutable-action-tag` | `.github/workflows/cd.yml:111` | `warning` | Référence de l’action épinglée par SHA complet. |
| `github-actions-mutable-action-tag` | `.github/workflows/ci.yml:60` | `warning` | Référence de l’action épinglée par SHA complet. |
| `github-actions-mutable-action-tag` | `.github/workflows/rollback.yml:34` | `warning` | Référence de l’action épinglée par SHA complet. |
| `github-actions-mutable-action-tag` | `.github/workflows/security.yml:75` | `warning` | Référence de l’action épinglée par SHA complet. |
| `github-actions-mutable-action-tag` | `.github/workflows/security.yml:179` | `warning` | Référence de l’action épinglée par SHA complet. |
| `tainted-sql-string` | `app/routes.py:68` | `error` | Requête SQL paramétrée. |
| `avoid-pyyaml-load` | `app/routes.py:76` | `error` | Chargement YAML sûr et validation du document. |
| `avoid_app_run_with_bad_host` | `wsgi.py:6` | `warning` | Écoute sur 127.0.0.1 et debug désactivé. |

Résultat après correction sur GitHub :

```text
Ran 187 rules on 28 files: 0 findings.
```

La capture du 2 décembre montre une exécution GitHub du workflow Security avec ses cinq jobs réussis. Semgrep exécute **187 règles sur 28 fichiers suivis par Git** et termine avec **0 détection**.

![Semgrep sans détection et cinq jobs Security réussis](<preuve/tp3/Capture d'écran 2026-12-03 090613.png>)

#### Étape 10 · Mettre à jour les dépendances et l'image

| Dépendance | Avant | Après |
|---|---|---|
| Flask | 3.0.3 | 3.1.3 |
| Werkzeug | 3.0.3 | 3.1.9 |
| Jinja2 | 3.1.4 | 3.1.6 |
| Gunicorn | 22.0.0 | 27.0.1 |
| PyYAML | 6.0.2 | 6.0.4 |
| Requests | 2.31.0 | 2.34.2 |

pip-audit ne trouve plus de vulnérabilité connue parmi les **14 dépendances directes et transitives** analysées. Le résultat est visible dans la capture des contrôles du 2 décembre.

```text
No known vulnerabilities found
```

Les deux étapes du Dockerfile utilisent `python:3.12-slim`. La copie dans l'image finale est limitée à `app/` et `wsgi.py`. Le contexte de build exclut notamment les preuves, les tests et les fichiers Git avec `.dockerignore`.

Le paquet système `libzstd1` est mis à jour vers `1.5.7+dfsg-1+deb13u1` pour corriger `CVE-2026-124851`. Le scan de l'image finale avec Trivy 0.70.0 ne relève plus de vulnérabilité **HIGH ou CRITICAL disposant d'un correctif**, avec les filtres du TP. L'application répond à `/health` et s'exécute avec l'UID 10001.

| Vérification | Résultat |
|---|---|
| Construction de `vincitasks:tp3c` | Réussie. |
| Trivy 0.70.0 sur l'image | 0 détection avec `HIGH,CRITICAL` et `ignore-unfixed: true`. |
| Trivy sur les dépendances du système de fichiers | 0 détection avec les mêmes filtres. |
| Démarrage avec Gunicorn | `/health` répond avec `status: ok`. |
| Utilisateur applicatif | UID 10001, GID 10001. |
| SBOM local de l'image finale | CycloneDX, 103 composants. |

Le scan Docker et le SBOM archivé sont illustrés par les captures ci-dessous. Le SBOM complet est disponible dans les artefacts du workflow GitHub, sous le nom `sbom-vincitasks`.

La capture du 3 décembre confirme la réussite du scan Trivy 0.70.0 de `vincitasks:security` : le tableau affiche zéro vulnérabilité pour Debian 13.8 et les paquets Python analysés avec les filtres du workflow. Le job « Analyse Docker et SBOM » est réussi.

![Scan Trivy de l'image Docker réussi après correction](<preuve/tp3/Capture d'écran 2026-12-03 090812.png>)

Le résumé GitHub affiche l'artefact **`sbom-vincitasks`**, d'une taille de **12,7 KB** dans l'interface, ainsi que l'artefact `gitleaks-results.sarif`. Le résumé Gitleaks indique **« No leaks detected »**. La présence du SBOM archivé est ainsi documentée.

![Résumé Gitleaks et artefacts conservés, dont le SBOM VinciTasks](<preuve/tp3/Capture d'écran 2026-12-03 090949.png>)

#### Étape 11 · Documenter les exceptions

Le fichier `.trivyignore` ne contient **aucune exclusion active**. Un modèle commenté décrit les champs à renseigner : identifiant, justification, validateur, date de validation et expiration dans un délai maximal de 30 jours. Aucune validation RSSI ni dérogation n'est revendiquée.

#### Étape 12 · Matrice de conformité PSSI

La matrice ci-dessous couvre les dix règles R1 à R10. Elle distingue les contrôles vérifiés, les couvertures partielles et les règles non couvertes, avec les propositions correspondantes.

| Règle | Contrôle automatisé | Où dans le pipeline | Preuve produite | Limite ou risque résiduel et proposition |
|---|---|---|---|---|
| R1 – Absence de secrets et révocation sous 24 h | Couverture partielle : Gitleaks en CI sur l'historique et hook pre-commit. | Job `secrets` de `security.yml`, `.pre-commit-config.yaml`. | Résultats Gitleaks et capture du commit refusé présentés au TP3A/B ; `.gitleaksignore`. | L'exception de détection ne supprime pas les anciennes valeurs de l'historique. La révocation effective et son délai ne sont pas prouvés par ces contrôles. Proposition : tracer la rotation et les incidents, puis décider du nettoyage de l'historique. |
| R2 – Revue distincte de l'auteur et approbation avant production | Couverture partielle : CODEOWNERS et contrôles requis de `main`. | Règles de branche et `.github/CODEOWNERS`. | Captures de la PR et des contrôles requis dans le README TP3B. | L'approbation distincte avant chaque déploiement n'est pas démontrée par les fichiers du pipeline. Proposition : validation tracée de l'environnement production et séparation de l'auteur et du valideur. |
| R3 – Aucune vulnérabilité haute/critique corrigible en production | Couverture partielle : pip-audit et Trivy avec arrêt sur les seuils configurés. | Jobs `sca` et `image` de `security.yml`. | Audit Python et scan de l'image finale sans détection au seuil du TP. | Le workflow CD publie séparément ; le scan n'est pas un préalable explicite à cette publication. Proposition : faire dépendre la publication des scans du même contenu et conserver leur lien au digest livré. |
| R4 – Analyse de sécurité à chaque modification, blocage dès moyenne | Couverture partielle : Bandit au seuil moyen, Semgrep en rapport et Gitleaks. | Jobs `bandit`, `sast` et `secrets`. | Résultats Bandit sans alerte, SARIF Semgrep avant/après, captures des contrôles requis. | Semgrep conserve `continue-on-error: true` conformément au TP3B. Les alertes hors du périmètre Bandit ne sont donc pas toutes bloquantes. Proposition : définir un seuil Semgrep bloquant après validation des règles. |
| R5 – Image minimale, non root et analysée avant publication | Couverture partielle : image Slim, `USER 10001`, Trivy image. | Dockerfile et job `image`. | Construction, UID/GID du conteneur et rapport Trivy de l'image finale. | Le scan de sécurité et la publication CD reposent sur des constructions distinctes. Proposition : scanner le digest qui sera publié avant de l'autoriser. |
| R6 – SBOM conservé pour chaque version livrée | Couverture partielle : génération CycloneDX et artefact `sbom-vincitasks`. | Job `image`, étapes de génération et d'archivage. | SBOM local de 103 composants ; artefact GitHub sbom-vincitasks visible sur la capture du 3 décembre. | L'association systématique à chaque version livrée n'est pas démontrée. Proposition : nommer et publier le SBOM avec la version et le digest de l'image livrée. |
| R7 – Moindre privilège et gestion des secrets | Couverture partielle : `permissions: {}` global, droits par job, checkout sans identifiants persistants. | Workflows CI/CD/sécurité/rollback et environnement production. | YAML des workflows ; capture de `SECRET_KEY` dans l'environnement production. | La chaîne complète d'injection et de lecture des secrets applicatifs reste à démontrer. Proposition : vérifier leur lecture par l'application et leur transmission au conteneur, sans afficher leur valeur. |
| R8 – Dérogation RSSI tracée et limitée à 30 jours | **Non couverte** pour la validation RSSI et le contrôle automatique des dérogations. `.trivyignore` ne contient aucune exception active. | Fichier `.trivyignore` consulté lors des scans Trivy. | Modèle commenté, aucun identifiant exclu. | Aucun mécanisme du pipeline ne valide l'identité de l'approbateur. Proposition : associer chaque dérogation à une validation tracée et contrôler son expiration automatiquement. |
| R9 – Tests dynamiques de sécurité en recette avant production | **Non couverte** : le smoke test `/health` contrôle la disponibilité et ne constitue pas un DAST. | Jobs de recette et de production du CD. | Résultats de disponibilité conservés au TP2 et test local du conteneur. | Les vulnérabilités détectables à l'exécution ne sont pas couvertes. Proposition : ajouter un contrôle DAST après la recette et avant la production. |
| R10 – Traces et preuves conservées 90 jours | Couverture partielle : `retention-days: 90` pour le SBOM. | Étape d'archivage du job `image`. | Configuration YAML de conservation à 90 jours, capture de l’artefact GitHub, captures dans `preuve/tp3/` et résultats reproduits dans ce rapport. | La durée de 90 jours n'est pas démontrée pour l'ensemble des journaux et artefacts. Proposition : harmoniser les rétentions du dépôt et de tous les rapports de contrôle. |

---

## TP DAST, IAST et performance du pipeline


### Étape 1 — DAST avec OWASP ZAP

Nous avons intégré un workflow `dast.yml`, déclenché après un CD réussi ou manuellement. Il reconstruit l'application au commit concerné, démarre le conteneur sur le runner, vérifie `/health`, crée une tâche de test et lance un scan baseline sur `/tasks`. Les rapports HTML et JSON sont archivés même si le scan échoue, avec une conservation configurée à 90 jours (R10).

Le premier scan (DAST #5) a duré 1 min 16 s au total, dont 55 s pour ZAP. Il a retourné un code 1 : 63 règles sans alerte, 1 FAIL, 3 WARN et 1 IGNORE. Les cinq alertes sont détaillées ci-dessous. La sévérité ZAP est distincte de la décision de blocage.

| ID | Alerte | Risque ZAP | Occurrences | Décision | Justification |
|---|---|---|---:|---|---|
| 10021 | X-Content-Type-Options absent | Faible | 1 | FAIL | Évite l'interprétation incorrecte du type MIME ; contrôle bloquant demandé. |
| 10038 | CSP absente | Moyen | 2 | WARN | API JSON ; risque réduit mais correction demandée. |
| 10063 | Permissions Policy absente | Faible | 3 | WARN | Durcissement des fonctionnalités du navigateur, non utilisées par l'API. |
| 90004 | Cross-Origin-Resource-Policy absente ou invalide | Faible | 1 | WARN | Protection complémentaire contre les chargements inter-origines. |
| 10049 | Storable and Cacheable Content | Informatif | 4 | IGNORE | Règle initiale du TP ; données fictives en recette. Le cache reste à proscrire pour les réponses sensibles. |

Nous avons ajouté explicitement les règles 10063 et 90004 au fichier `zap-rules.tsv`. Les tabulations ont été vérifiées. Ces décisions participent à R9 ; toute dérogation réelle doit être validée par le RSSI, justifiée et limitée dans le temps (R8). Le scan baseline est principalement passif ; la racine `/` renvoie 404, ce qui limite l'exploration. Le déclenchement après le CD ne constitue pas une barrière avant production : pour respecter complètement R9, il faudrait conditionner le job de production à un DAST réussi en recette, idéalement sur le même digest.

![Premier scan bloquant](preuves/tp4/A-dast-echec.png)

[Rapport HTML](preuves/tp4/zap-rapport.html) · [Rapport JSON](preuves/tp4/zap-rapport.json) · [Workflow](preuves/tp4/A-dast-workflow.png) · [Artefacts](preuves/tp4/A-zap-artefacts.png) · [Règles finales](preuves/tp4/A-zap-regles-finales.png)

### Étape 2 — Corriger et protéger

Les tests de non-régression des en-têtes ont été exécutés sur quatre routes : `/health`, `/tasks`, `/tasks/search?q=test` et `/tasks/999999` (route d'erreur). Les quatre tests passent. La suite complète contient 19 tests réussis et Ruff ne signale aucune erreur.

La correction demandée porte notamment sur `X-Content-Type-Options: nosniff`, `Content-Security-Policy: default-src 'none'` et `Cache-Control: no-store`. Les résultats locaux sont confirmés. Après correction, le DAST #9 (commit `a569956`) est passé au vert : 1 min 16 s au total, 1 min 12 s pour le job, un artefact archivé. Le détail exact des en-têtes implémentés et les compteurs finaux ZAP ne sont pas fournis ; la réussite confirme le passage du contrôle bloquant configuré, pas l’absence de tout avertissement.

![Tests de non-régression](preuves/tp4/B-tests-en-tetes.png)

![DAST après correction](preuves/tp4/A-dast-success.png)

### Étape 3 — IAST pédagogique

Le test intercepte les appels à `execute()` de SQLite via une sonde qui représente le puits instrumenté.
Il injecte le marqueur `ZZTAINTZZ` dans les données utilisateur envoyées aux routes `/tasks`, `/tasks/search` et `/tasks/import`.
Si le marqueur apparaît dans le texte SQL plutôt que dans les paramètres liés, le flux est considéré comme non paramétré et le test échoue.

| Version | Résultat observé |
|---|---|
| Code initial (selon le test transmis) | 1 échec, 2 réussites : le marqueur apparaît dans la requête de recherche SQL. |
| Code corrigé | 3 réussites : aucune entrée non paramétrée détectée dans les flux testés. |

![IAST avant correction](preuves/tp4/C-iast-avant.png)

![IAST après correction](preuves/tp4/C-iast-apres.png)

| Vulnérabilité | Limite du test |
|---|---|
| Secrets en dur | N'analyse pas le code source. |
| Désérialisation YAML non sécurisée | Seul le puits SQL est instrumenté. |
| Dépendances vulnérables | Ne vérifie pas les versions des bibliothèques. |
| En-têtes HTTP absents | Ne contrôle pas les réponses HTTP. |
| Injection SQL sur une route non testée | Seuls les flux exécutés sont observés. |

L'IAST complète Gitleaks, Bandit, Trivy et OWASP ZAP. Il ne garantit pas l'absence de toute vulnérabilité.

### Étape 4 — Performance du pipeline

Nous avons ajouté `concurrency` au workflow Security afin d'annuler les exécutions obsolètes pour une même référence, et un `timeout-minutes: 10` aux 13 jobs des cinq workflows (CI, Security, CD, DAST et Rollback). Le cache pip, le cache Docker du CD et la concurrency de la CI étaient déjà présents. Nous avons conservé les checks obligatoires sans filtre `paths-ignore` pour éviter de bloquer les PR.

| Workflow | Avant | Optimisation | Après | Évolution |
|---|---:|---|---:|---:|
| CI | 31 s | Timeout | 45 s | +45,2 % |
| Security | 42 s | Concurrency + timeout | 48 s | +14,3 % |
| CD | 3 min 04 s | Timeout | 1 min 43 s | −44,0 % |
| DAST | 1 min 16 s | Timeout | 1 min 15 s | −1,3 % |

Les mesures avant (CI #77, Security #45, CD #19, DAST #5) et après (CI #80, Security #48, CD #20, DAST #8) portent sur des exécutions ponctuelles. Les deux scans DAST sont en échec ; les autres workflows réussissent. La baisse du CD ne peut pas être attribuée au timeout, notamment car le délai d'approbation et d'attente varie. Les jobs CD cumulent 49 s avant et 62 s après, hors attente entre jobs. Nos optimisations limitent les exécutions inutiles ou bloquées plutôt que la durée des exécutions normales. Pour mesurer leurs gains propres, il faudrait comparer plusieurs runs équivalents, tester l'annulation d'un run obsolète et vérifier le comportement du timeout en cas de blocage.

[Concurrency](preuves/tp4/D-optimisation-concurrency.png) · [Relevé des timeouts](preuves/tp4/D-optimisation-timeout.txt)

| Workflow | Preuve avant | Preuve après |
|---|---|---|
| CI | [Capture](preuves/tp4/D-ci-avant.png) | [Capture](preuves/tp4/D-ci-apres.png) |
| Security | [Capture](preuves/tp4/D-securite-avant.png) | [Capture](preuves/tp4/D-securite-apres.png) |
| CD | [Capture](preuves/tp4/D-cd-avant.png) | [Capture](preuves/tp4/D-cd-apres.png) |
| DAST | [Capture](preuves/tp4/D-dast-avant.png) | [Capture](preuves/tp4/D-dast-apres.png) |

### Étape 5 — Indicateurs DORA et SLO

Commande : `python scripts/dora.py --jours 7`.

| Indicateur | Résultat |
|---|---|
| Fréquence | 20 déploiements, 2,86 par jour |
| Délai de mise en production | Médiane 2,2 min |
| Taux d'échec des changements | 5 % (1 rollback) |
| Temps de restauration | Médiane 1,2 min |
| CI | 85 exécutions ; taux de succès 95 % |
| Durée CI | Médiane 0,6 min ; p95 1,1 min |
| SLO | Respecté selon le script |

![Indicateurs DORA](preuves/tp4/E-dora-resultats.png)

Le script considère un CD réussi comme un déploiement, même si les environnements sont simulés. Le délai utilise la date du commit et la dernière mise à jour du workflow, pas la mise en service réelle. Le taux d'échec additionne les CD échoués et tous les rollbacks : un incident peut être compté deux fois et un build raté n'est pas forcément un incident de production. Le temps de restauration commence à la création du rollback réussi et non au début de l'incident. Le SLO est évalué avec un p95 inférieur ou égal à 10 minutes, alors que le texte impose strictement moins de 10 minutes ; il serait préférable de calculer directement la proportion des CI sous ce seuil. Le script récupère au maximum les 200 dernières exécutions de chaque workflow, puis conserve celles terminées dans la période étudiée. En entreprise, nous compléterions ces métriques par les événements réels de déploiement, la supervision et le suivi des incidents.

### Étape 6 · Analyse de cause d'un échec

#### 1. Symptôme

- **Workflow :** Security
- **Job :** Secrets (Gitleaks)
- **Étape :** Scan complet de l'historique Git
- **Erreur :** `leaks found: 1 – Process completed with exit code 1`

Malgré la suppression des secrets présents dans le code source, Gitleaks continuait de détecter une clé dans le fichier `app/config.py`, empêchant la validation du pipeline.

#### 2. Composant défaillant

Le problème concerne la gestion de l'historique Git et des secrets. Gitleaks fonctionnait correctement en détectant une exposition antérieure.

#### 3. Analyse des cinq pourquoi

| Pourquoi ? | Explication |
|---|---|
| Pourquoi le pipeline échoue-t-il ? | Gitleaks détecte un secret. |
| Pourquoi détecte-t-il un secret alors qu'il a été supprimé ? | Le secret reste présent dans un ancien commit. |
| Pourquoi cet ancien commit est-il analysé ? | Le pipeline analyse l'intégralité de l'historique Git. |
| Pourquoi la suppression du secret ne suffit-elle pas ? | Git conserve les versions précédentes des fichiers. |
| Pourquoi le secret a-t-il pu être enregistré initialement ? | Aucun contrôle automatique des secrets n'était en place avant les premiers commits. |

**Cause principale :** absence initiale de contrôle préventif des secrets avant leur intégration dans l'historique Git.

#### 4. Correction appliquée

Les secrets ont été retirés du code source. Un fichier `.gitleaksignore` a été ajouté afin d'exclure précisément l'empreinte du secret historique déclaré révoqué.

Cette exclusion ne supprime pas le secret de l'historique Git et ne remplace pas sa révocation.

#### 5. Contrôles préventifs

Afin de détecter plus tôt ce type d'incident, plusieurs mesures ont été mises en place :

- Installation d'un hook Gitleaks en pre-commit.
- Analyse automatique de l'historique Git dans le pipeline de sécurité.
- Stockage de `SECRET_KEY` dans les secrets de l'environnement GitHub.

Le contrôle pre-commit a été testé en introduisant volontairement un faux jeton GitHub. Le commit a été refusé avant son intégration dans l'historique.

[Empreinte historique déclarée révoquée](preuves/tp4/F-gitleaksignore.png) · [Preuve du refus pré-commit](preuves/tp4/F-gitleaks-refus.png).

La capture du refus pré-commit illustre le contrôle préventif, et non l’échec du job Security décrit ci-dessus. La capture spécifique de cet échec historique n’a pas été transmise avec les preuves tp4 ; elle peut être ajoutée depuis les preuves du jour 3 si disponible. La révocation est déclarée dans le fichier, non vérifiée indépendamment.


## Bilan

Le TP 1 a permis de sécuriser les contributions au dépôt et d'automatiser la validation du code avec Ruff et Pytest sur plusieurs versions de Python. Le TP 2 a étendu cette chaîne à la construction des images Docker, à leur publication dans GHCR et au déploiement par digest en recette puis en production.

Le retour arrière a montré qu'il est possible de réutiliser une version précédente sans relancer de build. Dans un environnement réel, il resterait à prévoir un serveur de déploiement permanent ainsi qu'une stratégie de sauvegarde et de restauration de la base de données SQLite.

Le TP 3 complète cette chaîne par Gitleaks, Semgrep, Bandit, pip-audit et Trivy. Les contrôles détectent les problèmes du code et des composants analysés ; le pipeline produit aussi un SBOM CycloneDX archivé pendant 90 jours.

Le TP 3C corrige les failles de recherche et d'import YAML, sécurise le serveur local et met à jour les composants. Les 19 tests passent, les analyses locales sont au vert avec leurs seuils configurés et les limites de conformité sont recensées dans le rapport.
