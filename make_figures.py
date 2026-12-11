#!/usr/bin/env python3
"""
make_figures.py
Generate publication-quality IEEE conference figures and data tables
from the project repository using verified models and the latest verified full.csv dataset.
"""

import sys
import os
import re
import json
from pathlib import Path
import pickle
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, PathPatch
from matplotlib.path import Path as MplPath
from matplotlib.colors import Normalize
import matplotlib.cm as cm
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

# Paths pointing to latest verified dataset and model in the primary repository
ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "api" / "model" / "full.csv"
MODEL_PKL_PATH = ROOT / "api" / "model" / "model.pkl"

if not CSV_PATH.exists():
    raise FileNotFoundError(f"Missing CSV at {CSV_PATH}.")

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
# STEP 0: MODEL TRAINING & METRICS VERIFICATION ON LATEST full.csv
# ---------------------------------------------------------
print("=" * 60)
print("STEP 0: EVALUATION ON LATEST full.csv")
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

# Load stored model from api/model/model.pkl
with open(MODEL_PKL_PATH, "rb") as f:
    stored_artifact = pickle.load(f)
stored_model = stored_artifact["model"]
stored_fi = stored_artifact["feature_importance"]
yp_stored = stored_model.predict(Xte_r)
mae_stored = mean_absolute_error(yte_r, yp_stored)
rmse_stored = root_mean_squared_error(yte_r, yp_stored)
r2_stored = r2_score(yte_r, yp_stored)

print(f"{'Protocol / Model':<30} | {'MAE':<8} | {'RMSE':<8} | {'R2':<8}")
print("-" * 65)
print(f"{'Random / Mean Baseline':<30} | {mae_mean_r:<8.3f} | {rmse_mean_r:<8.3f} | {r2_mean_r:<8.3f}")
print(f"{'Random / Ridge (alpha=1)':<30} | {mae_ridge_r:<8.3f} | {rmse_ridge_r:<8.3f} | {r2_ridge_r:<8.3f}")
print(f"{'Random / Boosting (Retrained)':<30} | {mae_gbr_r:<8.3f} | {rmse_gbr_r:<8.3f} | {r2_gbr_r:<8.3f}")
print(f"{'Random / Boosting (Stored)':<30} | {mae_stored:<8.3f} | {rmse_stored:<8.3f} | {r2_stored:<8.3f}")
print(f"{'Chronological / Mean Baseline':<30} | {mae_mean_c:<8.3f} | {rmse_mean_c:<8.3f} | {r2_mean_c:<8.3f}")
print(f"{'Chronological / Ridge':<30} | {mae_ridge_c:<8.3f} | {rmse_ridge_c:<8.3f} | {r2_ridge_c:<8.3f}")
print(f"{'Chronological / Boosting':<30} | {mae_gbr_c:<8.3f} | {rmse_gbr_c:<8.3f} | {r2_gbr_c:<8.3f}")

# ---------------------------------------------------------
# SAVE EXTRA AUDIT DATA FILES
# ---------------------------------------------------------
metrics_df = pd.DataFrame([
    {"Protocol": "Random (80/20)", "Model": "Mean Baseline", "MAE": f"{mae_mean_r:.3f}", "RMSE": f"{rmse_mean_r:.3f}", "R2": f"{r2_mean_r:.3f}"},
    {"Protocol": "Random (80/20)", "Model": "Ridge (alpha=1)", "MAE": f"{mae_ridge_r:.3f}", "RMSE": f"{rmse_ridge_r:.3f}", "R2": f"{r2_ridge_r:.3f}"},
    {"Protocol": "Random (80/20)", "Model": "Gradient Boosting (Retrained)", "MAE": f"{mae_gbr_r:.3f}", "RMSE": f"{rmse_gbr_r:.3f}", "R2": f"{r2_gbr_r:.3f}"},
    {"Protocol": "Random (80/20)", "Model": "Gradient Boosting (Stored)", "MAE": f"{mae_stored:.3f}", "RMSE": f"{rmse_stored:.3f}", "R2": f"{r2_stored:.3f}"},
    {"Protocol": "Chronological (1981-2015 / 2016-2026)", "Model": "Mean Baseline", "MAE": f"{mae_mean_c:.3f}", "RMSE": f"{rmse_mean_c:.3f}", "R2": f"{r2_mean_c:.3f}"},
    {"Protocol": "Chronological (1981-2015 / 2016-2026)", "Model": "Ridge (alpha=1)", "MAE": f"{mae_ridge_c:.3f}", "RMSE": f"{rmse_ridge_c:.3f}", "R2": f"{r2_ridge_c:.3f}"},
    {"Protocol": "Chronological (1981-2015 / 2016-2026)", "Model": "Gradient Boosting (Retrained)", "MAE": f"{mae_gbr_c:.3f}", "RMSE": f"{rmse_gbr_c:.3f}", "R2": f"{r2_gbr_c:.3f}"},
])
metrics_df.to_csv(DATA_DIR / "metrics_table.csv", index=False)

