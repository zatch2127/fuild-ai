# Enterprise AI Assistant

**Internal AI-Powered Business Operations Assistant**

A production-ready API service that enables employees to query company data, create support tickets, and retrieve sales reports using natural language.

---

## Executive Summary

The Enterprise AI Assistant is an intelligent API service that allows employees to interact with business systems using plain English questions. Instead of navigating multiple dashboards or filing manual requests, employees can ask natural questions like "Who is Sarah Chen?" or "Show me Q2 sales" and receive instant, structured responses.

### Key Benefits

- **Reduces ticket volume** — Employees self-serve common queries
- **Faster response times** — Instant answers vs. waiting for human response
- **Single integration point** — One API for multiple business functions
- **Audit trail** — Full logging of all interactions for compliance
- **Extensible** — New intents and actions can be added without redesign

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Client Request                         │
│                   POST /ask {"question": "..."}             │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Gateway                          │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐   │
│  │ Validation   │  │ Auth/CORS    │  │ Rate Limiting   │   │
│  └─────────────┘  └──────────────┘  └─────────────────┘   │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    AI Engine Layer                           │
│  ┌─────────────────┐  ┌────────────────┐  ┌─────────────┐  │
│  │ Intent          │  │ Entity         │  │ Context     │  │
│  │ Classifier      │  │ Extractor      │  │ Memory      │  │
│  │ (Regex + Rules) │  │ (Pattern Match)│  │ (TTL-based) │  │
│  └────────┬────────┘  └───────┬────────┘  └──────┬──────┘  │
│           │                   │                   │         │
│           └───────────────────┴───────────────────┘         │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                  Business Action Layer                       │
│  ┌───────────────┐  ┌─────────────┐  ┌─────────────────┐   │
│  │ Employee      │  │ Ticket      │  │ Sales           │   │
│  │ Lookup        │  │ Creation    │  │ Reports         │   │
│  └───────────────┘  └─────────────┘  └─────────────────┘   │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                                │
│  ┌───────────────┐  ┌─────────────┐  ┌─────────────────┐   │
│  │ Employee DB   │  │ Tickets DB  │  │ Sales Data      │   │
│  │ (Mock)        │  │ (Mock)      │  │ (Mock)          │   │
│  └───────────────┘  └─────────────┘  └─────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Features

### 1. Natural Language Understanding

The system uses pattern-based intent classification to understand employee requests:

| Intent | Example Queries | Action |
|--------|----------------|--------|
| Employee Lookup | "Who is Sarah Chen?", "Find someone in Engineering" | Returns employee details |
| Create Ticket | "Create urgent ticket about server outage" | Creates support ticket with priority |
| Sales Report | "Show Q2 2026 sales", "What's our revenue?" | Returns quarterly sales data |
| General Query | "What is the vacation policy?" | Returns company policy information |

### 2. Conversation Memory

Unlike stateless APIs, this assistant maintains context within a conversation:

```
Request 1: "Who is Sarah Chen?"
→ Returns Sarah's info, stores conversation_id

Request 2: "What is her email?" (with conversation_id)
→ Resolves "her" to Sarah Chen, returns email
```

- **TTL-based expiration**: Conversations expire after 60 minutes of inactivity
- **Thread-safe**: Supports concurrent requests safely
- **Entity tracking**: Remembers entities mentioned in conversation

### 3. Business Actions

#### Employee Lookup
- Search by full name, first name, or last name
- Search by department
- Returns: name, role, email, phone, location, status

#### Ticket Creation
- Auto-extracts priority from language ("urgent" → critical)
- Auto-assigns department when mentioned
- Returns: ticket ID, title, priority, status

#### Sales Reports
- Quarterly revenue data
- Pipeline metrics
- Conversion rates
- Top performer information

### 4. Audit Logging

Every interaction is logged for compliance and debugging:

```json
{
  "timestamp": "2026-06-24T15:23:38.209530",
  "event_type": "question_processed",
  "conversation_id": "24f6c3d1-4d84-4ef1-baf2-b860f8e0a2a1",
  "details": {
    "intent": "employee_lookup",
    "action": "employee_lookup",
    "response_time_ms": 9.68
  }
}
```

### 5. Monitoring & Metrics

Real-time operational metrics:

- Request volume and latency
- Error rates
- Intent distribution
- Active conversation count

---

## API Reference

### Base URL
```
http://localhost:8000
```

### Endpoints

#### `POST /ask` — Main Query Endpoint

**Request:**
```json
{
  "question": "Who is Sarah Chen?",
  "conversation_id": "optional-uuid-for-follow-up"
}
```

**Response (200):**
```json
{
  "answer": "Here's the information for Sarah Chen:\n- Department: Engineering\n- Role: Senior Software Engineer\n...",
  "action": {
    "action_taken": "employee_lookup",
    "details": {
      "type": "employee_info",
      "data": {
        "id": "EMP001",
        "name": "Sarah Chen",
        "department": "Engineering",
        "role": "Senior Software Engineer",
        "email": "sarah.chen@company.com",
        "phone": "+1-555-0101",
        "location": "San Francisco, CA",
        "status": "active"
      }
    }
  },
  "conversation_id": "24f6c3d1-4d84-4ef1-baf2-b860f8e0a2a1"
}
```

**Error Responses:**

| Status | Condition | Response |
|--------|-----------|----------|
| 400 | Empty question | `{"error": "Question cannot be empty"}` |
| 404 | Conversation not found | `{"error": "Conversation not found"}` |
| 422 | Invalid input type | Field-level validation errors |
| 500 | Internal error | `{"error": "Internal server error"}` |

#### `GET /health` — Health Check

