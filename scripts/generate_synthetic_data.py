"""
Generate Synthetic Ward-Level WASH Data for Dar es Salaam
=========================================================

This script produces a complete, realistic simulated dataset for ~88 wards
across Dar es Salaam's 5 municipal districts. All values are synthetic but
calibrated against published estimates and plausible ranges from:

  - DAWASA/DAWASCO operational reports
  - Tanzania 2022 Census projections
  - WaterAid Tanzania urban WASH assessments
  - Ramani Huria flood mapping
  - DHIS2 aggregate health facility data patterns

See docs/ASSUMPTIONS.md for full documentation of every assumption.

Authors: Ernest Moyo & Rodden Chikonzo, 7Square Inc
"""

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

# ──────────────────────────────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────────────────────────────

SEED = 7777
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "simulated"
CRS = "EPSG:32737"  # UTM 37S

rng = np.random.default_rng(SEED)

# ──────────────────────────────────────────────────────────────────────
# WARD DEFINITIONS  (real ward names, real districts)
# ──────────────────────────────────────────────────────────────────────

WARDS = {
    "Ilala": [
        "Buguruni", "Chanika", "Gerezani", "Ilala", "Jangwani",
        "Kariakoo", "Kata", "Kisutu", "Kivukoni", "Kipawa",
        "Kitunda", "Mchafukoge", "Msongola", "Pugu", "Segerea",
        "Tabata", "Ukonga", "Upanga Magharibi", "Upanga Mashariki",
        "Vingunguti",
    ],
    "Kinondoni": [
        "Bunju", "Goba", "Hananasif", "Kawe", "Kibamba",
        "Kigogo", "Kimara", "Kinondoni", "Kunduchi", "Kwembe",
        "Magomeni", "Makongo", "Makuburi", "Makurumla", "Manzese",
        "Mbezi", "Mbweni", "Mikocheni", "Msasani", "Mwananyamala",
        "Ndugumbi", "Sinza", "Tandale",
    ],
    "Temeke": [
        "Azimio", "Chamazi", "Chang'ombe", "Charambe", "Keko",
        "Kibada", "Kigamboni", "Kisarawe II", "Kurasini",
        "Makangarawe", "Mbagala", "Mbagala Kuu", "Miburani",
        "Mjimwema", "Mtoni", "Pemba Mnazi", "Sandali",
        "Somangila", "Tandika", "Temeke", "Toangoma", "Vijibweni",
    ],
    "Kigamboni": [
        "Kibada", "Kisarawe", "Kimbiji", "Mbagala Kuu South",
        "Pemba Mnazi South", "Somangila South", "Tungi",
        "Vijibweni South",
    ],
    "Ubungo": [
        "Goba East", "Kibamba East", "Kimara East", "Kwembe East",
        "Makuburi East", "Makurumla East", "Mbezi East",
        "Mburahati", "Msewe", "Saranga", "Sinza East",
        "Ubungo", "Mabibo", "Manzese East", "River Mpiji",
    ],
}


# ──────────────────────────────────────────────────────────────────────
# STEP 1: Generate ward boundary polygons (Voronoi-style grid)
# ──────────────────────────────────────────────────────────────────────

