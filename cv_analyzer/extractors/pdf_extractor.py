"""
Module d'extraction de texte depuis les fichiers PDF
Utilise PyPDF2 et pdfplumber pour une extraction robuste
"""

import os
from typing import Optional
import PyPDF2
import pdfplumber


class PDFExtractor:
    """Extracteur de texte depuis les fichiers PDF"""

    def __init__(self):
        self.supported_extensions = ['.pdf']

    def extract_with_pypdf2(self, file_path: str) -> str:
        """
        Extraction de texte avec PyPDF2
        Méthode primaire - rapide mais moins précise pour les mises en page complexes
        """
        text = ""
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            raise Exception(f"Erreur PyPDF2 lors de l'extraction: {str(e)}")
        return text.strip()

    def extract_with_pdfplumber(self, file_path: str) -> str:
        """
        Extraction de texte avec pdfplumber
        Méthode secondaire - meilleure gestion des tableaux et mises en page
        """
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            raise Exception(f"Erreur pdfplumber lors de l'extraction: {str(e)}")
        return text.strip()

    def extract(self, file_path: str) -> str:
        """
        Extraction principale avec fallback automatique
        Essaie PyPDF2 d'abord, puis pdfplumber si le résultat est insuffisant
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Fichier non trouvé: {file_path}")

        extension = os.path.splitext(file_path)[1].lower()
        if extension not in self.supported_extensions:
            raise ValueError(f"Format non supporté: {extension}. Formats acceptés: {self.supported_extensions}")

        # Tentative avec PyPDF2
        text = self.extract_with_pypdf2(file_path)

        # Si le texte est trop court ou vide, essayer pdfplumber
        if len(text.strip()) < 50:
            text_plumber = self.extract_with_pdfplumber(file_path)
            if len(text_plumber) > len(text):
                text = text_plumber

        return text

    def get_metadata(self, file_path: str) -> dict:
        """Extraire les métadonnées du fichier PDF"""
        metadata = {}
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                info = reader.metadata
                if info:
                    metadata = {
                        'titre': info.get('/Title', ''),
                        'auteur': info.get('/Author', ''),
                        'sujet': info.get('/Subject', ''),
                        'createur': info.get('/Creator', ''),
                        'nombre_pages': len(reader.pages)
                    }
                else:
                    metadata = {'nombre_pages': len(reader.pages)}
        except Exception as e:
            metadata = {'erreur': str(e)}
        return metadata
