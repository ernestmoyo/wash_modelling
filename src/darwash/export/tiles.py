"""Tile export for web map serving."""

from pathlib import Path


def run_export_tiles(format: str, output_dir: str):
    """Export risk surface in the specified tile format.

    Args:
        format: Output format ('geojson', 'geotiff', 'pmtiles', 'csv').
        output_dir: Directory to write outputs.
    """
    import geopandas as gpd
    import pandas as pd

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Look for prepared data and risk scores
    prepared_path = output_dir.parent / "prepared_wards.gpkg"
    risk_path = output_dir.parent / "risk_scores.csv"

    if not prepared_path.exists():
        print(f"Prepared wards not found at {prepared_path}. Run 'darwash data prepare' first.")
        return

    wards = gpd.read_file(prepared_path)

    if risk_path.exists():
        risk = pd.read_csv(risk_path, index_col=0)
        wards["risk_score"] = risk.values
    else:
        print("Warning: risk scores not found. Exporting boundaries only.")

    if format == "geojson":
        from darwash.export.geojson import export_risk_geojson

        if "risk_score" in wards.columns:
            export_risk_geojson(
                wards,
                wards["risk_score"],
                output_dir / "risk_surface.geojson",
            )
        else:
            wards.to_file(output_dir / "ward_boundaries.geojson", driver="GeoJSON")

    elif format == "csv":
        cols = [c for c in wards.columns if c != "geometry"]
        wards[cols].to_csv(output_dir / "risk_summary.csv", index=False)
        print(f"CSV exported to {output_dir / 'risk_summary.csv'}")

    elif format == "geotiff":
        print("GeoTIFF export requires rasterisation. Use QGIS or rasterio for now.")

    elif format == "pmtiles":
        print("PMTiles export requires tippecanoe. Install via: brew install tippecanoe")
        print(f"Then run: tippecanoe -o {output_dir}/risk.pmtiles -zg {output_dir}/risk_surface.geojson")

    else:
        print(f"Unsupported format: {format}")
