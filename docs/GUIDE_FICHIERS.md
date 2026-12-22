# Guide du projet DeepIDS (pour présentation)

> Document rédigé en mode lecture seule du code. Aucun fichier du projet n'a été modifié.
> Fichiers ignorés / non lus : `.env`, `.venv/`, `models/`, `node_modules/`, `__pycache__/`, `dist/`, `*.db`, `*.csv`.
> Si un point est ambigu, il est signalé explicitement.

---

## Étape 1 — Vue d'ensemble

### 1.1 Arborescence commentée

```text
IDS/
├── .env.example                 # Modèle de configuration (variables à copier dans .env, sans secrets réels)
├── .gitignore                   # Liste des fichiers/dossiers que Git doit ignorer (ex: .env, .db, models/)
├── README.md                    # Notice d'installation, lancement, endpoints et notes de sécurité
├── requirements.txt             # Liste des bibliothèques Python nécessaires au backend
├── download_model.py            # Script pour télécharger les fichiers du modèle depuis Hugging Face
├── make_demos.py                # Script local pour fabriquer des petits CSV de démonstration (chemins locaux codés en dur)
├── verify_files.py              # Script pour vérifier que les fichiers modèle sont présents et calculer leur empreinte SHA256
├── demo_avec_label.csv          # Exemple de CSV (données de démo)
├── demo_sans_label.csv          # Exemple de CSV sans colonne Label
├── ids_logs.db                  # Base SQLite locale (ancienne/alternative, à la racine) — non lue
│
├── backend/                     # Côté serveur (API FastAPI + logique IA + base de données)
│   ├── __init__.py              # Marque le dossier comme module Python (vide)
│   ├── main.py                  # Point d'entrée de l'API : crée l'app, branche les routes, gère /predict
│   ├── auth.py                  # Logique de sécurité : mot de passe, jeton JWT, vérification utilisateur
│   ├── auth_routes.py           # Routes d'authentification : /auth/login et /auth/me
│   ├── auth_schemas.py          # Formats attendus/rendus pour les requêtes d'authentification
│   ├── schemas.py               # Formats attendus/rendus pour les requêtes de prédiction
│   ├── architecture.py          # Définition des réseaux de neurones CNN-1D (binaire et multi-classes)
│   ├── model_loader.py          # Chargement des fichiers modèle (scaler, encodeur, poids PyTorch)
│   ├── preprocessing.py         # Préparation des 78 valeurs avant prédiction (mise en forme + normalisation)
│   ├── prediction.py            # Logique de prédiction : BENIGN ou ATTACK + type d'attaque
│   ├── database.py              # Ancien module SQLite (ids_logs.db racine) — ne semble pas utilisé par main.py
│   ├── history_db.py            # Module SQLite actif (backend/data/ids.db) : détections, alertes, utilisateurs
│   ├── history_routes.py        # Routes lecture historique/stats/alertes
│   ├── admin_routes.py          # Route admin de remise à zéro des données (détections/alertes)
│   ├── dev_server.py            # Petit serveur de dev sans modèle, avec données de test (/dev/seed)
│   └── data/
│       └── ids.db               # Base SQLite active utilisée par history_db.py — non lue
│
├── frontend/                    # Côté navigateur (interface React)
│   ├── package.json             # Dépendances JS et commandes npm (dev/build/lint)
│   ├── vite.config.js           # Configuration Vite (outil de démarrage/build frontend)
│   ├── index.html               # Page HTML de base qui charge l'app React
│   └── src/
│       ├── main.jsx             # Point d'entrée React : monte App dans la page
│       ├── App.jsx              # Composant principal : navigation, état global, appel API principal
│       ├── App.css              # Styles principaux de l'interface
│       ├── index.css            # Styles globaux de base
│       ├── api.js               # Fonctions qui parlent au backend (login, stats, predict CSV, etc.)
│       ├── theme.js             # Gestion du thème clair/sombre et constantes visuelles
│       ├── assets/              # Images/icônes statiques (react.svg, vite.svg, hero.png)
│       └── components/
│           ├── LoginPage.jsx    # Formulaire de connexion
│           ├── ScanPage.jsx     # Page "Analyse" : upload CSV + affichage résultat
│           ├── UploadForm.jsx   # Formulaire de choix de fichier CSV + seuil
│           ├── ResultsTable.jsx # Tableau des prédictions (avec pagination/filtre)
│           ├── Dashboard.jsx    # Tableau de bord (statistiques, graphiques, alertes récentes)
│           ├── History.jsx      # Page historique des détections (filtres + pagination)
│           ├── Alerts.jsx       # Page alertes (filtre sévérité/statut, marquer lu)
│           ├── Charts.jsx       # Composants graphiques (anneau, barres) basés sur Chart.js
│           └── ui.jsx           # Petits composants réutilisables (Card, Badge, Gauge, Icon...)
│
├── tests/                       # Tests automatiques (pytest) et données de test
│   ├── conftest.py              # Préparation commune des tests (client API de test, faux modèle, base temp)
│   ├── make_data.py             # Génère des petits CSV de test dans tests/data/
│   ├── test_api.py              # Tests des endpoints de prédiction /health /model/info
│   ├── test_auth.py             # Tests login, jeton, accès protégé, rate limit
│   ├── test_auth_config.py      # Tests de configuration sécurité (JWT_SECRET manquant/court)
│   ├── test_history_alerts.py   # Tests historique/alertes/filtres/pagination
│   ├── test_analysis_recap.py   # Tests du récapitulatif renvoyé par /predict/csv
│   ├── test_reset_data.py       # Tests de la remise à zéro admin
│   ├── verify_labels.py         # Script de vérification manuelle des labels (pas un test pytest classique)
│   └── data/                    # Petits fichiers CSV utilisés par les tests — non lus
│
├── scripts/
│   └── create_user.py           # Script en ligne de commande pour créer un utilisateur en base
│
└── docs/
    └── GUIDE_FICHIERS.md        # Ce guide
```

