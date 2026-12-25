# Pattern 04: Evaluator-Optimizer Loop

**Category:** Workflow — high control, feedback loop with tollbooth gate
**File:** `patterns/p04_eval_opt/refine.py`
**Endpoint:** `POST /refine`

---

## What it does

Takes a vague task description and runs a **Generator → Evaluator → retry cycle**. The Generator
drafts a structured task; the Evaluator scores it on three axes (clarity, actionability,
testability, each 1–5). If any score is below 3, the evaluator's reasoning is injected back into
the generator's prompt and the loop retries. Exits when all scores pass or `max_iterations` cap is hit.

This is **Pattern 4** from the AI Agent Architecture Blueprint.

---

## When to use

- LLM output quality is variable and you need a measurable quality gate
- You can define clear scoring rubrics the evaluator checks against
- Cost of a few retries is lower than cost of human review
- You want the loop to stop unconditionally at a cap (never run unbounded)

**Do not use** when you cannot define pass/fail criteria upfront, or when the task requires
tool calls to gather information — use ReAct (Pattern 05) for that.

---

## Architecture

```mermaid
flowchart TD
    A([HTTP Client]) -->|POST /refine| B[FastAPI]
    B --> C["Generator LLM\noutput_task tool\ntitle · description · acceptance_criteria"]
    C --> D["Evaluator LLM\noutput_scores tool\nclarity · actionability · testability · reasoning"]
    D --> E{All scores >= 3?}
    E -->|YES| F["Return best\npassed: true"]
    E -->|"NO + iter < max"| G["Inject evaluator reasoning\ninto generator prompt"]
    G --> C
    E -->|"NO + iter == max"| H["Return best\npassed: false"]
    F & H --> I[200 JSON]
    I --> A
```

---

## Retry flow (2-iteration example)

```
Iteration 1:
  Generator: { title, description, acceptance_criteria }
  Evaluator: { clarity: 2, actionability: 4, testability: 4, reasoning: "clarity is vague..." }
  clarity < 3 → FAIL → store reasoning as feedback

Iteration 2:
  Generator prompt += "Evaluator feedback: clarity was vague..."
  Generator: improved { title, description, acceptance_criteria }
  Evaluator: { clarity: 4, actionability: 4, testability: 4 }
  all >= 3 → PASS → break

Result: { passed: true, iterations: 2, scores: {...}, title, description, ... }
```

---

## API reference

### `POST /refine`

**Request**

| Field | Type | Required | Default | Constraints |
|-------|------|----------|---------|-------------|
| `raw_description` | string | Yes | — | non-empty |
| `max_iterations` | int | No | 3 | 1–5 |

```json
{ "raw_description": "Fix the login bug", "max_iterations": 3 }
```

**Response 200**
```json
{
  "title": "Fix session token expiry causing silent login failures",
  "description": "Users are silently logged out after 30 minutes due to unhandled token expiry...",
  "acceptance_criteria": [
    "Given an active user, when the token is within 5 minutes of expiry, then middleware refreshes it.",
    "Given an expired token, when a request is made, then the user is redirected to /login."
  ],
  "scores": { "clarity": 4, "actionability": 4, "testability": 5 },
  "iterations": 2,
  "passed": true
}
```

**Response 422** — missing `raw_description` or `max_iterations` out of range 1-5.

---

## LLM calls: 2 per iteration

| Call | Role | Tool |
|------|------|------|
| Generator | Draft structured task | `output_task` |
| Evaluator | Score draft + reasoning | `output_scores` |

**Total = 2 × iterations** (2–10 calls max with cap=5)

---

## Running it

```bash
make test-04
make run-04   # http://localhost:8004/docs

curl -s -X POST http://localhost:8004/refine \
  -H "Content-Type: application/json" \
  -d '{"raw_description": "Fix the login bug", "max_iterations": 3}' | jq .
```
