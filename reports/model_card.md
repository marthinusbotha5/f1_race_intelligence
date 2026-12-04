# Model Card — Monza 2024 Advanced OLS Prototype

**Model type:** OLS linear regression with a quadratic tyre-age feature and tyre age × MEDIUM interaction.

**Training artefact:** `data/processed/advanced_model.npz` from the archived Chapter 5 notebook. The application loads the exact saved coefficient order; it does not retrain at launch.

**Intended use:** exploratory per-lap forecast and comparison of simplified, same-race, 53-lap dry strategies with HARD and MEDIUM compounds.

**Not intended for:** live operational team decisions, cross-circuit forecasts, causal tyre-performance claims, race-specific forecasts outside Monza 2024, or prediction uncertainty quantification.

## Predictors

1. Intercept
2. Tyre age (at start of lap)
3. Absolute race lap number
4. MEDIUM dummy (HARD reference)
5. SOFT dummy (not used in simulator)
6. Squared tyre age
7. Tyre age × MEDIUM

Original model feature metadata spells the sixth field as `tyre_age_sqaured`; the loader maps that specific legacy name to the canonical spelling while preserving coefficient order.

## Data and evaluation

- 2024 Italian Grand Prix at Monza; OpenF1 race timing and tyre-stint data.
- 1,009 initial lap records; 927 preliminary modelling observations.
- 685 HARD, 241 MEDIUM, 1 SOFT modelling observations.
- 744 training / 183 test observations, grouped by driver and stint.
- Advanced test RMSE **0.9325 s**, test R² **0.6275**.
- Tyre-age-only baseline test RMSE **1.5318 s**, test R² **−0.0050**.

## Known weaknesses

- Global slow-lap outlier threshold was selected before data split.
- Only one race, and one held-out group split, were evaluated.
- Residuals within drivers/stints are likely correlated.
- Intercept extrapolates beyond some observed feature combinations.
- Variable tyre set condition and full pit-stop causal effects were not identified.
- Fixed effective pit cost of 22 seconds is an **assumption**, not a validated value.
- Compounds and pit stops were not randomly assigned.
- No calibrated predictive intervals for complete races.

## Decision scope

At pit loss 22 s and minimum stint length 5, the prototype searches 4,768 strategies. Its representative optimal one-stop strategy is **HARD 28 → MEDIUM 25** (4,521.03 s); best two-stop 4,527.74 s. The break-even effective pit cost is approximately 15.29 s. Some tyre-compound orders tie to within numerical precision.

## Safe interpretation

The race strategy is **optimal only under this fitted, simplified observational model**. Performance cannot be transferred to other circuits without new data and validation.
