"""Parse CMHC zone tables for metrics other than rent (starting with vacancy rate)."""
import csv
import io
import re
from pathlib import Path

import pandas as pd

from src.pipeline.cmhc import BEDROOM_TYPES, SUPPRESSED, VALID_GRADES

VACANCY_2025 = Path("data/raw") / "cmhc_vacancy_zone_bedroom_2025-10_apartment.csv"


def read_cmhc_text(path: Path) -> str:
    """Read a CMHC portal export, which may be UTF-8 or Windows-1252."""
    raw_bytes = Path(path).read_bytes()
    try:
        return raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw_bytes.decode("cp1252")


def parse_cmhc_zone_metric(text: str, metric: str, title_contains: str) -> pd.DataFrame:
    """One row per zone and bedroom type for a graded CMHC zone table."""
    rows = list(csv.reader(io.StringIO(text)))

    title = rows[0][0]
    if title_contains.lower() not in title.lower():
        raise ValueError(f"Expected a '{title_contains}' table, got: {title!r}")
    cma = title.split("—")[0].strip()

    match = re.match(r"^(\w+) (\d{4}) (.+)$", rows[1][0].strip())
    if match is None:
        raise ValueError(f"Unexpected period line: {rows[1][0]!r}")
    month_name, year, structure_type = match.groups()
    survey_month = pd.to_datetime(f"{month_name} {year}").strftime("%Y-%m")

    labels = [cell.strip() for cell in rows[2][1::2] if cell.strip()]
    unknown = [label for label in labels if label not in BEDROOM_TYPES]
    if unknown:
        raise ValueError(f"Unknown bedroom labels: {unknown}")

    records = []
    for row in rows[3:]:
        if not row or not row[0].strip():
            break  # blank line: the footnotes follow
        zone = row[0].strip()
        if len(row) < 1 + 2 * len(labels):
            raise ValueError(f"Short row for {zone!r}: {row!r}")
        for i, label in enumerate(labels):
            raw_value = row[1 + 2 * i].strip()
            grade = row[2 + 2 * i].strip()
            suppressed = raw_value == SUPPRESSED

            if suppressed:
                value, reliability = float("nan"), None
            else:
                if grade not in VALID_GRADES:
                    raise ValueError(f"Bad grade {grade!r} for {zone} / {label}")
                value, reliability = float(raw_value.replace(",", "")), grade

            records.append(
                {
                    "metric": metric,
                    "cma": cma,
                    "zone": zone,
                    "bedroom_type": BEDROOM_TYPES[label],
                    "value": value,
                    "reliability": reliability,
                    "is_suppressed": suppressed,
                    "is_cma_total": zone == cma,
                    "survey_month": survey_month,
                    "structure_type": structure_type,
                }
            )
    return pd.DataFrame(records)


def load_vacancy_table(path: Path = VACANCY_2025) -> pd.DataFrame:
    """Read one vacancy-rate export (percent) and return the tidy table."""
    return parse_cmhc_zone_metric(read_cmhc_text(path), "vacancy_rate", "Vacancy Rates")

def load_all_vacancy_years(
    directory: Path = Path("data/raw"),
    pattern: str = "cmhc_vacancy_zone_bedroom_*-10_apartment.csv",
) -> pd.DataFrame:
    """Load every yearly vacancy export and combine them, with consistency checks."""
    files = sorted(Path(directory).glob(pattern))
    if not files:
        raise FileNotFoundError(f"No files match {pattern} in {directory}")

    tables = []
    for f in files:
        df = load_vacancy_table(f)
        file_year = re.search(r"_(\d{4})-10_", f.name).group(1)
        if not (df["survey_month"] == f"{file_year}-10").all():
            raise ValueError(f"{f.name}: file name year does not match contents")
        tables.append(df)

    combined = pd.concat(tables, ignore_index=True)

    zone_lists = combined.groupby("survey_month")["zone"].agg(frozenset)
    if zone_lists.nunique() != 1:
        raise ValueError("Zone list differs between survey months")
    if combined.duplicated(["survey_month", "zone", "bedroom_type"]).any():
        raise ValueError("Duplicate zone / bedroom / month rows")
    return combined