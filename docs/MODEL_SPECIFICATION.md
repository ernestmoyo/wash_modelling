# Model Specification

This document provides the full mathematical specification of the DarWASH Risk spatial model.

## Notation

| Symbol | Meaning |
|--------|---------|
| s | Spatial unit index (ward), s = 1, ..., S |
| t | Time period index, t = 1, ..., T |
| Y_{s,t} | Observed diarrhoea case count in unit s, period t |
| E_s | Expected count (population offset) for unit s |
| X_s | Covariate vector for unit s, dimension p |
| beta | Regression coefficient vector, dimension p |
| alpha | Intercept |
| u_s | Spatially structured random effect for unit s |
| v_t | Temporally structured random effect for period t |
| R_s | Latent risk index for unit s |

## Mode A: Health-Data Driven Model

### Likelihood

When ward-level diarrhoeal case counts are available:

```
Y_{s,t} ~ NegBin(mu_{s,t}, phi)
```

where `phi` is the overdispersion parameter. If overdispersion is negligible, this reduces to:

```
Y_{s,t} ~ Poisson(mu_{s,t})
```

### Linear Predictor

```
log(mu_{s,t}) = log(E_s) + alpha + beta' * X_s + u_s + v_t
```

- `log(E_s)` is an offset for the expected count based on ward population, ensuring the model estimates *rates* rather than raw counts.
- `alpha` is the global intercept.
- `beta' * X_s` captures the fixed effects of WASH covariates.
- `u_s` captures residual spatial variation not explained by covariates.
- `v_t` captures temporal variation (seasonality, trends).

### Covariates (X_s)

Default covariate set (configurable):

1. `continuity_hours` -- water supply continuity (hours/day), standardised.
2. `piped_coverage` -- proportion of buildings with piped connection.
3. `improved_sanitation_share` -- proportion with improved sanitation.
4. `fsm_access_score` -- fecal sludge management access (0--1).
5. `informal_settlement` -- binary indicator.
6. `log_population_density` -- log-transformed population density.
7. `flood_prone` -- proportion of ward area flood-prone.

All continuous covariates are standardised (zero mean, unit variance) before model fitting.

### Spatial Random Effect (u_s)

We use the Intrinsic Conditional Autoregressive (ICAR) prior:

```
u_s | u_{-s} ~ Normal( mean(u_j : j ~ s), sigma_u^2 / n_s )
```

where `j ~ s` denotes the set of wards adjacent to `s`, and `n_s` is the number of neighbours.

The adjacency matrix `W` is derived from the ward boundary shapefile (queen contiguity: wards sharing an edge or vertex are neighbours).

**Alternative:** BYM2 prior (Riebler et al., 2016), which decomposes `u_s` into a spatially structured component and an unstructured (IID) component with a mixing parameter. This is the recommended option when the number of wards is moderate (~90).

```
u_s = (sqrt(rho) * u_s^* + sqrt(1 - rho) * v_s^*) * sigma_u
```

where `u_s^*` follows the scaled ICAR and `v_s^*` ~ Normal(0, 1), and `rho` in [0, 1] controls the spatial fraction.

### Temporal Random Effect (v_t)

First-order random walk:

```
v_t | v_{t-1} ~ Normal(v_{t-1}, sigma_v^2)
```

This captures smooth temporal trends. For seasonal patterns, an additional seasonal component can be added.

### Priors

| Parameter | Prior |
|-----------|-------|
| alpha | Normal(0, 5) |
| beta_k | Normal(0, 2.5) for each k |
| sigma_u | HalfNormal(1) |
| sigma_v | HalfNormal(1) |
| phi (NB overdispersion) | HalfNormal(5) |
| rho (BYM2 mixing) | Beta(0.5, 0.5) |

Priors are weakly informative and can be adjusted in configuration.

### Inference

Default: MCMC via PyMC (NUTS sampler).
- 4 chains, 1000 warmup, 1000 sampling iterations per chain.
- Convergence diagnostics: R-hat < 1.01, effective sample size > 400.

Alternative: CmdStanPy backend for larger models or when Stan is preferred.

