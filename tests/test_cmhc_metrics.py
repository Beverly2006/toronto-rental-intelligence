import pandas as pd
import pytest

from src.pipeline.cmhc_metrics import load_vacancy_table, parse_cmhc_zone_metric

VACANCY_SAMPLE = '''Toronto — Vacancy Rates by Bedroom Type by Zone
October 2025 Apartment
,Studio,,1 Bedroom,,2 Bedroom,,3 Bedroom +,,Total,,
Toronto (Central),3.6,b ,2.4,a ,2.9,b ,4.0,d ,2.8,a ,
Toronto (East),**,,3.7,c ,1.3,a ,**,,2.6,b ,
Pickering/Ajax/Uxbridge,**,,0.0,d ,2.3,c ,1.1,a ,1.8,c ,
Toronto,4.2,a ,3.6,a ,2.5,a ,1.9,b ,3.0,a ,

Notes
Source,CMHC Rental Market Survey
'''


def parse(text):
    return parse_cmhc_zone_metric(text, "vacancy_rate", "Vacancy Rates")


def get(df, zone, bedroom_type):
    return df[(df["zone"] == zone) & (df["bedroom_type"] == bedroom_type)].iloc[0]


def test_parses_values_and_grades():
    df = parse(VACANCY_SAMPLE)
    row = get(df, "Toronto (Central)", "1_bed")
    assert row["value"] == 2.4
    assert row["reliability"] == "a"
    assert len(df) == 20
    assert set(df["metric"]) == {"vacancy_rate"}


def test_published_zero_is_a_value_not_a_gap():
    df = parse(VACANCY_SAMPLE)
    row = get(df, "Pickering/Ajax/Uxbridge", "1_bed")
    assert row["value"] == 0.0
    assert not row["is_suppressed"]
    assert row["reliability"] == "d"


def test_suppressed_value_becomes_missing():
    df = parse(VACANCY_SAMPLE)
    row = get(df, "Toronto (East)", "studio")
    assert pd.isna(row["value"])
    assert pd.isna(row["reliability"])
    assert row["is_suppressed"]


def test_wrong_table_type_is_rejected():
    wrong = VACANCY_SAMPLE.replace("Vacancy Rates", "Average Rent")
    with pytest.raises(ValueError):
        parse(wrong)


def test_real_vacancy_file_sanity():
    df = load_vacancy_table()
    assert len(df) == 160
    assert not df.duplicated(["zone", "bedroom_type"]).any()
    assert df["is_cma_total"].sum() == 5
    assert df["value"].dropna().between(0, 30).all()
    assert (df["is_suppressed"] == df["value"].isna()).all()
    assert (df["survey_month"] == "2025-10").all()