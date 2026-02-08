"""Data cleaning, alignment, and spatial joining."""

from pathlib import Path

import geopandas as gpd
import pandas as pd

from darwash.config import load_config
from darwash.data.ingest import load_spatial, load_tabular


def spatial_join_to_wards(
    data: gpd.GeoDataFrame | pd.DataFrame,
    wards: gpd.GeoDataFrame,
    ward_id_col: str = "ward_id",
) -> pd.DataFrame:
    """Join a dataset to ward boundaries.

    If data is spatial (points or polygons), performs a spatial join.
    If data is tabular, joins on the ward ID column.

    Args:
        data: Input data to join.
        wards: Ward boundary GeoDataFrame.
        ward_id_col: Column name for ward identifier.

    Returns:
        DataFrame indexed by ward with joined attributes.
    """
    if isinstance(data, gpd.GeoDataFrame) and data.geometry is not None:
        joined = gpd.sjoin(data, wards[[ward_id_col, "geometry"]], how="inner", predicate="within")
        return joined.drop(columns=["index_right"], errors="ignore")
    else:
        return pd.merge(data, wards[[ward_id_col]], on=ward_id_col, how="inner")


def flag_missing(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Add quality flag columns for specified variables.

    Flags: 0 = observed, 9 = missing.

    Args:
        df: Input DataFrame.
        columns: Columns to flag.

    Returns:
        DataFrame with added _qf columns.
    """
    for col in columns:
        if col in df.columns:
            df[f"{col}_qf"] = df[col].isna().astype(int) * 9
    return df


def run_prepare(config_path: str) -> gpd.GeoDataFrame:
    """Run the full data preparation pipeline.

    Args:
        config_path: Path to YAML configuration file.

    Returns:
        Prepared GeoDataFrame with one row per ward.
    """
    config = load_config(config_path)

    # Load ward boundaries
    wards = load_spatial(
        config.data.ward_boundaries.path,
        target_crs=config.spatial.crs,
    )
    wards["area_km2"] = wards.geometry.area / 1e6

    # Load and join each data source
    if config.data.water_service:
        water = load_tabular(config.data.water_service.path)
        wards = wards.merge(
            water,
            on=config.data.water_service.ward_id_column,
            how="left",
        )

    if config.data.sanitation:
        sanitation = load_tabular(config.data.sanitation.path)
        wards = wards.merge(
            sanitation,
            on=config.data.sanitation.ward_id_column,
            how="left",
        )

    if config.data.health_outcomes:
        health = load_tabular(config.data.health_outcomes.path)
        wards = wards.merge(
            health,
            on=config.data.health_outcomes.ward_id_column,
            how="left",
        )

    # Flag missing values
    flag_columns = [v for v in config.covariates.variables if v in wards.columns]
    wards = flag_missing(wards, flag_columns)

    # Save processed data
    output_path = Path(config.export.output_dir) / "prepared_wards.gpkg"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wards.to_file(output_path, driver="GPKG")

    print(f"Prepared data saved to {output_path} ({len(wards)} wards)")
    return wards
