# Pattern 02: Routing

**Category:** Workflow — high control, one LLM call + deterministic dispatch
**File:** `patterns/p02_routing/router.py`
**Endpoint:** `POST /triage`

---

## What it does

Takes a customer support message, **classifies it with one LLM call**, then routes to a
deterministic code handler. The model decides the category; Python decides the action. No model
is involved in the response itself.

---

## When to use

- Input varies, but the set of possible outputs is fixed and known
- Different inputs should trigger fundamentally different handling logic
- You want guardrails: code controls what happens after classification
- One classification step is sufficient

**Do not use** when the number of routing targets is unknown, or the decision requires several steps
of reasoning — use ReAct (Pattern 05) instead.

---

## Architecture

```mermaid
flowchart TD
    A([HTTP Client]) -->|POST /triage| B[FastAPI]
    B --> C["LLM — classify tool\ncategory + confidence"]
    C --> D{Category?}
    D -->|billing| E[Billing handler]
    D -->|shipping| F[Shipping handler]
    D -->|returns| G[Returns handler]
    D -->|technical| H[Tech support handler]
    D -->|general| I[General handler]
    E & F & G & H & I --> J[200 JSON]
    J --> A
```

---

## Data flow

```
Client                      router.py
  |                             |
  |-- POST /triage { msg } ---->|
  |                             |-- LLM: classify (tool use, enum constraint)
  |                             |<-- { category: "billing", confidence: "high" }
  |                             |
  |                             |-- deterministic dispatch
  |                             |   _HANDLERS["billing"](message)
  |                             |   (pure Python, no LLM)
  |                             |
  |<-- 200 { category, confidence, response } --|
```

---

## API reference

### `POST /triage`

**Request**
```json
{ "message": "My invoice shows a charge I don't recognise from last month" }
```

**Response 200**
```json
{
  "category": "billing",
  "confidence": "high",
  "response": "Billing team will review: My invoice shows a charge I don't recognise..."
}
```

---

## LLM calls: 1

| Call | Role | Output type |
|------|------|-------------|
| 1 | Classify message | Structured JSON (`classify` with enum constraint) |

This is the cheapest and fastest workflow pattern — single LLM call, rest is pure Python.

---

## Running it

```bash
make test-02
make run-02   # http://localhost:8002/docs

curl -s -X POST http://localhost:8002/triage \
  -H "Content-Type: application/json" \
  -d '{"message": "Where is my order? It was supposed to arrive yesterday"}' | jq .
```
