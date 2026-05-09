"""
Point d'entrée principal de l'application
Système Intelligent d'Analyse de CV basé sur le NLP
Application au Département des Ressources Humaines
"""

from cv_analyzer.web.app import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 60)
    print("  CV ANALYZER - Système Intelligent d'Analyse de CV (NLP)")
    print("  Application au Département des Ressources Humaines")
    print("=" * 60)
    print(f"\n  Serveur démarré sur: http://localhost:5000")
    print(f"  Dashboard RH:        http://localhost:5000/")
    print(f"  Analyser un CV:      http://localhost:5000/upload")
    print(f"  Classement:          http://localhost:5000/ranking")
    print(f"  Profils de poste:    http://localhost:5000/job-profiles")
    print(f"\n  API REST:            POST http://localhost:5000/api/analyze")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
