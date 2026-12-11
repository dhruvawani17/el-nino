# El Niño Risk Intelligence

An AI-powered **agro-climate, food-security, and public-health risk intelligence platform** for India. Trained on **46 years (1981–2026)** of calibrated multi-sector records across **40 Indian states and agro-climatic sub-regions** (**1,840 records**), the platform models how El Niño–Southern Oscillation (ENSO) shocks propagate across **monsoon rainfall → crop yields & losses → child malnutrition, food security, and infant mortality** to produce a composite risk score (`0–100`), interactive geospatial maps, what-if simulations, early warnings, and **3-year post-El Niño forecasts (2027–2029)**.

Built with **React 19 + TypeScript + Vite + Tailwind CSS v4** on the frontend and a lightweight, **Vercel-compatible Python serverless API** (`scikit-learn` + `pandas` + `numpy`) with optional **Groq LLM** multi-sector policy synthesis.

---

## Table of Contents

- [Key Features & Modules](#key-features--modules)
- [System Architecture](#system-architecture)
- [Directory Structure](#directory-structure)
- [Dataset & Feature Schema](#dataset--feature-schema)
- [Machine Learning Model & Evaluation](#machine-learning-model--evaluation)
- [REST API Reference](#rest-api-reference)
- [Local Development Setup](#local-development-setup)
- [Testing & Verification](#testing--verification)
- [Deploying to Vercel](#deploying-to-vercel)
- [Research Paper Figures & Reproducibility](#research-paper-figures--reproducibility)

---

## Key Features & Modules

The application provides 7 integrated views accessible from the navigation bar and synced via hash-based URL deep-linking (`#map`, `#analysis?region=Bihar`, `#forecast?region=Bihar`, etc.):

1. **Home Landing (`HeroSection.tsx`)**
   - Entry portal linking directly to the India Risk Map, 3-Year Outlook, and Risk Analysis workbench.
2. **India Geospatial Risk Map (`IndiaMapPage.tsx`, `src/components/map/`)**
   - Interactive Albers Equal Area SVG choropleth map covering **37 Indian states & union territories** mapped to the 40 model regions (`src/data/indiaMapData.ts`).
   - Switch across **7 live metrics**: Composite Risk Score, Monsoon Rainfall Deficit, Drought Severity Index, Agricultural Economic Loss, Child Malnutrition Rate, Food Insecurity, and Infant Mortality Rate (IMR).
   - **Historical Year Explorer (1981–2026)**: Interactive year slider plus quick-jump presets for major ENSO events (`1997 Super El Niño`, `2009 Drought`, `2015–16 El Niño`, `2023 El Niño`, `2026 Baseline`).
   - **State Deep-Dive Dossier Drawer**: Clicking any state opens a 3-tab dossier (*Overview & Radar*, *10-Year Trends*, *Early Warning & Advisory*) with direct links to Analysis and 3-Year Forecast.
   - **Exports**: Copy a formatted Markdown national risk briefing or download the State Vulnerability Ranking as **CSV**.
3. **Regional Risk Analysis (`AnalysisPage.tsx`, `DecisionProcess.tsx`)**
   - Automatically evaluates the selected state's latest baseline and renders an animated **Risk Gauge**, an **8-axis Risk Radar Chart**, **per-prediction local feature attributions**, domain breakdowns, and a **46-year historical risk trend**.
   - **Interactive ML Decision Process Modal**: Visualizes the 6-stage ML pipeline, decision-tree split traversal for the current inputs, global feature importances, and model performance metrics.
4. **3-Year AI Predictive Horizon (2027–2029) (`ForecastPage.tsx`)**
   - Projects year-by-year risk trajectories from the **2026 Active El Niño baseline** through **2027, 2028, and 2029** under **3 selectable ENSO scenarios**:
     - `la_nina_rebound` — *La Niña Rebound* (2027 decay → 2028 monsoon rebound → 2029 neutral)
     - `neutral_equilibrium` — *ENSO-Neutral* (gradual normalization to baseline)
     - `prolonged_el_nino` — *Prolonged El Niño* (persistent warm anomaly and delayed recovery)
   - Interactive **4-Year Multi-Sector Trajectory Curve** switching between *Risk Score*, *Rainfall Dev %*, *Crop Production*, and *Infant Mortality*.
   - **Multi-Sector Executive & Policy Synthesis**: Uses Groq LLMs when `GROQ_API_KEY` is configured, with a deterministic, metric-driven fallback engine when offline or unconfigured.
   - Export the 2026–2029 projection table as **CSV**.
5. **What-If Scenario Simulator (`ScenarioPage.tsx`)**
   - Initializes sliders to any selected state's 2026 baseline and recalculates risk score deltas in real time as climate, crop, or nutrition indicators are adjusted.
6. **Multi-Region Comparison (`ComparisonPage.tsx`)**
   - Compares 2–6 regions side by side with ranked risk bars and top contributing factors.
7. **Early Warning System (`EarlyWarningPage.tsx`)**
   - Scans all 40 regions against an adjustable risk threshold (`0–100`) across reference years (`2026`, `2023`, `2015`, `2009`, `1997`) and highlights primary risk drivers.

---

## System Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│  Frontend (React 19 + TypeScript + Vite 8 + Tailwind CSS v4)         │
│  src/App.tsx (Hash Routing) · src/api.ts (API Client + Fallbacks)    │
└───────────────────────────────┬──────────────────────────────────────┘
                                │ /api/* (Vite proxy -> :8000 locally,
                                │         Vercel routes -> api/index.py)
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│  Vercel Serverless Python API (api/index.py)                         │
│  BaseHTTPRequestHandler · Cold-start model & CSV loader              │
│  ├─ Local Attribution Engine (baseline-perturbation via numpy)       │
│  ├─ 3-Year Scenario Simulator + (region, scenario) LRU Cache         │
│  └─ Groq LLM Client (optional GROQ_API_KEY) + Deterministic Fallback │
└───────────────────────────────┬──────────────────────────────────────┘
                                │ reads
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│  Bundled Model & Data Artifacts (api/model/ & public/model/)         │
│  model.pkl (GradientBoostingRegressor) · full.csv · meta.json        │
└──────────────────────────────────────────────────────────────────────┘
```

- **Offline Resilience**: `src/api.ts` includes calibrated client-side fallbacks backed by `src/data/regionalRiskData.ts` so every page remains functional even if the API is unreachable.
- **Vercel Bundle Compatibility**: `api/requirements.txt` contains only `numpy`, `pandas`, and `scikit-learn` (no heavy native extensions like `shap`/`numba`/`torch`), keeping the serverless function well within Vercel's Python bundle limits.

---

## Directory Structure

```text
el-nino/
├── api/
│   ├── index.py                # Vercel serverless Python API handler (/api/*)
│   ├── serve_local.py          # Local HTTP server wrapper on port 8000
│   ├── dev_server.py           # Uvicorn wrapper for local development
│   ├── requirements.txt        # Minimal Vercel Python deps (numpy, pandas, scikit-learn)
│   └── model/
│       ├── full.csv            # Verified 1,840-row dataset (40 regions × 46 years)
│       ├── model.pkl           # Serialized GradientBoostingRegressor + LabelEncoder
│       ├── meta.json           # Regions, feature names, descriptions, and groups
│       └── metrics.json        # Evaluation metrics (R², MAE, RMSE, splits)
├── src/
│   ├── App.tsx                 # Top-level navigation and hash URL routing
│   ├── api.ts                  # Typed API client + client-side fallbacks
│   ├── components/
│   │   ├── HeroSection.tsx     # Landing page
│   │   ├── IndiaMapPage.tsx    # Geospatial Risk Hub, Historical Year Slider, CSV export
│   │   ├── AnalysisPage.tsx    # Regional risk workbench & 46-year trend chart
│   │   ├── DecisionProcess.tsx # ML pipeline, tree traversal, feature importance modal
│   │   ├── ForecastPage.tsx    # 3-year horizon (2027–2029), scenarios, trajectory curves
│   │   ├── ScenarioPage.tsx    # What-if simulator
│   │   ├── ComparisonPage.tsx  # Multi-region ranking & comparison
│   │   ├── EarlyWarningPage.tsx# Threshold-based regional alert scanner
│   │   ├── charts/             # RiskGauge, RadarChart, AnimatedNumber, PipelineViz
│   │   └── map/                # IndiaRiskMap, IndiaMapTooltip, StateDossierDrawer, NationalOverviewBanner
│   └── data/
│       ├── indiaMapData.ts     # 37 SVG state/UT geometries & crop/zone metadata
│       └── regionalRiskData.ts # Bundled 2026 baseline, scenarios & 10-yr histories
├── public/model/               # Static mirror of model artifacts
├── scripts/
│   ├── build_verified_dataset.py # Empirical dataset builder (NFHS-5, SRS, DES, IMD, NOAA)
│   ├── train.py                # Trains GradientBoostingRegressor and syncs artifacts
│   ├── generate_india_map_data.py
│   └── generate_regional_data.py
├── backend/                    # Standalone FastAPI prototype (non-Vercel reference)
├── tests/
│   └── test_api.py             # End-to-end API handler & trajectory unit tests
├── make_figures.py             # Generates IEEE paper figures & CSV tables
├── paper_figures/              # Exported PDF/PNG figures and audit CSVs
├── figures_report.md           # Detailed experimental audit & benchmark report
├── figure_snippets.tex         # LaTeX figure snippets for paper inclusion
├── vercel.json                 # Vercel Python + static-build deployment config
├── vite.config.ts              # Vite config with /api -> http://localhost:8000 proxy
└── package.json                # Scripts: dev, build, preview, train
```

---

## Dataset & Feature Schema

The primary dataset ([api/model/full.csv](api/model/full.csv)) contains **1,840 complete rows** with **0 missing values** and **0 duplicate region–year pairs**, spanning **40 Indian regions** across **46 years (1981–2026)**.

### Calibrated Official Data Sources (`scripts/build_verified_dataset.py`)
1. **NFHS-5 (2019–21) / MoHFW / IIPS Mumbai**: State child stunting (%) and underweight/malnutrition (%).
2. **SRS Bulletin (2020–22) / Registrar General of India & NFHS-5**: Infant Mortality Rate (IMR per 1,000 live births).
3. **Ministry of Agriculture & Farmers Welfare (DES / UPAg 2021–23)**: State foodgrain yield (tons/ha).
4. **Ministry of Jal Shakti / Central Water Commission**: Net irrigated area / irrigation coverage (%).
5. **India Meteorological Department (IMD)**: State monsoon rainfall departures during El Niño / La Niña events.
6. **NOAA Climate Prediction Center (CPC)**: Oceanic Niño Index (ONI, 1981–2026).

### Model Features (12 Domain Features + `region_enc`, `year`)

| Domain Group | Feature Key | Display Name |
| :--- | :--- | :--- |
| **Climate** | `oni_value` | El Niño / ONI Index |
| **Climate** | `rainfall_deviation` | Rainfall Deviation |
| **Climate** | `temperature_anomaly` | Temperature Anomaly |
| **Climate** | `drought_index` | Drought Severity Index |
| **Agriculture** | `crop_production_index` | Crop Production Index |
| **Agriculture** | `crop_yield_tons_ha` | Crop Yield (tons/ha) |
| **Agriculture** | `agricultural_loss_pct` | Agricultural Loss (%) |
| **Agriculture** | `irrigation_coverage_pct` | Irrigation Coverage (%) |
| **Health & Food Security** | `malnutrition_pct` | Child Malnutrition (%) |
| **Health & Food Security** | `food_security_index` | Food Security Index |
| **Health & Food Security** | `infant_mortality_rate` | Infant Mortality (per 1000) |
| **Health & Food Security** | `stunting_pct` | Child Stunting (%) |

---

## Machine Learning Model & Evaluation

- **Estimator**: `sklearn.ensemble.GradientBoostingRegressor` (`n_estimators=250`, `max_depth=6`, `learning_rate=0.08`, `subsample=0.85`, `loss="squared_error"`, `random_state=42`) trained via `scripts/train.py`.
- **Deployed Model Metrics** ([api/model/metrics.json](api/model/metrics.json), 80/20 split: `1,472` train / `368` test):
  - **$R^2$**: `0.993`
  - **MAE**: `0.791`
  - **RMSE**: `1.077`
- **Chronological Evaluation (Train 1981–2015 / Test 2016–2026)** (from [figures_report.md](figures_report.md)):
  - **Gradient Boosting**: MAE = `0.736`, RMSE = `1.007`, $R^2$ = `0.993`
  - **Ridge ($\alpha=1$) Baseline**: MAE = `0.781`, RMSE = `0.987`, $R^2$ = `0.993`
  - **Mean Baseline**: MAE = `9.348`, RMSE = `11.872`, $R^2$ = `-0.007`
- **Top Global Feature Importances (Stored `model.pkl`)**:
  1. `food_security_index` (`0.5889`)
  2. `drought_index` (`0.2171`)
  3. `rainfall_deviation` (`0.0915`)
  4. `agricultural_loss_pct` (`0.0386`)
  5. `malnutrition_pct` (`0.0258`)
- **Per-Prediction Local Explanations**: On every `/api/predict` call, `api/index.py` perturbs each active feature to its dataset median and measures the resulting risk-score delta (`impact`), returning region-specific factor rankings without requiring external explainer libraries.

---

## REST API Reference

All endpoints are served from `/api/*` by [api/index.py](api/index.py).

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/regions` | Returns all 40 regions with average risk score, risk category, and year count. |
| `GET` | `/api/region/{region}/history` | Returns the 46-year (`1981–2026`) time series for a specific region. |
| `GET` | `/api/year-snapshot?year=YYYY` | Returns all 40 regions' metrics and ONI value for any historical year (`1981–2026`). |
| `GET` | `/api/features` | Returns feature names, human-readable descriptions, and domain groupings. |
| `GET` | `/api/model/metrics` | Returns training/test metrics from the deployed model. |
| `GET` | `/api/feature-importance` | Returns global feature importances alongside model metrics. |
| `GET` | `/api/dataset/stats` | Returns total records (`1,840`), region count (`40`), and `year_range`. |
| `POST` | `/api/predict` | Body: `{ "region": "Bihar", "year": 2026, ...overrides }`. Returns predicted score, category, confidence, local attributions, and grouped contributions. |
| `POST` | `/api/scenario` | Body: `{ "base_input": {...}, "modifications": {...} }`. Returns baseline vs. modified risk, `score_delta`, `delta_direction`, and change list. |
| `POST` | `/api/compare` | Body: `{ "regions": ["Bihar", "Punjab"], "year": 2026 }`. Returns ranked comparison across regions for the given year. |
| `POST` | `/api/early-warning` | Body: `{ "threshold": 35, "year": 2026 }`. Returns all regions exceeding the threshold sorted by risk score. |
| `GET`/`POST` | `/api/forecast-3yr` | Params/Body: `{ "region": "Bihar", "scenario": "la_nina_rebound" \| "neutral_equilibrium" \| "prolonged_el_nino" }`. Returns 2026 baseline, 2027–2029 ML projections, and Groq LLM / fallback policy synthesis. |

### Optional Environment Variables
- `GROQ_API_KEY`: Enables live LLM policy synthesis in `/api/forecast-3yr` (models tried in order: `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b`). If omitted or unreachable, the API seamlessly returns a structured metric-driven fallback briefing.

---

## Local Development Setup

### Prerequisites
- **Node.js** (v18+ recommended) & `npm`
- **Python 3.10+**

### 1. Install Dependencies
```bash
npm install
pip install -r api/requirements.txt
```

### 2. Run Backend & Frontend (Two Terminals)
Start the local Python API server on port `8000`:
```bash
python3 api/serve_local.py 8000
```

Start the Vite frontend dev server on port `5173` (proxies `/api/*` to `http://localhost:8000`):
```bash
npm run dev
```

Open **`http://localhost:5173/`** in your browser.

### 3. Rebuild Dataset or Retrain Model (Optional)
```bash
# Rebuild calibrated dataset (only if modifying source profiles)
python3 scripts/build_verified_dataset.py

# Retrain GradientBoostingRegressor and sync api/model/ + public/model/
npm run train
```

---

## Testing & Verification

```bash
# Run Python API unit & HTTP endpoint tests
python3 -m unittest tests/test_api.py -v

# Type-check TypeScript
npx tsc --noEmit

# Run Oxlint static analysis
npx oxlint src/

# Verify production build
npm run build
```

---

## Deploying to Vercel

This repository is pre-configured for one-step deployment on Vercel via [vercel.json](vercel.json):
- `api/index.py` is deployed using `@vercel/python` and serves all `/api/(.*)` routes.
- `package.json` is built using `@vercel/static-build` (`distDir: "dist"`), with `vite build` output served for all other routes.
- Model artifacts (`api/model/model.pkl`, `full.csv`, `meta.json`, `metrics.json`) are committed directly inside `api/model/` so cold starts require zero external storage fetches.

### Deployment Steps
1. Push the repository to GitHub/GitLab/Bitbucket and import it into Vercel (or run `vercel --prod`).
2. *(Optional)* In **Vercel Project Settings → Environment Variables**, add `GROQ_API_KEY` to enable live LLM synthesis on `/api/forecast-3yr`.
3. Deploy — Vercel automatically builds `dist/` and mounts `/api/index.py`.

---

## Research Paper Figures & Reproducibility

To regenerate all IEEE-formatted figures, CSV data tables, and LaTeX snippets in `paper_figures/`:

```bash
python3 make_figures.py
```

See [figures_report.md](figures_report.md) for the full experimental audit (random vs. chronological evaluation protocols, regional RMSE bounds, and scenario simulation values) and [figure_snippets.tex](figure_snippets.tex) for ready-to-use LaTeX figure blocks.
