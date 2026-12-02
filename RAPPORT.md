# Rapport de TP – CI/CD M1

Nom(s) :
Dépôt : [Lynxquou/vincitasks](https://github.com/Lynxquou/vincitasks)

## Jour 1 – Contrôle des changements et premier pipeline
- Règles de protection choisies et justification :
- Preuve du refus de push direct (capture) :
- Durée du pipeline avant / après cache :
- Difficultés rencontrées :

## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

### Périmètre et état des vérifications

Les travaux du Jour 3 couvrent les secrets, le durcissement des workflows, les analyses de sécurité, les corrections et les tests de non-régression. Les corrections du TP3C sont préparées sur `fix/securite`. Les contrôles décrits ci-dessous ont été exécutés localement le 2 décembre 2026 ; une nouvelle exécution GitHub reste à confirmer après le push.

L'inventaire des secrets, la procédure de remédiation, les captures du TP3A et les résultats initiaux du TP3B sont conservés dans le [README](README.md#tp-3--sécurité-et-devsecops). Aucune valeur secrète n'est recopiée dans ce rapport.

### Étape 9 · Tests avant correction, puis remédiation

Les 10 cas de `tests/test_security.py` ont été écrits avant les corrections. La première exécution a donné **9 échecs et 1 réussite**. Le cas déjà fonctionnel était l'import d'une liste YAML valide. La suite complète après correction donne **19 réussites**, en incluant les 9 tests existants.

| Contrôle | Constat avant correction | Correction | Résultat après correction |
|---|---|---|---|
| Injection SQL | Le terme `' OR '1'='1` fait ressortir les deux tâches créées par le test. | Paramètre SQLite `?` pour le terme de recherche. | HTTP 200 et liste vide. |
| Recherche avec apostrophe | Une erreur de syntaxe SQLite est déclenchée. | Même requête paramétrée. | Seule la tâche correspondant au terme est retournée. |
| YAML avec tag Python | Le document est accepté avec HTTP 201 et la fonction système remplacée par un témoin est appelée. | `yaml.safe_load` et traitement de `yaml.YAMLError`. | HTTP 400, témoin non appelé et aucune tâche créée. |
| YAML invalide ou mauvais type | Une erreur est propagée ou le document est accepté avec HTTP 201. | Validation d'une liste de chaînes avant toute écriture. | Quatre cas refusés avec HTTP 400, sans ajout de tâche. |
| Import valide | HTTP 201 et deux tâches importées. | Fonctionnement conservé. | HTTP 201 et deux tâches importées. |
| Debug du serveur local | `debug=True`. | `debug=False`. | Option vérifiée par le test. |
| Adresse du serveur local | `host="0.0.0.0"`. | `host="127.0.0.1"`. | Option vérifiée par le test. |

La fonction `os.system` est remplacée par un témoin pendant le test YAML : aucune commande système n'est réellement exécutée. Le lancement du serveur local est également remplacé par un témoin pour vérifier les options sans ouvrir de port.

Preuves : [exécution avant correction](preuve/tp3/tp3c-tests-avant.txt), [exécution après correction](preuve/tp3/tp3c-tests-apres.txt), [code des tests](tests/test_security.py).

Bandit ne relève plus d'alerte sur `app/` et `wsgi.py` au seuil `medium`. Ruff ne relève pas d'erreur : [Bandit](preuve/tp3/tp3c-bandit.txt), [Ruff](preuve/tp3/tp3c-ruff.txt).

### Inventaire Semgrep et durcissement complémentaire

Les analyses avec `p/python` et `p/owasp-top-ten` portent sur le code, les scripts, le Dockerfile et les configurations GitHub. Elles relèvent **16 détections avant correction et aucune après correction**. L'inventaire ci-dessous donne les emplacements avant correction. Les niveaux `error` et `warning` sont ceux du rapport SARIF ; ils ne sont pas assimilés à un score CVSS.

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

Les actions encore référencées par des tags ont été épinglées par SHA complet en conservant les versions majeures existantes. Les trois écosystèmes de Dependabot ont reçu `cooldown.default-days: 7` pour les mises à jour de versions. Cette option ne retarde pas les mises à jour de sécurité selon la [documentation GitHub](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference#cooldown).

Preuves : [SARIF avant correction](preuve/tp3/tp3c-semgrep-avant.sarif), [SARIF après correction](preuve/tp3/tp3c-semgrep-apres.sarif), [bilan Semgrep avant](preuve/tp3/tp3c-semgrep-avant.txt), [bilan Semgrep après](preuve/tp3/tp3c-semgrep-apres.txt).

### Étape 10 · Dépendances et image corrigées

| Dépendance | Version initiale | Version corrigée testée |
|---|---|---|
| Flask | 3.0.3 | 3.1.3 |
| Werkzeug | 3.0.3 | 3.1.9 |
| Jinja2 | 3.1.4 | 3.1.6 |
| Gunicorn | 22.0.0 | 27.0.1 |
| PyYAML | 6.0.2 | 6.0.4 |
| Requests | 2.31.0 | 2.34.2 |

L'installation des nouvelles versions réussit. Les 19 tests passent. pip-audit analyse 14 dépendances directes et transitives et ne relève plus de vulnérabilité connue. Le résultat initial du TP3B annonçait 25 signalements dans quatre paquets, dont certaines entrées répétées ; leurs identifiants sont conservés dans le README.

L'image est reconstruite avec `python:3.12-slim` pour les deux étapes. La dernière étape copie uniquement l'application et son point d'entrée ; `.dockerignore` exclut notamment les preuves et les tests du contexte de construction.

Le premier scan de l'image Slim montrait encore `CVE-2026-124851` dans `libzstd1`. Le Dockerfile installe la mise à jour `1.5.7+dfsg-1+deb13u1` depuis le dépôt Debian de sécurité. Le scan de l'image finale ne relève plus de vulnérabilité haute ou critique disposant d'un correctif. Aucune exclusion n'est utilisée pour obtenir ce résultat.

| Vérification | Résultat |
|---|---|
| Construction de `vincitasks:tp3c` | Réussie. |
| Trivy 0.70.0 sur l'image | 0 détection avec `HIGH,CRITICAL` et `ignore-unfixed: true`. |
| Trivy sur les dépendances du système de fichiers | 0 détection avec les mêmes filtres. |
| Démarrage avec Gunicorn | `/health` répond avec `status: ok`. |
| Utilisateur applicatif | UID 10001, GID 10001. |
| SBOM local de l'image finale | CycloneDX, 103 composants. |

Preuves : [pip-audit](preuve/tp3/tp3c-pip-audit.json), [construction](preuve/tp3/tp3c-docker-build.txt), [Trivy image](preuve/tp3/tp3c-trivy-image.json), [Trivy fichiers](preuve/tp3/tp3c-trivy-fs.json), [test du conteneur](preuve/tp3/tp3c-docker-smoke.txt), [SBOM](preuve/tp3/tp3c-sbom.cdx.json).

Ces résultats sont liés aux versions, aux règles et aux bases d'avis disponibles au moment de l'exécution. Ils ne constituent pas une garantie d'absence de toute vulnérabilité.

### Étape 11 · Gestion des exceptions

`.trivyignore` ne contient aucune exclusion active. Le fichier fournit un modèle commenté pour l'identifiant, la justification, le validateur, la date de validation et une expiration au plus tard 30 jours après validation. Aucun nom de validateur, aucune approbation RSSI et aucune exception opérationnelle ne sont inventés.

La CVE détectée dans `libzstd1` dispose d'un correctif applicable et a été corrigée. Elle ne justifie donc pas une dérogation.

### Étape 12 · Matrice de conformité PSSI

| Règle | Contrôle automatisé | Où dans le pipeline | Preuve produite | Limite ou risque résiduel et proposition |
|---|---|---|---|---|
| R1 – Absence de secrets et révocation sous 24 h | Couverture partielle : Gitleaks en CI sur l'historique et hook pre-commit. | Job `secrets` de `security.yml`, `.pre-commit-config.yaml`. | Résultats Gitleaks et capture du commit refusé présentés au TP3A/B ; `.gitleaksignore`. | L'exception de détection ne supprime pas les anciennes valeurs de l'historique. La révocation effective et son délai ne sont pas prouvés par ces contrôles. Proposition : tracer la rotation et les incidents, puis décider du nettoyage de l'historique. |
| R2 – Revue distincte de l'auteur et approbation avant production | Couverture partielle : CODEOWNERS et contrôles requis de `main`. | Règles de branche et `.github/CODEOWNERS`. | Captures de la PR et des contrôles requis dans le README TP3B. | L'approbation distincte avant chaque déploiement n'est pas démontrée par les fichiers du pipeline. Proposition : validation tracée de l'environnement production et séparation de l'auteur et du valideur. |
| R3 – Aucune vulnérabilité haute/critique corrigible en production | Couverture partielle : pip-audit et Trivy avec arrêt sur les seuils configurés. | Jobs `sca` et `image` de `security.yml`. | Audit Python et scan de l'image finale sans détection au seuil du TP. | Le workflow CD publie séparément ; le scan n'est pas un préalable explicite à cette publication. Proposition : faire dépendre la publication des scans du même contenu et conserver leur lien au digest livré. |
| R4 – Analyse de sécurité à chaque modification, blocage dès moyenne | Couverture partielle : Bandit au seuil moyen, Semgrep en rapport et Gitleaks. | Jobs `bandit`, `sast` et `secrets`. | Résultats Bandit sans alerte, SARIF Semgrep avant/après, captures des contrôles requis. | Semgrep conserve `continue-on-error: true` conformément au TP3B. Les alertes hors du périmètre Bandit ne sont donc pas toutes bloquantes. Proposition : définir un seuil Semgrep bloquant après validation des règles. |
| R5 – Image minimale, non root et analysée avant publication | Couverture partielle : image Slim, `USER 10001`, Trivy image. | Dockerfile et job `image`. | Construction, UID/GID du conteneur et rapport Trivy de l'image finale. | Le scan de sécurité et la publication CD reposent sur des constructions distinctes. Proposition : scanner le digest qui sera publié avant de l'autoriser. |
| R6 – SBOM conservé pour chaque version livrée | Couverture partielle : génération CycloneDX et artefact `sbom-vincitasks`. | Job `image`, étapes de génération et d'archivage. | SBOM local de 103 composants ; archivage GitHub documenté au TP3B. | L'association systématique à chaque version livrée n'est pas démontrée. Proposition : nommer et publier le SBOM avec la version et le digest de l'image livrée. |
| R7 – Moindre privilège et gestion des secrets | Couverture partielle : `permissions: {}` global, droits par job, checkout sans identifiants persistants. | Workflows CI/CD/sécurité/rollback et environnement production. | YAML des workflows ; capture de `SECRET_KEY` dans l'environnement production. | La chaîne complète d'injection et de lecture des secrets applicatifs reste à démontrer. Proposition : vérifier leur lecture par l'application et leur transmission au conteneur, sans afficher leur valeur. |
| R8 – Dérogation RSSI tracée et limitée à 30 jours | **Non couverte** pour la validation RSSI et le contrôle automatique des dérogations. `.trivyignore` ne contient aucune exception active. | Fichier `.trivyignore` consulté lors des scans Trivy. | Modèle commenté, aucun identifiant exclu. | Aucun mécanisme du pipeline ne valide l'identité de l'approbateur. Proposition : associer chaque dérogation à une validation tracée et contrôler son expiration automatiquement. |
| R9 – Tests dynamiques de sécurité en recette avant production | **Non couverte** : le smoke test `/health` contrôle la disponibilité et ne constitue pas un DAST. | Jobs de recette et de production du CD. | Résultats de disponibilité conservés au TP2 et test local du conteneur. | Les vulnérabilités détectables à l'exécution ne sont pas couvertes. Proposition : ajouter un contrôle DAST après la recette et avant la production. |
| R10 – Traces et preuves conservées 90 jours | Couverture partielle : `retention-days: 90` pour le SBOM. | Étape d'archivage du job `image`. | Configuration YAML et archivage documenté au TP3B ; preuves locales dans `preuve/tp3/`. | La durée de 90 jours n'est pas démontrée pour l'ensemble des journaux et artefacts. Proposition : harmoniser les rétentions du dépôt et de tous les rapports de contrôle. |

### Captures à compléter après le push

Les captures fournies au TP3A et au TP3B sont conservées avec leurs noms d'origine. Pour le TP3C, les emplacements et les commandes à afficher sont indiqués dans [la liste des captures à réaliser](preuve/tp3/TP3C-captures-a-faire.md). Aucune image de synthèse n'est utilisée à la place d'une capture réelle.

## Jour 4 – DAST, non-régression, performance du pipeline
