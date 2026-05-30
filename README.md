# Gestion des groupes de projet

Application web permettant aux étudiants de saisir leurs groupes de projet.

## Stack

- **Backend** : FastAPI + SQLite
- **Templates** : Jinja2
- **CSS** : Tailwind CSS (CDN)

## Prérequis

- Python 3.10+

## Installation

```bash
# Créer et activer un environnement virtuel
python -m venv venv
source venv/bin/activate      # Linux / macOS
venv\Scripts\activate         # Windows

# Installer les dépendances
pip install -r requirements.txt

# Copier le fichier d'environnement
cp .env.template .env
```

## Démarrage

```bash
uvicorn app:app --reload
```

L'application est accessible sur [http://127.0.0.1:8000](http://127.0.0.1:8000).

## Pages

| URL | Description |
|-----|-------------|
| `/` | Formulaire de saisie du groupe (étudiants) |
| `/admin` | Vue de tous les groupes enregistrés (professeur) |

## Règles métier

- Chaque groupe contient **2 à 4 membres**.
- Chaque membre requiert un prénom et un nom.
- Le nom du projet est obligatoire.

## Structure du projet

```
.
├── app.py              # Routes FastAPI
├── database.py         # Initialisation et accès SQLite
├── requirements.txt
├── .env.template
├── groupes.db          # Créé automatiquement au premier démarrage
├── templates/
│   ├── base.html
│   ├── index.html      # Formulaire étudiant
│   └── admin.html      # Vue admin
└── static/             # Fichiers statiques (images, etc.)
```
