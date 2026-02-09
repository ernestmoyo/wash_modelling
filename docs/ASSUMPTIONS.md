# Assumptions: Simulated Dataset for Dar es Salaam

This document records every assumption behind the synthetic ward-level WASH dataset used for model development and demonstration. **All data are simulated.** Real ward names and district names are used for realism, but values are generated from plausible distributions, not measured.

When actual DAWASA, NBS, or DHIS2 data become available they should replace the simulated data. The pipeline and model structure remain the same.

---

## 1. Spatial Framework

| Assumption | Value | Basis |
|-----------|-------|-------|
| Number of wards | ~88 | Approximate count for Dar es Salaam's 5 municipal districts |
| Districts | Ilala, Kinondoni, Temeke, Kigamboni, Ubungo | Official municipal districts |
| Ward names | Real names from NBS administrative listings | Public administrative records |
| Coordinate system | EPSG:32737 (UTM Zone 37S) | Standard for Dar es Salaam |
| City footprint | ~18 km x 22 km bounding box | Approximate extent of the built-up area |
| Ward boundaries | Synthetic grid (not actual boundaries) | Actual boundaries require NBS shapefile; grid is placeholder |

**Limitation:** Ward polygons are a jittered grid, not real administrative boundaries. For any official presentation, these must be replaced with actual ward shapefiles from NBS or Ramani Huria.

---

## 2. Settlement Context

| Variable | Assumption | Basis |
|----------|-----------|-------|
| Informal settlement prevalence | ~60% of wards classified informal | UN-Habitat estimate: >70% of Dar population in informal settlements. We use ward-level binary at ~60% to account for mixed wards. |
| Informality by district | Temeke/Kigamboni higher (~70-75%), Kinondoni/Ilala moderate (~50-55%), Ubungo ~60% | Reflects known distribution of unplanned areas |
| Population density | 3,000 -- 55,000 people/km² | NBS 2022 Census projections. Core wards (Kariakoo, Magomeni) are among the densest urban areas in Africa. Peripheral wards (Chanika, Bunju) are lower density. |
| Density gradient | Higher near city centre, declining toward periphery | Standard monocentric city gradient, consistent with Dar's structure |
| Deprivation index | 0.05 -- 0.95 (higher = more deprived) | Composite proxy. Correlated with informality (+0.35), distance from centre (+0.2), plus noise. Calibrated so that ~40% of wards score above 0.6. |
| Building density | Derived from population / occupancy ratio (8--15 persons per building) | Consistent with Google Open Buildings estimates for Dar |

---

## 3. Water Service

| Variable | Assumption | Basis |
|----------|-----------|-------|
| City-wide piped coverage | ~68% mean | DAWASA reports ~65-70% piped coverage for the service area. Varies 10-95% by ward. |
| Coverage gradient | Lower in informal areas (-35%), lower in deprived areas (-20%) | Systematic underservice of unplanned settlements is well documented |
| Water continuity | Mean ~9 hrs/day, range 1.5--23 hrs | DAWASA operational data suggests 6-12 hrs average. Some wards receive <4 hrs. Few formal wards approach continuous supply. |
| Continuity-coverage correlation | Continuity = 4 + 14 * coverage + noise | Wards with more connections tend to be in better-served supply zones |
| Days per week | 4.5--6.5 days mean (lower for low-continuity wards) | Intermittent supply is common; full 7-day service is rare outside CBD |
| Pressure adequacy | 5% -- 95%, correlated with continuity | Proxy for service quality. Only measurable where telemetry exists. |

---

## 4. Sanitation

| Variable | Assumption | Basis |
|----------|-----------|-------|
| City-wide sewer coverage | ~10% mean | DAWASA: ~8-12% of Dar connected to centralised sewer |
| Sewer distribution | Concentrated in Ilala/Kinondoni CBD (formal, low-deprivation wards) | Sewer network serves primarily the city centre |
| Dominant sanitation type | Informal high-deprivation: mostly unlined pit/open defecation. Formal low-deprivation: septic/sewer. Middle: lined pit/mixed. | Consistent with Census and WaterAid surveys |
| Improved sanitation share | 55% city-wide mean, range 15-90% | JMP Tanzania estimate ~55% for urban. Higher in sewer/septic wards. |
| FSM access score | Composite: 40% truck service, 40% distance-to-disposal, 20% absence of informal dumping | Standard FSM assessment framework |
| Vacuum truck service | Present in 75% of formal/low-deprivation wards, 25% of informal/high-deprivation | Trucks cannot access many unplanned, narrow-road areas |
| Distance to safe disposal | 2--10 km (Ilala/Kinondoni), 8--25 km (Temeke/Kigamboni/Ubungo periphery) | Dar has limited treatment capacity; Lugalo and other sites serve the city |
| Informal dumping hotspots | Present in 65% of high-deprivation informal wards, 15% elsewhere | A major FSM challenge in Dar's informal settlements |

