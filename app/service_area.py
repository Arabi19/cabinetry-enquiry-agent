import json
from pathlib import Path
from typing import Optional

CONFIG = Path(__file__).resolve().parent.parent / "data" / "service_area.json"

INSIDE = "inside"
OUTSIDE = "outside"
NEEDS_REVIEW = "needs_review"


def check_service_area(suburb: Optional[str] = None, postcode: Optional[str] = None) -> str:
    """Return inside, outside or needs_review. Unclear cases go to a human."""
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    suburb = (suburb or "").strip().lower()
    postcode = (postcode or "").strip()

    for status in (INSIDE, OUTSIDE):
        areas = config[status]
        if postcode:
            if postcode in areas:
                # A suburb that does not match the postcode is suspicious
                if suburb and suburb not in areas[postcode]:
                    return NEEDS_REVIEW
                return status
        elif suburb and any(suburb in names for names in areas.values()):
            return status

    return NEEDS_REVIEW
