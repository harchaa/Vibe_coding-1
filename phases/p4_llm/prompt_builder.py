from phases.p2_storage.models.schemas import RestaurantOut
from phases.p3_filtering.schemas import RecommendationRequest

_SYSTEM_PROMPT = """\
You are a restaurant recommendation assistant.
Recommend only from the provided candidate list — never invent restaurants not in it.
Output valid JSON matching exactly this schema, with no other text:
{
  "summary": "<brief overview for the user, 1-2 sentences>",
  "recommendations": [
    {
      "restaurant_id": <integer>,
      "rank": <integer starting at 1>,
      "explanation": "<why it matches>"
    }
  ]
}\
"""


class PromptBuilder:
    def build(
        self,
        candidates: list[RestaurantOut],
        request: RecommendationRequest,
    ) -> list[dict]:
        user_msg = self._user_message(candidates, request)
        return [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ]

    def _user_message(
        self,
        candidates: list[RestaurantOut],
        request: RecommendationRequest,
    ) -> str:
        cuisine_str = ", ".join(request.cuisines) if request.cuisines else "any"
        locality_str = ", ".join(request.localities)
        budget_str = f"₹{request.min_cost}–₹{request.max_cost} for two"

        prefs_lines = [
            f"- Localities: {locality_str}",
            f"- Budget: {budget_str}",
            f"- Cuisines: {cuisine_str}",
            f"- Minimum rating: {request.min_rating}",
        ]
        if request.additional_preferences:
            prefs_lines.append(
                f"- Additional preferences: {request.additional_preferences}"
            )

        candidate_lines = []
        for r in candidates:
            cuisines = ", ".join(r.cuisines) if r.cuisines else "various"
            rating_str = f"★{r.rating}" if r.rating is not None else "unrated"
            cost_str = (
                f"₹{r.cost_for_two} for two" if r.cost_for_two else "cost unknown"
            )
            candidate_lines.append(
                f"  [id={r.id}] {r.name} | {cuisines} | {rating_str} | {cost_str}"
            )

        top_k = request.top_k
        return (
            "User preferences:\n"
            + "\n".join(prefs_lines)
            + "\n\nCandidate restaurants:\n"
            + "\n".join(candidate_lines)
            + f"\n\nRank the top {top_k} restaurants that best match the user's"
            " preferences. Use the exact restaurant_id values shown."
            " Do not include any restaurant not listed above."
        )
