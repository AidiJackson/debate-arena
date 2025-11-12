# MVP Scope - Debate Arena

**Version:** 0.1.0
**Status:** ✅ Implemented

---

## Overview

The Debate Arena MVP provides a focused, production-ready service for AI-vs-AI debates within the QuillConnect ecosystem. This document defines what IS and IS NOT included in the MVP release.

---

## ✅ In Scope for MVP

### Core Features

#### 1. AI-vs-AI Debates
- **Two-sided debates** with fixed roles:
  - **Advocate:** Argues in favor of a proposition
  - **Skeptic:** Argues against a proposition
- **Structured rounds:**
  - Round 1: Opening statements
  - Round 2: Rebuttals
  - Round 3: Closing arguments
- **Configurable rounds:** 1-5 rounds per debate
- **Debate length:** Short or Standard response lengths

#### 2. Debate Frames & Contexts
Four debate frames for different scenarios:
- `business_decision` - Business and strategic decisions
- `negotiation` - Negotiation scenarios
- `email_response` - Email drafting and response scenarios
- `general_fun` - General exploration and learning

#### 3. Audience & Tone Customization
- **Target audiences:** client, partner, investor, general
- **Tone settings:** calm, balanced, aggressive
- Influences both debate style and summary recommendations

#### 4. Judge Summary & Analysis
After debate completion, an AI judge provides:
- **Winner determination:** advocate, skeptic, or balanced
- **Judge rationale:** 2-3 paragraph explanation of decision
- **Key points for:** Bullet points supporting advocate position
- **Key points against:** Bullet points supporting skeptic position
- **Recommended stance:** What the user should do based on debate
- **Suggested lines:** 3-5 reusable phrases the user can employ

#### 5. API Endpoints

##### Health Check
- `GET /health` - Service health and version information

##### Run Debate
- `POST /debate/run` - Create and execute complete debate
  - Accepts: topic, frame, rounds, audience, tone, length
  - Returns: Complete debate with all turns and summary

##### Get Debate
- `GET /debate/{session_id}` - Retrieve existing debate by ID
  - Returns: Full debate session with all data

##### Resummarize Debate
- `POST /debate/{session_id}/resummarise` - Regenerate summary with new parameters
  - Accepts: Optional target_audience and tone overrides
  - Returns: Updated debate with new summary

#### 6. Data Persistence
- All debates stored in database
- Session metadata tracked (user_ref, topic, status, timestamps)
- Full turn history preserved
- Summaries versioned (latest replaces previous on resummarize)

#### 7. LLM Provider Abstraction
- Support for multiple LLM providers:
  - OpenAI (primary)
  - OpenRouter (alternative)
- Configurable via environment variables
- Easy to extend to additional providers

#### 8. Production-Ready Infrastructure
- **Database:** PostgreSQL (prod) and SQLite (dev)
- **Migrations:** Alembic for schema versioning
- **Configuration:** Environment-based with Pydantic
- **Logging:** Structured application logging
- **Testing:** Comprehensive pytest suite with mocks
- **Containerization:** Docker and docker-compose
- **Documentation:** Complete API and developer docs

---

## ❌ Out of Scope for MVP

### Not Included in This Release

#### 1. User-vs-User Debates
- No support for human participants debating each other
- All debates are AI-vs-AI only
- **Planned for:** Phase 3 (Roadmap)

#### 2. User-vs-AI Debates
- Users cannot participate directly in debates
- Users only observe AI-vs-AI debates
- **Planned for:** Phase 2 (Roadmap)

#### 3. Real-Time / WebSocket Support
- No real-time streaming of debate turns
- Debates are fully generated before response
- No live updates or progressive delivery
- **Planned for:** Phase 3 (Roadmap)

#### 4. Multi-Turn User Interaction
- Users cannot ask follow-up questions mid-debate
- No conversational refinement of debate
- Single request → complete response model
- **Planned for:** Phase 2 (Roadmap)

#### 5. Analytics & Insights Endpoints
- No aggregated analytics across debates
- No user statistics or trending topics
- No debate quality metrics or scoring
- **Planned for:** Phase 2 (Roadmap)

#### 6. Advanced Debate Features
- No multi-party debates (>2 sides)
- No custom participant personas
- No debate moderation or intervention
- No branching debate paths
- **Planned for:** Future phases

#### 7. Authentication & Authorization
- No built-in user authentication
- Relies on parent application (QuillConnect) for user identity
- `user_ref` is an opaque string from caller
- **Integration:** Handled at API gateway / parent app layer

#### 8. Rate Limiting & Quotas
- No per-user rate limiting
- No debate quota enforcement
- Assumes infrastructure-level rate limiting
- **Integration:** Handled at API gateway / load balancer

#### 9. Advanced LLM Features
- No fine-tuned models for debate
- No custom prompt templates per user
- No debate style learning from feedback
- **Planned for:** Future phases

#### 10. UI / Frontend
- This is a **backend service only**
- No web interface included
- Frontend integration via Framer (separate project)
- See [FRAMER_INTEGRATION.md](./FRAMER_INTEGRATION.md)

---

## MVP Success Criteria

The MVP is considered successful if:

1. ✅ API endpoints respond correctly with valid data
2. ✅ Debates generate coherent, relevant arguments
3. ✅ Summaries provide actionable insights
4. ✅ All tests pass with >80% coverage
5. ✅ Service can be deployed via Docker
6. ✅ Database migrations work correctly
7. ✅ Documentation is complete and accurate
8. ✅ Framer frontend can successfully integrate

---

## Assumptions

1. **LLM Availability:** OpenAI or OpenRouter API is accessible
2. **Network:** Stable internet connection for LLM calls
3. **Parent App:** QuillConnect handles user management
4. **Infrastructure:** Deployment platform provides:
   - Container runtime
   - PostgreSQL database
   - Environment variable management
   - Basic observability (logs)

---

## Known Limitations

1. **Debate Duration:** Full debate generation takes 10-30 seconds depending on LLM speed
2. **Concurrent Debates:** No built-in concurrency limiting; relies on infrastructure
3. **LLM Costs:** Each debate makes 2 LLM API calls (turns + summary)
4. **Error Handling:** LLM failures result in session marked as "failed"
5. **Data Retention:** No automatic cleanup of old debates

---

## Next Steps

After MVP validation:
- Gather user feedback on debate quality
- Measure LLM cost per debate
- Identify most popular frames and topics
- Plan Phase 2 features (see [ROADMAP.md](./ROADMAP.md))

---

**Document Status:** Complete
**Last Updated:** 2025-11-12
