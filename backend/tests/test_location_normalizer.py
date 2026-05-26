"""Tests for LocationNormalizer — fuzzy location matching (Phase 7)."""

import pytest
from phases.p3_filtering.location_normalizer import LocationNormalizer

KNOWN = ["Bangalore", "Mumbai", "Delhi", "Chennai", "Kolkata", "Hyderabad"]


@pytest.fixture
def normalizer() -> LocationNormalizer:
    return LocationNormalizer(KNOWN)


# ---------------------------------------------------------------------------
# Exact matches (case-insensitive)
# ---------------------------------------------------------------------------


def test_exact_match_canonical(normalizer) -> None:
    assert normalizer.normalize("Bangalore") == "Bangalore"


def test_exact_match_lowercase(normalizer) -> None:
    assert normalizer.normalize("bangalore") == "Bangalore"


def test_exact_match_uppercase(normalizer) -> None:
    assert normalizer.normalize("BANGALORE") == "Bangalore"


def test_exact_match_mixed_case(normalizer) -> None:
    assert normalizer.normalize("bAnGaLoRe") == "Bangalore"


def test_exact_match_with_leading_trailing_whitespace(normalizer) -> None:
    assert normalizer.normalize("  Bangalore  ") == "Bangalore"


def test_exact_match_delhi(normalizer) -> None:
    assert normalizer.normalize("Delhi") == "Delhi"


def test_exact_match_mumbai(normalizer) -> None:
    assert normalizer.normalize("mumbai") == "Mumbai"


# ---------------------------------------------------------------------------
# Alias map
# ---------------------------------------------------------------------------


def test_alias_bengaluru(normalizer) -> None:
    assert normalizer.normalize("Bengaluru") == "Bangalore"


def test_alias_bengaluru_lowercase(normalizer) -> None:
    assert normalizer.normalize("bengaluru") == "Bangalore"


def test_alias_blr(normalizer) -> None:
    assert normalizer.normalize("blr") == "Bangalore"


def test_alias_blr_uppercase(normalizer) -> None:
    assert normalizer.normalize("BLR") == "Bangalore"


def test_alias_bombay(normalizer) -> None:
    assert normalizer.normalize("bombay") == "Mumbai"


def test_alias_madras(normalizer) -> None:
    assert normalizer.normalize("madras") == "Chennai"


def test_alias_calcutta(normalizer) -> None:
    assert normalizer.normalize("calcutta") == "Kolkata"


def test_alias_new_delhi(normalizer) -> None:
    assert normalizer.normalize("new delhi") == "Delhi"


def test_alias_ncr(normalizer) -> None:
    assert normalizer.normalize("ncr") == "Delhi"


# ---------------------------------------------------------------------------
# Fuzzy matching
# ---------------------------------------------------------------------------


def test_fuzzy_one_char_typo(normalizer) -> None:
    # "Bangalroe" is a transposition of "Bangalore"
    result = normalizer.normalize("Bangalroe")
    assert result == "Bangalore"


def test_fuzzy_missing_letter(normalizer) -> None:
    result = normalizer.normalize("Bangalor")
    assert result == "Bangalore"


def test_fuzzy_extra_letter(normalizer) -> None:
    result = normalizer.normalize("Bangaalore")
    assert result == "Bangalore"


def test_fuzzy_hyderabad_typo(normalizer) -> None:
    result = normalizer.normalize("Hyderabaad")
    assert result == "Hyderabad"


# ---------------------------------------------------------------------------
# No match → None
# ---------------------------------------------------------------------------


def test_unknown_location_returns_none(normalizer) -> None:
    assert normalizer.normalize("Tokyo") is None


def test_completely_random_string_returns_none(normalizer) -> None:
    assert normalizer.normalize("xyz123") is None


def test_empty_string_returns_none(normalizer) -> None:
    assert normalizer.normalize("") is None


def test_whitespace_only_returns_none(normalizer) -> None:
    assert normalizer.normalize("   ") is None


# ---------------------------------------------------------------------------
# Suggestions
# ---------------------------------------------------------------------------


def test_suggestions_returns_close_matches(normalizer) -> None:
    suggestions = normalizer.suggestions("Bangal")
    assert "Bangalore" in suggestions


def test_suggestions_empty_for_unknown(normalizer) -> None:
    suggestions = normalizer.suggestions("Narnia")
    assert suggestions == []


def test_suggestions_limits_count(normalizer) -> None:
    suggestions = normalizer.suggestions("a", n=2)
    assert len(suggestions) <= 2


# ---------------------------------------------------------------------------
# Edge cases with an empty known-locations list
# ---------------------------------------------------------------------------


def test_empty_known_locations_returns_none() -> None:
    norm = LocationNormalizer([])
    assert norm.normalize("Bangalore") is None


def test_single_location_exact_match() -> None:
    norm = LocationNormalizer(["Bangalore"])
    assert norm.normalize("bangalore") == "Bangalore"


def test_single_location_alias() -> None:
    norm = LocationNormalizer(["Bangalore"])
    assert norm.normalize("bengaluru") == "Bangalore"
