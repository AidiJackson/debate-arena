# Framer Integration Guide - Debate Arena

**Backend Service:** Debate Arena API
**Frontend Framework:** Framer
**Integration Type:** REST API over HTTP/JSON

---

## Overview

This document provides guidance for integrating the Debate Arena backend with a Framer-based frontend. It includes API endpoints, request/response formats, and example JavaScript code for common workflows.

---

## API Base URL

**Local Development:**
```
http://localhost:8000
```

**Production (Placeholder):**
```
https://api.debate-arena.quillography.ai
```

Replace with actual production URL when deployed.

---

## Authentication

**MVP:** No authentication required from frontend.

The `user_ref` field in requests should be populated with the authenticated user's ID from the parent QuillConnect application. The frontend should obtain this from QuillConnect's auth system.

**Example:**
```javascript
// Assume user ID is available from QuillConnect auth
const userId = getCurrentUserId(); // e.g., "user_abc123"
```

---

## Core Integration Workflow

### Step 1: User Fills Debate Form

User provides:
- Topic/scenario (text input)
- Frame (dropdown: business_decision, negotiation, email_response, general_fun)
- Rounds (slider: 1-5, default 3)
- Target audience (dropdown: client, partner, investor, general)
- Tone (dropdown: calm, balanced, aggressive)
- Debate length (toggle: short, standard)

### Step 2: Submit to API

Call `POST /debate/run` with form data.

### Step 3: Display Results

Render:
- Debate transcript (turns)
- Summary section
- Suggested lines (copy-to-clipboard)

---

## API Endpoints

### 1. Health Check

**Endpoint:** `GET /health`

**Purpose:** Verify API is available

**Example Request:**
```javascript
const checkHealth = async () => {
  const response = await fetch('http://localhost:8000/health');
  const data = await response.json();
  console.log(data);
  // { status: "ok", service: "debate-arena", version: "0.1.0" }
};
```

---

### 2. Run Debate

**Endpoint:** `POST /debate/run`

**Purpose:** Create and execute a new debate

**Request Body:**
```json
{
  "user_ref": "user_abc123",
  "topic": "Should I offer a 20% discount to close this client?",
  "frame": "business_decision",
  "rounds": 3,
  "target_audience": "client",
  "tone": "balanced",
  "debate_length": "standard"
}
```

