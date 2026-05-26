from datetime import datetime

from phases.p2_storage.models.schemas import RestaurantOut
from phases.p3_filtering.schemas import RecommendationRequest
from phases.p4_llm.prompt_builder import PromptBuilder


def _make_candidate(
    id: int,
    name: str,
    cuisines: list[str],
    rating: float,
    cost_for_two: int,
) -> RestaurantOut:
    return RestaurantOut(
        id=id,
        name=name,
        location="Bangalore",
        locality="Koramangala",
        cuisines=cuisines,
        rating=rating,
        cost_for_two=cost_for_two,
        budget_tier="medium",
        address=None,
        url=None,
        source="huggingface",
        created_at=datetime.now(),
    )


CANDIDATES = [
    _make_candidate(1, "Trattoria Roma", ["Italian"], 4.5, 900),
    _make_candidate(2, "Canton House", ["Chinese"], 4.3, 800),
    _make_candidate(3, "Spice Garden", ["North Indian"], 4.1, 1000),
]

REQUEST = RecommendationRequest(
    localities=["Koramangala"],
    min_cost=500,
    max_cost=1500,
    cuisines=["Italian"],
    min_rating=4.0,
    top_k=3,
)


def test_build_returns_two_messages() -> None:
    messages = PromptBuilder().build(CANDIDATES, REQUEST)
    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"


def test_system_message_instructs_json_only() -> None:
    messages = PromptBuilder().build(CANDIDATES, REQUEST)
    system = messages[0]["content"]
    assert "JSON" in system
    assert "restaurant_id" in system


def test_user_message_contains_all_candidate_ids() -> None:
    messages = PromptBuilder().build(CANDIDATES, REQUEST)
    user = messages[1]["content"]
    for c in CANDIDATES:
        assert f"id={c.id}" in user


def test_user_message_contains_locality_and_budget() -> None:
    messages = PromptBuilder().build(CANDIDATES, REQUEST)
    user = messages[1]["content"]
    assert "Koramangala" in user
    assert "₹500" in user
    assert "₹1500" in user


def test_user_message_contains_top_k_instruction() -> None:
    messages = PromptBuilder().build(CANDIDATES, REQUEST)
    user = messages[1]["content"]
    assert "3" in user  # top_k


def test_user_message_contains_additional_preferences() -> None:
    req = RecommendationRequest(
        localities=["Koramangala"],
        min_cost=0,
        max_cost=6000,
        min_rating=0.0,
        additional_preferences="outdoor seating",
    )
    messages = PromptBuilder().build(CANDIDATES, req)
    user = messages[1]["content"]
    assert "outdoor seating" in user


def test_user_message_omits_additional_preferences_when_none() -> None:
    req = RecommendationRequest(
        localities=["Koramangala"], min_cost=0, max_cost=6000, min_rating=0.0
    )
    messages = PromptBuilder().build(CANDIDATES, req)
    user = messages[1]["content"]
    assert "Additional preferences" not in user


def test_user_message_shows_no_cuisine_filter_as_any() -> None:
    req = RecommendationRequest(
        localities=["Koramangala"], min_cost=0, max_cost=6000, min_rating=0.0, cuisines=[]
    )
    messages = PromptBuilder().build(CANDIDATES, req)
    user = messages[1]["content"]
    assert "any" in user
