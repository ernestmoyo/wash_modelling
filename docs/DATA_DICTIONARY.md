# Data Dictionary

This document defines every variable used in the DarWASH Risk model, its expected format, source, and spatial/temporal resolution.

## Spatial Framework

| Property | Value |
|----------|-------|
| Primary spatial unit | Ward (Kata) |
| Alternative spatial unit | Regular grid (500 m cells) |
| Coordinate reference system | EPSG:32737 (UTM Zone 37S) |
| Administrative boundary source | NBS Tanzania / Tanzania Open Data Portal |
| Number of wards (Dar es Salaam) | ~90 (varies by boundary revision) |

## Ward Boundary Data

| Field | Type | Description |
|-------|------|-------------|
| `ward_id` | string | Unique ward identifier (NBS code) |
| `ward_name` | string | Ward name |
| `district` | string | District name (Ilala, Kinondoni, Temeke, Kigamboni, Ubungo) |
| `geometry` | polygon | Ward boundary polygon |
| `area_km2` | float | Ward area in square kilometres |

**Source:** National Bureau of Statistics (NBS), Tanzania Open Data Portal, or Ramani Huria.

---

## Water Service Variables

### `piped_coverage`

| Property | Value |
|----------|-------|
| Definition | Share of buildings/households with a piped water connection |
| Unit | Proportion (0.0 -- 1.0) |
| Resolution | Ward |
| Source | DAWASA/DAWASCO connection records, Census |
| Update frequency | Annual |
| Notes | May be derived as connections / total buildings from remote sensing building counts |

### `continuity_hours`

| Property | Value |
|----------|-------|
| Definition | Average hours of water supply per day |
| Unit | Hours/day (0 -- 24) |
| Resolution | Ward or supply zone |
| Source | DAWASA operational data, customer surveys, telemetry where available |
| Update frequency | Monthly or quarterly |
| Notes | Critical variable. Large variation across Dar (some areas <4 hrs/day). Requires spatial interpolation if reported by supply zone rather than ward. |

### `continuity_days`

| Property | Value |
|----------|-------|
| Definition | Average days of water supply per week |
| Unit | Days/week (0 -- 7) |
| Resolution | Ward or supply zone |
| Source | DAWASA operational data |
| Update frequency | Monthly or quarterly |

### `pressure_adequate`

| Property | Value |
|----------|-------|
| Definition | Share of supply hours with adequate pressure (>10 m head) |
| Unit | Proportion (0.0 -- 1.0) |
| Resolution | DMA / supply zone |
| Source | DAWASA telemetry (SCADA/logger data) |
| Update frequency | Monthly |
| Notes | Available only where telemetry exists. May be missing for most wards. |

---

## Sanitation Variables

### `sanitation_type`

| Property | Value |
|----------|-------|
| Definition | Dominant sanitation technology in the ward |
| Categories | `sewer`, `septic_tank`, `lined_pit`, `unlined_pit`, `open_defecation`, `mixed` |
| Resolution | Ward |
| Source | Census, WASH household surveys, WaterAid assessments |
| Update frequency | Decadal (Census) or ad hoc (surveys) |
| Notes | Encoded as ordinal (sewer=5, septic=4, lined_pit=3, unlined_pit=2, open_defecation=1) or one-hot, configurable. |

### `improved_sanitation_share`

| Property | Value |
|----------|-------|
| Definition | Share of households using improved sanitation (JMP definition) |
| Unit | Proportion (0.0 -- 1.0) |
| Resolution | Ward |
| Source | Census, DHS, WASH surveys |

### `fsm_access_score`

| Property | Value |
|----------|-------|
| Definition | Composite score for fecal sludge management access |
| Unit | Score (0.0 -- 1.0) |
| Resolution | Ward |
| Components | Vacuum truck service presence (binary), distance to nearest safe disposal site (km, inverse-scaled), presence of informal dumping hotspots (binary, negative) |
| Source | Municipal records, FSM service provider data, field surveys |
| Notes | Constructed variable. See `darwash.data.covariates.build_fsm_score()` for computation logic. |

### `sewer_coverage`

