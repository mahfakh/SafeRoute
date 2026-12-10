"""Export GeoPackage layers, historical weather stats, and ML model to dashboard_data.js.

Uses only the Python standard library (sqlite3, struct, math, json) so it runs
without requiring GDAL/OGR or ArcGIS Pro conda environments.
"""
import json
import math
import sqlite3
import struct
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GPKG = ROOT.parent / "SafeRoute_Tunis_Ariana_Flood_Roads.gpkg"
MODEL_PATH = ROOT / "synthetic_baseline_model.json"
OUT_JS = ROOT / "dashboard_data.js"


def utm32n_to_wgs84(easting: float, northing: float) -> tuple[float, float]:
    """Convert EPSG:32632 (WGS 84 / UTM zone 32N) coordinates to (lon, lat) in degrees."""
    a = 6378137.0
    f = 1.0 / 298.257223563
    e2 = f * (2.0 - f)
    e_prime2 = e2 / (1.0 - e2)
    k0 = 0.9996
    lon0 = math.radians(9.0)  # Central meridian for UTM zone 32

    x = easting - 500000.0
    y = northing
    m = y / k0
    mu = m / (a * (1.0 - e2 / 4.0 - 3.0 * e2**2 / 64.0 - 5.0 * e2**3 / 256.0))

    e1 = (1.0 - math.sqrt(1.0 - e2)) / (1.0 + math.sqrt(1.0 - e2))
    j1 = 3.0 * e1 / 2.0 - 27.0 * e1**3 / 32.0
    j2 = 21.0 * e1**2 / 16.0 - 55.0 * e1**4 / 32.0
    j3 = 151.0 * e1**3 / 96.0
    j4 = 1097.0 * e1**4 / 512.0

    fp = mu + j1 * math.sin(2.0 * mu) + j2 * math.sin(4.0 * mu) + j3 * math.sin(6.0 * mu) + j4 * math.sin(8.0 * mu)

    sin_fp = math.sin(fp)
    cos_fp = math.cos(fp)
    tan_fp = math.tan(fp)

    c1 = e_prime2 * cos_fp**2
    t1 = tan_fp**2
    r1 = a * (1.0 - e2) / ((1.0 - e2 * sin_fp**2) ** 1.5)
    n1 = a / math.sqrt(1.0 - e2 * sin_fp**2)
    d = x / (n1 * k0)

    lat = fp - (n1 * tan_fp / r1) * (
        d**2 / 2.0
        - (5.0 + 3.0 * t1 + 10.0 * c1 - 4.0 * c1**2 - 9.0 * e_prime2) * d**4 / 24.0
        + (61.0 + 90.0 * t1 + 298.0 * c1 + 45.0 * t1**2 - 252.0 * e_prime2 - 3.0 * c1**2) * d**6 / 720.0
    )
    lon = lon0 + (
        d
        - (1.0 + 2.0 * t1 + c1) * d**3 / 6.0
        + (5.0 - 2.0 * c1 + 28.0 * t1 - 3.0 * c1**2 + 8.0 * e_prime2 + 24.0 * t1**2) * d**5 / 120.0
    ) / cos_fp

    return round(math.degrees(lon), 5), round(math.degrees(lat), 5)


def _strip_gpkg_header(blob: bytes) -> tuple[bytes, int]:
    """Return (blob, wkb_offset) after skipping the GeoPackage binary header."""
    if blob[:2] != b"GP":
        raise ValueError("Not a GeoPackage geometry blob")
    flags = blob[3]
    env_type = (flags >> 1) & 0x07
    env_sizes = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}
    offset = 8 + env_sizes[env_type]
    return blob, offset


def _read_wkb_coords(buf: bytes, pos: int, endian: str, count: int, has_z: bool, has_m: bool) -> tuple[list[tuple[float, float]], int]:
    dims = 2 + int(has_z) + int(has_m)
    fmt = endian + ("d" * dims)
    step = 8 * dims
    pts = []
    for _ in range(count):
        vals = struct.unpack_from(fmt, buf, pos)
        pts.append((vals[0], vals[1]))
        pos += step
    return pts, pos


