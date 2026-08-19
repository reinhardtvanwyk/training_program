"""Nutrition plan generation agent.

Combines the client's physical assessment (height, weight, sex, planned
intensity), program type, retrieved nutrition knowledge context, and
(optionally) the previously generated training program to produce a
pre/during/post-exercise nutrition plan.
"""

from typing import Optional

from ..model.client_profile import ClientProfile
from ..model.utils import get_missing_nutrition_fields
from .nutrition_system_prompt import NUTRITION_SYSTEM_PROMPT
from .program_generator import build_profile_summary, call_llm


def generate_nutrition_plan(
    profile: ClientProfile,
    context: str,
    training_program: Optional[str] = None,
) -> str:
    """Generate a nutrition plan, or a clarifying-questions message if the
    profile is missing fields required for nutritional assessment."""
    missing = get_missing_nutrition_fields(profile)
    if missing:
        return (
            "Before I can generate a nutrition plan, I need a few more "
            "details: " + ", ".join(missing)
        )

    user_message_parts = [
        f"Client profile:\n{build_profile_summary(profile)}",
        f"Relevant nutrition context:\n{context}",
    ]
    if training_program:
        user_message_parts.append(
            f"Client's training program (align nutrition timing with this):\n{training_program}"
        )
    user_message_parts.append("Generate the nutrition plan now.")

    messages = [
        {"role": "system", "content": NUTRITION_SYSTEM_PROMPT},
        {"role": "user", "content": "\n\n".join(user_message_parts)},
    ]
    return call_llm(messages)
