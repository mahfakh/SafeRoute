# SafeRoute Tunis–Ariana — Détection des Inondations Routières & Aide à la Décision

![Python](https://img.shields.io/badge/Python-3.10%2B%20(Stdlib)-3776AB?logo=python&logoColor=white)
![ArcGIS](https://img.shields.io/badge/ArcGIS%20Maps%20SDK-5.2-0079C1?logo=esri&logoColor=white)
![Open-Meteo](https://img.shields.io/badge/Météo-Open--Meteo%20API-06B6D4)
![Survey123](https://img.shields.io/badge/Crowdsourcing-ArcGIS%20Survey123-10B981)
![Zone](https://img.shields.io/badge/Zone-Grand%20Tunis%20(TN)-EF4444)

**SafeRoute Tunis–Ariana** est une plateforme SIG (Système d'Information Géographique) et d'intelligence décisionnelle dédiée à la **détection et à l'anticipation du risque d'inondation routière** dans le Grand Tunis (**Tunis, Ariana, Manouba, Ben Arous**).

Le projet combine :
1. **Données géospatiales & aléa fluvial** (réseau routier OSM, zones d'aléa JRC RP50, exposition par tronçon).
2. **Météo en temps réel & historique 2018–2025** (API Open-Meteo : pluie actuelle, prévision 24 h, cumul 72 h, vent, température).
3. **Modèle de Machine Learning** (régression logistique binaire exécutée en temps réel côté navigateur sur les tronçons exposés).
4. **Signalements citoyens en temps réel** (intégration ArcGIS Survey123 + signalement interactif directement sur la carte).
5. **Dashboard opérationnel ArcGIS Maps SDK 5.2** avec moteur de recommandations d'itinéraires.

> 📄 **Rapport complet du projet** : consultez le rapport détaillé multi-chapitres dans [`docs/RAPPORT_PROJET_SAFEROUTE.md`](docs/RAPPORT_PROJET_SAFEROUTE.md).

---

## Architecture du Système

```mermaid
flowchart LR
    A[("GeoPackage SIG<br/>43 858 routes + RP50<br/>Météo 2018-2025")] --> B["export_data.py<br/>(Python Stdlib)"]
    C["synthetic_baseline_model.json<br/>(Régression Logistique)"] --> B
    B --> D["dashboard_data.js<br/>(497 tronçons + 320 zones RP50)"]
    E["Open-Meteo API<br/>(Temps réel 24h / 72h)"] --> F["Dashboard Web<br/>index.html"]
    G["ArcGIS Online<br/>WebMap + Survey123"] --> F
    D --> F
    F --> H["Carte ArcGIS Maps SDK 5.2<br/>+ Recommandations ML"]
```

---

## Fonctionnalités Clés du Dashboard

- **Carte interactive ArcGIS Maps SDK 5.2** :
  - Superposition des **497 tronçons routiers les plus exposés** colorés dynamiquement selon le risque ML (`Faible < 25%`, `Modéré 25–50%`, `Élevé 50–75%`, `Critique ≥ 75%`).
  - Affichage des **320 polygones d'aléa fluvial RP50** et des **4 stations météo** (`W01` Tunis, `W02` Ariana, `W03` Manouba, `W04` Ben Arous).
  - Sélecteur de fonds de carte (`OpenStreetMap`, `Sombre`, `Satellite`, `Topographie`) et popups d'inspection détaillés.
  - Connexion directe à **ArcGIS Online** (`supcom.maps.arcgis.com`) pour charger la couche `SafeRoute_road_segments_2` (10 590 tronçons) et synchroniser les retours **Survey123**.
- **Recommandations Intelligentes SafeRoute (ML Temps Réel)** :
  - Évaluation automatique du niveau d'alerte de la zone sélectionnée.
  - Identification de l'axe le plus sensible à éviter et suggestion d'un **axe principal alternatif** à faible risque avec zoom instantané sur la carte.
  - Graphique des poids des 7 variables du modèle et liste filtrable des routes exposées.
- **Météo Temps Réel & Historique (2018–2025)** :
  - Prévision horaire sur 24 h (Open-Meteo), cumul sur 72 h (`past_days=2` + `24h`), statistiques historiques sur 2 922 jours par zone et top 5 des épisodes pluvieux extrêmes.
- **Signalements Citoyens** :
  - Lien direct vers le formulaire **Survey123**, synchronisation de la couche `Enquête sans titre_form`, et ajout de signalements locaux par simple clic sur la carte.

---

## Modèle Machine Learning

- **Algorithme** : Régression logistique binaire entraînée avec descente de gradient par mini-lots et régularisation L2 (`train_synthetic_baseline.py`).
- **Variables d'entrée (7 features standardisées)** :
  - `rp50_max_depth_m` (poids `+1.1550`)
  - `precipitation_24h_scenario_mm` (poids `+0.7395`)
  - `precipitation_72h_scenario_mm` (poids `+0.5745`)
  - `road_exposure_fraction` (poids `+0.1868`)
  - `wind_speed_max_kmh` (poids `-0.0166`)
  - `temperature_max_c` (poids `-0.0067`)
  - `road_length_m` (poids `-0.0051`)
- **Jeu de données** : 80 000 lignes synthétiques (64 000 entraînement / 16 000 test après le `2024-05-29`).
- **Métriques sur test synthétique** : `Accuracy = 98.84%`, `Precision = 87.04%`, `Recall = 70.60%`.
- **Transparence scientifique** : la cible `synthetic_flood_proxy_label` repose sur une règle synthétique (`SYNTHETIC_RULE_v1`) à titre de *baseline* de démonstration, en attendant l'accumulation de données réelles labellisées de fermetures de routes.

---

## Ressources ArcGIS Online Associées

| Élément | Type | Identifiant / Portée |
| :--- | :--- | :--- |
| **SafeRoute Tunis — carte des routes** | Web Map | `7a5696851f49435fb6dc97256584b069` (`supcom.maps.arcgis.com`) |
| **SafeRoute_road_segments_2** | Feature Layer | `e7ba50d0648e47bca10ef4480a62467e` (10 590 entités) |
| **Enquête sans titre** | Formulaire Survey123 | `fe09e26588494eb18e461f6c4e2f00ad` |
| **Enquête sans titre_form** | Feature Layer | `8ed07dcb9d1a42aa9ce642bf191f5cdc` |
| **SafeRoute_Tunis_phase1dali** | Project Package (`.ppkx`) | `4c378ce644c84a7bb1b833c6b0855893` |

---

## Structure du Dépôt

```text
arcgis/
├── README.md                                  # Documentation principale du dépôt
├── requirements.txt                           # Dépendances Python (stdlib uniquement)
├── .gitignore                                 # Exclusions Git
├── docs/
│   └── RAPPORT_PROJET_SAFEROUTE.md            # Rapport technique complet (multi-chapitres)
├── SafeRoute_Tunis_Ariana_Flood_Roads.gpkg    # Base SIG GeoPackage (routes, RP50, météo 2018-2025)
├── SafeRoute_Tunis_Ariana_hazard_depth_rp50_90m.tif  # Raster aléa fluvial JRC RP50 (90m)
├── SafeRoute_Tunis_Ariana_Flood_Roads_README.md      # Métadonnées et limites du jeu SIG
└── SafeRoute_Dashboard_Prototype/
    ├── build_dashboard.py                     # Génère dashboard_data.js et index.html
    ├── export_data.py                         # Extracteur GeoPackage -> JS (Python stdlib)
    ├── generate_synthetic_training_data.py    # Générateur du dataset ML synthétique
    ├── train_synthetic_baseline.py            # Entraînement de la régression logistique
    ├── synthetic_baseline_model.json          # Paramètres et poids du modèle ML
    ├── synthetic_training_data.csv            # Dataset d'entraînement (80 000 lignes)
    ├── dashboard_data.js                      # Données exportées pour le dashboard
    ├── index.html                             # Dashboard web interactif final
    └── README.md                              # Notes d'utilisation du prototype
```

---

## Installation & Lancement Rapide

Aucune dépendance `pip` externe n'est requise (Python 3.10+ suffit).

1. **Régénérer les données et le dashboard** :
   ```bash
   python SafeRoute_Dashboard_Prototype/build_dashboard.py
   ```
2. **Démarrer un serveur web local** :
   ```bash
   python -m http.server 8765 --directory SafeRoute_Dashboard_Prototype
   ```
3. **Ouvrir dans le navigateur** :
   ```text
   http://localhost:8765/index.html
   ```

*(Optionnel) Pour ré-entraîner le modèle ML baseline :*
```bash
python SafeRoute_Dashboard_Prototype/train_synthetic_baseline.py
```

---

## Déploiement sur GitHub

```bash
git init
git add .
git commit -m "Initial commit: SafeRoute Tunis-Ariana Flood Intelligence Dashboard & ML"
git branch -M main
git remote add origin https://github.com/<votre-utilisateur>/<votre-depot>.git
git push -u origin main
```

> **Note sur la taille des fichiers** : `SafeRoute_Tunis_Ariana_Flood_Roads.gpkg` (~30,5 Mo) et `synthetic_training_data.csv` (~7,4 Mo) sont inférieurs à la limite de 100 Mo par fichier de GitHub et peuvent être poussés directement.

---

## Attributions & Sources

- **Réseau routier** : © OpenStreetMap contributors (ODbL 1.0), extrait du paquet `SafeRoute_Tunis_phase1dali.ppkx`.
- **Aléa fluvial RP50** : Baugh et al. (2024), *JRC Global River Flood Hazard Maps* (GloFAS V2.1.2).
- **Données météo** : [Open-Meteo API](https://open-meteo.com/) (CC BY 4.0).
- **Cartographie & Collecte terrain** : Esri ArcGIS Maps SDK for JavaScript 5.2 & ArcGIS Survey123.