| Property | Value |
|----------|-------|
| Definition | Share of buildings connected to the centralised sewer network |
| Unit | Proportion (0.0 -- 1.0) |
| Resolution | Ward |
| Source | DAWASA sewer connection records |
| Notes | Very low across most of Dar (<10% city-wide). |

---

## Settlement Context Variables

### `informal_settlement`

| Property | Value |
|----------|-------|
| Definition | Binary indicator for wards classified as predominantly informal |
| Unit | Binary (0 or 1) |
| Resolution | Ward |
| Source | Municipal classification, Ramani Huria, remote sensing |

### `population_density`

| Property | Value |
|----------|-------|
| Definition | Estimated population per square kilometre |
| Unit | People / km^2 |
| Resolution | Ward or 100 m grid (aggregated to ward) |
| Source | NBS Census (projected), WorldPop |
| Update frequency | Annual (WorldPop) or decadal (Census) |

### `deprivation_index`

| Property | Value |
|----------|-------|
| Definition | Composite deprivation / poverty index |
| Unit | Score (0.0 -- 1.0, higher = more deprived) |
| Resolution | Ward |
| Source | Census multi-dimensional poverty indicators, DHS wealth index |
| Notes | Optional covariate. May not be available at ward level for all periods. |

### `building_density`

| Property | Value |
|----------|-------|
| Definition | Number of buildings per hectare |
| Unit | Buildings / hectare |
| Resolution | Ward |
| Source | OpenStreetMap building footprints, remote sensing (Google Open Buildings) |

---

## Environmental Variables

### `flood_prone`

| Property | Value |
|----------|-------|
| Definition | Share of ward area classified as flood-prone |
| Unit | Proportion (0.0 -- 1.0) |
| Resolution | Ward |
| Source | Ramani Huria flood extent maps, TURP, municipal drainage assessments |
| Notes | Particularly relevant in low-lying areas along the Msimbazi River and coastal wards. |

### `drainage_quality`

| Property | Value |
|----------|-------|
| Definition | Qualitative rating of storm drainage infrastructure |
| Categories | `good`, `moderate`, `poor`, `absent` |
| Resolution | Ward or sub-ward |
| Source | Municipal drainage assessments, Ramani Huria |
| Notes | Encoded as ordinal (good=3, moderate=2, poor=1, absent=0). |

---

## Health Outcome Variables

### `diarrhoea_cases`

| Property | Value |
|----------|-------|
| Definition | Number of diarrhoeal disease consultations at health facilities |
| Unit | Count |
| Resolution | Health facility (aggregated to ward) |
| Temporal resolution | Monthly |
| Source | DHIS2 / Ministry of Health HMIS |
| Notes | Used in Mode A (health-data driven). Subject to reporting completeness and health-seeking behaviour bias. Facility-to-ward mapping required. |

### `diarrhoea_rate`

| Property | Value |
|----------|-------|
| Definition | Diarrhoeal consultation rate per 1,000 population |
| Unit | Rate per 1,000 / month |
| Resolution | Ward |
| Source | Derived from `diarrhoea_cases` / ward population * 1000 |

---

## Data Quality Flags

Each variable in the processed dataset carries a quality flag suffix `_qf`:

| Flag | Meaning |
|------|---------|
| `0` | Observed value, no issues |
| `1` | Imputed from neighbouring wards (spatial interpolation) |
| `2` | Imputed from temporal trend (previous period) |
| `3` | Proxy value (derived from related variable) |
| `9` | Missing, not imputed |

---

## Data Access Notes

| Source | Access |
|--------|--------|
| DAWASA / DAWASCO | Formal data-sharing agreement required. Contact DAWASA Planning Department. |
| NBS Census | Available via NBS Tanzania or Tanzania Open Data Portal. |
| DHIS2 | Ministry of Health access. Requires institutional affiliation. |
| Ramani Huria | Open data at [ramanihuria.org](https://ramanihuria.org). |
| WorldPop | Open data at [worldpop.org](https://www.worldpop.org). |
| OpenStreetMap | Open data via Overpass API or Geofabrik extracts. |
| DHS | Registered access at [dhsprogram.com](https://dhsprogram.com). |
| WaterAid surveys | Contact WaterAid Tanzania country office. |
