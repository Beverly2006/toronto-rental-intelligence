from src.pipeline.rent_dataset import CITY_ZONES, build_zone_rents


def test_city_zone_list_has_17_zones_all_present_in_data():
    df = build_zone_rents()
    assert len(CITY_ZONES) == 17
    assert set(df.loc[df["is_city_of_toronto"], "zone"]) == set(CITY_ZONES)


def test_metro_total_rows_are_excluded():
    df = build_zone_rents()
    assert not df["is_cma_total"].any()
    assert len(df) == 31 * 11 * 5


def test_caledon_is_flagged_never_published_and_outside_city():
    df = build_zone_rents()
    caledon = df[df["zone"] == "Caledon"]
    assert caledon["zone_never_published"].all()
    assert not caledon["is_city_of_toronto"].any()
    assert not df.loc[df["zone"] != "Caledon", "zone_never_published"].any()


def test_city_zones_are_nearly_complete():
    df = build_zone_rents()
    city = df[df["is_city_of_toronto"]]
    assert city["is_suppressed"].mean() < 0.02