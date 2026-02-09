"""
WASH Risk Analysis for Dar es Salaam Wards
===========================================

Computes a latent WASH risk index for each ward using evidence-based
weights on standardised covariates, applies ICAR-style spatial smoothing,
classifies wards into risk categories, identifies primary risk drivers,
and evaluates three intervention scenarios.

Authors: Ernest Moyo & Rodden Chikonzo, 7Square Inc
"""

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

# ──────────────────────────────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────────────────────────────

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "simulated"
OUTPUT_DIR = PROJECT_DIR / "outputs"

GPKG_FILE = DATA_DIR / "dar_wards_full.gpkg"
CSV_FILE = DATA_DIR / "dar_ward_combined.csv"

# Evidence-based weights for Mode B latent risk index
# Positive weight = increases risk, negative weight = decreases risk
# Absolute values sum to 1.0 for interpretability
WEIGHTS = {
    "continuity_hours":          -0.20,
    "piped_coverage":            -0.18,
    "improved_sanitation_share": -0.18,
    "fsm_access_score":          -0.12,
    "informal_settlement":       +0.10,
    "log_population_density":    +0.07,
    "flood_prone":               +0.15,
}

# Spatial smoothing parameters (ICAR-style simple neighbour averaging)
SELF_WEIGHT = 0.70       # weight on own value
NEIGHBOUR_WEIGHT = 0.30  # weight on mean of neighbours
N_NEIGHBOURS = 4         # number of nearest neighbours

# Risk category thresholds (0-100 scale)
RISK_BINS = [0, 20, 40, 60, 80, 100]
RISK_LABELS = ["very_low", "low", "moderate", "high", "very_high"]

# Covariate display names for reporting
COVARIATE_NAMES = {
    "continuity_hours":          "Water continuity (hrs/day)",
    "piped_coverage":            "Piped water coverage",
    "improved_sanitation_share": "Improved sanitation share",
    "fsm_access_score":          "FSM access score",
    "informal_settlement":       "Informal settlement",
    "log_population_density":    "Population density (log)",
    "flood_prone":               "Flood exposure",
}


# ──────────────────────────────────────────────────────────────────────
# STEP 1: LOAD DATA
# ──────────────────────────────────────────────────────────────────────

def load_data():
    """Load ward geodataframe and combined tabular data."""
    print("Loading data...")
    gdf = gpd.read_file(GPKG_FILE)
    csv = pd.read_csv(CSV_FILE)
    print(f"  GeoPackage: {len(gdf)} wards with {len(gdf.columns)} columns")
    print(f"  CSV:        {len(csv)} wards with {len(csv.columns)} columns")
    return gdf, csv


# ──────────────────────────────────────────────────────────────────────
# STEP 2: BUILD COVARIATE MATRIX
# ──────────────────────────────────────────────────────────────────────

def build_covariate_matrix(df):
    """
    Build the covariate matrix from raw data.

    All continuous variables are standardised (z-score).
    Binary variables (informal_settlement) are kept as-is.
    Population density is log-transformed before standardisation.

    Returns:
        covariates: DataFrame with standardised covariates
        raw_covariates: DataFrame with raw (unstandardised) values
        means: Series of means for each continuous covariate
        stds: Series of stds for each continuous covariate
    """
    print("\nBuilding covariate matrix...")

    raw = pd.DataFrame(index=df.index)
    raw["continuity_hours"] = df["continuity_hours"].values
    raw["piped_coverage"] = df["piped_coverage"].values
    raw["improved_sanitation_share"] = df["improved_sanitation_share"].values
    raw["fsm_access_score"] = df["fsm_access_score"].values
    raw["informal_settlement"] = df["informal_settlement"].values
    raw["log_population_density"] = np.log(df["population_density"].values)
    raw["flood_prone"] = df["flood_prone"].values

    # Standardise continuous variables (not informal_settlement which is binary)
    continuous_vars = [
        "continuity_hours", "piped_coverage", "improved_sanitation_share",
        "fsm_access_score", "log_population_density", "flood_prone",
    ]

    means = raw[continuous_vars].mean()
    stds = raw[continuous_vars].std()

    covariates = raw.copy()
    for var in continuous_vars:
        covariates[var] = (raw[var] - means[var]) / stds[var]

    print(f"  Covariates: {list(covariates.columns)}")
    print(f"  Standardised: {continuous_vars}")
    print(f"  Binary (not standardised): informal_settlement")

    return covariates, raw, means, stds


