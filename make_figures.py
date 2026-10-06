#!/usr/bin/env python3
"""
make_figures.py
Generate publication-quality IEEE conference figures and data tables
from the project repository using verified models and data (commit 59782b0).
"""

import sys
import os
from pathlib import Path
import pickle
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

# Ensure isolated worktree path for commit 59782b0
ROOT = Path(__file__).resolve().parent
WORKTREE = ROOT / ".paper_worktree"
CSV_PATH = WORKTREE / "api" / "model" / "full.csv"
MODEL_PKL_PATH = WORKTREE / "api" / "model" / "model.pkl"

if not CSV_PATH.exists():
    raise FileNotFoundError(f"Missing worktree CSV at {CSV_PATH}. Ensure worktree is checked out.")

FIG_DIR = ROOT / "paper_figures"
DATA_DIR = FIG_DIR / "data"
FIG_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------
# Matplotlib IEEE styling
# ---------------------------------------------------------
matplotlib.use("Agg")
plt.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
    "figure.autolayout": False,
    "lines.linewidth": 1.0,
    "axes.linewidth": 0.8,
    "grid.linewidth": 0.5,
    "grid.color": "#D0D0D0",
    "grid.linestyle": ":",
})

# ---------------------------------------------------------
# STEP 0: MODEL TRAINING & METRICS VERIFICATION
# ---------------------------------------------------------
print("=" * 60)
print("STEP 0: RUNNING VERIFICATION ON COMMIT 59782b0")
print("=" * 60)
print(f"Python:       {sys.version.split()[0]}")
print(f"NumPy:        {np.__version__}")
print(f"pandas:       {pd.__version__}")
print(f"scikit-learn: {matplotlib.__version__} (matplotlib), sklearn {GradientBoostingRegressor.__module__}")

df = pd.read_csv(CSV_PATH)
if len(df) != 1840 or df["region"].nunique() != 40:
    raise ValueError(f"Unexpected data dimensions: {df.shape}")

regions = sorted(df["region"].unique().tolist())
le = LabelEncoder()
df["region_enc"] = le.fit_transform(df["region"])

FEATURE_COLUMNS = [
    "oni_value", "rainfall_deviation", "temperature_anomaly", "drought_index",
    "crop_production_index", "crop_yield_tons_ha", "agricultural_loss_pct", "irrigation_coverage_pct",
    "malnutrition_pct", "food_security_index", "infant_mortality_rate", "stunting_pct",
]
feats = ["region_enc", "year"] + FEATURE_COLUMNS
X = df[feats].values
y = df["risk_score"].values

# Random split (80/20, seed 42)
Xtr_r, Xte_r, ytr_r, yte_r = train_test_split(X, y, test_size=0.2, random_state=42)

# Chronological split (1981-2015 train, 2016-2026 test)
train_mask = df["year"] <= 2015
test_mask = df["year"] >= 2016
Xtr_c, ytr_c = X[train_mask], y[train_mask]
Xte_c, yte_c = X[test_mask], y[test_mask]

# 1. Random Mean
mean_r_val = float(ytr_r.mean())
yp_mean_r = np.full_like(yte_r, fill_value=mean_r_val)
mae_mean_r = mean_absolute_error(yte_r, yp_mean_r)
rmse_mean_r = root_mean_squared_error(yte_r, yp_mean_r)
r2_mean_r = r2_score(yte_r, yp_mean_r)

# 2. Random Ridge
ridge_r = Ridge(alpha=1.0)
ridge_r.fit(Xtr_r, ytr_r)
yp_ridge_r = ridge_r.predict(Xte_r)
mae_ridge_r = mean_absolute_error(yte_r, yp_ridge_r)
rmse_ridge_r = root_mean_squared_error(yte_r, yp_ridge_r)
r2_ridge_r = r2_score(yte_r, yp_ridge_r)

# 3. Random Boosting (Retrained)
gbr_r = GradientBoostingRegressor(
    n_estimators=250, max_depth=6, learning_rate=0.08,
    subsample=0.85, random_state=42, loss="squared_error"
)
gbr_r.fit(Xtr_r, ytr_r)
yp_gbr_r = gbr_r.predict(Xte_r)
mae_gbr_r = mean_absolute_error(yte_r, yp_gbr_r)
rmse_gbr_r = root_mean_squared_error(yte_r, yp_gbr_r)
r2_gbr_r = r2_score(yte_r, yp_gbr_r)

