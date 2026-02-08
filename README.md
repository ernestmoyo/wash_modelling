<p align="center">
  <img src="docs/assets/logo_placeholder.png" alt="DarWASH Risk" width="200"/>
</p>

<h1 align="center">DarWASH Risk</h1>

<p align="center">
  <strong>Spatial WASH Risk Surface Modelling for Dar es Salaam</strong>
</p>

<p align="center">
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.10%2B-blue.svg" alt="Python 3.10+"></a>
  <a href="https://github.com/ernestmoyo/wash_modelling/issues"><img src="https://img.shields.io/badge/contributions-welcome-brightgreen.svg" alt="Contributions Welcome"></a>
</p>

---

**DarWASH Risk** is an open-source spatial modelling framework that estimates ward-level enteric disease risk across Dar es Salaam, Tanzania. It links water-service data (DAWASA/DAWASCO), sanitation infrastructure, and settlement context into a single, map-based risk surface that planners and public-health practitioners can act on.

The model produces a **WASH-related enteric risk score** per spatial unit (ward or grid cell), driven by water, sanitation, and hygiene/service variables rather than disease counts alone. The output integrates as a layer in planning dashboards so decision-makers see *where risk is highest* alongside pipes, pumps, and service schemes.

## Why This Exists

Dar es Salaam is one of the fastest-growing cities in Sub-Saharan Africa. Rapid, often informal urbanisation outpaces water and sanitation infrastructure. Diarrhoeal disease remains a leading cause of morbidity, yet investment decisions are rarely informed by spatially explicit risk estimates that combine service-level data with health outcomes.

This project bridges that gap by:

- Translating routine WASH service data into a health-risk language that planners and funders understand.
- Producing ward-level risk maps that highlight priority areas for infrastructure investment.
- Enabling scenario analysis ("if continuity improves here, risk drops by X%").
- Providing an extensible, transparent, open-source codebase that Tanzanian institutions and researchers can own and adapt.

## Key Features

- **Composite risk index** from water continuity, piped coverage, sanitation type, fecal sludge management access, settlement formality, population density, and flood exposure.
- **Bayesian spatial model** (Poisson / Negative Binomial with ICAR spatial random effects) when health-facility diarrhoea data are available.
- **Latent risk surface** mode when health data are weak -- calibrated against available disease records.
- **Scenario explorer** for simulating infrastructure interventions and quantifying expected risk reduction.
- **Dashboard-ready outputs** as GeoJSON, GeoTIFF, and vector-tile layers for integration with Mapbox/Leaflet/QGIS.
- **Reproducible pipeline** from raw data ingestion through modelling to published map tiles.

## Quick Start

### Prerequisites

- Python 3.10+
- GDAL/OGR (for spatial data processing)
- Git

### Installation

```bash
# Clone the repository
git clone https://github.com/ernestmoyo/wash_modelling.git
cd wash_modelling

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Install the package in development mode
pip install -e ".[dev]"
```

### Run the Pipeline

```bash
# 1. Validate and prepare raw data
darwash data prepare --config config/dar_default.yaml

# 2. Build covariates for each spatial unit
darwash covariates build --config config/dar_default.yaml

# 3. Fit the risk model
darwash model fit --config config/dar_default.yaml

# 4. Generate risk surface outputs
darwash model predict --output-dir outputs/

# 5. Export dashboard-ready tiles
darwash export tiles --format geojson --output-dir outputs/tiles/
```

### Explore Interactively

```bash
# Launch the scenario explorer notebook
jupyter lab notebooks/01_scenario_explorer.ipynb
```

## Project Structure

```
wash_modelling/
|-- config/                  # YAML configuration files
|   |-- dar_default.yaml     # Default Dar es Salaam config
|   +-- schema.yaml          # Config validation schema
|-- data/
|   |-- raw/                 # Unmodified source data (git-ignored)
|   |-- processed/           # Cleaned, aligned spatial datasets
|   +-- external/            # Third-party reference datasets
|-- docs/
|   |-- ARCHITECTURE.md      # System design and data flow
|   |-- DATA_DICTIONARY.md   # Variable definitions and sources
|   |-- MODEL_SPECIFICATION.md  # Mathematical model details
|   +-- DEPLOYMENT.md        # Dashboard integration guide
|-- notebooks/
|   |-- 01_scenario_explorer.ipynb
|   |-- 02_model_diagnostics.ipynb
|   +-- 03_data_exploration.ipynb
|-- src/
|   +-- darwash/
|       |-- __init__.py
|       |-- cli.py            # Command-line interface
|       |-- config.py         # Configuration loading/validation
|       |-- data/
|       |   |-- __init__.py
|       |   |-- ingest.py     # Raw data loading
|       |   |-- prepare.py    # Cleaning and alignment
|       |   +-- covariates.py # Covariate construction
|       |-- model/
|       |   |-- __init__.py
|       |   |-- spatial.py    # Spatial random effects (ICAR/GP)
|       |   |-- risk_index.py # Latent risk index builder
|       |   |-- poisson.py    # Poisson/NB regression
|       |   +-- scenarios.py  # Intervention scenario engine
|       |-- export/
|       |   |-- __init__.py
|       |   |-- geojson.py    # GeoJSON export
|       |   |-- tiles.py      # Vector/raster tile generation
|       |   +-- reports.py    # Summary statistics and tables
|       +-- viz/
|           |-- __init__.py
|           +-- maps.py       # Static map generation
|-- tests/
|   |-- conftest.py
|   |-- test_data/
|   |-- test_covariates.py
|   |-- test_model.py
|   +-- test_export.py
|-- outputs/                  # Generated outputs (git-ignored)
|-- .gitignore
|-- LICENSE
|-- CONTRIBUTING.md
|-- CHANGELOG.md
|-- pyproject.toml
+-- README.md
```

