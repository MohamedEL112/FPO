"""
Module de définition des profils de poste
Permet de créer et gérer les exigences pour chaque poste à pourvoir
"""

from typing import List, Dict, Optional
import json
import os


class JobProfile:
    """
    Représentation d'un profil de poste avec ses exigences
    Utilisé comme référence pour le matching avec les CVs
    """

    def __init__(self, titre: str, description: str = ""):
        self.titre = titre
        self.description = description
        self.competences_requises: List[Dict] = []
        self.competences_souhaitees: List[Dict] = []
        self.experience_min_annees: int = 0
        self.niveau_etude_min: int = 0
        self.domaines_etude: List[str] = []
        self.soft_skills: List[str] = []
        self.langues: List[Dict] = []
        self.poids_criteres: Dict[str, float] = {
            'competences_techniques': 0.35,
            'experience': 0.25,
            'formation': 0.20,
            'soft_skills': 0.10,
            'langues': 0.10
        }

    def ajouter_competence_requise(self, competence: str, importance: str = "haute"):
        """Ajouter une compétence technique obligatoire"""
        self.competences_requises.append({
            'nom': competence.lower(),
            'importance': importance  # haute, moyenne, basse
        })

    def ajouter_competence_souhaitee(self, competence: str):
        """Ajouter une compétence technique souhaitée (non obligatoire)"""
        self.competences_souhaitees.append({
            'nom': competence.lower(),
            'importance': 'bonus'
        })

    def definir_experience(self, annees_min: int):
        """Définir l'expérience minimale requise en années"""
        self.experience_min_annees = annees_min

    def definir_formation(self, niveau_min: int, domaines: List[str] = None):
        """
        Définir les exigences de formation
        Niveaux: 4=Bac, 5=BTS/DUT, 6=Licence, 7=Master/Ingénieur, 8=Doctorat
        """
        self.niveau_etude_min = niveau_min
        if domaines:
            self.domaines_etude = [d.lower() for d in domaines]

    def definir_soft_skills(self, skills: List[str]):
        """Définir les soft skills recherchées"""
        self.soft_skills = [s.lower() for s in skills]

    def definir_langues(self, langues: List[Dict]):
        """Définir les langues requises (ex: [{'langue': 'anglais', 'niveau': 'courant'}])"""
        self.langues = langues

    def ajuster_poids(self, poids: Dict[str, float]):
        """
        Ajuster les poids des critères de scoring
        La somme doit être égale à 1.0
        """
        total = sum(poids.values())
        if abs(total - 1.0) > 0.01:
            # Normaliser les poids
            poids = {k: v / total for k, v in poids.items()}
        self.poids_criteres.update(poids)

    def to_dict(self) -> Dict:
        """Convertir le profil en dictionnaire"""
        return {
            'titre': self.titre,
            'description': self.description,
            'competences_requises': self.competences_requises,
            'competences_souhaitees': self.competences_souhaitees,
            'experience_min_annees': self.experience_min_annees,
            'niveau_etude_min': self.niveau_etude_min,
            'domaines_etude': self.domaines_etude,
            'soft_skills': self.soft_skills,
            'langues': self.langues,
            'poids_criteres': self.poids_criteres
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'JobProfile':
        """Créer un profil depuis un dictionnaire"""
        profile = cls(data['titre'], data.get('description', ''))
        profile.competences_requises = data.get('competences_requises', [])
        profile.competences_souhaitees = data.get('competences_souhaitees', [])
        profile.experience_min_annees = data.get('experience_min_annees', 0)
        profile.niveau_etude_min = data.get('niveau_etude_min', 0)
        profile.domaines_etude = data.get('domaines_etude', [])
        profile.soft_skills = data.get('soft_skills', [])
        profile.langues = data.get('langues', [])
        if 'poids_criteres' in data:
            profile.poids_criteres = data['poids_criteres']
        return profile

    def save(self, directory: str):
        """Sauvegarder le profil en JSON"""
        os.makedirs(directory, exist_ok=True)
        filename = self.titre.replace(' ', '_').lower() + '.json'
        filepath = os.path.join(directory, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
        return filepath

    @classmethod
    def load(cls, filepath: str) -> 'JobProfile':
        """Charger un profil depuis un fichier JSON"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls.from_dict(data)


# Profils de poste prédéfinis pour démonstration
PROFILS_EXEMPLE = {
    'developpeur_python': {
        'titre': 'Développeur Python Senior',
        'description': 'Développeur Python senior pour projets web et data',
        'competences_requises': [
            {'nom': 'python', 'importance': 'haute'},
            {'nom': 'django', 'importance': 'haute'},
            {'nom': 'postgresql', 'importance': 'moyenne'},
            {'nom': 'git', 'importance': 'moyenne'},
            {'nom': 'docker', 'importance': 'moyenne'},
            {'nom': 'rest', 'importance': 'haute'}
        ],
        'competences_souhaitees': [
            {'nom': 'fastapi', 'importance': 'bonus'},
            {'nom': 'kubernetes', 'importance': 'bonus'},
            {'nom': 'aws', 'importance': 'bonus'}
        ],
        'experience_min_annees': 3,
        'niveau_etude_min': 7,
        'domaines_etude': ['informatique'],
        'soft_skills': ['travail en equipe', 'autonomie', 'communication'],
        'langues': [{'langue': 'francais', 'niveau': 'natif'}, {'langue': 'anglais', 'niveau': 'courant'}],
        'poids_criteres': {
            'competences_techniques': 0.40,
            'experience': 0.25,
            'formation': 0.15,
            'soft_skills': 0.10,
            'langues': 0.10
        }
    },
    'data_scientist': {
        'titre': 'Data Scientist',
        'description': 'Data Scientist pour projets IA et Machine Learning',
        'competences_requises': [
            {'nom': 'python', 'importance': 'haute'},
            {'nom': 'machine learning', 'importance': 'haute'},
            {'nom': 'pandas', 'importance': 'haute'},
            {'nom': 'scikit-learn', 'importance': 'haute'},
            {'nom': 'sql', 'importance': 'moyenne'}
        ],
        'competences_souhaitees': [
            {'nom': 'tensorflow', 'importance': 'bonus'},
            {'nom': 'pytorch', 'importance': 'bonus'},
            {'nom': 'deep learning', 'importance': 'bonus'},
            {'nom': 'spark', 'importance': 'bonus'}
        ],
        'experience_min_annees': 2,
        'niveau_etude_min': 7,
        'domaines_etude': ['informatique', 'sciences', 'statistiques'],
        'soft_skills': ['esprit d\'analyse', 'communication', 'curiosite intellectuelle'],
        'langues': [{'langue': 'anglais', 'niveau': 'courant'}],
        'poids_criteres': {
            'competences_techniques': 0.40,
            'experience': 0.20,
            'formation': 0.25,
            'soft_skills': 0.10,
            'langues': 0.05
        }
    }
}