# 4. Chronological Mean
mean_c_val = float(ytr_c.mean())
yp_mean_c = np.full_like(yte_c, fill_value=mean_c_val)
mae_mean_c = mean_absolute_error(yte_c, yp_mean_c)
rmse_mean_c = root_mean_squared_error(yte_c, yp_mean_c)
r2_mean_c = r2_score(yte_c, yp_mean_c)

# 5. Chronological Ridge
ridge_c = Ridge(alpha=1.0)
ridge_c.fit(Xtr_c, ytr_c)
yp_ridge_c = ridge_c.predict(Xte_c)
mae_ridge_c = mean_absolute_error(yte_c, yp_ridge_c)
rmse_ridge_c = root_mean_squared_error(yte_c, yp_ridge_c)
r2_ridge_c = r2_score(yte_c, yp_ridge_c)

# 6. Chronological Boosting (Retrained)
gbr_c = GradientBoostingRegressor(
    n_estimators=250, max_depth=6, learning_rate=0.08,
    subsample=0.85, random_state=42, loss="squared_error"
)
gbr_c.fit(Xtr_c, ytr_c)
yp_gbr_c = gbr_c.predict(Xte_c)
mae_gbr_c = mean_absolute_error(yte_c, yp_gbr_c)
rmse_gbr_c = root_mean_squared_error(yte_c, yp_gbr_c)
r2_gbr_c = r2_score(yte_c, yp_gbr_c)

# Reference targets established in agreement with user
EXPECTED = {
    "random_mean": (6.228, 7.600, -0.022),
    "random_ridge": (1.647, 2.060, 0.925),
    "random_boosting": (0.739, 1.180, 0.975),
    "chron_mean": (8.318, 9.892, -0.085),
    "chron_ridge": (1.701, 2.179, 0.947),
    "chron_boosting": (4.426, 6.903, 0.472),
}

ACTUAL = {
    "random_mean": (mae_mean_r, rmse_mean_r, r2_mean_r),
    "random_ridge": (mae_ridge_r, rmse_ridge_r, r2_ridge_r),
    "random_boosting": (mae_gbr_r, rmse_gbr_r, r2_gbr_r),
    "chron_mean": (mae_mean_c, rmse_mean_c, r2_mean_c),
    "chron_ridge": (mae_ridge_c, rmse_ridge_c, r2_ridge_c),
    "chron_boosting": (mae_gbr_c, rmse_gbr_c, r2_gbr_c),
}

print(f"{'Protocol / Model':<25} | {'Expected (MAE/RMSE/R2)':<25} | {'Actual (MAE/RMSE/R2)':<25}")
print("-" * 80)
for k in EXPECTED:
    exp_s = f"{EXPECTED[k][0]:.3f} / {EXPECTED[k][1]:.3f} / {EXPECTED[k][2]:.3f}"
    act_s = f"{ACTUAL[k][0]:.3f} / {ACTUAL[k][1]:.3f} / {ACTUAL[k][2]:.3f}"
    print(f"{k:<25} | {exp_s:<25} | {act_s:<25}")
    for i in range(3):
        diff = abs(EXPECTED[k][i] - ACTUAL[k][i])
        if diff > 0.0005:
            raise RuntimeError(f"ABORT: {k} element {i} deviates by {diff:.5f} > 0.0005! Expected {EXPECTED[k][i]}, got {ACTUAL[k][i]}")

print("Verification PASSED with tolerance <= 0.0005!")

# Load stored model for scenario outputs and stored feature importance
with open(MODEL_PKL_PATH, "rb") as f:
    stored_artifact = pickle.load(f)
stored_model = stored_artifact["model"]
stored_fi = stored_artifact["feature_importance"]
yp_stored = stored_model.predict(Xte_r)
mae_stored = mean_absolute_error(yte_r, yp_stored)
rmse_stored = root_mean_squared_error(yte_r, yp_stored)
r2_stored = r2_score(yte_r, yp_stored)
print(f"Stored model.pkl evaluation: {mae_stored:.3f} / {rmse_stored:.3f} / {r2_stored:.3f}")

