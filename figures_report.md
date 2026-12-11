# Experimental Audit & Figure Generation Report (Updated: Latest Verified Dataset)

## 1. Environment & Execution Metadata
- **Audit Environment**: The audit environment was Python 3.12.15, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, matplotlib 3.11.2 on macOS arm64.
- **Data Precision**: Default `numpy.float64` across all models and splits.
- **Dataset Used**: The latest verified empirical calibration dataset located at `api/model/full.csv` (1,840 records across 40 regions and 46 years, 1981–2026).
- **Model Artifacts Used**: Evaluated against the repository's active deployment artifacts at `api/model/model.pkl` and `api/model/metrics.json`.

---

## 2. Model Usage Across Figures
- **Figures using the retrained models (scikit-learn 1.8.0, seed 42)**:
  - **Figure 1 (`fig_actual_vs_pred.pdf`)**: Panel (a) uses retrained Random Boosting; panel (b) uses retrained Chronological Boosting; panel (c) uses retrained Chronological Ridge.
  - **Figure 2 (`fig_rmse_by_year.pdf`)**: Compares retrained Chronological Boosting against retrained Chronological Ridge across test years 2016–2026.
  - **Figure 3 (`fig_mean_by_year.pdf`)**: Compares observed mean risk scores with predicted annual means from retrained Chronological Boosting and Ridge across 2016–2026.
  - **Figure 4 (`fig_region_rmse.pdf`)**: Compares regional test RMSE between retrained Chronological Boosting and Ridge across all 40 regions.
- **Figures using the stored model / data series**:
  - **Figure 5 (`fig_oni_history.pdf`)**: Plots observed annual ONI directly from the verified dataset (1981–2026) alongside prescribed scenario inputs (2027–2029).
  - **Figure 6 (`fig_scenario_outputs.pdf`)**: Uses the serialized deployment model (`api/model/model.pkl`) via the repository's native `_generate_3yr_forecast` function for conditional scenario simulations (2027–2029), contextualized by observed historical risk scores (2016–2026) for the four representative regions: Punjab (lowest mean), West Bengal (median 1), Telangana (median 2), and Jharkhand (highest mean).

---

## 3. Evaluation Metrics Table (3 Decimals)

All models and baselines evaluated on the latest verified dataset:

| Protocol | Model | MAE | RMSE | $R^2$ | Status |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Random (80/20)** | Mean Baseline | 10.010 | 12.798 | -0.003 | Baseline |
| **Random (80/20)** | Ridge ($\alpha=1$) | 0.801 | 1.011 | 0.994 | Baseline |
| **Random (80/20)** | Gradient Boosting (Retrained) | 0.801 | 1.094 | 0.993 | Retrained (`paper_env`) |
| **Random (80/20)** | Gradient Boosting (Stored `model.pkl`) | 0.791 | 1.077 | 0.993 | Deployed artifact |
| **Chronological (1981–2015 / 2016–2026)** | Mean Baseline | 9.348 | 11.872 | -0.007 | Baseline |
| **Chronological (1981–2015 / 2016–2026)** | Ridge ($\alpha=1$) | 0.781 | 0.987 | 0.993 | Baseline |
| **Chronological (1981–2015 / 2016–2026)** | Gradient Boosting (Retrained) | 0.736 | 1.007 | 0.993 | Retrained (`paper_env`) |

