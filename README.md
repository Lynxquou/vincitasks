![CI](https://github.com/Lynxquou/vincitasks/actions/workflows/ci.yml/badge.svg)

# VinciTasks

API de gestion de tâches utilisée comme fil rouge du module **CI/CD – M1** (Mastère DevOps, Sup de Vinci 2026-2027).

## Lancer en local

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest                           # tests
ruff check .                     # analyse de style
python wsgi.py                   # API sur http://localhost:8000
```

## Points d'entrée

| Méthode | Route | Rôle |
|---|---|---|
| GET | /health | État et version de l'application |
| GET | /tasks | Liste des tâches |
| POST | /tasks | Crée une tâche `{"title": "..."}` |
| GET | /tasks/<id> | Détail d'une tâche |
| POST | /tasks/<id>/done | Marque une tâche comme terminée |
| GET | /tasks/search?q= | Recherche par titre |
| POST | /tasks/import | Import YAML d'une liste de titres |

## TP

### TP 1A · Dépôt et règles de contribution

#### Étape 1 · Créer le dépôt

![alt text](<Capture d'écran 2026-11-30 120530.png>)

#### Étape 2 · CODEOWNERS et modèle de Pull Request

///

#### Étape 3 · Protéger la branche main
#### Étape 4 · Prouver que le contrôle fonctionne

![alt text](<Capture d'écran 2026-11-30 121651.png>)

#### Étape 5 · Une vraie Pull Request

![alt text](image.png)
![alt text](image-1.png)

### TP 1B · Premier pipeline d'intégration continue

#### Étape 7 · Écrire le workflow
#### Étape 8 · Observer l'exécution
![alt text](<Capture d'écran 2026-11-30 140250.png>)

La durée de pip install est de 7 secondes
![alt text](<Capture d'écran 2026-11-30 140305.png>)

#### Étape 9 · Casser volontairement un test
![alt text](<Capture d'écran 2026-11-30 140728.png>)

### TP 1C · Industrialiser le pipeline

#### Étape 10 · Deux jobs et une matrice
#### Étape 11 · Mettre en cache les dépendances

Le temps de chargement ne varie pas entre le cache et le téléchargement, car les ressources sont trop légères pour que la différence soit perceptible.

![alt text](<Capture d'écran 2026-11-30 150425.png>)
![alt text](<Capture d'écran 2026-11-30 150439.png>)

#### Étape 12 · Rendre le pipeline obligatoire

![alt text](<Capture d'écran 2026-11-30 154638.png>)

#### Étape 13 · Badge et annulation des exécutions obsolètes

![alt text](image-2.png)
