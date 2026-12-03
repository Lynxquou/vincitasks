# VinciTasks · Rapport de TP CI/CD

**Mastère DevOps · Sup de Vinci · 2026–2027**  
[Dépôt VinciTasks](https://github.com/Lynxquou/vincitasks) · [Détail des manipulations et des preuves](README.md)

## Jour 1 – Contrôle des changements et intégration continue

### TP 1A · Qui peut faire entrer un changement dans `main` ?

La branche `main` sert de référence pour livrer VinciTasks. Les contributions passent par une branche de travail puis une pull request (PR). Le fichier `.github/CODEOWNERS` désigne `@Lynxquou` et `@Flae-Flo` pour le dépôt et attribue la relecture des workflows à `@Lynxquou`. Le modèle de PR demande à l’auteur de préciser le besoin, le changement, les tests et l’impact sur la sécurité. Le relecteur sait ainsi quel comportement vérifier avant d’approuver.

| Règle de protection | Risque couvert |
|---|---|
| Interdire la suppression de `main` | Préserver la branche sur laquelle reposent les intégrations et les livraisons. |
| Interdire le push forcé | Empêcher qu’une réécriture de l’historique écarte des commits déjà intégrés. |
| Exiger une PR et une relecture | Soumettre le changement à un second regard avant son intégration. |
| Exiger les contrôles CI et une branche à jour | Tester le changement avec le dernier état de `main` et bloquer la fusion en cas d’échec. |

Le premier essai consistait à pousser directement un commit sur `main`. GitHub a rejeté le push pour violation des règles du dépôt. La capture montre le refus côté serveur.

![Refus du push direct sur main](<preuve/tp1/Capture d'écran 2026-11-30 121651.png>)

La PR sur le champ `priorite` illustre le chemin autorisé. L’API accepte `basse`, `normale` et `haute`. Le cas par défaut compte pour les clients existants, qui doivent pouvoir continuer à créer une tâche en envoyant seulement son titre.

| Cas testé lors de la création | Résultat attendu |
|---|---|
| Priorité omise | HTTP 201 et valeur `normale` dans la réponse. |
| Priorité explicite `haute` | HTTP 201 et valeur `haute` conservée. |
| Priorité inconnue `critique` | HTTP 400, demande refusée. |

![Tests de validation du champ priorite](<preuve/tp1/image(20261202-090137).png>)

La fusion est restée en attente jusqu’à l’approbation du binôme.

![Pull Request approuvée par le binôme](preuve/tp1/image-1.png)

### TP 1B · Délai de détection d’une régression

Sur un push vers `main` ou une PR qui la cible, le premier workflow récupère le code, prépare Python, installe les dépendances, lance Ruff puis pytest. Le premier job réussi a pris **13 s**, dont **7 s pour installer les dépendances**. Même avec une CI verte, la revue restait obligatoire.

Pour tester le chemin d’échec, l’attente du test de `/health` a été changée de `ok` à `ko`. L’API a continué à répondre `ok`. Pytest a identifié l’assertion en cause, avec **1 échec, 8 réussites et un code de sortie 1**. Le délai relevé entre le push et la découverte de l’échec est d’environ **2 minutes**. À ce stade, l’auteur peut encore rattacher l’erreur au changement qu’il vient de pousser, avant que le binôme ne fusionne la PR.

![Échec volontaire du test health dans Pytest](<preuve/tp1/Capture d'écran 2026-11-30 140728.png>)

### TP 1C · Contrôles obligatoires, compatibilité Python et cache

Le job `lint` vérifie le code avec Ruff. Le job `test` attend sa réussite grâce à `needs: lint`, puis exécute la suite sous Python 3.11 et 3.12. Avec `fail-fast: false`, chaque version peut aller au bout de ses tests même si l’autre échoue. Les jobs disposent de la lecture du dépôt. Pour chaque version, le workflow tente d’archiver le rapport JUnit XML même en cas d’échec, ce qui permet de retrouver le détail du test concerné.

| Exécution observée | Durée de `pip install` |
|---|---:|
| Premier pipeline | 7 s |
| Job Python 3.11 avec téléchargements | 4 s |
| Job Python 3.12 avec réutilisation du cache | 4 s |

La configuration du cache s’appuie sur `requirements-dev.txt`. La réutilisation des fichiers est visible sous Python 3.12. Les deux jobs de la matrice affichent toutefois la même durée d’installation à la seconde près.

![Réutilisation du cache pip sur Python 3.12](<preuve/tp1/Capture d'écran 2026-11-30 150439.png>)

La PR ci-dessous vérifie l’effet des contrôles obligatoires en pratique. Ruff réussit, les deux jobs pytest échouent et la fusion reste bloquée. GitHub demande également la revue et la mise à jour de la branche. Le badge du README rend l’état de la CI visible depuis l’accueil du dépôt. Lors de nouveaux pushs sur une même référence, `cancel-in-progress` permet d’arrêter le contrôle d’une révision déjà remplacée.

![Fusion bloquée par les contrôles CI obligatoires](<preuve/tp1/Capture d'écran 2026-11-30 154638.png>)

## Jour 2 – Construire, livrer et restaurer une version de VinciTasks

### TP 2A · Vérifier l’image avant de la publier

Le Dockerfile sépare la construction de l’exécution. La première étape installe les dépendances dans `/install`. La seconde récupère ces dépendances avec `COPY --from=build`, ajoute le code et lance Gunicorn sur le port 8000 sous l’UID 10001. Les dépendances sont installées avant la copie des sources pour qu’une modification de l’application puisse réutiliser cette couche. Le fichier `.dockerignore` écarte notamment le dépôt Git, l’environnement Python local, les tests et les bases locales du contexte de construction.

Le premier essai vérifie trois propriétés de l’image construite : le service répond, il annonce la version passée au build et il s’exécute sous le compte prévu. Sur le conteneur local, `/health` renvoie `{"status":"ok","version":"0.0.1-local"}` et `docker exec vt id` affiche l’UID et le GID 10001.

![Démarrage local et vérification de la version et de l'utilisateur](<preuve/tp2/Capture d'écran 2026-12-01 114944.png>)

| Base de construction | Base d’exécution | Espace disque | Taille du contenu |
|---|---|---:|---:|
| Slim | Slim | 290 MB | 72,3 MB |
| Classique | Slim | 290 MB | 72,3 MB |
| Classique | Classique | 1,72 GB | 441 MB |

Les deux premières constructions aboutissent à la même taille finale : les outils présents uniquement dans la première étape ne sont pas embarqués. En gardant la construction classique et en changeant seulement la base d’exécution, l’espace disque passe de 1,72 GB à 290 MB, soit environ **83 % de réduction**.

![Comparaison des tailles des trois images Docker](preuve/tp2/image-4.png)

### Publication dans GHCR et identification d’une livraison

Sur un push dans `main` ou la création d’un tag Git de version, le job `image` utilise Buildx, le cache GitHub Actions et le `GITHUB_TOKEN` pour publier dans `ghcr.io/lynxquou/vincitasks`. Il dispose de `contents: read` pour lire le dépôt et de `packages: write` pour écrire dans le registre. La première version, issue du tag Git `v1.0.0`, apparaît avec les tags Docker `1.0.0`, `latest` et `sha-a91459d`.

Un **tag** est un nom que le registre peut faire pointer vers une autre image. Le **digest** identifie le contenu exact et permet de promouvoir en production l’image déjà testée en recette. Pour la version `1.0.0`, le registre affiche le digest suivant.

```text
sha256:350fdd14ea2ee4d7601ffad3060f58d690841d0de4ba61fb9d1a757a1cff9ee5
```

![Première version 1.0.0 publiée avec son digest](preuve/tp2/image-5.png)

### TP 2B · Du test en recette à l’approbation de production

Les déploiements du TP démarrent un conteneur sur un runner temporaire GitHub Actions. Les deux environnements acceptent `main` et les tags `v*`. La recette est automatique. En production, les deux membres du binôme figurent parmi les relecteurs habilités et une approbation est requise. Le contournement par les administrateurs est désactivé dans la configuration capturée.

| Étape | Condition et vérification |
|---|---|
| `image` | Construit une fois, publie, puis transmet la version et la référence par digest. |
| `deploy-recette` | Récupère l’image avec `packages: read`, démarre le conteneur et vérifie que `/health` répond avec la version attendue. |
| `deploy-production` | Attend la réussite de la recette et l’approbation humaine, reprend le même digest et écrit la version, le commit, l’image et l’auteur dans le résumé. |

Sur l’exécution capturée, la construction a pris **57 s** et la recette **24 s**. La production est ensuite restée en attente d’approbation.

![Pipeline CD en attente d'approbation de la production](preuve/tp2/image-6.png)

Le test de fumée a révélé une difficulté de démarrage : curl a reçu l’erreur `56 – Connection reset by peer`. L’ajout de `--retry-all-errors` a permis de retenter la connexion. La tentative suivante a obtenu le statut `ok` et la version `sha-034b484`.

![Smoke test réussi après une nouvelle tentative de connexion](<preuve/tp2/Capture d'écran 2026-12-01 160925.png>)

Pour la livraison `1.1.0`, l’étape de résumé en production a enregistré le digest `sha256:43fd8791031167fb88d31481727638f6a0f03868c6d72f11bd0565dbe6d0d583`. Cette référence permet de retrouver précisément l’image déployée.

![Exécution réussie de la génération du résumé de production](<preuve/tp2/image(20261202-085049).png>)

### TP 2C · Versionner la release et exercer le retour arrière

Le passage demandé de `1.0.0` à `1.1.0` illustre un incrément **mineur**. Le champ priorité enrichit l’API tout en conservant le comportement des clients qui transmettent seulement un titre. Le job `release` s’exécute après la production sur un tag Git commençant par `v`. Il utilise `contents: write` pour créer la release associée au tag et générer les notes. Pendant l’exercice, le motif d’environnement `V*` a dû être corrigé en `v*` pour autoriser le tag `v1.1.0`. La capture du registre montre l’image Docker publiée sous `1.1.0`, `latest` et `sha-7934288`.

![Version Docker 1.1.0 disponible dans GHCR](<preuve/tp2/Capture d'écran 2026-12-02 090223.png>)

L’exercice d’incident consistait à revenir de `1.1.0` à `1.0.0`. Le workflow manuel demande la version à restaurer, passe par l’environnement production et réutilise l’image déjà publiée. Un premier essai avec `v1.0.0` a échoué au téléchargement : le préfixe `v` appartient au tag Git. Avec le tag Docker `1.0.0`, le binôme a approuvé la demande, le conteneur a démarré et le test de fumée a réussi.

![Échec explicite du rollback pour le tag Docker inexistant v1.0.0](<preuve/tp2/Capture d'écran 2026-12-02 090340.png>)

![Rollback réussi vers la version 1.0.0](preuve/tp2/image-8.png)

| Repère | Mesure relevée |
|---|---|
| Décision de restauration | 16 h 50 |
| Approbation du binôme | 16 h 51 |
| Réussite du test de fumée | Vers 16 h 51 |
| Heure affichée dans le résumé | 16 h 51 min 28 s (CET) |
| Durées affichées ou relevées | Workflow complet : 2 min 24 s · Job de restauration : 13 s · Test de fumée : 2 s |

Les repères manuels situent le délai entre la décision et le retour du service à **environ une minute**. Ils ont été relevés à la minute, tandis que GitHub chronomètre le workflow complet. Deux pistes répondent à des causes de délai différentes : notifier immédiatement le relecteur pour raccourcir l’attente d’approbation et, sur un serveur permanent, garder les dernières images stables en cache pour raccourcir le téléchargement.

## Jour 3 – Sécurité du pipeline et remédiation

### A · Empêcher l’introduction de secrets

Gitleaks a identifié deux valeurs de stockage dans la configuration initiale. Lors du scan CI, un ancien commit contenant une valeur a suffi à faire échouer le contrôle. Le hook local a également refusé un commit contenant le faux jeton du TP. L’empreinte historique figure dans `.gitleaksignore`. Pour un identifiant réel, la procédure prévoit sa révocation, l’alerte au RSSI, l’examen des usages et la rotation. Le TP démontre la détection et le blocage du commit. La révocation effective sous 24 h reste à documenter.

![Commit refusé par le hook Gitleaks](<preuve/tp3/Capture d'écran 2026-12-02 135426.png>)

Les affectations sensibles ont été retirées de la configuration et le secret `SECRET_KEY` a été créé dans l’environnement GitHub de production. Sa transmission jusqu’à l’application reste à vérifier. Les workflows partent de permissions vides, accordent à chaque job les droits nécessaires et désactivent la persistance des identifiants de checkout. Dependabot suit chaque semaine les dépendances pip, les actions GitHub et les images Docker.

### B · Résultats avant correction

| Contrôle | Résultat et conséquence |
|---|---|
| Gitleaks | Aucune détection non ignorée sur les 4 commits de la PR et sur les 51 commits du scan complet. |
| Semgrep | 16 détections sur 25 fichiers. Le rapport SARIF a été publié. Le workflow autorise la poursuite après l’analyse. |
| Bandit | Trois alertes moyennes sur la recherche SQL, le chargement YAML et l’adresse d’écoute du serveur. Le contrôle a échoué. |
| pip-audit | 25 signalements répartis entre Flask, Werkzeug, Jinja2 et Requests. Le contrôle a échoué. |
| Trivy | Deux signalements HIGH pour la même CVE sur deux paquets Debian de l’image. Le contrôle a échoué. |

La PR affichait trois contrôles en échec, cinq réussis, une revue CODEOWNERS attendue et une branche à actualiser. La configuration des contrôles requis inclut les trois contrôles CI et les cinq jobs Security.

![État de la Pull Request avec trois contrôles de sécurité en échec](<preuve/tp3/Capture d'écran 2026-12-02 155254.png>)

### C · Corrections et tests de non-régression

Sur le code initial, **9 des 10 nouveaux cas de sécurité échouaient**. La recherche utilise désormais un paramètre SQLite, ce qui conserve la recherche de titres avec une apostrophe. L’import emploie `yaml.safe_load` et valide la liste de titres avant toute écriture. Les documents invalides sont refusés avec HTTP 400 et une liste valide est toujours importée avec HTTP 201. Le serveur de développement écoute sur l’adresse de boucle locale avec le débogage désactivé.

Après correction, **les 19 tests passent** : les 9 tests existants et les 10 nouveaux cas. Bandit ne relève aucune alerte au seuil moyen et Ruff valide le code.

![Tests avant et après correction, Bandit et audit des dépendances](<preuve/tp3/Capture d'écran 2026-12-03 090239.png>)

Les 16 détections Semgrep initiales concernaient le code applicatif (3), les références d’actions GitHub modifiables (10) et la configuration de Dependabot (3). Les actions ont été épinglées par SHA complet. Un délai de sept jours a été configuré pour les mises à jour de versions suivies par Dependabot. Sur l’exécution finale, Semgrep a appliqué **187 règles à 28 fichiers, sans détection**. Les cinq jobs Security ont réussi.

![Semgrep sans détection et cinq jobs Security réussis](<preuve/tp3/Capture d'écran 2026-12-03 090613.png>)

### Dépendances, image Docker et inventaire logiciel

| Dépendance | Avant | Après |
|---|---|---|
| Flask | 3.0.3 | 3.1.3 |
| Werkzeug | 3.0.3 | 3.1.9 |
| Jinja2 | 3.1.4 | 3.1.6 |
| Gunicorn | 22.0.0 | 27.0.1 |
| PyYAML | 6.0.2 | 6.0.4 |
| Requests | 2.31.0 | 2.34.2 |

Après mise à jour, pip-audit ne signale aucune vulnérabilité connue parmi les 14 dépendances Python analysées. Dans l’image Slim, la mise à jour ciblée de `libzstd1` corrige la CVE repérée par Trivy. Sur l’image finale, Trivy ne relève aucune vulnérabilité HIGH ou CRITICAL disposant d’un correctif. Le test local confirme que le service répond sur `/health` avec un processus exécuté sous l’UID 10001.

![Scan Trivy de l'image Docker réussi après correction](<preuve/tp3/Capture d'écran 2026-12-03 090812.png>)

Le SBOM CycloneDX produit localement recense 103 composants. Dans GitHub Actions, le résumé présente l’artefact `sbom-vincitasks` de 12,7 Ko et le résultat Gitleaks « No leaks detected ». La conservation du SBOM est configurée pour 90 jours.

![Résumé Gitleaks et artefacts conservés, dont le SBOM VinciTasks](<preuve/tp3/Capture d'écran 2026-12-03 090949.png>)

### Exceptions et conformité à la PSSI

Le fichier `.trivyignore` contient uniquement un modèle commenté. Une dérogation doit identifier la vulnérabilité, justifier son acceptation et préciser le validateur, la date et l’échéance sous 30 jours. Aucune exclusion n’était active lors du scan final.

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

## Jour 4 – DAST, non-régression et performance du pipeline

À compléter lors du TP 4.
