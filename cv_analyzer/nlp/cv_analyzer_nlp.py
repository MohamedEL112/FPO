"""
Module principal d'analyse NLP des CVs
Orchestre tous les sous-modules NLP pour une analyse complète
"""

from typing import Dict, List, Optional
from .preprocessor import TextPreprocessor
from .skills_extractor import SkillsExtractor
from .education_extractor import EducationExtractor
from .experience_extractor import ExperienceExtractor


class CVAnalyzerNLP:
    """
    Analyseur NLP principal pour les CVs
    Orchestre l'extraction des compétences, expériences et formations
    """

    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.skills_extractor = SkillsExtractor()
        self.education_extractor = EducationExtractor()
        self.experience_extractor = ExperienceExtractor()

    def analyze(self, raw_text: str) -> Dict:
        """
        Analyse complète d'un CV
        Retourne un profil structuré du candidat
        """
        if not raw_text or not raw_text.strip():
            return {'erreur': 'Texte vide fourni'}

        # Étape 1: Prétraitement et segmentation
        clean_text = self.preprocessor.clean_text(raw_text)
        sections = self.preprocessor.segment_sections(clean_text)

        # Étape 2: Extraction des informations de contact
        contact = self.preprocessor.extract_contact_info(raw_text)

        # Étape 3: Extraction des compétences
        skills_text = sections.get('competences', clean_text)
        competences = self.skills_extractor.extract_skills(clean_text)
        skills_summary = self.skills_extractor.get_skills_summary(clean_text)

        # Étape 4: Extraction de l'expérience
        exp_text = sections.get('experience', '')
        experiences = self.experience_extractor.extract_experiences(
            clean_text, exp_text
        )
        experience_totale = self.experience_extractor.calculate_total_experience(
            experiences
        )

        # Étape 5: Extraction de la formation
        edu_text = sections.get('formation', '')
        formations = self.education_extractor.extract_education(
            clean_text, edu_text
        )
        education_summary = self.education_extractor.get_education_summary(formations)

        # Étape 6: Extraction du nom (depuis l'en-tête)
        nom_candidat = self._extract_candidate_name(sections.get('en_tete', ''))

        # Compilation du profil complet
        profil = {
            'nom_candidat': nom_candidat,
            'contact': contact,
            'competences': competences,
            'resume_competences': skills_summary,
            'experiences': experiences,
            'experience_totale': experience_totale,
            'formations': formations,
            'resume_formation': education_summary,
            'sections_identifiees': list(sections.keys()),
            'texte_nettoye': clean_text,
            'statistiques': {
                'longueur_texte': len(clean_text),
                'nombre_mots': len(clean_text.split()),
                'nombre_sections': len(sections),
                'nombre_competences_techniques': skills_summary['total_competences_techniques'],
                'nombre_soft_skills': skills_summary['total_soft_skills'],
                'nombre_experiences': len(experiences),
                'nombre_formations': len(formations)
            }
        }

        return profil

    def _extract_candidate_name(self, header_text: str) -> str:
        """
        Extraire le nom du candidat depuis l'en-tête du CV
        Heuristique: première ligne non vide significative
        """
        if not header_text:
            return "Non identifie"

        lines = header_text.strip().split('\n')
        for line in lines[:3]:  # Chercher dans les 3 premières lignes
            line = line.strip()
            # Filtrer les lignes qui sont probablement des noms
            if line and len(line) > 3 and len(line) < 50:
                # Exclure les lignes avec des chiffres (téléphones, dates)
                if not any(char.isdigit() for char in line):
                    # Exclure les emails et URLs
                    if '@' not in line and 'http' not in line and '/' not in line:
                        return line

        return "Non identifie"

    def analyze_for_matching(self, raw_text: str) -> Dict:
        """
        Analyse orientée matching - extraction des éléments clés
        pour la comparaison avec un profil de poste
        """
        profil = self.analyze(raw_text)

        # Simplifier pour le matching
        matching_profile = {
            'competences_techniques': [],
            'soft_skills': profil['competences'].get('soft_skills', []),
            'annees_experience': profil['experience_totale'].get('total_annees', 0),
            'niveau_etude': profil['resume_formation'].get('plus_haut_niveau', {}),
            'domaines_etude': profil['resume_formation'].get('domaines', []),
            'postes_occupes': [
                exp.get('poste', '') for exp in profil['experiences']
                if exp.get('poste')
            ]
        }

        # Aplatir toutes les compétences techniques
        for category, skills in profil['competences'].items():
            if category != 'soft_skills':
                matching_profile['competences_techniques'].extend(skills)

        return matching_profile

    def quick_summary(self, raw_text: str) -> str:
        """
        Générer un résumé rapide et lisible du CV
        """
        profil = self.analyze(raw_text)

        summary_parts = [
            f"Candidat: {profil['nom_candidat']}",
            f"Experience: {profil['experience_totale'].get('texte', 'Non determine')}",
            f"Formation: {profil['resume_formation'].get('nombre_formations', 0)} formation(s)",
            f"Competences techniques: {profil['resume_competences']['total_competences_techniques']}",
            f"Soft skills: {profil['resume_competences']['total_soft_skills']}"
        ]

        return " | ".join(summary_parts)
