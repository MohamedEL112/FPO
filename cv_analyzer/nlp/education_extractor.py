"""
Module d'extraction des informations de formation/éducation
Identifie les diplômes, établissements, années et spécialités
"""

import re
from typing import List, Dict


class EducationExtractor:
    """
    Extracteur de formations et diplômes
    Identifie le niveau d'études, les diplômes et les établissements
    """

    def __init__(self):
        # Niveaux de diplômes avec leurs équivalences
        self.degree_levels = {
            'doctorat': {'niveau': 8, 'aliases': ['phd', 'ph.d', 'docteur', 'these']},
            'master': {'niveau': 7, 'aliases': [
                'master', 'mastere', 'mba', 'msc', 'm.sc', 'dess', 'dea',
                'ingenieur', 'diplome d\'ingenieur', 'cycle ingenieur',
                'magistere', 'master 2', 'm2'
            ]},
            'licence': {'niveau': 6, 'aliases': [
                'licence', 'bachelor', 'bac+3', 'licence professionnelle',
                'master 1', 'm1', 'bsc', 'b.sc'
            ]},
            'bts_dut': {'niveau': 5, 'aliases': [
                'bts', 'dut', 'deug', 'bac+2', 'deust',
                'diplome universitaire', 'du'
            ]},
            'baccalaureat': {'niveau': 4, 'aliases': [
                'baccalaureat', 'bac', 'terminale', 'baccalauréat'
            ]},
            'formation_pro': {'niveau': 3, 'aliases': [
                'cap', 'bep', 'certificat', 'attestation',
                'formation professionnelle', 'qualification'
            ]}
        }

        # Domaines d'études courants
        self.study_fields = {
            'informatique': [
                'informatique', 'computer science', 'genie logiciel',
                'software engineering', 'systemes d\'information',
                'reseaux', 'telecommunications', 'cybersecurite',
                'intelligence artificielle', 'data science',
                'developpement web', 'genie informatique'
            ],
            'gestion': [
                'gestion', 'management', 'administration',
                'commerce', 'marketing', 'finance',
                'comptabilite', 'audit', 'controle de gestion',
                'ressources humaines', 'rh', 'logistique',
                'supply chain', 'business administration'
            ],
            'ingenierie': [
                'ingenierie', 'genie civil', 'genie mecanique',
                'genie electrique', 'electronique', 'automatisme',
                'genie industriel', 'energetique', 'materiaux'
            ],
            'sciences': [
                'mathematiques', 'physique', 'chimie', 'biologie',
                'statistiques', 'sciences appliquees'
            ],
            'droit': [
                'droit', 'juridique', 'sciences politiques'
            ],
            'communication': [
                'communication', 'journalisme', 'medias',
                'relations publiques', 'publicite'
            ]
        }

    def extract_education(self, text: str, section_text: str = None) -> List[Dict]:
        """
        Extraire les formations depuis le texte du CV
        """
        target_text = section_text if section_text else text
        formations = []

        # Diviser en blocs
        blocks = self._split_into_education_blocks(target_text)

        for block in blocks:
            formation = self._parse_education_block(block)
            if formation and (formation.get('diplome') or formation.get('etablissement')):
                formations.append(formation)

        return formations

    def _split_into_education_blocks(self, text: str) -> List[str]:
        """Découper le texte en blocs de formation"""
        lines = text.split('\n')
        blocks = []
        current_block = []

        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                if current_block:
                    blocks.append('\n'.join(current_block))
                    current_block = []
                continue

            # Détecter un nouveau bloc de formation
            if self._is_new_education_entry(line_stripped) and current_block:
                blocks.append('\n'.join(current_block))
                current_block = [line_stripped]
            else:
                current_block.append(line_stripped)

        if current_block:
            blocks.append('\n'.join(current_block))

        return blocks

    def _is_new_education_entry(self, line: str) -> bool:
        """Détecter si une ligne marque le début d'une nouvelle formation"""
        line_lower = line.lower()

        # Vérifier la présence d'une année
        if re.search(r'\b(19|20)\d{2}\b', line):
            # Vérifier aussi la présence d'un indicateur de diplôme
            for level_info in self.degree_levels.values():
                for alias in level_info['aliases']:
                    if alias in line_lower:
                        return True
            return True

        # Vérifier la présence d'un nom de diplôme
        for level_info in self.degree_levels.values():
            for alias in level_info['aliases']:
                if alias in line_lower and len(line) < 100:
                    return True

        return False

    def _parse_education_block(self, block: str) -> Dict:
        """Parser un bloc de texte en une formation structurée"""
        formation = {
            'diplome': '',
            'niveau': 0,
            'etablissement': '',
            'annee': '',
            'specialite': '',
            'domaine': '',
            'texte_brut': block
        }

        lines = block.split('\n')
        block_lower = block.lower()

        # Extraction du niveau et diplôme
        for level_name, level_info in self.degree_levels.items():
            for alias in level_info['aliases']:
                if alias in block_lower:
                    formation['diplome'] = level_name
                    formation['niveau'] = level_info['niveau']
                    # Essayer d'extraire le nom complet du diplôme
                    for line in lines:
                        if alias in line.lower():
                            formation['diplome'] = line.strip()
                            formation['niveau'] = level_info['niveau']
                            break
                    break
            if formation['niveau'] > 0:
                break

        # Extraction de l'année
        years = re.findall(r'\b(19|20)\d{2}\b', block)
        if years:
            formation['annee'] = years[-1] if len(years) == 1 else f"{years[0]}-{years[-1]}"

        # Extraction du domaine d'études
        for domaine, keywords in self.study_fields.items():
            for keyword in keywords:
                if keyword in block_lower:
                    formation['domaine'] = domaine
                    formation['specialite'] = keyword
                    break
            if formation['domaine']:
                break

        return formation

    def get_highest_degree(self, formations: List[Dict]) -> Dict:
        """Identifier le plus haut niveau de diplôme"""
        if not formations:
            return {'diplome': 'non_identifie', 'niveau': 0}

        highest = max(formations, key=lambda x: x.get('niveau', 0))
        return highest

    def get_education_summary(self, formations: List[Dict]) -> Dict:
        """Résumé de la formation du candidat"""
        if not formations:
            return {
                'nombre_formations': 0,
                'plus_haut_niveau': 'non_identifie',
                'domaines': []
            }

        return {
            'nombre_formations': len(formations),
            'plus_haut_niveau': self.get_highest_degree(formations),
            'domaines': list(set(f.get('domaine', '') for f in formations if f.get('domaine'))),
            'formations': formations
        }
