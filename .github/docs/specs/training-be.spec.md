# Backend Spec

## Technology Stack

| Technology | Version / Constraint |
|---|---|
| Python | 3.12+ |
| FastAPI | current (see `requirements.txt`) |
| Uvicorn | current |
| LangChain | `langchain-core`, `langchain-community`, `langchain-openai`, `langchain-text-splitters` |
| FAISS | `faiss-cpu` via `langchain-community` |
| OpenAI API | `text-embedding-3-small` for embeddings; `gpt-*` for chat completions |
| python-dotenv | env var loading from `.env` at startup |
| Pydantic v2 | request/response validation; `model_validator` for imperial→metric conversion |
| pytest | test runner; tests located at `app/ai_be/tests/` |

---

## Requirements

### Functional Requirements

**FR-001**: The application MUST read the knowledge base directory path from the `KNOWLEDGE_BASE_PATH` environment variable.

**FR-002**: If `KNOWLEDGE_BASE_PATH` is not set, the application MUST fall back to the default path `app/ai_be/knowledge/` resolved relative to the running process's working directory.

**FR-003**: The application MUST support a `KNOWLEDGE_SOURCE_TYPE` environment variable that controls where knowledge files are loaded from. The only valid value for this variable is `"local"`. Setting any other value MUST cause the application to raise a configuration error at startup.
> _Gap_: Future source types (e.g. `"s3"`, `"gcs"`) are anticipated but not yet specified. This enum value must be extended when a new source type is added; no other code paths need to branch on it until then.

**FR-004**: When `KNOWLEDGE_SOURCE_TYPE=local`, the application MUST load `.txt` and `.md` files (excluding `README.md` at any depth) from the directory specified by `KNOWLEDGE_BASE_PATH` (or its default) and build the FAISS vectorstore from those files.

**FR-005**: If the configured `KNOWLEDGE_BASE_PATH` does not exist or is not a directory at the time the vectorstore is first built, the application MUST log a warning and continue with an empty vectorstore (returning `None` from `build_vectorstore`). The application MUST NOT crash on startup due to a missing knowledge directory.

**FR-006**: The vectorstore MUST be built lazily — on the first request that requires retrieval — and cached in memory for the lifetime of the process. It is NOT rebuilt on subsequent requests.

**FR-007**: `.env.example` MUST include the following entries so all deployment-required variables are documented:
```
OPENAI_API_KEY=
KNOWLEDGE_BASE_PATH=
KNOWLEDGE_SOURCE_TYPE=local
```

**FR-008**: The `GET /health` endpoint MUST return `{"status": "ok"}`. It MUST NOT trigger vectorstore construction.

**FR-009**: `POST /generate-program` MUST accept a `ClientProfileRequest` body and return a `ProgramResponse` containing the generated training program text, or a clarifying-question string if required fields are missing.

**FR-010**: `POST /generate-nutrition-plan` MUST accept a `NutritionPlanRequest` body (which extends `ClientProfileRequest` with an optional `training_program` string) and return a `NutritionPlanResponse`. If `training_program` is provided it MUST be passed to the nutrition generator to align meal timing with actual sessions.

**FR-011**: `ClientProfileRequest` MUST accept height/weight in either metric (`height_cm`, `weight_kg`) or imperial (`height_ft`, `height_in`, `weight_lb`) units. A Pydantic `model_validator` MUST convert imperial values to metric before the route handler builds a `ClientProfile`. Imperial fields MUST NOT be stored on `ClientProfile`.

**FR-012**: Both generator functions (`generate_program`, `generate_nutrition_plan`) MUST check for missing required fields before making any LLM call. When fields are missing they MUST return a plain clarifying-question string; they MUST NOT raise an exception.

---

### Non-Functional Requirements

**NFR-001**: All configuration values (API keys, paths, source types) MUST be read from environment variables, never hardcoded in source files.

**NFR-002**: The knowledge base path resolution MUST be deterministic given the same environment — the same `KNOWLEDGE_BASE_PATH` value MUST always resolve to the same absolute path regardless of where the process is started from.

**NFR-003**: Business logic MUST reside in `app/ai_be/src/agent/` and `app/ai_be/src/model/`. Route handlers in `app/ai_be/src/api/main.py` MUST remain thin (profile construction + vectorstore retrieval + generator call only).

**NFR-004**: Adding new knowledge files to the configured directory MUST not require a code change; a process restart is sufficient to pick up new content.
