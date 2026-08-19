# Fields that must be present on a ClientProfile before a training program can
# be generated. Keep this in sync with ClientProfile in client_profile.py.
REQUIRED_FIELDS = [
    "program_type",
    "goal_date",
    "experience_level",
    "weekly_hours",
]

# Fields that must additionally be present before a nutrition plan can be
# generated. Nutrition needs depend on body size, sex, and the intensity of
# planned sessions, on top of the base training program requirements.
NUTRITION_REQUIRED_FIELDS = [
    "program_type",
    "height_cm",
    "weight_kg",
    "planned_intensity",
]
