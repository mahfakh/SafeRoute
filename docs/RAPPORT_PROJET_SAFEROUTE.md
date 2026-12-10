# Rapport Technique de Projet — SafeRoute Tunis–Ariana

**Détection du Risque d'Inondation Routière et Recommandation d'Itinéraires par SIG, Météo Temps Réel, Machine Learning et Crowdsourcing**

---

## Table des Matières

1. [Résumé Exécutif](#1-résumé-exécutif)
2. [Chapitre 1 — Contexte, Problématique et Zone d'Étude](#2-chapitre-1--contexte-problématique-et-zone-détude)
3. [Chapitre 2 — Architecture SIG et Données Multi-Sources](#3-chapitre-2--architecture-sig-et-données-multi-sources)
4. [Chapitre 3 — Modélisation Machine Learning](#4-chapitre-3--modélisation-machine-learning)
5. [Chapitre 4 — Conception du Dashboard et Intégration de l'API Map](#5-chapitre-4--conception-du-dashboard-et-intégration-de-lapi-map)
6. [Chapitre 5 — Validation, Limites et Perspectives](#6-chapitre-5--validation-limites-et-perspectives)

---

## 1. Résumé Exécutif

Les épisodes de pluies intenses dans le Grand Tunis provoquent régulièrement des accumulations d'eau sur les axes routiers, des coupures de circulation et des risques pour les usagers. Le projet **SafeRoute Tunis–Ariana** propose une solution SIG décisionnelle unifiée combinant :

- **L'analyse géospatiale historique** : 43 858 tronçons routiers OpenStreetMap croisés avec la carte d'aléa fluvial JRC à période de retour 50 ans (RP50, résolution 90 m).
- **La météorologie en temps réel et historique** : interrogation en direct de l'API Open-Meteo (température, vent, pluie actuelle, prévision 24 h et cumul 72 h) adossée à 8 années d'archives journalières (`2018–2025`, soit 2 922 jours par station).
- **L'intelligence artificielle (Machine Learning)** : un modèle de régression logistique binaire à 7 variables exécuté en temps réel côté client pour évaluer la probabilité de risque sur chaque tronçon exposé et formuler des recommandations d'itinéraires.
- **La participation citoyenne (Crowdsourcing)** : intégration du formulaire **ArcGIS Survey123** et ajout interactif d'incidents géolocalisés directement sur la carte.
- **L'écosystème ArcGIS** : utilisation d'**ArcGIS Maps SDK for JavaScript 5.2** et connexion directe aux couches publiées sur **ArcGIS Online** (`supcom.maps.arcgis.com`).

---

## 2. Chapitre 1 — Contexte, Problématique et Zone d'Étude

### 2.1 Problématique

Lors d'événements pluvieux soudains en milieu urbain et périurbain, l'information routière est souvent fragmentée :
- Les prévisions météo restent globales et ne traduisent pas l'impact local sur une rue donnée.
- Les cartes d'aléa hydrologique sont statiques et ne tiennent pas compte des précipitations en cours.
- Les signalements d'usagers sur le terrain ne sont pas corrélés à un modèle prédictif ni affichés sur une carte décisionnelle unique.

L'objectif de **SafeRoute Tunis–Ariana** est de fusionner ces quatre dimensions dans un tableau de bord cartographique clair, réactif et orienté vers l'aide à la décision.

### 2.2 Zone d'Étude

Le périmètre couvre le **Grand Tunis** à travers 4 zones météo et routières issues de la couche `weather_grid` du GeoPackage :

| Code Grille | Zone | Latitude | Longitude | Épisode 24 h Max (2018–2025) |
| :--- | :--- | :---: | :---: | :---: |
| `W01` | **Tunis** | `36.8014` | `10.17083` | `42.3 mm` (`2021-04-23`) |
| `W02` | **Ariana** | `36.8717` | `10.18421` | `48.4 mm` (`2024-10-18`) |
| `W03` | **Manouba** | `36.8014` | `10.05256` | — |
| `W04` | **Ben Arous** | `36.73111` | `10.27559` | `52.0 mm` (`2021-04-23`) |

---

## 3. Chapitre 2 — Architecture SIG et Données Multi-Sources

### 3.1 Base Géospatiale Locale (`SafeRoute_Tunis_Ariana_Flood_Roads.gpkg`)

La base GeoPackage (~30,5 Mo) centralise les couches vectorielles et tabulaires suivantes :

- **`roads_legacy`** (43 858 entités, `EPSG:4326`) : réseau routier issu du paquet `SafeRoute_Tunis_phase1dali.ppkx` (attributs OSM : `road_uid`, `osm_id`, `fclass`, `name`, `maxspeed`, `Shape_Length`).
- **`hazard_rp50_zones`** (6 814 polygones, `EPSG:32632` UTM Zone 32N) : zones d'aléa fluvial RP50 dérivées du raster `SafeRoute_Tunis_Ariana_hazard_depth_rp50_90m.tif` et classées par tranche de profondeur (`<=0,3 m`, `0,3–1 m`, `1–2 m`, `>2 m`).
- **`road_rp50_exposure`** (43 858 lignes) : croisement spatial entre chaque tronçon et le raster RP50 (échantillonnage tous les 30 m maximum) fournissant `max_depth_m`, `mapped_flood_fraction` et `road_length_m`. Sur l'ensemble du réseau, **4 555 tronçons** présentent une exposition non nulle (`max_depth_m > 0`).
- **`weather_grid`** (4 points) & **`weather_daily`** (11 688 lignes, du `2018-01-01` au `2025-12-31`) : séries météorologiques journalières (précipitations, température maximale, vitesse maximale du vent).
- **`road_weather_grid`** (43 858 lignes) : table de jointure associant chaque `road_uid` à son point météo le plus proche.

### 3.2 Ressources Publiées sur ArcGIS Online (`supcom.maps.arcgis.com`)

L'inspection du portail ArcGIS Online du groupe **SafeRoute Tunis** a permis d'inventorier les éléments suivants :

- **Web Map `SafeRoute Tunis — carte des routes`** (`7a5696851f49435fb6dc97256584b069`) : carte de référence du groupe intégrant le fond topographique et les segments routiers.
- **Feature Layer `SafeRoute_road_segments_2`** (`e7ba50d0648e47bca10ef4480a62467e`) : 10 590 entités contenant des indicateurs topographiques et hydrologiques (`Altitude minimale (m)`, `Pente moyenne (°)`, `Flux d'eau (log)`, `Score de risque (0 à 1)` *sans modèle ML*).
- **Formulaire Survey123 `Enquête sans titre`** (`fe09e26588494eb18e461f6c4e2f00ad`) & **Feature Layer `Enquête sans titre_form`** (`8ed07dcb9d1a42aa9ce642bf191f5cdc`) : collecte de terrain structurée (`What is happening?`, `Severity`, `Can cars pass?`, `Time`, `Comment`, `Attachments`).

### 3.3 Pipeline d'Extraction Autonome (`export_data.py`)

Afin de garantir un fonctionnement fluide sans dépendance lourde (GDAL/OGR ou ArcGIS Pro), un extracteur en **Python standard pur** (`sqlite3`, `struct`, `math`, `json`) a été développé :
1. Lecture des géométries binaires GeoPackage (`GP` header + WKB `LineString`/`MultiLineString`/`Polygon`/`MultiPolygon`).
2. Reprojection analytique inverse **UTM Zone 32N (`EPSG:32632`) → WGS84 (`EPSG:4326`)** pour les polygones d'aléa RP50.
3. Sélection des **497 tronçons les plus exposés** répartis sur les 4 zones (`W01`–`W04`) et des **320 plus grands polygones RP50** (`>= 5 000 m²`).
4. Calcul des statistiques historiques 2018–2025 par zone (moyennes mensuelles, jours ≥ 10 mm / ≥ 25 mm, records 24 h / 72 h, top 5 épisodes pluvieux).
5. Génération du bundle JavaScript `dashboard_data.js` (~344 Ko), compatible à la fois en `http://` et en `file://`.

---

## 4. Chapitre 3 — Modélisation Machine Learning

### 4.1 Formulation et Jeu d'Entraînement

En l'absence d'un historique labellisé de fermetures réelles de routes dans la source initiale, une *baseline* supervisée a été construite :
- **Génération (`generate_synthetic_training_data.py`)** : 80 000 échantillons croisant l'historique météo `weather_daily`, des scénarios perturbés de pluie 24 h / 72 h et les caractéristiques d'exposition RP50 des routes (`synthetic_training_data.csv`).
- **Variable cible** : `synthetic_flood_proxy_label` générée selon la règle transparente `SYNTHETIC_RULE_v1`.
- **Découpage temporel** : 64 000 lignes d'entraînement (80 %) et 16 000 lignes de test (20 %) après le `2024-05-29`.

### 4.2 Algorithme : Régression Logistique Binaire

Le script `train_synthetic_baseline.py` implémente une régression logistique avec standardisation *z-score* (moyenne $\mu_j$, écart-type $\sigma_j$), régularisation L2 ($\lambda = 0.001$), et descente de gradient par mini-lots (`batch = 128`, `epochs = 16`, `lr = 0.035`).

La probabilité de risque estimée pour un tronçon $i$ est donnée par :

$$P(\text{risque}_i = 1 \mid x_i) = \sigma\left(b + \sum_{j=1}^{7} w_j \cdot \frac{x_{i,j} - \mu_j}{\sigma_j}\right)$$

### 4.3 Paramètres Appris et Poids des Variables

| Variable (`feature`) | Moyenne ($\mu$) | Écart-type ($\sigma$) | Poids ($w$) | Rôle |
| :--- | :---: | :---: | :---: | :--- |
| `rp50_max_depth_m` | `0.169` | `0.592` | **`+1.1550`** | Aléa hydrologique structurel |
| `precipitation_24h_scenario_mm` | `5.396` | `7.838` | **`+0.7395`** | Intensité pluviale court terme |
| `precipitation_72h_scenario_mm` | `12.408` | `15.937` | **`+0.5745`** | Saturation des sols / cumul 72 h |
| `road_exposure_fraction` | `0.088` | `0.275` | **`+0.1868`** | Proportion de la route en zone inondable |
| `wind_speed_max_kmh` | `18.940` | `6.162` | `-0.0166` | Paramètre météo secondaire |
| `temperature_max_c` | `24.811` | `7.563` | `-0.0067` | Paramètre météo secondaire |
| `road_length_m` | `160.926` | `284.217` | `-0.0051` | Longueur du segment |
| *Biais (`bias`)* | — | — | **`-5.5065`** | Ordonnée à l'origine |

### 4.4 Évaluation sur le Jeu de Test Synthétique

- **Exactitude (`Accuracy`)** : `98.84 %`
- **Précision (`Precision`)** : `87.04 %`
- **Rappel (`Recall`)** : `70.60 %`

> **Limitation méthodologique** : Ces métriques mesurent la capacité du modèle à reproduire la règle synthétique `SYNTHETIC_RULE_v1`. Elles ne constituent pas une validation sur des inondations réelles observées tant que des labels terrain ne sont pas intégrés.

---

## 5. Chapitre 4 — Conception du Dashboard et Intégration de l'API Map

### 5.1 Intégration d'ArcGIS Maps SDK for JavaScript 5.2

Le dashboard (`index.html`, généré par `build_dashboard.py`) charge le SDK ArcGIS 5.2 en module ES (`<script type="module">`) et instancie :
- Une vue cartographique `MapView` avec basculement dynamique de fond de carte (`OpenStreetMap`, `Sombre`, `Satellite`, `Topographie`).
- Quatre couches `GraphicsLayer` locales immédiatement opérationnelles (sans blocage d'authentification) :
  1. **Routes Exposées (ML)** : polylignes colorées en temps réel selon 4 classes de probabilité (`< 25%` vert, `25–50%` ambre, `50–75%` orange, `≥ 75%` rouge).
  2. **Zones Aléa RP50** : polygones translucides avec popup de profondeur et surface.
  3. **Stations Météo** : marqueurs des 4 points de grille avec record historique.
  4. **Signalements Citoyens** : marqueurs en losange rouge alimentés par Survey123 et par clic direct sur la carte.
- Un connecteur **ArcGIS Online** (`FeatureLayer`) permettant d'ajouter la couche distante `SafeRoute_road_segments_2` et de synchroniser les entités `Survey123` après authentification sur `supcom.maps.arcgis.com`.

### 5.2 Moteur de Recommandations Intelligentes SafeRoute

Plutôt qu'un simple simulateur passif, l'onglet principal **Modèle ML & Routes** intègre un moteur de recommandations temps réel qui synthétise :
- **Le statut global de circulation de la zone** (*Conditions Normales*, *Vigilance*, *Alerte Élevée*).
- **L'axe le plus sensible / à éviter** (plus fort risque ML et profondeur RP50).
- **Un axe alternatif recommandé** parmi les axes principaux (`primary`, `secondary`, `tertiary`, `trunk`, `motorway`) présentant un risque ML faible (`< 25%`), avec zoom direct sur la carte au clic (**« Voir »**).
- **Les mesures préventives** liées au cumul de pluie 72 h et au nombre de signalements citoyens actifs.

### 5.3 Visualisation Météo & Signalements

- **Onglet Météo & Historique** : graphique Canvas 2D des précipitations horaires sur 24 h (Open-Meteo), statistiques climatiques 2018–2025, histogramme mensuel et liste des 5 épisodes pluvieux extrêmes.
- **Onglet Signalements** : accès direct au formulaire Survey123, bouton de synchronisation des entités ArcGIS Online, et formulaire rapide permettant de déposer un signalement local ou par clic sur la carte.

---

## 6. Chapitre 5 — Validation, Correction du Roadmap et Perspectives

### 6.1 Bilan de Correction par rapport au Roadmap (Avancement Actualisé)

Toutes les étapes initialement marquées *À finaliser*, *Sauté* ou *À faire* dans le suivi du 4 décembre 2026 ont été traitées dans le dashboard et le pipeline :

| Étape | Écart initial constaté | Correction apportée | Statut actualisé |
| :--- | :--- | :--- | :--- |
| **2.4** | `NEAR_DIST` non renommé en `dist_water` | Calcul et export de `dist_water` (en mètres vers `water_legacy`) dans `export_data.py` et affichage dans les popups | **Fait** |
| **2.5** | Rattachement des 353 équipements sauté | Rattachement de chaque équipement (`facilities`) au tronçon exposé le plus proche + KPI *Équipements à risque (≤ 250 m)* + couche sur la carte | **Fait** |
| **3.1–3.4** | Survey123, signalements simulés et pluie à faire | Formulaire Survey123 (`fe09e26588494eb18e461f6c4e2f00ad`) intégré, bouton de chargement de signalements de démo + météo Open-Meteo temps réel | **Fait** |
| **4.1–4.5 & 6** | Modèle ML sauté (`risk_score` seul) | Régression logistique binaire à 7 variables intégrée en temps réel dans le dashboard (`p_blocked`, `at_risk`) | **Fait** |
| **5.1–5.5** | Champs `status`/`p_blocked`/`at_risk` et Dashboard à finaliser | Statuts `Safe / Watch / High risk / Blocked`, limites `study_area`, couches RP50 & équipements, et Dashboard opérationnel complet | **Fait** |
| **7 & 8** | Itinéraires sûrs et démo à faire | Moteur de recommandations SafeRoute (*axe à éviter* + *axe alternatif recommandé* avec zoom carte) | **Fait** |

### 6.2 Validation Fonctionnelle

Le dashboard a été testé sur serveur local (`http://localhost:8765/index.html`) :
- Chargement sans erreur console du SDK ArcGIS Maps 5.2, des tuiles OpenStreetMap, des 320 polygones RP50, des 4 stations météo et des 497 tronçons colorés par le modèle ML.
- Mise à jour dynamique des KPIs, des recommandations et de la liste filtrable des routes lors du changement de zone (`Tunis`, `Ariana`, `Manouba`, `Ben Arous`).
- Zoom cartographique fonctionnel au clic sur une route ou sur une recommandation.

### 6.2 Perspectives d'Évolution

1. **Passage aux données réelles (Phase Opérationnelle)** : collecter les fermetures de routes historiques et les signalements vérifiés via Survey123 pour remplacer les labels `SYNTHETIC_RULE_v1`.
2. **Modèles non-linéaires & Topographie** : entraîner un modèle **Random Forest** ou **XGBoost** combinant les variables météo, RP50 et les attributs topographiques déjà présents dans `SafeRoute_road_segments_2` (altitude minimale, pente moyenne, flux d'eau).
3. **Routage dynamique (ArcGIS Network Analyst)** : calculer automatiquement des itinéraires d'évitement contournant les tronçons classés *Critique* (≥ 75 %) ou signalés fermés.
4. **Alertes automatisées** : notifications push/webhook lorsque la prévision 24 h dépasse un seuil critique (ex. ≥ 30 mm) sur un bassin versant urbain.
