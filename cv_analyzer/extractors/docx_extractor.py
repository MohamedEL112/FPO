"""
Module d'extraction de texte depuis les fichiers DOCX
Utilise python-docx pour extraire le contenu structuré
"""

import os
from typing import Optional, List, Dict
from docx import Document


class DOCXExtractor:
    """Extracteur de texte depuis les fichiers DOCX"""

    def __init__(self):
        self.supported_extensions = ['.docx', '.doc']

    def extract(self, file_path: str) -> str:
        """
        Extraire le texte complet d'un fichier DOCX
        Inclut les paragraphes et les tableaux
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Fichier non trouvé: {file_path}")

        extension = os.path.splitext(file_path)[1].lower()
        if extension not in self.supported_extensions:
            raise ValueError(f"Format non supporté: {extension}. Formats acceptés: {self.supported_extensions}")

        try:
            doc = Document(file_path)
            text_parts = []

            # Extraction des paragraphes
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text.strip())

            # Extraction du texte des tableaux
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        text_parts.append(" | ".join(row_text))

            return "\n".join(text_parts)

        except Exception as e:
            raise Exception(f"Erreur lors de l'extraction DOCX: {str(e)}")

    def extract_structured(self, file_path: str) -> Dict[str, any]:
        """
        Extraction structurée avec métadonnées de formatage
        Retourne les sections avec leurs styles (titres, sous-titres, etc.)
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Fichier non trouvé: {file_path}")

        try:
            doc = Document(file_path)
            sections = []
            current_section = {"titre": "", "contenu": []}

            for paragraph in doc.paragraphs:
                if not paragraph.text.strip():
                    continue

                style_name = paragraph.style.name.lower() if paragraph.style else ""

                # Détecter les titres/sections
                if 'heading' in style_name or 'titre' in style_name:
                    if current_section["contenu"]:
                        sections.append(current_section)
                    current_section = {
                        "titre": paragraph.text.strip(),
                        "niveau": self._get_heading_level(style_name),
                        "contenu": []
                    }
                else:
                    current_section["contenu"].append(paragraph.text.strip())

            # Ajouter la dernière section
            if current_section["contenu"] or current_section["titre"]:
                sections.append(current_section)

            return {
                "sections": sections,
                "nombre_sections": len(sections),
                "texte_complet": self.extract(file_path)
            }

        except Exception as e:
            raise Exception(f"Erreur lors de l'extraction structurée: {str(e)}")

    def _get_heading_level(self, style_name: str) -> int:
        """Déterminer le niveau de titre à partir du nom du style"""
        for i in range(1, 7):
            if str(i) in style_name:
                return i
        return 1

    def get_metadata(self, file_path: str) -> dict:
        """Extraire les métadonnées du document DOCX"""
        try:
            doc = Document(file_path)
            props = doc.core_properties
            return {
                'titre': props.title or '',
                'auteur': props.author or '',
                'sujet': props.subject or '',
                'date_creation': str(props.created) if props.created else '',
                'date_modification': str(props.modified) if props.modified else '',
                'nombre_paragraphes': len(doc.paragraphs),
                'nombre_tableaux': len(doc.tables)
            }
        except Exception as e:
            return {'erreur': str(e)}
