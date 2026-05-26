from phases.p2_storage.models.schemas import RestaurantOut
from phases.p2_storage.repository import RestaurantRepository

MAX_CANDIDATES = 25
MIN_CANDIDATES_FOR_LLM = 3
DEFAULT_TOP_K = 5


class FilterService:
    """Preference-based filtering independent of the LLM.

    Wraps RestaurantRepository with domain constants and returns a bounded
    candidate set ordered by rating desc, ready for LLM ranking.

    The locality must be a valid value from the DB (enforced by the dropdown
    in the frontend), so no fuzzy matching is needed here.
    """

    def __init__(self, repo: RestaurantRepository) -> None:
        self._repo = repo

    def get_candidates(
        self,
        *,
        localities: list[str],
        min_cost: int,
        max_cost: int,
        cuisines: list[str],
        min_rating: float,
        limit: int = MAX_CANDIDATES,
    ) -> list[RestaurantOut]:
        """Return up to `limit` restaurants matching the given preferences."""
        return self._repo.filter_restaurants(
            localities=localities,
            min_cost=min_cost,
            max_cost=max_cost,
            cuisines=cuisines,
            min_rating=min_rating,
            limit=limit,
        )

    @staticmethod
    def has_enough_for_llm(candidates: list[RestaurantOut]) -> bool:
        return len(candidates) >= MIN_CANDIDATES_FOR_LLM
