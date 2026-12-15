"""Load the modelling data from Postgres and split it by time."""
import pandas as pd

from src.pipeline.db import get_engine

UNIT_TYPES = ["studio", "1_bed", "2_bed", "3_bed_plus"]  # 'total' is not a unit type
TRAIN_YEARS = range(2015, 2023)  # 2015 to 2022
TEST_YEARS = range(2023, 2026)  # 2023 to 2025


def load_city_rents(engine=None) -> pd.DataFrame:
    """City of Toronto zone rents that were actually published."""
    engine = engine or get_engine()
    query = """
        SELECT zone, bedroom_type, year,
               CAST(avg_rent AS DOUBLE PRECISION) AS avg_rent, reliability
        FROM zone_rents
        WHERE is_city_of_toronto AND NOT is_suppressed AND bedroom_type <> 'total'
    """
    return pd.read_sql(query, engine)


def split_by_time(df: pd.DataFrame):
    """Train on the early years, test on the later ones. Never mix them."""
    train = df[df["year"].isin(TRAIN_YEARS)].copy()
    test = df[df["year"].isin(TEST_YEARS)].copy()
    return train, test