"""GeoJSON export for web map integration."""

from pathlib import Path

import geopandas as gpd
import pandas as pd


def export_risk_geojson(
    wards: gpd.GeoDataFrame,
    risk_scores: pd.Series,
    output_path: str | Path,
    covariate_columns: list[str] | None = None,
) -> Path:
    """Export ward risk surface as GeoJSON with properties.

    Args:
        wards: GeoDataFrame with ward boundaries and attributes.
        risk_scores: Series of risk scores indexed by ward.
        output_path: Path for the output GeoJSON file.
        covariate_columns: Optional list of covariate columns to include as properties.

    Returns:
        Path to the written GeoJSON file.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    gdf = wards.copy()
    gdf["risk_score"] = risk_scores.values
    gdf["risk_rank"] = risk_scores.rank(ascending=False).astype(int).values
    gdf["risk_category"] = pd.cut(
        risk_scores,
        bins=[0, 20, 40, 60, 80, 100],
        labels=["very_low", "low", "moderate", "high", "very_high"],
        include_lowest=True,
    ).values

    # Select output columns
    keep_cols = ["ward_id", "ward_name", "district", "risk_score", "risk_rank", "risk_category"]
    if covariate_columns:
        keep_cols.extend([c for c in covariate_columns if c in gdf.columns])
    keep_cols.append("geometry")
    keep_cols = [c for c in keep_cols if c in gdf.columns]

    gdf[keep_cols].to_file(output_path, driver="GeoJSON")
    print(f"GeoJSON exported to {output_path}")
    return output_path
