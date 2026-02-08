"""Raw data loading and schema validation."""

from pathlib import Path

import geopandas as gpd
import pandas as pd


def load_spatial(path: str | Path, target_crs: str = "EPSG:32737") -> gpd.GeoDataFrame:
    """Load a spatial dataset and reproject to the target CRS.

    Args:
        path: Path to a shapefile, GeoPackage, or GeoJSON.
        target_crs: Target coordinate reference system.

    Returns:
        GeoDataFrame reprojected to target_crs.
    """
    gdf = gpd.read_file(path)
    if gdf.crs is None:
        raise ValueError(f"No CRS found in {path}. Please set CRS before loading.")
    if gdf.crs.to_epsg() != int(target_crs.split(":")[1]):
        gdf = gdf.to_crs(target_crs)
    return gdf


def load_tabular(path: str | Path) -> pd.DataFrame:
    """Load a tabular dataset (CSV or Excel).

    Args:
        path: Path to a CSV or Excel file.

    Returns:
        DataFrame with the loaded data.
    """
    path = Path(path)
    if path.suffix in (".csv", ".tsv"):
        return pd.read_csv(path)
    elif path.suffix in (".xlsx", ".xls"):
        return pd.read_excel(path)
    else:
        raise ValueError(f"Unsupported tabular format: {path.suffix}")


def load_raster(path: str | Path):
    """Load a raster dataset.

    Args:
        path: Path to a GeoTIFF or other raster file.

    Returns:
        Tuple of (numpy array, rasterio transform, CRS).
    """
    import rasterio

    with rasterio.open(path) as src:
        data = src.read(1)
        transform = src.transform
        crs = src.crs
    return data, transform, crs