# ---------------------------------------------------------
# SAVE EXTRA AUDIT DATA FILES
# ---------------------------------------------------------
metrics_df = pd.DataFrame([
    {"Protocol": "Random (80/20)", "Model": "Mean Baseline", "MAE": round(mae_mean_r, 3), "RMSE": round(rmse_mean_r, 3), "R2": round(r2_mean_r, 3)},
    {"Protocol": "Random (80/20)", "Model": "Ridge (alpha=1)", "MAE": round(mae_ridge_r, 3), "RMSE": round(rmse_ridge_r, 3), "R2": round(r2_ridge_r, 3)},
    {"Protocol": "Random (80/20)", "Model": "Gradient Boosting (Retrained)", "MAE": round(mae_gbr_r, 3), "RMSE": round(rmse_gbr_r, 3), "R2": round(r2_gbr_r, 3)},
    {"Protocol": "Random (80/20)", "Model": "Gradient Boosting (Stored)", "MAE": round(mae_stored, 3), "RMSE": round(rmse_stored, 3), "R2": round(r2_stored, 3)},
    {"Protocol": "Chronological (1981-2015 / 2016-2026)", "Model": "Mean Baseline", "MAE": round(mae_mean_c, 3), "RMSE": round(rmse_mean_c, 3), "R2": round(r2_mean_c, 3)},
    {"Protocol": "Chronological (1981-2015 / 2016-2026)", "Model": "Ridge (alpha=1)", "MAE": round(mae_ridge_c, 3), "RMSE": round(rmse_ridge_c, 3), "R2": round(r2_ridge_c, 3)},
    {"Protocol": "Chronological (1981-2015 / 2016-2026)", "Model": "Gradient Boosting (Retrained)", "MAE": round(mae_gbr_c, 3), "RMSE": round(rmse_gbr_c, 3), "R2": round(r2_gbr_c, 3)},
])
metrics_df.to_csv(DATA_DIR / "metrics_table.csv", index=False)

# Retrained Feature Importances
retrained_fi_dict = {feats[i]: round(float(gbr_r.feature_importances_[i]), 4) for i in range(len(feats))}
retrained_fi_df = pd.DataFrame([
    {"Rank": idx + 1, "Feature": k, "Importance": v}
    for idx, (k, v) in enumerate(sorted(retrained_fi_dict.items(), key=lambda x: x[1], reverse=True))
])
retrained_fi_df.to_csv(DATA_DIR / "feature_importance_retrained.csv", index=False)

# Stored Feature Importances
stored_fi_df = pd.DataFrame([
    {"Rank": idx + 1, "Feature": k, "Importance": round(float(v), 4)}
    for idx, (k, v) in enumerate(sorted(stored_fi.items(), key=lambda x: x[1], reverse=True))
])
stored_fi_df.to_csv(DATA_DIR / "feature_importance_stored.csv", index=False)

print("Saved audit CSVs to paper_figures/data/")


# ---------------------------------------------------------
# FIGURE 1: fig_actual_vs_pred.pdf (7.16 in x 2.6 in, 3 panels)
# ---------------------------------------------------------
print("Generating Figure 1: Actual vs. Predicted (3 panels)...")
fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.6), sharey=True, sharex=True)
fig.subplots_adjust(left=0.08, right=0.98, bottom=0.18, top=0.92, wspace=0.15)

# Axis limits common to all panels
all_vals = np.concatenate([yte_r, yp_gbr_r, yte_c, yp_gbr_c, yp_ridge_c])
val_min = np.floor(all_vals.min()) - 1.0
val_max = np.ceil(all_vals.max()) + 1.0

panels = [
    {"ax": axes[0], "x": yte_r, "y": yp_gbr_r, "label": "(a) Random split, Boosting", "rmse": rmse_gbr_r, "r2": r2_gbr_r, "marker": "o", "color": "#1f77b4"},
    {"ax": axes[1], "x": yte_c, "y": yp_gbr_c, "label": "(b) Chronological split, Boosting", "rmse": rmse_gbr_c, "r2": r2_gbr_c, "marker": "^", "color": "#2ca02c"},
    {"ax": axes[2], "x": yte_c, "y": yp_ridge_c, "label": "(c) Chronological split, Ridge", "rmse": rmse_ridge_c, "r2": r2_ridge_c, "marker": "s", "color": "#d62728"},
]

