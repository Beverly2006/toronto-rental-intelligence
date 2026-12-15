from src.pipeline.cmhc import (
    load_all_zone_years,
    load_cmhc_metro_history,
    load_cmhc_rent_table,
    parse_cmhc_metro_history,
    parse_cmhc_rent_table,
)
import pandas as pd
import pytest

from src.pipeline.cmhc import load_cmhc_rent_table, parse_cmhc_rent_table

SAMPLE = '''Toronto — Average Rent by Bedroom Type by Zone
October 2025 Row / Apartment
,Studio,,1 Bedroom,,2 Bedroom,,3 Bedroom +,,Total,,
Toronto (Central),"1,606",a ,"2,042",a ,"2,776",b ,"3,580",d ,"2,163",a ,
Etobicoke (South),"1,502",a ,"1,493",a ,"1,762",a ,**,,"1,630",a ,
Toronto,"1,491",a ,"1,761",a ,"2,045",a ,"2,294",a ,"1,917",a ,

Notes
"The following letter codes are used to indicate the reliability of the estimates"
Source,CMHC Rental Market Survey
'''


def get(df, zone, bedroom_type):
    return df[(df["zone"] == zone) & (df["bedroom_type"] == bedroom_type)].iloc[0]


def test_parses_rent_and_reliability():
    df = parse_cmhc_rent_table(SAMPLE)
    row = get(df, "Toronto (Central)", "2_bed")
    assert row["avg_rent"] == 2776
    assert row["reliability"] == "b"


def test_suppressed_value_becomes_missing():
    df = parse_cmhc_rent_table(SAMPLE)
    row = get(df, "Etobicoke (South)", "3_bed_plus")
    assert pd.isna(row["avg_rent"])
    assert pd.isna(row["reliability"])
    assert row["is_suppressed"]


def test_stops_before_footnotes():
    df = parse_cmhc_rent_table(SAMPLE)
    assert set(df["zone"]) == {"Toronto (Central)", "Etobicoke (South)", "Toronto"}


def test_metadata_and_cma_total_flag():
    df = parse_cmhc_rent_table(SAMPLE)
    assert (df["survey_month"] == "2025-10").all()
    assert (df["structure_type"] == "Row / Apartment").all()
    assert set(df.loc[df["is_cma_total"], "zone"]) == {"Toronto"}


def test_unknown_bedroom_label_fails_loudly():
    bad = SAMPLE.replace(",Studio,", ",Penthouse,")
    with pytest.raises(ValueError):
        parse_cmhc_rent_table(bad)


def test_real_file_passes_sanity_checks():
    df = load_cmhc_rent_table()
    assert len(df) % 5 == 0
    assert not df.duplicated(["zone", "bedroom_type"]).any()
    assert df["is_cma_total"].sum() == 5
    assert df["avg_rent"].dropna().between(500, 6000).all()
    assert (df["is_suppressed"] == df["avg_rent"].isna()).all()
    assert set(df["reliability"].dropna()) <= {"a", "b", "c", "d"}

def test_loader_handles_windows_1252_encoding(tmp_path):
    path = tmp_path / "export.csv"
    path.write_bytes(SAMPLE.encode("cp1252"))

    df = load_cmhc_rent_table(path)

    assert df["cma"].iloc[0] == "Toronto"
    assert len(df) == 15

SAMPLE_HISTORY = '''Toronto — Historical Average Rents by Bedroom Type  
1990 to 2025 Row / Apartment October
,Studio,,1 Bedroom,,2 Bedroom,,3 Bedroom +,,Total,,
1990 October,454,a ,559,a ,689,a ,842,a ,634,a ,
2020 October,"1,204",a ,"1,421",a ,**,,"1,854",a ,"1,536",a ,

Notes
Source,CMHC Rental Market Survey
'''


def test_history_parses_rents_with_and_without_commas():
    df = parse_cmhc_metro_history(SAMPLE_HISTORY)
    row = df[(df["survey_month"] == "1990-10") & (df["bedroom_type"] == "studio")]
    assert row["avg_rent"].iloc[0] == 454
    row = df[(df["survey_month"] == "2020-10") & (df["bedroom_type"] == "studio")]
    assert row["avg_rent"].iloc[0] == 1204


def test_history_suppressed_value_and_row_count():
    df = parse_cmhc_metro_history(SAMPLE_HISTORY)
    assert len(df) == 10
    assert df["is_suppressed"].sum() == 1
    assert df["avg_rent"].isna().sum() == 1


def test_history_real_file_sanity():
    df = load_cmhc_metro_history()
    assert len(df) == 180
    assert not df.duplicated(["survey_month", "bedroom_type"]).any()
    assert df["avg_rent"].between(300, 3000).all()


def test_2025_history_matches_zone_table_metro_total():
    zones = load_cmhc_rent_table()
    totals = zones[zones["is_cma_total"]].set_index("bedroom_type")["avg_rent"]
    history = load_cmhc_metro_history()
    latest = history[history["survey_month"] == "2025-10"]
    latest = latest.set_index("bedroom_type")["avg_rent"]
    pd.testing.assert_series_equal(
        totals.sort_index(), latest.sort_index(), check_names=False
    )

def test_all_zone_years_combined_and_consistent():
    df = load_all_zone_years()
    assert df["survey_month"].nunique() >= 4
    assert not df.duplicated(["survey_month", "zone", "bedroom_type"]).any()
    assert (df["structure_type"] == "Apartment").all()
    assert df.groupby("survey_month")["zone"].nunique().nunique() == 1


def test_mismatched_file_name_and_month_is_rejected(tmp_path):
    # SAMPLE says October 2025, but the file name claims 2019
    path = tmp_path / "cmhc_avg_rent_zone_bedroom_2019-10_apartment.csv"
    path.write_bytes(SAMPLE.encode("cp1252"))
    with pytest.raises(ValueError):
        load_all_zone_years(tmp_path)