# ──────────────────────────────────────────────────────────────────────
# STEP 3: COMPUTE LATENT RISK INDEX (MODE B)
# ──────────────────────────────────────────────────────────────────────

def compute_risk_index(covariates):
    """
    Compute the latent risk index as a weighted sum of standardised covariates.

    Mode B: Uses evidence-based weights rather than data-driven (PCA/factor).
    Negative weights mean the variable is protective (more = less risk).
    """
    print("\nComputing latent risk index (Mode B: evidence-based weights)...")

    risk_raw = np.zeros(len(covariates))
    for var, weight in WEIGHTS.items():
        risk_raw += weight * covariates[var].values

    print(f"  Weight sum (absolute): {sum(abs(w) for w in WEIGHTS.values()):.2f}")
    print(f"  Raw risk range: [{risk_raw.min():.3f}, {risk_raw.max():.3f}]")

    return risk_raw


# ──────────────────────────────────────────────────────────────────────
# STEP 4: ICAR-STYLE SPATIAL SMOOTHING
# ──────────────────────────────────────────────────────────────────────

def spatial_smoothing(gdf, risk_raw):
    """
    Apply ICAR-style spatial smoothing using simple neighbour averaging.

    For each ward:
        smoothed = SELF_WEIGHT * own_value + NEIGHBOUR_WEIGHT * mean(neighbours)

    Neighbours are the N_NEIGHBOURS nearest wards by centroid distance.
    """
    print("\nApplying ICAR-style spatial smoothing...")
    print(f"  Self weight: {SELF_WEIGHT}, Neighbour weight: {NEIGHBOUR_WEIGHT}")
    print(f"  Number of neighbours: {N_NEIGHBOURS}")

    n = len(gdf)
    centroids = np.column_stack([
        gdf.geometry.centroid.x.values,
        gdf.geometry.centroid.y.values,
    ])

    smoothed = risk_raw.copy()
    for i in range(n):
        dists = np.sqrt(((centroids - centroids[i]) ** 2).sum(axis=1))
        dists[i] = np.inf  # exclude self
        neighbours = np.argsort(dists)[:N_NEIGHBOURS]
        smoothed[i] = SELF_WEIGHT * risk_raw[i] + NEIGHBOUR_WEIGHT * risk_raw[neighbours].mean()

    print(f"  Smoothed risk range: [{smoothed.min():.3f}, {smoothed.max():.3f}]")

    return smoothed


# ──────────────────────────────────────────────────────────────────────
# STEP 5: RESCALE TO 0-100 AND CLASSIFY
# ──────────────────────────────────────────────────────────────────────

def rescale_and_classify(smoothed_risk):
    """
    Rescale smoothed risk to 0-100 index and assign risk categories.

    Returns:
        risk_score: array of 0-100 scores
        risk_category: list of category labels
    """
    print("\nRescaling to 0-100 risk index...")

    r_min = smoothed_risk.min()
    r_max = smoothed_risk.max()
    risk_score = (smoothed_risk - r_min) / (r_max - r_min) * 100.0
    risk_score = np.round(risk_score, 2)

    risk_category = pd.cut(
        risk_score,
        bins=RISK_BINS,
        labels=RISK_LABELS,
        include_lowest=True,
        right=True,
    )

    print(f"  Risk score range: [{risk_score.min():.1f}, {risk_score.max():.1f}]")
    cat_counts = pd.Series(risk_category).value_counts().sort_index()
    for cat, count in cat_counts.items():
        print(f"    {cat}: {count} wards")

    return risk_score, risk_category