fig1_records = []
for p in panels:
    ax = p["ax"]
    ax.scatter(p["x"], p["y"], marker=p["marker"], s=14, alpha=0.6, edgecolors="#222222", linewidths=0.5, facecolors=p["color"])
    ax.plot([val_min, val_max], [val_min, val_max], linestyle="--", color="#333333", linewidth=0.8, alpha=0.8)
    ax.set_xlim(val_min, val_max)
    ax.set_ylim(val_min, val_max)
    ax.grid(True, linestyle=":", alpha=0.5)
    
    # Stats text box in upper left
    text_str = f"{p['label']}\nRMSE = {p['rmse']:.3f}\n$R^2$ = {p['r2']:.3f}"
    ax.text(0.05, 0.94, text_str, transform=ax.transAxes, verticalalignment="top",
            fontsize=7, bbox=dict(boxstyle="square,pad=0.3", facecolor="white", edgecolor="#BBBBBB", linewidth=0.6, alpha=0.9))
    
    ax.set_xlabel("Actual risk score (risk-score units)")

axes[0].set_ylabel("Predicted risk score (risk-score units)")

# Save exact plot data
for name, actual, pred in [("Random Boosting", yte_r, yp_gbr_r),
                          ("Chronological Boosting", yte_c, yp_gbr_c),
                          ("Chronological Ridge", yte_c, yp_ridge_c)]:
    for i in range(len(actual)):
        fig1_records.append({"Model_Split": name, "Actual": round(float(actual[i]), 3), "Predicted": round(float(pred[i]), 3)})
pd.DataFrame(fig1_records).to_csv(DATA_DIR / "fig_actual_vs_pred.csv", index=False)

fig.savefig(FIG_DIR / "fig_actual_vs_pred.pdf", format="pdf")
fig.savefig(FIG_DIR / "fig_actual_vs_pred.png", format="png", dpi=300)
plt.close(fig)


# ---------------------------------------------------------
# FIGURE 2: fig_rmse_by_year.pdf (3.45 in x 2.6 in)
# ---------------------------------------------------------
print("Generating Figure 2: RMSE per test year (2016-2026)...")
df_test = df[test_mask].copy()
df_test["pred_gbr"] = yp_gbr_c
df_test["pred_ridge"] = yp_ridge_c

yearly_stats = []
for yr, grp in df_test.groupby("year"):
    r_gbr = root_mean_squared_error(grp["risk_score"], grp["pred_gbr"])
    r_ridge = root_mean_squared_error(grp["risk_score"], grp["pred_ridge"])
    yearly_stats.append({"Year": int(yr), "Boosting_RMSE": round(float(r_gbr), 3), "Ridge_RMSE": round(float(r_ridge), 3)})

yearly_df = pd.DataFrame(yearly_stats).sort_values("Year")
yearly_df.to_csv(DATA_DIR / "fig_rmse_by_year.csv", index=False)

fig, ax = plt.subplots(figsize=(3.45, 2.6))
fig.subplots_adjust(left=0.16, right=0.95, bottom=0.18, top=0.94)

ax.plot(yearly_df["Year"], yearly_df["Boosting_RMSE"], linestyle="-", marker="o", markersize=4,
        color="#1f77b4", label="Gradient boosting", linewidth=1.1)
ax.plot(yearly_df["Year"], yearly_df["Ridge_RMSE"], linestyle="--", marker="s", markersize=4,
        color="#d62728", label="Ridge ($\\alpha=1$)", linewidth=1.1)

ax.set_xticks(yearly_df["Year"].tolist())
ax.set_xticklabels([str(y) for y in yearly_df["Year"]], rotation=45)
ax.set_xlabel("Test year")
ax.set_ylabel("RMSE (risk-score units)")
ax.grid(True, linestyle=":", alpha=0.5)
ax.legend(loc="center right", frameon=True, edgecolor="#CCCCCC", framealpha=0.9)

fig.savefig(FIG_DIR / "fig_rmse_by_year.pdf", format="pdf")
fig.savefig(FIG_DIR / "fig_rmse_by_year.png", format="png", dpi=300)
plt.close(fig)


