# SafeRoute Tunis–Ariana — tableau de bord utilisateur

Ouvrir `index.html` dans Edge ou un autre navigateur. La page est conçue pour les utilisateurs du groupe SafeRoute Tunis. Une connexion Internet est nécessaire pour la météo et les services ArcGIS Online.

## Ce que voit l’utilisateur

- Les conditions météo courantes et les précipitations prévues sur 24 heures pour l’une des zones proposées.
- Un bouton qui ouvre dans ArcGIS Online la Web Map enregistrée « SafeRoute Tunis — carte des routes » (item `7a5696851f49435fb6dc97256584b069`), qui contient la couche `SafeRoute_road_segments_2`.
- Un bouton pour déclarer un incident à l’aide du formulaire Survey123 existant. Le formulaire recueille lieu, type d’incident, gravité, possibilité de passage, photo, date et commentaire.

Le dashboard n’affiche pas les jeux de données synthétiques, scripts, URL techniques de services ni indices de risque de démonstration. Il ne prétend pas prédire les inondations ou les fermetures.

## Accès ArcGIS

La nouvelle Web Map est enregistrée dans le compte SUPCOM9 STUDENT et partagée avec le groupe SafeRoute Tunis uniquement. Le bouton l’ouvre dans Map Viewer; les membres doivent se connecter avec leur compte ArcGIS. ArcGIS bloque l’intégration iframe d’une carte de groupe et propose de la rendre publique. Le partage n’a pas été élargi. Le formulaire Survey123 est aussi ouvert au clic; il n’est pas placé dans une iframe, car Esri exige que les enquêtes intégrées soient partagées publiquement. Ainsi, le partage des cartes et des signalements géolocalisés/photos reste limité au groupe.

## Météo

Le panneau consulte Open-Meteo au chargement et quand l’utilisateur change de zone ou clique sur « Actualiser la météo ». Les valeurs sont des sorties de modèles météo, pas des observations d’un pluviomètre local ni une prévision d’inondation. L’API gratuite sans clé est destinée à un usage non commercial, avec attribution CC BY 4.0 : [documentation](https://open-meteo.com/en/docs) · [conditions](https://open-meteo.com/en/terms).

## Fichiers de démonstration machine learning

Les fichiers `synthetic_training_data.csv`, `generate_synthetic_training_data.py`, `train_synthetic_baseline.py` et `synthetic_baseline_model.json` sont des artefacts de démonstration destinés à l’équipe technique. Les labels et mesures sont synthétiques et ne sont pas présentés aux utilisateurs du dashboard.

Pour régénérer la page, lancer `build_dashboard.py` avec l’environnement Python d’ArcGIS Pro.
