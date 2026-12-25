# Pattern 07: Hierarchical Multi-Agent

**Category:** Multi-Agent System — isolated context windows, sequential specialisation
**File:** `patterns/p07_hierarchical/hierarchical.py`
**Endpoint:** `POST /research`

---

## What it does

A supervisor function orchestrates **three specialist sub-agents**, each with an isolated context
window. The Research agent gathers facts. The Analysis agent draws conclusions from the research
output. The Critique agent reviews the analysis for gaps. Only targeted string outputs pass
between agents — no shared memory, no context contamination.

---

## When to use

- Task is too large or complex for a single agent's context window
- Specialist roles produce measurably better output than a generalist
- You need independent review (critic that hasn't seen intermediate reasoning)
- Sub-tasks are sequential and each result feeds the next
- **Evals prove single-agent fails at the task** (always try single-agent first)

---

## Architecture

```mermaid
flowchart TD
    A([HTTP Client]) -->|POST /research| B[FastAPI]
    B --> C[Supervisor]
    C -->|task: Research question| D["Sub-agent 1\nResearch Specialist\nIsolated context"]
    D -->|research text only| C
    C -->|task: Findings + question| E["Sub-agent 2\nAnalyst\nIsolated context"]
    E -->|analysis text only| C
    C -->|task: Analysis text| F["Sub-agent 3\nCritical Reviewer\nIsolated context"]
    F -->|critique text only| C
    C --> G["200 JSON\n{ question, research, analysis, critique }"]
    G --> A
```

---

## Isolated context windows (the key feature)

```
Sub-agent 1 (Research):
  system: "You are a research specialist."
  sees:   only the question
  outputs: research text

Sub-agent 2 (Analyst):
  system: "You are an analyst."
  sees:   research text + original question
  does NOT see: sub-agent 1's reasoning or tool calls

Sub-agent 3 (Critic):
  system: "You are a critical reviewer."
  sees:   only the analysis text
  does NOT see: research or sub-agent 2's reasoning
```

---

## API reference

### `POST /research`

**Request**
```json
{ "question": "What are the main barriers to enterprise AI adoption in 2025?" }
```

**Response 200**
```json
{
  "question": "What are the main barriers to enterprise AI adoption in 2025?",
  "research": "Key findings: (1) Data quality cited by 67% of enterprises (Gartner 2024)...",
  "analysis": "Three structural barriers: governance gaps, technical debt, and talent constraints...",
  "critique": "Analysis is well-grounded but over-indexes on large enterprise surveys. Confidence: medium-high.",
  "sub_agents_used": 3
}
```

---

## LLM calls: 3 (sequential)

| Call | Agent | Input | Output |
|------|-------|-------|--------|
| 1 | Research Specialist | question | research findings |
| 2 | Analyst | research + question | conclusions |
| 3 | Critical Reviewer | analysis | critique |

---

## Hierarchical vs Peer-to-Peer

| | Hierarchical | Peer-to-Peer |
|--|--------------|--------------|
| Context isolation | Yes — strict | No — agents share views |
| Coordination | Supervisor passes targeted output | Agents see each other's output |
| Token cost | High | Highest |
| Best for | Sequential specialisation, review | Adversarial debate, stress-testing |

---

## Running it

```bash
make test-07
make run-07   # http://localhost:8007/docs

curl -s -X POST http://localhost:8007/research \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the main barriers to enterprise AI adoption?"}' | jq .
```