### 1.2 Trois schémas "trajet des données" (texte)

#### (a) J'envoie un CSV depuis la page Analyse

```text
[Utilisateur clique "Analyser"]
  -> frontend/src/components/UploadForm.jsx : onSubmit(file, threshold)
  -> frontend/src/components/ScanPage.jsx : handleSubmit(...) (reçu via props depuis App)
  -> frontend/src/App.jsx : handleSubmit(file, threshold)
      - met loading=true, vide l'erreur
      - appelle predictCsv(file, threshold)
  -> frontend/src/api.js : predictCsv(file, threshold)
      - crée un FormData avec le fichier
      - POST /predict/csv?threshold=...
      - ajoute Authorization: Bearer <token> via request()/getAuthHeaders()
  -> backend/main.py : predict_csv(file, threshold, _user)
      - lit le CSV (pandas), limite à 5000 lignes
      - vérifie qu'il y a 78 colonnes numériques
      - appelle predict_batch(numeric_df.values.tolist(), artifacts, threshold)
  -> backend/prediction.py : predict_batch(...)
      - boucle sur chaque ligne et appelle predict_flow(...)
  -> backend/prediction.py : predict_flow(...)
      - appelle preprocess_features(...) puis les modèles PyTorch
  -> backend/preprocessing.py : preprocess_features(...)
      - transforme en tableau numpy, remplace NaN/infini, applique scaler.transform
  -> backend/architecture.py : BinaryCNN1D / AttackCNN1D (modèles appelés par predict_flow)
  -> backend/prediction.py : renvoie pour chaque flux {status, attack_type, confidence, attack_probability, alert}
  -> backend/main.py : save_results(results, source)
  -> backend/history_db.py : insert_many(...) puis _insert_one(...)
      - insère une ligne dans detections
      - si ATTACK, insère aussi une ligne dans alerts
  -> backend/main.py : calcule le résumé (attaques, types, sévérité max) et renvoie JSON
  -> frontend/src/App.jsx : setData(résultat) + refreshStats()
  -> frontend/src/components/ScanPage.jsx : affiche KPI, jauge, résumé, graphique, tableau
```

#### (b) Je me connecte