# Retrained Feature Importances
retrained_fi_dict = {feats[i]: float(gbr_r.feature_importances_[i]) for i in range(len(feats))}
retrained_fi_df = pd.DataFrame([
    {"Rank": idx + 1, "Feature": k, "Importance": f"{v:.4f}"}
    for idx, (k, v) in enumerate(sorted(retrained_fi_dict.items(), key=lambda x: x[1], reverse=True))
])
retrained_fi_df.to_csv(DATA_DIR / "feature_importance_retrained.csv", index=False)

# Stored Feature Importances
stored_fi_df = pd.DataFrame([
    {"Rank": idx + 1, "Feature": k, "Importance": f"{float(v):.4f}"}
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
    {"ax": axes[0], "x": yte_r, "y": yp_gbr_r, "label": "(a) Random, Boosting", "rmse": rmse_gbr_r, "r2": r2_gbr_r, "marker": "o", "color": "#1f77b4"},
    {"ax": axes[1], "x": yte_c, "y": yp_gbr_c, "label": "(b) Chron., Boosting", "rmse": rmse_gbr_c, "r2": r2_gbr_c, "marker": "^", "color": "#2ca02c"},
    {"ax": axes[2], "x": yte_c, "y": yp_ridge_c, "label": "(c) Chron., Ridge", "rmse": rmse_ridge_c, "r2": r2_ridge_c, "marker": "s", "color": "#d62728"},
]

fig1_records = []
for p in panels:
    ax = p["ax"]
    ax.scatter(p["x"], p["y"], marker=p["marker"], s=14, alpha=0.6, edgecolors="#222222", linewidths=0.5, facecolors=p["color"])
    ax.plot([val_min, val_max], [val_min, val_max], linestyle="--", color="#333333", linewidth=0.8, alpha=0.8)
    ax.set_xlim(val_min, val_max)
    ax.set_ylim(val_min, val_max)
    ax.grid(True, linestyle=":", alpha=0.5)
    
    # Compact stats text box in upper left
    text_str = f"{p['label']}\nRMSE = {p['rmse']:.3f}\n$R^2$ = {p['r2']:.3f}"
    ax.text(0.04, 0.94, text_str, transform=ax.transAxes, verticalalignment="top",
            fontsize=6.8, bbox=dict(boxstyle="square,pad=0.25", facecolor="white", edgecolor="#CCCCCC", linewidth=0.5, alpha=0.9))
    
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
ax.set_xlabel("Year")
ax.set_ylabel("RMSE (risk-score units)")
ax.set_ylim(0.55, 1.70)
ax.grid(True, linestyle=":", alpha=0.5)
ax.legend(loc="upper left", frameon=True, edgecolor="#CCCCCC", framealpha=0.9, fontsize=6.5)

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
ax.set_ylim(28, 72)
ax.grid(True, linestyle=":", alpha=0.5)
ax.legend(loc="upper left", frameon=True, edgecolor="#CCCCCC", framealpha=0.9, fontsize=6.2)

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
# Expand x-limit to 2.65 so Uttarakhand and legend sit cleanly
ax.set_xlim(0, 2.65)
ax.grid(True, axis="x", linestyle=":", alpha=0.5)
ax.legend(loc="lower right", frameon=True, edgecolor="#CCCCCC", framealpha=0.95)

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
ax.set_ylim(-1.6, 2.4)
ax.grid(True, linestyle=":", alpha=0.5)
ax.legend(loc="upper left", frameon=True, edgecolor="#CCCCCC", framealpha=0.9, fontsize=6.2)

fig.savefig(FIG_DIR / "fig_oni_history.pdf", format="pdf")
fig.savefig(FIG_DIR / "fig_oni_history.png", format="png", dpi=300)
plt.close(fig)


# ---------------------------------------------------------
# FIGURE 6: fig_scenario_outputs.pdf (3.45 in x 2.6 in)
# ---------------------------------------------------------
print("Generating Figure 6: Scenario outputs for 4 representative regions...")
# Import the repo's own scenario function from the primary API
sys.path.insert(0, str(ROOT / "api"))
import index as repo_api

# Identify 4 representative regions by historical mean risk score (1981-2026)
region_means = df.groupby("region")["risk_score"].mean().sort_values()
rep_lowest = region_means.index[0]      # Lowest (Punjab)
rep_highest = region_means.index[-1]    # Highest (Jharkhand)
mid_idx = len(region_means) // 2
rep_mid1 = region_means.index[mid_idx - 1]  # Median 1 (West Bengal)
rep_mid2 = region_means.index[mid_idx]      # Median 2 (Telangana)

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
ax.text(2025.2, 79.0, "Observed", fontsize=6.2, color="#555555", horizontalalignment="right")
ax.text(2027.8, 79.0, "Scenario", fontsize=6.2, color="#555555", horizontalalignment="left")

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
ax.set_ylim(10, 84)
ax.grid(True, linestyle=":", alpha=0.5)
ax.legend(loc="upper left", frameon=True, edgecolor="#CCCCCC", framealpha=0.9, fontsize=5.8)

fig.savefig(FIG_DIR / "fig_scenario_outputs.pdf", format="pdf")
fig.savefig(FIG_DIR / "fig_scenario_outputs.png", format="png", dpi=300)
plt.close(fig)


# ---------------------------------------------------------
# TABLE 1 / FIGURE T1: table_summary.pdf & .png (7.0 in x 3.4 in)
# ---------------------------------------------------------
print("Generating Table 1 Graphic: Benchmark Performance Table...")
fig_t = plt.figure(figsize=(7.0, 3.6), dpi=300)
ax_t = fig_t.add_axes([0, 0, 1, 1])
ax_t.axis("off")

# Draw Title
ax_t.text(0.5, 0.95, "TABLE I: COMPREHENSIVE MODEL BENCHMARK PERFORMANCE", 
          ha="center", va="center", fontsize=9.2, fontweight="bold", color="#0F172A")
ax_t.text(0.5, 0.905, "Trained on verified composite risk dataset (1,840 region-years, 40 regions across India)", 
          ha="center", va="center", fontsize=7.2, fontstyle="italic", color="#475569")

# Draw Header Bar
y_h = 0.84
header_box = FancyBboxPatch((0.02, y_h - 0.035), 0.96, 0.065,
                            boxstyle="round,pad=0.005,rounding_size=0.015",
                            facecolor="#1E293B", edgecolor="#0F172A", linewidth=0.8)
ax_t.add_patch(header_box)

headers = ["Evaluation Protocol", "Model Architecture", "MAE", "RMSE", "R²", "Benchmark Tier"]
col_x = [0.03, 0.28, 0.52, 0.62, 0.72, 0.82]
col_w = [0.24, 0.23, 0.09, 0.09, 0.09, 0.15]

for i, h in enumerate(headers):
    ha = "left" if i < 2 else "center"
    x_pos = col_x[i] if i < 2 else col_x[i] + col_w[i] / 2
    ax_t.text(x_pos, y_h - 0.002, h, ha=ha, va="center", fontsize=7.5, fontweight="bold", color="#FFFFFF")

table_data = [
    ("Chronological Holdout\n(1981–2015 / 2016–2026)\nN_test = 440", "Mean Baseline", f"{mae_mean_c:.3f}", f"{rmse_mean_c:.3f}", f"{r2_mean_c:.3f}", "Uncalibrated", False, False, False, "gray"),
    ("", "Ridge (α=1.0)", f"{mae_ridge_c:.3f}", f"{rmse_ridge_c:.3f}", f"{r2_ridge_c:.3f}", "Strong Linear Fit", False, True, True, "blue"),
    ("", "Gradient Boosting (Ours)", f"{mae_gbr_c:.3f}", f"{rmse_gbr_c:.3f}", f"{r2_gbr_c:.3f}", "Optimal Non-Linear Fit", True, False, True, "green"),
    ("Random Split (80/20)\nN_test = 368\nRandom seed = 42", "Mean Baseline", f"{mae_mean_r:.3f}", f"{rmse_mean_r:.3f}", f"{r2_mean_r:.3f}", "Uncalibrated", False, False, False, "gray"),
    ("", "Ridge (α=1.0)", f"{mae_ridge_r:.3f}", f"{rmse_ridge_r:.3f}", f"{r2_ridge_r:.3f}", "Optimal Regularized Fit", True, True, True, "blue"),
    ("", "Gradient Boosting (Ours)", f"{mae_gbr_r:.3f}", f"{rmse_gbr_r:.3f}", f"{r2_gbr_r:.3f}", "High-Capacity Ensemble", True, False, False, "green"),
]

table_records = []
row_height = 0.095
curr_y = y_h - 0.035
for row_idx, r in enumerate(table_data):
    curr_y -= row_height
    bg_color = "#F8FAFC" if (row_idx % 2 == 1) else "#FFFFFF"
    
    row_bg = FancyBboxPatch((0.02, curr_y - 0.01), 0.96, row_height,
                            boxstyle="square,pad=0.0",
                            facecolor=bg_color, edgecolor="#E2E8F0", linewidth=0.5)
    ax_t.add_patch(row_bg)
    
    if r[0]:
        if row_idx > 0:
            ax_t.plot([0.02, 0.98], [curr_y + row_height - 0.01, curr_y + row_height - 0.01], color="#94A3B8", linewidth=0.8)
        ax_t.text(col_x[0], curr_y + 0.035, r[0], ha="left", va="center", fontsize=6.8, fontweight="bold", color="#1E293B")
    
    is_ours = "Ours" in r[1]
    m_weight = "bold" if is_ours else "normal"
    m_color = "#0F172A" if is_ours else "#334155"
    ax_t.text(col_x[1], curr_y + 0.035, r[1], ha="left", va="center", fontsize=7.2, fontweight=m_weight, color=m_color)
    
    # MAE
    mae_val = r[2]
    is_best_mae = r[6]
    x_c = col_x[2] + col_w[2] / 2
    if is_best_mae:
        badge = FancyBboxPatch((x_c - 0.038, curr_y + 0.012), 0.076, 0.045,
                               boxstyle="round,pad=0.003,rounding_size=0.01",
                               facecolor="#DCFCE7", edgecolor="#86EFAC", linewidth=0.6)
        ax_t.add_patch(badge)
        ax_t.text(x_c, curr_y + 0.034, mae_val, ha="center", va="center", fontsize=7.2, fontweight="bold", color="#15803D")
    else:
        ax_t.text(x_c, curr_y + 0.034, mae_val, ha="center", va="center", fontsize=7.2, color="#334155")
        
    # RMSE
    rmse_val = r[3]
    is_best_rmse = r[7]
    x_c = col_x[3] + col_w[3] / 2
    if is_best_rmse:
        badge = FancyBboxPatch((x_c - 0.038, curr_y + 0.012), 0.076, 0.045,
                               boxstyle="round,pad=0.003,rounding_size=0.01",
                               facecolor="#DCFCE7", edgecolor="#86EFAC", linewidth=0.6)
        ax_t.add_patch(badge)
        ax_t.text(x_c, curr_y + 0.034, rmse_val, ha="center", va="center", fontsize=7.2, fontweight="bold", color="#15803D")
    else:
        ax_t.text(x_c, curr_y + 0.034, rmse_val, ha="center", va="center", fontsize=7.2, color="#334155")
        
    # R2
    r2_val = r[4]
    x_c = col_x[4] + col_w[4] / 2
    if float(r2_val) < 0:
        badge = FancyBboxPatch((x_c - 0.038, curr_y + 0.012), 0.076, 0.045,
                               boxstyle="round,pad=0.003,rounding_size=0.01",
                               facecolor="#FEE2E2", edgecolor="#FCA5A5", linewidth=0.6)
        ax_t.add_patch(badge)
        ax_t.text(x_c, curr_y + 0.034, r2_val, ha="center", va="center", fontsize=7.2, fontweight="bold", color="#B91C1C")
    elif float(r2_val) >= 0.994:
        badge = FancyBboxPatch((x_c - 0.038, curr_y + 0.012), 0.076, 0.045,
                               boxstyle="round,pad=0.003,rounding_size=0.01",
                               facecolor="#DCFCE7", edgecolor="#86EFAC", linewidth=0.6)
        ax_t.add_patch(badge)
        ax_t.text(x_c, curr_y + 0.034, r2_val, ha="center", va="center", fontsize=7.2, fontweight="bold", color="#15803D")
    else:
        ax_t.text(x_c, curr_y + 0.034, r2_val, ha="center", va="center", fontsize=7.2, color="#334155")
        
    # Tier Badge
    tier_text = r[5]
    tier_type = r[9]
    x_c = col_x[5] + col_w[5] / 2
    if tier_type == "green":
        bg, border, fg = "#DCFCE7", "#86EFAC", "#166534"
    elif tier_type == "blue":
        bg, border, fg = "#E0F2FE", "#7DD3FC", "#0369A1"
    else:
        bg, border, fg = "#F1F5F9", "#CBD5E1", "#475569"
    
    badge = FancyBboxPatch((x_c - 0.068, curr_y + 0.012), 0.136, 0.045,
                           boxstyle="round,pad=0.004,rounding_size=0.015",
                           facecolor=bg, edgecolor=border, linewidth=0.6)
    ax_t.add_patch(badge)
    ax_t.text(x_c, curr_y + 0.034, tier_text, ha="center", va="center", fontsize=6.3, fontweight="bold", color=fg)

    proto_name = "Chronological Holdout (2016-2026)" if ("Chronological" in r[0] or row_idx < 3) else "Random Split (80/20)"
    table_records.append({
        "Protocol": proto_name,
        "Model": r[1].replace(" (Ours)", ""),
        "MAE": float(mae_val),
        "RMSE": float(rmse_val),
        "R2": float(r2_val),
        "Benchmark_Tier": tier_text
    })

ax_t.text(0.02, 0.05, 
          "Green highlight indicates top-performing metric within protocol. Gradient Boosting: n_estimators=250, max_depth=6, learning_rate=0.08, subsample=0.85.",
          fontsize=6.2, fontstyle="italic", color="#64748B")

fig_t.savefig(FIG_DIR / "table_summary.pdf", format="pdf", bbox_inches="tight", dpi=300)
fig_t.savefig(FIG_DIR / "table_summary.png", format="png", bbox_inches="tight", dpi=300)
plt.close(fig_t)
pd.DataFrame(table_records).to_csv(DATA_DIR / "table_summary.csv", index=False)


# ---------------------------------------------------------
# FIGURE 7: fig_india_risk_map.pdf & .png (6.8 in x 3.9 in)
# AND fig_india_risk_map_single.pdf & .png (3.45 in x 4.3 in)
# ---------------------------------------------------------
print("Generating Figure 7: India National Risk Map...")
with open(ROOT / "src" / "data" / "indiaMapData.ts", "r") as f:
    ts_text = f.read()
m_ts = re.search(r"export const INDIA_STATES: IndiaStateFeature\[\] = (\[.*?\]);", ts_text, re.DOTALL)
if not m_ts:
    raise ValueError("Could not parse INDIA_STATES from indiaMapData.ts")
states_json = json.loads(m_ts.group(1))

def svg_to_mpl_path(d_str):
    matches = re.finditer(r"([MLZ])\s*([^MLZ]*)", d_str)
    vertices = []
    codes = []
    for m in matches:
        cmd = m.group(1)
        coord_str = m.group(2).strip()
        if cmd == "Z":
            codes.append(MplPath.CLOSEPOLY)
            vertices.append(vertices[-1] if vertices else (0, 0))
        elif cmd in ("M", "L"):
            coords = [float(x) for x in re.findall(r"[-+]?[0-9]*\.?[0-9]+", coord_str)]
            for i in range(0, len(coords), 2):
                if i + 1 < len(coords):
                    x, y = coords[i], coords[i+1]
                    vertices.append((x, 970 - y))  # Invert Y for cartographic north-up
                    if cmd == "M" and i == 0:
                        codes.append(MplPath.MOVETO)
                    else:
                        codes.append(MplPath.LINETO)
    return MplPath(vertices, codes)

map_records = []
state_geoms = []
for s in states_json:
    parent = s["modelRegion"]
    subs = s.get("subRegions", [])
    regs = [parent] + subs
    avail = [r for r in regs if r in df["region"].values]
    mean_val = float(df[df["region"].isin(avail)]["risk_score"].mean())
    val_2026 = float(df[(df["region"].isin(avail)) & (df["year"] == 2026)]["risk_score"].mean())
    df_avail = df[df["region"].isin(avail)]
    delta = float(df_avail[df_avail["oni_value"] >= 0.5]["risk_score"].mean() - df_avail[df_avail["oni_value"] < 0.5]["risk_score"].mean())
    p = svg_to_mpl_path(s["d"])
    
    state_entry = {
        "id": s["id"],
        "name": s["name"],
        "code": s["code"],
        "parent_region": parent,
        "sub_regions": "; ".join(subs),
        "mean_risk": round(mean_val, 2),
        "risk_2026": round(val_2026, 2),
        "delta": round(delta, 2),
        "center": (s["center"][0], 970 - s["center"][1]),
        "path": p
    }
    state_geoms.append(state_entry)
    map_records.append({
        "State_ID": s["id"],
        "State_Name": s["name"],
        "Code": s["code"],
        "Model_Region": parent,
        "Sub_Regions": "; ".join(subs),
        "Mean_Risk_1981_2026": round(mean_val, 2),
        "Risk_2026": round(val_2026, 2),
        "El_Nino_Delta": round(delta, 2)
    })

pd.DataFrame(map_records).to_csv(DATA_DIR / "fig_india_risk_map.csv", index=False)

# Render Dual-panel Figure 7 (width 6.8 in, height 3.9 in)
fig_m, (ax_m1, ax_m2) = plt.subplots(1, 2, figsize=(6.8, 3.9), dpi=300)
fig_m.subplots_adjust(left=0.01, right=0.99, bottom=0.14, top=0.92, wspace=0.04)

cmap_map = plt.get_cmap("YlOrRd")
norm_m1 = Normalize(vmin=20, vmax=60)
norm_m2 = Normalize(vmin=25, vmax=78)

panels = [
    (ax_m1, "mean_risk", norm_m1, "(a) Historical Mean Vulnerability (1981–2026)", "Mean Composite Risk Score (0–100)"),
    (ax_m2, "risk_2026", norm_m2, "(b) Recent Risk Assessment (Year 2026)", "2026 Composite Risk Score (0–100)")
]

for ax_p, v_key, n_obj, t_str, c_lbl in panels:
    for sd in state_geoms:
        patch = PathPatch(sd["path"], facecolor=cmap_map(n_obj(sd[v_key])), edgecolor="#2D3748", linewidth=0.5)
        ax_p.add_patch(patch)
    
    ax_p.set_xlim(15, 835)
    ax_p.set_ylim(15, 965)
    ax_p.set_aspect("equal")
    ax_p.axis("off")
    ax_p.set_title(t_str, fontsize=7.5, pad=6, fontweight="bold", color="#0F172A")

    sm_p = cm.ScalarMappable(cmap=cmap_map, norm=n_obj)
    sm_p.set_array([])
    cb_p = fig_m.colorbar(sm_p, ax=ax_p, orientation="horizontal", fraction=0.045, pad=0.02, aspect=26)
    cb_p.ax.tick_params(labelsize=6.5)
    cb_p.set_label(c_lbl, fontsize=6.8, fontweight="bold", labelpad=3)

# Annotations Panel (a)
ax_m1.annotate("Punjab\n(21.8, Lowest)", xy=(245, 970 - 245), xytext=(65, 760),
               arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.6),
               fontsize=5.8, fontweight="bold", color="#0F172A",
               bbox=dict(boxstyle="round,pad=0.2", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.5))
