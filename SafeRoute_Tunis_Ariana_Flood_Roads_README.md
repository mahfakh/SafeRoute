# SafeRoute — base SIG inondations et routes (Tunis–Ariana)

## Contenu

- `roads_legacy`: tronçons `roads_clip` du paquet ancien fourni (43 858 lignes, réseau OSM). `road_uid` joint cette couche aux tables d’analyse.
- `roads_main_legacy`, `study_area`, `facilities`, `pois_legacy`, `water_legacy`: couches de contexte incluses dans le paquet.
- `SafeRoute_Tunis_Ariana_hazard_depth_rp50_90m.tif` (fichier compagnon): raster de profondeur d’eau modélisée JRC pour le scénario 50 ans, 90 m, EPSG:32632.
- `hazard_rp50_zones`: polygones dérivés par classes de profondeur (<=0,3 m; 0,3–1 m; 1–2 m; >2 m).
- `road_rp50_exposure`: estimation par tronçon de la longueur de ligne dans les cellules RP50 cartographiées; centre de ligne échantillonné au plus tous les 30 m.
- `weather_grid` et `weather_daily`: points météo et valeurs journalières du 1 janvier 2018 au 31 décembre 2025.
- `road_weather_grid`: lie chaque `road_uid` au point météo de grille le plus proche.
- `observed_flood_events`: métadonnées ponctuelles Copernicus EMS EMSR319; l’événement est hors Tunis–Ariana et son polygone n’est pas inclus.
- `source_catalog`, `processing_log`: provenance, méthodes et limites.

## Interprétation et limites

Le raster RP50 est un scénario **modélisé de crue fluviale** à période de retour 50 ans (environ 2 % de probabilité annuelle sous l’interprétation statistique usuelle). Ce n’est pas une observation historique et ce jeu ne modélise pas les inondations pluviales urbaines, les réseaux de drainage ou les submersions côtières. Une cellule sans profondeur cartographiée ne garantit pas l’absence d’inondation. Les métriques par route sont un dépistage spatial approximatif, pas un score de sécurité routière.

Les valeurs météo sont une réanalyse sur grille, pas des mesures de pluviomètres locaux. Chaque route est rattachée au point météo de grille renvoyé le plus proche; la résolution météo ne distingue pas des rues voisines. Les dates utilisent le fuseau `Africa/Tunis`.

Le réseau routier provient du paquet ancien fourni. La couche ArcGIS Online actuelle nécessitait un jeton d’accès et n’a pas été téléchargée; ce réseau n’est donc pas présenté comme une copie de la publication actuelle. Attribution OSM : © OpenStreetMap contributors, ODbL 1.0.

## Sources

- Routes : `SafeRoute_Tunis_phase1dali.ppkx`, résumé du paquet « OSM layers clipped ». [OpenStreetMap copyright](https://www.openstreetmap.org/copyright).
- Aléa fluvial : Baugh et al. (2024), [JRC Global River Flood Hazard Maps](https://doi.org/10.2905/JRC.VD32YWG), copie tuilée JRC GloFAS V2.1.2 utilisée pour l’extraction régionale.
- Météo : [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), endpoint `archive-api.open-meteo.com`.
- Événement : [Copernicus EMS activations API](https://mapping.emergency.copernicus.eu/activations/api/activations/), code EMSR319. L’heure d’activation n’est pas l’heure de début de crue.