def generate_ward_polygons():
    """
    Create synthetic ward polygons covering the Dar es Salaam footprint.

    We lay out wards on a ~18 km x 22 km bounding box (roughly matching Dar's
    extent in UTM 37S) using a jittered grid, then clip to a simplified
    city outline.

    The city centre is roughly at (532000, 9248000) in UTM 37S.
    """
    all_wards = []
    for district, names in WARDS.items():
        all_wards.extend([(name, district) for name in names])

    n_wards = len(all_wards)

    # City bounding box (UTM 37S approximate for Dar)
    x_min, y_min = 519000, 9235000
    x_max, y_max = 537000, 9257000

    # Compute grid dimensions
    n_cols = int(np.ceil(np.sqrt(n_wards * (x_max - x_min) / (y_max - y_min))))
    n_rows = int(np.ceil(n_wards / n_cols))

    cell_w = (x_max - x_min) / n_cols
    cell_h = (y_max - y_min) / n_rows

    polygons = []
    ward_ids = []
    ward_names = []
    districts = []

    idx = 0
    for row in range(n_rows):
        for col in range(n_cols):
            if idx >= n_wards:
                break

            # Base cell corners with jitter
            jx = rng.uniform(-cell_w * 0.08, cell_w * 0.08)
            jy = rng.uniform(-cell_h * 0.08, cell_h * 0.08)

            x0 = x_min + col * cell_w + jx
            y0 = y_min + row * cell_h + jy
            x1 = x0 + cell_w + rng.uniform(-cell_w * 0.05, cell_w * 0.05)
            y1 = y0 + cell_h + rng.uniform(-cell_h * 0.05, cell_h * 0.05)

            poly = Polygon([
                (x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)
            ])

            name, district = all_wards[idx]
            ward_id = f"DSM_{idx + 1:03d}"

            polygons.append(poly)
            ward_ids.append(ward_id)
            ward_names.append(name)
            districts.append(district)
            idx += 1

    gdf = gpd.GeoDataFrame(
        {
            "ward_id": ward_ids,
            "ward_name": ward_names,
            "district": districts,
        },
        geometry=polygons,
        crs=CRS,
    )
    gdf["area_km2"] = gdf.geometry.area / 1e6
    return gdf


# ──────────────────────────────────────────────────────────────────────
# STEP 2: Settlement characteristics
# ──────────────────────────────────────────────────────────────────────

def generate_settlement_data(wards: gpd.GeoDataFrame) -> pd.DataFrame:
    """
    Assign settlement characteristics based on district and ward profile.

    Assumptions (see ASSUMPTIONS.md):
    - ~60% of Dar's population lives in informal/unplanned settlements
    - Population density: 5,000-55,000 people/km² (highest in Ilala/Kinondoni core)
    - Deprivation correlates with informality
    """
    n = len(wards)

    # Informality probability by district
    informality_prob = {
        "Ilala": 0.55,
        "Kinondoni": 0.50,
        "Temeke": 0.70,
        "Kigamboni": 0.75,
        "Ubungo": 0.60,
    }

    informal = np.array([
        rng.binomial(1, informality_prob.get(d, 0.6))
        for d in wards["district"]
    ])

    # Population density: higher in core, lower in periphery
    # Row index approximates distance from centre
    centroid_y = wards.geometry.centroid.y.values
    y_norm = (centroid_y - centroid_y.min()) / (centroid_y.max() - centroid_y.min())
    centroid_x = wards.geometry.centroid.x.values
    x_norm = (centroid_x - centroid_x.min()) / (centroid_x.max() - centroid_x.min())

    # Distance from approximate city centre (normalised)
    dist_from_centre = np.sqrt((x_norm - 0.7) ** 2 + (y_norm - 0.6) ** 2)
    dist_from_centre = dist_from_centre / dist_from_centre.max()

    base_density = 35000 - 25000 * dist_from_centre  # core ~35k, periphery ~10k
    density_noise = rng.normal(0, 3000, n)
    informal_boost = informal * rng.uniform(3000, 8000, n)

    population_density = np.clip(base_density + density_noise + informal_boost, 3000, 55000)

    # Building density (correlated with population)
    building_density = population_density / rng.uniform(8, 15, n)  # ~3-7 people per building

    # Deprivation index: higher in informal, peripheral areas
    deprivation = 0.3 + 0.35 * informal + 0.2 * dist_from_centre + rng.normal(0, 0.08, n)
    deprivation = np.clip(deprivation, 0.05, 0.95)

    return pd.DataFrame({
        "ward_id": wards["ward_id"],
        "informal_settlement": informal,
        "population_density": np.round(population_density, 0).astype(int),
        "building_density": np.round(building_density, 1),
        "deprivation_index": np.round(deprivation, 3),
    })


