# Debate Arena

**AI-vs-AI Debate Service for QuillConnect / Quillography.ai**

Debate Arena is a production-ready backend microservice that powers AI-driven debates within the QuillConnect ecosystem. It enables users to explore complex decisions through structured AI-vs-AI debates, providing thoughtful analysis and actionable recommendations.

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL (or SQLite for local development)
- OpenAI or OpenRouter API key

### Local Setup (No Docker)

```bash
# 1. Clone the repository
git clone https://github.com/AidiJackson/debate-arena.git
cd debate-arena

# 2. Install dependencies
make install
# or: pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your settings (especially LLM_API_KEY)

# 4. Run database migrations
make migrate
# or: alembic upgrade head

# 5. Start the development server
make run
# or: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: **http://localhost:8000**

API Documentation: **http://localhost:8000/docs** (when DEBUG=true)

### Docker Setup

```bash
# 1. Configure environment
cp .env.example .env
# Set your LLM_API_KEY in .env

# 2. Start services
make docker-up
# or: docker-compose up -d
```

The API will be available at: **http://localhost:8000**

---

## 📚 API Examples

### Health Check

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "ok",
  "service": "debate-arena",
  "version": "0.1.0"
}
```

### Run a Debate

```bash
curl -X POST http://localhost:8000/debate/run \
  -H "Content-Type: application/json" \
  -d '{
    "user_ref": "user_test",
    "topic": "Should I offer a 20% discount to close this client?",
    "frame": "business_decision",
    "rounds": 3,
    "target_audience": "client",
    "tone": "balanced",
    "debate_length": "standard"
  }'
```

**Response:**
```json
{
  "session": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "topic": "Should I offer a 20% discount to close this client?",
    "frame": "business_decision",
    "rounds": 3,
    "status": "completed",
    "created_at": "2025-11-12T12:00:00Z"
  },
  "participants": [
    { "side": "advocate", "label": "Advocate" },
    { "side": "skeptic", "label": "Skeptic" }
  ],
  "turns": [
    {
      "id": "turn_id_1",
      "round_number": 1,
      "side": "advocate",
      "role": "opening",
      "content": "Offering a 20% discount could be strategically valuable..."
    }
  ],
  "summary": {
    "winner": "balanced",
    "judge_rationale": "Both sides presented compelling arguments...",
    "key_points_for": [
      "Closes deal immediately",
      "Builds long-term relationship"
    ],
    "key_points_against": [
      "Erodes profit margin",
      "Sets precedent for future negotiations"
    ],
    "recommended_stance": "Consider a smaller discount with additional value...",
    "suggested_lines": [
      "You might say: 'I can offer 10% if we agree to a longer contract...'",
      "Another approach: 'Instead of a discount, let me add these services...'"
    ]
  }
}
```

### Get Debate by ID

```bash
curl http://localhost:8000/debate/{session_id}
```

### Regenerate Summary

```bash
curl -X POST http://localhost:8000/debate/{session_id}/resummarise \
  -H "Content-Type: application/json" \
  -d '{
    "target_audience": "investor",
    "tone": "aggressive"
  }'
```

---

## 🛠️ Tech Stack

- **Language:** Python 3.11
- **Framework:** FastAPI (async, type-annotated)
- **Database:** PostgreSQL / SQLite
- **ORM:** SQLAlchemy 2.x
- **Migrations:** Alembic
- **LLM Integration:** OpenAI / OpenRouter
- **Testing:** pytest, httpx
- **Server:** Uvicorn

---

## 📖 Documentation

- [MVP Scope](./MVP_SCOPE.md) - Feature set and boundaries
- [Architecture](./ARCHITECTURE.md) - System design and components
- [Roadmap](./ROADMAP.md) - Future development phases
- [Framer Integration](./FRAMER_INTEGRATION.md) - Frontend integration guide
- [UI Brief](./UI_BRIEF_FIGMA.md) - Design specifications

---

## 🧪 Testing

```bash
# Run all tests
make test

# Run with coverage
pytest tests/ -v --cov=app --cov-report=term-missing
```

---

## 🔧 Development Commands

```bash
make install       # Install dependencies
make format        # Format code with black and isort
make lint          # Run linters (flake8, ruff)
make test          # Run tests
make run           # Start development server
make migrate       # Run database migrations
make revision      # Create new migration (make revision MSG='description')
make clean         # Remove cache files
```

---

## 🌍 Environment Variables

Key environment variables (see `.env.example` for complete list):

```bash
# Database
DB_URL=postgresql+psycopg2://user:pass@localhost:5432/debate_arena

# LLM Provider
LLM_PROVIDER=openai
LLM_API_KEY=your-api-key-here
LLM_MODEL=gpt-4-turbo-preview
LLM_BASE_URL=https://api.openai.com/v1

# Application
ENV=local
DEBUG=true
LOG_LEVEL=INFO
```

---

## 🏗️ Project Structure

```
debate-arena/
├── app/
│   ├── api/
│   │   ├── routes/         # FastAPI route handlers
│   │   └── deps.py         # Dependency injection
│   ├── core/               # Configuration and logging
│   ├── db/                 # Database setup and session
│   ├── models/             # SQLAlchemy models
│   ├── schemas/            # Pydantic schemas
│   ├── services/           # Business logic (debate engine, LLM client)
│   ├── utils/              # Utilities (time, errors)
│   └── main.py             # FastAPI application
├── alembic/                # Database migrations
├── tests/                  # Test suite
├── Dockerfile              # Container definition
├── docker-compose.yml      # Multi-container setup
├── Makefile                # Development commands
└── requirements.txt        # Python dependencies
```

---

## 🚢 Deployment

The service is containerized and ready for deployment to any container orchestration platform:

- **Docker/Docker Compose:** Included configuration
- **Kubernetes:** Requires K8s manifests (not included in MVP)
- **Cloud Platforms:** Compatible with AWS ECS, GCP Cloud Run, Azure Container Apps

---

## 📝 License

Copyright © 2025 QuillConnect / Quillography.ai

---

## 🤝 Contributing

This is an internal service for the QuillConnect ecosystem. For issues or feature requests, please contact the development team.

---

## 📧 Support

For technical support or questions, please reach out to the QuillConnect engineering team.
