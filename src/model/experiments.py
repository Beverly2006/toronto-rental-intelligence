"""Does a recent zone premium beat the all-years average? Chosen on validation only."""
from src.model.baselines import metro_trend_baseline, score
from src.model.data import load_city_rents, split_by_time


def label(n):
    return "all years" if n is None else f"last {n} year(s)"


def pct_error(p):
    return round((p["pred"] - p["avg_rent"]).abs().div(p["avg_rent"]).mean() * 100, 1)


rows = load_city_rents()
train, test = split_by_time(rows)

# Choose the setting on a validation split INSIDE the training years.
inner_train = train[train["year"] <= 2019]
validation = train[train["year"] >= 2020]

print("Validation (premium from 2015-2019, scored on 2020-2022):")
val_mae = {}
for n in [None, 3, 2, 1]:
    p = metro_trend_baseline(inner_train, validation, recent_years=n).dropna(subset=["pred"])
    val_mae[n] = score(p["avg_rent"], p["pred"])["MAE"]
    print(f"  {label(n):14} MAE {val_mae[n]:7.1f}   avg % error {pct_error(p)}")

best = min(val_mae, key=val_mae.get)
print(f"\nChosen on validation: {label(best)}")

print("\nTest (2023-2025), scored once:")
for n in sorted({None, best}, key=str):
    p = metro_trend_baseline(train, test, recent_years=n).dropna(subset=["pred"])
    ab = p[p["reliability"].isin(["a", "b"])]
    print(f"  {label(n):14} all rows   ", score(p["avg_rent"], p["pred"]), f"avg % error {pct_error(p)}")
    print(f"  {'':14} grade a/b  ", score(ab["avg_rent"], ab["pred"]), f"avg % error {pct_error(ab)}")