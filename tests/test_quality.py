import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from src.pipeline.db import get_engine
from src.pipeline.load_db import load_zone_rents
from src.pipeline.quality import run_checks

INSERT_TEST_ROW = text(
    """
    INSERT INTO zone_rents (cma, zone, bedroom_type, year, survey_month, structure_type,
                            avg_rent, reliability, is_suppressed,
                            is_city_of_toronto, zone_never_published)
    VALUES ('Toronto', 'TEST ZONE', 'studio', 2025, '2025-10', 'Apartment',
            :rent, :grade, :suppressed, false, false)
    """
)


@pytest.fixture(scope="module")
def engine():
    try:
        eng = get_engine()
        with eng.connect():
            pass
    except Exception:
        pytest.skip("Postgres is not available")
    load_zone_rents(eng)  # start from a freshly loaded table
    return eng


def test_all_error_level_checks_pass_on_loaded_data(engine):
    with engine.connect() as conn:
        results = run_checks(conn)
    broken = [r.name for r in results if r.severity == "error" and not r.passed]
    assert broken == []


def test_checks_catch_an_implausible_rent(engine):
    with engine.connect() as conn:
        trans = conn.begin()
        conn.execute(INSERT_TEST_ROW, {"rent": 50, "grade": "a", "suppressed": False})
        results = {r.name: r for r in run_checks(conn)}
        trans.rollback()  # leave the real data untouched
    assert not results["rents_in_plausible_range"].passed


def test_database_rejects_half_suppressed_row(engine):
    with engine.connect() as conn:
        trans = conn.begin()
        with pytest.raises(IntegrityError):
            # marked suppressed, yet it carries a rent: the table's rules forbid it
            conn.execute(INSERT_TEST_ROW, {"rent": 1500, "grade": None, "suppressed": True})
        trans.rollback()