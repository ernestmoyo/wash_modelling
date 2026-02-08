# Architecture

## System Overview

DarWASH Risk is a batch data pipeline that transforms raw WASH service data and spatial datasets into ward-level enteric risk surfaces for Dar es Salaam. The system is designed to be run periodically (monthly or quarterly) as new data become available, producing updated risk maps and scenario outputs.

```
                    +-------------------+
                    |   Raw Data        |
                    |   (DAWASA, NBS,   |
                    |    DHIS2, OSM)    |
                    +---------+---------+
                              |
                              v
                    +---------+---------+
                    |   Data Ingestion  |
                    |   & Validation    |
                    +---------+---------+
                              |
                              v
                    +---------+---------+
                    |   Covariate       |
                    |   Construction    |
                    +---------+---------+
                              |
                              v
                    +---------+---------+
                    |   Model Fitting   |
                    |   (Bayesian       |
                    |    Spatial GLM)   |
                    +---------+---------+
                              |
                    +---------+---------+
                    |                   |
                    v                   v
          +---------+------+   +-------+--------+
          |  Risk Surface  |   |   Scenario     |
          |  Prediction    |   |   Explorer     |
          +--------+-------+   +-------+--------+
                   |                   |
                   v                   v
          +--------+-------+   +-------+--------+
          |  Export        |   |  Interactive   |
          |  (GeoJSON,    |   |  Notebooks     |
          |   Tiles, CSV) |   |                |
          +--------+-------+   +----------------+
                   |
                   v
          +--------+--------+
          |  Dashboard      |
          |  Integration    |
          +-----------------+
```

## Pipeline Stages

### Stage 1: Data Ingestion

**Module:** `darwash.data.ingest`

Loads raw data from configured sources. Each source has a dedicated loader that handles its specific format and schema.

Supported input formats:
- CSV / Excel for tabular ward-level data.
- Shapefile / GeoPackage / GeoJSON for spatial boundaries.
- Raster (GeoTIFF) for gridded data (population density, flood maps).

Key responsibilities:
- Schema validation against expected columns and types.
- Coordinate reference system (CRS) detection and standardisation to EPSG:32737 (UTM Zone 37S, covering Dar es Salaam).
- Logging of data quality issues (missing wards, null values, out-of-range values).

### Stage 2: Data Preparation

**Module:** `darwash.data.prepare`

Cleans, aligns, and joins raw datasets into a unified spatial dataframe indexed by ward (or grid cell).

Key operations:
- Spatial join of point/polygon data to ward boundaries.
- Temporal alignment (aggregating monthly data to the analysis period).
- Missing data flagging and optional imputation (configurable strategy).
- Output: a single GeoDataFrame with one row per spatial unit and columns for all raw variables.

### Stage 3: Covariate Construction

**Module:** `darwash.data.covariates`

Transforms raw variables into model-ready covariates.

Transformations include:
- Normalisation / scaling.
- Categorical encoding (e.g., sanitation type to ordinal or one-hot).
- Derived variables (e.g., "FSM access score" from distance-to-disposal and truck-service presence).
- Population-weighted aggregation where ward boundaries cross raster cells.

Output: a covariate matrix `X` with shape `(n_spatial_units, n_covariates)`.

### Stage 4: Model Fitting

**Modules:** `darwash.model.poisson`, `darwash.model.risk_index`, `darwash.model.spatial`

Two model modes:

**Mode A (Health-data driven):**
- Poisson or Negative Binomial GLM with log link.
- Covariates `X_s` plus spatially structured random effect `u_s` (ICAR prior on ward adjacency).
- Optional temporal random effect `v_t`.
- Fitted via PyMC or Stan (configurable backend).

**Mode B (Latent risk index):**
- Linear combination of covariates with spatial random effect.
- Rescaled to 0--100 index.
- Optional calibration against partial disease data.

### Stage 5: Prediction and Scenario Analysis

**Modules:** `darwash.model.scenarios`

- Posterior predictive distributions for each ward.
- Scenario engine: modify covariates for selected wards (e.g., increase continuity from 6 to 18 hours/day) and predict counterfactual risk.
- Output: baseline risk surface + scenario risk surfaces + difference maps.

### Stage 6: Export

**Module:** `darwash.export`

Generates outputs in formats suitable for downstream consumption:
- **GeoJSON**: ward polygons with risk scores and covariate values as properties.
- **GeoTIFF**: rasterised risk surface at configurable resolution.
- **Vector tiles (PMTiles)**: for performant web map rendering.
- **CSV / Parquet**: tabular summary with ward ID, risk score, rank, and key drivers.
- **Static maps**: PNG/PDF maps with legend for reports.

## Configuration

All pipeline behaviour is controlled by a single YAML configuration file. See `config/dar_default.yaml` for the reference configuration.

Key configuration sections:
- `spatial`: spatial unit type, CRS, resolution.
- `data`: paths and loaders for each data source.
- `covariates`: variable selection, transformations, imputation strategy.
- `model`: mode (A or B), prior specification, sampler settings.
- `export`: output formats, paths, and styling.

## Dependencies

Core:
- **GeoPandas** / **Shapely**: spatial data manipulation.
- **Rasterio**: raster I/O.
- **PyMC** (or **CmdStanPy**): Bayesian model fitting.
- **ArviZ**: posterior diagnostics.
- **NumPy** / **Pandas**: numerical computation and tabular data.

Export:
- **Folium** / **Matplotlib**: static map generation.
- **tippecanoe** (external): vector tile generation.

CLI:
- **Click**: command-line interface.
- **PyYAML** / **Pydantic**: configuration loading and validation.

## Design Decisions

1. **Ward-first, grid-optional.** Wards are the primary spatial unit because they align with governance, data collection, and planning. Grid mode (e.g., 500 m cells) is supported but secondary.

2. **Bayesian over frequentist.** Spatial random effects are central to the model; Bayesian inference via MCMC provides proper uncertainty quantification and is standard in spatial epidemiology.

3. **Config-driven pipeline.** Every tunable parameter lives in YAML, not in code. This makes the pipeline reproducible and auditable.

4. **No raw data in the repo.** Raw data varies by access agreement and sensitivity. The repo contains only code, config, documentation, and small synthetic test datasets.

5. **Dashboard-agnostic exports.** The pipeline produces standard spatial formats. Dashboard integration is a downstream concern, not an internal dependency.
