"""Shared test fixtures for DarWASH Risk."""

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import box


@pytest.fixture
def sample_wards():
    """Create a synthetic 3x3 grid of ward polygons for testing."""
    polygons = []
    ward_ids = []
    ward_names = []
    for i in range(3):
        for j in range(3):
            polygons.append(box(i * 1000, j * 1000, (i + 1) * 1000, (j + 1) * 1000))
            ward_ids.append(f"W{i}{j}")
            ward_names.append(f"Ward_{i}_{j}")

    gdf = gpd.GeoDataFrame(
        {
            "ward_id": ward_ids,
            "ward_name": ward_names,
            "district": ["Test"] * 9,
            "geometry": polygons,
        },
        crs="EPSG:32737",
    )
    return gdf


@pytest.fixture
def sample_covariates():
    """Create a synthetic covariate matrix."""
    rng = np.random.default_rng(42)
    n = 9
    return pd.DataFrame(
        {
            "continuity_hours": rng.normal(0, 1, n),
            "piped_coverage": rng.normal(0, 1, n),
            "improved_sanitation_share": rng.normal(0, 1, n),
            "fsm_access_score": rng.normal(0, 1, n),
            "informal_settlement": rng.choice([0, 1], n),
            "log_population_density": rng.normal(0, 1, n),
            "flood_prone": rng.normal(0, 1, n),
        }
    )


@pytest.fixture
def test_data_dir():
    """Return the test data directory path."""
    return Path(__file__).parent / "test_data"
