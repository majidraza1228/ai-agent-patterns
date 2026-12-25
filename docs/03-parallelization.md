# Pattern 03: Parallelization

**Category:** Workflow — high control, concurrent LLM calls
**File:** `patterns/p03_parallel/parallel.py`
**Endpoint:** `POST /analyze`

---

## What it does

Sends a legal contract to **three independent LLM calls simultaneously** via `asyncio.gather`.
Each call analyses a different dimension: financials, legal obligations, and compliance flags.
Total latency equals the slowest single call, not the sum of all three.

---

## When to use

- Sub-tasks are **independent** — results of task A do not influence task B
- You want lower latency by running concurrent calls
- Each sub-task requires a different lens or expert persona
- You can aggregate results without further LLM reasoning

**Do not use** when sub-tasks depend on each other's output (use Prompt Chaining), or when
the model must decide which sub-tasks to run (use ReAct).

---

## Architecture

```mermaid
flowchart TD
    A([HTTP Client]) -->|POST /analyze| B[FastAPI]
    B --> C[asyncio.gather]
    C --> D["LLM A — Financials\noutput_financials tool"]
    C --> E["LLM B — Obligations\noutput_obligations tool"]
    C --> F["LLM C — Compliance\noutput_compliance tool"]
    D & E & F --> G[Aggregate]
    G --> H["200 JSON\n{ financials, legal_obligations,\ncompliance_flags, elapsed_ms }"]
    H --> A
```

---

## Latency comparison

```
Sequential:  Call A ████████  Call B ████████  Call C ████████  = 2,400ms
Parallel:    Call A ████████
             Call B ████████  (concurrent)
             Call C ████████  (concurrent)                       = ~800ms
```

---

## API reference

### `POST /analyze`

**Request**
```json
{ "contract": "This Service Agreement between Acme Corp and Vendor Ltd..." }
```

**Response 200**
```json
{
  "financials": "Payment of $50,000 due net-30. Late fees of 1.5% monthly...",
  "legal_obligations": "Vendor must maintain 99.9% uptime. Acme must provide credentials...",
  "compliance_flags": "GDPR Article 28 DPA required. Data must not leave EU region...",
  "parallel_calls": 3,
  "elapsed_ms": 843
}
```

---

## LLM calls: 3 (concurrent)

| Call | Role | Runs |
|------|------|------|
| A | Analyse financial terms | Concurrent |
| B | Extract legal obligations | Concurrent |
| C | Flag compliance issues | Concurrent |

**Effective latency = max(A, B, C) not A+B+C**

---

## Testing note

Pattern 03 uses `AsyncAnthropic`, so tests use `AsyncMock`:

```python
from unittest.mock import AsyncMock, MagicMock

client = MagicMock()
client.messages.create = AsyncMock(side_effect=[resp_a, resp_b, resp_c])
```

---

## Running it

```bash
make test-03
make run-03   # http://localhost:8003/docs

curl -s -X POST http://localhost:8003/analyze \
  -H "Content-Type: application/json" \
  -d '{"contract": "This agreement between Acme Corp and Vendor Ltd..."}' | jq .
```
