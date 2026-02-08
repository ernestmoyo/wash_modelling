"""Tests for risk model components."""

import numpy as np
import pandas as pd

from darwash.model.risk_index import (
    build_risk_surface,
    compute_risk_index,
    rescale_minmax,
    rescale_percentile,
)


def test_compute_risk_index_shape(sample_covariates):
    beta = np.ones(sample_covariates.shape[1])
    R = compute_risk_index(sample_covariates, beta, alpha=0.0)
    assert R.shape == (9,)


def test_compute_risk_index_with_spatial_effect(sample_covariates):
    beta = np.ones(sample_covariates.shape[1])
    u = np.random.default_rng(42).normal(0, 0.1, 9)
    R_with = compute_risk_index(sample_covariates, beta, spatial_effect=u)
    R_without = compute_risk_index(sample_covariates, beta)
    assert not np.allclose(R_with, R_without)


def test_rescale_minmax():
    R = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    scaled = rescale_minmax(R, low=0, high=100)
    assert scaled.min() == 0.0
    assert scaled.max() == 100.0
    assert len(scaled) == 5


def test_rescale_minmax_constant():
    R = np.array([3.0, 3.0, 3.0])
    scaled = rescale_minmax(R)
    assert np.allclose(scaled, 50.0)


def test_rescale_percentile():
    R = np.array([10.0, 20.0, 30.0, 40.0, 50.0])
    scaled = rescale_percentile(R, high=100)
    assert scaled.min() == 20.0  # rank 1/5 * 100
    assert scaled.max() == 100.0  # rank 5/5 * 100


def test_build_risk_surface_returns_series(sample_covariates):
    beta = np.ones(sample_covariates.shape[1]) / sample_covariates.shape[1]
    risk = build_risk_surface(sample_covariates, beta, scale_method="minmax")
    assert isinstance(risk, pd.Series)
    assert risk.name == "risk_score"
    assert risk.min() >= 0
    assert risk.max() <= 100