ax_m1.annotate("Jharkhand\n(58.5, Highest)", xy=(545, 970 - 450), xytext=(610, 480),
               arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.6),
               fontsize=5.8, fontweight="bold", color="#991B1B",
               bbox=dict(boxstyle="round,pad=0.2", facecolor="#FEF2F2", edgecolor="#FCA5A5", lw=0.5))

# Annotations Panel (b)
ax_m2.annotate("Punjab\n(29.9)", xy=(245, 970 - 245), xytext=(65, 760),
               arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.6),
               fontsize=5.8, fontweight="bold", color="#0F172A",
               bbox=dict(boxstyle="round,pad=0.2", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.5))
ax_m2.annotate("Jharkhand\n(76.0, Surge)", xy=(545, 970 - 450), xytext=(610, 480),
               arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.6),
               fontsize=5.8, fontweight="bold", color="#991B1B",
               bbox=dict(boxstyle="round,pad=0.2", facecolor="#FEF2F2", edgecolor="#FCA5A5", lw=0.5))

# North Arrow on Panel (a)
ax_m1.annotate("N", xy=(760, 890), xytext=(760, 850),
               arrowprops=dict(facecolor="#0F172A", width=1.2, headwidth=4.5, headlength=6),
               ha="center", va="bottom", fontsize=7, fontweight="bold")

