"""
Module d'extraction de l'expérience professionnelle depuis les CVs
Analyse les postes, durées, entreprises et responsabilités
"""

import re
from typing import List, Dict, Optional
from datetime import datetime


class ExperienceExtractor:
    """
    Extracteur d'expérience professionnelle
    Identifie les postes, entreprises, durées et responsabilités
    """

    def __init__(self):
        # Patterns pour les dates
        self.month_names_fr = {
            'janvier': 1, 'fevrier': 2, 'mars': 3, 'avril': 4,
            'mai': 5, 'juin': 6, 'juillet': 7, 'aout': 8,
            'septembre': 9, 'octobre': 10, 'novembre': 11, 'decembre': 12,
            'jan': 1, 'fev': 2, 'mar': 3, 'avr': 4,
            'jui': 6, 'juil': 7, 'aou': 8, 'sep': 9,
            'oct': 10, 'nov': 11, 'dec': 12
        }

        self.month_names_en = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12,
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4,
            'jun': 6, 'jul': 7, 'aug': 8, 'sep': 9,
            'oct': 10, 'nov': 11, 'dec': 12
        }

        # Titres de postes courants
        self.job_title_indicators = [
            'ingenieur', 'developpeur', 'developer', 'analyste', 'consultant',
            'chef de projet', 'project manager', 'directeur', 'responsable',
            'technicien', 'administrateur', 'architecte', 'designer',
            'data scientist', 'data analyst', 'data engineer',
            'devops', 'sysadmin', 'product owner', 'scrum master',
            'manager', 'lead', 'senior', 'junior', 'stagiaire', 'intern',
            'coordinateur', 'superviseur', 'charge de', 'assistant',
            'commercial', 'comptable', 'auditeur', 'controleur',
            'fullstack', 'frontend', 'backend', 'full stack',
            'cto', 'ceo', 'coo', 'cfo', 'dsi', 'dg'
        ]

    def extract_experiences(self, text: str, section_text: str = None) -> List[Dict]:
        """
        Extraire les expériences professionnelles depuis le texte
        Utilise la section expérience si disponible, sinon le texte complet
        """
        target_text = section_text if section_text else text
        experiences = []

        # Séparer les blocs d'expérience
        blocks = self._split_into_experience_blocks(target_text)

        for block in blocks:
            experience = self._parse_experience_block(block)
            if experience and (experience.get('poste') or experience.get('entreprise')):
                experiences.append(experience)

        return experiences

    def _split_into_experience_blocks(self, text: str) -> List[str]:
        """Découper le texte en blocs correspondant à chaque expérience"""
        lines = text.split('\n')
        blocks = []
        current_block = []

        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                if current_block:
                    # Vérifier si c'est un séparateur de blocs
                    if len(current_block) > 1:
                        blocks.append('\n'.join(current_block))
                        current_block = []
                continue

            # Détecter le début d'un nouveau bloc (date ou titre de poste)
            if self._is_new_experience_start(line_stripped) and current_block:
                blocks.append('\n'.join(current_block))
                current_block = [line_stripped]
            else:
                current_block.append(line_stripped)

        if current_block:
            blocks.append('\n'.join(current_block))

        return blocks

    def _is_new_experience_start(self, line: str) -> bool:
        """Détecter si une ligne marque le début d'une nouvelle expérience"""
        line_lower = line.lower()

        # Vérifier la présence d'une période/date
        date_patterns = [
            r'\d{4}\s*[-–]\s*(?:\d{4}|present|actuel|aujourd)',
            r'(?:depuis|from)\s+\d{4}',
            r'(?:janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre)\s+\d{4}',
        ]

        for pattern in date_patterns:
            if re.search(pattern, line_lower):
                return True

        # Vérifier la présence d'un titre de poste
        for indicator in self.job_title_indicators:
            if indicator in line_lower and len(line) < 80:
                return True

        return False

    def _parse_experience_block(self, block: str) -> Dict:
        """Parser un bloc de texte en une expérience structurée"""
        experience = {
            'poste': '',
            'entreprise': '',
            'periode': '',
            'date_debut': '',
            'date_fin': '',
            'duree_mois': 0,
            'responsabilites': [],
            'texte_brut': block
        }

        lines = block.split('\n')

        for i, line in enumerate(lines):
            line_lower = line.lower().strip()

            # Extraction de la période
            if not experience['periode']:
                periode = self._extract_period(line)
                if periode:
                    experience['periode'] = periode['texte']
                    experience['date_debut'] = periode.get('debut', '')
                    experience['date_fin'] = periode.get('fin', '')
                    experience['duree_mois'] = periode.get('duree_mois', 0)

            # Extraction du poste
            if not experience['poste'] and i < 3:
                poste = self._extract_job_title(line)
                if poste:
                    experience['poste'] = poste

            # Extraction des responsabilités (lignes avec tirets/puces)
            if line.strip().startswith(('-', '*', '•', '>', '–')):
                resp = line.strip().lstrip('-*•>– ').strip()
                if resp and len(resp) > 10:
                    experience['responsabilites'].append(resp)

        return experience

    def _extract_period(self, text: str) -> Optional[Dict]:
        """Extraire la période d'une expérience"""
        text_lower = text.lower()

        # Pattern: YYYY - YYYY ou YYYY - présent
        pattern = r'(\d{4})\s*[-–]\s*(\d{4}|present|actuel|aujourd\'?hui|en cours)'
        match = re.search(pattern, text_lower)

        if match:
            debut = match.group(1)
            fin = match.group(2)

            duree = 0
            if fin.isdigit():
                duree = (int(fin) - int(debut)) * 12
            else:
                duree = (datetime.now().year - int(debut)) * 12

            return {
                'texte': match.group(0),
                'debut': debut,
                'fin': fin if fin.isdigit() else 'present',
                'duree_mois': max(0, duree)
            }

        # Pattern: Mois YYYY - Mois YYYY
        all_months = {**self.month_names_fr, **self.month_names_en}
        month_pattern = '|'.join(all_months.keys())
        pattern2 = rf'({month_pattern})\s*(\d{{4}})\s*[-–]\s*(?:({month_pattern})\s*(\d{{4}})|present|actuel)'
        match2 = re.search(pattern2, text_lower)

        if match2:
            return {
                'texte': match2.group(0),
                'debut': f"{match2.group(1)} {match2.group(2)}",
                'fin': f"{match2.group(3)} {match2.group(4)}" if match2.group(3) else 'present',
                'duree_mois': 0
            }

        return None

    def _extract_job_title(self, text: str) -> str:
        """Extraire le titre du poste d'une ligne"""
        text_lower = text.lower().strip()

        for indicator in self.job_title_indicators:
            if indicator in text_lower:
                # Nettoyer et retourner la ligne comme titre
                # Supprimer les dates si présentes
                clean = re.sub(r'\d{4}\s*[-–]\s*(?:\d{4}|present|actuel)', '', text)
                clean = clean.strip(' -–|:')
                if len(clean) > 5 and len(clean) < 100:
                    return clean.strip()

        return ''

    def calculate_total_experience(self, experiences: List[Dict]) -> Dict:
        """
        Calculer l'expérience totale en années
        """
        total_months = sum(exp.get('duree_mois', 0) for exp in experiences)
        years = total_months // 12
        months = total_months % 12

        return {
            'total_mois': total_months,
            'total_annees': years,
            'mois_restants': months,
            'texte': f"{years} an(s) et {months} mois",
            'nombre_postes': len(experiences)
        }
