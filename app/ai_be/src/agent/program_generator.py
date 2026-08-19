"""Coaching program generation agent.

Combines the client profile, retrieved knowledge context, and the coach
system prompt to produce a week-by-week program via the OpenAI chat API.
"""

import os
from dataclasses import asdict
from typing import List, Optional

from openai import OpenAI

from ..model.client_profile import ClientProfile
from ..model.utils import get_missing_fields
from .system_prompt import COACH_SYSTEM_PROMPT

_client: Optional[OpenAI] = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    return _client


def call_llm(messages: List[dict], model: str = "gpt-4.1-mini", temperature: float = 0.3) -> str:
    response = get_client().chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    return response.choices[0].message.content


def build_profile_summary(profile: ClientProfile) -> str:
    data = {k: v for k, v in asdict(profile).items() if v is not None}
    return "\n".join(f"- {k}: {v}" for k, v in data.items())


def generate_program(profile: ClientProfile, context: str) -> str:
    """Generate a coaching program, or a clarifying-questions message if the
    profile is missing required fields."""
    missing = get_missing_fields(profile)
    if missing:
        return (
            "Before I can generate a program, I need a few more details: "
            + ", ".join(missing)
        )

    user_message = (
        f"Client profile:\n{build_profile_summary(profile)}\n\n"
        f"Relevant coaching context:\n{context}\n\n"
        "Generate the coaching program now."
    )
    messages = [
        {"role": "system", "content": COACH_SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]
    return call_llm(messages)
