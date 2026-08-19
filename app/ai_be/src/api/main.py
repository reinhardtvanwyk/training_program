"""FastAPI entry point for the training program creator.

Run locally with:
    uvicorn src.api.main:app --reload
"""

from dataclasses import fields
from typing import Optional

from fastapi import FastAPI
from langchain_community.vectorstores import FAISS

from ..agent.knowledge_base import build_vectorstore, retrieve_context
from ..agent.nutrition_generator import generate_nutrition_plan
from ..agent.program_generator import generate_program
from ..model.client_profile import ClientProfile
from .schemas import (
    ClientProfileRequest,
    NutritionPlanRequest,
    NutritionPlanResponse,
    ProgramResponse,
)

app = FastAPI(title="Training Program Creator")

_vectorstore: Optional[FAISS] = None
_vectorstore_built = False


def get_vectorstore() -> Optional[FAISS]:
    """Lazily build and cache the knowledge base vectorstore on first use.

    Returns None if `knowledge/` has no content yet; retries on the next
    request rather than caching that as permanent so newly added files are
    picked up without a restart of this in-process cache being cleared."""
    global _vectorstore, _vectorstore_built
    if not _vectorstore_built:
        _vectorstore = build_vectorstore()
        _vectorstore_built = _vectorstore is not None
    return _vectorstore


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/generate-program", response_model=ProgramResponse)
def generate_program_endpoint(request: ClientProfileRequest) -> ProgramResponse:
    profile_kwargs = {f.name: getattr(request, f.name) for f in fields(ClientProfile)}
    profile = ClientProfile(**profile_kwargs)

    vectorstore = get_vectorstore()
    query = f"{profile.program_type} training program design principles"
    context = retrieve_context(vectorstore, query)

    program = generate_program(profile, context)
    return ProgramResponse(program=program)


@app.post("/generate-nutrition-plan", response_model=NutritionPlanResponse)
def generate_nutrition_plan_endpoint(request: NutritionPlanRequest) -> NutritionPlanResponse:
    profile_kwargs = {f.name: getattr(request, f.name) for f in fields(ClientProfile)}
    profile = ClientProfile(**profile_kwargs)

    vectorstore = get_vectorstore()
    query = (
        f"nutrition for {profile.program_type} training at "
        f"{profile.planned_intensity} intensity, pre during post exercise fueling"
    )
    context = retrieve_context(vectorstore, query)

    nutrition_plan = generate_nutrition_plan(
        profile, context, training_program=request.training_program
    )
    return NutritionPlanResponse(nutrition_plan=nutrition_plan)