```text
[Utilisateur saisit identifiant + mot de passe]
  -> frontend/src/components/LoginPage.jsx : handleSubmit(e)
      - appelle login(username.trim(), password)
  -> frontend/src/api.js : login(username, password)
      - POST /auth/login avec JSON {username, password}
      - si OK: stocke le token dans sessionStorage (setToken)
      - renvoie les infos utilisateur
  -> backend/auth_routes.py : login(payload, request)
      - récupère l'IP client via auth_service.get_client_ip(request)
      - vérifie le limiteur de tentatives: auth_service.login_limiter.check(ip)
      - appelle auth_service.authenticate_user(...)
  -> backend/auth.py : authenticate_user(username, password)
      - cherche l'utilisateur: history_db.get_user_by_username(username)
      - si absent: dummy_verify() (pour garder un temps de réponse proche) puis None
      - si présent: verify_password(...) (Argon2)
  -> backend/history_db.py : get_user_by_username(...) lit la table users
  -> backend/auth_routes.py :
      - si échec: enregistre l'échec (login_limiter.record_failure) + erreur 401 générique
      - si succès: crée un JWT via auth_service.create_access_token(user["id"])
      - renvoie access_token, username, is_admin
  -> frontend/src/components/LoginPage.jsx : onLogin(data)
  -> frontend/src/App.jsx : setUser({username, is_admin})
      - l'écran Login disparaît, l'application principale s'affiche
      - useEffect déclenche refreshStats() puis getStats() périodique
```

#### (c) Je consulte l'historique

```text
[Utilisateur ouvre l'onglet "Historique"]
  -> frontend/src/App.jsx : setView("history") affiche <History />
  -> frontend/src/components/History.jsx : useEffect() appelle load(page)
      - load() appelle getHistory({attack_type, label, date_from, date_to, page, per_page})
  -> frontend/src/api.js : getHistory(params)
      - construit la query string (getJson)
      - GET /history?... avec Authorization: Bearer <token>
  -> backend/main.py : inclut history_router (préfixe/route défini dans history_routes.py)
  -> backend/history_routes.py : history(...)
      - dépendance get_current_user (auth) appliquée au router
      - valide page/per_page
      - appelle db.get_detections(...)
  -> backend/auth.py : get_current_user(...) vérifie le token Bearer et charge l'utilisateur en DB
  -> backend/history_db.py : get_detections(...)
      - construit la requête SQL avec filtres
      - renvoie lignes + total
  -> backend/history_routes.py : renvoie {items, total, page, pages}
  -> frontend/src/components/History.jsx : setData(d) puis affiche le tableau
      - la pagination appelle setPage() -> relance le chargement
```

---

## Étape 2 — Fichier par fichier (lot 1 : backend/)

### `backend/__init__.py`
- **Rôle :** fichier vide qui indique à Python que `backend` est un paquet (un dossier importable).
- **Fonctions/composants principaux :** aucun.
- **Qui l'appelle / qu'appelle-t-il :** aucun appel direct ; il est utilisé implicitement par Python lors des imports `backend...`.
- **Analogie :** l'étiquette sur une boîte qui dit "ce dossier est un ensemble officiel".
- **Point de vigilance :** rien de particulier ; le supprimer casserait certains imports selon le contexte.
- **Question de compréhension :** *Pourquoi ce fichier existe-t-il alors qu'il est vide ?* Réponse : pour que Python traite le dossier `backend` comme un module importable.

