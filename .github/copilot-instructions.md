# Copilot instructions for training_program_creator

## Scope

This directory sits inside a large monorepo at `/Users/rvanwyk/code` that
contains many unrelated sibling projects. Scope all searches, edits, and
commands to `training_program_creator/`. Do not infer build, test, lint, or
runtime behavior from sibling projects, though `agents/triathlon-assistant`
is the design template this project was intentionally modeled on (RAG over a
knowledge folder, dataclass client profile, system-prompt module).

## Setup, build, test

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r app/ai_be/requirements.txt
```

Run the full test suite (from `app/ai_be/`):

```bash
cd app/ai_be && python -m pytest tests/
```

Run a single test:

```bash
cd app/ai_be && python -m pytest tests/test_program_generator.py::test_generate_program_asks_for_missing_fields
```

Run the API locally (from `app/ai_be/`):

```bash
cd app/ai_be && uvicorn src.api.main:app --reload
```

An `OPENAI_API_KEY` env var is required for anything that touches
`app/ai_be/src/agent/knowledge_base.py` or `app/ai_be/src/agent/program_generator.py` (embeddings
and chat completions). Tests that only exercise `get_missing_fields`/profile
validation logic do not need a real key, but `app/ai_be/src/agent/__init__.py` still
imports the OpenAI client at module load time, so `OPENAI_API_KEY` must at
least be set to a dummy value in the test environment.

There are no linters configured yet.

## Architecture

Two independent generation flows share the same knowledge base and profile:

- **Training program**: `app/ai_be/src/api/main.py` (`POST /generate-program`) builds a
  `ClientProfile`, lazily builds/caches an in-memory FAISS vectorstore from
  `app/ai_be/knowledge/` (`app/ai_be/src/agent/knowledge_base.py`), retrieves top-k chunks for the
  client's `program_type`, and passes profile + context to `generate_program`
  (`app/ai_be/src/agent/program_generator.py`), which combines them with
  `COACH_SYSTEM_PROMPT` (`app/ai_be/src/agent/system_prompt.py`) and calls the OpenAI
  chat completions API.
- **Nutrition plan**: `POST /generate-nutrition-plan` is a separate endpoint
  (not bundled with `/generate-program`). It takes the same `ClientProfile`
  fields plus physical-assessment fields (`height_cm`, `weight_kg`, `sex`,
  `planned_intensity`) and an optional `training_program` string (the text
  previously returned by `/generate-program`, used to align meal timing with
  actual sessions). It retrieves nutrition-focused context and calls
  `generate_nutrition_plan` (`app/ai_be/src/agent/nutrition_generator.py`), which uses
  `NUTRITION_SYSTEM_PROMPT` (`app/ai_be/src/agent/nutrition_system_prompt.py`) and the
  shared `call_llm`/`build_profile_summary` helpers from
  `program_generator.py`. Clients are expected to call `/generate-program`
  first and pass its output into `/generate-nutrition-plan` if they want
  nutrition timing aligned to real sessions.

- **`app/ai_be/src/model/`** — data layer. `ClientProfile` is a sport-agnostic dataclass
  (see `ProgramType` enum for supported disciplines) that holds both training
  fields (goal, experience, weekly hours) and physical-assessment fields used
  only for nutrition (height, weight, sex, planned intensity, dietary
  preferences); it stores height/weight in **metric only** (`height_cm`,
  `weight_kg`). `units.py` converts imperial input (feet/inches, pounds) to
  metric — this conversion happens at the API layer (see below), not on
  `ClientProfile` itself. `required_fields.py` defines two separate lists —
  `REQUIRED_FIELDS` (training) and `NUTRITION_REQUIRED_FIELDS` (nutrition) —
  and `utils.py` exposes a matching `get_missing_fields`/
  `get_missing_nutrition_fields` pair. Both are checked at the start of their
  respective generator functions before any LLM call is made.
- **`app/ai_be/src/agent/`** — the coaching/nutrition logic. `knowledge_base.py` handles
  loading `.txt`/`.md` files from `app/ai_be/knowledge/`, chunking, and FAISS retrieval
  (shared by both agents, queried with different search strings);
  `system_prompt.py` / `nutrition_system_prompt.py` hold each agent's
  rules/persona as plain string constants; `program_generator.py` is the only
  place that calls the OpenAI API directly (`call_llm`) and also exposes
  `build_profile_summary`, which `nutrition_generator.py` reuses rather than
  duplicating profile-formatting logic.
- **`app/ai_be/src/api/`** — thin FastAPI layer (`schemas.py` for request/response
  pydantic models, `main.py` for routes). Keep business logic in `agent`/
  `model`, not in route handlers. `NutritionPlanRequest` extends
  `ClientProfileRequest` and adds `training_program`. `ClientProfileRequest`
  accepts height/weight as metric (`height_cm`/`weight_kg`) **or** imperial
  (`height_ft`/`height_in`/`weight_lb`); a pydantic `model_validator`
  (`convert_imperial_to_metric`) runs on every request and fills in
  `height_cm`/`weight_kg` from the imperial fields if the metric ones weren't
  given, before the route handler builds a `ClientProfile`. Imperial fields
  are never stored on `ClientProfile` — only the converted metric values are.
- **`app/ai_be/scripts/generate_full_plan.py`** — CLI helper that chains the two
  endpoints for convenience: calls `/generate-program`, then calls
  `/generate-nutrition-plan` passing the returned program text as
  `training_program`. It's a thin `requests`-based client against a running
  server (`--base-url`, default `http://127.0.0.1:8000`) — the two endpoints
  themselves remain independent server-side; this script doesn't add any new
  server logic.
- **`app/ai_be/knowledge/`** — not code. Drop research papers, coaching methodology,
  and sports nutrition guidelines here as `.txt`/`.md`; both agents draw from
  the same FAISS index but with different queries, so keep training vs.
  nutrition content distinguishable (e.g. filename or a `nutrition/`
  subfolder). Adding files here changes agent behavior without any code
  change, but requires an app/vectorstore restart to be picked up since the
  index is built once and cached in `app/ai_be/src/api/main.py`.

## Conventions

- Adding a new discipline/program type: extend the `ProgramType` enum in
  `app/ai_be/src/model/client_profile.py`; no other sport-specific branching should be
  needed elsewhere — both agents generalize via the knowledge base and
  profile fields rather than per-sport code paths.
- Keep `REQUIRED_FIELDS`/`NUTRITION_REQUIRED_FIELDS`
  (`app/ai_be/src/model/required_fields.py`) in sync with `ClientProfile`;
  `get_missing_fields`/`get_missing_nutrition_fields` are what gate their
  respective generation calls.
- Both `generate_program` and `generate_nutrition_plan` return a plain
  clarifying-question string (not an exception) when required fields are
  missing — callers should check for that rather than expecting a hard
  failure.
- Nutrition guidance must always be structured into Pre-Exercise,
  During-Exercise, and Post-Exercise sections per the
  `NUTRITION_SYSTEM_PROMPT` rules — don't change that structure without
  updating the prompt.
