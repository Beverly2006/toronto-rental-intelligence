import pandas as pd
import pytest

from src.model.baselines import last_year_baseline, metro_trend_baseline, score
from src.model.data import split_by_time
from src.pipeline.cmhc import load_cmhc_metro_history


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

def test_recent_years_uses_only_the_latest_training_years():
    metro = load_cmhc_metro_history()
    metro["year"] = metro["survey_month"].str[:4].astype(int)
    m = metro[metro["bedroom_type"] == "1_bed"].set_index("year")["avg_rent"]
    years = list(range(2015, 2023))
    # The zone costs 20% above the metro until 2020, then exactly the metro level.
    train = pd.DataFrame(
        {
            "zone": "Z",
            "bedroom_type": "1_bed",
            "year": years,
            "avg_rent": [m[y] * (1.2 if y < 2021 else 1.0) for y in years],
        }
    )
    test = pd.DataFrame(
        {"zone": ["Z"], "bedroom_type": ["1_bed"], "year": [2023], "avg_rent": [m[2023]]}
    )
    all_years = metro_trend_baseline(train, test)["pred"].iloc[0]
    recent = metro_trend_baseline(train, test, recent_years=2)["pred"].iloc[0]
    assert recent == pytest.approx(m[2023])
    assert all_years > recent