def _parse_wkb(buf: bytes, pos: int) -> tuple[str, list, int]:
    endian = "<" if buf[pos] == 1 else ">"
    raw_type = struct.unpack_from(endian + "I", buf, pos + 1)[0]
    pos += 5

    # Handle ISO WKB Z/M encoding (1000, 2000, 3000) and EWKB flags
    has_z = bool((raw_type & 0x80000000) or (1000 <= (raw_type % 10000) < 2000) or (3000 <= (raw_type % 10000) < 4000))
    has_m = bool((raw_type & 0x40000000) or (2000 <= (raw_type % 10000) < 4000))
    base_type = (raw_type & 0x0FFFFFFF) % 1000

    if base_type == 1:  # Point
        pts, pos = _read_wkb_coords(buf, pos, endian, 1, has_z, has_m)
        return "Point", pts[0], pos
    if base_type == 2:  # LineString
        n = struct.unpack_from(endian + "I", buf, pos)[0]
        pos += 4
        pts, pos = _read_wkb_coords(buf, pos, endian, n, has_z, has_m)
        return "LineString", pts, pos
    if base_type == 3:  # Polygon
        n_rings = struct.unpack_from(endian + "I", buf, pos)[0]
        pos += 4
        rings = []
        for _ in range(n_rings):
            n_pts = struct.unpack_from(endian + "I", buf, pos)[0]
            pos += 4
            pts, pos = _read_wkb_coords(buf, pos, endian, n_pts, has_z, has_m)
            rings.append(pts)
        return "Polygon", rings, pos
    if base_type in (4, 5, 6):  # MultiPoint, MultiLineString, MultiPolygon
        n_parts = struct.unpack_from(endian + "I", buf, pos)[0]
        pos += 4
        parts = []
        for _ in range(n_parts):
            _, geom, pos = _parse_wkb(buf, pos)
            parts.append(geom)
        names = {4: "MultiPoint", 5: "MultiLineString", 6: "MultiPolygon"}
        return names[base_type], parts, pos
    raise ValueError(f"Unsupported WKB type: {raw_type}")


def parse_gpkg_geom(blob: bytes) -> tuple[str, list]:
    buf, offset = _strip_gpkg_header(blob)
    gtype, coords, _ = _parse_wkb(buf, offset)
    return gtype, coords


def simplify_line(pts: list[tuple[float, float]], max_pts: int = 16) -> list[list[float]]:
    if len(pts) <= max_pts:
        return [[round(x, 5), round(y, 5)] for x, y in pts]
    step = (len(pts) - 1) / (max_pts - 1)
    sampled = [pts[round(i * step)] for i in range(max_pts - 1)] + [pts[-1]]
    return [[round(x, 5), round(y, 5)] for x, y in sampled]


def haversine_m(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    """Fast approximate distance in meters between two WGS84 points."""
    rlat1, rlat2 = math.radians(lat1), math.radians(lat2)
    dlat = rlat2 - rlat1
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(rlat1) * math.cos(rlat2) * math.sin(dlon / 2) ** 2
    return 6371000.0 * 2 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))


