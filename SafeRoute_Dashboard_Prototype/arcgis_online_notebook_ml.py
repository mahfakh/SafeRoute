"""ArcGIS Online Scheduled Notebook (Phase 6) — SafeRoute Tunis-Ariana.

Copiez-collez ce script dans un Notebook ArcGIS Online (supcom.maps.arcgis.com).
Il :
1. Se connecte au portail courant via GIS("home").
2. Lit la météo en temps réel (Open-Meteo) pour Tunis, Ariana, Manouba et Ben Arous.
3. Applique le modèle ML (régression logistique) sur les segments de la couche
   SafeRoute_road_segments_2 (ID: e7ba50d0648e47bca10ef4480a62467e) uniquement.
4. Met à jour les champs de risque/statut dans la couche sans toucher aux autres couches.
"""
import json
import math
import urllib.request
from arcgis.gis import GIS

# --- 1. Paramètres du modèle ML (synthetic_baseline_model.json) ---
MODEL = {
    "means": [5.396005, 12.408356, 24.811163, 18.940141, 0.169272, 0.088192, 160.926234],
    "scales": [7.838296, 15.937186, 7.562857, 6.161638, 0.591989, 0.274747, 284.216847],
    "weights": [0.739531, 0.574453, -0.006685, -0.016600, 1.154969, 0.186768, -0.005112],
    "bias": -5.506457,
}

ZONES = [
    ("W01", 36.8014, 10.17083),
    ("W02", 36.8717, 10.18421),
    ("W03", 36.8014, 10.05256),
    ("W04", 36.73111, 10.27559),
]

ROAD_SEGMENTS_ITEM_ID = "e7ba50d0648e47bca10ef4480a62467e"


def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def fetch_zone_weather(lat: float, lon: float) -> tuple[float, float, float, float]:
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,wind_speed_10m&hourly=precipitation"
        "&daily=temperature_2m_max,wind_speed_10m_max&past_days=2&forecast_days=2&timezone=Africa/Tunis"
    )
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    hourly = [float(x or 0.0) for x in data.get("hourly", {}).get("precipitation", [])]
    past48 = sum(hourly[:48])
    next24 = sum(hourly[48:72])
    rain72 = past48 + next24
    tmax = float(max(data.get("daily", {}).get("temperature_2m_max", [20.0])))
    wmax = float(max(data.get("daily", {}).get("wind_speed_10m_max", [15.0])))
    return next24, rain72, tmax, wmax


def predict_ml(r24: float, r72: float, tmax: float, wmax: float, depth_m: float, frac: float, length_m: float) -> float:
    x = [r24, r72, tmax, wmax, depth_m, frac, length_m]
    z = MODEL["bias"]
    for val, m, s, w in zip(x, MODEL["means"], MODEL["scales"], MODEL["weights"]):
        z += w * ((val - m) / (s or 1.0))
    return sigmoid(z)


def main() -> None:
    gis = GIS("home")
    item = gis.content.get(ROAD_SEGMENTS_ITEM_ID)
    if item is None:
        raise RuntimeError(f"Couche introuvable : {ROAD_SEGMENTS_ITEM_ID}")

    flayer = item.layers[0]
    field_names = {f["name"] for f in flayer.properties.fields}
    print("Champs disponibles :", sorted(field_names))

    # Météo moyenne sur les zones du Grand Tunis
    weather_vals = [fetch_zone_weather(lat, lon) for _, lat, lon in ZONES]
    r24 = sum(w[0] for w in weather_vals) / len(weather_vals)
    r72 = sum(w[1] for w in weather_vals) / len(weather_vals)
    tmax = sum(w[2] for w in weather_vals) / len(weather_vals)
    wmax = sum(w[3] for w in weather_vals) / len(weather_vals)
    print(f"Météo moyenne : pluie24={r24:.1f}mm, pluie72={r72:.1f}mm, tmax={tmax:.1f}C, vent={wmax:.1f}km/h")

    # Lecture des segments par lots
    fset = flayer.query(where="1=1", out_fields="*", return_geometry=False)
    updates = []
    for feat in fset.features:
        attrs = feat.attributes
        # Estimation proxy de l'exposition à partir du score terrain existant si RP50 absent
        base_score = float(attrs.get("risk_score") or 0.0)
        length_m = float(attrs.get("Shape__Length") or 150.0)
        depth_proxy = base_score * 2.0
        frac_proxy = min(1.0, base_score)

        prob = predict_ml(r24, r72, tmax, wmax, depth_proxy, frac_proxy, length_m)
        status = "Blocked" if prob >= 0.75 else ("High risk" if prob >= 0.50 else ("Watch" if prob >= 0.25 else "Safe"))

        upd = {"OBJECTID": attrs["OBJECTID"]}
        if "risk_score" in field_names:
            upd["risk_score"] = round(prob, 4)
        if "Status" in field_names:
            upd["Status"] = status
        if "status" in field_names:
            upd["status"] = status
        if "p_blocked" in field_names:
            upd["p_blocked"] = round(prob, 4)
        updates.append({"attributes": upd})

    # Mise à jour par paquets de 500
    for i in range(0, len(updates), 500):
        flayer.edit_features(updates=updates[i : i + 500])
    print(f"Mis à jour {len(updates)} segments dans SafeRoute_road_segments_2.")


if __name__ == "__main__":
    main()
