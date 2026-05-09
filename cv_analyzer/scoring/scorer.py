"""
Module de scoring et matching candidat/poste
Calcule un score de compatibilité entre un profil candidat et un profil de poste
"""

from typing import Dict, List, Tuple
from .job_profile import JobProfile


class CVScorer:
    """
    Système de scoring multicritère pour l'évaluation des candidatures
    Calcule un score global pondéré basé sur plusieurs dimensions
    """

    def __init__(self):
        pass

    def calculate_score(self, candidate_profile: Dict, job_profile: JobProfile) -> Dict:
        """
        Calculer le score global de matching entre un candidat et un poste
        
        Args:
            candidate_profile: Profil extrait du CV par le module NLP
            job_profile: Profil de poste avec les exigences
            
        Returns:
            Dictionnaire avec le score global et les scores détaillés
        """
        job_data = job_profile.to_dict() if isinstance(job_profile, JobProfile) else job_profile
        poids = job_data.get('poids_criteres', {
            'competences_techniques': 0.35,
            'experience': 0.25,
            'formation': 0.20,
            'soft_skills': 0.10,
            'langues': 0.10
        })

        # Calcul des scores par dimension
        score_competences = self._score_competences(candidate_profile, job_data)
        score_experience = self._score_experience(candidate_profile, job_data)
        score_formation = self._score_formation(candidate_profile, job_data)
        score_soft_skills = self._score_soft_skills(candidate_profile, job_data)
        score_langues = self._score_langues(candidate_profile, job_data)

        # Score global pondéré
        score_global = (
            score_competences['score'] * poids.get('competences_techniques', 0.35) +
            score_experience['score'] * poids.get('experience', 0.25) +
            score_formation['score'] * poids.get('formation', 0.20) +
            score_soft_skills['score'] * poids.get('soft_skills', 0.10) +
            score_langues['score'] * poids.get('langues', 0.10)
        )

        # Déterminer le niveau de recommandation
        recommandation = self._get_recommendation(score_global, score_competences)

        return {
            'score_global': round(score_global, 2),
            'score_pourcentage': round(score_global * 100, 1),
            'recommandation': recommandation,
            'details': {
                'competences_techniques': score_competences,
                'experience': score_experience,
                'formation': score_formation,
                'soft_skills': score_soft_skills,
                'langues': score_langues
            },
            'poids_utilises': poids
        }

    def _score_competences(self, candidate: Dict, job: Dict) -> Dict:
        """
        Scorer les compétences techniques
        Vérifie la présence des compétences requises et souhaitées
        """
        # Récupérer toutes les compétences du candidat
        candidate_skills = set()
        competences = candidate.get('competences', {})
        for category, skills in competences.items():
            if isinstance(skills, list):
                candidate_skills.update(s.lower() for s in skills)

        # Compétences requises
        required = job.get('competences_requises', [])
        matched_required = []
        missing_required = []

        for comp in required:
            comp_name = comp['nom'].lower()
            if comp_name in candidate_skills:
                matched_required.append(comp)
            else:
                missing_required.append(comp)

        # Compétences souhaitées
        desired = job.get('competences_souhaitees', [])
        matched_desired = []

        for comp in desired:
            comp_name = comp['nom'].lower()
            if comp_name in candidate_skills:
                matched_desired.append(comp)

        # Calcul du score
        if not required:
            score = 0.5  # Score neutre si pas d'exigences
        else:
            # Score pondéré par importance
            total_weight = 0
            achieved_weight = 0
            importance_weights = {'haute': 3, 'moyenne': 2, 'basse': 1}

            for comp in required:
                w = importance_weights.get(comp.get('importance', 'moyenne'), 2)
                total_weight += w
                if comp in matched_required:
                    achieved_weight += w

            score = achieved_weight / total_weight if total_weight > 0 else 0

            # Bonus pour compétences souhaitées (max 15%)
            if desired:
                bonus = (len(matched_desired) / len(desired)) * 0.15
                score = min(1.0, score + bonus)

        return {
            'score': round(score, 3),
            'competences_trouvees': [c['nom'] for c in matched_required],
            'competences_manquantes': [c['nom'] for c in missing_required],
            'bonus_souhaitees': [c['nom'] for c in matched_desired],
            'taux_couverture': f"{len(matched_required)}/{len(required)}"
        }

    def _score_experience(self, candidate: Dict, job: Dict) -> Dict:
        """
        Scorer l'expérience professionnelle
        Compare les années d'expérience avec le minimum requis
        """
        exp_totale = candidate.get('experience_totale', {})
        annees_candidat = exp_totale.get('total_annees', 0)
        annees_requises = job.get('experience_min_annees', 0)

        if annees_requises == 0:
            score = 0.7  # Score neutre si pas d'exigence
        elif annees_candidat >= annees_requises:
            # Score complet + bonus si surqualifié (plafonné)
            surplus = annees_candidat - annees_requises
            score = min(1.0, 0.8 + (surplus * 0.05))
        else:
            # Score proportionnel
            score = (annees_candidat / annees_requises) * 0.8

        return {
            'score': round(score, 3),
            'annees_candidat': annees_candidat,
            'annees_requises': annees_requises,
            'nombre_postes': exp_totale.get('nombre_postes', 0),
            'ecart': annees_candidat - annees_requises
        }

    def _score_formation(self, candidate: Dict, job: Dict) -> Dict:
        """
        Scorer la formation/éducation
        Vérifie le niveau et le domaine d'études
        """
        resume_formation = candidate.get('resume_formation', {})
        plus_haut_niveau = resume_formation.get('plus_haut_niveau', {})
        niveau_candidat = plus_haut_niveau.get('niveau', 0) if isinstance(plus_haut_niveau, dict) else 0
        niveau_requis = job.get('niveau_etude_min', 0)
        domaines_candidat = set(resume_formation.get('domaines', []))
        domaines_requis = set(job.get('domaines_etude', []))

        # Score du niveau
        if niveau_requis == 0:
            score_niveau = 0.7
        elif niveau_candidat >= niveau_requis:
            score_niveau = 1.0
        elif niveau_candidat > 0:
            score_niveau = (niveau_candidat / niveau_requis) * 0.8
        else:
            score_niveau = 0.3

        # Score du domaine
        if not domaines_requis:
            score_domaine = 0.7
        elif domaines_candidat & domaines_requis:
            score_domaine = 1.0
        else:
            score_domaine = 0.4

        # Score combiné (70% niveau, 30% domaine)
        score = score_niveau * 0.7 + score_domaine * 0.3

        return {
            'score': round(score, 3),
            'niveau_candidat': niveau_candidat,
            'niveau_requis': niveau_requis,
            'domaines_candidat': list(domaines_candidat),
            'domaines_requis': list(domaines_requis),
            'domaine_correspondant': bool(domaines_candidat & domaines_requis)
        }

    def _score_soft_skills(self, candidate: Dict, job: Dict) -> Dict:
        """Scorer les soft skills"""
        candidate_soft = set(
            s.lower() for s in candidate.get('competences', {}).get('soft_skills', [])
        )
        required_soft = set(s.lower() for s in job.get('soft_skills', []))

        if not required_soft:
            return {'score': 0.7, 'trouvees': [], 'manquantes': []}

        matched = candidate_soft & required_soft
        score = len(matched) / len(required_soft) if required_soft else 0.5

        return {
            'score': round(score, 3),
            'trouvees': list(matched),
            'manquantes': list(required_soft - candidate_soft),
            'taux': f"{len(matched)}/{len(required_soft)}"
        }

    def _score_langues(self, candidate: Dict, job: Dict) -> Dict:
        """Scorer les compétences linguistiques (basique)"""
        required_langues = job.get('langues', [])
        if not required_langues:
            return {'score': 0.7, 'detail': 'Aucune exigence linguistique'}

        # Recherche basique dans le texte du CV
        # En production, il faudrait un extracteur de langues dédié
        return {
            'score': 0.6,
            'detail': 'Evaluation linguistique basique',
            'langues_requises': required_langues
        }

    def _get_recommendation(self, score_global: float, score_competences: Dict) -> Dict:
        """Déterminer la recommandation basée sur le score"""
        if score_global >= 0.80:
            niveau = "FORTEMENT_RECOMMANDE"
            message = "Excellent profil - Candidat hautement compatible"
            couleur = "vert"
        elif score_global >= 0.65:
            niveau = "RECOMMANDE"
            message = "Bon profil - Candidat compatible avec le poste"
            couleur = "vert_clair"
        elif score_global >= 0.50:
            niveau = "A_CONSIDERER"
            message = "Profil intéressant - Quelques lacunes à évaluer"
            couleur = "orange"
        elif score_global >= 0.35:
            niveau = "RESERVE"
            message = "Profil partiellement compatible - Lacunes significatives"
            couleur = "orange_fonce"
        else:
            niveau = "NON_RECOMMANDE"
            message = "Profil peu compatible avec les exigences du poste"
            couleur = "rouge"

        # Alertes sur les compétences critiques manquantes
        alertes = []
        missing = score_competences.get('competences_manquantes', [])
        if missing:
            alertes.append(f"Compétences manquantes: {', '.join(missing[:5])}")

        return {
            'niveau': niveau,
            'message': message,
            'couleur': couleur,
            'alertes': alertes
        }

    def rank_candidates(self, candidates_profiles: List[Dict], job_profile: JobProfile) -> List[Dict]:
        """
        Classer une liste de candidats par score de compatibilité
        
        Returns:
            Liste triée des candidats avec leurs scores (du meilleur au moins bon)
        """
        ranked = []
        for i, candidate in enumerate(candidates_profiles):
            result = self.calculate_score(candidate, job_profile)
            result['rang'] = 0  # Sera mis à jour après le tri
            result['candidat'] = candidate.get('nom_candidat', f'Candidat #{i+1}')
            ranked.append(result)

        # Trier par score décroissant
        ranked.sort(key=lambda x: x['score_global'], reverse=True)

        # Mettre à jour les rangs
        for i, r in enumerate(ranked):
            r['rang'] = i + 1

        return ranked
