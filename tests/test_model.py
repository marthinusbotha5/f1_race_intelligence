"""Numerical regression tests against the original submitted notebooks."""
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from sklearn.model_selection import GroupShuffleSplit

from src.model import LapTimeModel, CANONICAL_FEATURES
from src.simulation import Stint, simulate_race, validate_strategy
from src.optimisation import (
    generate_strategies, optimise_strategies, sensitivity_curve
)

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture(scope="module")
def model():
    return LapTimeModel.load(ROOT/"data/processed/advanced_model.npz")

def test_artifact_feature_order(model):
    assert model.features == CANONICAL_FEATURES
    assert len(model.coefficients) == 7

def test_saved_example_predictions(model):
    assert model.predict_lap(10,0,"HARD") == pytest.approx(85.097,abs=.0006)
    assert model.predict_lap(10,15,"HARD") == pytest.approx(85.857,abs=.0006)
    assert model.predict_lap(10,15,"MEDIUM") == pytest.approx(86.112,abs=.0006)

def test_unsupported_tyre_fails_safely(model):
    with pytest.raises(ValueError):
        model.predict_lap(10,5,"SOFT")
    with pytest.raises(ValueError):
        model.predict_lap(0,0,"HARD")
    with pytest.raises(ValueError):
        model.predict_lap(1,-1,"MEDIUM")

def test_one_stop_total_matches_notebook(model):
    res=simulate_race(model,[("HARD",28),("MEDIUM",25)],pit_loss=22)
    assert len(res.laps)==53
    assert res.total_seconds==pytest.approx(4521.03,abs=.005)
    assert res.lap_seconds==pytest.approx(4499.03,abs=.005)
    assert res.pit_seconds==22
    assert res.laps["race_lap"].tolist()==list(range(1,54))
    assert res.laps.loc[res.laps["race_lap"]==29,"tyre_age"].iloc[0]==0
    assert res.laps.loc[res.laps["race_lap"]==28,"tyre_age"].iloc[0]==27

def test_original_manual_strategy_matches(model):
    result=simulate_race(model,[("MEDIUM",20),("HARD",33)],22)
    assert result.total_seconds==pytest.approx(4522.52,abs=.005)

def test_search_matches_notebook_and_break_even(model):
    result=optimise_strategies(model,22,min_stint=5)
    assert result.count==4768
    assert result.best.total_seconds==pytest.approx(4521.03,abs=.005)
    assert result.by_stops[2].total_seconds==pytest.approx(4527.74,abs=.005)
    assert [(x.compound,x.laps) for x in result.by_stops[1].strategy]==[
        ("HARD",28),("MEDIUM",25)]
    assert [(x.compound,x.laps) for x in result.by_stops[2].strategy]==[
        ("MEDIUM",15),("HARD",19),("HARD",19)]
    curve,break_even=sensitivity_curve(
        result.by_stops[1],result.by_stops[2],np.array([10,15,22,30])
    )
    assert break_even==pytest.approx(15.29,abs=.005)
    assert curve.iloc[0]["preferred"]=="TWO STOPS"
    assert curve.iloc[-1]["preferred"]=="ONE STOP"

def test_invalid_stint_lengths(model):
    with pytest.raises(ValueError):
        validate_strategy([Stint("HARD",20),Stint("MEDIUM",30)])
    with pytest.raises(ValueError):
        simulate_race(model,[("HARD",28),("HARD",25)],22)
    with pytest.raises(ValueError):
        simulate_race(model,[("HARD",28),("MEDIUM",25)],-2)

def test_processed_data_and_grouped_holdout():
    df=pd.read_pickle(ROOT/"data/processed/monza_2024_regression.pk1")
    assert df.shape[0]==927
    assert df["driver_number"].nunique()==20
    assert df["compound"].value_counts().to_dict()=={
        "HARD":685,"MEDIUM":241,"SOFT":1
    }
    groups=(
        df["driver_number"].astype(str)+"_"+
        df["stint_number"].astype(str)
    )
    train_idx,test_idx=next(GroupShuffleSplit(
        n_splits=1,test_size=.20,random_state=42
    ).split(df,groups=groups))
    assert (len(train_idx),len(test_idx))==(744,183)
    assert set(groups.iloc[train_idx]).isdisjoint(set(groups.iloc[test_idx]))

def test_count_by_generator():
    assert len(list(generate_strategies()))==4768