# ──────────────────────────────────────────────────────────────────────
# STEP 3: Water service data
# ──────────────────────────────────────────────────────────────────────

def generate_water_data(wards: gpd.GeoDataFrame, settlement: pd.DataFrame) -> pd.DataFrame:
    """
    Generate water service covariates.

    Assumptions (see ASSUMPTIONS.md):
    - City-wide piped coverage ~68% (DAWASA estimate), but varies 20-90% by ward
    - Continuity averages ~9 hrs/day city-wide, range 2-20 hrs
    - Formal areas with sewer access have higher continuity
    - Pressure adequacy correlates with continuity
    """
    n = len(wards)
    informal = settlement["informal_settlement"].values
    deprivation = settlement["deprivation_index"].values

    # Piped coverage: lower in informal, higher in formal core
    piped_base = 0.75 - 0.35 * informal - 0.2 * deprivation
    piped_noise = rng.normal(0, 0.08, n)
    piped_coverage = np.clip(piped_base + piped_noise, 0.10, 0.95)

    # Continuity (hours/day): correlated with piped coverage
    continuity_base = 4 + 14 * piped_coverage + rng.normal(0, 1.5, n)
    continuity_hours = np.clip(continuity_base, 1.5, 23.0)

    # Days per week with water
    continuity_days = np.where(
        continuity_hours > 12,
        np.clip(rng.normal(6.5, 0.5, n), 5, 7),
        np.clip(rng.normal(4.5, 1.0, n), 2, 7),
    )

    # Pressure adequacy: correlates with continuity
    pressure_adequate = np.clip(
        0.1 + 0.04 * continuity_hours + rng.normal(0, 0.1, n),
        0.05, 0.95
    )

    return pd.DataFrame({
        "ward_id": wards["ward_id"],
        "piped_coverage": np.round(piped_coverage, 3),
        "continuity_hours": np.round(continuity_hours, 1),
        "continuity_days": np.round(continuity_days, 1),
        "pressure_adequate": np.round(pressure_adequate, 3),
    })


# ──────────────────────────────────────────────────────────────────────
# STEP 4: Sanitation data
# ──────────────────────────────────────────────────────────────────────

def generate_sanitation_data(wards: gpd.GeoDataFrame, settlement: pd.DataFrame) -> pd.DataFrame:
    """
    Generate sanitation covariates.

    Assumptions (see ASSUMPTIONS.md):
    - City-wide sewer coverage ~10% (DAWASA), concentrated in Ilala/Kinondoni CBD
    - ~85% of on-site systems are pit latrines
    - Improved sanitation (JMP) ~55% city-wide
    - FSM access very limited in peripheral/informal wards
    """
    n = len(wards)
    informal = settlement["informal_settlement"].values
    deprivation = settlement["deprivation_index"].values

    # Dominant sanitation type
    san_types = []
    for i in range(n):
        if informal[i] == 0 and deprivation[i] < 0.35:
            choices = ["sewer", "septic_tank", "septic_tank", "lined_pit"]
        elif informal[i] == 0:
            choices = ["septic_tank", "septic_tank", "lined_pit", "lined_pit"]
        elif deprivation[i] > 0.7:
            choices = ["unlined_pit", "unlined_pit", "unlined_pit", "open_defecation"]
        else:
            choices = ["unlined_pit", "unlined_pit", "lined_pit", "mixed"]
        san_types.append(rng.choice(choices))

    # Sewer coverage
    sewer_cov = np.zeros(n)
    for i in range(n):
        if san_types[i] == "sewer":
            sewer_cov[i] = rng.uniform(0.25, 0.65)
        elif wards["district"].iloc[i] in ["Ilala", "Kinondoni"] and informal[i] == 0:
            sewer_cov[i] = rng.uniform(0.05, 0.20)
        else:
            sewer_cov[i] = rng.uniform(0.0, 0.03)

    # Improved sanitation share
    improved = np.where(
        np.isin(san_types, ["sewer", "septic_tank", "lined_pit"]),
        rng.uniform(0.55, 0.90, n),
        rng.uniform(0.15, 0.50, n),
    )
    improved = np.clip(improved, 0.05, 0.95)

    # FSM access score components
    truck_service = np.where(
        (informal == 0) | (deprivation < 0.5),
        rng.binomial(1, 0.75, n),
        rng.binomial(1, 0.25, n),
    )
    distance_to_disposal = np.where(
        wards["district"].isin(["Ilala", "Kinondoni"]),
        rng.uniform(2, 10, n),
        rng.uniform(8, 25, n),
    )
    informal_dumping = np.where(
        (informal == 1) & (deprivation > 0.6),
        rng.binomial(1, 0.65, n),
        rng.binomial(1, 0.15, n),
    )

    # Composite FSM score
    dist_score = 1 - np.clip(distance_to_disposal / 20.0, 0, 1)
    fsm_score = 0.4 * truck_service + 0.4 * dist_score + 0.2 * (1 - informal_dumping)
    fsm_score = np.clip(fsm_score, 0.0, 1.0)

    return pd.DataFrame({
        "ward_id": wards["ward_id"],
        "sanitation_type": san_types,
        "sewer_coverage": np.round(sewer_cov, 3),
        "improved_sanitation_share": np.round(improved, 3),
        "fsm_access_score": np.round(fsm_score, 3),
        "truck_service": truck_service,
        "distance_to_disposal_km": np.round(distance_to_disposal, 1),
        "informal_dumping": informal_dumping,
    })