- **Comparison of Chronological vs. Random Boosting RMSE**:
  - Retrained Chronological RMSE = `1.007`, Retrained Random RMSE = `1.094`.
  - Chronological boosting RMSE is lower than random boosting RMSE by **-7.95%** (`(1.007 / 1.094 - 1) * 100 = -7.95%`; or **-6.50%** relative to the stored model's random RMSE of `1.077`).
  - Both linear and non-linear models achieve $R^2 = 0.993$ under the chronological evaluation protocol on the latest empirical dataset.

---

## 4. Top Feature Importances (Latest Verified Dataset)

### Stored Model (`api/model/model.pkl`)
1. `food_security_index`: **0.5889**
2. `drought_index`: **0.2171**
3. `rainfall_deviation`: **0.0915**
4. `agricultural_loss_pct`: **0.0386**
5. `malnutrition_pct`: **0.0258**
6. `infant_mortality_rate`: **0.0094**
7. `irrigation_coverage_pct`: **0.0079**
8. `crop_production_index`: **0.0066**
9. `crop_yield_tons_ha`: **0.0051**
10. `stunting_pct`: **0.0041**
11. `temperature_anomaly`: **0.0022**
12. `oni_value`: **0.0016**
13. `year`: **0.0010**
14. `region_enc`: **0.0002**

### Retrained Model (`paper_env`, scikit-learn 1.8.0)
1. `food_security_index`: **0.5890**
2. `drought_index`: **0.2171**
3. `rainfall_deviation`: **0.0915**
4. `agricultural_loss_pct`: **0.0386**
5. `malnutrition_pct`: **0.0258**
6. `infant_mortality_rate`: **0.0093**
7. `irrigation_coverage_pct`: **0.0080**
8. `crop_production_index`: **0.0067**
9. `crop_yield_tons_ha`: **0.0051**
10. `stunting_pct`: **0.0041**
11. `temperature_anomaly`: **0.0022**
12. `oni_value`: **0.0015**
13. `year`: **0.0009**
14. `region_enc`: **0.0002**

---

## 5. Scenario Module & Representative Regions
- **File**: `api/index.py`
- **Function**: `_generate_3yr_forecast(region)`
- **Inserted Scenario Values**:
  - Year 2027: `p27["oni_value"] = -0.2` (Post-El Niño Decay / Transition)
  - Year 2028: `p28["oni_value"] = -0.8` (La Niña Monsoon Rebound)
  - Year 2029: `p29["oni_value"] = -0.1` (ENSO-Neutral Equilibrium)
- **Representative Regions (by 1981–2026 historical mean risk score)**:
  - **Lowest Mean**: Punjab (Historical Mean = 21.81) $\rightarrow$ 2027: 23.4, 2028: 15.6, 2029: 16.9
  - **Median 1**: West Bengal (Historical Mean = 41.34) $\rightarrow$ 2027: 46.0, 2028: 23.7, 2029: 30.5
  - **Median 2**: Telangana (Historical Mean = 41.63) $\rightarrow$ 2027: 42.8, 2028: 24.5, 2029: 30.3
  - **Highest Mean**: Jharkhand (Historical Mean = 58.48) $\rightarrow$ 2027: 60.1, 2028: 38.1, 2029: 43.6

---

## 6. Data Sanity & Uniformity Checks
- **ONI Consistency**: Evaluated across all 1,840 records. Annual ONI values are **strictly identical** across all 40 regions within each year (0 variance).
- **Regional Error Range**: Chronological test RMSE for Boosting ranges from 0.516 (Goa) to 1.549 (Ladakh).
- **Zero Missing Data**: 1,840 rows, 15 columns, 40 regions, 46 years (1981–2026), 0 nulls, 0 duplicate region-year pairs.

---

## 7. Deliverables Index

```
paper_figures/
├── fig_actual_vs_pred.pdf          # Fig 1 (7.16" x 2.6", 3 panels, vector PDF)
├── fig_actual_vs_pred.png          # Fig 1 preview (300 dpi)
├── fig_rmse_by_year.pdf            # Fig 2 (3.45" x 2.6", x-axis: "Year", vector PDF)
├── fig_rmse_by_year.png            # Fig 2 preview (300 dpi)
├── fig_mean_by_year.pdf            # Fig 3 (3.45" x 2.6", vector PDF)
├── fig_mean_by_year.png            # Fig 3 preview (300 dpi)
├── fig_region_rmse.pdf             # Fig 4 (7.16" x 3.0", 40 horizontal bars, vector PDF)
├── fig_region_rmse.png             # Fig 4 preview (300 dpi)
├── fig_oni_history.pdf             # Fig 5 (3.45" x 2.4", vector PDF)
├── fig_oni_history.png             # Fig 5 preview (300 dpi)
├── fig_scenario_outputs.pdf        # Fig 6 (3.45" x 2.6", vector PDF)
├── fig_scenario_outputs.png        # Fig 6 preview (300 dpi)
├── table_summary.pdf               # Table 1 graphic (7.0" x 3.6", color-coded benchmark badges, vector PDF)
├── table_summary.png               # Table 1 preview (300 dpi)
├── fig_india_risk_map.pdf          # Fig 7 (6.8" x 3.9", dual-panel India choropleth map, vector PDF)
├── fig_india_risk_map.png          # Fig 7 preview (300 dpi)
├── fig_india_risk_map_single.pdf   # Fig 7 single-column version (3.45" x 4.3", vector PDF)
├── fig_india_risk_map_single.png   # Fig 7 single-column preview (300 dpi)
└── data/
    ├── metrics_table.csv           # Complete MAE, RMSE, R2 table (3 decimals)
    ├── table_summary.csv           # Table 1 data with benchmark tiers and color tokens
    ├── fig_india_risk_map.csv      # Complete 37-state geospatial risk values (mean, 2026, ENSO delta)
    ├── feature_importance_retrained.csv  # 14 predictors ranked (scikit-learn 1.8.0)
    ├── feature_importance_stored.csv     # 14 predictors ranked (api/model/model.pkl)
    ├── fig_actual_vs_pred.csv      # Plotted actual vs predicted values
    ├── fig_rmse_by_year.csv        # Plotted yearly RMSE series (x-axis: "Year")
    ├── fig_mean_by_year.csv        # Plotted annual observed and predicted means
    ├── fig_region_rmse.csv         # Plotted regional RMSE across 40 units
    ├── fig_oni_history.csv         # Plotted ONI historical and scenario series
    └── fig_scenario_outputs.csv    # Plotted observed and scenario trajectories

Root Deliverables:
├── make_figures.py                 # Reproducible generation script
├── figure_snippets.tex             # LaTeX figure & table blocks ready for IEEE manuscript
└── figures_report.md               # Comprehensive experimental audit report
```

---

## 8. Summary of Recent Improvements
1. **Figure 2 Update (`fig_rmse_by_year.pdf` & `.png`)**:
   - Removed the word "Test" from the x-axis label. It now cleanly displays `"Year"`.
2. **Table 1 Graphic & LaTeX Block (`table_summary.pdf` & `.png`, `figure_snippets.tex`)**:
   - Built a publication-grade benchmark table with colorful markings:
     - Top-performing metrics highlighted in soft emerald pills (`#DCFCE7` / `#15803D`).
     - Negative baseline $R^2$ highlighted in soft rose pills (`#FEE2E2` / `#B91C1C`).
     - Distinct status badges for each model architecture (*Optimal Non-Linear Fit*, *Strong Linear Fit*, *Uncalibrated Baseline*).
     - Full LaTeX code using `booktabs` and `colortbl` provided in `figure_snippets.tex`.
3. **National India Geospatial Risk Map (`fig_india_risk_map.pdf` & `.png`)**:
   - Rendered using the standard Albers Equal Area projection for India.
   - Dual-panel layout: Panel (a) Long-term historical baseline vulnerability (1981–2026); Panel (b) Terminal assessment during active El Niño (2026).
   - High-contrast callout annotations for critical geographic anchors: Punjab (21.8, lowest vulnerability) and Jharkhand (58.5, highest vulnerability / 76.0 surge).
   - Single-column variant provided (`fig_india_risk_map_single.pdf`) with embedded panel statistics in the open ocean space.

