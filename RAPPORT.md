# VinciTasks · Rapport de TP CI/CD

**Mastère DevOps · Sup de Vinci · 2026–2027**  
[Dépôt VinciTasks](https://github.com/Lynxquou/vincitasks) · [Détail des manipulations et des preuves](README.md)

## Jour 1 – Contrôle des changements et intégration continue

### Protéger la branche principale

Toute modification de `main` passe par une pull request. CODEOWNERS désigne les relecteurs et le modèle de PR demande à l’auteur d’expliquer le changement, les tests et l’impact sur la sécurité. La protection de branche a refusé un push direct. La PR sur le champ priorité a ensuite pu être fusionnée après approbation du binôme.

![Refus du push direct sur main](<preuve/tp1/Capture d'écran 2026-11-30 121651.png>)

### Détecter une régression avant fusion

Le premier job CI a pris 13 s, dont 7 s pour installer les dépendances. En faisant attendre au test de santé la valeur `ko` alors que l’API renvoyait `ok`, on a obtenu un échec et huit réussites. La séparation du lint et des tests a ensuite permis d’exiger trois résultats sur la PR : Ruff, pytest sous Python 3.11 et pytest sous Python 3.12. Un échec de la matrice bloque la fusion même quand Ruff réussit.

![Fusion bloquée par les contrôles CI obligatoires](<preuve/tp1/Capture d'écran 2026-11-30 154638.png>)

Le cache pip vise à éviter de télécharger plusieurs fois les mêmes paquets. L’installation a pris 4 s sur le job 3.11 avec téléchargements et 4 s sur le job 3.12 utilisant le cache. Ces deux mesures donnent le même temps d’installation. Le workflow utilise aussi `concurrency` pour annuler les exécutions devenues obsolètes.

## Jour 2 – Construction, livraison et retour arrière

La construction Docker en plusieurs étapes permet de choisir une image finale plus légère. À étape finale Slim identique, changer l’image de construction a donné la même taille finale.

| Image | Étape build | Image finale | Espace disque | Taille du contenu |
|---|---|---|---:|---:|
| `vincitasks:local` | Slim | Slim | 290 MB | 72,3 MB |
| `vincitasksbuildfat:local` | Classique | Slim | 290 MB | 72,3 MB |
| `vincitasksfat:local` | Classique | Classique | 1,72 GB | 441 MB |

La chaîne CD publie l’image dans GHCR et transmet son digest au job de recette. Le conteneur doit répondre sur `/health` avant le passage en production, soumis à approbation. Lors de l’exercice, le job image a duré 57 s et celui de recette 24 s. Le premier appel de santé a rencontré une réinitialisation de connexion. L’ajout de `--retry-all-errors` a permis à curl de réessayer pendant le démarrage du service.

![Smoke test réussi après une nouvelle tentative de connexion](<preuve/tp2/Capture d'écran 2026-12-01 160925.png>)

La version `1.1.0` a été publiée sur GHCR. Pour l’exercice de restauration, le workflow manuel a redéployé l’image existante `1.0.0` puis vérifié sa disponibilité. Le tag Docker attendu était `1.0.0`, et la demande avec `v1.0.0` a échoué. GitHub Actions affiche **2 min 24 s pour le workflow de restauration**, dont **13 s pour le job**. Le relevé manuel situe la décision vers 16 h 50 et le retour du service vers 16 h 51.

![Rollback réussi vers la version 1.0.0](preuve/tp2/image-8.png)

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
