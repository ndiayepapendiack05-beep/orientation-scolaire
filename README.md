# Système Intelligent d'Orientation Scolaire

Backend Django REST Framework (JWT) + frontend Django templates/Bootstrap,
même stack que le projet Déchets Urbains.

## Fonctionnalités

- Inscription / connexion élève (JWT)
- Profil complet de l'élève (nom, série du bac, lycée, centres d'intérêt...)
- Gestion des notes par matière et trimestre
- Test psychotechnique RIASEC (24 questions, échelle de Likert 1-5)
- Scoring automatique (60% notes pondérées par filière + 40% profil RIASEC)
- Recommandation classée des filières universitaires
- Génération de rapport PDF (reportlab) téléchargeable

## Installation locale

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_orientation   # peuple matières, questions RIASEC, filières
python manage.py createsuperuser
python manage.py runserver
```

Puis ouvrir `http://127.0.0.1:8000/` → redirige vers `/app/login/`.

- Un élève peut créer son propre compte via "S'inscrire" (`/app/inscription/`)
- L'admin (superuser) peut tout gérer/consulter via `/admin/`
- Documentation API : `/swagger/`

## Parcours élève typique

1. S'inscrire / se connecter
2. Compléter son profil (`/app/profil/`) — série du bac obligatoire
3. Ajouter ses notes (`/app/notes/`)
4. Passer le test RIASEC (`/app/test/`)
5. Calculer ses recommandations (`/app/recommandations/`) et télécharger le rapport PDF

## Structure des apps

- `eleves/` — Matiere, Eleve, Note + inscription/profil
- `tests_orientation/` — Question, ReponseEleve, ResultatRiasec (test psychotechnique)
- `filieres/` — Filiere, CritereMatiere, Recommandation (scoring + PDF)
- `frontend/` — interface web (templates Django + Bootstrap + Chart.js)

## Algorithme de scoring (filieres/views.py)

Pour chaque filière :
- **score_notes** : moyenne des notes de l'élève pondérée par les coefficients
  des matières-clés de la filière (`CritereMatiere`), ramenée sur 100.
- **score_riasec** : moyenne des scores RIASEC de l'élève sur les lettres
  dominantes du profil de la filière (`riasec_profil`).
- **score_final** = 0.6 × score_notes + 0.4 × score_riasec

Les filières sont classées par `score_final` décroissant.