**Response:** See [Response Format](#response-format) below

**Example Code:**
```javascript
const runDebate = async (formData) => {
  const payload = {
    user_ref: getCurrentUserId(), // From QuillConnect auth
    topic: formData.topic,
    frame: formData.frame,
    rounds: parseInt(formData.rounds),
    target_audience: formData.targetAudience,
    tone: formData.tone,
    debate_length: formData.debateLength,
  };

  try {
    const response = await fetch('http://localhost:8000/debate/run', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }

    const data = await response.json();
    return data; // Full debate response
  } catch (error) {
    console.error('Failed to run debate:', error);
    throw error;
  }
};
```

---

### 3. Get Debate by ID

**Endpoint:** `GET /debate/{session_id}`

**Purpose:** Retrieve a previously created debate

**Example Code:**
```javascript
const getDebate = async (sessionId) => {
  try {
    const response = await fetch(`http://localhost:8000/debate/${sessionId}`);

    if (!response.ok) {
      if (response.status === 404) {
        throw new Error('Debate not found');
      }
      throw new Error(`API error: ${response.status}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Failed to fetch debate:', error);
    throw error;
  }
};
```

---

### 4. Regenerate Summary

**Endpoint:** `POST /debate/{session_id}/resummarise`

**Purpose:** Generate a new summary with different parameters

**Request Body (Optional Overrides):**
```json
{
  "target_audience": "investor",
  "tone": "aggressive"
}
```

**Example Code:**
```javascript
const regenerateSummary = async (sessionId, overrides) => {
  const payload = {};
  if (overrides.targetAudience) {
    payload.target_audience = overrides.targetAudience;
  }
  if (overrides.tone) {
    payload.tone = overrides.tone;
  }

  try {
    const response = await fetch(
      `http://localhost:8000/debate/${sessionId}/resummarise`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      }
    );

    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Failed to regenerate summary:', error);
    throw error;
  }
};
```

---

## Response Format

### Complete Debate Response

```typescript
interface DebateResponse {
  session: {
    id: string;
    topic: string;
    frame: string;
    rounds: number;
    target_audience: string;
    tone: string;
    debate_length: string;
    status: string; // "completed", "failed", etc.
    created_at: string; // ISO 8601 timestamp
  };
  participants: Array<{
    side: "advocate" | "skeptic";
    label: string;
  }>;
  turns: Array<{
    id: string;
    round_number: number;
    side: "advocate" | "skeptic";
    role: "opening" | "rebuttal" | "closing";
    content: string;
  }>;
  summary: {
    winner: "advocate" | "skeptic" | "balanced";
    judge_rationale: string;
    key_points_for: string[];
    key_points_against: string[];
    recommended_stance: string;
    suggested_lines: string[];
  };
}
```

---

## UI Component Examples

### Loading State

```javascript
const DebateForm = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [debate, setDebate] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (formData) => {
    setIsLoading(true);
    setError(null);

    try {
      const result = await runDebate(formData);
      setDebate(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return <LoadingSpinner message="Generating your debate..." />;
  }

  if (error) {
    return <ErrorMessage error={error} />;
  }

  if (debate) {
    return <DebateResults debate={debate} />;
  }

  return <DebateFormInputs onSubmit={handleSubmit} />;
};
```

---

### Rendering Debate Turns

```javascript
const DebateTranscript = ({ turns }) => {
  return (
    <div className="debate-transcript">
      {turns.map((turn) => (
        <div
          key={turn.id}
          className={`debate-turn ${turn.side}`}
          data-round={turn.round_number}
        >
          <div className="turn-header">
            <span className="side-label">
              {turn.side === 'advocate' ? '👍' : '👎'}{' '}
              {turn.side.charAt(0).toUpperCase() + turn.side.slice(1)}
            </span>
            <span className="round-label">
              Round {turn.round_number} - {turn.role}
            </span>
          </div>
          <div className="turn-content">
            <p>{turn.content}</p>
          </div>
        </div>
      ))}
    </div>
  );
};
```

---

### Rendering Summary

```javascript
const DebateSummary = ({ summary }) => {
  return (
    <div className="debate-summary">
      <h2>Judge's Decision</h2>

      <div className="winner-badge">
        Winner: <strong>{summary.winner}</strong>
      </div>

      <div className="rationale">
        <h3>Rationale</h3>
        <p>{summary.judge_rationale}</p>
      </div>

      <div className="key-points">
        <div className="points-for">
          <h3>Key Points For</h3>
          <ul>
            {summary.key_points_for.map((point, idx) => (
              <li key={idx}>{point}</li>
            ))}
          </ul>
        </div>

        <div className="points-against">
          <h3>Key Points Against</h3>
          <ul>
            {summary.key_points_against.map((point, idx) => (
              <li key={idx}>{point}</li>
            ))}
          </ul>
        </div>
      </div>

      <div className="recommended-stance">
        <h3>Recommended Stance</h3>
        <p>{summary.recommended_stance}</p>
      </div>

      <div className="suggested-lines">
        <h3>Suggested Lines</h3>
        {summary.suggested_lines.map((line, idx) => (
          <div key={idx} className="suggested-line">
            <p>{line}</p>
            <button onClick={() => copyToClipboard(line)}>
              Copy
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
```

---

### Copy to Clipboard Utility

```javascript
const copyToClipboard = (text) => {
  navigator.clipboard.writeText(text).then(
    () => {
      // Show success toast
      console.log('Copied to clipboard!');
    },
    (err) => {
      console.error('Failed to copy:', err);
    }
  );
};
```

---

## Error Handling

### HTTP Status Codes

| Code | Meaning                | Action                                    |
|------|------------------------|-------------------------------------------|
| 200  | Success                | Display results                           |
| 404  | Debate not found       | Show "Debate not found" message           |
| 422  | Validation error       | Display validation errors to user         |
| 500  | Server error           | Show generic error, suggest retry         |

### Error Display Example

```javascript
const ErrorMessage = ({ error }) => {
  return (
    <div className="error-message">
      <h3>Oops! Something went wrong</h3>
      <p>{error}</p>
      <button onClick={() => window.location.reload()}>
        Try Again
      </button>
    </div>
  );
};
```

---

## Best Practices

### 1. Loading States

- Show spinner/skeleton during debate generation
- Display estimated wait time (~10-30 seconds)
- Disable form submission while loading
- Consider showing progress messages

### 2. Error Recovery

- Retry failed requests (with exponential backoff)
- Store form data locally to prevent loss
- Provide clear error messages
- Offer support contact for persistent errors

### 3. Performance

- Cache debate results locally (sessionStorage)
- Debounce form inputs
- Lazy-load debate results for long transcripts
- Use pagination for debate history

### 4. User Experience

- Auto-save draft debates
- Allow saving/bookmarking favorites
- Provide sharing links (if public debates enabled)
- Show debate history in user profile

### 5. Accessibility

- Proper ARIA labels on forms
- Keyboard navigation support
- Screen reader announcements for dynamic content
- High contrast mode support

---

## Example: Complete Integration Flow

```javascript
// Complete debate flow in a Framer component
export const DebateArena = () => {
  const [state, setState] = useState('form'); // 'form', 'loading', 'results', 'error'
  const [debate, setDebate] = useState(null);
  const [error, setError] = useState(null);

  const handleFormSubmit = async (formData) => {
    setState('loading');

    try {
      const payload = {
        user_ref: getCurrentUserId(),
        topic: formData.topic,
        frame: formData.frame,
        rounds: formData.rounds,
        target_audience: formData.targetAudience,
        tone: formData.tone,
        debate_length: formData.debateLength,
      };

      const response = await fetch('http://localhost:8000/debate/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        throw new Error('Failed to generate debate');
      }

      const data = await response.json();
      setDebate(data);
      setState('results');
    } catch (err) {
      setError(err.message);
      setState('error');
    }
  };

  const resetForm = () => {
    setState('form');
    setDebate(null);
    setError(null);
  };

  return (
    <div className="debate-arena">
      {state === 'form' && (
        <DebateFormInputs onSubmit={handleFormSubmit} />
      )}

      {state === 'loading' && (
        <LoadingState message="AI is debating your scenario..." />
      )}

      {state === 'results' && (
        <DebateResults debate={debate} onReset={resetForm} />
      )}

      {state === 'error' && (
        <ErrorState error={error} onRetry={resetForm} />
      )}
    </div>
  );
};
```

---

## Testing Integration

### 1. Test Health Endpoint

```bash
curl http://localhost:8000/health
```

Should return:
```json
{
  "status": "ok",
  "service": "debate-arena",
  "version": "0.1.0"
}
```

### 2. Test Debate Creation

```bash
curl -X POST http://localhost:8000/debate/run \
  -H "Content-Type: application/json" \
  -d '{
    "user_ref": "test_user",
    "topic": "Test topic",
    "frame": "general_fun",
    "rounds": 2,
    "target_audience": "general",
    "tone": "balanced",
    "debate_length": "short"
  }'
```

---

## Support & Troubleshooting

### Common Issues

**1. CORS Errors**
- Ensure API is configured with correct CORS origins
- Check browser console for specific CORS error
- Contact backend team to whitelist Framer domain

**2. Timeout Errors**
- Debates can take 10-30 seconds
- Increase fetch timeout if needed
- Implement retry logic

**3. Validation Errors**
- Check request payload matches schema
- Ensure all required fields are present
- Verify enum values (frame, tone, etc.) are valid

---

## Contact

For integration support or API issues, contact:
- **Backend Team:** [backend@quillography.ai]
- **Documentation:** This file + [ARCHITECTURE.md](./ARCHITECTURE.md)
- **API Docs:** `http://localhost:8000/docs` (when DEBUG=true)

---

**Document Status:** Complete
**Last Updated:** 2025-11-12