### `backend/main.py`
- **Rôle :** point d'entrée de l'API FastAPI ; il assemble la sécurité, les routes, le chargement du modèle et les endpoints de prédiction.
- **Fonctions/composants principaux :**
  - `_cors_origins()` : lit la variable d'environnement `CORS_ORIGINS` et renvoie la liste des origines frontend autorisées.
  - `_docs_enabled()` : active la doc automatique FastAPI (`/docs`) seulement si `ENV=dev`.
  - `lifespan(app)` : au démarrage, vérifie la config sécurité, initialise la base, charge le modèle ; à l'arrêt, rien de spécial.
  - `save_results(results, source)` : transforme les résultats de prédiction en lignes à enregistrer et appelle `history_db.insert_many(...)`.
  - `health()` (`GET /health`) : dit si l'API répond et si le modèle est chargé (public).
  - `model_info()` (`GET /model/info`) : renvoie les métadonnées du modèle (protégé par authentification).
  - `predict_single()` (`POST /predict`) : prédit pour un seul flux de 78 valeurs, enregistre le résultat.
  - `predict_multiple()` (`POST /predict/batch`) : prédit pour plusieurs flux.
  - `predict_csv()` (`POST /predict/csv`) : lit un CSV, contrôle sa taille/contenu, lance la prédiction, sauvegarde, renvoie un résumé + les 100 premières prédictions.
- **Qui l'appelle / qu'appelle-t-il :** appelé par Uvicorn (`uvicorn backend.main:app`). Il appelle `auth`, `history_db`, `model_loader.load_artifacts`, `prediction.predict_flow/predict_batch`, et inclut les routeurs `auth_routes`, `history_routes`, `admin_routes`.
- **Analogie :** le comptoir d'accueil d'un laboratoire : il vérifie l'identité, reçoit les échantillons, envoie au bon service, puis rend le rapport.
- **Point de vigilance :** `predict_csv` lit le fichier CSV envoyé par l'utilisateur ; il y a des limites (5000 lignes, 78 colonnes numériques) mais il faut rester prudent avec les fichiers non fiables. Les messages d'erreur exposent des détails utiles mais doivent rester maîtrisés.
- **Question de compréhension :** *Pourquoi `/health` ne demande pas de jeton alors que `/predict/csv` en demande un ?* Réponse : `/health` sert juste à vérifier que le service est vivant ; les endpoints de prédiction et de données sont protégés par `Depends(auth_service.get_current_user)`.

### `backend/auth.py`
- **Rôle :** centralise la logique de sécurité liée aux utilisateurs : hash de mot de passe, JWT (jeton de connexion), limite de tentatives, récupération de l'utilisateur courant.
- **Fonctions/composants principaux :**
  - `LoginRateLimiter` : classe qui compte les tentatives de connexion par IP dans une fenêtre de temps (en mémoire).
    - `check(key)` : bloque si trop de tentatives récentes.
    - `record_failure(key)` : enregistre un échec.
    - `reset()` : vide le compteur (utile surtout pour les tests).
  - `get_jwt_secret()` : lit `JWT_SECRET` et refuse s'il est absent ou trop court (< 32 caractères).
  - `validate_security_config()` : déclenche la vérification du secret au démarrage.
  - `hash_password()` / `verify_password()` : hasher et vérifier un mot de passe avec Argon2.
  - `dummy_verify()` : fait une vérification "à vide" pour réduire la différence de temps quand l'utilisateur n'existe pas.
  - `create_access_token(user_id)` : crée un JWT signé contenant `sub` (id utilisateur), `iat`, `exp`.
  - `decode_access_token(token)` : vérifie et décode le JWT ; renvoie une erreur 401 si invalide/expiré.
  - `get_client_ip(request)` : récupère l'IP du client.
  - `authenticate_user(username, password)` : cherche l'utilisateur en base et vérifie le mot de passe.
  - `get_current_user(...)` : dépendance FastAPI qui lit le header `Authorization: Bearer ...`, décode le token, recharge l'utilisateur depuis la base.
  - `require_admin(...)` : refuse l'accès si l'utilisateur courant n'est pas admin.
- **Qui l'appelle / qu'appelle-t-il :** appelé par `main.py` (validation config, dépendance auth), `auth_routes.py`, `history_routes.py`, `admin_routes.py`. Il appelle `history_db` pour lire les utilisateurs et la librairie `jwt`/`argon2`.
- **Analogie :** le poste de contrôle d'entrée : il vérifie le badge (JWT), consulte la liste des personnes autorisées (base), et limite les tentatives d'entrée.
- **Point de vigilance :** le limiteur de tentatives est en mémoire (donc remis à zéro au redémarrage, et non partagé entre plusieurs processus). Le champ `is_admin` du JWT n'est pas utilisé comme vérité ; la base est relue (bon point sécurité).
- **Question de compréhension :** *Pourquoi le code fait-il `dummy_verify()` quand l'utilisateur n'existe pas ?* Réponse : pour éviter qu'un attaquant devine plus facilement si un nom d'utilisateur existe grâce à une différence de temps de réponse.