def export_all() -> dict:
    if not GPKG.exists():
        raise FileNotFoundError(f"GeoPackage not found: {GPKG}")
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"ML model not found: {MODEL_PATH}")

    conn = sqlite3.connect(str(GPKG))
    conn.row_factory = sqlite3.Row

    # 1. Weather grid + historical stats (2018-2025)
    places = []
    daily_by_grid = defaultdict(list)
    for row in conn.execute(
        "SELECT grid_id, date, precipitation_mm, temperature_max_c, wind_speed_max_kmh "
        "FROM weather_daily ORDER BY grid_id, date"
    ):
        daily_by_grid[row["grid_id"]].append(
            (
                str(row["date"])[:10],
                float(row["precipitation_mm"] or 0.0),
                float(row["temperature_max_c"] or 0.0),
                float(row["wind_speed_max_kmh"] or 0.0),
            )
        )

    for row in conn.execute("SELECT grid_id, area_names, grid_lat, grid_lon, elevation_m FROM weather_grid ORDER BY grid_id"):
        gid = row["grid_id"]
        series = daily_by_grid.get(gid, [])
        rain_10 = sum(1 for _, p, _, _ in series if p >= 10.0)
        rain_25 = sum(1 for _, p, _, _ in series if p >= 25.0)
        max_24h = max((p for _, p, _, _ in series), default=0.0)

        max_72h = 0.0
        for i in range(len(series)):
            s72 = sum(series[k][1] for k in range(max(0, i - 2), i + 1))
            if s72 > max_72h:
                max_72h = s72

        monthly_sum = defaultdict(float)
        years_set = set()
        for dt, p, _, _ in series:
            years_set.add(dt[:4])
            monthly_sum[int(dt[5:7])] += p
        n_years = max(1, len(years_set))
        monthly_avg = [round(monthly_sum[m] / n_years, 1) for m in range(1, 13)]

        top_events = sorted(series, key=lambda x: x[1], reverse=True)[:5]
        places.append(
            {
                "grid_id": gid,
                "name": row["area_names"] or gid,
                "lat": round(float(row["grid_lat"]), 5),
                "lon": round(float(row["grid_lon"]), 5),
                "elevation_m": round(float(row["elevation_m"] or 0.0), 1),
                "history": {
                    "days_count": len(series),
                    "rain_days_10mm": rain_10,
                    "rain_days_25mm": rain_25,
                    "max_24h_mm": round(max_24h, 1),
                    "max_72h_mm": round(max_72h, 1),
                    "monthly_avg_mm": monthly_avg,
                    "top_events": [{"date": d, "rain_mm": round(p, 1)} for d, p, _, _ in top_events],
                },
            }
        )

    # 2. Load water_legacy points for dist_water calculation (Etape 2.4)
    water_pts = []
    for row in conn.execute("SELECT geom FROM water_legacy"):
        gtype, geom = parse_gpkg_geom(row["geom"])
        pts_list = [geom] if gtype == "LineString" else (geom if gtype == "MultiLineString" else [])
        for part in pts_list:
            step = max(1, len(part) // 6)
            for x, y in part[::step]:
                water_pts.append((x, y))

    # 3. Top exposed road segments across all 4 zones
    exposed_roads = []
    seen_uids = set()
    # Fetch top 220 per grid_id so every zone (Tunis, Ariana, Manouba, Ben Arous) is well represented
    for p in places:
        gid = p["grid_id"]
        sql = """
            SELECT
                r.road_uid, r.name, r.fclass, r.maxspeed, r.geom,
                e.road_length_m, e.mapped_flood_fraction, e.max_depth_m,
                e.mean_depth_when_flooded_m, e.max_depth_class,
                rw.grid_id
            FROM road_rp50_exposure e
            JOIN roads_legacy r ON e.road_uid = r.road_uid
            JOIN road_weather_grid rw ON e.road_uid = rw.road_uid
            WHERE rw.grid_id = ?
              AND e.max_depth_m > 0
              AND r.fclass NOT IN ('residential', 'unclassified', 'footway', 'path', 'cycleway', 'steps', 'pedestrian', 'track', 'service')
            ORDER BY (e.max_depth_m * (0.4 + e.mapped_flood_fraction)) DESC, e.road_length_m DESC
            LIMIT 220
        """
        for row in conn.execute(sql, (gid,)):
            uid = int(row["road_uid"])
            if uid in seen_uids:
                continue
            seen_uids.add(uid)
            gtype, geom = parse_gpkg_geom(row["geom"])
            paths = []
            if gtype == "LineString":
                paths = [simplify_line(geom)]
            elif gtype == "MultiLineString":
                for part in geom[:3]:
                    if part:
                        paths.append(simplify_line(part))
            if not paths:
                continue
            mid = paths[0][len(paths[0]) // 2]
            dist_water = min((haversine_m(mid[0], mid[1], wx, wy) for wx, wy in water_pts), default=0.0)
            exposed_roads.append(
                {
                    "uid": uid,
                    "name": (row["name"] or "").strip() or f"Tronçon #{uid}",
                    "fclass": row["fclass"] or "road",
                    "grid_id": row["grid_id"],
                    "len_m": round(float(row["road_length_m"] or 0.0), 1),
                    "depth_m": round(float(row["max_depth_m"] or 0.0), 3),
                    "frac": round(float(row["mapped_flood_fraction"] or 0.0), 4),
                    "dclass": row["max_depth_class"] or "",
                    "dist_water": round(dist_water, 1),
                    "mid": mid,
                    "paths": paths,
                }
            )

    # 3. Simplified RP50 Hazard Zones (EPSG:32632 -> WGS84)
    hazard_zones = []
    hz_sql = """
        SELECT fid, geom, depth_class, depth_label, area_m2
        FROM hazard_rp50_zones
        WHERE area_m2 >= 5000
        ORDER BY area_m2 DESC
        LIMIT 320
    """
    for row in conn.execute(hz_sql):
        gtype, geom = parse_gpkg_geom(row["geom"])
        poly_rings = []
        if gtype == "Polygon" and geom:
            outer = geom[0]
            if len(outer) > 24:
                step = max(1, len(outer) // 24)
                outer = outer[::step] + [outer[0]]
            poly_rings.append([list(utm32n_to_wgs84(x, y)) for x, y in outer])
        elif gtype == "MultiPolygon" and geom:
            for poly in geom[:2]:
                if poly and poly[0]:
                    outer = poly[0]
                    if len(outer) > 24:
                        step = max(1, len(outer) // 24)
                        outer = outer[::step] + [outer[0]]
                    poly_rings.append([list(utm32n_to_wgs84(x, y)) for x, y in outer])
        if not poly_rings:
            continue
        hazard_zones.append(
            {
                "id": int(row["fid"]),
                "dclass": row["depth_class"] or "",
                "label": row["depth_label"] or "",
                "area_m2": round(float(row["area_m2"] or 0.0)),
                "rings": poly_rings,
            }
        )

    # 4. Facilities (353 équipements) attached to nearest exposed road (Etape 2.5)
    facilities = []
    for row in conn.execute("SELECT fid, geom, fclass, name FROM facilities"):
        gtype, geom = parse_gpkg_geom(row["geom"])
        pt = geom if gtype == "Point" else (geom[0] if gtype == "MultiPoint" and geom else None)
        if not pt:
            continue
        fx, fy = round(pt[0], 5), round(pt[1], 5)
        nearest_uid = None
        nearest_dist = 1e9
        for r in exposed_roads:
            d = haversine_m(fx, fy, r["mid"][0], r["mid"][1])
            if d < nearest_dist:
                nearest_dist = d
                nearest_uid = r["uid"]
        facilities.append(
            {
                "id": int(row["fid"]),
                "name": (row["name"] or "").strip() or (row["fclass"] or "Équipement"),
                "fclass": row["fclass"] or "facility",
                "lon": fx,
                "lat": fy,
                "road_uid": nearest_uid,
                "dist_road_m": round(nearest_dist, 1),
            }
        )

    # 5. Study area boundaries (Tunis & Ariana)
    study_areas = []
    for row in conn.execute("SELECT NAME_1, geom FROM study_area"):
        gtype, geom = parse_gpkg_geom(row["geom"])
        rings = []
        if gtype == "Polygon" and geom:
            rings.append(simplify_line(geom[0], 45))
        elif gtype == "MultiPolygon" and geom:
            for poly in geom[:2]:
                if poly and poly[0]:
                    rings.append(simplify_line(poly[0], 45))
        if rings:
            study_areas.append({"name": row["NAME_1"] or "Zone d'étude", "rings": rings})

    conn.close()

    ml_model = json.loads(MODEL_PATH.read_text(encoding="utf-8"))

    payload = {
        "arcgis": {
            "portalUrl": "https://supcom.maps.arcgis.com",
            "webMapId": "7a5696851f49435fb6dc97256584b069",
            "roadSegmentsUrl": "https://services-eu1.arcgis.com/Vx1BvPxWQ9O0WzWh/arcgis/rest/services/SafeRoute_road_segments/FeatureServer/4",
            "surveyFormUrl": "https://survey123.arcgis.com/share/fe09e26588494eb18e461f6c4e2f00ad?portalUrl=https://supcom.maps.arcgis.com",
            "surveyLayerUrl": "https://services-eu1.arcgis.com/Vx1BvPxWQ9O0WzWh/arcgis/rest/services/survey123_fe09e26588494eb18e461f6c4e2f00ad_form/FeatureServer/0",
        },
        "places": places,
        "ml_model": ml_model,
        "exposed_roads": exposed_roads,
        "hazard_zones": hazard_zones,
        "facilities": facilities,
        "study_areas": study_areas,
    }

    js_text = "window.SAFEROUTE_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    OUT_JS.write_text(js_text, encoding="utf-8")
    print(
        f"Exported {OUT_JS.name}: {OUT_JS.stat().st_size:,} bytes | "
        f"{len(places)} zones | {len(exposed_roads)} exposed roads | {len(hazard_zones)} hazard polygons | "
        f"{len(facilities)} facilities | {len(study_areas)} study areas"
    )
    return payload


if __name__ == "__main__":
    export_all()