### Posterior Quantities of Interest

1. **Relative Risk (RR):** `exp(beta_k)` for each covariate -- the multiplicative change in risk per unit increase.
2. **Exceedance probability:** `P(RR_s > 1)` -- posterior probability that ward s has above-average risk.
3. **Fitted risk surface:** posterior mean of `mu_{s,t} / E_s` mapped across wards.
4. **Uncertainty surface:** posterior standard deviation or credible interval width.

---

## Mode B: Latent Risk Index

When health data are absent or unreliable.

### Formulation

```
R_s = alpha + beta' * X_s + u_s
```

where `R_s` is a latent (unobserved) risk score. The spatial random effect `u_s` follows the same ICAR or BYM2 prior as Mode A.

### Calibration

If partial disease data exist (e.g., for a subset of wards or a single time period):

1. Fit Mode A on the subset with available health data.
2. Use the estimated `beta` and spatial structure to predict `R_s` for all wards.
3. Validate against held-out wards if possible.

If no health data exist at all:

1. Fit using expert-elicited weights or equal weights for covariates.
2. Use spatial smoothing (ICAR) to borrow strength across neighbours.
3. Report as a relative index ("Ward A has 3x the risk score of Ward B") rather than an absolute rate.

### Rescaling

Raw `R_s` values are transformed to a 0--100 scale:

```
R_s^scaled = 100 * (R_s - min(R)) / (max(R) - min(R))
```

Or percentile-rank based:

```
R_s^scaled = 100 * rank(R_s) / S
```

The method is configurable.

---

## Scenario Analysis

### Counterfactual Prediction

To evaluate an intervention in ward set `A`:

1. Define modified covariates `X_s'` for wards in `A` (e.g., increase `continuity_hours` from 6 to 18).
2. Predict `mu_{s,t}'` or `R_s'` using posterior samples of `(alpha, beta, u_s)` and the modified `X_s'`.
3. Compute risk reduction: `Delta_s = mu_{s,t} - mu_{s,t}'` or `(R_s - R_s') / R_s * 100%`.

### Attribution / Partial Dependence

For each covariate `k`:

1. Hold all other covariates at their observed values.
2. Vary `X_{s,k}` across its range.
3. Plot the posterior mean of `mu` or `R` as a function of `X_{s,k}`.

This shows the marginal contribution of each WASH factor to risk.

### Priority Ranking

Wards are ranked by:
- Absolute risk: posterior mean of risk score.
- Intervention potential: expected risk reduction under a standard intervention package.
- Uncertainty-adjusted priority: wards with both high risk and high certainty.

---

## Model Diagnostics

### Convergence
- R-hat for all parameters.
- Trace plots and rank plots.
- Effective sample size (ESS bulk and tail).

### Predictive Performance
- Leave-one-out cross-validation (LOO-CV) via PSIS-LOO.
- Posterior predictive checks (PPC): observed vs predicted case distributions.
- Spatial residual maps: residuals should show no remaining spatial pattern.

### Sensitivity
- Prior sensitivity: refit with tighter/wider priors and compare posteriors.
- Covariate sensitivity: leave-one-out covariate analysis.
- Spatial structure sensitivity: compare ICAR vs BYM2 vs no spatial effect.

---

## References

- Besag, J., York, J., & Mollie, A. (1991). Bayesian image restoration, with two applications in spatial statistics. *Annals of the Institute of Statistical Mathematics*, 43(1), 1-20.
- Riebler, A., Sorbye, S. H., Simpson, D., & Rue, H. (2016). An intuitive Bayesian spatial model for disease mapping that accounts for scaling. *Statistical Methods in Medical Research*, 25(4), 1145-1165.
- Freeman, M. C., et al. (2017). The impact of sanitation on infectious disease and nutritional status. *International Journal of Hygiene and Environmental Health*, 220(6), 928-949.
- Wolf, J., et al. (2018). Impact of drinking water, sanitation and handwashing with soap on childhood diarrhoeal disease. *Tropical Medicine & International Health*, 23(5), 508-525.
