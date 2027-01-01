# Script de d?monstration (4 minutes)

## Objectif
Montrer le parcours complet DeepIDS : connexion, analyse CSV, visualisation des r?sultats, alertes/historique, gestion d'erreur, export du rapport.

## Pr?paration (avant la d?mo)
- Backend lanc? : `.venv\Scripts\python.exe -m uvicorn backend.main:app --reload`
- Frontend lanc? : `cd frontend` puis `npm run dev`
- Fichier de d?mo pr?t : `demo/demo_sans_label.csv` (ou `demo_sans_label.csv` ? la racine)
- Un compte utilisateur d?j? cr??

## D?roul? chronom?tr?

| Temps | ?tape | Actions | R?sultat attendu |
|---|---:|---|---|
| 0:00 - 0:30 | Connexion | Ouvrir l'application, saisir l'identifiant/mot de passe, valider. | Redirection vers l'interface principale (utilisateur connect?). |
| 0:30 - 1:15 | Analyse CSV | Onglet **Analyse** : s?lectionner `demo_sans_label.csv`, garder le seuil par d?faut (0.5), cliquer sur **Analyser**. | R?sum? affich? (flux analys?s, normaux/attaques, s?v?rit? max, r?partition par type) + tableau des pr?dictions. |
| 1:15 - 1:50 | Dashboard | Ouvrir **Dashboard**. | KPI globaux, taux d'attaque, graphiques/types d'attaque et alertes r?centes visibles. |
| 1:50 - 2:30 | Alertes | Ouvrir **Alertes**. Montrer une alerte, la marquer comme lue (ou "tout marquer lu"). | Le statut/compteur d'alertes non lues se met ? jour. |
| 2:30 - 3:00 | Historique | Ouvrir **Historique**. Montrer les filtres (type/label/date) et la pagination. | La liste des d?tections correspond aux analyses effectu?es. |
| 3:00 - 3:25 | Fichier invalide | Revenir ? **Analyse** et soumettre un fichier invalide (ex. `tests/data/demo_invalide.csv` ou `pas_un_csv.txt`). | Message d'erreur clair c?t? interface (requ?te refus?e, pas de crash serveur). |
| 3:25 - 4:00 | Export du rapport | Depuis l'?cran de r?sultat, cliquer sur **Exporter le rapport**. | Le rapport est t?l?charg? (contenu : fichier, date, flux, normaux, attaques, r?partition par type, s?v?rit? max). |

## Points ? verbaliser
- Le mod?le est un CNN-1D pr?-entra?n? sur CICIDS2017 (pas entra?n? par nous).
- L'analyse porte sur des fichiers CSV de flux (pas de capture temps r?el).
- Les erreurs d'entr?e (CSV vide/invalide) sont g?r?es proprement par l'API.