### `backend/auth_routes.py`
- **Rôle :** expose les routes HTTP d'authentification.
- **Fonctions/composants principaux :**
  - `_auth_error()` : fabrique une erreur 401 avec message générique "Identifiants invalides."
  - `login()` (`POST /auth/login`) : applique le rate limit, vérifie les identifiants, crée le JWT, renvoie token + infos utilisateur.
  - `me()` (`GET /auth/me`) : renvoie le nom d'utilisateur et le statut admin de l'utilisateur connecté.
- **Qui l'appelle / qu'appelle-t-il :** appelé par FastAPI quand le frontend appelle `/auth/login` ou `/auth/me`. Il appelle `auth_service` (`auth.py`) et utilise `LoginRequest/LoginResponse/UserInfoResponse` (`auth_schemas.py`).
- **Analogie :** le guichet "connexion" : il reçoit le formulaire, demande au poste de contrôle de vérifier, puis remet un badge.
- **Point de vigilance :** le message d'erreur est volontairement générique (ne pas dire "utilisateur inconnu" ou "mot de passe faux").
- **Question de compréhension :** *Que se passe-t-il si le bon mot de passe est donné mais que l'IP a dépassé 5 tentatives/minute ?* Réponse : `login_limiter.check(ip)` lève une erreur 429 avant la vérification des identifiants.

### `backend/auth_schemas.py`
- **Rôle :** définit la forme des données d'authentification (validation automatique par Pydantic).
- **Fonctions/composants principaux :**
  - `LoginRequest` : attend `username` et `password` (avec tailles min/max).
  - `LoginResponse` : structure renvoyée après login (`access_token`, `token_type`, `username`, `is_admin`).
  - `UserInfoResponse` : structure renvoyée par `/auth/me`.
- **Qui l'appelle / qu'appelle-t-il :** utilisé par `auth_routes.py`. N'appelle pas d'autre module métier.
- **Analogie :** le formulaire papier avec cases obligatoires : si une case manque ou dépasse la taille prévue, on refuse avant de traiter.
- **Point de vigilance :** la validation ici porte sur la forme (longueur, présence), pas sur la validité métier du compte.
- **Question de compréhension :** *Pourquoi limiter `password` à 256 caractères ?* Réponse : pour éviter des entrées absurdes/très grosses ; c'est une règle de forme, pas une preuve que le mot de passe est bon.

### `backend/schemas.py`
- **Rôle :** définit la forme des données pour les endpoints de prédiction.
- **Fonctions/composants principaux :**
  - `FlowFeaturesRequest` : un flux avec exactement 78 features + un seuil (`threshold`) entre 0 et 1.
  - `BatchFlowsRequest` : une liste de flux + seuil.
  - `PredictionResponse` : format de réponse d'une prédiction (`status`, `attack_type`, `confidence`, `attack_probability`, `alert`).
- **Qui l'appelle / qu'appelle-t-il :** utilisé par `main.py`. Pydantic valide automatiquement les requêtes entrantes.
- **Analogie :** le gabarit de mesure pour un échantillon : il faut exactement 78 mesures, sinon on ne lance pas l'analyse.
- **Point de vigilance :** `FlowFeaturesRequest` impose 78 valeurs, mais ne vérifie pas leur qualité métier (plages réalistes). Le nettoyage numérique est fait plus loin dans `preprocessing.py`.
- **Question de compréhension :** *Que se passe-t-il si on envoie 77 features à `/predict` ?* Réponse : Pydantic rejette la requête (erreur de validation) car `min_length=78`.