# ──────────────────────────────────────────────────────────────────────
# STEP 6: IDENTIFY PRIMARY RISK DRIVER
# ──────────────────────────────────────────────────────────────────────

def identify_primary_drivers(covariates):
    """
    For each ward, find the covariate contributing most to risk.

    Contribution is measured as |weight * standardised_value| with
    the sign of (weight * value) being positive (i.e., adding to risk).
    The covariate with the largest positive contribution is the primary driver.
    """
    print("\nIdentifying primary risk drivers...")

    contributions = pd.DataFrame(index=covariates.index)
    for var, weight in WEIGHTS.items():
        # Contribution to risk (positive = increases risk)
        contributions[var] = weight * covariates[var].values

    # For each ward, find the variable with the largest positive contribution
    primary_drivers = []
    for i in range(len(covariates)):
        row = contributions.iloc[i]
        driver_var = row.idxmax()  # variable contributing most to higher risk
        primary_drivers.append(driver_var)

    driver_counts = pd.Series(primary_drivers).value_counts()
    print("  Primary driver distribution:")
    for driver, count in driver_counts.items():
        print(f"    {COVARIATE_NAMES.get(driver, driver)}: {count} wards")

    return primary_drivers


# ──────────────────────────────────────────────────────────────────────
# STEP 7: INTERVENTION SCENARIOS
# ──────────────────────────────────────────────────────────────────────

