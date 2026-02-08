"""Scenario analysis and counterfactual prediction."""

import numpy as np
import pandas as pd

from darwash.model.risk_index import build_risk_surface


def apply_intervention(
    X: pd.DataFrame,
    ward_ids: list,
    variable: str,
    new_value: float,
    ward_id_col: str = "ward_id",
    wards_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Apply an intervention to selected wards by modifying a covariate.

    Args:
        X: Covariate matrix.
        ward_ids: List of ward IDs to intervene on.
        variable: Covariate to modify.
        new_value: New value for the covariate (in original scale, pre-standardisation).
        ward_id_col: Column name for ward identifier in wards_df.
        wards_df: DataFrame with ward IDs to map indices.

    Returns:
        Modified covariate matrix.
    """
    X_mod = X.copy()
    if wards_df is not None:
        mask = wards_df[ward_id_col].isin(ward_ids)
        indices = wards_df.index[mask]
    else:
        indices = ward_ids
    X_mod.loc[indices, variable] = new_value
    return X_mod


def compute_risk_reduction(
    baseline_risk: pd.Series,
    scenario_risk: pd.Series,
) -> pd.DataFrame:
    """Compute absolute and relative risk reduction between baseline and scenario.

    Args:
        baseline_risk: Baseline risk scores.
        scenario_risk: Scenario risk scores.

    Returns:
        DataFrame with absolute_reduction and relative_reduction_pct columns.
    """
    result = pd.DataFrame(index=baseline_risk.index)
    result["baseline_risk"] = baseline_risk
    result["scenario_risk"] = scenario_risk
    result["absolute_reduction"] = baseline_risk - scenario_risk
    result["relative_reduction_pct"] = (result["absolute_reduction"] / baseline_risk * 100).fillna(0)
    return result


def run_predict(output_dir: str, config_path: str | None = None):
    """Generate risk surface predictions.

    Args:
        output_dir: Directory to write prediction outputs.
        config_path: Optional path to YAML config. If None, uses defaults.
    """
    from pathlib import Path

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if config_path:
        from darwash.config import load_config
        config = load_config(config_path)

        covariate_path = Path(config.export.output_dir) / "covariate_matrix.csv"
        X = pd.read_csv(covariate_path, index_col=0)
        scale_method = config.export.risk_scale
    else:
        X = pd.read_csv(output_dir / "covariate_matrix.csv", index_col=0)
        scale_method = "minmax"

    # For Mode B, use equal weights as default
    beta = np.ones(X.shape[1]) / X.shape[1]
    risk = build_risk_surface(X, beta, scale_method=scale_method)

    risk.to_csv(output_dir / "risk_scores.csv")
    print(f"Risk scores saved to {output_dir / 'risk_scores.csv'}")
