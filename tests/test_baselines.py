import pandas as pd

from src.model.baselines import last_year_baseline, score
from src.model.data import split_by_time


def test_score_perfect_and_off_by_constant():
    perfect = score([100.0, 200.0, 300.0], [100.0, 200.0, 300.0])
    assert perfect["MAE"] == 0 and perfect["R2"] == 1.0
    off = score([100.0, 200.0, 300.0], [110.0, 210.0, 310.0])
    assert off["MAE"] == 10.0 and off["RMSE"] == 10.0


def test_split_by_time_never_mixes_years():
    df = pd.DataFrame({"year": list(range(2015, 2026)) * 2, "avg_rent": 1.0})
    train, test = split_by_time(df)
    assert train["year"].max() < test["year"].min()
    assert len(train) + len(test) == len(df)


def test_last_year_baseline_uses_previous_year_rent():
    rows = pd.DataFrame(
        {
            "zone": ["Z", "Z"],
            "bedroom_type": ["1_bed", "1_bed"],
            "year": [2022, 2023],
            "avg_rent": [1500.0, 1600.0],
        }
    )
    out = last_year_baseline(rows, [2023])
    assert out["pred"].iloc[0] == 1500.0