def run_scenarios(gdf, csv_df, raw_covariates, means, stds):
    """
    Run three intervention scenarios and compute new risk scores.

    Scenario A: "Improve water continuity"
        Set continuity_hours to 16 for all wards currently below 8.

    Scenario B: "Upgrade sanitation"
        Set improved_sanitation_share to 0.80 for all wards below 0.50.

    Scenario C: "Combined WASH package"
        Both A and B together.

    Returns DataFrame with baseline and scenario risk scores.
    """
    print("\nRunning intervention scenarios...")

    def compute_scenario_risk(modified_raw):
        """Standardise, compute risk, smooth, rescale for a scenario."""
        continuous_vars = [
            "continuity_hours", "piped_coverage", "improved_sanitation_share",
            "fsm_access_score", "log_population_density", "flood_prone",
        ]
        cov = modified_raw.copy()
        for var in continuous_vars:
            cov[var] = (modified_raw[var] - means[var]) / stds[var]

        risk_raw = np.zeros(len(cov))
        for var, weight in WEIGHTS.items():
            risk_raw += weight * cov[var].values

        # Spatial smoothing
        n = len(gdf)
        centroids = np.column_stack([
            gdf.geometry.centroid.x.values,
            gdf.geometry.centroid.y.values,
        ])
        smoothed = risk_raw.copy()
        for i in range(n):
            dists = np.sqrt(((centroids - centroids[i]) ** 2).sum(axis=1))
            dists[i] = np.inf
            neighbours = np.argsort(dists)[:N_NEIGHBOURS]
            smoothed[i] = SELF_WEIGHT * risk_raw[i] + NEIGHBOUR_WEIGHT * risk_raw[neighbours].mean()

        # Rescale using the SAME min/max as baseline for comparability
        return smoothed

    # --- Baseline (already computed, but recompute for consistency) ---
    baseline_smoothed = compute_scenario_risk(raw_covariates)
    baseline_min = baseline_smoothed.min()
    baseline_max = baseline_smoothed.max()
    baseline_score = (baseline_smoothed - baseline_min) / (baseline_max - baseline_min) * 100.0

    # --- Scenario A: Improve water continuity ---
    raw_a = raw_covariates.copy()
    mask_a = raw_a["continuity_hours"] < 8
    raw_a.loc[mask_a, "continuity_hours"] = 16.0
    n_affected_a = mask_a.sum()
    print(f"  Scenario A: 'Improve water continuity' - {n_affected_a} wards affected")

    smoothed_a = compute_scenario_risk(raw_a)
    score_a = (smoothed_a - baseline_min) / (baseline_max - baseline_min) * 100.0
    score_a = np.clip(score_a, 0, 100)

    # --- Scenario B: Upgrade sanitation ---
    raw_b = raw_covariates.copy()
    mask_b = raw_b["improved_sanitation_share"] < 0.50
    raw_b.loc[mask_b, "improved_sanitation_share"] = 0.80
    n_affected_b = mask_b.sum()
    print(f"  Scenario B: 'Upgrade sanitation' - {n_affected_b} wards affected")

    smoothed_b = compute_scenario_risk(raw_b)
    score_b = (smoothed_b - baseline_min) / (baseline_max - baseline_min) * 100.0
    score_b = np.clip(score_b, 0, 100)

    # --- Scenario C: Combined WASH package ---
    raw_c = raw_covariates.copy()
    raw_c.loc[mask_a, "continuity_hours"] = 16.0
    raw_c.loc[mask_b, "improved_sanitation_share"] = 0.80
    n_affected_c = (mask_a | mask_b).sum()
    print(f"  Scenario C: 'Combined WASH package' - {n_affected_c} wards affected")

    smoothed_c = compute_scenario_risk(raw_c)
    score_c = (smoothed_c - baseline_min) / (baseline_max - baseline_min) * 100.0
    score_c = np.clip(score_c, 0, 100)

    # Compute reductions
    reduction_a = np.where(
        baseline_score > 0,
        (baseline_score - score_a) / baseline_score * 100.0,
        0.0,
    )
    reduction_b = np.where(
        baseline_score > 0,
        (baseline_score - score_b) / baseline_score * 100.0,
        0.0,
    )
    reduction_c = np.where(
        baseline_score > 0,
        (baseline_score - score_c) / baseline_score * 100.0,
        0.0,
    )

    scenario_df = pd.DataFrame({
        "ward_id": csv_df["ward_id"].values,
        "baseline_risk": np.round(baseline_score, 2),
        "scenario_a_risk": np.round(score_a, 2),
        "scenario_b_risk": np.round(score_b, 2),
        "scenario_c_risk": np.round(score_c, 2),
        "reduction_a_pct": np.round(reduction_a, 2),
        "reduction_b_pct": np.round(reduction_b, 2),
        "reduction_c_pct": np.round(reduction_c, 2),
    })

    # Summary statistics for scenarios
    print(f"\n  Scenario impact summary (mean risk reduction %):")
    print(f"    A (water continuity): {scenario_df['reduction_a_pct'].mean():.1f}%")
    print(f"    B (sanitation):       {scenario_df['reduction_b_pct'].mean():.1f}%")
    print(f"    C (combined):         {scenario_df['reduction_c_pct'].mean():.1f}%")

    return scenario_df


# ──────────────────────────────────────────────────────────────────────
# STEP 8: SAVE OUTPUTS
# ──────────────────────────────────────────────────────────────────────

