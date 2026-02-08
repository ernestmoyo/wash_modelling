# Deployment Guide

This document describes how to integrate DarWASH Risk outputs into web dashboards and GIS workflows.

## Output Formats

The `darwash export` command generates the following outputs:

| Format | File | Use Case |
|--------|------|----------|
| GeoJSON | `risk_surface.geojson` | Web maps (Leaflet, Mapbox GL) |
| GeoTIFF | `risk_surface.tif` | Desktop GIS (QGIS, ArcGIS) |
| PMTiles | `risk_surface.pmtiles` | High-performance web tile serving |
| CSV | `risk_summary.csv` | Tabular dashboards, spreadsheets |
| Parquet | `risk_summary.parquet` | Analytical workflows |
| PNG | `risk_map.png` | Static reports and presentations |

## GeoJSON Properties

Each ward feature in the GeoJSON output includes:

```json
{
  "type": "Feature",
  "properties": {
    "ward_id": "DSM_001",
    "ward_name": "Kariakoo",
    "district": "Ilala",
    "risk_score": 72.4,
    "risk_rank": 5,
    "risk_category": "high",
    "risk_lower_ci": 61.2,
    "risk_upper_ci": 83.1,
    "primary_driver": "continuity_hours",
    "continuity_hours": 4.2,
    "piped_coverage": 0.68,
    "improved_sanitation_share": 0.45,
    "fsm_access_score": 0.3,
    "informal_settlement": 1,
    "population_density": 32500,
    "flood_prone": 0.35
  },
  "geometry": { "..." }
}
```

## Web Dashboard Integration

### Leaflet

```javascript
fetch('outputs/tiles/risk_surface.geojson')
  .then(res => res.json())
  .then(data => {
    L.geoJSON(data, {
      style: function(feature) {
        return {
          fillColor: riskColor(feature.properties.risk_score),
          weight: 1,
          opacity: 1,
          color: '#666',
          fillOpacity: 0.7
        };
      },
      onEachFeature: function(feature, layer) {
        layer.bindPopup(
          `<strong>${feature.properties.ward_name}</strong><br>` +
          `Risk Score: ${feature.properties.risk_score}<br>` +
          `Primary Driver: ${feature.properties.primary_driver}`
        );
      }
    }).addTo(map);
  });

function riskColor(score) {
  return score > 80 ? '#d73027' :
         score > 60 ? '#fc8d59' :
         score > 40 ? '#fee08b' :
         score > 20 ? '#d9ef8b' :
                       '#1a9850';
}
```

### Mapbox GL JS

```javascript
map.addSource('risk', {
  type: 'geojson',
  data: 'outputs/tiles/risk_surface.geojson'
});

map.addLayer({
  id: 'risk-fill',
  type: 'fill',
  source: 'risk',
  paint: {
    'fill-color': [
      'interpolate', ['linear'], ['get', 'risk_score'],
      0, '#1a9850',
      25, '#d9ef8b',
      50, '#fee08b',
      75, '#fc8d59',
      100, '#d73027'
    ],
    'fill-opacity': 0.7
  }
});
```

### PMTiles (protomaps)

For large datasets or when serving from static hosting:

```javascript
import { PMTiles } from 'pmtiles';
import { Protocol } from 'pmtiles';

let protocol = new Protocol();
maplibregl.addProtocol('pmtiles', protocol.tile);

map.addSource('risk', {
  type: 'vector',
  url: 'pmtiles://outputs/tiles/risk_surface.pmtiles'
});
```

## QGIS Integration

1. Open QGIS and add the ward boundary layer.
2. Load `risk_surface.geojson` via Layer > Add Layer > Add Vector Layer.
3. Style using the `risk_score` field with a graduated colour ramp (green to red).
4. Alternatively, load `risk_surface.tif` as a raster layer for continuous risk surfaces.

## Automated Updates

For periodic pipeline runs (e.g., monthly when new DHIS2 data arrive):

```bash
#!/bin/bash
# update_risk_surface.sh

# Pull latest data
darwash data prepare --config config/dar_default.yaml

# Rebuild covariates
darwash covariates build --config config/dar_default.yaml

# Refit model
darwash model fit --config config/dar_default.yaml

# Generate outputs
darwash model predict --output-dir outputs/
darwash export tiles --format geojson --output-dir outputs/tiles/
darwash export tiles --format pmtiles --output-dir outputs/tiles/

# Copy to dashboard static assets
cp outputs/tiles/* /var/www/dashboard/static/data/

echo "Risk surface updated: $(date)"
```

Schedule with cron:

```
0 6 1 * * /path/to/update_risk_surface.sh >> /var/log/darwash.log 2>&1
```

## API Integration

If the dashboard uses a REST API, the CSV/Parquet outputs can be served via a lightweight endpoint:

```python
from fastapi import FastAPI
import pandas as pd

app = FastAPI()

@app.get("/api/risk")
def get_risk():
    df = pd.read_parquet("outputs/risk_summary.parquet")
    return df.to_dict(orient="records")

@app.get("/api/risk/{ward_id}")
def get_ward_risk(ward_id: str):
    df = pd.read_parquet("outputs/risk_summary.parquet")
    ward = df[df["ward_id"] == ward_id]
    if ward.empty:
        return {"error": "Ward not found"}
    return ward.iloc[0].to_dict()
```

## Security Considerations

- **No sensitive data in exports.** Risk scores are aggregate, ward-level indices. Individual health records are never included.
- **Access control.** If hosting internally, use standard web server authentication. Public-facing dashboards should serve only the aggregate risk layer.
- **Data provenance.** Each export includes metadata with the pipeline version, config hash, and generation timestamp for audit trails.
