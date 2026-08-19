# Architecture

```mermaid
graph TB
    subgraph Client["Browser"]
        UI["Next.js UI\n(React Components)"]
    end

    subgraph NextJS["Next.js Application"]
        SC["Server Components\n& Route Handlers"]
        TQ["TanStack Query\n(AI streaming / data fetching)"]
        Auth["Auth Layer\n(NextAuth / middleware)"]
        DB["Database Client\n(Prisma / Drizzle)"]
    end

    subgraph PythonAPI["Python API (FastAPI)"]
        HP["POST /generate-program"]
        HN["POST /generate-nutrition-plan"]
        KB["Knowledge Base\n(FAISS vectorstore)"]
        PG["program_generator.py"]
        NG["nutrition_generator.py"]
        SP["system_prompt.py\nnutrition_system_prompt.py"]
    end

    subgraph Model["Model Layer"]
        CP["ClientProfile\n(dataclass)"]
        RF["required_fields.py"]
        UT["units.py\n(imperial → metric)"]
    end

    subgraph AI["AI Provider"]
        LLM["OpenAI / GitHub Copilot\n(chat completions)"]
        EMB["Embeddings API\n(vectorstore build)"]
    end

    subgraph Storage["Persistence"]
        DBStore[("Database\n(user data / saved plans)")]
        KDir["knowledge/ directory\n(.txt / .md files)"]
    end

    UI <-->|"user interactions"| TQ
    TQ <-->|"streaming / REST"| SC
    SC --- Auth
    SC --- DB
    DB <--> DBStore
    Auth <-->|"session / JWT"| DBStore

    SC -->|"HTTP POST\n(ClientProfile JSON)"| HP
    SC -->|"HTTP POST\n(ClientProfile + program)"| HN

    HP --> CP
    HN --> CP
    CP --- RF
    CP --- UT

    HP --> KB
    HN --> KB
    KB -->|"top-k chunks"| PG
    KB -->|"top-k chunks"| NG

    PG --- SP
    NG --- SP
    PG -->|"prompt + context"| LLM
    NG -->|"prompt + context"| LLM

    LLM -->|"generated plan"| PG
    LLM -->|"generated plan"| NG

    KB <-->|"embed chunks"| EMB
    KDir -->|"load on startup"| KB
```
