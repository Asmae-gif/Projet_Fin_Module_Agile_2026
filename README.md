# IDS CNN-1D — récupération du modèle
Source : https://huggingface.co/saidimn/ids-cnn-cicids2017
Licence affichée : MIT.
Python 3.11 conseillé. Dans le terminal VS Code (Windows) :

    py -3.11 -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe download_model.py
    .venv\Scripts\python.exe verify_files.py

Connexion Internet nécessaire. Aucun poids n'est inclus initialement.
La vérification contrôle uniquement la présence et affiche les empreintes locales.
Ne pas charger les fichiers pickle/joblib non audités : ils peuvent exécuter du code.
Avant l'inférence, récupérer et vérifier l'architecture originale, l'ordre des variables,
les transformations, les versions des dépendances et le seuil de décision.
Aucun entraînement n'est prévu. Ce dossier ne contient pas encore de moteur d'inférence.
