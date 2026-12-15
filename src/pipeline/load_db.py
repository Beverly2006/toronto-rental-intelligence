"""Load the zone rent dataset into Postgres."""
from sqlalchemy import text

from src.pipeline.db import get_engine
from src.pipeline.rent_dataset import build_zone_rents

TABLE_COLUMNS = [
    "cma", "zone", "bedroom_type", "year", "survey_month", "structure_type",
    "avg_rent", "reliability", "is_suppressed",
    "is_city_of_toronto", "zone_never_published",
]

CREATE_ZONE_RENTS = """
CREATE TABLE zone_rents (
    cma                  TEXT NOT NULL,
    zone                 TEXT NOT NULL,
    bedroom_type         TEXT NOT NULL
        CHECK (bedroom_type IN ('studio', '1_bed', '2_bed', '3_bed_plus', 'total')),
    year                 INTEGER NOT NULL CHECK (year BETWEEN 1990 AND 2100),
    survey_month         TEXT NOT NULL,
    structure_type       TEXT NOT NULL,
    avg_rent             NUMERIC(8, 2) CHECK (avg_rent > 0),
    reliability          CHAR(1) CHECK (reliability IN ('a', 'b', 'c', 'd')),
    is_suppressed        BOOLEAN NOT NULL,
    is_city_of_toronto   BOOLEAN NOT NULL,
    zone_never_published BOOLEAN NOT NULL,
    PRIMARY KEY (year, zone, bedroom_type),
    CHECK (
        (is_suppressed AND avg_rent IS NULL AND reliability IS NULL)
        OR (NOT is_suppressed AND avg_rent IS NOT NULL AND reliability IS NOT NULL)
    )
)
"""


def load_zone_rents(engine=None) -> int:
    """Rebuild the zone_rents table from the raw files. Returns the row count."""
    engine = engine or get_engine()
    df = build_zone_rents()[TABLE_COLUMNS]
    with engine.begin() as conn:  # one transaction: all of it succeeds, or none of it
        conn.execute(text("DROP TABLE IF EXISTS zone_rents"))
        conn.execute(text(CREATE_ZONE_RENTS))
        df.to_sql("zone_rents", conn, if_exists="append", index=False, chunksize=500)
        return conn.execute(text("SELECT COUNT(*) FROM zone_rents")).scalar()


if __name__ == "__main__":
    print("Rows loaded:", load_zone_rents())