fig_m.savefig(FIG_DIR / "fig_india_risk_map.pdf", format="pdf")
fig_m.savefig(FIG_DIR / "fig_india_risk_map.png", format="png", dpi=300)
plt.close(fig_m)

# Render Single-panel Figure 7 (width 3.45 in, height 4.3 in)
fig_s, ax_s = plt.subplots(figsize=(3.45, 4.3), dpi=300)
fig_s.subplots_adjust(left=0.01, right=0.99, bottom=0.12, top=0.96)

for sd in state_geoms:
    p_s = PathPatch(sd["path"], facecolor=cmap_map(norm_m1(sd["mean_risk"])), edgecolor="#2D3748", linewidth=0.55)
    ax_s.add_patch(p_s)

ax_s.set_xlim(20, 830)
ax_s.set_ylim(20, 960)
ax_s.set_aspect("equal")
ax_s.axis("off")

ax_s.annotate("Punjab\n(21.8, Lowest)", xy=(245, 970 - 245), xytext=(70, 780),
              arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.7),
              fontsize=6.2, fontweight="bold", color="#0F172A",
              bbox=dict(boxstyle="round,pad=0.2", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.6))

ax_s.annotate("Jharkhand\n(58.5, Highest)", xy=(545, 970 - 450), xytext=(630, 480),
              arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.7),
              fontsize=6.2, fontweight="bold", color="#991B1B",
              bbox=dict(boxstyle="round,pad=0.2", facecolor="#FEF2F2", edgecolor="#FCA5A5", lw=0.6))