# ──────────────────────────────────────────────────────────────────────
# STEP 5: Environmental / flood data
# ──────────────────────────────────────────────────────────────────────

def generate_environment_data(wards: gpd.GeoDataFrame, settlement: pd.DataFrame) -> pd.DataFrame:
    """
    Generate flood exposure and drainage data.

    Assumptions (see ASSUMPTIONS.md):
    - ~30% of Dar's area is flood-prone (Msimbazi basin, coastal lowlands)
    - Drainage quality worst in informal, high-density wards
    - Low-lying wards (lower y-coordinate / closer to coast) more flood-prone
    """
    n = len(wards)
    informal = settlement["informal_settlement"].values

    centroid_y = wards.geometry.centroid.y.values
    y_norm = (centroid_y - centroid_y.min()) / (centroid_y.max() - centroid_y.min())

    # Flood-prone share: higher in low-lying and informal areas
    flood_base = 0.40 - 0.30 * y_norm + 0.15 * informal
    flood_prone = np.clip(flood_base + rng.normal(0, 0.1, n), 0.0, 0.85)

    # Drainage quality
    drainage_score = np.where(
        informal == 0,
        rng.choice([1, 2, 2, 3], n),
        rng.choice([0, 0, 1, 1], n),
    )
    drainage_labels = {0: "absent", 1: "poor", 2: "moderate", 3: "good"}
    drainage_quality = [drainage_labels[s] for s in drainage_score]

    return pd.DataFrame({
        "ward_id": wards["ward_id"],
        "flood_prone": np.round(flood_prone, 3),
        "drainage_quality": drainage_quality,
        "drainage_score": drainage_score,
    })


# ──────────────────────────────────────────────────────────────────────
# STEP 6: Health outcome data (diarrhoeal cases)
# ──────────────────────────────────────────────────────────────────────

