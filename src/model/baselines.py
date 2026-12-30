"""Simple baselines the real model has to beat."""
import pandas as pd
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

from src.model.data import load_city_rents, split_by_time
from src.pipeline.cmhc import load_cmhc_metro_history

KEYS = ["zone", "bedroom_type"]


def score(y_true, y_pred) -> dict:
    return {
        "n": len(y_true),
        "MAE": round(mean_absolute_error(y_true, y_pred), 1),
        "RMSE": round(root_mean_squared_error(y_true, y_pred), 1),
        "R2": round(r2_score(y_true, y_pred), 3),
    }


def zone_mean_baseline(train: pd.DataFrame, test: pd.DataFrame) -> pd.DataFrame:
    means = train.groupby(KEYS)["avg_rent"].mean().rename("pred")
    return test.join(means, on=KEYS)


def last_year_baseline(rows: pd.DataFrame, test_years) -> pd.DataFrame:
    prev = rows[KEYS + ["year", "avg_rent"]].copy()
    prev["year"] += 1  # last year's rent becomes this year's prediction
    prev = prev.rename(columns={"avg_rent": "pred"})
    test = rows[rows["year"].isin(test_years)]
    return test.merge(prev, on=KEYS + ["year"], how="left")


def metro_trend_baseline(
    train: pd.DataFrame, test: pd.DataFrame, recent_years: int | None = None
) -> pd.DataFrame:
    # Caveat: the metro series covers Row / Apartment, the zone files Apartment only.
    metro = load_cmhc_metro_history()
    metro["year"] = metro["survey_month"].str[:4].astype(int)
    metro = metro[["bedroom_type", "year", "avg_rent"]]
    metro = metro.rename(columns={"avg_rent": "metro_rent"})

    train = train.merge(metro, on=["bedroom_type", "year"])
    if recent_years:
        train = train[train["year"] > train["year"].max() - recent_years]
    ratio = (
        (train["avg_rent"] / train["metro_rent"])
        .groupby([train["zone"], train["bedroom_type"]])
        .mean()
        .rename("ratio")
    )
    test = test.merge(metro, on=["bedroom_type", "year"]).join(ratio, on=KEYS)
    test["pred"] = test["ratio"] * test["metro_rent"]
    return test


if __name__ == "__main__":
    rows = load_city_rents()
    train, test = split_by_time(rows)
    print(f"train rows: {len(train)}, test rows: {len(test)}")

    results = {
        "zone average (train years)": zone_mean_baseline(train, test),
        "last year's rent": last_year_baseline(rows, sorted(test["year"].unique())),
        "zone premium x metro trend": metro_trend_baseline(train, test),
    }
    for name, preds in results.items():
        preds = preds.dropna(subset=["pred"])
        print(f"\n{name}")
        print("  overall    ", score(preds["avg_rent"], preds["pred"]))
        for unit, group in preds.groupby("bedroom_type"):
            print(f"  {unit:11}", score(group["avg_rent"], group["pred"]))