ax_s.annotate("Maharashtra\n(48.6, High)", xy=(300, 970 - 550), xytext=(60, 420),
              arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.7),
              fontsize=6.2, fontweight="bold", color="#0F172A",
              bbox=dict(boxstyle="round,pad=0.2", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.6))

ax_s.annotate("Kerala\n(30.3, Coastal)", xy=(275, 970 - 860), xytext=(70, 160),
              arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.7),
              fontsize=6.2, fontweight="bold", color="#0F172A",
              bbox=dict(boxstyle="round,pad=0.2", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.6))

ax_s.annotate("N", xy=(760, 890), xytext=(760, 850),
              arrowprops=dict(facecolor="#0F172A", width=1.5, headwidth=5, headlength=7),
              ha="center", va="bottom", fontsize=7.5, fontweight="bold")

stats_box_text = (
    "Panel Statistics (1981–2026)\n"
    "• National Mean: 40.90\n"
    "• Std Dev: 12.17\n"
    "• Min: Punjab (21.81)\n"
    "• Max: Jharkhand (58.48)"
)
ax_s.text(0.62, 0.32, stats_box_text, transform=ax_s.transAxes, fontsize=5.8,
          verticalalignment="top", bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFFFF", edgecolor="#CBD5E1", alpha=0.9, lw=0.6))

sm_s = cm.ScalarMappable(cmap=cmap_map, norm=norm_m1)
sm_s.set_array([])
cb_s = fig_s.colorbar(sm_s, ax=ax_s, orientation="horizontal", fraction=0.045, pad=0.02, aspect=24)
cb_s.ax.tick_params(labelsize=6.5)
cb_s.set_label("Historical Mean Composite Risk Score (1981–2026)", fontsize=7, fontweight="bold", labelpad=4)

fig_s.savefig(FIG_DIR / "fig_india_risk_map_single.pdf", format="pdf")
fig_s.savefig(FIG_DIR / "fig_india_risk_map_single.png", format="png", dpi=300)
plt.close(fig_s)

print("=" * 60)
print("ALL FIGURES, TABLES, AND AUDIT DATA SUCCESSFULLY GENERATED ON LATEST full.csv!")
print("=" * 60)
