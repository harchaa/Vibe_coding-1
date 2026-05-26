import difflib

# Common alternate spellings / abbreviations for Indian cities
_ALIASES: dict[str, str] = {
    "bengaluru": "bangalore",
    "blr": "bangalore",
    "bombay": "mumbai",
    "madras": "chennai",
    "calcutta": "kolkata",
    "new delhi": "delhi",
    "ncr": "delhi",
    "mysore": "mysuru",
    "mysuru": "mysore",
    "pune": "puna",
    "puna": "pune",
}

_FUZZY_CUTOFF = 0.75  # minimum similarity ratio (0.0–1.0)


class LocationNormalizer:
    """Map user-typed location strings to canonical DB values.

    Resolution order:
      1. Exact match (case-insensitive)
      2. Known alias map (e.g. "Bengaluru" → "Bangalore")
      3. Difflib fuzzy match with similarity ≥ FUZZY_CUTOFF
      4. Returns None → caller should treat as unknown location
    """

    def __init__(self, known_locations: list[str]) -> None:
        # lower-cased key → canonical DB value
        self._lower_to_canonical: dict[str, str] = {
            loc.lower(): loc for loc in known_locations
        }

    def normalize(self, raw: str) -> str | None:
        lower = raw.strip().lower()
        if not lower:
            return None

        # 1. Exact case-insensitive match
        if lower in self._lower_to_canonical:
            return self._lower_to_canonical[lower]

        # 2. Alias map → resolve to alias target, then look up in known locations
        alias_target = _ALIASES.get(lower)
        if alias_target and alias_target in self._lower_to_canonical:
            return self._lower_to_canonical[alias_target]

        # 3. Fuzzy match against known location names
        known_lowers = list(self._lower_to_canonical.keys())
        matches = difflib.get_close_matches(lower, known_lowers, n=1, cutoff=_FUZZY_CUTOFF)
        if matches:
            return self._lower_to_canonical[matches[0]]

        return None

    def suggestions(self, raw: str, n: int = 3) -> list[str]:
        """Return up to n close canonical matches — useful for error messages."""
        lower = raw.strip().lower()
        known_lowers = list(self._lower_to_canonical.keys())
        matches = difflib.get_close_matches(lower, known_lowers, n=n, cutoff=0.5)
        return [self._lower_to_canonical[m] for m in matches]