---

## 5. Environment and Flood Exposure

| Variable | Assumption | Basis |
|----------|-----------|-------|
| Flood-prone area share | ~30% of city area, range 0-85% per ward | Ramani Huria mapping. Msimbazi valley, Jangwani flats, coastal lowlands most affected. |
| Flood gradient | Higher in low-lying wards (lower elevation / closer to coast) | Topographic gradient; southern and coastal wards more vulnerable |
| Informality boost to flooding | +15% in informal wards | Informal settlements often occupy flood-prone marginal land |
| Drainage quality | Formal areas: mostly moderate-good. Informal: mostly absent-poor. | Municipal drainage assessments; informal areas have minimal engineered drainage |

---

## 6. Health Outcomes (Diarrhoeal Disease)

| Variable | Assumption | Basis |
|----------|-----------|-------|
| Baseline incidence | ~50 consultations per 1,000 population per year (all ages) | Approximate from DHIS2 aggregate patterns for Dar. Captures health-facility-reported episodes, which undercount true incidence. |
| Monthly base rate | 4.2 per 1,000 per month | = 50/12 |
| Risk drivers (log-linear) | Continuity (-0.08/hr), piped coverage (-0.6), improved sanitation (-0.5), FSM access (-0.4), informality (+0.3), flood exposure (+0.5), deprivation (+0.3) | Direction and rough magnitude from WASH-health evidence (Wolf et al., 2018; Freeman et al., 2017). Exact coefficients are illustrative. |
| Seasonality | Peak in March-May (long rains, +40% above baseline), secondary peak Nov-Dec (short rains, +25%) | Consistent with Tanzania's rainy seasons and seasonal diarrhoea surveillance |
| Overdispersion | Negative binomial with moderate overdispersion | Standard for count data in disease surveillance |
| Spatial autocorrelation | 60% own value + 40% average of 4 nearest neighbours | Introduces realistic spatial clustering (nearby wards share environmental/service conditions) |
| Reporting | Assumes all cases reach a facility | In reality, health-seeking varies. This is a known limitation. |

---

## 7. Important Caveats

1. **This is simulated data.** It is suitable for demonstrating the model framework, testing the pipeline, and discussing methodology with stakeholders. It is NOT suitable for making actual investment or planning decisions.

2. **Ward boundaries are synthetic grids.** They must be replaced with actual NBS administrative boundaries before any real analysis.

3. **Coefficients are illustrative.** The relationship between WASH covariates and diarrhoeal risk uses directions consistent with the evidence base, but magnitudes are assumed. Real model fitting with actual data will estimate these empirically.

4. **Population is estimated.** Ward populations are derived from density * area, not from census enumeration. Actual population data should come from NBS.

5. **Temporal resolution.** Monthly health data are generated for a single year (2025). Real analysis should use multi-year data to capture trends.

6. **No individual-level data.** All data are aggregate ward-level. No household or patient-level information is generated or required.

---

## 8. References

- DAWASA (2023). Annual Performance Report. Dar es Salaam Water and Sewerage Authority.
- NBS (2022). Tanzania Population and Housing Census. National Bureau of Statistics.
- Wolf, J., et al. (2018). Impact of drinking water, sanitation and handwashing with soap on childhood diarrhoeal disease. *Tropical Medicine & International Health*, 23(5), 508-525.
- Freeman, M. C., et al. (2017). The impact of sanitation on infectious disease and nutritional status. *International Journal of Hygiene and Environmental Health*, 220(6), 928-949.
- Ramani Huria (2018). Community Mapping for Flood Resilience in Dar es Salaam. World Bank / Red Cross.
- WaterAid Tanzania (2022). Urban WASH Programme Assessment, Dar es Salaam.
