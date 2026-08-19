from dataclasses import asdict
from typing import List

from .client_profile import ClientProfile
from .required_fields import NUTRITION_REQUIRED_FIELDS, REQUIRED_FIELDS


def get_missing_fields(profile: ClientProfile) -> List[str]:
    """Return the names of required fields that are unset on the profile."""
    data = asdict(profile)
    return [field for field in REQUIRED_FIELDS if not data.get(field)]


def get_missing_nutrition_fields(profile: ClientProfile) -> List[str]:
    """Return the names of nutrition-required fields that are unset."""
    data = asdict(profile)
    return [field for field in NUTRITION_REQUIRED_FIELDS if not data.get(field)]
