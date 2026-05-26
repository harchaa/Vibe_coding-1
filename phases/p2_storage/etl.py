import json
import re
from collections import Counter

from phases.p2_storage.models.schemas import EtlReport, RawHfRow, RestaurantRecord

CITY_ALIASES: dict[str, str] = {
    "bangalore": "Bangalore",
    "bengaluru": "Bangalore",
    "banglore": "Bangalore",
    "bengalore": "Bangalore",
    "new delhi": "Delhi",
    "delhi": "Delhi",
    "mumbai": "Mumbai",
    "kolkata": "Kolkata",
    "chennai": "Chennai",
    "hyderabad": "Hyderabad",
    "pune": "Pune",
    "gurgaon": "Gurgaon",
    "gurugram": "Gurgaon",
    "noida": "Noida",
}

BUDGET_LOW_MAX = 499
BUDGET_MEDIUM_MAX = 1500


def extract_city(address: str | None) -> str | None:
    if not address:
        return None
    lower_addr = address.lower()
    for token in ("bangalore", "bengaluru", "banglore", "bengalore"):
        if token in lower_addr:
            return "Bangalore"
    for token in ("new delhi", "delhi"):
        if token in lower_addr:
            return "Delhi"
    parts = [p.strip() for p in address.split(",") if p.strip()]
    for part in reversed(parts):
        key = part.lower()
        if key in CITY_ALIASES:
            return CITY_ALIASES[key]
    return None


def parse_rating(rate: str | None) -> float | None:
    if not rate:
        return None
    rate = rate.strip()
    if rate in {"-", "NEW", "new"}:
        return None
    match = re.search(r"(\d+(?:\.\d+)?)", rate)
    if not match:
        return None
    value = float(match.group(1))
    if value < 0 or value > 5:
        return None
    return value


def parse_cost_for_two(raw: str | None) -> int | None:
    if not raw:
        return None
    text = raw.strip().lower().replace(",", "")
    if not text or text in {"-", "na"}:
        return None
    numbers = [int(float(n)) for n in re.findall(r"\d+(?:\.\d+)?", text)]
    if not numbers:
        return None
    return int(sum(numbers) / len(numbers))


def budget_tier_from_cost(cost: int | None) -> str | None:
    if cost is None:
        return None
    if cost <= BUDGET_LOW_MAX:
        return "low"
    if cost <= BUDGET_MEDIUM_MAX:
        return "medium"
    return "high"


def normalize_cuisines(raw: str | None) -> list[str]:
    if not raw:
        return []
    parts = [c.strip() for c in raw.split(",") if c.strip()]
    return [c for c in parts]


def cuisines_to_storage(cuisines: list[str]) -> str:
    return json.dumps([c.strip() for c in cuisines if c.strip()])


def cuisines_from_storage(value: str) -> list[str]:
    try:
        parsed = json.loads(value)
        if isinstance(parsed, list):
            return [str(c) for c in parsed]
    except json.JSONDecodeError:
        pass
    return [c.strip() for c in value.split(",") if c.strip()]


def transform_row(raw: dict) -> tuple[RestaurantRecord | None, str | None]:
    """Return (record, drop_reason). drop_reason is set when record is None."""
    try:
        row = RawHfRow.model_validate(raw)
    except Exception:
        return None, "invalid_schema"

    name = row.name.strip()
    if not name:
        return None, "missing_name"

    rating = parse_rating(row.rate)
    if rating is None:
        return None, "invalid_rating"

    cuisines = normalize_cuisines(row.cuisines)
    if not cuisines:
        return None, "missing_cuisines"

    city = extract_city(row.address)
    if not city:
        return None, "missing_city"

    locality = row.location.strip() or None
    cost = parse_cost_for_two(row.approx_cost)
    tier = budget_tier_from_cost(cost)

    record = RestaurantRecord(
        name=name,
        location=city,
        locality=locality,
        cuisines=cuisines,
        rating=rating,
        cost_for_two=cost,
        budget_tier=tier,
        address=row.address.strip() if row.address else None,
        url=row.url.strip() if row.url else None,
    )
    return record, None


def dedupe_key(record: RestaurantRecord) -> tuple[str, str, str]:
    locality = (record.locality or "").lower()
    return (record.name.lower(), record.location.lower(), locality)


def run_etl(raw_rows: list[dict]) -> tuple[list[RestaurantRecord], EtlReport]:
    drop_reasons: Counter[str] = Counter()
    seen: set[tuple[str, str, str]] = set()
    valid: list[RestaurantRecord] = []
    duplicates = 0

    for raw in raw_rows:
        record, reason = transform_row(raw)
        if record is None:
            drop_reasons[reason or "unknown"] += 1
            continue
        key = dedupe_key(record)
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        valid.append(record)

    dropped = len(raw_rows) - len(valid) - duplicates
    report = EtlReport(
        raw_rows=len(raw_rows),
        valid_rows=len(valid),
        dropped_rows=dropped,
        duplicate_rows_removed=duplicates,
        drop_reasons=dict(drop_reasons),
    )
    return valid, report