### `backend/architecture.py`
- **Rôle :** décrit la structure des deux réseaux de neurones CNN-1D (modèle binaire et modèle multi-classes).
- **Fonctions/composants principaux :**
  - `BinaryCNN1D` : réseau qui produit 2 sorties (BENIGN / ATTACK).
    - `__init__` : construit les couches (convolution, normalisation, ReLU, pooling, dropout, couches linéaires).
    - `forward(x)` : définit le passage des données dans le réseau.
  - `AttackCNN1D` : réseau qui produit 14 sorties (types d'attaques).
    - `__init__` et `forward(x)` : même principe, architecture un peu plus profonde.
- **Qui l'appelle / qu'appelle-t-il :** classes instanciées par `model_loader.py`. `forward` est appelé indirectement quand `prediction.py` fait `binary_model(tensor_x)`.
- **Analogie :** le plan d'une machine à trier : il décrit les étapes internes, mais ce n'est pas la machine déjà réglée (les réglages viennent des fichiers `.pth`).
- **Point de vigilance :** l'architecture doit correspondre exactement aux poids sauvegardés ; sinon le chargement échoue (`load_state_dict` strict). Le code ne fait pas d'entraînement.
- **Question de compréhension :** *Pourquoi y a-t-il deux modèles au lieu d'un seul ?* Réponse : le système est en cascade : un modèle décide d'abord NORMAL/ATTAQUE, puis un second précise le type d'attaque si besoin.

### `backend/model_loader.py`
- **Rôle :** charger en mémoire les objets nécessaires à la prédiction (scaler, encodeur de labels, deux modèles PyTorch).
- **Fonctions/composants principaux :**
  - `load_artifacts()` : charge `scaler.pkl`, `label_encoder_attacks.pkl`, `cnn1d_binary.pth`, `cnn1d_attacks_only.pth`, reconstruit les modèles, charge les poids, passe en mode évaluation (`eval()`), puis renvoie le tout.
- **Qui l'appelle / qu'appelle-t-il :** appelé par `main.py` au démarrage (`lifespan`). Il appelle `joblib.load`, `torch.load`, et les classes `BinaryCNN1D`/`AttackCNN1D`.
- **Analogie :** sortir les outils du placard avant d'ouvrir l'atelier : on prépare tout une fois au démarrage.
- **Point de vigilance :** utilise `joblib.load` sur des fichiers `.pkl` (format pickle). C'est risqué si le fichier vient d'une source non fiable ; le README prévient de ne pas charger des pickle non audités. `torch.load` charge les poids du modèle.
- **Question de compréhension :** *Pourquoi charger les modèles au démarrage plutôt qu'à chaque requête ?* Réponse : pour éviter de relire les fichiers et reconstruire les modèles à chaque analyse, ce qui serait lent.

### `backend/preprocessing.py`
- **Rôle :** préparer une ligne de 78 valeurs avant de la donner au modèle.
- **Fonctions/composants principaux :**
  - `preprocess_features(features, scaler)` : convertit la liste en tableau numpy, vérifie qu'il y a 78 colonnes, remplace les valeurs invalides (`NaN`, infini) par 0, applique la normalisation du `scaler`, renvoie un tableau `float32`.
- **Qui l'appelle / qu'appelle-t-il :** appelé par `prediction.predict_flow()`. Il utilise le `scaler` chargé par `model_loader.py`.
- **Analogie :** calibrer et nettoyer des mesures avant de les comparer à une grille de référence.
- **Point de vigilance :** si le nombre de colonnes ne correspond pas au scaler, une erreur est levée. Le remplacement des valeurs invalides par 0 évite un crash, mais peut masquer des données de mauvaise qualité.
- **Question de compréhension :** *Pourquoi utiliser le `scaler` sauvegardé au lieu d'en recalculer un ?* Réponse : le modèle a été entraîné avec cette même mise à l'échelle ; changer l'échelle donnerait des prédictions incohérentes.

### `backend/prediction.py`
- **Rôle :** appliquer la logique de décision IA pour un flux ou un lot de flux.
- **Fonctions/composants principaux :**
  - `_clean_label(raw_label)` : nettoie le nom d'attaque (corrige certains caractères mal encodés).
  - `predict_flow(features, artifacts, threshold=0.5)` : prétraite les données, calcule la probabilité d'attaque avec le modèle binaire ; si sous le seuil => BENIGN, sinon demande au modèle multi-classes le type d'attaque.
  - `predict_batch(flows, artifacts, threshold=0.5)` : applique `predict_flow` à chaque ligne.
- **Qui l'appelle / qu'appelle-t-il :** appelé par `main.py`. Il appelle `preprocess_features`, les modèles PyTorch (`binary_model`, `attack_model`) et `label_encoder`.
- **Analogie :** un agent de tri : d'abord il décide "suspect ou non", puis si suspect il consulte un spécialiste pour nommer le type de menace.
- **Point de vigilance :** `predict_batch` traite les flux un par un (boucle Python). C'est simple mais peut être plus lent sur de gros volumes. Le seuil est choisi par l'utilisateur/API (entre 0 et 1 côté schéma).
- **Question de compréhension :** *Que veut dire `attack_probability` dans la réponse ?* Réponse : c'est la probabilité donnée par le modèle binaire que le flux soit une attaque ; elle sert aussi au calcul de la sévérité d'alerte.

### `backend/database.py`
- **Rôle :** module SQLite plus ancien/simple qui stocke des prédictions dans `ids_logs.db` (à la racine du projet).
- **Fonctions/composants principaux :**
  - `init_db()` : crée la table `predictions` si besoin.
  - `log_prediction(res)` : insère une prédiction.
  - `fetch_history(limit, alerts_only)` : lit les prédictions.
  - `fetch_statistics()` : calcule des compteurs simples.
- **Qui l'appelle / qu'appelle-t-il :** d'après une recherche dans `backend/*.py`, je ne vois pas d'import de ce fichier dans le backend actuel. Il semble non branché au flux principal (à confirmer si besoin).
- **Analogie :** un ancien cahier de suivi encore dans le tiroir, mais pas celui utilisé par le tableau de bord actuel.
- **Point de vigilance :** présence potentiellement confuse car il existe aussi `history_db.py` avec une autre base (`backend/data/ids.db`) et un schéma différent. Risque de confusion lors de la maintenance.
- **Question de compréhension :** *Ce fichier est-il le stockage principal utilisé par l'application actuelle ?* Réponse : non, le flux actif passe par `history_db.py` ; `database.py` paraît être un vestige/non utilisé.

### `backend/history_db.py`
- **Rôle :** couche d'accès à la base SQLite active (`backend/data/ids.db`) pour les détections, alertes et utilisateurs.
- **Fonctions/composants principaux :**
  - `get_conn()` / `db()` : ouvrir une connexion SQLite avec options (WAL, foreign keys) et gérer commit/rollback.
  - `init_db()` : crée les tables `detections`, `alerts`, `users` et les index si absents.
  - `severity_from_proba(p)` : transforme une probabilité d'attaque en sévérité (`LOW/MEDIUM/HIGH/CRITICAL`).
  - `_normalize(...)`, `_insert_one(...)`, `insert_detection(...)`, `insert_many(...)` : normalisent et enregistrent les détections ; créent une alerte quand le label est ATTACK.
  - `get_detections(...)` : lit l'historique avec filtres et pagination.
  - `get_stats()` : calcule les totaux, répartitions par type/sévérité, alertes non lues, analyses récentes.
  - `get_alerts(...)`, `count_unread_alerts()`, `mark_alert_read()`, `mark_all_alerts_read()` : lecture et mise à jour des alertes.
  - `get_user_by_username()`, `get_user_by_id()`, `create_user()` : gestion des utilisateurs.
  - `reset_detections_and_alerts()` : supprime uniquement détections/alertes (pas les users).
- **Qui l'appelle / qu'appelle-t-il :** appelé par `main.py`, `auth.py`, `history_routes.py`, `admin_routes.py`, `scripts/create_user.py` (indirectement via import backend). Il appelle `sqlite3` et le système de fichiers.
- **Analogie :** le classeur central du service : il range les rapports, les alertes, et la liste des employés autorisés.
- **Point de vigilance :** les requêtes SQL sont construites avec des paramètres (`?`) pour les valeurs (bonne pratique contre l'injection SQL). La fonction `reset_detections_and_alerts()` supprime des données : elle est protégée côté route admin, mais reste sensible.
- **Question de compréhension :** *Quand une alerte est-elle créée ?* Réponse : seulement quand une détection est enregistrée avec le label `ATTACK` (`_insert_one` insère alors dans `alerts`).

### `backend/history_routes.py`
- **Rôle :** expose les routes de consultation (historique, stats, alertes) pour le frontend.
- **Fonctions/composants principaux :**
  - `history()` (`GET /history`) : renvoie les détections paginées avec filtres.
  - `stats()` (`GET /stats`), `summary()` (`GET /summary`), `statistics()` (`GET /statistics`) : renvoient les mêmes statistiques (alias).
  - `alerts()` (`GET /alerts`) : renvoie les alertes paginées et le nombre de non lues.
  - `read_all_alerts()` (`PATCH /alerts/read-all`) : marque toutes les alertes comme lues.
  - `read_alert(alert_id)` (`PATCH /alerts/{alert_id}`) : marque une alerte comme lue.
- **Qui l'appelle / qu'appelle-t-il :** appelé par le frontend via `api.js`. Il dépend de `auth_service.get_current_user` (router protégé) et appelle `history_db`.
- **Analogie :** le guichet consultation des archives : on peut demander la liste, les statistiques, ou tamponner "lu" sur une alerte.
- **Point de vigilance :** le routeur est protégé globalement (`dependencies=[Depends(auth_service.get_current_user)]`), ce qui est bien. Les alias `/stats`, `/summary`, `/statistics` existent pour compatibilité/contournement bloqueur de pub.
- **Question de compréhension :** *Pourquoi y a-t-il plusieurs chemins pour les stats ?* Réponse : pour compatibilité et parce que certains bloqueurs de publicité bloquent les URL contenant `/stats?` (commentaire dans le code).

### `backend/admin_routes.py`
- **Rôle :** expose une action d'administration pour remettre à zéro les données d'analyse.
- **Fonctions/composants principaux :**
  - `reset_data()` (`POST /admin/reset-data`) : appelle `history_db.reset_detections_and_alerts()` et renvoie le nombre d'éléments supprimés.
- **Qui l'appelle / qu'appelle-t-il :** appelé par le frontend (`App.jsx` via `api.js`) quand un admin clique sur le bouton. Protégé par `Depends(auth_service.require_admin)`.
- **Analogie :** le bouton "vider le registre des incidents" réservé au responsable, sans toucher aux badges du personnel.
- **Point de vigilance :** action destructive (suppression des détections/alertes). La protection admin est indispensable ; la confirmation côté interface aide, mais la vraie sécurité est côté backend.
- **Question de compréhension :** *La remise à zéro supprime-t-elle les comptes utilisateurs ?* Réponse : non, `reset_detections_and_alerts()` ne supprime que les tables `alerts` et `detections`.

### `backend/dev_server.py`
- **Rôle :** petit serveur FastAPI de développement pour tester l'historique/alertes sans charger le modèle IA.
- **Fonctions/composants principaux :**
  - `history()`, `stats()`, `alerts()`, `read_alert()` : versions simplifiées des routes de consultation.
  - `seed()` (`POST /dev/seed`) : insère des fausses données de test dans la base.
- **Qui l'appelle / qu'appelle-t-il :** peut être lancé manuellement avec Uvicorn (ce n'est pas le point d'entrée principal). Il appelle `history_db`.
- **Analogie :** un simulateur de tableau de bord avec des données fictives pour travailler sur l'affichage sans lancer toute la machine.
- **Point de vigilance :** il configure CORS très ouvert (`allow_origins=["*"]`) et n'a pas d'authentification. Il ne doit pas être utilisé en production. Il n'est pas branché à `main.py`.
- **Question de compréhension :** *Pourquoi ce fichier existe-t-il alors que `main.py` existe déjà ?* Réponse : pour permettre un développement local rapide sur l'historique/alertes sans dépendre du modèle et des artefacts IA.
