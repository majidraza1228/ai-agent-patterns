# Pattern 08: Peer-to-Peer Multi-Agent

**Category:** Multi-Agent System — highest agency and highest token cost
**File:** `patterns/p08_peer/peer.py`
**Endpoint:** `POST /debate`

---

## What it does

Three specialist agents debate a business question **directly with each other** — no supervisor.
Each agent sees its peers' latest opinions and updates its own position in response. After N rounds,
a neutral facilitator synthesises the final recommendation.

---

## When to use

- Decision quality genuinely improves when multiple perspectives debate each other
- Agents can challenge and refine each other's positions
- **Evals prove single-agent or hierarchical fails** at this specific task
- You can afford the highest token cost of any pattern here

**Do not use** unless evals require it. This is the most expensive pattern.
The golden rule: build a workflow whenever possible.

---

## Architecture

```mermaid
flowchart TD
    A([HTTP Client]) -->|POST /debate| B[FastAPI]
    B --> C[Round 1]
    C -->|question| D["Demand Analyst"]
    C -->|question| E["Competitor Analyst"]
    C -->|question| F["Regulatory Expert"]
    D & E & F --> G[Update agent_views]
    G --> H[Round 2]
    H -->|question + peer views| D2["Demand Analyst"]
    H -->|question + peer views| E2["Competitor Analyst"]
    H -->|question + peer views| F2["Regulatory Expert"]
    D2 & E2 & F2 --> I["Facilitator\nsynthesize tool"]
    I --> J["200 JSON\n{ debate_log, recommendation, key_risks }"]
    J --> A
```

---

## Debate flow (2 rounds, 3 agents)

```
Round 1 — initial positions (agents see only the question):
  Demand:    "Market opportunity is large — 40M TAM..."
  Competitor: "Three incumbents dominate — switching costs are high..."
  Regulatory: "GDPR and AI Act compliance required before EU launch..."

Round 2 — peer-informed positions (each agent sees the other two's round-1 views):
  Demand:    "Acknowledge compliance cost — phased launch makes sense"
  Competitor: "Regulatory burden actually raises barriers to entry too"
  Regulatory: "Phased launch aligns with AI Act timeline — lower risk"

Facilitator (sees all final views):
  recommendation: "Pursue phased EU launch starting with low-risk use cases..."
  key_risks: ["Incumbent switching costs", "AI Act timeline", "DPA negotiation"]
```

---

## API reference

### `POST /debate`

| Field | Type | Required | Default |
|-------|------|----------|---------|
| `question` | string | Yes | — |
| `rounds` | int | No | 2 |

**Response 200**
```json
{
  "question": "Should we launch our AI product in the EU market in Q1 2026?",
  "rounds": 2,
  "debate": [
    {
      "round": 1,
      "responses": {
        "demand":     "Market opportunity is substantial at 40M TAM...",
        "competitor": "Three incumbents hold 70% market share...",
        "regulatory": "EU AI Act high-risk classification likely..."
      }
    },
    {
      "round": 2,
      "responses": {
        "demand":     "Phased launch with low-risk pilot first...",
        "competitor": "Regulatory burden creates a moat too...",
        "regulatory": "Start with Annex III exemptions..."
      }
    }
  ],
  "recommendation": "Pursue phased EU launch. Begin Q1 2026 with Annex III-exempt use cases.",
  "key_risks": ["EU AI Act classification adds 6-12 months", "Incumbent switching costs"],
  "total_llm_calls": 7
}
```

---

## LLM calls: rounds × agents + 1

| Component | Count (2 rounds, 3 agents) |
|-----------|---------------------------|
| Agent opinions | 2 × 3 = 6 |
| Facilitator synthesis | 1 |
| **Total** | **7** |

Increasing to 3 rounds → 10 calls. Each agent added → `rounds` more calls.

---

## Running it

```bash
make test-08
make run-08   # http://localhost:8008/docs

curl -s -X POST http://localhost:8008/debate \
  -H "Content-Type: application/json" \
  -d '{"question": "Should we launch in the EU in Q1 2026?", "rounds": 2}' | jq .
```
