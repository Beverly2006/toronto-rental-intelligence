"""Where does the best baseline go wrong?"""
from src.model.baselines import metro_trend_baseline
from src.model.data import load_city_rents, split_by_time

rows = load_city_rents()
train, test = split_by_time(rows)
preds = metro_trend_baseline(train, test).dropna(subset=["pred"])
preds["error"] = preds["pred"] - preds["avg_rent"]
preds["abs_error"] = preds["error"].abs()

print("Mean signed error by year (positive = baseline too high):")
print(preds.groupby("year")["error"].mean().round(1).to_string())

print("\nMean absolute error by zone:")
by_zone = preds.groupby("zone")["abs_error"].mean().round(1)
print(by_zone.sort_values(ascending=False).to_string())

print("\nTen largest misses:")
cols = ["zone", "bedroom_type", "year", "avg_rent", "pred", "error", "reliability"]
print(preds.sort_values("abs_error", ascending=False)[cols].head(10).round(0).to_string(index=False))