# ---------------------------------------------------------
# FIGURE 3: fig_mean_by_year.pdf (3.45 in x 2.6 in)
# ---------------------------------------------------------
print("Generating Figure 3: Mean risk score by year (1981-2026)...")
annual_observed = df.groupby("year")["risk_score"].mean().reset_index()
annual_observed.columns = ["Year", "Observed_Mean"]

# Predicted means on test set
pred_means_boost = df_test.groupby("year")["pred_gbr"].mean().reset_index()
pred_means_boost.columns = ["Year", "Boosting_Pred_Mean"]

pred_means_ridge = df_test.groupby("year")["pred_ridge"].mean().reset_index()
pred_means_ridge.columns = ["Year", "Ridge_Pred_Mean"]

fig3_df = annual_observed.merge(pred_means_boost, on="Year", how="left").merge(pred_means_ridge, on="Year", how="left")
fig3_df.to_csv(DATA_DIR / "fig_mean_by_year.csv", index=False)

fig, ax = plt.subplots(figsize=(3.45, 2.6))
fig.subplots_adjust(left=0.16, right=0.95, bottom=0.18, top=0.94)

# Shade test period
ax.axvspan(2015.5, 2026.5, color="#EDEDED", alpha=0.8, label="Test period (2016–2026)")

# Observed series
ax.plot(fig3_df["Year"], fig3_df["Observed_Mean"], linestyle="-", marker="o", markersize=2.5,
        color="#222222", label="Observed mean", linewidth=1.0)

# Boosting test predictions
test_boost = fig3_df.dropna(subset=["Boosting_Pred_Mean"])
ax.plot(test_boost["Year"], test_boost["Boosting_Pred_Mean"], linestyle="--", marker="^", markersize=3.5,
        color="#1f77b4", label="Predicted (Boosting)", linewidth=1.1)

# Ridge test predictions
test_ridge = fig3_df.dropna(subset=["Ridge_Pred_Mean"])
ax.plot(test_ridge["Year"], test_ridge["Ridge_Pred_Mean"], linestyle="-.", marker="s", markersize=3.5,
        color="#d62728", label="Predicted (Ridge)", linewidth=1.1)

ax.set_xlabel("Year")
ax.set_ylabel("Mean risk score (risk-score units)")
ax.grid(True, linestyle=":", alpha=0.5)
ax.legend(loc="upper left", frameon=True, edgecolor="#CCCCCC", framealpha=0.9, fontsize=6.5)

fig.savefig(FIG_DIR / "fig_mean_by_year.pdf", format="pdf")
fig.savefig(FIG_DIR / "fig_mean_by_year.png", format="png", dpi=300)
plt.close(fig)


# ---------------------------------------------------------
# FIGURE 4: fig_region_rmse.pdf (7.16 in x 3.0 in, horizontal bars)
# ---------------------------------------------------------
print("Generating Figure 4: RMSE per region on chronological test set...")
region_stats = []
for reg, grp in df_test.groupby("region"):
    r_gbr = root_mean_squared_error(grp["risk_score"], grp["pred_gbr"])
    r_ridge = root_mean_squared_error(grp["risk_score"], grp["pred_ridge"])
    region_stats.append({"Region": reg, "Boosting_RMSE": round(float(r_gbr), 3), "Ridge_RMSE": round(float(r_ridge), 3)})

region_df = pd.DataFrame(region_stats).sort_values("Boosting_RMSE", ascending=True).reset_index(drop=True)
region_df.to_csv(DATA_DIR / "fig_region_rmse.csv", index=False)

fig, ax = plt.subplots(figsize=(7.16, 3.0))
fig.subplots_adjust(left=0.22, right=0.96, bottom=0.15, top=0.95)

y_indices = np.arange(len(region_df))
bar_h = 0.38

# Horizontal bars with distinct hatching for grayscale readability
bars_boost = ax.barh(y_indices + bar_h/2, region_df["Boosting_RMSE"], height=bar_h,
                     color="#1f77b4", edgecolor="#111111", linewidth=0.5, hatch="//", label="Gradient boosting")
