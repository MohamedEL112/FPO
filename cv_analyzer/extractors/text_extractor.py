"""
Module principal d'extraction - Interface unifiée pour tous les formats
Gère automatiquement le routage vers le bon extracteur selon le type de fichier
"""

import os
from typing import Optional, Dict

from .pdf_extractor import PDFExtractor
from .docx_extractor import DOCXExtractor


class TextExtractor:
    """
    Interface unifiée pour l'extraction de texte depuis différents formats de CV
    Supporte: PDF, DOCX, TXT
    """

    def __init__(self):
        self.pdf_extractor = PDFExtractor()
        self.docx_extractor = DOCXExtractor()
        self.supported_formats = ['.pdf', '.docx', '.doc', '.txt']

    def extract(self, file_path: str) -> str:
        """
        Extraire le texte d'un CV quel que soit son format
        Détecte automatiquement le format et utilise l'extracteur approprié
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Fichier non trouvé: {file_path}")

        extension = os.path.splitext(file_path)[1].lower()

        if extension not in self.supported_formats:
            raise ValueError(
                f"Format '{extension}' non supporté. "
                f"Formats acceptés: {', '.join(self.supported_formats)}"
            )

        if extension == '.pdf':
            return self.pdf_extractor.extract(file_path)
        elif extension in ['.docx', '.doc']:
            return self.docx_extractor.extract(file_path)
        elif extension == '.txt':
            return self._extract_txt(file_path)
        else:
            raise ValueError(f"Aucun extracteur disponible pour: {extension}")

    def _extract_txt(self, file_path: str) -> str:
        """Extraction simple depuis un fichier texte"""
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read().strip()
            except UnicodeDecodeError:
                continue
        raise Exception(f"Impossible de lire le fichier avec les encodages: {encodings}")

    def get_metadata(self, file_path: str) -> Dict:
        """Obtenir les métadonnées du fichier CV"""
        extension = os.path.splitext(file_path)[1].lower()

        base_metadata = {
            'nom_fichier': os.path.basename(file_path),
            'taille_octets': os.path.getsize(file_path),
            'format': extension,
            'chemin': file_path
        }

        if extension == '.pdf':
            base_metadata.update(self.pdf_extractor.get_metadata(file_path))
        elif extension in ['.docx', '.doc']:
            base_metadata.update(self.docx_extractor.get_metadata(file_path))

        return base_metadata

    def is_supported(self, file_path: str) -> bool:
        """Vérifier si le format du fichier est supporté"""
        extension = os.path.splitext(file_path)[1].lower()
        return extension in self.supported_formats

    def extract_batch(self, file_paths: list) -> Dict[str, Dict]:
        """
        Extraction en lot depuis plusieurs fichiers CV
        Retourne un dictionnaire avec le résultat pour chaque fichier
        """
        results = {}
        for file_path in file_paths:
            try:
                text = self.extract(file_path)
                metadata = self.get_metadata(file_path)
                results[file_path] = {
                    'statut': 'succes',
                    'texte': text,
                    'metadata': metadata,
                    'longueur_texte': len(text)
                }
            except Exception as e:
                results[file_path] = {
                    'statut': 'erreur',
                    'message': str(e),
                    'texte': '',
                    'metadata': {}
                }
        return results
