"""Build the SafeRoute Tunis-Ariana Flood Intelligence Dashboard.

Exports GeoPackage layers + ML model via export_data.py and generates index.html
with ArcGIS Maps SDK for JavaScript 5.2, real-time Open-Meteo weather,
historical weather analytics, live ML flood-risk inference, and Survey123 integration.
"""
from pathlib import Path
import export_data

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "index.html"

HTML = r"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="theme-color" content="#0b1220">
  <title>SafeRoute Tunis–Ariana · Flood Intelligence Dashboard</title>
  <link rel="stylesheet" href="https://js.arcgis.com/5.2/esri/themes/dark/main.css">
  <script type="module" src="https://js.arcgis.com/5.2/"></script>
  <script src="dashboard_data.js"></script>
  <style>
    :root {
      --bg: #0b1220;
      --bg-soft: #111a2e;
      --card: #141f35;
      --card-hover: #192640;
      --border: #24334d;
      --ink: #eef4fb;
      --muted: #93a6c2;
      --cyan: #06b6d4;
      --cyan-dim: rgba(6, 182, 212, 0.16);
      --green: #10b981;
      --amber: #f59e0b;
      --orange: #f97316;
      --red: #ef4444;
      --shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
      --radius: 14px;
    }
    * { box-sizing: border-box; }
    html, body { height: 100%; margin: 0; background: var(--bg); color: var(--ink); font: 14px/1.45 Inter, "Segoe UI", system-ui, sans-serif; }
    a { color: var(--cyan); }
    button, select, input { font: inherit; color: inherit; }

    /* Header */
    .topbar {
      display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
      padding: 12px 20px; background: linear-gradient(180deg, #10192d 0%, #0d1526 100%);
      border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 50;
    }
    .brand { display: flex; align-items: center; gap: 12px; }
    .logo {
      width: 40px; height: 40px; border-radius: 11px;
      background: linear-gradient(135deg, #06b6d4, #0284c7);
      display: grid; place-items: center; font-weight: 800; font-size: 19px; color: #fff;
      box-shadow: 0 4px 14px rgba(6, 182, 212, 0.35);
    }
    .brand h1 { margin: 0; font-size: 17px; font-weight: 750; letter-spacing: -0.01em; }
    .brand p { margin: 2px 0 0; font-size: 12px; color: var(--muted); }

    .controls { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
    .control-group {
      display: flex; align-items: center; gap: 8px;
      background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 5px 10px;
    }
    .control-group label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); font-weight: 700; }
    .control-group select {
      background: transparent; border: 0; color: var(--ink); font-weight: 600; outline: none; cursor: pointer;
    }
    .control-group select option { background: #141f35; color: var(--ink); }

    .btn {
      display: inline-flex; align-items: center; gap: 6px; border: 1px solid var(--border);
      background: var(--card); color: var(--ink); border-radius: 10px; padding: 8px 13px;
      font-size: 12.5px; font-weight: 650; cursor: pointer; text-decoration: none; transition: 0.15s ease;
    }
    .btn:hover { background: var(--card-hover); border-color: #364b70; }
    .btn.primary { background: linear-gradient(135deg, #0891b2, #0284c7); border-color: transparent; color: #fff; }
    .btn.primary:hover { filter: brightness(1.08); }
    .btn.accent { background: rgba(245, 158, 11, 0.15); border-color: rgba(245, 158, 11, 0.4); color: #fbbf24; }
    .btn.active-mode { background: var(--cyan-dim); border-color: var(--cyan); color: #67e8f9; }
    .btn.small { padding: 5px 10px; font-size: 11.5px; border-radius: 8px; }

    /* Main Container */
    .shell { max-width: 1640px; margin: 0 auto; padding: 14px 18px 22px; }

    /* KPI Strip */
    .kpi-grid {
      display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin-bottom: 14px;
    }
    .kpi-card {
      background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 13px 15px; box-shadow: var(--shadow); position: relative; overflow: hidden;
    }
    .kpi-card::after {
      content: ""; position: absolute; top: 0; left: 0; right: 0; height: 2px;
      background: linear-gradient(90deg, var(--cyan), transparent); opacity: 0.65;
    }
    .kpi-label { font-size: 11.5px; color: var(--muted); font-weight: 650; text-transform: uppercase; letter-spacing: 0.04em; }
    .kpi-val { font-size: 25px; font-weight: 800; letter-spacing: -0.02em; margin: 4px 0 2px; }
    .kpi-sub { font-size: 11.5px; color: var(--muted); display: flex; align-items: center; gap: 6px; }
    .badge {
      display: inline-flex; align-items: center; padding: 2px 8px; border-radius: 99px;
      font-size: 11px; font-weight: 700;
    }
    .badge.low { background: rgba(16, 185, 129, 0.16); color: #34d399; }
    .badge.mod { background: rgba(245, 158, 11, 0.16); color: #fbbf24; }
    .badge.high { background: rgba(249, 115, 22, 0.18); color: #fb923c; }
    .badge.crit { background: rgba(239, 68, 68, 0.2); color: #f87171; }

    /* Workspace Split */
    .workspace { display: grid; grid-template-columns: 1.55fr 1fr; gap: 14px; align-items: start; }

    /* Map Panel */
    .map-panel {
      background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
      box-shadow: var(--shadow); overflow: hidden; display: flex; flex-direction: column;
    }
    .map-toolbar {
      display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      padding: 10px 14px; border-bottom: 1px solid var(--border); background: #10192d;
    }
    .map-toolbar-left, .map-toolbar-right { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .chip {
      display: inline-flex; align-items: center; gap: 5px; padding: 5px 10px; border-radius: 99px;
      background: #17233b; border: 1px solid var(--border); font-size: 11.5px; font-weight: 600;
      cursor: pointer; user-select: none; transition: 0.15s;
    }
    .chip.on { background: var(--cyan-dim); border-color: var(--cyan); color: #67e8f9; }
    .dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }

    .map-wrap { position: relative; height: 650px; min-height: 460px; background: #09101d; }
    #viewDiv { width: 100%; height: 100%; }

    .map-legend {
      position: absolute; bottom: 14px; left: 14px; z-index: 10;
      background: rgba(15, 23, 42, 0.9); backdrop-filter: blur(8px);
      border: 1px solid var(--border); border-radius: 10px; padding: 9px 12px; font-size: 11.5px;
    }
    .legend-title { font-weight: 700; margin-bottom: 5px; color: var(--ink); }
    .legend-row { display: flex; align-items: center; gap: 7px; color: var(--muted); margin: 3px 0; }
    .legend-line { width: 16px; height: 3px; border-radius: 2px; }
    .legend-box { width: 12px; height: 10px; border-radius: 2px; border: 1px solid rgba(56, 189, 248, 0.7); background: rgba(56, 189, 248, 0.25); }

    .map-status {
      padding: 8px 14px; font-size: 12px; color: var(--muted); background: #0f172a;
      border-top: 1px solid var(--border); display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap;
    }

    /* Right Intelligence Panel */
    .intel-panel {
      background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
      box-shadow: var(--shadow); overflow: hidden; display: flex; flex-direction: column; height: 742px;
    }
    .tabs {
      display: grid; grid-template-columns: repeat(3, 1fr); background: #10192d; border-bottom: 1px solid var(--border);
    }
    .tab-btn {
      padding: 12px 10px; border: 0; background: transparent; color: var(--muted);
      font-weight: 700; font-size: 12.5px; cursor: pointer; border-bottom: 2px solid transparent; transition: 0.15s;
    }
    .tab-btn:hover { color: var(--ink); }
    .tab-btn.active { color: var(--cyan); border-bottom-color: var(--cyan); background: rgba(6, 182, 212, 0.06); }

    .tab-body { padding: 14px; overflow-y: auto; flex: 1; }
    .tab-pane { display: none; }
    .tab-pane.active { display: block; }

    .subcard {
      background: #10192d; border: 1px solid var(--border); border-radius: 11px; padding: 12px; margin-bottom: 12px;
    }
    .subcard-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 8px; }
    .subcard-head h3 { margin: 0; font-size: 13.5px; font-weight: 750; }
    .muted { color: var(--muted); font-size: 12px; }

    /* Sliders */
    .slider-row { margin: 9px 0; }
    .slider-label { display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 4px; }
    input[type="range"] { width: 100%; accent-color: var(--cyan); cursor: pointer; }
    .preset-row { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }

    /* Feature Importance Bars */
    .feat-row { display: grid; grid-template-columns: 125px 1fr 48px; align-items: center; gap: 8px; margin: 5px 0; font-size: 11.5px; }
    .feat-bar-bg { height: 7px; background: #1c2a44; border-radius: 99px; overflow: hidden; }
    .feat-bar-fill { height: 100%; border-radius: 99px; background: linear-gradient(90deg, #06b6d4, #38bdf8); }

    /* Road List */
    .search-box {
      width: 100%; padding: 8px 10px; border-radius: 8px; border: 1px solid var(--border);
      background: #0b1220; color: var(--ink); font-size: 12.5px; margin-bottom: 8px; outline: none;
    }
    .search-box:focus { border-color: var(--cyan); }
    .road-list { display: flex; flex-direction: column; gap: 7px; max-height: 270px; overflow-y: auto; }
    .road-item {
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      padding: 9px 11px; border-radius: 9px; background: #141f35; border: 1px solid var(--border);
      cursor: pointer; transition: 0.14s;
    }
    .road-item:hover { border-color: var(--cyan); background: #192845; }
    .road-name { font-weight: 650; font-size: 12.5px; }
    .road-meta { font-size: 11px; color: var(--muted); margin-top: 2px; }

    /* Charts */
    .chart-box { width: 100%; height: 150px; display: block; }
    .hist-stats { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-bottom: 10px; }
    .hist-stat { background: #141f35; border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; }
    .hist-stat b { display: block; font-size: 16px; color: var(--ink); }
    .hist-stat span { font-size: 11px; color: var(--muted); }

    .event-row {
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      padding: 7px 0; border-bottom: 1px solid var(--border); font-size: 12px;
    }
    .event-row:last-child { border-bottom: 0; }

    /* Survey / Reports */
    .form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 8px; }
    .form-input {
      width: 100%; padding: 7px 9px; border-radius: 8px; border: 1px solid var(--border);
      background: #0b1220; color: var(--ink); font-size: 12px;
    }
    .report-card {
      padding: 9px 11px; border-radius: 9px; background: #141f35; border: 1px solid var(--border); margin-bottom: 7px;
    }

    @media (max-width: 1120px) {
      .kpi-grid { grid-template-columns: repeat(2, 1fr); }
      .workspace { grid-template-columns: 1fr; }
      .intel-panel { height: auto; }
      .map-wrap { height: 500px; }
    }
    @media (max-width: 600px) {
      .kpi-grid { grid-template-columns: 1fr; }
      .form-grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="logo">SR</div>
      <div>
        <h1>SafeRoute Tunis–Ariana · Flood Intelligence</h1>
        <p>ArcGIS Maps API · Météo Temps Réel · Historique RP50 · Modèle ML &amp; Signalements</p>
      </div>
    </div>
    <div class="controls">
      <div class="control-group">
        <label for="zoneSelect">Zone</label>
        <select id="zoneSelect" aria-label="Choisir la zone"></select>
      </div>
      <button class="btn active-mode" id="btnModeLive" title="Analyse ML en direct via Open-Meteo">ML Temps Réel</button>
      <button class="btn" id="btnRefreshWeather">Actualiser Météo</button>
      <button class="btn accent" id="btnConnectArcGIS">Connecter ArcGIS Online</button>
      <a class="btn primary" id="btnOpenSurvey" href="#" target="_blank" rel="noopener">+ Survey123</a>
    </div>
  </header>

  <main class="shell">
    <!-- KPI Strip -->
    <section class="kpi-grid" aria-label="Indicateurs clés">
      <article class="kpi-card">
        <div class="kpi-label">Météo Actuelle</div>
        <div class="kpi-val" id="kpiTemp">—</div>
        <div class="kpi-sub" id="kpiWind">Vent max — km/h</div>
      </article>
      <article class="kpi-card">
        <div class="kpi-label">Pluie 24h / Cumul 72h</div>
        <div class="kpi-val" id="kpiRain">—</div>
        <div class="kpi-sub" id="kpiRainSource">Open-Meteo (modèle)</div>
      </article>
      <article class="kpi-card">
        <div class="kpi-label">Indice Risque ML (Zone)</div>
        <div class="kpi-val" id="kpiMlAvg">—</div>
        <div class="kpi-sub"><span class="badge low" id="kpiMlBadge">En attente</span> <span id="kpiMlMax">Max —</span></div>
      </article>
      <article class="kpi-card">
        <div class="kpi-label">Tronçons à Risque (≥50%)</div>
        <div class="kpi-val" id="kpiCritCount">—</div>
        <div class="kpi-sub" id="kpiCritSub">Sur 497 tronçons exposés RP50</div>
      </article>
      <article class="kpi-card">
        <div class="kpi-label">Équipements &amp; Signalements</div>
        <div class="kpi-val" id="kpiFacilitiesRisk">0 / 353</div>
        <div class="kpi-sub"><span id="kpiReports">0</span> signalement(s) · Équipements à risque (&le;250m)</div>
      </article>
    </section>

    <!-- Main Workspace -->
    <section class="workspace">
      <!-- Left: Interactive ArcGIS Map -->
      <div class="map-panel">
        <div class="map-toolbar">
          <div class="map-toolbar-left">
            <span class="chip on" id="toggleRoads"><span class="dot" style="background:#06b6d4"></span>Routes ML</span>
            <span class="chip on" id="toggleHazard"><span class="dot" style="background:#38bdf8"></span>Zones Aléa RP50</span>
            <span class="chip on" id="toggleFacilities"><span class="dot" style="background:#a855f7"></span>Équipements (353)</span>
            <span class="chip on" id="toggleStudyArea"><span class="dot" style="background:#94a3b8"></span>Zone d'étude</span>
            <span class="chip on" id="toggleWeather"><span class="dot" style="background:#fbbf24"></span>Stations Météo</span>
            <span class="chip on" id="toggleReports"><span class="dot" style="background:#f87171"></span>Signalements</span>
          </div>
          <div class="map-toolbar-right">
            <select id="basemapSelect" class="btn small" aria-label="Fond de carte">
              <option value="osm">Fond : OpenStreetMap</option>
              <option value="dark-gray-vector">Fond : Sombre</option>
              <option value="hybrid">Fond : Satellite</option>
              <option value="topo-vector">Fond : Topographie</option>
            </select>
            <button class="btn small" id="btnPickReport">📍 Signaler sur carte</button>
          </div>
        </div>
        <div class="map-wrap">
          <div id="viewDiv"></div>
          <div class="map-legend">
            <div class="legend-title">Risque ML d'inondation routière</div>
            <div class="legend-row"><span class="legend-line" style="background:#10b981"></span>Faible (&lt; 25%)</div>
            <div class="legend-row"><span class="legend-line" style="background:#f59e0b"></span>Modéré (25–50%)</div>
            <div class="legend-row"><span class="legend-line" style="background:#f97316"></span>Élevé (50–75%)</div>
            <div class="legend-row"><span class="legend-line" style="background:#ef4444"></span>Critique (≥ 75%)</div>
            <div class="legend-row"><span class="legend-box"></span>Zone Aléa Fluvial RP50</div>
          </div>
        </div>
        <div class="map-status">
          <span id="mapStatusText">Initialisation de l'API ArcGIS Maps SDK 5.2…</span>
          <span id="arcgisAuthStatus">Couches locales actives · ArcGIS Online non connecté</span>
        </div>
      </div>

      <!-- Right: Intelligence Panel -->
      <aside class="intel-panel">
        <div class="tabs">
          <button class="tab-btn active" data-tab="ml">Modèle ML &amp; Routes</button>
          <button class="tab-btn" data-tab="weather">Météo &amp; Historique</button>
          <button class="tab-btn" data-tab="reports">Signalements</button>
        </div>
        <div class="tab-body">
          <!-- TAB 1: ML & Recommendations -->
          <div class="tab-pane active" id="tab-ml">
            <div class="subcard">
              <div class="subcard-head">
                <h3>Recommandations SafeRoute (ML Temps Réel)</h3>
                <span class="badge low" id="mlModeTag">Analyse en direct</span>
              </div>
              <div id="recoSummary" style="margin-bottom:10px;padding:10px 12px;border-radius:9px;background:#141f35;border:1px solid var(--border);">
                <div style="font-weight:750;font-size:13px;margin-bottom:3px;" id="recoHeadline">Analyse des conditions en cours…</div>
                <div class="muted" id="recoDesc">Combinaison météo Open-Meteo, aléa RP50, modèle ML et signalements citoyens.</div>
              </div>
              <div id="recoList" style="display:flex;flex-direction:column;gap:7px;"></div>
            </div>

            <div class="subcard">
              <div class="subcard-head">
                <h3>Poids des Facteurs (Modèle ML)</h3>
                <span class="muted">Impact normalisé</span>
              </div>
              <div id="featureImportance"></div>
            </div>

            <div class="subcard">
              <div class="subcard-head">
                <h3>Routes les Plus Exposées (Cliquez pour zoomer)</h3>
                <span class="muted" id="roadListCount">0</span>
              </div>
              <input type="search" id="roadSearch" class="search-box" placeholder="Rechercher une rue (ex: Habib Bourguiba, Ariana)…">
              <div class="road-list" id="roadList"></div>
            </div>
          </div>

          <!-- TAB 2: Weather & History -->
          <div class="tab-pane" id="tab-weather">
            <div class="subcard">
              <div class="subcard-head">
                <h3>Prévision Horaire · 24h (Open-Meteo)</h3>
                <span class="muted" id="hourlyTotalLabel">—</span>
              </div>
              <canvas id="hourlyChart" class="chart-box" width="420" height="150"></canvas>
            </div>

            <div class="subcard">
              <div class="subcard-head">
                <h3>Historique Météo 2018–2025</h3>
                <span class="muted" id="histZoneName">—</span>
              </div>
              <div class="hist-stats" id="histStats"></div>
              <canvas id="monthlyChart" class="chart-box" width="420" height="140"></canvas>
            </div>

            <div class="subcard">
              <div class="subcard-head">
                <h3>Événements Pluvieux Extrêmes (Rejouer en ML)</h3>
                <span class="muted">2018–2025</span>
              </div>
              <div id="topEventsList"></div>
            </div>
          </div>

          <!-- TAB 3: Citizen Reports -->
          <div class="tab-pane" id="tab-reports">
            <div class="subcard">
              <div class="subcard-head">
                <h3>Intégration Survey123 (ArcGIS Online)</h3>
                <a class="btn small primary" id="surveyLink2" href="#" target="_blank" rel="noopener">Ouvrir Survey123</a>
              </div>
              <p class="muted" style="margin:0 0 8px;">
                Connectez-vous à ArcGIS Online (<code>supcom.maps.arcgis.com</code>) pour synchroniser les signalements de la couche <code>Enquête sans titre_form</code>.
              </p>
              <div style="display:flex;gap:8px;flex-wrap:wrap;">
                <button class="btn small" id="btnSyncSurvey">Synchroniser Survey123</button>
                <button class="btn small accent" id="btnSeedDemoReports">Charger signalements démo (Phase 3.2)</button>
              </div>
            </div>

            <div class="subcard">
              <div class="subcard-head">
                <h3>Signalement Rapide (Test Temps Réel)</h3>
                <span class="muted">Ajoute un point sur la carte</span>
              </div>
              <div class="form-grid">
                <select id="repType" class="form-input">
                  <option value="Route inondée">Route inondée</option>
                  <option value="Route fermée">Route fermée</option>
                  <option value="Accumulation d'eau">Accumulation d'eau</option>
                </select>
                <select id="repSeverity" class="form-input">
                  <option value="Élevée">Gravité : Élevée</option>
                  <option value="Critique">Gravité : Critique</option>
                  <option value="Modérée">Gravité : Modérée</option>
                </select>
              </div>
              <input type="text" id="repComment" class="search-box" placeholder="Lieu / commentaire (ex: Avenue de l'UMA bloquée)…">
              <div style="display:flex;gap:8px;">
                <button class="btn small primary" id="btnAddReportZone">Ajouter dans la zone</button>
                <button class="btn small" id="btnPickReport2">📍 Choisir sur la carte</button>
              </div>
            </div>

            <div class="subcard">
              <div class="subcard-head">
                <h3>Flux des Signalements</h3>
                <span class="muted" id="repFeedCount">0 actif(s)</span>
              </div>
              <div id="reportsFeed"><p class="muted">Aucun signalement enregistré pour le moment.</p></div>
            </div>
          </div>
        </div>
      </aside>
    </section>
  </main>

  <script type="module">
    (function () {
      const DATA = window.SAFEROUTE_DATA;
      if (!DATA) {
        alert("Erreur : dashboard_data.js introuvable. Lancez build_dashboard.py.");
        return;
      }

      const state = {
        zoneIndex: 0,
        mode: "live", // "live" | "sim"
        weather: {
          temp: 18,
          windMax: 15,
          rainNow: 0,
          rain24: 0,
          rain72: 0,
          hourly24: new Array(24).fill(0),
          loaded: false
        },
        sim: { rain24: 0, rain72: 0 },
        reports: [],
        pickingLocation: false,
        mapReady: false,
        layers: {},
        view: null,
        map: null,
        esri: null,
        scoredRoads: []
      };

      // --- Populate Zone Selector & Survey URLs ---
      const zoneSelect = document.getElementById("zoneSelect");
      DATA.places.forEach((p, idx) => {
        const opt = document.createElement("option");
        opt.value = String(idx);
        opt.textContent = `${p.name} (${p.grid_id})`;
        zoneSelect.appendChild(opt);
      });
      document.getElementById("btnOpenSurvey").href = DATA.arcgis.surveyFormUrl;
      document.getElementById("surveyLink2").href = DATA.arcgis.surveyFormUrl;

      // --- ML Inference Engine (Logistic Regression) ---
      const M = DATA.ml_model;
      function sigmoid(z) {
        const clamped = Math.max(-30, Math.min(30, z));
        return 1 / (1 + Math.exp(-clamped));
      }

      function predictRoadRisk(road, r24, r72, tmax, windMax) {
        // Features order: precipitation_24h, precipitation_72h, temperature_max_c, wind_speed_max_kmh, rp50_max_depth_m, road_exposure_fraction, road_length_m
        const x = [r24, r72, tmax, windMax, road.depth_m, road.frac, road.len_m];
        let z = M.bias;
        for (let i = 0; i < x.length; i++) {
          const norm = (x[i] - M.means[i]) / (M.scales[i] || 1);
          z += M.weights[i] * norm;
        }
        return sigmoid(z);
      }

      function riskClass(prob) {
        if (prob >= 0.75) return { label: "Critique", cls: "crit", color: [239, 68, 68, 0.95], hex: "#ef4444", width: 3.5 };
        if (prob >= 0.50) return { label: "Élevé", cls: "high", color: [249, 115, 22, 0.92], hex: "#f97316", width: 2.8 };
        if (prob >= 0.25) return { label: "Modéré", cls: "mod", color: [245, 158, 11, 0.85], hex: "#f59e0b", width: 2.2 };
        return { label: "Faible", cls: "low", color: [16, 185, 129, 0.75], hex: "#10b981", width: 1.7 };
      }

      function getActiveInputs() {
        if (state.mode === "sim") {
          return { r24: state.sim.rain24, r72: state.sim.rain72, tmax: state.weather.temp, wind: state.weather.windMax };
        }
        return { r24: state.weather.rain24, r72: state.weather.rain72, tmax: state.weather.temp, wind: state.weather.windMax };
      }

      function recomputeML() {
        const zone = DATA.places[state.zoneIndex];
        const inp = getActiveInputs();
        const scored = DATA.exposed_roads.map((r) => {
          const prob = predictRoadRisk(r, inp.r24, inp.r72, inp.tmax, inp.wind);
          return { ...r, prob, risk: riskClass(prob) };
        });
        scored.sort((a, b) => b.prob - a.prob);
        state.scoredRoads = scored;

        const zoneRoads = scored.filter((r) => r.grid_id === zone.grid_id);
        const target = zoneRoads.length ? zoneRoads : scored;
        const avg = target.reduce((s, r) => s + r.prob, 0) / Math.max(1, target.length);
        const maxP = target[0] ? target[0].prob : 0;
        const critAll = scored.filter((r) => r.prob >= 0.5).length;

        const avgPct = (avg * 100).toFixed(1) + "%";
        const maxPct = (maxP * 100).toFixed(1) + "%";
        const avgClass = riskClass(avg);
        const zoneCrit = target.filter((r) => r.prob >= 0.5).length;

        document.getElementById("kpiMlAvg").textContent = avgPct;
        const badge = document.getElementById("kpiMlBadge");
        badge.textContent = avgClass.label;
        badge.className = "badge " + avgClass.cls;
        document.getElementById("kpiMlMax").textContent = `Max ${maxPct}`;
        document.getElementById("kpiCritCount").textContent = `${zoneCrit} / ${target.length}`;
        document.getElementById("kpiCritSub").textContent = `Global : ${critAll} / ${scored.length} tronçons (≥50%)`;
        document.getElementById("kpiRain").textContent = `${inp.r24.toFixed(1)} / ${inp.r72.toFixed(1)} mm`;
        document.getElementById("kpiRainSource").textContent = "Open-Meteo (24h prév. / 72h cumul)";

        const modeTag = document.getElementById("mlModeTag");
        modeTag.textContent = avg >= 0.5 ? "Alerte Élevée" : avg >= 0.25 ? "Vigilance" : "Conditions Normales";
        modeTag.className = "badge " + avgClass.cls;

        renderRecommendations(zone, target, avg, maxP, inp);
        renderFacilitiesRisk();
        renderRoadList();
        renderRoadLayer();
        renderFacilitiesLayer();
      }

      function renderFacilitiesRisk() {
        const roadMap = new Map(state.scoredRoads.map((r) => [r.uid, r]));
        let atRisk = 0;
        (DATA.facilities || []).forEach((f) => {
          const r = roadMap.get(f.road_uid);
          if (r && f.dist_road_m <= 250 && r.prob >= 0.25) atRisk += 1;
        });
        const total = (DATA.facilities || []).length;
        document.getElementById("kpiFacilitiesRisk").textContent = `${atRisk} / ${total}`;
      }

      function renderRecommendations(zone, target, avg, maxP, inp) {
        const headlineEl = document.getElementById("recoHeadline");
        const descEl = document.getElementById("recoDesc");
        const listEl = document.getElementById("recoList");

        const critRoads = target.filter((r) => r.prob >= 0.5);
        const safeMainRoads = target.filter(
          (r) => r.prob < 0.25 && ["primary", "secondary", "tertiary", "trunk", "motorway"].includes(r.fclass)
        );
        const topRisk = target[0];
        const safeAlt = safeMainRoads[safeMainRoads.length - 1] || target[target.length - 1];
        const activeReports = state.reports.length;

        if (avg >= 0.5 || inp.r24 >= 35 || activeReports >= 2) {
          headlineEl.textContent = `⚠️ Déplacements déconseillés dans ${zone.name} — Risque élevé`;
          descEl.textContent = `Le modèle ML détecte ${critRoads.length} tronçon(s) critique(s) (max ${(maxP * 100).toFixed(1)}%) avec ${inp.r24.toFixed(1)} mm prévus sur 24h.`;
        } else if (avg >= 0.25 || inp.r24 >= 10 || activeReports === 1) {
          headlineEl.textContent = `⚡ Vigilance modérée à ${zone.name} — Adaptez votre itinéraire`;
          descEl.textContent = `Accumulation possible sur les points bas (RP50). Privilégiez les grands axes dégagés.`;
        } else {
          headlineEl.textContent = `✅ Circulation fluide à ${zone.name} — Risque faible (${(avg * 100).toFixed(1)}%)`;
          descEl.textContent = `Conditions météo stables (${inp.r24.toFixed(1)} mm / 24h). Restez attentif aux zones historiquement exposées RP50.`;
        }

        const recos = [];
        if (topRisk && topRisk.prob >= 0.25) {
          recos.push({
            icon: "🚫",
            title: `Éviter : ${escapeHtml(roadLabel(topRisk))}`,
            detail: `Risque ML ${(topRisk.prob * 100).toFixed(1)}% · Profondeur RP50 ${topRisk.depth_m} m`,
            uid: topRisk.uid
          });
        } else if (topRisk) {
          recos.push({
            icon: "👀",
            title: `Zone la plus sensible : ${escapeHtml(roadLabel(topRisk))}`,
            detail: `Risque actuel faible (${(topRisk.prob * 100).toFixed(1)}%), mais aléa RP50 de ${topRisk.depth_m} m en cas de forte pluie`,
            uid: topRisk.uid
          });
        }

        if (safeAlt) {
          recos.push({
            icon: "🛣️",
            title: `Axe alternatif recommandé : ${escapeHtml(roadLabel(safeAlt))}`,
            detail: `Risque ML faible (${(safeAlt.prob * 100).toFixed(1)}%) · Classe ${safeAlt.fclass}`,
            uid: safeAlt.uid
          });
        }

        if (inp.r24 >= 10 || inp.r72 >= 25) {
          recos.push({
            icon: "🌧️",
            title: "Mesure préventive pluie",
            detail: `Cumul 72h de ${inp.r72.toFixed(1)} mm : évitez les passages souterrains et réduisez votre vitesse.`,
            uid: null
          });
        } else {
          recos.push({
            icon: "📡",
            title: "Veille participative active",
            detail: activeReports
              ? `${activeReports} signalement(s) citoyen(s) actif(s) pris en compte sur la carte.`
              : "Aucun incident signalé : utilisez Survey123 ou la carte si vous observez une chaussée inondée.",
            uid: null
          });
        }

        listEl.innerHTML = recos
          .map(
            (rc) => `<div class="road-item" ${rc.uid ? `data-reco-uid="${rc.uid}"` : 'style="cursor:default"'}>
              <div>
                <div class="road-name">${rc.icon} ${rc.title}</div>
                <div class="road-meta">${rc.detail}</div>
              </div>
              ${rc.uid ? '<span class="badge low">Voir</span>' : ""}
            </div>`
          )
          .join("");

        listEl.querySelectorAll("[data-reco-uid]").forEach((el) => {
          el.addEventListener("click", () => {
            const uid = Number(el.dataset.recoUid);
            const road = state.scoredRoads.find((x) => x.uid === uid);
            if (road) zoomToRoad(road);
          });
        });
      }

      // --- Feature Importance Display ---
      function renderFeatureImportance() {
        const labels = {
          precipitation_24h_scenario_mm: "Pluie 24h (mm)",
          precipitation_72h_scenario_mm: "Cumul 72h (mm)",
          temperature_max_c: "Température max",
          wind_speed_max_kmh: "Vent max",
          rp50_max_depth_m: "Profondeur RP50",
          road_exposure_fraction: "Exposition route",
          road_length_m: "Longueur tronçon"
        };
        const absW = M.weights.map(Math.abs);
        const maxW = Math.max(...absW, 0.01);
        const container = document.getElementById("featureImportance");
        container.innerHTML = M.features
          .map((f, i) => {
            const pct = Math.round((absW[i] / maxW) * 100);
            const sign = M.weights[i] >= 0 ? "+" : "-";
            return `<div class="feat-row">
              <span>${labels[f] || f}</span>
              <div class="feat-bar-bg"><div class="feat-bar-fill" style="width:${pct}%"></div></div>
              <span style="text-align:right;color:var(--muted)">${sign}${absW[i].toFixed(2)}</span>
            </div>`;
          })
          .join("");
      }

      // --- Road List ---
      function renderRoadList() {
        const q = (document.getElementById("roadSearch").value || "").trim().toLowerCase();
        const zone = DATA.places[state.zoneIndex];
        let items = state.scoredRoads;
        if (q) {
          items = items.filter((r) => r.name.toLowerCase().includes(q) || r.fclass.toLowerCase().includes(q));
        } else {
          // Prioritize selected zone first, then top overall
          const zItems = items.filter((r) => r.grid_id === zone.grid_id);
          const otherItems = items.filter((r) => r.grid_id !== zone.grid_id);
          items = [...zItems.slice(0, 30), ...otherItems.slice(0, 20)];
        }
        document.getElementById("roadListCount").textContent = `${items.length} affichées`;
        const list = document.getElementById("roadList");
        list.innerHTML = items
          .slice(0, 50)
          .map(
            (r) => `<div class="road-item" data-uid="${r.uid}">
              <div>
                <div class="road-name">${escapeHtml(r.name)}</div>
                <div class="road-meta">${r.fclass} · ${r.len_m} m · RP50 ${r.depth_m} m · Zone ${r.grid_id}</div>
              </div>
              <span class="badge ${r.risk.cls}">${(r.prob * 100).toFixed(1)}%</span>
            </div>`
          )
          .join("");

        list.querySelectorAll(".road-item").forEach((el) => {
          el.addEventListener("click", () => {
            const uid = Number(el.dataset.uid);
            const road = state.scoredRoads.find((x) => x.uid === uid);
            if (road) zoomToRoad(road);
          });
        });
      }

      function roadLabel(r) {
        return (r.name && r.name.trim()) ? r.name.trim() : `Tronçon #${r.uid}`;
      }

      function escapeHtml(s) {
        return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
      }

      // --- Open-Meteo Live Weather (24h forecast + past 2 days for 72h total) ---
      async function fetchWeather() {
        const zone = DATA.places[state.zoneIndex];
        document.getElementById("kpiRainSource").textContent = "Chargement Open-Meteo…";
        try {
          const url = new URL("https://api.open-meteo.com/v1/forecast");
          url.search = new URLSearchParams({
            latitude: String(zone.lat),
            longitude: String(zone.lon),
            current: "temperature_2m,precipitation,wind_speed_10m",
            hourly: "precipitation",
            daily: "temperature_2m_max,wind_speed_10m_max,precipitation_sum",
            past_days: "2",
            forecast_days: "2",
            timezone: "Africa/Tunis"
          });
          const res = await fetch(url);
          if (!res.ok) throw new Error("API Open-Meteo indisponible");
          const d = await res.json();

          const temp = Number(d.current?.temperature_2m ?? 20);
          const wind = Number(d.current?.wind_speed_10m ?? 12);
          const hourly = (d.hourly?.precipitation || []).map((x) => Number(x) || 0);
          // past_days=2 => index 0..47 are past 48h, index 48..71 are next 24h
          const past48 = hourly.slice(0, 48).reduce((a, b) => a + b, 0);
          const next24Arr = hourly.slice(48, 72);
          const next24 = next24Arr.reduce((a, b) => a + b, 0);
          const rain72 = past48 + next24;

          state.weather = {
            temp,
            windMax: Math.max(wind, ...(d.daily?.wind_speed_10m_max || [wind]).map(Number)),
            rainNow: Number(d.current?.precipitation ?? 0),
            rain24: next24,
            rain72: rain72,
            hourly24: next24Arr.length ? next24Arr : new Array(24).fill(0),
            loaded: true
          };

          document.getElementById("kpiTemp").textContent = `${temp.toFixed(1)} °C`;
          document.getElementById("kpiWind").textContent = `Vent max ${state.weather.windMax.toFixed(0)} km/h · Pluie actu. ${state.weather.rainNow.toFixed(1)} mm`;

          drawHourlyChart();
          recomputeML();
        } catch (err) {
          document.getElementById("kpiRainSource").textContent = "Météo hors-ligne (mode local)";
          recomputeML();
        }
      }

      // --- Charts (Canvas 2D) ---
      function drawBarChart(canvasId, values, labels, color) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        const ctx = canvas.getContext("2d");
        const w = canvas.width;
        const h = canvas.height;
        ctx.clearRect(0, 0, w, h);

        const padL = 28, padR = 10, padT = 14, padB = 22;
        const plotW = w - padL - padR;
        const plotH = h - padT - padB;
        const maxVal = Math.max(5, ...values);

        ctx.strokeStyle = "#24334d";
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(padL, padT + plotH);
        ctx.lineTo(w - padR, padT + plotH);
        ctx.stroke();

        ctx.fillStyle = "#93a6c2";
        ctx.font = "10px Inter, sans-serif";
        ctx.fillText(maxVal.toFixed(0) + "mm", 2, padT + 8);
        ctx.fillText("0", 12, padT + plotH);

        const barW = Math.max(3, plotW / values.length - 3);
        values.forEach((v, i) => {
          const bh = (v / maxVal) * plotH;
          const x = padL + i * (plotW / values.length) + 2;
          const y = padT + plotH - bh;
          ctx.fillStyle = color;
          ctx.fillRect(x, y, barW, bh);
          if (labels[i]) {
            ctx.fillStyle = "#93a6c2";
            ctx.fillText(labels[i], x, h - 6);
          }
        });
      }

      function drawHourlyChart() {
        const vals = state.weather.hourly24;
        const total = vals.reduce((a, b) => a + b, 0);
        document.getElementById("hourlyTotalLabel").textContent = `Total 24h : ${total.toFixed(1)} mm`;
        const labels = vals.map((_, i) => (i % 4 === 0 ? `+${i}h` : ""));
        drawBarChart("hourlyChart", vals, labels, "#06b6d4");
      }

      function renderHistoryTab() {
        const zone = DATA.places[state.zoneIndex];
        const H = zone.history;
        document.getElementById("histZoneName").textContent = `${zone.name} (${H.days_count} jours)`;
        document.getElementById("histStats").innerHTML = `
          <div class="hist-stat"><b>${H.max_24h_mm} mm</b><span>Record pluie 24h</span></div>
          <div class="hist-stat"><b>${H.max_72h_mm} mm</b><span>Record cumul 72h</span></div>
          <div class="hist-stat"><b>${H.rain_days_10mm} j</b><span>Jours ≥ 10 mm</span></div>
          <div class="hist-stat"><b>${H.rain_days_25mm} j</b><span>Jours ≥ 25 mm (forts)</span></div>
        `;
        const months = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"];
        drawBarChart("monthlyChart", H.monthly_avg_mm, months, "#38bdf8");

        const evContainer = document.getElementById("topEventsList");
        evContainer.innerHTML = H.top_events
          .map(
            (ev) => `<div class="event-row">
              <span><b>${ev.date}</b> · ${ev.rain_mm} mm/24h</span>
              <span class="badge ${ev.rain_mm >= 40 ? "crit" : "high"}">Épisode fort</span>
            </div>`
          )
          .join("");
      }

      document.getElementById("btnModeLive").addEventListener("click", fetchWeather);
      document.getElementById("roadSearch").addEventListener("input", renderRoadList);

      // --- Tabs ---
      document.querySelectorAll(".tab-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
          document.querySelectorAll(".tab-pane").forEach((p) => p.classList.remove("active"));
          btn.classList.add("active");
          document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
        });
      });

      // --- Citizen Reports ---
      function addReport(lat, lon, type, severity, comment, source) {
        state.reports.unshift({
          id: Date.now() + Math.random(),
          lat, lon, type, severity,
          comment: comment || "Signalement terrain",
          source: source || "Carte interactive",
          time: new Date().toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" })
        });
        renderReportsUI();
        renderReportsLayer();
        recomputeML();
      }

      function renderReportsUI() {
        document.getElementById("kpiReports").textContent = String(state.reports.length);
        document.getElementById("repFeedCount").textContent = `${state.reports.length} actif(s)`;
        const feed = document.getElementById("reportsFeed");
        if (!state.reports.length) {
          feed.innerHTML = `<p class="muted">Aucun signalement enregistré pour le moment.</p>`;
          return;
        }
        feed.innerHTML = state.reports
          .map(
            (r) => `<div class="report-card">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:3px;">
                <b>${escapeHtml(r.type)}</b>
                <span class="badge ${r.severity === "Critique" ? "crit" : r.severity === "Élevée" ? "high" : "mod"}">${escapeHtml(r.severity)}</span>
              </div>
              <div class="muted">${escapeHtml(r.comment)}</div>
              <div class="muted" style="margin-top:3px;font-size:11px;">${r.source} · ${r.time} · (${r.lat.toFixed(4)}, ${r.lon.toFixed(4)})</div>
            </div>`
          )
          .join("");
      }

      document.getElementById("btnAddReportZone").addEventListener("click", () => {
        const z = DATA.places[state.zoneIndex];
        const jLat = (Math.random() - 0.5) * 0.018;
        const jLon = (Math.random() - 0.5) * 0.018;
        addReport(
          z.lat + jLat,
          z.lon + jLon,
          document.getElementById("repType").value,
          document.getElementById("repSeverity").value,
          document.getElementById("repComment").value || `Zone ${z.name}`,
          "Test local"
        );
        document.getElementById("repComment").value = "";
      });

      function enablePickReport() {
        state.pickingLocation = true;
        document.getElementById("mapStatusText").textContent = "Cliquez sur la carte pour placer un signalement citoyen…";
        document.getElementById("viewDiv").style.cursor = "crosshair";
      }
      document.getElementById("btnPickReport").addEventListener("click", enablePickReport);
      document.getElementById("btnPickReport2").addEventListener("click", enablePickReport);

      // --- ArcGIS Maps SDK 5.2 Initialization ---
      async function waitForArcGIS(timeoutMs = 12000) {
        const start = Date.now();
        while (typeof window.$arcgis === "undefined") {
          if (Date.now() - start > timeoutMs) {
            throw new Error("ArcGIS Maps SDK 5.2 n'a pas fini de charger.");
          }
          await new Promise((r) => setTimeout(r, 100));
        }
        return window.$arcgis;
      }

      async function initArcGISMap() {
        try {
          const arcgis = await waitForArcGIS();
          const [Map, MapView, GraphicsLayer, Graphic, FeatureLayer, WebMap] = await arcgis.import([
            "@arcgis/core/Map.js",
            "@arcgis/core/views/MapView.js",
            "@arcgis/core/layers/GraphicsLayer.js",
            "@arcgis/core/Graphic.js",
            "@arcgis/core/layers/FeatureLayer.js",
            "@arcgis/core/WebMap.js"
          ]);
          state.esri = { Map, MapView, GraphicsLayer, Graphic, FeatureLayer, WebMap };

          const studyAreaLayer = new GraphicsLayer({ title: "Limites Zone d'Étude" });
          const hazardLayer = new GraphicsLayer({ title: "Zones Aléa RP50" });
          const roadLayer = new GraphicsLayer({ title: "Routes Exposées (ML)" });
          const facilityLayer = new GraphicsLayer({ title: "Équipements (353)" });
          const weatherLayer = new GraphicsLayer({ title: "Stations Météo" });
          const reportLayer = new GraphicsLayer({ title: "Signalements Citoyens" });
          state.layers = { studyAreaLayer, hazardLayer, roadLayer, facilityLayer, weatherLayer, reportLayer };

          const map = new Map({
            basemap: "osm",
            layers: [studyAreaLayer, hazardLayer, roadLayer, facilityLayer, weatherLayer, reportLayer]
          });
          state.map = map;

          const z = DATA.places[state.zoneIndex];
          const view = new MapView({
            container: "viewDiv",
            map,
            center: [z.lon, z.lat],
            zoom: 12,
            popup: { dockEnabled: true, dockOptions: { buttonEnabled: false, breakpoint: false } }
          });
          state.view = view;

          await view.when();
          state.mapReady = true;
          document.getElementById("mapStatusText").textContent = "Carte ArcGIS Maps SDK 5.2 prête · Couches RP50, Équipements & ML chargées";

          renderStudyAreaLayer();
          renderHazardLayer();
          renderWeatherStations();
          renderRoadLayer();
          renderFacilitiesLayer();
          renderReportsLayer();

          view.on("click", (evt) => {
            if (!state.pickingLocation) return;
            state.pickingLocation = false;
            document.getElementById("viewDiv").style.cursor = "default";
            const pt = evt.mapPoint;
            if (pt) {
              addReport(
                pt.latitude,
                pt.longitude,
                document.getElementById("repType").value,
                document.getElementById("repSeverity").value,
                document.getElementById("repComment").value || "Signalement sur carte",
                "Clic carte"
              );
              document.getElementById("mapStatusText").textContent = "Signalement ajouté sur la carte.";
            }
          });
        } catch (err) {
          document.getElementById("mapStatusText").textContent = "Erreur ArcGIS Maps SDK : " + (err?.message || err);
        }
      }

      function renderHazardLayer() {
        if (!state.mapReady) return;
        const { Graphic } = state.esri;
        const layer = state.layers.hazardLayer;
        layer.removeAll();
        const graphics = DATA.hazard_zones.map((hz) =>
          new Graphic({
            geometry: { type: "polygon", rings: hz.rings, spatialReference: { wkid: 4326 } },
            symbol: {
              type: "simple-fill",
              color: [56, 189, 248, 0.22],
              outline: { color: [56, 189, 248, 0.65], width: 1 }
            },
            attributes: hz,
            popupTemplate: {
              title: "Zone d'aléa fluvial RP50",
              content: "Classe de profondeur : <b>{label}</b><br>Surface : <b>{area_m2} m²</b>"
            }
          })
        );
        layer.addMany(graphics);
      }

      function renderWeatherStations() {
        if (!state.mapReady) return;
        const { Graphic } = state.esri;
        const layer = state.layers.weatherLayer;
        layer.removeAll();
        const graphics = DATA.places.map((p) =>
          new Graphic({
            geometry: { type: "point", longitude: p.lon, latitude: p.lat },
            symbol: {
              type: "simple-marker",
              color: [251, 191, 36, 0.95],
              size: 11,
              outline: { color: [15, 23, 42, 1], width: 2 }
            },
            attributes: { name: p.name, grid_id: p.grid_id, elev: p.elevation_m, max24: p.history.max_24h_mm },
            popupTemplate: {
              title: "Station Météo · {name} ({grid_id})",
              content: "Altitude : {elev} m<br>Record pluie 24h (2018–2025) : <b>{max24} mm</b>"
            }
          })
        );
        layer.addMany(graphics);
      }

      function renderRoadLayer() {
        if (!state.mapReady || !state.scoredRoads.length) return;
        const { Graphic } = state.esri;
        const layer = state.layers.roadLayer;
        layer.removeAll();
        const graphics = state.scoredRoads.map((r) =>
          new Graphic({
            geometry: { type: "polyline", paths: r.paths, spatialReference: { wkid: 4326 } },
            symbol: {
              type: "simple-line",
              color: r.risk.color,
              width: r.risk.width
            },
            attributes: {
              name: r.name,
              fclass: r.fclass,
              grid_id: r.grid_id,
              len_m: r.len_m,
              depth_m: r.depth_m,
              dist_water: r.dist_water ?? "—",
              frac_pct: (r.frac * 100).toFixed(1),
              prob_pct: (r.prob * 100).toFixed(1),
              level: r.risk.label,
              roadmap_status: r.prob >= 0.75 ? "Blocked" : r.prob >= 0.5 ? "High risk" : r.prob >= 0.25 ? "Watch" : "Safe",
              at_risk: r.prob >= 0.25 ? "Oui" : "Non"
            },
            popupTemplate: {
              title: "{name}",
              content:
                "Statut : <b>{roadmap_status}</b> · Risque ML (p_blocked) : <b>{prob_pct}% ({level})</b><br>" +
                "À risque : <b>{at_risk}</b> · Type : {fclass} · Longueur : {len_m} m<br>" +
                "Profondeur RP50 max : <b>{depth_m} m</b> ({frac_pct}% exposé) · dist_water : <b>{dist_water} m</b>"
            }
          })
        );
        layer.addMany(graphics);
      }

      function renderStudyAreaLayer() {
        if (!state.mapReady || !DATA.study_areas) return;
        const { Graphic } = state.esri;
        const layer = state.layers.studyAreaLayer;
        layer.removeAll();
        const graphics = DATA.study_areas.map((sa) =>
          new Graphic({
            geometry: { type: "polygon", rings: sa.rings, spatialReference: { wkid: 4326 } },
            symbol: {
              type: "simple-fill",
              color: [148, 163, 184, 0.04],
              outline: { color: [148, 163, 184, 0.7], width: 1.5, style: "dash" }
            },
            attributes: { name: sa.name },
            popupTemplate: { title: "Gouvernorat : {name}", content: "Périmètre d'étude SafeRoute Tunis–Ariana" }
          })
        );
        layer.addMany(graphics);
      }

      function renderFacilitiesLayer() {
        if (!state.mapReady || !DATA.facilities) return;
        const { Graphic } = state.esri;
        const layer = state.layers.facilityLayer;
        layer.removeAll();
        const roadMap = new Map(state.scoredRoads.map((r) => [r.uid, r]));
        const graphics = DATA.facilities.map((f) => {
          const r = roadMap.get(f.road_uid);
          const exposed = r && f.dist_road_m <= 250 && r.prob >= 0.25;
          return new Graphic({
            geometry: { type: "point", longitude: f.lon, latitude: f.lat },
            symbol: {
              type: "simple-marker",
              color: exposed ? [249, 115, 22, 0.92] : [168, 85, 247, 0.85],
              size: exposed ? 8 : 6,
              outline: { color: [15, 23, 42, 0.9], width: 1 }
            },
            attributes: {
              name: f.name,
              fclass: f.fclass,
              dist_road_m: f.dist_road_m,
              road_name: r ? r.name : "—",
              road_risk: r ? (r.prob * 100).toFixed(1) + "%" : "—"
            },
            popupTemplate: {
              title: "{name} ({fclass})",
              content: "Route exposée la plus proche : <b>{road_name}</b> ({dist_road_m} m)<br>Risque ML de la route : <b>{road_risk}</b>"
            }
          });
        });
        layer.addMany(graphics);
      }

      function renderReportsLayer() {
        if (!state.mapReady) return;
        const { Graphic } = state.esri;
        const layer = state.layers.reportLayer;
        layer.removeAll();
        const graphics = state.reports.map((r) =>
          new Graphic({
            geometry: { type: "point", longitude: r.lon, latitude: r.lat },
            symbol: {
              type: "simple-marker",
              style: "diamond",
              color: [239, 68, 68, 0.95],
              size: 13,
              outline: { color: [255, 255, 255, 1], width: 1.5 }
            },
            attributes: r,
            popupTemplate: {
              title: "Signalement : {type}",
              content: "Gravité : <b>{severity}</b><br>Commentaire : {comment}<br>Source : {source} ({time})"
            }
          })
        );
        layer.addMany(graphics);
      }

      function zoomToRoad(road) {
        if (!state.mapReady || !road.paths?.[0]?.length) return;
        const mid = road.paths[0][Math.floor(road.paths[0].length / 2)];
        state.view.goTo({ center: mid, zoom: 16 }, { duration: 600 });
      }

      // Layer Toggles & Basemap
      document.getElementById("basemapSelect").addEventListener("change", (e) => {
        if (state.map) state.map.basemap = e.target.value;
      });
      function bindToggle(chipId, layerKey) {
        const el = document.getElementById(chipId);
        el.addEventListener("click", () => {
          const on = el.classList.toggle("on");
          if (state.layers[layerKey]) state.layers[layerKey].visible = on;
        });
      }
      bindToggle("toggleRoads", "roadLayer");
      bindToggle("toggleHazard", "hazardLayer");
      bindToggle("toggleFacilities", "facilityLayer");
      bindToggle("toggleStudyArea", "studyAreaLayer");
      bindToggle("toggleWeather", "weatherLayer");
      bindToggle("toggleReports", "reportLayer");

      document.getElementById("btnSeedDemoReports").addEventListener("click", () => {
        const demos = [
          [36.8065, 10.1815, "Accumulation d'eau", "Élevée", "Avenue Habib Bourguiba — bas-côté inondé"],
          [36.8625, 10.1955, "Route inondée", "Critique", "Ariana Centre — passage difficile"],
          [36.8981, 10.1872, "Route fermée", "Critique", "Raoued / Enkhilet — coupure signalée"],
          [36.8142, 10.0615, "Accumulation d'eau", "Modérée", "Manouba — ralentissement pluie"],
          [36.7485, 10.2381, "Route inondée", "Élevée", "Ben Arous — zone industrielle"]
        ];
        demos.forEach((d) => addReport(d[0], d[1], d[2], d[3], d[4], "Démo Phase 3.2"));
      });

      // Connect ArcGIS Online (Load SafeRoute_road_segments_2 + Survey123 FeatureLayer)
      async function connectArcGISOnline() {
        if (!state.mapReady) return;
        const statusEl = document.getElementById("arcgisAuthStatus");
        statusEl.textContent = "Connexion à supcom.maps.arcgis.com…";
        try {
          const { FeatureLayer } = state.esri;
          const agolRoads = new FeatureLayer({
            url: DATA.arcgis.roadSegmentsUrl,
            title: "ArcGIS Online · SafeRoute_road_segments_2"
          });
          const surveyLayer = new FeatureLayer({
            url: DATA.arcgis.surveyLayerUrl,
            title: "ArcGIS Online · Signalements Survey123"
          });
          state.map.addMany([agolRoads, surveyLayer], 0);
          await agolRoads.load();
          statusEl.textContent = "Connecté à ArcGIS Online (SafeRoute_road_segments_2 + Survey123)";
          syncSurvey123Features(surveyLayer);
        } catch (err) {
          statusEl.textContent = "Accès ArcGIS Online requis (connectez-vous dans la fenêtre ou le groupe SafeRoute Tunis)";
        }
      }

      async function syncSurvey123Features(existingLayer) {
        if (!state.mapReady) return;
        try {
          const { FeatureLayer } = state.esri;
          const layer = existingLayer || new FeatureLayer({ url: DATA.arcgis.surveyLayerUrl });
          const res = await layer.queryFeatures({ where: "1=1", outFields: ["*"], returnGeometry: true });
          if (res.features?.length) {
            res.features.forEach((f) => {
              const a = f.attributes || {};
              if (f.geometry) {
                addReport(
                  f.geometry.latitude || f.geometry.y,
                  f.geometry.longitude || f.geometry.x,
                  a.what_is_happening || a["What is happening?"] || "Signalement Survey123",
                  a.severity || a.Severity || "Élevée",
                  a.comment || a.Comment || "Depuis Survey123",
                  "Survey123 ArcGIS"
                );
              }
            });
          }
          document.getElementById("arcgisAuthStatus").textContent = `Survey123 synchronisé (${res.features?.length || 0} entité(s))`;
        } catch (err) {
          document.getElementById("arcgisAuthStatus").textContent = "Synchronisation Survey123 bloquée (connexion ArcGIS requise)";
        }
      }

      document.getElementById("btnConnectArcGIS").addEventListener("click", connectArcGISOnline);
      document.getElementById("btnSyncSurvey").addEventListener("click", () => syncSurvey123Features());

      // Zone Change & Refresh
      zoneSelect.addEventListener("change", () => {
        state.zoneIndex = Number(zoneSelect.value) || 0;
        const z = DATA.places[state.zoneIndex];
        if (state.mapReady) state.view.goTo({ center: [z.lon, z.lat], zoom: 12 }, { duration: 600 });
        renderHistoryTab();
        fetchWeather();
      });
      document.getElementById("btnRefreshWeather").addEventListener("click", fetchWeather);

      // Boot
      renderFeatureImportance();
      renderHistoryTab();
      recomputeML();
      fetchWeather();
      initArcGISMap();
    })();
  </script>
</body>
</html>
"""


def main() -> None:
    export_data.export_all()
    OUT.write_text(HTML, encoding="utf-8")
    print(f"Generated dashboard: {OUT} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
