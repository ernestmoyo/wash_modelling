"""Configuration loading and validation for DarWASH Risk."""

from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class SpatialConfig(BaseModel):
    unit: str = Field(default="ward", description="Spatial unit type: 'ward' or 'grid'")
    crs: str = Field(default="EPSG:32737", description="Coordinate reference system")
    grid_resolution_m: int = Field(default=500, description="Grid cell size in metres (if unit='grid')")


class DataSourceConfig(BaseModel):
    path: str = Field(description="Path to the data file")
    format: str = Field(default="auto", description="File format (auto, csv, shp, geojson, gpkg, tif)")
    ward_id_column: str = Field(default="ward_id", description="Column name for ward identifier")


class DataConfig(BaseModel):
    ward_boundaries: DataSourceConfig
    water_service: DataSourceConfig | None = None
    sanitation: DataSourceConfig | None = None
    settlement: DataSourceConfig | None = None
    health_outcomes: DataSourceConfig | None = None
    environment: DataSourceConfig | None = None


class CovariateConfig(BaseModel):
    variables: list[str] = Field(
        default=[
            "continuity_hours",
            "piped_coverage",
            "improved_sanitation_share",
            "fsm_access_score",
            "informal_settlement",
            "log_population_density",
            "flood_prone",
        ]
    )
    standardise: bool = Field(default=True, description="Standardise continuous covariates")
    imputation: str = Field(default="spatial_mean", description="Imputation strategy: 'spatial_mean', 'median', 'none'")


class ModelConfig(BaseModel):
    mode: str = Field(default="B", description="Model mode: 'A' (health-data) or 'B' (latent index)")
    spatial_prior: str = Field(default="bym2", description="Spatial prior: 'icar' or 'bym2'")
    likelihood: str = Field(default="negbin", description="Likelihood: 'poisson' or 'negbin'")
    chains: int = Field(default=4)
    warmup: int = Field(default=1000)
    samples: int = Field(default=1000)
    backend: str = Field(default="pymc", description="Inference backend: 'pymc' or 'cmdstanpy'")


class ExportConfig(BaseModel):
    formats: list[str] = Field(default=["geojson", "csv"])
    output_dir: str = Field(default="outputs/")
    risk_scale: str = Field(default="minmax", description="Risk rescaling: 'minmax' or 'percentile'")


class DarwashConfig(BaseModel):
    spatial: SpatialConfig = Field(default_factory=SpatialConfig)
    data: DataConfig
    covariates: CovariateConfig = Field(default_factory=CovariateConfig)
    model: ModelConfig = Field(default_factory=ModelConfig)
    export: ExportConfig = Field(default_factory=ExportConfig)


def load_config(config_path: str | Path) -> DarwashConfig:
    """Load and validate a YAML configuration file."""
    config_path = Path(config_path)
    with open(config_path) as f:
        raw = yaml.safe_load(f)
    return DarwashConfig(**raw)
