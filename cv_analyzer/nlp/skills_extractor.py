"""
Module d'extraction des compétences depuis le texte des CVs
Utilise une base de connaissances de compétences techniques et soft skills
"""

import re
from typing import List, Dict, Set


class SkillsExtractor:
    """
    Extracteur de compétences techniques et transversales
    Basé sur une taxonomie de compétences prédéfinie et extensible
    """

    def __init__(self):
        self._init_skills_database()

    def _init_skills_database(self):
        """Initialiser la base de données des compétences connues"""

        # Compétences techniques - Programmation
        self.programming_languages = {
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#',
            'php', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'scala',
            'r', 'matlab', 'perl', 'dart', 'lua', 'haskell', 'sql',
            'html', 'css', 'sass', 'less', 'shell', 'bash', 'powershell',
            'vba', 'assembly', 'fortran', 'cobol', 'objective-c'
        }

        # Frameworks et bibliothèques
        self.frameworks = {
            'django', 'flask', 'fastapi', 'spring', 'spring boot',
            'react', 'reactjs', 'angular', 'vue', 'vuejs', 'svelte',
            'node.js', 'nodejs', 'express', 'express.js', 'nestjs',
            'next.js', 'nextjs', 'nuxt', 'nuxtjs', 'gatsby',
            'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'sklearn',
            'pandas', 'numpy', 'scipy', 'matplotlib', 'seaborn',
            'bootstrap', 'tailwind', 'tailwindcss', 'material-ui',
            'jquery', 'laravel', 'symfony', 'codeigniter',
            'rails', 'ruby on rails', '.net', 'asp.net', 'blazor',
            'flutter', 'react native', 'xamarin', 'ionic',
            'hadoop', 'spark', 'kafka', 'elasticsearch',
            'celery', 'redis', 'rabbitmq'
        }

        # Bases de données
        self.databases = {
            'mysql', 'postgresql', 'postgres', 'mongodb', 'sqlite',
            'oracle', 'sql server', 'mariadb', 'cassandra', 'redis',
            'dynamodb', 'firebase', 'couchdb', 'neo4j', 'influxdb',
            'elasticsearch', 'memcached', 'hbase'
        }

        # Outils et plateformes
        self.tools_platforms = {
            'git', 'github', 'gitlab', 'bitbucket', 'svn',
            'docker', 'kubernetes', 'k8s', 'jenkins', 'terraform',
            'ansible', 'puppet', 'chef', 'vagrant',
            'aws', 'azure', 'gcp', 'google cloud', 'heroku', 'digitalocean',
            'linux', 'ubuntu', 'centos', 'windows server',
            'nginx', 'apache', 'iis',
            'jira', 'trello', 'asana', 'confluence', 'notion',
            'figma', 'sketch', 'adobe xd', 'photoshop', 'illustrator',
            'tableau', 'power bi', 'grafana', 'kibana',
            'postman', 'swagger', 'insomnia',
            'vs code', 'intellij', 'eclipse', 'visual studio',
            'ci/cd', 'github actions', 'circleci', 'travis ci'
        }

        # Méthodologies et concepts
        self.methodologies = {
            'agile', 'scrum', 'kanban', 'lean', 'devops', 'devsecops',
            'ci/cd', 'tdd', 'bdd', 'ddd', 'clean code', 'solid',
            'microservices', 'monolithique', 'serverless', 'soa',
            'rest', 'restful', 'graphql', 'grpc', 'soap',
            'mvc', 'mvvm', 'mvp', 'clean architecture',
            'design patterns', 'uml', 'merise',
            'machine learning', 'deep learning', 'nlp',
            'data science', 'big data', 'data mining',
            'intelligence artificielle', 'ia', 'ai',
            'blockchain', 'iot', 'cloud computing',
            'cybersecurite', 'pentesting', 'ethical hacking'
        }

        # Soft skills
        self.soft_skills = {
            'leadership', 'communication', 'travail en equipe',
            'teamwork', 'gestion de projet', 'project management',
            'resolution de problemes', 'problem solving',
            'adaptabilite', 'creativite', 'innovation',
            'organisation', 'rigueur', 'autonomie',
            'esprit d\'analyse', 'esprit critique', 'analytical thinking',
            'negociation', 'presentation', 'redaction',
            'gestion du temps', 'time management',
            'gestion du stress', 'stress management',
            'prise de decision', 'decision making',
            'mentoring', 'coaching', 'formation',
            'relation client', 'customer service',
            'veille technologique', 'curiosite intellectuelle'
        }

        # Combinaison de toutes les compétences techniques
        self.all_technical_skills = (
            self.programming_languages |
            self.frameworks |
            self.databases |
            self.tools_platforms |
            self.methodologies
        )

    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """
        Extraire toutes les compétences identifiées dans le texte du CV
        Retourne un dictionnaire catégorisé
        """
        text_lower = text.lower()

        extracted = {
            'langages_programmation': self._find_skills(text_lower, self.programming_languages),
            'frameworks': self._find_skills(text_lower, self.frameworks),
            'bases_de_donnees': self._find_skills(text_lower, self.databases),
            'outils_plateformes': self._find_skills(text_lower, self.tools_platforms),
            'methodologies': self._find_skills(text_lower, self.methodologies),
            'soft_skills': self._find_skills(text_lower, self.soft_skills)
        }

        return extracted

    def _find_skills(self, text: str, skills_set: Set[str]) -> List[str]:
        """Rechercher les compétences d'un ensemble dans le texte"""
        found = []
        for skill in skills_set:
            # Recherche avec frontières de mots pour les compétences courtes
            if len(skill) <= 3:
                pattern = r'\b' + re.escape(skill) + r'\b'
                if re.search(pattern, text, re.IGNORECASE):
                    found.append(skill)
            else:
                if skill in text:
                    found.append(skill)
        return sorted(found)

    def get_skill_level(self, text: str, skill: str) -> str:
        """
        Tenter de déterminer le niveau de maîtrise d'une compétence
        basé sur le contexte textuel
        """
        text_lower = text.lower()
        skill_lower = skill.lower()

        # Indicateurs de niveau
        expert_indicators = [
            'expert', 'avance', 'maitrise', 'approfondi',
            'senior', '5+ ans', 'specialiste'
        ]
        intermediate_indicators = [
            'intermediaire', 'bonne maitrise', 'confirme',
            '2-5 ans', '3 ans', '4 ans', 'solide'
        ]
        beginner_indicators = [
            'debutant', 'notions', 'initiation', 'basique',
            'en cours', 'junior', '1 an', 'fondamentaux'
        ]

        # Chercher le contexte autour de la compétence
        skill_pos = text_lower.find(skill_lower)
        if skill_pos == -1:
            return 'non_determine'

        # Extraire le contexte (100 caractères avant et après)
        start = max(0, skill_pos - 100)
        end = min(len(text_lower), skill_pos + len(skill_lower) + 100)
        context = text_lower[start:end]

        for indicator in expert_indicators:
            if indicator in context:
                return 'expert'

        for indicator in intermediate_indicators:
            if indicator in context:
                return 'intermediaire'

        for indicator in beginner_indicators:
            if indicator in context:
                return 'debutant'

        return 'non_determine'

    def get_skills_summary(self, text: str) -> Dict:
        """
        Résumé complet des compétences avec niveaux estimés
        """
        skills = self.extract_skills(text)
        summary = {
            'total_competences_techniques': sum(
                len(v) for k, v in skills.items() if k != 'soft_skills'
            ),
            'total_soft_skills': len(skills.get('soft_skills', [])),
            'competences_par_categorie': {
                k: len(v) for k, v in skills.items()
            },
            'detail': skills
        }
        return summary
