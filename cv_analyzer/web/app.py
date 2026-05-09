"""
Application Web Flask - Dashboard RH pour l'analyse de CV
Interface utilisateur pour le département des ressources humaines
"""

import os
import json
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename

from cv_analyzer.extractors.text_extractor import TextExtractor
from cv_analyzer.nlp.cv_analyzer_nlp import CVAnalyzerNLP
from cv_analyzer.scoring.scorer import CVScorer
from cv_analyzer.scoring.job_profile import JobProfile, PROFILS_EXEMPLE


def create_app():
    """Factory pour créer l'application Flask"""
    app = Flask(
        __name__,
        template_folder='templates',
        static_folder='static'
    )

    app.config['SECRET_KEY'] = 'cv-analyzer-rh-secret-key-2024'
    app.config['UPLOAD_FOLDER'] = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        'uploads'
    )
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max
    app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'docx', 'doc', 'txt'}

    # Créer le dossier uploads si nécessaire
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialiser les modules
    extractor = TextExtractor()
    analyzer = CVAnalyzerNLP()
    scorer = CVScorer()

    # Stockage en mémoire des résultats (en production: base de données)
    analyses_results = []

    def allowed_file(filename):
        return '.' in filename and \
            filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

    @app.route('/')
    def index():
        """Page d'accueil - Dashboard principal"""
        stats = {
            'total_analyses': len(analyses_results),
            'recommandes': sum(1 for r in analyses_results if r.get('score', {}).get('score_global', 0) >= 0.65),
            'a_considerer': sum(1 for r in analyses_results if 0.50 <= r.get('score', {}).get('score_global', 0) < 0.65),
            'non_recommandes': sum(1 for r in analyses_results if r.get('score', {}).get('score_global', 0) < 0.50),
        }
        return render_template('index.html', stats=stats, results=analyses_results[-10:])

    @app.route('/upload', methods=['GET', 'POST'])
    def upload_cv():
        """Page d'upload et analyse de CV"""
        if request.method == 'POST':
            # Vérifier la présence du fichier
            if 'cv_file' not in request.files:
                flash('Aucun fichier sélectionné', 'error')
                return redirect(request.url)

            file = request.files['cv_file']
            if file.filename == '':
                flash('Aucun fichier sélectionné', 'error')
                return redirect(request.url)

            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)

                try:
                    # Extraction du texte
                    text = extractor.extract(filepath)

                    # Analyse NLP
                    profil = analyzer.analyze(text)

                    # Scoring si un profil de poste est sélectionné
                    job_profile_key = request.form.get('job_profile', '')
                    score_result = None

                    if job_profile_key and job_profile_key in PROFILS_EXEMPLE:
                        job_data = PROFILS_EXEMPLE[job_profile_key]
                        job_profile = JobProfile.from_dict(job_data)
                        score_result = scorer.calculate_score(profil, job_profile)

                    # Stocker le résultat
                    result = {
                        'fichier': filename,
                        'profil': profil,
                        'score': score_result,
                        'poste_cible': job_profile_key
                    }
                    analyses_results.append(result)

                    flash('CV analysé avec succès!', 'success')
                    return redirect(url_for('result', index=len(analyses_results) - 1))

                except Exception as e:
                    flash(f'Erreur lors de l\'analyse: {str(e)}', 'error')
                    return redirect(request.url)
            else:
                flash('Format de fichier non supporté. Formats acceptés: PDF, DOCX, TXT', 'error')
                return redirect(request.url)

        profils_postes = {k: v['titre'] for k, v in PROFILS_EXEMPLE.items()}
        return render_template('upload.html', profils_postes=profils_postes)

    @app.route('/result/<int:index>')
    def result(index):
        """Page de résultats d'analyse d'un CV"""
        if index < 0 or index >= len(analyses_results):
            flash('Résultat non trouvé', 'error')
            return redirect(url_for('index'))

        result = analyses_results[index]
        return render_template('result.html', result=result, index=index)

    @app.route('/ranking')
    def ranking():
        """Page de classement des candidats"""
        # Filtrer les résultats qui ont un score
        scored_results = [r for r in analyses_results if r.get('score')]
        scored_results.sort(key=lambda x: x['score']['score_global'], reverse=True)

        for i, r in enumerate(scored_results):
            r['rang'] = i + 1

        return render_template('ranking.html', results=scored_results)

    @app.route('/job-profiles', methods=['GET', 'POST'])
    def job_profiles():
        """Gestion des profils de poste"""
        if request.method == 'POST':
            # Créer un nouveau profil de poste
            data = request.form
            new_profile = JobProfile(
                titre=data.get('titre', ''),
                description=data.get('description', '')
            )

            # Compétences requises
            competences = data.get('competences_requises', '').split(',')
            for comp in competences:
                comp = comp.strip()
                if comp:
                    new_profile.ajouter_competence_requise(comp)

            # Expérience
            exp = data.get('experience_min', '0')
            new_profile.definir_experience(int(exp) if exp.isdigit() else 0)

            # Niveau d'études
            niveau = data.get('niveau_etude', '0')
            domaines = data.get('domaines', '').split(',')
            new_profile.definir_formation(
                int(niveau) if niveau.isdigit() else 0,
                [d.strip() for d in domaines if d.strip()]
            )

            # Sauvegarder
            key = new_profile.titre.replace(' ', '_').lower()
            PROFILS_EXEMPLE[key] = new_profile.to_dict()

            flash(f'Profil "{new_profile.titre}" créé avec succès!', 'success')
            return redirect(url_for('job_profiles'))

        return render_template('job_profiles.html', profils=PROFILS_EXEMPLE)

    @app.route('/api/analyze', methods=['POST'])
    def api_analyze():
        """API REST pour l'analyse de CV"""
        if 'cv_file' not in request.files:
            return jsonify({'erreur': 'Aucun fichier fourni'}), 400

        file = request.files['cv_file']
        if not allowed_file(file.filename):
            return jsonify({'erreur': 'Format non supporté'}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            text = extractor.extract(filepath)
            profil = analyzer.analyze(text)

            job_key = request.form.get('job_profile', '')
            score = None
            if job_key and job_key in PROFILS_EXEMPLE:
                job_profile = JobProfile.from_dict(PROFILS_EXEMPLE[job_key])
                score = scorer.calculate_score(profil, job_profile)

            return jsonify({
                'statut': 'succes',
                'profil': profil,
                'score': score
            })
        except Exception as e:
            return jsonify({'erreur': str(e)}), 500

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
