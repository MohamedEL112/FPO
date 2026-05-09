"""
Module de prétraitement du texte des CVs
Nettoyage, normalisation et tokenisation du texte brut
"""

import re
import unicodedata
from typing import List


class TextPreprocessor:
    """Prétraitement du texte extrait des CVs pour l'analyse NLP"""

    def __init__(self):
        # Patterns de nettoyage
        self.email_pattern = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
        self.phone_pattern = re.compile(
            r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{2,4}[-.\s]?\d{2,4}[-.\s]?\d{0,4}'
        )
        self.url_pattern = re.compile(
            r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+[/\w\-.?&=%]*'
        )
        self.date_pattern = re.compile(
            r'\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}[-/]\d{1,2}[-/]\d{1,2}|'
            r'(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)'
            r'\s+\d{4})\b',
            re.IGNORECASE
        )

    def clean_text(self, text: str) -> str:
        """
        Nettoyage complet du texte brut
        - Suppression des caractères spéciaux inutiles
        - Normalisation des espaces
        - Conservation de la structure (sauts de ligne significatifs)
        """
        if not text:
            return ""

        # Normaliser les caractères Unicode
        text = unicodedata.normalize('NFKD', text)
        text = text.encode('ascii', 'ignore').decode('ascii')

        # Remplacer les tabulations par des espaces
        text = text.replace('\t', ' ')

        # Supprimer les caractères de contrôle sauf les sauts de ligne
        text = re.sub(r'[^\S\n]+', ' ', text)

        # Supprimer les lignes vides multiples
        text = re.sub(r'\n{3,}', '\n\n', text)

        # Supprimer les espaces en début/fin de chaque ligne
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)

        return text.strip()

    def normalize_text(self, text: str) -> str:
        """
        Normalisation du texte pour l'analyse NLP
        - Mise en minuscules
        - Suppression de la ponctuation excessive
        """
        text = text.lower()
        # Garder les lettres, chiffres, espaces et ponctuation basique
        text = re.sub(r'[^\w\s\-.,;:/()\']', ' ', text)
        # Normaliser les espaces multiples
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def extract_contact_info(self, text: str) -> dict:
        """
        Extraire les informations de contact du CV
        - Email
        - Téléphone
        - URLs (LinkedIn, GitHub, etc.)
        """
        contact = {
            'emails': [],
            'telephones': [],
            'urls': [],
            'linkedin': '',
            'github': ''
        }

        # Extraction des emails
        emails = self.email_pattern.findall(text)
        contact['emails'] = list(set(emails))

        # Extraction des numéros de téléphone
        phones = self.phone_pattern.findall(text)
        contact['telephones'] = [p.strip() for p in phones if len(p.strip()) >= 8]

        # Extraction des URLs
        urls = self.url_pattern.findall(text)
        for url in urls:
            if 'linkedin' in url.lower():
                contact['linkedin'] = url
            elif 'github' in url.lower():
                contact['github'] = url
            else:
                contact['urls'].append(url)

        return contact

    def extract_dates(self, text: str) -> List[str]:
        """Extraire toutes les dates trouvées dans le texte"""
        return self.date_pattern.findall(text)

    def segment_sections(self, text: str) -> dict:
        """
        Segmenter le CV en sections principales basées sur les mots-clés courants
        Retourne un dictionnaire avec les sections identifiées
        """
        # Mots-clés de sections courants en français et anglais
        section_keywords = {
            'formation': [
                'formation', 'education', 'etudes', 'diplomes', 'cursus',
                'parcours academique', 'qualifications'
            ],
            'experience': [
                'experience', 'experiences professionnelles', 'parcours professionnel',
                'emplois', 'postes occupes', 'work experience', 'career'
            ],
            'competences': [
                'competences', 'skills', 'aptitudes', 'savoir-faire',
                'competences techniques', 'technical skills', 'hard skills'
            ],
            'langues': [
                'langues', 'languages', 'competences linguistiques'
            ],
            'certifications': [
                'certifications', 'certificats', 'attestations',
                'formations complementaires'
            ],
            'projets': [
                'projets', 'projects', 'realisations', 'portfolio'
            ],
            'interets': [
                'interets', 'loisirs', 'hobbies', 'centres d\'interet',
                'activites extra-professionnelles'
            ],
            'profil': [
                'profil', 'resume', 'objectif', 'a propos', 'summary',
                'presentation', 'about me'
            ]
        }

        text_lower = self.normalize_text(text)
        lines = text.split('\n')
        sections = {}
        current_section = 'en_tete'
        current_content = []

        for line in lines:
            line_lower = self.normalize_text(line)
            section_found = False

            for section_name, keywords in section_keywords.items():
                for keyword in keywords:
                    if keyword in line_lower and len(line_lower) < 60:
                        # Sauvegarder la section précédente
                        if current_content:
                            sections[current_section] = '\n'.join(current_content).strip()
                        current_section = section_name
                        current_content = []
                        section_found = True
                        break
                if section_found:
                    break

            if not section_found:
                current_content.append(line)

        # Sauvegarder la dernière section
        if current_content:
            sections[current_section] = '\n'.join(current_content).strip()

        return sections

    def tokenize(self, text: str) -> List[str]:
        """Tokenisation simple du texte en mots"""
        # Supprimer la ponctuation
        text = re.sub(r'[^\w\s]', ' ', text)
        # Séparer en tokens
        tokens = text.lower().split()
        # Filtrer les tokens trop courts
        return [t for t in tokens if len(t) > 1]
