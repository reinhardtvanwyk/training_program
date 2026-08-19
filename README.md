# Training Program Creator

An API-based coaching assistant that generates personalized, week-by-week
training programs and matching nutrition plans from a client profile,
grounded in research and coaching methodology you provide.

## How it works

1. Drop your research papers, coaching methodology notes, and nutrition
   guidelines into `knowledge/` as `.txt` or `.md` files.
2. On first request, those files are chunked, embedded, and loaded into an
   in-memory FAISS index (`src/agent/knowledge_base.py`), shared by both
   agents below.
3. **Training program**: a client's intake data
   (`src/model/client_profile.py`) is validated for required fields, then
   combined with the most relevant knowledge chunks and a coaching system
   prompt (`src/agent/system_prompt.py`) to generate a program via
   `src/agent/program_generator.py`. Exposed as `POST /generate-program`.
4. **Nutrition plan**: once the client's physical assessment (height,
   weight, planned training intensity) and program type are known, a
   pre/during/post-exercise nutrition plan tailored to that program type and
   intensity is generated (`src/agent/nutrition_generator.py`), optionally
   aligned to a previously generated training program's session schedule.
   Exposed as a separate `POST /generate-nutrition-plan` endpoint.

This mirrors the RAG pattern used in `agents/triathlon-assistant` (a sibling
project in this monorepo), generalized to support multiple program types
(strength, running, cycling, triathlon, general fitness) instead of a single
sport.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your OPENAI_API_KEY
```

## Running

```bash
source .venv/bin/activate
uvicorn src.api.main:app --reload
```

Then:

```bash
curl -X POST http://127.0.0.1:8000/generate-program \
  -H "Content-Type: application/json" \
  -d '{"program_type": "running", "goal_date": "2025-10-01", "experience_level": "Intermediate", "weekly_hours": 6}'
```

```bash
curl -X POST http://127.0.0.1:8000/generate-nutrition-plan \
  -H "Content-Type: application/json" \
  -d '{"program_type": "running", "height_cm": 178, "weight_kg": 72, "planned_intensity": "high"}'
```

Height/weight accept either metric (`height_cm`/`weight_kg`) or imperial
(`height_ft`/`height_in`/`weight_lb`) input — imperial is converted to
metric internally so agents and the underlying research stay consistent in
metric units.

### Generating a full plan in one command

`scripts/generate_full_plan.py` calls `/generate-program` then feeds its
output into `/generate-nutrition-plan` (via `training_program`) so nutrition
timing aligns with the actual training sessions, and prints both:

```bash
source .venv/bin/activate
python scripts/generate_full_plan.py \
  --program-type running --goal-date 2025-10-01 \
  --experience-level Intermediate --weekly-hours 6 \
  --height-ft 5 --height-in 10 --weight-lb 180 \
  --planned-intensity moderate
```

Run `python scripts/generate_full_plan.py --help` for all options, including
`--output` to save the combined result as JSON.

## Testing

```bash
source .venv/bin/activate
python -m pytest tests/
```

Run a single test:

```bash
python -m pytest tests/test_program_generator.py::test_generate_program_asks_for_missing_fields
```
