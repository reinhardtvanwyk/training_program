from typing import Optional

from pydantic import BaseModel, model_validator

from ..model.client_profile import ProgramType
from ..model.units import feet_inches_to_cm, lb_to_kg


class ClientProfileRequest(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    program_type: Optional[ProgramType] = None
    goal_event: Optional[str] = None
    goal_date: Optional[str] = None
    experience_level: Optional[str] = None
    weekly_hours: Optional[float] = None
    injuries: Optional[str] = None
    equipment: Optional[str] = None
    constraints: Optional[str] = None
    dietary_preferences: Optional[str] = None
    planned_intensity: Optional[str] = None

    # Metric input (stored as-is on ClientProfile).
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None

    # Imperial input, accepted as an alternative to the metric fields above.
    # If provided, these are converted to metric (cm/kg) before the
    # ClientProfile is built, since the coaching/nutrition agents and the
    # research they're grounded in use metric units. height_ft/height_in can
    # be combined (e.g. 5 ft 10 in) or either omitted.
    height_ft: Optional[float] = None
    height_in: Optional[float] = None
    weight_lb: Optional[float] = None

    sex: Optional[str] = None

    @model_validator(mode="after")
    def convert_imperial_to_metric(self) -> "ClientProfileRequest":
        if self.height_cm is None:
            converted_height = feet_inches_to_cm(self.height_ft, self.height_in)
            if converted_height is not None:
                self.height_cm = converted_height
        if self.weight_kg is None:
            converted_weight = lb_to_kg(self.weight_lb)
            if converted_weight is not None:
                self.weight_kg = converted_weight
        return self


class ProgramResponse(BaseModel):
    program: str


class NutritionPlanRequest(ClientProfileRequest):
    training_program: Optional[str] = None  # previously generated program text, used to align meal timing


class NutritionPlanResponse(BaseModel):
    nutrition_plan: str
