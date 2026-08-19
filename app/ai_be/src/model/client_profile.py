from dataclasses import dataclass
from enum import Enum
from typing import Optional


class ProgramType(str, Enum):
    """Discipline/category the coaching program targets.

    New disciplines should be added here rather than branching sport-specific
    logic elsewhere in the codebase.
    """

    STRENGTH = "strength"
    RUNNING = "running"
    CYCLING = "cycling"
    TRIATHLON = "triathlon"
    GENERAL_FITNESS = "general_fitness"


@dataclass
class ClientProfile:
    """Client/athlete intake data used to drive program generation.

    Mirrors the AthleteProfile pattern from agents/triathlon-assistant, but is
    intentionally sport-agnostic so a single agent can coach any ProgramType.
    """

    name: Optional[str] = None
    age: Optional[int] = None
    program_type: Optional[ProgramType] = None
    goal_event: Optional[str] = None       # e.g. race name, competition, or target milestone
    goal_date: Optional[str] = None        # ISO string or free text; the model may interpret it
    experience_level: Optional[str] = None  # "Beginner", "Intermediate", "Advanced"
    weekly_hours: Optional[float] = None
    injuries: Optional[str] = None
    equipment: Optional[str] = None
    constraints: Optional[str] = None      # e.g. "no training on Fridays"

    # Physical/nutritional assessment fields. These are not required to
    # generate a training program, but are required to generate a nutrition
    # plan (see NUTRITION_REQUIRED_FIELDS) because they drive energy,
    # macro, and hydration needs.
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    sex: Optional[str] = None              # e.g. "male", "female", "other" — affects energy/hydration estimates
    dietary_preferences: Optional[str] = None  # e.g. "vegetarian", "dairy-free", allergies
    planned_intensity: Optional[str] = None    # "low", "moderate", "high" — self-reported target session intensity
