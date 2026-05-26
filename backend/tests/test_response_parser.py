import json
from datetime import datetime

import pytest
from phases.p2_storage.models.schemas import RestaurantOut
from phases.p4_llm.response_parser import ParseError, ResponseParser


def _make_candidate(id: int, name: str = "Restaurant") -> RestaurantOut:
    return RestaurantOut(
        id=id,
        name=name,
        location="Bangalore",
        locality=None,
        cuisines=["Italian"],
        rating=4.5,
        cost_for_two=800,
        budget_tier="medium",
        address=None,
        url=None,
        source="huggingface",
        created_at=datetime.now(),
    )


CANDIDATES = [_make_candidate(1, "Italian Place"), _make_candidate(2, "Canton House")]


def _valid_json(recs: list[dict], summary: str = "Great picks!") -> str:
    return json.dumps({"summary": summary, "recommendations": recs})


# ------------------------------------------------------------------
# Happy-path tests
# ------------------------------------------------------------------


def test_parse_valid_response() -> None:
    raw = _valid_json([
        {"restaurant_id": 1, "rank": 1, "explanation": "Best Italian."},
        {"restaurant_id": 2, "rank": 2, "explanation": "Good Chinese."},
    ])
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    assert len(result.recommendations) == 2
    assert result.recommendations[0].restaurant_id == 1
    assert result.summary == "Great picks!"


def test_parse_strips_markdown_fences() -> None:
    inner = _valid_json([{"restaurant_id": 1, "rank": 1, "explanation": "Top."}])
    fenced = f"```json\n{inner}\n```"
    result = ResponseParser().parse(fenced, CANDIDATES, top_k=5)
    assert len(result.recommendations) == 1


def test_parse_sorts_by_rank() -> None:
    raw = _valid_json([
        {"restaurant_id": 2, "rank": 2, "explanation": "Second."},
        {"restaurant_id": 1, "rank": 1, "explanation": "First."},
    ])
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    assert result.recommendations[0].restaurant_id == 1
    assert result.recommendations[1].restaurant_id == 2


def test_parse_respects_top_k() -> None:
    raw = _valid_json([
        {"restaurant_id": 1, "rank": 1, "explanation": "a"},
        {"restaurant_id": 2, "rank": 2, "explanation": "b"},
    ])
    result = ResponseParser().parse(raw, CANDIDATES, top_k=1)
    assert len(result.recommendations) == 1


# ------------------------------------------------------------------
# Hallucination guard
# ------------------------------------------------------------------


def test_parse_drops_hallucinated_id() -> None:
    raw = _valid_json([
        {"restaurant_id": 999, "rank": 1, "explanation": "Invented restaurant."},
        {"restaurant_id": 1, "rank": 2, "explanation": "Real one."},
    ])
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    ids = {r.restaurant_id for r in result.recommendations}
    assert 999 not in ids
    assert 1 in ids


def test_parse_raises_when_all_hallucinated() -> None:
    raw = _valid_json([
        {"restaurant_id": 999, "rank": 1, "explanation": "Invented."},
    ])
    with pytest.raises(ParseError):
        ResponseParser().parse(raw, CANDIDATES, top_k=5)


def test_parse_deduplicates_repeated_id() -> None:
    raw = _valid_json([
        {"restaurant_id": 1, "rank": 1, "explanation": "First mention."},
        {"restaurant_id": 1, "rank": 2, "explanation": "Duplicate."},
    ])
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    ids = [r.restaurant_id for r in result.recommendations]
    assert ids.count(1) == 1


# ------------------------------------------------------------------
# Error cases
# ------------------------------------------------------------------


def test_parse_raises_on_invalid_json() -> None:
    with pytest.raises(ParseError, match="non-JSON"):
        ResponseParser().parse("not json at all", CANDIDATES, top_k=5)


def test_parse_raises_on_non_object_root() -> None:
    with pytest.raises(ParseError):
        ResponseParser().parse("[1, 2, 3]", CANDIDATES, top_k=5)


