"""Data quality checks that run against the zone_rents table in Postgres."""
from dataclasses import dataclass

from sqlalchemy import text

from src.pipeline.db import get_engine

# Each check is a query that returns the rows that BREAK the rule.
# No rows back means the check passed.
CHECKS = [
    (
        "every_year_has_every_zone_and_bedroom_type",
        "error",
        """
        SELECT year, COUNT(*) AS n FROM zone_rents GROUP BY year
        HAVING COUNT(*) <> (
            SELECT COUNT(DISTINCT zone) * COUNT(DISTINCT bedroom_type) FROM zone_rents
        )
        """,
    ),
    (
        "same_zones_in_every_year",
        "error",
        """
        SELECT year, COUNT(DISTINCT zone) AS zones FROM zone_rents GROUP BY year
        HAVING COUNT(DISTINCT zone) <> (SELECT COUNT(DISTINCT zone) FROM zone_rents)
        """,
    ),
    (
        "rents_in_plausible_range",
        "error",
        """
        SELECT zone, bedroom_type, year, avg_rent FROM zone_rents
        WHERE avg_rent IS NOT NULL AND (avg_rent < 300 OR avg_rent > 6000)
        """,
    ),
    (
        "city_one_and_two_bed_rents_complete",
        "error",
        """
        SELECT zone, bedroom_type, year FROM zone_rents
        WHERE is_city_of_toronto AND bedroom_type IN ('1_bed', '2_bed') AND is_suppressed
        """,
    ),
    (
        "city_suppression_under_2_percent",
        "error",
        """
        SELECT ROUND(100.0 * AVG(is_suppressed::int), 2) AS pct_suppressed
        FROM zone_rents WHERE is_city_of_toronto
        HAVING AVG(is_suppressed::int) >= 0.02
        """,
    ),
    (
        "year_over_year_change_over_20_percent",
        "warning",
        """
        SELECT a.zone, a.bedroom_type, a.year, b.avg_rent AS prev_rent, a.avg_rent,
              ROUND(100 * (a.avg_rent - b.avg_rent) / b.avg_rent, 1) AS pct_change,
               b.reliability AS prev_grade, a.reliability AS grade
        FROM zone_rents a
        JOIN zone_rents b
          ON a.zone = b.zone AND a.bedroom_type = b.bedroom_type AND a.year = b.year + 1
        WHERE a.avg_rent IS NOT NULL AND b.avg_rent IS NOT NULL
          AND ABS(a.avg_rent - b.avg_rent) / b.avg_rent > 0.20
        ORDER BY ABS(a.avg_rent - b.avg_rent) / b.avg_rent DESC
        """,
    ),
]


@dataclass
class CheckResult:
    name: str
    severity: str  # "error" stops the pipeline; "warning" is for human review
    failures: list  # the rows that broke the rule; empty means the check passed

    @property
    def passed(self) -> bool:
        return not self.failures


def run_checks(conn) -> list[CheckResult]:
    """Run every check on an open database connection."""
    results = []
    for name, severity, sql in CHECKS:
        rows = [tuple(row) for row in conn.execute(text(sql)).all()]
        results.append(CheckResult(name, severity, rows))
    return results


if __name__ == "__main__":
    with get_engine().connect() as connection:
        results = run_checks(connection)

    for r in results:
        label = "PASS" if r.passed else ("FAIL" if r.severity == "error" else "WARN")
        print(f"{label}  {r.name}  ({len(r.failures)} rows)")
        for row in r.failures[:30]:
            print("        ", row)

    if any(r.severity == "error" and not r.passed for r in results):
        raise SystemExit(1)  # a non-zero exit code tells automation the data is bad
    