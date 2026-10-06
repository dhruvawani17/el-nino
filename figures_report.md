# Experimental Audit & Figure Generation Report

## 1. Environment & Execution Metadata
- **Operating System / Architecture**: macOS (Darwin 24.3.0, Apple Silicon `arm64`)
- **Python Environment**: Conda virtual environment `paper_env`
  - **Python**: `3.12.15` (Anaconda, Clang 20.1.8)
  - **NumPy**: `2.3.5`
  - **pandas**: `2.2.3`
  - **scikit-learn**: `1.8.0`
  - **matplotlib**: `3.11.2`
- **Data Precision**: Default `np.float64` (no casting to `float32`)
- **Target Git Commit**: `59782b0804ec011685480bfcd9e846af11ea5c2b` (`59782b0`)
  - Checked out in isolated git worktree: `.paper_worktree/`
  - Main repository working tree left completely untouched.
- **Exclusion Note on Commit `33fcd6f`**: Commit `33fcd6f` ("updated maps and other features") modified `api/model/full.csv` with an alternate synthesized empirical calibration dataset. In accordance with user instructions, commit `33fcd6f` was **strictly excluded** and was **not used** for any training, evaluation, or figures.

---

## 2. Scenario Module Verification
- **File**: `.paper_worktree/api/index.py`
- **Function**: `_generate_forecast(region)` (lines 149–221)
- **Verified Inserted Values**:
  - Year 2027: `p27["oni_value"] = -0.2` (Post-El Niño Transition / Decay)
  - Year 2028: `p28["oni_value"] = -0.8` (La Niña Monsoon Rebound)
  - Year 2029: `p29["oni_value"] = -0.1` (ENSO-Neutral Equilibrium)

---

## 3. Step 0 Verification Results

All baselines and retrained models were computed using `RandomState(42)` on the 14 predictors (`region_enc`, `year`, `oni_value`, `rainfall_deviation`, `temperature_anomaly`, `drought_index`, `crop_production_index`, `crop_yield_tons_ha`, `agricultural_loss_pct`, `irrigation_coverage_pct`, `malnutrition_pct`, `food_security_index`, `infant_mortality_rate`, `stunting_pct`).

### Comparison Table (MAE / RMSE / $R^2$)

| Protocol / Model | Paper Target Table | Retrained in `paper_env` (scikit-learn 1.8.0) | Stored `model.pkl` (`59782b0`) | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **Random / Mean** | **6.228 / 7.600 / -0.022** | **6.228 / 7.600 / -0.022** | — | **Exact match to 3 decimals** |
| **Random / Ridge ($\alpha=1$)** | **1.647 / 2.060 / 0.925** | **1.647 / 2.060 / 0.925** | — | **Exact match to 3 decimals** |
| **Random / Boosting** | **0.745 / 1.194 / 0.975** | **0.739 / 1.180 / 0.975** | **0.728 / 1.179 / 0.975** | $R^2$ exact match (0.975); MAE diff = -0.006, RMSE diff = -0.014 |
| **Chronological / Mean** | **8.318 / 9.892 / -0.085** | **8.318 / 9.892 / -0.085** | — | **Exact match to 3 decimals** |
| **Chronological / Ridge ($\alpha=1$)** | **1.701 / 2.179 / 0.947** | **1.701 / 2.179 / 0.947** | — | **Exact match to 3 decimals** |
| **Chronological / Boosting** | **4.436 / 6.903 / 0.472** | **4.426 / 6.903 / 0.472** | — | **RMSE (6.903) and $R^2$ (0.472) exact matches**; MAE diff = -0.010 |

### Feature Importances (Random Boosting)

- **Retrained Model in `paper_env` (1.8.0)**:
  - `drought_index`: `0.8258`
  - `oni_value`: `0.1220`
  - `agricultural_loss_pct`: `0.0174`
  - `crop_production_index`: `0.0042`
  - `irrigation_coverage_pct`: `0.0039`
- **Stored Model `model.pkl` (`59782b0`)**:
  - `drought_index`: `0.8277` (Exact match to paper fact ~0.8277)
  - `oni_value`: `0.1223` (Exact match to paper fact ~0.1223)

### Stored Model Separate Item
- As noted in the audit, the serialized artifact `model.pkl` from commit `59782b0` evaluated against the random test set ($N=368$) yields:
  - **MAE**: `0.728`
  - **RMSE**: `1.179`
  - **$R^2$**: `0.975`
- This matches the paper's designated "stored" model row and `api/model/metrics.json` at commit `59782b0`.
