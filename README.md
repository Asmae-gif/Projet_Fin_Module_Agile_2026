# DeepIDS — CNN-1D (CICIDS2017)

Système de détection d'intrusions basé sur un modèle CNN-1D en cascade (binaire + multi-classes) sur le dataset CICIDS2017.

Source modèle : https://huggingface.co/saidimn/ids-cnn-cicids2017 (licence MIT).

## Installation

Python 3.11 conseillé.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe download_model.py
.venv\Scripts\python.exe verify_files.py
```

Connexion Internet nécessaire pour télécharger les poids. Aucun poids n'est inclus dans le dépôt.
Ne pas charger de fichiers pickle/joblib non audités.

## Lancer l'API

```powershell
.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

- `GET /health` — état de l'API/modèle
- `GET /model/info` — métadonnées du modèle
- `POST /predict` — prédiction d'un flux (78 features)
- `POST /predict/batch` — prédiction d'un lot
- `POST /predict/csv?threshold=0.5` — analyse d'un CSV (max 5000 lignes). La réponse inclut un récapitulatif (`summary` / `max_severity`) en plus des champs existants.
- `GET /history` — historique paginé (filtres: `attack_type`, `label`, `date_from`, `date_to`, `page`, `per_page`)
- `GET /alerts` — alertes paginées (filtres: `severity`, `status`, `page`, `per_page`)
- `PATCH /alerts/{id}` / `PATCH /alerts/read-all` — marquage lu
- `GET /statistics` (alias `/stats`, `/summary`) — statistiques globales

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

L'interface (Vite/React) consomme l'API sur `VITE_API_URL` (par défaut `http://127.0.0.1:8000`).
Après une analyse CSV, un bandeau récapitule le nombre d'intrusions, la répartition par type et la sévérité maximale.

## Tests

```powershell
.venv\Scripts\python.exe -m pytest -q
```

## Notes

- `models/` contient les artefacts locaux du modèle (non versionnés).
- Les bases SQLite locales (`*.db`) ne doivent pas être committées.
