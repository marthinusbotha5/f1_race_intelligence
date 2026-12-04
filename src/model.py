"""Exact feature-order reproduction of the Chapter 5 OLS model.

The seven features and coefficients are loaded from the project's saved
advanced_model.npz artifact, not estimated again inside the dashboard.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

RACE_LAPS = 53
SUPPORTED_COMPOUNDS = ("HARD", "MEDIUM")
CANONICAL_FEATURES = (
    "intercept",
    "tyre_age",
    "lap_number",
    "medium",
    "soft",
    "tyre_age_squared",
    "age_medium",
)
FEATURE_ALIASES = {"tyre_age_sqaured": "tyre_age_squared"}


@dataclass(frozen=True)
class LapTimeModel:
    coefficients: np.ndarray
    features: tuple[str, ...]
    source: str

    @classmethod
    def load(cls, path: str | Path) -> "LapTimeModel":
        path = Path(path)
        with np.load(path, allow_pickle=False) as archive:
            coefficients = np.asarray(archive["coefficients"], dtype=float)
            features = tuple(
                FEATURE_ALIASES.get(str(name), str(name))
                for name in archive["features"]
            )
        if features != CANONICAL_FEATURES:
            raise ValueError(
                f"Unexpected model features/order: {features}. "
                f"Expected {CANONICAL_FEATURES}."
            )
        if coefficients.shape != (len(CANONICAL_FEATURES),):
            raise ValueError(f"Expected 7 coefficients; got {coefficients.shape}")
        if not np.all(np.isfinite(coefficients)):
            raise ValueError("Model coefficients contain non-finite values.")
        coefficients.setflags(write=False)
        return cls(coefficients, features, str(path))

    def predict_lap(self, race_lap: int, tyre_age: int, compound: str) -> float:
        result = self.predict_many(
            np.asarray([race_lap]),
            np.asarray([tyre_age]),
            compound,
        )
        return float(result[0])

    def predict_many(
        self, race_laps: np.ndarray, tyre_ages: np.ndarray, compound: str
    ) -> np.ndarray:
        compound = str(compound).upper().strip()
        if compound not in SUPPORTED_COMPOUNDS:
            raise ValueError(
                f"Unsupported compound {compound!r}; only HARD and MEDIUM "
                "have sufficient observations for the strategy prototype."
            )
        race_laps = np.asarray(race_laps, dtype=float)
        tyre_ages = np.asarray(tyre_ages, dtype=float)
        if race_laps.shape != tyre_ages.shape or race_laps.ndim != 1:
            raise ValueError("race_laps and tyre_ages must be equal-length 1-D arrays.")
        if not np.all(np.isfinite(race_laps)) or not np.all(np.isfinite(tyre_ages)):
            raise ValueError("Lap indices and tyre ages must be finite.")
        if np.any((race_laps < 1) | (race_laps > RACE_LAPS)):
            raise ValueError(f"Race lap must be between 1 and {RACE_LAPS}.")
        if np.any(tyre_ages < 0):
            raise ValueError("Tyre age cannot be negative.")
        medium = float(compound == "MEDIUM")
        x = np.column_stack((
            np.ones(race_laps.size),
            tyre_ages,
            race_laps,
            np.full(race_laps.size, medium),
            np.zeros(race_laps.size),  # SOFT explicitly unsupported
            tyre_ages ** 2,
            tyre_ages * medium,
        ))
        return x @ self.coefficients
