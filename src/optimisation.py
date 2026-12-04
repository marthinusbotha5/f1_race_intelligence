"""Exhaustive one- and two-stop strategy search for the 53-lap Monza prototype."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Iterator

import numpy as np
import pandas as pd

from .model import LapTimeModel, RACE_LAPS, SUPPORTED_COMPOUNDS
from .simulation import Stint, simulate_race


def generate_strategies(
    race_laps: int = RACE_LAPS, min_stint: int = 5
) -> Iterator[tuple[Stint, ...]]:
    """Replicate the chapter-6 search space, including two consecutive same-tyre sets."""
    for first in range(min_stint, race_laps - min_stint + 1):
        second = race_laps - first
        for compounds in product(SUPPORTED_COMPOUNDS, repeat=2):
            if len(set(compounds)) == 2:
                yield (Stint(compounds[0], first), Stint(compounds[1], second))

    for first in range(min_stint, race_laps - 2 * min_stint + 1):
        for second in range(min_stint, race_laps - first - min_stint + 1):
            third = race_laps - first - second
            for compounds in product(SUPPORTED_COMPOUNDS, repeat=3):
                if len(set(compounds)) < 2:
                    continue
                yield (
                    Stint(compounds[0], first),
                    Stint(compounds[1], second),
                    Stint(compounds[2], third),
                )


def precompute_stint_times(model: LapTimeModel, race_laps: int = RACE_LAPS):
    """time[compound][start_lap, stint_length] = predicted sum for that stint."""
    tables = {}
    for compound in SUPPORTED_COMPOUNDS:
        table = np.full((race_laps + 1, race_laps + 1), np.nan)
        for start in range(1, race_laps + 1):
            n = race_laps + 1 - start
            times = model.predict_many(
                np.arange(start, start + n),
                np.arange(n),
                compound
            )
            table[start, 1:n + 1] = np.cumsum(times)
        tables[compound] = table
    return tables


def base_time(strategy: tuple[Stint, ...], tables: dict) -> float:
    start = 1
    total = 0.0
    for stint in strategy:
        total += tables[stint.compound][start, stint.laps]
        start += stint.laps
    return float(total)


@dataclass(frozen=True)
class StrategyScore:
    strategy: tuple[Stint, ...]
    lap_seconds: float
    total_seconds: float

    @property
    def stops(self) -> int:
        return len(self.strategy) - 1

    @property
    def label(self) -> str:
        return "  →  ".join(f"{s.compound} {s.laps}" for s in self.strategy)


@dataclass
class OptimisationResult:
    best: StrategyScore
    by_stops: dict[int, StrategyScore]
    ranked: list[StrategyScore]
    count: int
    pit_loss: float
    min_stint: int


def optimise_strategies(
    model: LapTimeModel,
    pit_loss: float = 22.0,
    min_stint: int = 5,
    race_laps: int = RACE_LAPS,
) -> OptimisationResult:
    if race_laps != RACE_LAPS:
        raise ValueError("The available model supports the 53-lap Monza race only.")
    if not np.isfinite(pit_loss) or pit_loss < 0:
        raise ValueError("Pit loss must be a nonnegative finite number.")
    if min_stint < 1 or 3 * min_stint > race_laps:
        raise ValueError("Invalid minimum stint length.")
    tables = precompute_stint_times(model, race_laps)
    ranked = [
        StrategyScore(
            strategy=s,
            lap_seconds=(lap_total := base_time(s, tables)),
            total_seconds=lap_total + (len(s) - 1) * pit_loss,
        )
        for s in generate_strategies(race_laps, min_stint)
    ]
    # Mathematical ties arise because this additive model does not account for
    # traffic or compound-dependent track evolution. Choose a stable,
    # human-readable representative that matches the original notebook.
    def rank_key(score: StrategyScore):
        preferred_first = "HARD" if score.stops == 1 else "MEDIUM"
        return (
            round(score.total_seconds, 6),
            0 if score.strategy[0].compound == preferred_first else 1,
            tuple(s.laps for s in score.strategy),
        )

    ranked.sort(key=rank_key)
    if not ranked:
        raise ValueError("No feasible strategies under the chosen constraints.")
    best_by_stop = {}
    for score in ranked:
        best_by_stop.setdefault(score.stops, score)
    if set(best_by_stop) != {1, 2}:
        raise ValueError("Search space must contain one- and two-stop strategies.")
    # Recheck that the optimised base sum agrees with the lap-by-lap engine.
    best_check = simulate_race(
        model, ranked[0].strategy, pit_loss, min_stint=min_stint
    )
    if not np.isclose(best_check.total_seconds, ranked[0].total_seconds):
        raise ArithmeticError("Optimisation and simulation disagree.")
    return OptimisationResult(
        best=ranked[0], by_stops=best_by_stop, ranked=ranked,
        count=len(ranked), pit_loss=pit_loss, min_stint=min_stint
    )


def sensitivity_curve(
    one_stop: StrategyScore,
    two_stop: StrategyScore,
    pit_losses: np.ndarray,
) -> tuple[pd.DataFrame, float]:
    """The winning strategy within each stop-count class is P-independent."""
    p = np.asarray(pit_losses, dtype=float)
    one = one_stop.lap_seconds + p
    two = two_stop.lap_seconds + 2 * p
    threshold = one_stop.lap_seconds - two_stop.lap_seconds
    curve = pd.DataFrame({
        "pit_loss": p,
        "one_stop_total": one,
        "two_stop_total": two,
        "preferred": np.where(one <= two, "ONE STOP", "TWO STOPS"),
    })
    return curve, float(threshold)
