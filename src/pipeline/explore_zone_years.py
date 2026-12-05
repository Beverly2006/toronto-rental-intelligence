from pathlib import Path

from src.pipeline.cmhc import load_cmhc_rent_table

files = sorted(Path("data/raw").glob("cmhc_avg_rent_zone_bedroom_*-10_apartment.csv"))
tables = [load_cmhc_rent_table(f) for f in files]
base = set(tables[-1]["zone"])  

for df in tables:
    zones = set(df["zone"])
    print(
        df["survey_month"].iloc[0],
        df["structure_type"].iloc[0],
        "| zones:", len(zones),
        "| suppressed cells:", int(df["is_suppressed"].sum()),
    )
    print("   only in this year:", sorted(zones - base))
    print("   missing vs latest:", sorted(base - zones))

row_file = Path("data/raw/cmhc_avg_rent_zone_bedroom_2025-10_row.csv")
if row_file.exists():
    row = load_cmhc_rent_table(row_file)
    print("Row 2025 | suppressed cells:", int(row["is_suppressed"].sum()), "of", len(row))