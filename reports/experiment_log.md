# Experiment Log — F1 Race Intelligence

Reconstructed from the supplied executed notebooks and original handwritten report. Figures below reflect the preserved notebook outputs; where a methodological limitation was identified, it is recorded explicitly rather than rewritten as a completed experiment.

## 001 — Historical data engineering

**Race:** 2024 Italian Grand Prix at Monza, OpenF1 race session key 9590.

**Input:** 1,009 lap records, 50 tyre-stint records (20 drivers). Stints were matched to laps by driver number and inclusive lap boundaries.

**Validation:** no duplicate driver/lap observations; driver sets matched; 1 unmatched lap, 0 multiply matched laps; 30 flagged pit-out laps; 75 exploratory slow-lap outliers (overlapping filters mean these do not sum to exclusions).

**Output:** 927 filtered observations, with HARD 685, MEDIUM 241 and SOFT 1. Raw and processed datasets kept with their original `.pk1` filenames.

**Caveat:** outlier threshold derived on the full dataset, before the train/test split.

## 002 — Baseline OLS

Manual NumPy OLS, checked against NumPy and Scikit-learn.

- Intercept: 84.885142 s
- Tyre-age coefficient: −0.006732 s per lap of age
- In-sample MSE: 1.5572 s²
- In-sample RMSE: 1.2479 s
- R²: 0.0022
- Classical slope SE: 0.004688
- t: −1.4361, p: 0.151307
- 95% classical CI: [−0.015933, 0.002468]

**Interpretation:** tyre age alone explains almost none of the variation; the negative estimate may reflect omitted race-progression effects. Classical tests are provisional because observations are correlated.

## 003 — Expanded model specifications

| Specification | Train RMSE | R² | Adjusted R² |
|---|---:|---:|---:|
| Tyre age only | 1.2479 | 0.0022 | 0.0011 |
| + Race lap | 0.8970 | 0.4845 | 0.4833 |
| + Compound | 0.8876 | 0.4952 | 0.4930 |
| + Driver dummies | 0.5715 | 0.7907 | 0.7854 |
| + Quadratic age | 0.5698 | 0.7919 | 0.7864 |
| + Age × MEDIUM | 0.5682 | 0.7931 | 0.7874 |

VIFs calculated on four selected numerical predictors: tyre age 11.6461, tyre age squared 11.0834, race lap 1.4773, age × MEDIUM 1.0559.

## 004 — Grouped stint holdout

**Split:** `GroupShuffleSplit(test_size=0.20, random_state=42)` using driver + stint groups.

- Train: 744 laps
- Test: 183 laps
- Overlapping groups: 0

| Model | Train RMSE | Test RMSE | Train R² | Test R² |
|---|---:|---:|---:|---:|
| Tyre age only | 1.1678 | 1.5318 | 0.0033 | −0.0050 |
| Advanced seven-feature | 0.8845 | 0.9325 | 0.4282 | 0.6275 |

**Decision:** save the seven-feature advanced model for prototype simulation. It excludes driver dummies.

**Caveat:** preprocessing leakage and one-race validation limit claims.

## 005 — Lap prediction and race simulation

Saved `.npz` coefficients reproduced these illustrative predictions: fresh HARD, lap 10: 85.097 s; HARD age 15 at lap 10: 85.857 s; MEDIUM age 15 at lap 10: 86.112 s (the latter two are controlled feature comparisons, not necessarily feasible trajectories).

MEDIUM 20 → HARD 33, one stop at 22 s pit penalty: **4,522.52 s**. Simulation completed 53 laps across 2 stints.

## 006 — Exhaustive pit-stop optimisation

Search constraints: 53 laps, one or two stops, HARD and MEDIUM both used, minimum stint 5 laps, fresh tyres each stint.

- Candidate strategies: **4,768**
- Representative best one stop: HARD 28 → MEDIUM 25
- One-stop time: **4,521.03 s**
- Representative best two stops: MEDIUM 15 → HARD 19 → HARD 19
- Two-stop time: **4,527.74 s**
- Predicted one-stop advantage at 22 s pit loss: **6.71 s**
- Break-even effective pit loss: **~15.29 s**

**Caveat:** distinct compound orders can tie mathematically in this additive model.

## 007 — Simulation checks and dashboard production

- Leading strategy predicted lap sum: **4,499.03 s**
- Added pit loss: **22.00 s**
- Total: **4,521.03 s**
- Stint reset: HARD lap 28 age 27 → MEDIUM lap 29 age 0
- Reusable modules moved to `src/`
- Dashboard built in `app.py` with three interactive work areas
- Reference tests in `tests/` compare model, simulation and optimisation with the original notebook outputs

**Next research actions:** validate across new races; handle cleaning within the training fold; use observed pit-loss data; add traffic, safety-car conditions and uncertainty intervals.