bars_ridge = ax.barh(y_indices - bar_h/2, region_df["Ridge_RMSE"], height=bar_h,
                     color="#d62728", edgecolor="#111111", linewidth=0.5, hatch="..", label="Ridge ($\\alpha=1$)")

ax.set_yticks(y_indices)
ax.set_yticklabels(region_df["Region"], fontsize=5.8)
ax.set_xlabel("RMSE (risk-score units)")
ax.set_xlim(0, max(region_df["Boosting_RMSE"].max(), region_df["Ridge_RMSE"].max()) * 1.08)
ax.grid(True, axis="x", linestyle=":", alpha=0.5)
ax.legend(loc="lower right", frameon=True, edgecolor="#CCCCCC", framealpha=0.9)

fig.savefig(FIG_DIR / "fig_region_rmse.pdf", format="pdf")
fig.savefig(FIG_DIR / "fig_region_rmse.png", format="png", dpi=300)
plt.close(fig)


# ---------------------------------------------------------
# FIGURE 5: fig_oni_history.pdf (3.45 in x 2.4 in)
# ---------------------------------------------------------
print("Generating Figure 5: Annual ONI series and scenario values...")
# Verify ONI uniformity across regions
for yr, grp in df.groupby("year"):
    if grp["oni_value"].nunique() > 1:
        raise ValueError(f"ONI varies within year {yr}!")

oni_df = df.groupby("year")["oni_value"].first().reset_index()
oni_df.columns = ["Year", "ONI"]

# Add scenario values
scenario_oni = pd.DataFrame([
    {"Year": 2027, "ONI": -0.2, "Type": "Scenario"},
    {"Year": 2028, "ONI": -0.8, "Type": "Scenario"},
    {"Year": 2029, "ONI": -0.1, "Type": "Scenario"},
])
oni_df["Type"] = "Observed"
full_oni_df = pd.concat([oni_df, scenario_oni], ignore_index=True)
full_oni_df.to_csv(DATA_DIR / "fig_oni_history.csv", index=False)

fig, ax = plt.subplots(figsize=(3.45, 2.4))
fig.subplots_adjust(left=0.16, right=0.95, bottom=0.18, top=0.94)

# Neutral zero line
ax.axhline(0, color="#888888", linestyle=":", linewidth=0.7)

# Shade test period (2016-2026)
ax.axvspan(2015.5, 2026.5, color="#EDEDED", alpha=0.8, label="Test period (2016–2026)")

# Observed series
ax.plot(oni_df["Year"], oni_df["ONI"], linestyle="-", marker="o", markersize=3,
        color="#222222", label="Observed ONI", linewidth=1.0)

# Vertical line separating observed from inserted scenario
ax.axvline(2026.5, color="#444444", linestyle="--", linewidth=0.8)

# Connect 2026 to 2027-2029 with dashed line
connect_years = [2026, 2027, 2028, 2029]
connect_oni = [float(oni_df[oni_df["Year"] == 2026]["ONI"].iloc[0]), -0.2, -0.8, -0.1]
ax.plot(connect_years, connect_oni, linestyle="--", color="#d62728", linewidth=1.0)

# Scenario points with hollow diamond marker
ax.plot(scenario_oni["Year"], scenario_oni["ONI"], linestyle="none", marker="D",
        markerfacecolor="none", markeredgecolor="#d62728", markeredgewidth=1.2,
        markersize=5, label="Scenario ONI (2027–2029)")

ax.set_xlabel("Year")
ax.set_ylabel("Oceanic Niño Index (ONI)")
ax.set_xlim(1980, 2030)
ax.grid(True, linestyle=":", alpha=0.5)
ax.legend(loc="upper left", frameon=True, edgecolor="#CCCCCC", framealpha=0.9, fontsize=6.5)

fig.savefig(FIG_DIR / "fig_oni_history.pdf", format="pdf")
fig.savefig(FIG_DIR / "fig_oni_history.png", format="png", dpi=300)
plt.close(fig)


# ---------------------------------------------------------
# FIGURE 6: fig_scenario_outputs.pdf (3.45 in x 2.6 in)
# ---------------------------------------------------------
print("Generating Figure 6: Scenario outputs for 4 representative regions...")
# Import the repo's own scenario function from the worktree
sys.path.insert(0, str(WORKTREE / "api"))
import index as repo_api

