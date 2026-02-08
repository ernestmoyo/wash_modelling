"""Tests for covariate construction."""

import numpy as np
import pandas as pd

from darwash.data.covariates import (
    build_covariate_matrix,
    build_fsm_score,
    encode_sanitation_ordinal,
    standardise,
)


def test_standardise_zero_mean_unit_var():
    s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    result = standardise(s)
    assert abs(result.mean()) < 1e-10
    assert abs(result.std() - 1.0) < 1e-10


def test_standardise_constant_series():
    s = pd.Series([5.0, 5.0, 5.0])
    result = standardise(s)
    assert (result == 0).all()


def test_encode_sanitation_ordinal():
    s = pd.Series(["sewer", "septic_tank", "unlined_pit", "open_defecation"])
    result = encode_sanitation_ordinal(s)
    assert result.tolist() == [5, 4, 2, 1]


def test_build_fsm_score_bounds():
    truck = pd.Series([1, 0, 1, 0])
    distance = pd.Series([0.5, 15.0, 5.0, 25.0])
    dumping = pd.Series([0, 1, 0, 1])
    score = build_fsm_score(truck, distance, dumping)
    assert (score >= 0).all()
    assert (score <= 1).all()


def test_build_covariate_matrix(sample_covariates):
    variables = ["continuity_hours", "piped_coverage", "informal_settlement"]
    X = build_covariate_matrix(sample_covariates, variables, do_standardise=True)
    assert X.shape == (9, 3)
    # Informal settlement should not be standardised
    assert set(X.columns) == set(variables)