```json
{
  "status": "healthy",
  "service": "enterprise-assistant",
  "active_conversations": 5
}
```

#### `GET /metrics` — Operational Metrics

```json
{
  "total_requests": 150,
  "total_errors": 3,
  "total_conversations": 45,
  "avg_response_time_ms": 12.5,
  "intent_distribution": {
    "employee_lookup": 80,
    "create_ticket": 35,
    "sales_report": 30,
    "general": 5
  },
  "action_distribution": {
    "employee_lookup": 80,
    "create_ticket": 35,
    "sales_report": 30
  }
}
```

#### `GET /audit` — Audit Log

Returns recent system events (default: last 50).

#### `DELETE /conversations/{id}` — Delete Conversation

Manually expire a conversation before TTL.

---

## Quick Start

### Prerequisites

- Python 3.9+
- pip

### Installation

```bash
cd enterprise-assistant
pip install -r requirements.txt
```

### Run Server

```bash
python main.py
```

Server starts at `http://localhost:8000`

Interactive API docs available at `http://localhost:8000/docs`

### Test Endpoints

```bash
# Health check
curl http://localhost:8000/health

# Ask a question
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Who is Sarah Chen?"}'

# Create a ticket
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Create urgent ticket about login failures"}'

# Get sales report
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Show Q2 2026 sales report"}'

# Get metrics
curl http://localhost:8000/metrics
```

---

## Test Scenarios

### Normal Business Query

**Input:**
```json
{"question": "Who is Sarah Chen?"}
```

**Output:**
```
Here's the information for Sarah Chen:
- Department: Engineering
- Role: Senior Software Engineer
- Email: sarah.chen@company.com
- Phone: +1-555-0101
- Location: San Francisco, CA
- Status: active
```

### Challenging Query (Ambiguous + Action)

**Input:**
```json
{"question": "Create urgent ticket about server not working"}
```

**Output:**
```
Ticket created successfully!
- Ticket ID: TKT-1004
- Title: server not working
- Priority: critical
- Status: open
- Department: General
```

**What happened:**
- Parsed intent: "create ticket"
- Extracted priority: "urgent" → critical
- Extracted title: "server not working"
- Created ticket in system

### Conversation Continuity

**Request 1:**
```json
{"question": "Who is Sarah Chen?"}
```

**Request 2:**
```json
{"question": "What is her email?", "conversation_id": "<id-from-request-1>"}
```

**Output:**
```
Here's the information for Sarah Chen:
- Email: sarah.chen@company.com
...
```

---

## Technical Decisions

### Why Pattern Matching Over LLM?

| Factor | Pattern Matching | LLM API |
|--------|------------------|---------|
| Latency | < 15ms | 500-2000ms |
| Cost | $0 | $0.01-0.10/query |
| Reliability | 100% | Depends on provider |
| Privacy | Data stays on-prem | Data sent to external API |
| Accuracy | High for known intents | High for open-ended |

**Decision:** Pattern matching for known business intents. LLM integration planned for Phase 2 for open-ended queries.

### Why In-Memory Storage?

- **Phase 1:** In-memory with TTL for fast iteration
- **Phase 2:** Redis for distributed sessions
- **Phase 3:** PostgreSQL for permanent audit trail

### Conversation Memory Design

- **Entity extraction:** Identifies and stores entities (employees, tickets, etc.)
- **Pronoun resolution:** Resolves "he/she/they/their" to last-mentioned entity
- **TTL expiration:** 60-minute sliding window prevents memory leaks
- **Thread-safe:** Lock-based access for concurrent requests

---

## Monitoring & Observability

### Audit Log Events

| Event Type | Description |
|------------|-------------|
| `service_started` | Server initialization |
| `question_received` | Incoming request logged |
| `question_processed` | Request completed successfully |
| `validation_error` | Input validation failed |
| `processing_error` | Runtime error during processing |
| `conversation_deleted` | Manual conversation cleanup |
| `http_error` | HTTP error response sent |

### Metrics Dashboard

Use `GET /metrics` to build dashboards in:
- Grafana
- Datadog
- Custom internal tools

---

## Security Considerations

### Current (Phase 1)

- CORS configured for internal origins
- Input validation on all endpoints
- No secrets in codebase

### Planned (Phase 2)

- JWT authentication
- Role-based access control (RBAC)
- Rate limiting per user/department
- PII masking in logs
- Encrypted conversation storage

---

## Deployment

### Local Development

```bash
python main.py
# Server runs at http://localhost:8000
```

### Docker (Planned)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

### Kubernetes (Planned)

- Deployment with 2 replicas
- Service with load balancing
- ConfigMap for environment variables
- Secrets for API keys (Phase 2)

---

## Roadmap

### Phase 1 (Current)
- [x] Intent classification
- [x] Entity extraction
- [x] Business actions (lookup, ticket, report)
- [x] Conversation memory
- [x] Audit logging
- [x] Metrics endpoint

### Phase 2 (Q3 2026)
- [ ] LLM integration for open-ended queries
- [ ] RAG for document retrieval
- [ ] Authentication (JWT)
- [ ] Rate limiting
- [ ] Redis for distributed memory

### Phase 3 (Q4 2026)
- [ ] Database persistence (PostgreSQL)
- [ ] Slack/Teams integration
- [ ] Email notification triggers
- [ ] Workflow automation
- [ ] Multi-language support

---

## Team Contacts

| Role | Contact |
|------|---------|
| Engineering Lead | [Your Name] |
| Product Owner | [Product Team] |
| DevOps | [Platform Team] |
| Security | [Security Team] |

---

## License

Internal use only. Not for distribution.