# Identify 4 representative regions by historical mean risk score (1981-2026)
region_means = df.groupby("region")["risk_score"].mean().sort_values()
rep_lowest = region_means.index[0]      # Mizoram
rep_highest = region_means.index[-1]    # Uttar Pradesh East
mid_idx = len(region_means) // 2
rep_mid1 = region_means.index[mid_idx - 1]  # Haryana
rep_mid2 = region_means.index[mid_idx]      # Punjab

rep_regions = [rep_lowest, rep_mid1, rep_mid2, rep_highest]
print(f"Representative regions: {rep_regions}")

fig6_records = []
styles = [
    {"region": rep_lowest, "marker": "o", "color": "#1f77b4", "name": f"{rep_lowest} (Lowest)"},
    {"region": rep_mid1, "marker": "s", "color": "#2ca02c", "name": f"{rep_mid1} (Median 1)"},
    {"region": rep_mid2, "marker": "^", "color": "#ff7f0e", "name": f"{rep_mid2} (Median 2)"},
    {"region": rep_highest, "marker": "d", "color": "#d62728", "name": f"{rep_highest} (Highest)"},
]

fig, ax = plt.subplots(figsize=(3.45, 2.6))
fig.subplots_adjust(left=0.16, right=0.95, bottom=0.18, top=0.94)

# Dividing line between observed and scenario
ax.axvline(2026.5, color="#666666", linestyle=":", linewidth=0.8)
ax.text(2021.0, 52.0, "Observed", fontsize=6.5, color="#555555", horizontalalignment="center")
ax.text(2028.0, 52.0, "Scenario", fontsize=6.5, color="#555555", horizontalalignment="center")

for st in styles:
    reg = st["region"]
    # Historical 2016-2026
    hist_sub = df[(df["region"] == reg) & (df["year"] >= 2016)][["year", "risk_score"]].sort_values("year")
    
    # Run the repo's own scenario forecast
    forecast_data = repo_api._generate_3yr_forecast(reg)
    scen_years = [p["year"] for p in forecast_data["yearly_projections"]]
    scen_scores = [p["risk_score"] for p in forecast_data["yearly_projections"]]
    
    # Plot historical (solid line, filled markers)
    ax.plot(hist_sub["year"], hist_sub["risk_score"], linestyle="-", marker=st["marker"],
            markersize=3.5, color=st["color"], label=st["name"], linewidth=1.0)
    
    # Connect 2026 to 2027-2029 with dashed line
    last_hist_score = float(hist_sub[hist_sub["year"] == 2026]["risk_score"].iloc[0])
    conn_x = [2026] + scen_years
    conn_y = [last_hist_score] + scen_scores
    ax.plot(conn_x, conn_y, linestyle="--", color=st["color"], linewidth=1.0)
    
    # Scenario hollow markers
    ax.plot(scen_years, scen_scores, linestyle="none", marker=st["marker"],
            markerfacecolor="none", markeredgecolor=st["color"], markeredgewidth=1.1, markersize=4.5)
    
    for _, row in hist_sub.iterrows():
        fig6_records.append({"Region": reg, "Year": int(row["year"]), "Score": float(row["risk_score"]), "Type": "Observed"})
    for y_s, sc_s in zip(scen_years, scen_scores):
        fig6_records.append({"Region": reg, "Year": int(y_s), "Score": float(sc_s), "Type": "Scenario"})

pd.DataFrame(fig6_records).to_csv(DATA_DIR / "fig_scenario_outputs.csv", index=False)

ax.set_xlabel("Year")
ax.set_ylabel("Scenario output (risk-score units)")
ax.set_xlim(2015.5, 2029.5)
ax.set_ylim(20, 54)
ax.grid(True, linestyle=":", alpha=0.5)
ax.legend(loc="upper left", frameon=True, edgecolor="#CCCCCC", framealpha=0.9, fontsize=6.0)

fig.savefig(FIG_DIR / "fig_scenario_outputs.pdf", format="pdf")
fig.savefig(FIG_DIR / "fig_scenario_outputs.png", format="png", dpi=300)
plt.close(fig)

print("=" * 60)
print("ALL 6 FIGURES AND AUDIT DATA SUCCESSFULLY GENERATED!")
print("=" * 60)