## Model Overview

The model operates in two modes depending on data availability:

### Mode A -- Health-Data Driven (Preferred)

When ward-level diarrhoeal consultation counts are available:

```
Y_{s,t} ~ Poisson(lambda_{s,t})
log(lambda_{s,t}) = alpha + beta' * X_s + u_s + v_t
```

Where:
- `Y_{s,t}` = diarrhoea case count in spatial unit `s`, time period `t`
- `X_s` = covariate vector (continuity, piped coverage, sanitation, density, ...)
- `u_s` = spatially structured random effect (ICAR prior on ward adjacency graph)
- `v_t` = temporal random effect

### Mode B -- Latent Risk Index (Data-Scarce)

When health data are weak or unavailable:

```
R_s = alpha + beta' * X_s + u_s
```

Rescaled to a 0--100 risk index, calibrated against any available disease data.

Both modes produce a ward-level risk surface that can be mapped, ranked, and used for scenario analysis.

See [MODEL_SPECIFICATION.md](docs/MODEL_SPECIFICATION.md) for full mathematical details.

## Data Sources

| Domain | Variable | Likely Source |
|--------|----------|---------------|
| Water service | Piped coverage, continuity (hrs/day), pressure | DAWASA / DAWASCO operational data |
| Sanitation | Dominant type (pit, septic, sewer), FSM access | Census, WASH assessments, WaterAid surveys |
| Settlement | Informal/formal classification, building density | NBS Census, remote sensing, Ramani Huria |
| Health | Diarrhoeal consultation rates by ward | DHIS2 / Ministry of Health facility reports |
| Environment | Flood-prone zones, drainage quality | Ramani Huria, TURP flood maps |
| Demographics | Population density, deprivation index | NBS Census, DHS, WorldPop |

See [DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) for complete variable definitions and access guidance.

## Dashboard Integration

DarWASH Risk outputs are designed for direct integration into web-based planning dashboards:

- **GeoJSON** for Leaflet/Mapbox GL overlays.
- **GeoTIFF** for QGIS and raster-based analysis.
- **Vector tiles (PMTiles)** for performant web rendering at scale.
- **CSV/Parquet** summary tables for tabular dashboards.

The scenario explorer can be embedded as an interactive panel, allowing planners to toggle interventions and see modelled risk changes in real time.

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for integration details.

## Contributing

We actively welcome contributions from WASH specialists, spatial epidemiologists, data engineers, and anyone with domain knowledge of Dar es Salaam's water and sanitation landscape.

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

Priority areas for contribution:
- Ward-level WASH data for Dar es Salaam
- Validation datasets (health facility diarrhoea records)
- Spatial model improvements (alternative priors, non-stationary effects)
- Dashboard frontend components
- Documentation and translation (Swahili)

## Authors

**Ernest Moyo** and **Rodden Chikonzo**
Co-founders, [7Square Inc](https://7squareinc.com)

Contact: [ernest@7squareinc.com](mailto:ernest@7squareinc.com)

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Citation

If you use DarWASH Risk in your work, please cite:

```bibtex
@software{darwash_risk,
  author       = {Moyo, Ernest and Chikonzo, Rodden},
  title        = {DarWASH Risk: Spatial WASH Risk Surface Modelling for Dar es Salaam},
  year         = {2026},
  publisher    = {7Square Inc},
  url          = {https://github.com/ernestmoyo/wash_modelling}
}
```

## Acknowledgements

This work builds on the broader urban WASH evidence base, including contributions from WaterAid Tanzania, Ramani Huria community mapping, the University of Dar es Salaam, and the wider open-source geospatial community.

---

<p align="center">
  Built by <a href="https://7squareinc.com">7Square Inc</a> | Dar es Salaam, Tanzania
</p>