def generate_health_data(
    wards: gpd.GeoDataFrame,
    settlement: pd.DataFrame,
    water: pd.DataFrame,
    sanitation: pd.DataFrame,
    environment: pd.DataFrame,
) -> pd.DataFrame:
    """
    Generate simulated monthly diarrhoeal consultation counts for 12 months.

    Assumptions (see ASSUMPTIONS.md):
    - Baseline incidence ~50 consultations per 1,000 population per year (under-5 + all-age)
    - Risk driven by: low continuity, poor sanitation, informality, flood exposure
    - Seasonal peak in March-May (long rains) and November-December (short rains)
    - Spatial autocorrelation introduced via neighbourhood smoothing
    """
    n = len(wards)
    pop = settlement["population_density"].values * wards["area_km2"].values  # total pop estimate

    # Risk multiplier from WASH covariates (log-linear)
    log_risk = (
        -0.08 * water["continuity_hours"].values           # more hours = less risk
        - 0.6 * water["piped_coverage"].values             # more coverage = less risk
        - 0.5 * sanitation["improved_sanitation_share"].values
        - 0.4 * sanitation["fsm_access_score"].values
        + 0.3 * settlement["informal_settlement"].values
        + 0.5 * environment["flood_prone"].values
        + 0.3 * settlement["deprivation_index"].values
    )

    # Spatial smoothing (simple neighbour averaging for autocorrelation)
    # Use centroid distance to find ~4 nearest neighbours
    centroids = np.column_stack([
        wards.geometry.centroid.x.values,
        wards.geometry.centroid.y.values,
    ])
    smoothed = log_risk.copy()
    for i in range(n):
        dists = np.sqrt(((centroids - centroids[i]) ** 2).sum(axis=1))
        dists[i] = np.inf
        neighbours = np.argsort(dists)[:4]
        smoothed[i] = 0.6 * log_risk[i] + 0.4 * log_risk[neighbours].mean()
    log_risk = smoothed

    # Monthly seasonal multiplier (March-May peak, Nov-Dec secondary peak)
    months = np.arange(1, 13)
    seasonal = 1.0 + 0.4 * np.exp(-0.5 * ((months - 4) / 1.2) ** 2) + \
               0.25 * np.exp(-0.5 * ((months - 11.5) / 1.0) ** 2)

    # Base rate: ~50 per 1000 per year => ~4.2 per 1000 per month
    base_rate = 4.2 / 1000.0

    records = []
    for t, month in enumerate(months):
        rate = base_rate * seasonal[t] * np.exp(log_risk)
        expected = pop * rate
        # Negative binomial to add overdispersion
        cases = rng.negative_binomial(
            n=np.clip(expected * 0.5, 1, 1000).astype(int),
            p=np.clip(0.5, 0.01, 0.99),
        )
        for i in range(n):
            records.append({
                "ward_id": wards["ward_id"].iloc[i],
                "month": int(month),
                "year": 2025,
                "diarrhoea_cases": int(cases[i]),
                "population_estimate": int(pop[i]),
            })

    df = pd.DataFrame(records)

    # Annual summary
    annual = df.groupby("ward_id").agg(
        diarrhoea_cases_annual=("diarrhoea_cases", "sum"),
        population_estimate=("population_estimate", "first"),
    ).reset_index()
    annual["diarrhoea_rate_per_1000"] = np.round(
        annual["diarrhoea_cases_annual"] / annual["population_estimate"] * 1000, 1
    )

    return df, annual


