"""Covariate construction and transformation."""

import numpy as np
import pandas as pd

from darwash.config import load_config


def standardise(series: pd.Series) -> pd.Series:
    """Standardise a series to zero mean and unit variance."""
    mean = series.mean()
    std = series.std()
    if std == 0:
        return series - mean
    return (series - mean) / std


def encode_sanitation_ordinal(series: pd.Series) -> pd.Series:
    """Encode sanitation type as an ordinal variable.

    Mapping:
        sewer = 5, septic_tank = 4, lined_pit = 3,
        unlined_pit = 2, open_defecation = 1, mixed = 3.
    """
    mapping = {
        "sewer": 5,
        "septic_tank": 4,
        "lined_pit": 3,
        "unlined_pit": 2,
        "open_defecation": 1,
        "mixed": 3,
    }
    return series.map(mapping).fillna(2)


def build_fsm_score(
    truck_service: pd.Series,
    distance_to_disposal: pd.Series,
    informal_dumping: pd.Series,
    max_distance_km: float = 20.0,
) -> pd.Series:
    """Build a composite FSM access score.

    Args:
        truck_service: Binary indicator (1 = vacuum truck service present).
        distance_to_disposal: Distance to nearest safe disposal site in km.
        informal_dumping: Binary indicator (1 = informal dumping hotspot present).
        max_distance_km: Maximum distance for scaling.

    Returns:
        FSM access score between 0 (worst) and 1 (best).
    """
    distance_score = 1 - (distance_to_disposal.clip(upper=max_distance_km) / max_distance_km)
    score = (0.4 * truck_service + 0.4 * distance_score + 0.2 * (1 - informal_dumping))
    return score.clip(0, 1)


def build_covariate_matrix(df: pd.DataFrame, variables: list[str], do_standardise: bool = True) -> pd.DataFrame:
    """Build the model covariate matrix from a prepared ward dataframe.

    Args:
        df: Prepared ward-level DataFrame.
        variables: List of covariate column names.
        do_standardise: Whether to standardise continuous variables.

    Returns:
        DataFrame with covariate columns, indexed by ward.
    """
    X = pd.DataFrame(index=df.index)

    for var in variables:
        if var == "log_population_density" and "population_density" in df.columns:
            X[var] = np.log1p(df["population_density"])
        elif var in df.columns:
            X[var] = df[var]
        else:
            print(f"Warning: covariate '{var}' not found in data, skipping.")
            continue

    if do_standardise:
        binary_cols = ["informal_settlement"]
        for col in X.columns:
            if col not in binary_cols and X[col].dtype in [np.float64, np.float32, np.int64]:
                X[col] = standardise(X[col])

    return X


def run_build_covariates(config_path: str) -> pd.DataFrame:
    """Run the covariate construction pipeline.

    Args:
        config_path: Path to YAML configuration file.

    Returns:
        Covariate matrix as a DataFrame.
    """
    import geopandas as gpd
    from pathlib import Path

    config = load_config(config_path)

    # Load prepared data
    prepared_path = Path(config.export.output_dir) / "prepared_wards.gpkg"
    wards = gpd.read_file(prepared_path)

    X = build_covariate_matrix(
        wards,
        variables=config.covariates.variables,
        do_standardise=config.covariates.standardise,
    )

    # Save covariate matrix
    output_path = Path(config.export.output_dir) / "covariate_matrix.csv"
    X.to_csv(output_path)
    print(f"Covariate matrix saved to {output_path} ({X.shape[0]} units, {X.shape[1]} covariates)")

    return X
