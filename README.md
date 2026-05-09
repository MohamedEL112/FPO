# Système Intelligent d'Analyse de CV basé sur le NLP

## Application au Département des Ressources Humaines

Système intelligent d'analyse automatique de CVs utilisant le Traitement du Langage Naturel (NLP) pour une évaluation optimisée des candidatures au sein du département des Ressources Humaines.

---

## Table des matières

- [Description](#description)
- [Architecture](#architecture)
- [Fonctionnalités](#fonctionnalités)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [API REST](#api-rest)
- [Structure du Projet](#structure-du-projet)

---

## Description

Ce projet propose un outil d'aide à la décision pour les professionnels RH. Il automatise l'analyse des CVs en extrayant les informations clés (compétences, expériences, formations) grâce au NLP, puis évalue la compatibilité des candidats avec les profils de poste définis.

### Objectifs

- **Automatiser** l'extraction d'informations depuis les CVs (PDF, DOCX, TXT)
- **Analyser** le contenu via des techniques NLP (tokenisation, extraction d'entités, segmentation)
- **Évaluer** les candidatures avec un système de scoring multicritère pondéré
- **Classer** les candidats par pertinence pour un poste donné
- **Visualiser** les résultats via un dashboard web intuitif

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Interface Web (Flask)                      │
│                    Dashboard RH                               │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  Extraction  │  │   Analyse    │  │    Scoring &     │  │
│  │  de Texte    │──│     NLP      │──│    Matching      │  │
│  │  (PDF/DOCX)  │  │              │  │                  │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│              Base de Connaissances                            │
│         (Compétences, Profils de Poste)                      │
└─────────────────────────────────────────────────────────────┘
```

---

## Fonctionnalités

### 1. Extraction de texte
- Support multi-format : PDF, DOCX, TXT
- Double moteur PDF (PyPDF2 + pdfplumber) avec fallback automatique
- Extraction structurée (sections, tableaux)

### 2. Analyse NLP
- **Prétraitement** : nettoyage, normalisation, tokenisation
- **Segmentation** : identification automatique des sections du CV
- **Extraction de compétences** : base de 200+ compétences techniques et soft skills
- **Analyse d'expérience** : détection des postes, durées, entreprises
- **Extraction de formation** : diplômes, niveaux, établissements, domaines

### 3. Scoring Multicritère
- Pondération configurable par critère
- Critères : compétences techniques, expérience, formation, soft skills, langues
- Score de compatibilité en pourcentage
- Recommandation automatique (5 niveaux)

### 4. Dashboard RH
- Vue d'ensemble des analyses
- Upload et analyse en un clic
- Classement des candidats
- Gestion des profils de poste
- API REST pour intégration

---

## Installation

### Prérequis

- Python 3.9+
- pip

### Étapes

```bash
# 1. Cloner le dépôt
git clone https://github.com/MohamedEL112/FPO.git
cd FPO

# 2. Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou : venv\Scripts\activate  # Windows

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer l'application
python run.py
```

L'application sera accessible sur : `http://localhost:5000`

---

## Utilisation

### Via l'interface web

1. Accéder au dashboard : `http://localhost:5000`
2. Cliquer sur "Analyser un CV"
3. Télécharger un fichier CV (PDF, DOCX ou TXT)
4. Sélectionner un profil de poste (optionnel)
5. Consulter les résultats d'analyse et le score

### Via l'API REST

```bash
# Analyse simple
curl -X POST -F "cv_file=@mon_cv.pdf" http://localhost:5000/api/analyze

# Analyse avec matching
curl -X POST -F "cv_file=@mon_cv.pdf" \
     -F "job_profile=developpeur_python" \
     http://localhost:5000/api/analyze
```

---

## API REST

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/api/analyze` | POST | Analyser un CV avec scoring optionnel |

### Paramètres

| Paramètre | Type | Description |
|-----------|------|-------------|
| `cv_file` | File | Fichier CV (PDF, DOCX, TXT) |
| `job_profile` | String | Clé du profil de poste (optionnel) |

### Réponse

```json
{
  "statut": "succes",
  "profil": {
    "nom_candidat": "...",
    "competences": {...},
    "experiences": [...],
    "formations": [...],
    "statistiques": {...}
  },
  "score": {
    "score_global": 0.72,
    "score_pourcentage": 72.0,
    "recommandation": {...},
    "details": {...}
  }
}
```

---

## Structure du Projet

```
FPO/
├── cv_analyzer/
│   ├── __init__.py
│   ├── extractors/            # Extraction de texte
│   │   ├── __init__.py
│   │   ├── pdf_extractor.py   # Extraction PDF
│   │   ├── docx_extractor.py  # Extraction DOCX
│   │   └── text_extractor.py  # Interface unifiée
│   ├── nlp/                   # Analyse NLP
│   │   ├── __init__.py
│   │   ├── preprocessor.py    # Prétraitement du texte
│   │   ├── skills_extractor.py    # Extraction compétences
│   │   ├── education_extractor.py # Extraction formations
│   │   ├── experience_extractor.py # Extraction expériences
│   │   └── cv_analyzer_nlp.py     # Orchestrateur NLP
│   ├── scoring/               # Scoring et matching
│   │   ├── __init__.py
│   │   ├── job_profile.py     # Profils de poste
│   │   └── scorer.py          # Calcul des scores
│   ├── models/                # Modèles de données
│   ├── utils/                 # Utilitaires
│   └── web/                   # Interface web
│       ├── __init__.py
│       ├── app.py             # Application Flask
│       └── templates/         # Templates HTML
│           ├── base.html
│           ├── index.html
│           ├── upload.html
│           ├── result.html
│           ├── ranking.html
│           └── job_profiles.html
├── data/
│   └── job_profiles/          # Profils de poste JSON
├── uploads/                   # CVs uploadés
├── config.py                  # Configuration
├── requirements.txt           # Dépendances Python
├── run.py                     # Point d'entrée
├── .gitignore
└── README.md
```

---

## Technologies Utilisées

| Composant | Technologie |
|-----------|-------------|
| Backend | Python 3.9+, Flask |
| NLP | spaCy, NLTK, Regex |
| Extraction PDF | PyPDF2, pdfplumber |
| Extraction DOCX | python-docx |
| Frontend | Bootstrap 5, Font Awesome |
| Serveur | Gunicorn (production) |

---

## Auteur

**Département des Ressources Humaines - FPO**

Projet de fin d'études : Conception d'un système intelligent d'analyse de CV basé sur le traitement du langage naturel (NLP) pour une évaluation optimisée des candidatures.

---

## Licence

Ce projet est développé dans un cadre académique.
