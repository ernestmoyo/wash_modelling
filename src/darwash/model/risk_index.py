"""Latent risk index construction (Mode B)."""

import numpy as np
import pandas as pd


def compute_risk_index(
    X: pd.DataFrame,
    beta: np.ndarray,
    alpha: float = 0.0,
    spatial_effect: np.ndarray | None = None,
) -> np.ndarray:
    """Compute the latent risk index R_s = alpha + beta' * X_s + u_s.

    Args:
        X: Covariate matrix (n_wards, n_covariates).
        beta: Regression coefficients (n_covariates,).
        alpha: Intercept.
        spatial_effect: Optional spatially structured random effect (n_wards,).

    Returns:
        Raw risk index array (n_wards,).
    """
    R = alpha + X.values @ beta
    if spatial_effect is not None:
        R += spatial_effect
    return R


def rescale_minmax(R: np.ndarray, low: float = 0.0, high: float = 100.0) -> np.ndarray:
    """Rescale risk index to [low, high] using min-max normalisation."""
    r_min, r_max = R.min(), R.max()
    if r_max == r_min:
        return np.full_like(R, (low + high) / 2)
    return low + (R - r_min) / (r_max - r_min) * (high - low)


def rescale_percentile(R: np.ndarray, high: float = 100.0) -> np.ndarray:
    """Rescale risk index to percentile ranks."""
    from scipy.stats import rankdata

    ranks = rankdata(R, method="average")
    return ranks / len(R) * high


def build_risk_surface(
    X: pd.DataFrame,
    beta: np.ndarray,
    alpha: float = 0.0,
    spatial_effect: np.ndarray | None = None,
    scale_method: str = "minmax",
) -> pd.Series:
    """Build the full risk surface as a scaled index.

    Args:
        X: Covariate matrix.
        beta: Regression coefficients.
        alpha: Intercept.
        spatial_effect: Optional spatial random effect.
        scale_method: 'minmax' or 'percentile'.

    Returns:
        Series of risk scores (0--100) indexed like X.
    """
    R = compute_risk_index(X, beta, alpha, spatial_effect)
    if scale_method == "minmax":
        scaled = rescale_minmax(R)
    elif scale_method == "percentile":
        scaled = rescale_percentile(R)
    else:
        raise ValueError(f"Unknown scale method: {scale_method}")
    return pd.Series(scaled, index=X.index, name="risk_score")
