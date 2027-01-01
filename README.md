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

## Configuration (.env)

Copier `.env.example` en `.env` puis renseigner les valeurs :

```powershell
Copy-Item .env.example .env
```

- `JWT_SECRET` (obligatoire) : secret long/aléatoire d'au moins 32 caractères. Le serveur refuse de démarrer s'il est absent ou trop court (aucune valeur de repli).
- `CORS_ORIGINS` : origines front autorisées, séparées par des virgules (défaut : `http://localhost:5173,http://127.0.0.1:5173`).
- `ENV` : mettre `dev` pour exposer `/docs` et `/openapi.json` ; laisser vide sinon.

Le fichier `.env` ne doit pas être committé.

## Authentification

- `POST /auth/login` : renvoie un JWT (HS256, durée 60 min). Tous les autres endpoints sont protégés sauf `GET /health` et `POST /auth/login`.
- Les permissions sont lues dans la base à chaque requête (le champ `is_admin` du jeton n'est pas utilisé comme source de vérité).
- Limitation login : 5 tentatives par minute et par IP (limiteur en mémoire, par processus). Message d'erreur générique en cas d'échec (utilisateur inconnu / mot de passe faux).

Créer un utilisateur (mot de passe saisi en masqué, 12 caractères minimum) :

```powershell
.venv\Scripts\python.exe scripts/create_user.py --username <nom> [--admin]
```

Aucun compte ni mot de passe par défaut dans le dépôt.

## Lancer l'API

```powershell
.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

- `GET /health` — état de l'API/modèle (public)
- `POST /auth/login` — connexion (public)
- `GET /auth/me` — utilisateur courant (auth)
- `GET /model/info` — métadonnées du modèle (auth)
- `POST /predict` — prédiction d'un flux (78 features) (auth)
- `POST /predict/batch` — prédiction d'un lot (auth)
- `POST /predict/csv?threshold=0.5` — analyse d'un CSV (max 5000 lignes). Réponse inclut un récapitulatif (`summary` / `max_severity`) en plus des champs existants. (auth)
- `GET /history` — historique paginé (filtres: `attack_type`, `label`, `date_from`, `date_to`, `page`, `per_page`) (auth)
- `GET /alerts` — alertes paginées (filtres: `severity`, `status`, `page`, `per_page`) (auth)
- `PATCH /alerts/{id}` / `PATCH /alerts/read-all` — marquage lu (auth)
- `GET /statistics` (alias `/stats`, `/summary`) — statistiques globales (auth)

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

L'interface (Vite/React) consomme l'API sur `VITE_API_URL` (par défaut `http://127.0.0.1:8000`).
Page de connexion, routes protégées, déconnexion, redirection automatique vers le login sur 401.

Note sécurité : le jeton est stocké en `sessionStorage` (effacé à la fermeture de l'onglet) pour limiter la persistance ; cela reste exposé en cas de XSS. Les en-têtes CORS sont restreints (`Authorization`, `Content-Type`) et les origines/méthodes sont explicites.

## Tests

```powershell
.venv\Scripts\python.exe -m pytest -q
```

## ?valuation

Le protocole et les r?sultats d'?valuation (m?triques, matrice de confusion, effet du seuil) sont document?s dans [docs/evaluation_resultats.md](docs/evaluation_resultats.md).

## Limites

- Mod?le pr?-entra?n? sur CICIDS2017 (source Hugging Face `saidimn/ids-cnn-cicids2017`) et non entra?n? par nous.
- Petit ?chantillon de d?monstration : les r?sultats ne repr?sentent pas des performances en conditions r?elles.
- Certaines lignes des fichiers de d?monstration peuvent avoir ?t? vues pendant l'entra?nement du mod?le.
- Analyse de fichiers CSV uniquement (flux r?seau pr?-extraits) ; pas de capture ni de d?tection en temps r?el.
- Les classes rares (Bot, Infiltration) sont moins bien d?tect?es.

## Notes

- `models/` contient les artefacts locaux du modèle (non versionnés).
- Les bases SQLite locales (`*.db`) et `.env` ne doivent pas être committées.
- La remise à zéro (fonctionnalité suivante) ne devra vider que les détections/alertes, jamais la table `users`.
