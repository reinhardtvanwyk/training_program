# Frontend Spec

## Technology Stack

| Technology | Version / Constraint |
|---|---|
| Next.js | 14+ (App Router) |
| React | 18+ |
| TypeScript | 5+ |
| TanStack Query | v5 (`@tanstack/react-query`) — server state, AI response streaming |
| NextAuth.js | v5 — authentication; session handled in Next.js Route Handlers (no separate auth service) |
| Material UI (MUI) | v6+ (`@mui/material`, `@mui/icons-material`, `@emotion/react`, `@emotion/styled`) |
| Drizzle ORM | latest — SQLite dialect; schema and migrations in `app/fe/src/db/` |
| better-sqlite3 | latest — SQLite driver for Drizzle in Next.js server context |
| Node.js | 20 LTS+ |

---

## Requirements

### Functional Requirements

**FR-001**: The application MUST be built with the Next.js App Router. Page and API logic MUST use the `app/` directory convention.

**FR-001a**: The root route (`/`) MUST render a centered landing page containing:
- An application title or logo
- A single `TextField` (MUI) acting as a search/prompt bar with the placeholder text `"What can I do for you today?"`
- A submit button or Enter-key handler

**FR-001b**: When the user submits the search bar, the prompt text MUST be sent to the FastAPI backend via `POST /generate-program`. While awaiting the response the UI MUST display a loading indicator. The response text MUST be displayed below the search bar on the same page.

**FR-001c**: All UI components MUST use Material UI (MUI) primitives. Tailwind CSS MUST NOT be used. Global baseline styles MUST be applied via MUI's `CssBaseline` component in the root layout.

**FR-002**: Authentication MUST be handled within Next.js Route Handlers using NextAuth.js. A separate authentication backend service MUST NOT be required.

**FR-003**: Database lookups (e.g. saving and retrieving generated plans) MUST be performed in Next.js Server Components or Route Handlers, never in client components. All database access MUST go through Drizzle ORM using the SQLite dialect.

**FR-003a**: The Drizzle schema MUST be defined in `app/fe/src/db/schema.ts`. Migrations MUST be generated via `drizzle-kit` and stored in `app/fe/drizzle/` so the schema is version-controlled.

**FR-003b**: A singleton Drizzle client instance MUST be created in `app/fe/src/db/index.ts` and imported by Server Components and Route Handlers. It MUST NOT be instantiated in client components.

**FR-004**: The frontend MUST call the Python FastAPI backend (`app/ai_be`) for plan generation via the following endpoints, with the exact field names defined in the BE spec:

| Action | Method | Path | Key request fields |
|---|---|---|---|
| Generate training program | `POST` | `/generate-program` | `ClientProfileRequest` fields |
| Generate nutrition plan | `POST` | `/generate-nutrition-plan` | `NutritionPlanRequest` fields (extends `ClientProfileRequest` + optional `training_program`) |

**FR-005**: TanStack Query MUST be used to manage the lifecycle of requests to the FastAPI backend (loading state, error state, caching, and refetch behaviour).

**FR-006**: The UI MUST allow a user to submit height and weight in either metric or imperial units. The conversion to metric MUST be performed by the FastAPI backend (per BE FR-011); the frontend MUST pass the raw user input in the appropriate fields (`height_cm`/`weight_kg` OR `height_ft`/`height_in`/`weight_lb`).

**FR-007**: When the FastAPI backend returns a clarifying-question string instead of a generated plan (missing required fields), the UI MUST display that string to the user and allow them to supply the missing information.

**FR-008**: The `GET /health` endpoint on the FastAPI backend MAY be polled by the frontend to surface API availability status to the user.

---

### Non-Functional Requirements

**NFR-001**: The FastAPI backend base URL MUST be configurable via a Next.js environment variable (e.g. `NEXT_PUBLIC_API_BASE_URL` for client components, or a server-only variable for Route Handlers). It MUST NOT be hardcoded.

**NFR-002**: Authentication secrets and database connection strings MUST be stored in server-only environment variables and MUST NOT be exposed to the browser bundle.

**NFR-003**: Next.js Route Handlers that proxy requests to the FastAPI backend MUST forward only the fields defined in the BE spec request schemas — they MUST NOT forward raw request bodies without validation.
