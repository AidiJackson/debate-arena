# Architecture - Debate Arena

**Service:** Debate Arena Backend
**Version:** 0.1.0

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Components](#components)
4. [Data Flow](#data-flow)
5. [Database Schema](#database-schema)
6. [API Design](#api-design)
7. [LLM Integration](#llm-integration)
8. [Error Handling](#error-handling)
9. [Logging & Observability](#logging--observability)
10. [Security Considerations](#security-considerations)

---

## System Overview

Debate Arena is a stateless, API-first microservice built with FastAPI. It orchestrates AI-vs-AI debates using Large Language Models and persists debate data in PostgreSQL.

### Key Characteristics

- **Stateless:** No session state; all context in database
- **Async-first:** FastAPI with async/await patterns
- **Type-safe:** Full type annotations with Pydantic
- **Database-backed:** PostgreSQL for production, SQLite for dev
- **LLM-agnostic:** Abstract interface supports multiple providers

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Client (Framer UI)                      │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/JSON
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Application                       │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Health    │  │    Debate    │  │   Deps &     │      │
│  │   Router    │  │    Router    │  │   Middleware │      │
│  └─────────────┘  └──────────────┘  └──────────────┘      │
└────────────┬────────────────────────────────┬───────────────┘
             │                                │
             ▼                                ▼
┌────────────────────────┐      ┌────────────────────────────┐
│   Database Session     │      │      LLM Client            │
│   (SQLAlchemy)         │      │   (OpenAI/OpenRouter)      │
└────────┬───────────────┘      └────────────┬───────────────┘
         │                                   │
         ▼                                   ▼
┌────────────────────────┐      ┌────────────────────────────┐
│   PostgreSQL           │      │   LLM Provider API         │
│   - debate_sessions    │      │   (GPT-4, etc.)            │
│   - debate_turns       │      │                            │
│   - debate_summaries   │      │                            │
└────────────────────────┘      └────────────────────────────┘
```

---

## Components

### 1. API Layer (`app/api/`)

**Purpose:** Handle HTTP requests, validation, routing

**Components:**
- `routes/health.py` - Health check endpoint
- `routes/debate.py` - Debate CRUD and execution endpoints
- `deps.py` - Dependency injection (DB session, LLM client)

**Responsibilities:**
- Request validation via Pydantic schemas
- Routing to appropriate service layer
- Response formatting
- HTTP status code management
- Exception handling

---

### 2. Core Layer (`app/core/`)

**Purpose:** Configuration and cross-cutting concerns

**Components:**
- `config.py` - Settings management with Pydantic BaseSettings
- `logging.py` - Structured logging setup

**Responsibilities:**
- Load environment variables
- Provide global configuration
- Configure logging levels and formats

---

### 3. Database Layer (`app/db/`)

**Purpose:** Database connectivity and session management

**Components:**
- `base.py` - SQLAlchemy declarative base
- `session.py` - Engine creation and session factory
- `init_db.py` - Database initialization utilities

**Responsibilities:**
- Database connection pooling
- Session lifecycle management
- Health checks

---

### 4. Models Layer (`app/models/`)

**Purpose:** Database schema definitions

**Components:**
- `debate_session.py` - DebateSession model
- `debate_turn.py` - DebateTurn model
- `debate_summary.py` - DebateSummary model

**Relationships:**
- DebateSession ← 1:N → DebateTurn
- DebateSession ← 1:1 → DebateSummary

---

### 5. Schemas Layer (`app/schemas/`)

**Purpose:** Request/response validation and serialization

**Components:**
- `health.py` - Health check schemas
- `debate.py` - Debate-related request/response schemas

**Key Schemas:**
- `DebateRunRequest` - Input validation
- `DebateRunResponse` - Output serialization
- `DebateResummariseRequest` - Resummarize parameters

---

### 6. Services Layer (`app/services/`)

**Purpose:** Business logic and orchestration

**Components:**

#### `llm_client.py` - LLM Provider Abstraction
- Unified interface for LLM calls
- Supports OpenAI and OpenRouter
- JSON parsing utilities
- Error handling

**Methods:**
- `complete(prompt, system_prompt)` → str
- `complete_json(prompt, system_prompt)` → dict

#### `debate_engine.py` - Debate Orchestration
- Generates debate turns via LLM
- Generates judge summary
- Manages debate lifecycle
- Database persistence

**Methods:**
- `run_debate(request, session)` → None
- `regenerate_summary(session, request)` → DebateSummary

---

### 7. Utils Layer (`app/utils/`)

**Purpose:** Shared utilities

**Components:**
- `time.py` - Timezone-aware datetime helpers
- `errors.py` - Custom exception classes

**Custom Exceptions:**
- `DebateArenaException` - Base exception
- `LLMProviderError` - LLM API failures
- `LLMResponseParsingError` - Invalid LLM responses
- `DebateEngineError` - Debate generation failures
- `DebateNotFoundError` - Missing debate sessions

---

## Data Flow

### Debate Run Flow

```
1. Client POST /debate/run
   │
   ▼
2. FastAPI validates request (Pydantic)
   │
   ▼
3. Create DebateSession in DB (status: created)
   │
   ▼
4. DebateEngine.run_debate()
   │
   ├─▶ Update status: running
   │
   ├─▶ Generate debate turns
   │   ├─▶ Build system prompt (frame, tone, audience)
   │   ├─▶ Build user prompt (topic, rounds)
   │   ├─▶ LLMClient.complete_json() → turns data
   │   └─▶ Save DebateTurn records to DB
   │
   ├─▶ Generate summary
   │   ├─▶ Build summary prompt (turns + context)
   │   ├─▶ LLMClient.complete_json() → summary data
   │   └─▶ Save DebateSummary record to DB
   │
   └─▶ Update status: completed
   │
   ▼
5. Build response with session, turns, summary
   │
   ▼
6. Return JSON response to client
```

---

## Database Schema

### `debate_sessions`

| Column          | Type         | Constraints               |
|-----------------|--------------|---------------------------|
| id              | VARCHAR(36)  | PRIMARY KEY (UUID)        |
| user_ref        | VARCHAR(255) | NOT NULL, INDEX           |
| topic           | VARCHAR(2000)| NOT NULL                  |
| frame           | ENUM         | NOT NULL                  |
| rounds          | INTEGER      | NOT NULL, DEFAULT 3       |
| target_audience | ENUM         | NOT NULL, DEFAULT general |
| tone            | ENUM         | NOT NULL, DEFAULT balanced|
| debate_length   | ENUM         | NOT NULL, DEFAULT standard|
| status          | ENUM         | NOT NULL, DEFAULT created |
| created_at      | TIMESTAMP(TZ)| NOT NULL, DEFAULT NOW()   |
| updated_at      | TIMESTAMP(TZ)| NULL, ON UPDATE           |

**Indexes:**
- PRIMARY KEY: `id`
- INDEX: `user_ref`

---

### `debate_turns`

| Column       | Type         | Constraints                    |
|--------------|--------------|--------------------------------|
| id           | VARCHAR(36)  | PRIMARY KEY (UUID)             |
| session_id   | VARCHAR(36)  | FOREIGN KEY → debate_sessions.id, INDEX |
| round_number | INTEGER      | NOT NULL                       |
| side         | ENUM         | NOT NULL (advocate/skeptic)    |
| role         | ENUM         | NOT NULL (opening/rebuttal/closing) |
| content      | TEXT         | NOT NULL                       |
| created_at   | TIMESTAMP(TZ)| NOT NULL, DEFAULT NOW()        |

**Indexes:**
- PRIMARY KEY: `id`
- INDEX: `session_id`
- COMPOSITE INDEX: `(session_id, round_number, side)`

---

### `debate_summaries`

| Column              | Type         | Constraints                    |
|---------------------|--------------|--------------------------------|
| id                  | VARCHAR(36)  | PRIMARY KEY (UUID)             |
| session_id          | VARCHAR(36)  | FOREIGN KEY → debate_sessions.id, UNIQUE |
| winner              | ENUM         | NOT NULL (advocate/skeptic/balanced) |
| judge_rationale     | TEXT         | NOT NULL                       |
| key_points_for      | JSON/JSONB   | NOT NULL                       |
| key_points_against  | JSON/JSONB   | NOT NULL                       |
| recommended_stance  | TEXT         | NOT NULL                       |
| suggested_lines     | JSON/JSONB   | NOT NULL                       |
| created_at          | TIMESTAMP(TZ)| NOT NULL, DEFAULT NOW()        |

**Indexes:**
- PRIMARY KEY: `id`
- UNIQUE INDEX: `session_id`

**Note:** JSON columns use JSONB in PostgreSQL, TEXT+JSON encoding in SQLite

---

## API Design

### REST Principles

- **Resource-oriented:** `/debate` as primary resource
- **HTTP methods:** GET for retrieval, POST for creation/actions
- **Status codes:** 200 (success), 404 (not found), 422 (validation), 500 (error)
- **JSON payloads:** All requests and responses use JSON

### Endpoints

#### `GET /health`
- **Purpose:** Health check
- **Auth:** None
- **Response:** Service metadata

#### `POST /debate/run`
- **Purpose:** Create and execute debate
- **Input:** DebateRunRequest (topic, frame, settings)
- **Output:** DebateRunResponse (session, turns, summary)
- **Side effects:** Creates DB records

#### `GET /debate/{session_id}`
- **Purpose:** Retrieve existing debate
- **Input:** session_id path parameter
- **Output:** DebateRunResponse
- **Side effects:** None

#### `POST /debate/{session_id}/resummarise`
- **Purpose:** Regenerate summary with new parameters
- **Input:** session_id + optional overrides
- **Output:** DebateRunResponse (updated summary)
- **Side effects:** Updates DebateSummary record

---

## LLM Integration

### Provider Abstraction

The `LLMClient` class provides a unified interface:

```python
class LLMClient:
    def __init__(self):
        # Configure based on env vars
        self.provider = settings.LLM_PROVIDER
        self.model = settings.LLM_MODEL
        self.client = OpenAI(...)  # Works for both providers

    async def complete(prompt, system_prompt) -> str:
        # Standard text completion

    async def complete_json(prompt, system_prompt) -> dict:
        # JSON-structured completion with parsing
```

### Prompt Engineering

**System Prompts:**
- Set debate context (frame, tone, audience)
- Define participant roles (advocate, skeptic)
- Specify output format requirements

**User Prompts:**
- Topic and scenario
- Number of rounds
- Explicit JSON schema for responses

**Techniques:**
- Few-shot examples in prompts (implicit via instructions)
- Temperature tuning (0.8 for turns, 0.7 for summary)
- Max tokens limits (4000 for turns, 2000 for summary)

---

## Error Handling

### Exception Hierarchy

```
Exception
└── DebateArenaException (base)
    ├── LLMProviderError (API failures)
    ├── LLMResponseParsingError (invalid JSON)
    ├── DebateEngineError (orchestration failures)
    └── DebateNotFoundError (missing sessions)
```

### Error Handling Strategy

1. **Validation Errors (422):**
   - Pydantic catches at API layer
   - Returns structured error details

2. **LLM Errors (500):**
   - Caught in DebateEngine
   - Session marked as "failed"
   - Error logged with full context
   - Generic error message to client

3. **Database Errors (500):**
   - SQLAlchemy exceptions caught
   - Logged with stack trace
   - Generic error to client

4. **Not Found (404):**
   - Specific message for missing resources
   - No stack trace leaked

---

## Logging & Observability

### Logging

**Library:** Python `logging` module

**Format:**
```
%(asctime)s - %(name)s - %(levelname)s - %(message)s
```

**Levels:**
- **INFO:** Request lifecycle, debate milestones
- **WARNING:** Non-critical issues (e.g., missing API key)
- **ERROR:** Failures requiring attention
- **DEBUG:** Detailed diagnostic info (dev only)

**Key Log Points:**
- API request received
- Debate session created
- LLM calls initiated
- LLM response received
- Debate completed
- Errors and exceptions

### Observability (Future)

For production deployment, consider:
- Structured logging (JSON format)
- Distributed tracing (OpenTelemetry)
- Metrics (Prometheus)
- Application Performance Monitoring (APM)

---

## Security Considerations

### Current Implementation

1. **No Authentication:** Service trusts caller
   - `user_ref` is opaque string
   - Assumes API gateway handles auth

2. **CORS:** Permissive in MVP (`allow_origins=*`)
   - Should be restricted in production

3. **LLM API Keys:** Stored in environment variables
   - Never exposed to clients
   - Rotated regularly (operational practice)

4. **SQL Injection:** Mitigated by SQLAlchemy ORM
   - No raw SQL queries in code

5. **Input Validation:** Pydantic schemas enforce:
   - String length limits
   - Enum constraints
   - Type safety

### Production Recommendations

1. **Add API Gateway:** Kong, AWS API Gateway, etc.
   - Authentication (OAuth2, API keys)
   - Rate limiting
   - Request throttling

2. **Restrict CORS:** Whitelist specific origins

3. **Secrets Management:** Vault, AWS Secrets Manager

4. **Network Security:**
   - Private VPC for database
   - TLS/HTTPS only
   - Certificate management

5. **Audit Logging:** Track all API calls with user identity

---

## Performance Considerations

### Current Performance Profile

- **Debate Generation:** 10-30 seconds (LLM-dependent)
- **Database Queries:** <100ms (indexed lookups)
- **Concurrent Requests:** Limited by LLM API rate limits

### Optimization Opportunities

1. **Caching:** Cache common debates (not in MVP)
2. **Async DB:** Use async SQLAlchemy for better concurrency
3. **Connection Pooling:** Already implemented via SQLAlchemy
4. **LLM Streaming:** Stream tokens for progressive UI updates (future)

---

## Deployment Architecture

### Container Strategy

```
┌──────────────────────────────────────┐
│         Load Balancer / Ingress      │
└────────────────┬─────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
┌───────▼─────┐   ┌───────▼─────┐
│  App Pod 1  │   │  App Pod 2  │
│  (FastAPI)  │   │  (FastAPI)  │
└───────┬─────┘   └───────┬─────┘
        │                 │
        └────────┬────────┘
                 │
        ┌────────▼────────┐
        │   PostgreSQL    │
        │   (RDS/Cloud)   │
        └─────────────────┘
```

### Scaling Considerations

- **Horizontal Scaling:** Stateless design allows multiple replicas
- **Database Scaling:** Read replicas for GET endpoints
- **LLM Scaling:** Provider-managed, rate-limited

---

**Document Status:** Complete
**Last Updated:** 2025-11-12