def save_outputs(gdf, csv_df, risk_score, risk_category, primary_drivers,
                 raw_covariates, scenario_df):
    """Save all output files."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\nSaving outputs to {OUTPUT_DIR}/...")

    n = len(gdf)

    # Risk rank (1 = highest risk)
    risk_rank = pd.Series(risk_score).rank(ascending=False, method="min").astype(int).values

    # ── risk_surface.geojson ──
    risk_gdf = gdf[["ward_id", "ward_name", "district", "geometry"]].copy()
    risk_gdf["risk_score"] = risk_score
    risk_gdf["risk_rank"] = risk_rank
    risk_gdf["risk_category"] = np.asarray(risk_category)
    risk_gdf["primary_driver"] = primary_drivers
    for col in raw_covariates.columns:
        risk_gdf[col] = raw_covariates[col].values

    # Convert to WGS84 for GeoJSON
    risk_gdf_wgs = risk_gdf.to_crs("EPSG:4326")
    risk_gdf_wgs.to_file(OUTPUT_DIR / "risk_surface.geojson", driver="GeoJSON")
    print(f"  Saved: risk_surface.geojson ({len(risk_gdf_wgs)} wards)")

    # ── risk_summary.csv ──
    summary = pd.DataFrame({
        "ward_id": csv_df["ward_id"].values,
        "ward_name": csv_df["ward_name"].values,
        "district": csv_df["district"].values,
        "risk_score": risk_score,
        "risk_rank": risk_rank,
        "risk_category": np.asarray(risk_category),
        "primary_driver": primary_drivers,
    })
    for col in raw_covariates.columns:
        summary[col] = raw_covariates[col].values
    if "diarrhoea_rate_per_1000" in csv_df.columns:
        summary["diarrhoea_rate_per_1000"] = csv_df["diarrhoea_rate_per_1000"].values
    summary = summary.sort_values("risk_rank")
    summary.to_csv(OUTPUT_DIR / "risk_summary.csv", index=False)
    print(f"  Saved: risk_summary.csv ({len(summary)} wards)")

    # ── scenario_results.csv ──
    scenario_df.to_csv(OUTPUT_DIR / "scenario_results.csv", index=False)
    print(f"  Saved: scenario_results.csv ({len(scenario_df)} wards)")

    # ── top_priority_wards.csv ──
    top20 = summary.head(20).copy()
    top20.to_csv(OUTPUT_DIR / "top_priority_wards.csv", index=False)
    print(f"  Saved: top_priority_wards.csv (top {len(top20)} highest-risk wards)")

    return summary


# ──────────────────────────────────────────────────────────────────────
# STEP 9: PRINT SUMMARY REPORT
# ──────────────────────────────────────────────────────────────────────

def print_summary_report(summary, scenario_df, csv_df):
    """Print a comprehensive summary report to the console."""
    sep = "=" * 70
    thin = "-" * 70

    print(f"\n\n{sep}")
    print("  WASH RISK ANALYSIS -- SUMMARY REPORT")
    print(f"  Dar es Salaam, Tanzania")
    print(sep)

    # Overall statistics
    print(f"\n1. OVERALL RISK DISTRIBUTION")
    print(thin)
    print(f"   Total wards analysed: {len(summary)}")
    print(f"   Mean risk score:      {summary['risk_score'].mean():.1f} / 100")
    print(f"   Median risk score:    {summary['risk_score'].median():.1f} / 100")
    print(f"   Std deviation:        {summary['risk_score'].std():.1f}")
    print(f"   Min:                  {summary['risk_score'].min():.1f}")
    print(f"   Max:                  {summary['risk_score'].max():.1f}")

    print(f"\n   Risk categories:")
    cat_counts = summary["risk_category"].value_counts()
    for cat in RISK_LABELS:
        count = cat_counts.get(cat, 0)
        pct = count / len(summary) * 100
        bar = "#" * int(pct / 2)
        print(f"     {cat:>10s}: {count:3d} wards ({pct:5.1f}%) {bar}")

    # District breakdown
    print(f"\n2. RISK BY DISTRICT")
    print(thin)
    district_stats = summary.groupby("district")["risk_score"].agg(
        ["mean", "median", "min", "max", "count"]
    ).round(1)
    district_stats = district_stats.sort_values("mean", ascending=False)
    print(f"   {'District':<15s} {'Mean':>6s} {'Median':>7s} {'Min':>6s} {'Max':>6s} {'Wards':>6s}")
    for dist, row in district_stats.iterrows():
        print(f"   {dist:<15s} {row['mean']:6.1f} {row['median']:7.1f} {row['min']:6.1f} {row['max']:6.1f} {int(row['count']):6d}")

    # Top 10 highest-risk wards
    print(f"\n3. TOP 10 HIGHEST-RISK WARDS")
    print(thin)
    top10 = summary.head(10)
    print(f"   {'Rank':>4s}  {'Ward':<25s} {'District':<12s} {'Score':>6s} {'Category':<10s} {'Primary Driver'}")
    for _, row in top10.iterrows():
        driver_name = COVARIATE_NAMES.get(row["primary_driver"], row["primary_driver"])
        print(f"   {row['risk_rank']:4d}  {row['ward_name']:<25s} {row['district']:<12s} "
              f"{row['risk_score']:6.1f} {row['risk_category']:<10s} {driver_name}")

    # Primary driver summary
    print(f"\n4. PRIMARY RISK DRIVERS")
    print(thin)
    driver_counts = summary["primary_driver"].value_counts()
    for driver, count in driver_counts.items():
        pct = count / len(summary) * 100
        name = COVARIATE_NAMES.get(driver, driver)
        print(f"   {name:<35s}: {count:3d} wards ({pct:5.1f}%)")

    # Scenario results
    print(f"\n5. INTERVENTION SCENARIO RESULTS")
    print(thin)
    scenarios = [
        ("A", "Improve water continuity", "scenario_a_risk", "reduction_a_pct"),
        ("B", "Upgrade sanitation", "scenario_b_risk", "reduction_b_pct"),
        ("C", "Combined WASH package", "scenario_c_risk", "reduction_c_pct"),
    ]
    for code, name, risk_col, red_col in scenarios:
        mean_baseline = scenario_df["baseline_risk"].mean()
        mean_scenario = scenario_df[risk_col].mean()
        mean_reduction = scenario_df[red_col].mean()
        max_reduction = scenario_df[red_col].max()
        print(f"\n   Scenario {code}: {name}")
        print(f"     Mean baseline risk:  {mean_baseline:.1f}")
        print(f"     Mean scenario risk:  {mean_scenario:.1f}")
        print(f"     Mean reduction:      {mean_reduction:.1f}%")
        print(f"     Max ward reduction:  {max_reduction:.1f}%")

    # Correlation with health outcome if available
    if "diarrhoea_rate_per_1000" in summary.columns:
        corr = summary["risk_score"].corr(summary["diarrhoea_rate_per_1000"])
        print(f"\n6. VALIDATION")
        print(thin)
        print(f"   Correlation (risk score vs diarrhoea rate): r = {corr:.3f}")
        print(f"   (Positive correlation supports construct validity of the index)")

    # Output files
    print(f"\n7. OUTPUT FILES")
    print(thin)
    for f in sorted(OUTPUT_DIR.glob("*")):
        size_kb = f.stat().st_size / 1024
        print(f"   {f.name:<30s}  ({size_kb:>8.1f} KB)")

    print(f"\n{sep}")
    print("  Analysis complete.")
    print(f"{sep}\n")


# ──────────────────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────────────────

def main():
    # Load data
    gdf, csv_df = load_data()

    # Build covariate matrix
    covariates, raw_covariates, means, stds = build_covariate_matrix(csv_df)

    # Compute latent risk index
    risk_raw = compute_risk_index(covariates)

    # Spatial smoothing
    smoothed_risk = spatial_smoothing(gdf, risk_raw)

    # Rescale and classify
    risk_score, risk_category = rescale_and_classify(smoothed_risk)

    # Identify primary risk drivers
    primary_drivers = identify_primary_drivers(covariates)

    # Run intervention scenarios
    scenario_df = run_scenarios(gdf, csv_df, raw_covariates, means, stds)

    # Save all outputs
    summary = save_outputs(
        gdf, csv_df, risk_score, risk_category, primary_drivers,
        raw_covariates, scenario_df,
    )

    # Print summary report
    print_summary_report(summary, scenario_df, csv_df)


if __name__ == "__main__":
    main()
