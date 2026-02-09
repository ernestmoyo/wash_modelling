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

The model produces a **WASH-related enteric risk score** (0--100) per ward, driven by water, sanitation, and hygiene/service variables. The output integrates as a layer in planning dashboards so decision-makers see *where risk is highest* alongside pipes, pumps, and service schemes.

---

## Demo Results (Simulated Data)

The repository ships with a complete simulated dataset for 88 wards across Dar es Salaam's 5 districts. Below are headline findings from the demonstration run. **All numbers are based on synthetic data** -- real DAWASA, NBS, and DHIS2 data should replace these for operational use (see [ASSUMPTIONS.md](docs/ASSUMPTIONS.md)).

### Risk Distribution

| Risk Category | Wards | Share |
|---------------|-------|-------|
| Very High (80--100) | 7 | 8.0% |
| High (60--80) | 36 | 40.9% |
| Moderate (40--60) | 8 | 9.1% |
| Low (20--40) | 17 | 19.3% |
| Very Low (0--20) | 20 | 22.7% |

### Risk by District

| District | Mean Risk | Highest-Risk Ward | Score |
|----------|-----------|-------------------|-------|
| Kigamboni | 77.7 | Mbagala Kuu South | 100.0 |
| Ubungo | 56.0 | Mburahati | 87.2 |
| Kinondoni | 50.1 | Manzese | 79.0 |
| Temeke | 46.5 | Charambe | 91.9 |
| Ilala | 38.0 | Jangwani | 87.5 |

### Top 10 Priority Wards

| Rank | Ward | District | Risk Score | Primary Driver |
|------|------|----------|------------|----------------|
| 1 | Mbagala Kuu South | Kigamboni | 100.0 | Poor sanitation |
| 2 | Charambe | Temeke | 91.9 | Low water continuity |
| 3 | Jangwani | Ilala | 87.5 | Flood exposure |
| 4 | Mburahati | Ubungo | 87.2 | Poor sanitation |
| 5 | Mbezi East | Ubungo | 86.1 | Poor sanitation |
| 6 | Kariakoo | Ilala | 82.2 | Flood exposure |
| 7 | Makuburi East | Ubungo | 80.5 | Low water continuity |
| 8 | Somangila South | Kigamboni | 79.7 | Low water continuity |
| 9 | Vijibweni South | Kigamboni | 79.3 | Poor sanitation |
| 10 | Manzese | Kinondoni | 79.0 | Flood exposure |

### What Drives Risk?

The model identifies the **primary risk driver** for each ward -- the single WASH factor contributing most to that ward's risk score:

| Driver | Wards Affected |
|--------|---------------|
| Flood exposure | 19 (21.6%) |
| Poor sanitation | 16 (18.2%) |
| High population density | 15 (17.0%) |
| Low water continuity | 14 (15.9%) |
| Informal settlement | 9 (10.2%) |
| Poor FSM access | 8 (9.1%) |
| Low piped coverage | 7 (8.0%) |

### Intervention Scenarios

Three "what-if" scenarios show modelled risk reduction if specific interventions were implemented:

| Scenario | Description | Wards Targeted | Mean Risk Reduction |
|----------|-------------|---------------|---------------------|
| A | Improve water continuity to 16 hrs/day (wards currently <8 hrs) | 32 | **22.1%** |
| B | Upgrade sanitation to 80% improved (wards currently <50%) | 45 | **21.4%** |
| C | Combined WASH package (A + B together) | 49 | **43.3%** |

The combined intervention (Scenario C) nearly halves the average risk score across targeted wards, with some wards seeing up to 100% reduction.

### Model Validation

Risk score vs. simulated diarrhoeal consultation rate: **r = 0.958**. This strong correlation confirms the index captures the disease burden patterns embedded in the data.

---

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
- Git

### Installation

```bash
# Clone the repository
git clone https://github.com/ernestmoyo/wash_modelling.git
cd wash_modelling

# Install core dependencies
pip install geopandas shapely numpy pandas matplotlib
```

### Try It Yourself (3 Steps)

