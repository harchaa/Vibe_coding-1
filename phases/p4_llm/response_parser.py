import json

from phases.p2_storage.models.schemas import RestaurantOut
from phases.p4_llm.schemas import LLMResponse, LLMResponseItem


class ParseError(Exception):
    """Raised when the LLM response cannot be parsed or validated."""


class ResponseParser:
    """Parse the raw LLM JSON string and validate it against the candidate set.

    Hallucination guard: any restaurant_id not present in `candidates` is
    silently dropped so the caller never surfaces an invented restaurant.
    """

    def parse(
        self,
        raw: str,
        candidates: list[RestaurantOut],
        top_k: int,
    ) -> LLMResponse:
        data = self._parse_json(raw)
        valid_ids = {r.id for r in candidates}
        items = self._extract_items(data, valid_ids, top_k)
        summary = self._extract_summary(data)
        return LLMResponse(summary=summary, recommendations=items)

    # ------------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_json(raw: str) -> dict:
        raw = raw.strip()
        # Tolerate a JSON block wrapped in markdown fences
        if raw.startswith("```"):
            lines = raw.splitlines()
            raw = "\n".join(
                line for line in lines if not line.startswith("```")
            ).strip()
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ParseError(f"LLM returned non-JSON: {exc}") from exc
        if not isinstance(data, dict):
            raise ParseError("LLM JSON root must be an object")
        return data

    @staticmethod
    def _extract_summary(data: dict) -> str:
        summary = data.get("summary", "")
        if not isinstance(summary, str) or not summary.strip():
            return "Here are the best matching restaurants for your preferences."
        return summary.strip()

    @staticmethod
    def _extract_items(
        data: dict,
        valid_ids: set[int],
        top_k: int,
    ) -> list[LLMResponseItem]:
        raw_recs = data.get("recommendations")
        if not isinstance(raw_recs, list):
            raise ParseError("'recommendations' must be a JSON array")

        items: list[LLMResponseItem] = []
        seen_ids: set[int] = set()

        for entry in raw_recs:
            if not isinstance(entry, dict):
                continue
            try:
                rid = int(entry["restaurant_id"])
                rank = int(entry["rank"])
                explanation = str(entry.get("explanation", "")).strip()
            except (KeyError, TypeError, ValueError):
                continue

            # Hallucination guard — drop any id not in the candidate set
            if rid not in valid_ids or rid in seen_ids:
                continue

            seen_ids.add(rid)
            items.append(
                LLMResponseItem(
                    restaurant_id=rid,
                    rank=rank,
                    explanation=explanation or "Recommended based on your preferences.",
                )
            )

        if not items:
            raise ParseError("No valid recommendation entries found in LLM response")

        # Sort by rank and cap at top_k
        items.sort(key=lambda x: x.rank)
        return items[:top_k]
