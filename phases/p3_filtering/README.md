# Phase 3 — Backend Core & Filtering

Preference-based filtering independent of the LLM. Returns a bounded candidate
set ordered by rating desc, ready to be passed to the LLM in Phase 4.

## Key files

| File | Purpose |
|------|---------|
| `filter_service.py` | `FilterService` class with `get_candidates()` and domain constants |
| `schemas.py` | `RecommendationRequest` / `RecommendationResponse` Pydantic models |

## Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_CANDIDATES` | 25 | Hard limit on rows sent to LLM |
| `MIN_CANDIDATES_FOR_LLM` | 3 | Below this count, skip LLM or use fallback |
| `DEFAULT_TOP_K` | 5 | Final recommendations returned to the user |

## Usage

```python
from phases.p3_filtering import FilterService
from phases.p2_storage.repository import RestaurantRepository

service = FilterService(RestaurantRepository(db))
candidates = service.get_candidates(
    location="Bangalore",
    budget="medium",
    cuisines=["Italian"],
    min_rating=4.0,
)
if service.has_enough_for_llm(candidates):
    ...  # pass to LLM (Phase 4)
```

## API endpoint

`POST /api/v1/recommendations` (wired in `phases/p5_api/v1/recommendations.py`)
uses `FilterService` and returns a `RecommendationResponse`. Phase 3 uses a
rating-sort fallback with template explanations; LLM ranking arrives in Phase 4.
