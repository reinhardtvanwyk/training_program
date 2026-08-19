"""Unit conversion helpers.

Client profiles are stored internally in metric units (cm, kg) to stay
consistent with the medical/exercise-science research typically cited in
`knowledge/`. These helpers convert imperial input (feet/inches, pounds) to
metric so the API can accept either without duplicating profile fields.
"""

from typing import Optional

CM_PER_INCH = 2.54
KG_PER_LB = 0.45359237


def inches_to_cm(inches: float) -> float:
    return inches * CM_PER_INCH


def feet_inches_to_cm(
    feet: Optional[float] = None, inches: Optional[float] = None
) -> Optional[float]:
    """Convert a feet/inches height to centimeters. Either value may be
    omitted (treated as 0), but returns None if both are unset."""
    if feet is None and inches is None:
        return None
    total_inches = (feet or 0) * 12 + (inches or 0)
    return round(inches_to_cm(total_inches), 1)


def lb_to_kg(pounds: Optional[float]) -> Optional[float]:
    if pounds is None:
        return None
    return round(pounds * KG_PER_LB, 1)
