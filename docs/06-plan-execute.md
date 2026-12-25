# Pattern 06: Plan and Execute

**Category:** Autonomous Agent — full plan before any execution
**File:** `patterns/p06_plan_exec/plan_execute.py`
**Endpoint:** `POST /develop`

---

## What it does

Separates planning from execution into two phases. A **Planner LLM** produces the complete step
list upfront. A **Dispatcher LLM** then works through each step sequentially, feeding each outcome
back as context for the next. Unlike ReAct, the full plan exists before any execution begins.

---

## When to use

- Task is complex enough to need multi-step execution, but steps can be planned before seeing results
- You want to inspect or approve the plan before execution starts
- Downstream steps benefit from knowing what earlier steps did
- You want a clear separation between "what will we do" and "how did each step go"

**Do not use** when the plan itself depends on discoveries made mid-execution — that is ReAct (05).

---

## Architecture

```mermaid
flowchart TD
    A([HTTP Client]) -->|POST /develop| B[FastAPI]
    B --> C["Phase 1 — Planner LLM\ncreate_plan tool\nOutput: steps[]"]
    C --> D[Full plan known upfront]
    D --> E["Phase 2 — Dispatcher LLM\nFor each step:"]
    E --> F["execute_step tool\noutcome + status"]
    F --> G{More steps?}
    G -->|yes — append outcome| E
    G -->|no| H[Aggregate]
    H --> I["200 JSON\n{ plan, execution[], overall_status }"]
    I --> A
```

---

## Two-phase data flow

```
Phase 1 — PLAN:
  Input:  "Add dark mode toggle to user settings"
  Output: steps: [
    "Add dark_mode column via migration",
    "Build PATCH /user/preferences endpoint",
    "Add React toggle component",
    "Write integration tests"
  ]

Phase 2 — EXECUTE (accumulating context):
  Step 1: no prior context          → { outcome: "Migration applied", status: "done" }
  Step 2: + step 1 outcome          → { outcome: "Endpoint built", status: "done" }
  Step 3: + steps 1-2 outcomes      → { outcome: "Component added", status: "done" }
  Step 4: + steps 1-3 outcomes      → { outcome: "5 tests added", status: "done" }
```

---

## API reference

### `POST /develop`

**Request**
```json
{ "feature_request": "Add a persistent dark mode toggle to the user settings page" }
```

**Response 200**
```json
{
  "plan": [
    "Add dark_mode boolean column to user_preferences table",
    "Create PATCH /user/preferences endpoint",
    "Add React toggle component to settings page",
    "Write integration tests"
  ],
  "execution": [
    { "step": "Add dark_mode...", "outcome": "Migration 0043 applied.", "status": "done" },
    { "step": "Create endpoint...", "outcome": "Endpoint implemented.", "status": "done" },
    { "step": "Add component...", "outcome": "Toggle added.", "status": "done" },
    { "step": "Write tests...", "outcome": "5 tests passing.", "status": "done" }
  ],
  "overall_status": "done"
}
```

`overall_status` is `"done"` only when all steps are `"done"`, otherwise `"partial"`.

---

## Plan & Execute vs ReAct

| | Plan & Execute | ReAct |
|--|----------------|-------|
| When plan forms | Before execution | On-the-fly |
| Inspectable upfront? | Yes | No |
| Adapts mid-execution? | No | Yes |
| Token cost | Predictable | Variable |

---

## LLM calls: 1 + N

| Call | Role |
|------|------|
| 1 | Planner (`create_plan`) |
| N | Dispatcher — one per step (`execute_step`) |

---

## Running it

```bash
make test-06
make run-06   # http://localhost:8006/docs

curl -s -X POST http://localhost:8006/develop \
  -H "Content-Type: application/json" \
  -d '{"feature_request": "Add dark mode toggle to user settings"}' | jq .
```