def test_parse_raises_when_recommendations_missing() -> None:
    raw = json.dumps({"summary": "OK"})
    with pytest.raises(ParseError):
        ResponseParser().parse(raw, CANDIDATES, top_k=5)


def test_parse_uses_fallback_summary_when_empty() -> None:
    raw = json.dumps({
        "summary": "",
        "recommendations": [{"restaurant_id": 1, "rank": 1, "explanation": "Good."}],
    })
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    assert result.summary  # non-empty fallback applied


# ------------------------------------------------------------------
# Additional edge cases (Phase 7 coverage target ≥ 80%)
# ------------------------------------------------------------------


def test_parse_uses_fallback_summary_when_missing() -> None:
    raw = json.dumps({
        "recommendations": [{"restaurant_id": 1, "rank": 1, "explanation": "Good."}],
    })
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    assert result.summary  # fallback applied when key is absent


def test_parse_uses_fallback_summary_when_whitespace_only() -> None:
    raw = json.dumps({
        "summary": "   ",
        "recommendations": [{"restaurant_id": 1, "rank": 1, "explanation": "Good."}],
    })
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    assert result.summary.strip()


def test_parse_skips_non_dict_entries_in_recommendations() -> None:
    raw = json.dumps({
        "summary": "ok",
        "recommendations": [
            "not a dict",
            {"restaurant_id": 1, "rank": 1, "explanation": "Valid."},
        ],
    })
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    assert len(result.recommendations) == 1


def test_parse_skips_entry_with_missing_restaurant_id() -> None:
    raw = json.dumps({
        "summary": "ok",
        "recommendations": [
            {"rank": 1, "explanation": "No id field."},
            {"restaurant_id": 2, "rank": 2, "explanation": "Valid."},
        ],
    })
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    ids = {r.restaurant_id for r in result.recommendations}
    assert 2 in ids


def test_parse_uses_default_explanation_when_blank() -> None:
    raw = json.dumps({
        "summary": "ok",
        "recommendations": [{"restaurant_id": 1, "rank": 1, "explanation": ""}],
    })
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    assert result.recommendations[0].explanation  # default applied


def test_parse_skips_entry_with_bad_types() -> None:
    """restaurant_id or rank that can't be cast to int are skipped."""
    raw = json.dumps({
        "summary": "ok",
        "recommendations": [
            {"restaurant_id": "bad", "rank": "also-bad", "explanation": "X"},
            {"restaurant_id": 1, "rank": 1, "explanation": "Good."},
        ],
    })
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    assert len(result.recommendations) == 1
    assert result.recommendations[0].restaurant_id == 1


def test_parse_accepts_float_restaurant_id_cast_to_int() -> None:
    """LLMs sometimes emit floats; int() cast must succeed."""
    raw = json.dumps({
        "summary": "ok",
        "recommendations": [{"restaurant_id": 1.0, "rank": 1, "explanation": "Fine."}],
    })
    result = ResponseParser().parse(raw, CANDIDATES, top_k=5)
    assert result.recommendations[0].restaurant_id == 1


def test_parse_top_k_zero_returns_empty_list() -> None:
    """top_k=0 slices all results away; returns empty list (API schema prevents this in practice)."""
    raw = _valid_json([{"restaurant_id": 1, "rank": 1, "explanation": "a"}])
    result = ResponseParser().parse(raw, CANDIDATES, top_k=0)
    assert result.recommendations == []


def test_parse_single_candidate_single_recommendation() -> None:
    single = [_make_candidate(1, "Only Place")]
    raw = _valid_json([{"restaurant_id": 1, "rank": 1, "explanation": "Only one."}])
    result = ResponseParser().parse(raw, single, top_k=5)
    assert len(result.recommendations) == 1


def test_parse_recommendations_not_a_list_raises() -> None:
    raw = json.dumps({"summary": "ok", "recommendations": {"restaurant_id": 1}})
    with pytest.raises(ParseError, match="array"):
        ResponseParser().parse(raw, CANDIDATES, top_k=5)