```bash
# Step 1: Generate the simulated Dar es Salaam dataset (88 wards, 5 districts)
python scripts/generate_synthetic_data.py

# Step 2: Run the risk analysis (builds risk surface + 3 intervention scenarios)
python scripts/run_risk_analysis.py

# Step 3: Open the presentation notebook
jupyter lab notebooks/00_dar_wash_risk_presentation.ipynb
```

After Step 2, you'll find these outputs in `outputs/`:

| File | Description |
|------|-------------|
| `risk_surface.geojson` | Ward polygons with risk scores -- load in QGIS or any web map |
| `risk_summary.csv` | Tabular risk scores, ranks, categories, and drivers for all 88 wards |
| `scenario_results.csv` | Baseline vs. scenario risk for each ward under 3 interventions |
| `top_priority_wards.csv` | Top 20 highest-risk wards with full details |

### Using Real Data

To replace simulated data with actual DAWASA/NBS/DHIS2 data:

1. Place your ward boundary shapefile in `data/raw/dar_wards.gpkg`
2. Prepare CSV files matching the format in `data/simulated/` (see [DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md))
3. Update paths in `config/dar_default.yaml`
4. Run the pipeline as above

## Project Structure

```
wash_modelling/
|-- config/                  # YAML configuration files
|   +-- dar_default.yaml     # Default Dar es Salaam config
|-- data/
|   |-- simulated/           # Synthetic demo data (88 wards)
|   |-- raw/                 # Your real data goes here (git-ignored)
|   +-- processed/           # Cleaned, aligned datasets
|-- docs/
|   |-- ARCHITECTURE.md      # System design and data flow
|   |-- ASSUMPTIONS.md       # Simulated data assumptions (important!)
|   |-- DATA_DICTIONARY.md   # Variable definitions and sources
|   |-- MODEL_SPECIFICATION.md  # Full mathematical model details
|   +-- DEPLOYMENT.md        # Dashboard integration guide
|-- notebooks/
|   +-- 00_dar_wash_risk_presentation.ipynb  # Presentation for officials
|-- scripts/
|   |-- generate_synthetic_data.py  # Creates the demo dataset
|   +-- run_risk_analysis.py        # Runs risk surface + scenarios
|-- src/darwash/             # Python package (CLI + modular pipeline)
|-- tests/                   # Test suite
|-- outputs/                 # Generated risk surfaces (git-ignored)
+-- pyproject.toml           # Package configuration
```

## Model Overview

The model operates in two modes depending on data availability:

### Mode A -- Health-Data Driven (Preferred)

When ward-level diarrhoeal consultation counts are available:

```
Y_{s,t} ~ NegBin(mu_{s,t}, phi)
log(mu_{s,t}) = log(E_s) + alpha + beta' * X_s + u_s + v_t
```

Where `u_s` is a spatially structured random effect (ICAR/BYM2 prior on ward adjacency) and `v_t` captures seasonal patterns. Fitted via MCMC (PyMC).

### Mode B -- Latent Risk Index (Data-Scarce)

When health data are weak or unavailable:

```
R_s = alpha + beta' * X_s + u_s    (rescaled to 0-100)
```

Uses evidence-based covariate weights and spatial smoothing. This is what the demo runs.

See [MODEL_SPECIFICATION.md](docs/MODEL_SPECIFICATION.md) for full mathematical details, priors, inference, and diagnostics.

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

## Documentation

| Document | Description |
|----------|-------------|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | Pipeline design, data flow, technology choices |
| [ASSUMPTIONS.md](docs/ASSUMPTIONS.md) | Every assumption behind the simulated data |
| [DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) | Variable definitions, sources, and formats |
| [MODEL_SPECIFICATION.md](docs/MODEL_SPECIFICATION.md) | Mathematical model, priors, inference, diagnostics |
| [DEPLOYMENT.md](docs/DEPLOYMENT.md) | Dashboard integration (Leaflet, Mapbox, QGIS) |

## Contributing

We actively welcome contributions from WASH specialists, spatial epidemiologists, data engineers, and anyone with domain knowledge of Dar es Salaam's water and sanitation landscape.

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

Priority areas for contribution:
- Ward-level WASH data for Dar es Salaam (water continuity, piped coverage, sanitation type)
- Validation datasets (health facility diarrhoea records from DHIS2)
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
