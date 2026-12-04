"""Deterministic lap-by-lap race simulation, reproducing Chapter 6."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd

from .model import LapTimeModel, RACE_LAPS, SUPPORTED_COMPOUNDS


@dataclass(frozen=True)
class Stint:
    compound: str
    laps: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "compound", str(self.compound).upper().strip())
        if self.compound not in SUPPORTED_COMPOUNDS:
            raise ValueError(f"Unsupported tyre compound: {self.compound}")
        if isinstance(self.laps, bool) or not isinstance(self.laps, (int, np.integer)):
            raise TypeError("Stint laps must be an integer.")
        if self.laps < 1:
            raise ValueError("A stint must contain at least one lap.")


@dataclass
class RaceSimulation:
    strategy: tuple[Stint, ...]
    pit_loss: float
    total_seconds: float
    lap_seconds: float
    pit_seconds: float
    laps: pd.DataFrame

    @property
    def stops(self) -> int:
        return len(self.strategy) - 1


def coerce_strategy(strategy: Iterable[Stint | tuple[str, int]]) -> tuple[Stint, ...]:
    return tuple(
        item if isinstance(item, Stint) else Stint(*item)
        for item in strategy
    )


def validate_strategy(
    strategy: Iterable[Stint | tuple[str, int]],
    race_laps: int = RACE_LAPS,
    min_stint: int = 5,
    require_two_compounds: bool = True,
) -> tuple[Stint, ...]:
    result = coerce_strategy(strategy)
    if len(result) not in (2, 3):
        raise ValueError("The prototype supports one or two pit stops (2 or 3 stints).")
    if sum(s.laps for s in result) != race_laps:
        raise ValueError(f"Stint lengths must total exactly {race_laps} laps.")
    if min(s.laps for s in result) < min_stint:
        raise ValueError(f"Each stint must contain at least {min_stint} laps.")
    if require_two_compounds and len({s.compound for s in result}) < 2:
        raise ValueError("A dry-weather strategy must use HARD and MEDIUM.")
    return result


def simulate_race(
    model: LapTimeModel,
    strategy: Iterable[Stint | tuple[str, int]],
    pit_loss: float = 22.0,
    *,
    race_laps: int = RACE_LAPS,
    min_stint: int = 5,
) -> RaceSimulation:
    if not np.isfinite(pit_loss) or pit_loss < 0:
        raise ValueError("The pit-stop loss must be a nonnegative finite number.")
    if race_laps != RACE_LAPS:
        raise ValueError("This fitted model is restricted to 53-lap Monza simulations.")
    stints = validate_strategy(strategy, race_laps, min_stint)
    records: list[dict] = []
    race_lap = 1
    cumulative = 0.0

    for stint_no, stint in enumerate(stints, start=1):
        race_numbers = np.arange(race_lap, race_lap + stint.laps)
        tyre_ages = np.arange(stint.laps)
        times = model.predict_many(race_numbers, tyre_ages, stint.compound)
        for i, (lap, age, lap_time) in enumerate(zip(race_numbers, tyre_ages, times)):
            is_pit_lap = i == stint.laps - 1 and stint_no < len(stints)
            applied_pit = float(pit_loss) if is_pit_lap else 0.0
            cumulative += float(lap_time) + applied_pit
            records.append({
                "race_lap": int(lap),
                "stint": stint_no,
                "compound": stint.compound,
                "tyre_age": int(age),
                "predicted_lap_time": float(lap_time),
                "pit_loss_after_lap": applied_pit,
                "cumulative_seconds": cumulative,
            })
        race_lap += stint.laps

    laps_df = pd.DataFrame.from_records(records)
    lap_seconds = float(laps_df["predicted_lap_time"].sum())
    pit_seconds = (len(stints) - 1) * float(pit_loss)
    total_seconds = lap_seconds + pit_seconds
    if not np.isclose(total_seconds, laps_df["cumulative_seconds"].iloc[-1]):
        raise ArithmeticError("Cumulative race time is inconsistent.")
    return RaceSimulation(
        stints, float(pit_loss), total_seconds, lap_seconds,
        pit_seconds, laps_df
    )
