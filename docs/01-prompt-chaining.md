# Pattern 01: Prompt Chaining

**Category:** Workflow — high control, developer defines every step
**File:** `patterns/p01_chaining/chain.py`
**Endpoint:** `POST /chain`

---

## What it does

Takes raw meeting notes and runs them through a **fixed 3-step pipeline** to produce a sales proposal.
Each LLM call's output is the next call's input. The chain is fully deterministic; the developer
controls every link.

---

## When to use

- You can enumerate all steps in advance before any LLM call runs
- Each step transforms the output of the previous one in a predictable way
- You want auditability: every intermediate output is inspectable
- Task has a clear start state and a clear end artifact

**Do not use** when the number of steps or branching depends on what the model discovers — use
ReAct (Pattern 05) instead.

---

## Architecture

```mermaid
flowchart TD
    A([HTTP Client]) -->|POST /chain| B[FastAPI]
    B --> C["Step 1 — Extract\noutput_key_points tool\nOutput: key_points[]"]
    C --> D["Step 2 — Match\noutput_offerings tool\nInput: key_points + catalog\nOutput: offerings[]"]
    D --> E["Step 3 — Draft\nFree-text generation\nInput: key_points + offerings\nOutput: proposal"]
    E --> F[200 JSON]
    F --> A
```

---

## Data flow

```
Client                      chain.py
  |                             |
  |-- POST /chain { notes } --->|
  |                             |-- LLM 1: extract_key_points  (tool use)
  |                             |<-- key_points: ["needs CRM sync", ...]
  |                             |
  |                             |-- LLM 2: output_offerings    (tool use)
  |                             |   input: key_points + catalog
  |                             |<-- offerings: ["CRM Pro", "Analytics Suite"]
  |                             |
  |                             |-- LLM 3: draft proposal      (free text)
  |                             |   input: key_points + offerings
  |                             |<-- proposal: "Based on your needs..."
  |                             |
  |<-- 200 { key_points, offerings, proposal } --|
```

---

## API reference

### `POST /chain`

**Request**
```json
{ "notes": "Client mentioned they need better reporting and CRM sync..." }
```

**Response 200**
```json
{
  "key_points": ["Real-time CRM sync", "Advanced dashboards", "API integration"],
  "offerings": ["CRM Pro", "Analytics Suite"],
  "proposal": "Based on your team's need for real-time CRM sync..."
}
```

---

## LLM calls: 3 (sequential)

| Call | Role | Output type |
|------|------|-------------|
| 1 | Extract business requirements | Structured JSON (`output_key_points`) |
| 2 | Match product catalog | Structured JSON (`output_offerings`) |
| 3 | Write proposal prose | Free text |

---

## Running it

```bash
make test-01
make run-01   # http://localhost:8001/docs

curl -s -X POST http://localhost:8001/chain \
  -H "Content-Type: application/json" \
  -d '{"notes": "Client wants CRM integration and better dashboards"}' | jq .
```