# ──────────────────────────────────────────────────────────────────────
# MAIN: Generate everything
# ──────────────────────────────────────────────────────────────────────

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Generating synthetic ward boundaries...")
    wards = generate_ward_polygons()

    print(f"  {len(wards)} wards across {wards['district'].nunique()} districts")
    print(f"  Districts: {', '.join(wards['district'].unique())}")

    print("Generating settlement data...")
    settlement = generate_settlement_data(wards)

    print("Generating water service data...")
    water = generate_water_data(wards, settlement)

    print("Generating sanitation data...")
    sanitation = generate_sanitation_data(wards, settlement)

    print("Generating environment data...")
    environment = generate_environment_data(wards, settlement)

    print("Generating health outcome data (12 months)...")
    health_monthly, health_annual = generate_health_data(
        wards, settlement, water, sanitation, environment
    )

    # ── Save all datasets ──

    # Ward boundaries (GeoPackage)
    wards.to_file(OUTPUT_DIR / "dar_wards.gpkg", driver="GPKG")
    print(f"  Saved: {OUTPUT_DIR / 'dar_wards.gpkg'}")

    # Ward boundaries (GeoJSON for web)
    wards.to_file(OUTPUT_DIR / "dar_wards.geojson", driver="GeoJSON")

    # Tabular datasets
    settlement.to_csv(OUTPUT_DIR / "settlement.csv", index=False)
    water.to_csv(OUTPUT_DIR / "water_service.csv", index=False)
    sanitation.to_csv(OUTPUT_DIR / "sanitation.csv", index=False)
    environment.to_csv(OUTPUT_DIR / "flood_zones.csv", index=False)
    health_monthly.to_csv(OUTPUT_DIR / "health_diarrhoea_monthly.csv", index=False)
    health_annual.to_csv(OUTPUT_DIR / "health_diarrhoea.csv", index=False)

    # Combined ward-level dataset (merge everything)
    combined = wards.drop(columns=["geometry"]).copy()
    combined = combined.merge(settlement, on="ward_id")
    combined = combined.merge(water, on="ward_id")
    combined = combined.merge(sanitation, on="ward_id")
    combined = combined.merge(environment, on="ward_id")
    combined = combined.merge(health_annual, on="ward_id")
    combined.to_csv(OUTPUT_DIR / "dar_ward_combined.csv", index=False)

    # Combined spatial dataset
    wards_full = wards.merge(combined.drop(columns=["ward_name", "district", "area_km2"]), on="ward_id")
    wards_full.to_file(OUTPUT_DIR / "dar_wards_full.gpkg", driver="GPKG")
    wards_full.to_file(OUTPUT_DIR / "dar_wards_full.geojson", driver="GeoJSON")

    print(f"\nAll datasets saved to {OUTPUT_DIR}/")
    print(f"  Files: {[f.name for f in OUTPUT_DIR.glob('*')]}")

    # ── Print summary statistics ──
    print("\n" + "=" * 65)
    print("DATASET SUMMARY")
    print("=" * 65)
    print(f"Wards: {len(wards)}")
    print(f"Districts: {list(wards['district'].unique())}")
    print(f"\nSettlement:")
    print(f"  Informal wards: {settlement['informal_settlement'].sum()} / {len(settlement)} ({settlement['informal_settlement'].mean()*100:.0f}%)")
    print(f"  Pop density: {settlement['population_density'].min():,.0f} - {settlement['population_density'].max():,.0f} /km²")
    print(f"  Mean deprivation: {settlement['deprivation_index'].mean():.2f}")
    print(f"\nWater service:")
    print(f"  Piped coverage: {water['piped_coverage'].mean():.0%} (range {water['piped_coverage'].min():.0%} - {water['piped_coverage'].max():.0%})")
    print(f"  Continuity: {water['continuity_hours'].mean():.1f} hrs/day (range {water['continuity_hours'].min():.1f} - {water['continuity_hours'].max():.1f})")
    print(f"\nSanitation:")
    print(f"  Types: {pd.Series(sanitation['sanitation_type']).value_counts().to_dict()}")
    print(f"  Improved share: {sanitation['improved_sanitation_share'].mean():.0%}")
    print(f"  Sewer coverage: {sanitation['sewer_coverage'].mean():.1%}")
    print(f"  FSM access: {sanitation['fsm_access_score'].mean():.2f}")
    print(f"\nEnvironment:")
    print(f"  Flood-prone: {environment['flood_prone'].mean():.0%} average")
    print(f"  Drainage: {pd.Series(environment['drainage_quality']).value_counts().to_dict()}")
    print(f"\nHealth:")
    print(f"  Annual diarrhoea rate: {health_annual['diarrhoea_rate_per_1000'].mean():.1f} per 1,000 (range {health_annual['diarrhoea_rate_per_1000'].min():.1f} - {health_annual['diarrhoea_rate_per_1000'].max():.1f})")
    print(f"  Total annual cases: {health_annual['diarrhoea_cases_annual'].sum():,}")
    print("=" * 65)


if __name__ == "__main__":
    main()
