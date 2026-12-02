# TP3C – Captures réelles à réaliser

Placer les captures dans `preuve/tp3/` en conservant leurs noms d'origine. Le README et le rapport contiennent déjà les liens vers les résultats complets ; aucune image de synthèse n'est utilisée à la place d'une capture réelle.

| Capture | Où la réaliser / quoi afficher | Emplacement dans le README et le rapport |
|---|---|---|
| Tests avant correction | Dans le terminal, afficher `cat preuve/tp3/tp3c-tests-avant.txt`. Montrer l'échec de la recherche injectée ou du YAML et le résumé `9 failed, 1 passed`. Ce fichier conserve la première exécution réelle. | Étape 9, juste après la méthode « test avant correction, puis correction ». |
| Tests après correction | À la racine du dépôt, exécuter `python -m pytest -q` et montrer le résumé des 19 tests réussis. Une capture complémentaire peut montrer `bandit -r app wsgi.py --severity-level medium` et `pip-audit -r requirements.txt`. | Étapes 9 et 10, après les tableaux de correction et de dépendances. |
| Workflow de sécurité et CI réussis | Après le push, ouvrir la nouvelle exécution GitHub Actions et montrer les cinq jobs Security au vert, puis les tests CI. Ne pas utiliser une ancienne exécution. | Fin de l'étape 10 / bilan des vérifications. |
| Semgrep après correction | Ouvrir le job SAST (Semgrep), développer « Analyse Semgrep » et montrer le bilan `0 findings`. Le job vert seul ne prouve pas l'absence de détection. | Paragraphe « Semgrep et durcissement complémentaire ». |
| Image Docker et SBOM | Développer « Analyse de l'image Docker » pour montrer l'absence de HIGH/CRITICAL aux seuils configurés, puis la génération et l'archivage du SBOM. La rubrique Artifacts peut faire l'objet d'une capture séparée. | Étape 10, après la correction de libzstd1 et la description du SBOM. |

Les fichiers `.trivyignore` et la matrice R1 à R10 sont déjà des livrables consultables ; une capture supplémentaire de leur contenu est facultative.

Les contrôles ont déjà été exécutés localement. Les captures GitHub doivent être prises après la publication de la branche et le passage réel des workflows. Ne pas recréer artificiellement un échec en modifiant le code corrigé.
