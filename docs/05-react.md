# Pattern 05: ReAct (Reason + Act)

**Category:** Autonomous Agent — model decides next steps on-the-fly
**File:** `patterns/p05_react/react.py`
**Endpoint:** `POST /investigate`

---

## What it does

Implements the **Reason → Act → Observe** loop. The model reasons about an incident, selects a
tool, reads the observation, then reasons again — repeating until it reaches a diagnosis or the
step cap is hit. Unlike Prompt Chaining, the developer does not define the steps; the model
decides which tools to call and in what order based on discoveries.

---

## When to use

- The next step genuinely depends on what the previous step discovered
- You cannot enumerate the investigation path in advance
- The agent needs to explore: gather logs, check metrics, query a database — in an order it determines
- You can define a bounded set of tools and a step cap

**Do not use** when you can enumerate all steps upfront — that is Prompt Chaining (01) or
Plan & Execute (06), both cheaper and more auditable.

---

## Architecture

```mermaid
flowchart TD
    A([HTTP Client]) -->|POST /investigate| B[FastAPI]
    B --> C[initialize messages + tools]
    C --> D["LLM call\n(Reason: what do I need to know?)"]
    D --> E{stop_reason?}
    E -->|tool_use| F["Dispatch: get_logs / check_metrics / query_db"]
    F --> G[Append observation to messages]
    G --> H{iter < max_steps?}
    H -->|yes| D
    H -->|no| I["escalated: true"]
    E -->|end_turn| J["escalated: false\nRoot cause diagnosis"]
    I & J --> K[200 JSON]
    K --> A
```

---

## The ReAct cycle

```
messages = [{ role: user, content: "Incident: API > 10s" }]

Cycle 1:
  LLM: "Check logs first" → calls get_logs({ service: "api" })
  Observation: "ERROR: timeout in api (last 5m)"
  messages += [assistant: tool_use, user: tool_result]

Cycle 2:
  LLM: "High errors — check resources" → calls check_metrics({ service: "api" })
  Observation: "CPU 94% | Mem 61% | RPS 1420"
  messages += [assistant: tool_use, user: tool_result]

Cycle 3:
  LLM: "High CPU + timeouts — slow query?" → calls query_db(...)
  Observation: "42 rows | avg_ms=3200"
  messages += [assistant: tool_use, user: tool_result]

Termination:
  LLM: stop_reason = end_turn → "Root cause: unindexed query under load"
  → { steps: [...], diagnosis: "...", escalated: false }
```

---

## API reference

### `POST /investigate`

| Field | Type | Required | Default |
|-------|------|----------|---------|
| `incident` | string | Yes | — |
| `max_steps` | int | No | 8 |

**Response 200 — resolved**
```json
{
  "steps": [
    { "action": "get_logs",      "args": { "service": "api" }, "observation": "ERROR: timeout in api (last 5m)" },
    { "action": "check_metrics", "args": { "service": "api" }, "observation": "CPU 94% | Mem 61% | RPS 1420" },
    { "action": "query_db",      "args": { "query": "SELECT..." }, "observation": "42 rows | avg_ms=3200" }
  ],
  "diagnosis": "Root cause: unindexed query causes CPU saturation under load.",
  "escalated": false
}
```

**Response 200 — escalated (cap hit)**
```json
{ "steps": [...], "diagnosis": "Max steps reached.", "escalated": true }
```

---

## Available tools

| Tool | Args | Simulated observation |
|------|------|-----------------------|
| `get_logs` | `service`, `minutes` | Recent error logs |
| `check_metrics` | `service` | CPU / Mem / RPS snapshot |
| `query_db` | `query` | Row count + avg query time |

---

## LLM calls: 1 to `max_steps` (variable)

The model controls the path. This is what distinguishes autonomous agents from workflows.

---

## Running it

```bash
make test-05
make run-05   # http://localhost:8005/docs

curl -s -X POST http://localhost:8005/investigate \
  -H "Content-Type: application/json" \
  -d '{"incident": "API latency spiked to 10s at 14:32 UTC"}' | jq .
```
