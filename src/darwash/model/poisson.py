"""Bayesian Poisson / Negative Binomial spatial model (Mode A)."""

import numpy as np

from darwash.config import load_config


def build_pymc_model(X, y, adjacency, offset=None):
    """Build a PyMC spatial GLM for diarrhoea counts.

    Args:
        X: Covariate matrix (n_wards, n_covariates), numpy array.
        y: Observed counts (n_wards,), numpy array.
        adjacency: Dictionary with 'node1', 'node2', 'n_edges' from spatial.build_node_adjacency_lists.
        offset: Log-population offset (n_wards,). If None, no offset is used.

    Returns:
        PyMC model object.
    """
    import pymc as pm

    n_wards, n_covariates = X.shape

    with pm.Model() as model:
        # Priors
        alpha = pm.Normal("alpha", mu=0, sigma=5)
        beta = pm.Normal("beta", mu=0, sigma=2.5, shape=n_covariates)
        sigma_u = pm.HalfNormal("sigma_u", sigma=1)
        phi = pm.HalfNormal("phi", sigma=5)

        # Spatial random effect (ICAR)
        u = pm.ICAR(
            "u",
            W=adjacency,
            sigma=sigma_u,
            shape=n_wards,
        )

        # Linear predictor
        eta = alpha + pm.math.dot(X, beta) + u
        if offset is not None:
            eta = eta + offset

        mu = pm.math.exp(eta)

        # Likelihood
        pm.NegativeBinomial("y_obs", mu=mu, alpha=phi, observed=y)

    return model


def fit_model(model, chains=4, warmup=1000, samples=1000):
    """Run MCMC inference on the model.

    Args:
        model: PyMC model object.
        chains: Number of MCMC chains.
        warmup: Number of warmup/tuning iterations.
        samples: Number of sampling iterations per chain.

    Returns:
        ArviZ InferenceData object.
    """
    import pymc as pm

    with model:
        trace = pm.sample(
            draws=samples,
            tune=warmup,
            chains=chains,
            return_inferencedata=True,
            target_accept=0.9,
        )
    return trace


def run_fit(config_path: str):
    """Run the full model fitting pipeline.

    Args:
        config_path: Path to YAML configuration file.
    """
    import geopandas as gpd
    import pandas as pd
    from pathlib import Path

    from darwash.model.spatial import build_adjacency_matrix, build_node_adjacency_lists

    config = load_config(config_path)
    output_dir = Path(config.export.output_dir)

    # Load prepared data
    wards = gpd.read_file(output_dir / "prepared_wards.gpkg")
    X = pd.read_csv(output_dir / "covariate_matrix.csv", index_col=0)

    # Build adjacency
    W, _ = build_adjacency_matrix(wards)
    adj = build_node_adjacency_lists(W)

    if config.model.mode == "A" and "diarrhoea_cases" in wards.columns:
        y = wards["diarrhoea_cases"].values
        offset = np.log(wards["population_density"].values + 1) if "population_density" in wards.columns else None

        model = build_pymc_model(X.values, y, adj, offset=offset)
        trace = fit_model(
            model,
            chains=config.model.chains,
            warmup=config.model.warmup,
            samples=config.model.samples,
        )

        # Save trace
        import arviz as az
        az.to_netcdf(trace, str(output_dir / "model_trace.nc"))
        print(f"Model trace saved to {output_dir / 'model_trace.nc'}")
    else:
        print("Mode B (latent index): fitting via weighted covariates.")
        print("Use 'darwash model predict' to generate the risk surface.")
