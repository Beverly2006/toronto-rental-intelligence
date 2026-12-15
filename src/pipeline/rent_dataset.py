"""Build the modelling dataset from the CMHC zone exports."""
from pathlib import Path

import pandas as pd

from src.pipeline.cmhc import load_all_zone_years

# The 17 CMHC survey zones that lie inside the City of Toronto.
CITY_ZONES = frozenset(
    {
        "Toronto (Central)", "Toronto (East)", "Toronto (North)", "Toronto (West)",
        "Etobicoke (South)", "Etobicoke (Central)", "Etobicoke (North)",
        "York", "East York",
        "Scarborough (Central)", "Scarborough (North)", "Scarborough (East)",
        "North York (Southeast)", "North York (Northeast)",
        "North York (Southwest)", "North York (N.Central)", "North York (Northwest)",
    }
)

PROCESSED_FILE = Path("data/processed") / "zone_rents.csv"


def build_zone_rents() -> pd.DataFrame:
    """One row per zone, bedroom type and year, with scope flags."""
    df = load_all_zone_years()
    df = df[~df["is_cma_total"]].copy()  # drop the whole-metro rows

    missing = CITY_ZONES - set(df["zone"])
    if missing:
        raise ValueError(f"City zones not found in the data: {sorted(missing)}")

    df["year"] = df["survey_month"].str[:4].astype(int)
    df["is_city_of_toronto"] = df["zone"].isin(CITY_ZONES)
    # True for a zone whose rent was never published in any year (e.g. Caledon)
    df["zone_never_published"] = df.groupby("zone")["avg_rent"].transform(
        lambda rents: rents.isna().all()
    )
    return df.sort_values(["year", "zone", "bedroom_type"]).reset_index(drop=True)


def save_zone_rents(path: Path = PROCESSED_FILE) -> pd.DataFrame:
    """Build the dataset and write it to data/processed."""
    df = build_zone_rents()
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return df