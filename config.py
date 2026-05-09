"""
Configuration de l'application CV Analyzer
Paramètres pour les différents environnements (dev, prod)
"""

import os


class Config:
    """Configuration de base"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'cv-analyzer-rh-secret-key-2024')
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}

    # NLP Configuration
    SPACY_MODEL = 'fr_core_news_md'
    MIN_TEXT_LENGTH = 50  # Longueur minimale de texte pour une analyse valide

    # Scoring Configuration
    DEFAULT_WEIGHTS = {
        'competences_techniques': 0.35,
        'experience': 0.25,
        'formation': 0.20,
        'soft_skills': 0.10,
        'langues': 0.10
    }

    # Seuils de recommandation
    THRESHOLD_HIGHLY_RECOMMENDED = 0.80
    THRESHOLD_RECOMMENDED = 0.65
    THRESHOLD_CONSIDER = 0.50
    THRESHOLD_RESERVED = 0.35


class DevelopmentConfig(Config):
    """Configuration de développement"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Configuration de production"""
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY', 'production-secret-key-change-me')


class TestingConfig(Config):
    """Configuration de test"""
    DEBUG = True
    TESTING = True
    UPLOAD_FOLDER = '/tmp/cv_analyzer_test_uploads'


# Sélection de la configuration selon l'environnement
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}

def get_config():
    env = os.environ.get('FLASK_ENV', 'development')
    return config_map.get(env, DevelopmentConfig)
