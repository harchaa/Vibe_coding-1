from phases.p2_storage.etl import (
    extract_city,
    parse_cost_for_two,
    parse_rating,
    run_etl,
)


def test_parse_rating_fraction() -> None:
    assert parse_rating("4.1/5") == 4.1


def test_parse_rating_invalid() -> None:
    assert parse_rating("-") is None
    assert parse_rating("NEW") is None


def test_parse_cost_range() -> None:
    assert parse_cost_for_two("300-400") == 350


def test_extract_city_bangalore() -> None:
    assert extract_city("21st Main, Banashankari, Bangalore") == "Bangalore"


def test_run_etl_dedupes() -> None:
    raw = [
        {
            "name": "Cafe A",
            "location": "Koramangala",
            "cuisines": "Italian, Chinese",
            "rate": "4.5/5",
            "address": "123, Koramangala, Bangalore",
            "approx_cost(for two people)": "600",
        },
        {
            "name": "Cafe A",
            "location": "Koramangala",
            "cuisines": "Italian",
            "rate": "4.5/5",
            "address": "123, Koramangala, Bangalore",
            "approx_cost(for two people)": "600",
        },
    ]
    records, report = run_etl(raw)
    assert len(records) == 1
    assert report.duplicate_rows_removed == 1
    assert records[0].budget_tier == "medium"


def test_run_etl_drops_invalid_rating() -> None:
    raw = [
        {
            "name": "Bad Rate",
            "location": "Indiranagar",
            "cuisines": "Cafe",
            "rate": "-",
            "address": "Indiranagar, Bangalore",
            "approx_cost(for two people)": "500",
        }
    ]
    records, report = run_etl(raw)
    assert len(records) == 0
    assert report.drop_reasons.get("invalid_rating") == 1
