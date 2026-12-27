# AI Agent Architecture Patterns

8 production patterns from the AI Agent Architecture Blueprint — each implemented as a minimal,
runnable FastAPI service with fully mocked LLM calls in tests (zero API key needed to test).

## The control dial

```
HIGH CONTROL ◄──────────────────────────────────────────────────────► HIGH AGENCY
  Workflows (01-04)              Autonomous Agents (05-06)   Multi-Agent (07-08)
```

| Package | Pattern | Endpoint | Use case example |
|---------|---------|----------|-----------------|
| `p01_chaining` | Prompt Chaining | `POST /chain` | Sales proposals: notes → key points → match → draft |
| `p02_routing` | Routing | `POST /triage` | Support triage: LLM classifies → code routes to handler |
| `p03_parallel` | Parallelization | `POST /analyze` | Contract review: 3 async LLM calls aggregated |
| `p04_eval_opt` | Evaluator-Optimizer | `POST /refine` | Task description quality loop with retry cap |
| `p05_react` | ReAct | `POST /investigate` | Incident investigation: reason → tool → observe → repeat |
| `p06_plan_exec` | Plan and Execute | `POST /develop` | Feature dev: full plan upfront, then step-by-step exec |
| `p07_hierarchical` | Hierarchical | `POST /research` | Research: supervisor delegates to 3 isolated sub-agents |
| `p08_peer` | Peer-to-Peer | `POST /debate` | Business decisions: 3 agents debate across rounds |

## Quick start

```bash
git clone https://github.com/majidraza1228/ai-agent-patterns.git
cd ai-agent-patterns
pip install -r requirements.txt

# Run all 30 tests (no API key needed -- fully mocked)
make test-all

# Test one pattern
make test-04

# Start a live server
export ANTHROPIC_API_KEY=your-key-here
make run-04   # -> http://localhost:8004/docs
```

## API key

All 30 tests are **fully mocked** -- no API key needed.
Live servers read `ANTHROPIC_API_KEY` from the environment.
An `.env.example` template is included in the repo root.


## Pattern quick-reference

### Workflow patterns (high control — developer defines the steps)

**01 Prompt Chaining** — `POST /chain {"notes": "..."}`
Breaks a large task into a fixed sequence. Output of each LLM call feeds the next.
Good when you can enumerate all steps in advance.

**02 Routing** — `POST /triage {"message": "..."}`
LLM classifies the input into a category; deterministic code selects the handler branch.
One LLM call. Includes a predefined fallback for unknown categories.

**03 Parallelization** — `POST /analyze {"contract": "..."}`
Three independent LLM calls run simultaneously via `asyncio.gather`. Latency equals the
slowest single call, not the sum. Good when sub-tasks are independent.

**04 Evaluator-Optimizer** — `POST /refine {"raw_description": "..."}`
Generator drafts a task; evaluator scores on clarity/actionability/testability (1-5).
Loops with feedback until all scores pass threshold or `max_iterations` cap is hit (tollbooth).

### Autonomous agent patterns (medium control — model decides next steps)

**05 ReAct** — `POST /investigate {"incident": "..."}`
On-the-fly planning: model reasons, picks a tool (`get_logs`, `check_metrics`, `query_db`),
reads the observation, then decides the next action. Runs until root cause found or max steps.

**06 Plan and Execute** — `POST /develop {"feature_request": "..."}`
Up-front planning: planner creates the full step list before any execution. Dispatcher works
through each step and feeds status back for context. Unlike ReAct, the full plan exists first.

### Multi-agent patterns (high agency — multiple models coordinate)

**07 Hierarchical** — `POST /research {"question": "..."}`
Supervisor orchestrates three sub-agents: Research, Analysis, Critic. Each has an isolated
context window — only the targeted output passes between them. Production-ready pattern.

**08 Peer-to-Peer** — `POST /debate {"question": "..."}`
Demand, Competitor, and Regulatory analysts debate across rounds, seeing peers' latest views.
A neutral facilitator synthesizes the final recommendation. Highest token cost — use only
when evals prove a single agent fails at the task.

## Golden rule (from the blueprint)

1. **Build a workflow** whenever you can map the steps in advance.
2. **Build an autonomous agent** when the next step strictly depends on what is discovered.
3. **Build a multi-agent system ONLY** when evals empirically prove a single agent fails.

## Running evals

Evals live in `evals/` and use the [`llm-eval`](https://github.com/majidraza1228/llm-eval) library.
They require Python 3.12 and an `ANTHROPIC_API_KEY`.

### One-time setup

```bash
make eval-install
# Creates .venv-evals/ with Python 3.12 and installs llm-eval
```

### p02 Routing accuracy eval (20 cases, threshold 80%)

```bash
# Validate cases without making any API calls
.venv-evals/bin/python evals/run_routing.py --dry-run

# Run the full eval
export ANTHROPIC_API_KEY=your-key-here
make eval-02
```

Output:

```
Suite: p02-routing-accuracy  (20 cases)

  ✓  b01   My invoice amount is incorrect
  ✓  b02   I was charged twice for the same order
  ...
  ✓  g04   What payment methods do you accept?

Pass rate: 20/20 (100%)
Run ID:    3f2a1b4c-...
Logged:    .evals/routing_runs.jsonl
```

Each run appends a JSON line to `.evals/routing_runs.jsonl` (gitignored).
The script exits non-zero if pass rate is below 80% — suitable for CI.

### Adding evals for other patterns

1. `evals/suite_<pattern>.py` — list of `EvalCase(id, input, expected)` objects
2. `evals/run_<pattern>.py` — adapter: call the pattern function, extract the value to score, run `ExactMatchScorer`
3. Add `eval-<n>` target to Makefile

## Project layout

```
ai-agent-patterns/
|-- .env.example               template -- add your key to run live servers
|-- shared/testing.py          mock response builders (all 30 tests)
|-- conftest.py                pytest root -- makes packages importable
|-- requirements.txt
|-- Makefile
|-- evals/
|   |-- suite_routing.py       20 labeled cases for p02 (5 categories x 4)
|   `-- run_routing.py         adapter runner -- calls route(), scores, logs JSONL
|-- docs/
|   |-- 01-prompt-chaining.md
|   |-- 02-routing.md
|   |-- 03-parallelization.md
|   |-- 04-evaluator-optimizer.md
|   |-- 05-react.md
|   |-- 06-plan-execute.md
|   |-- 07-hierarchical.md
|   `-- 08-peer-to-peer.md
`-- patterns/
    |-- p01_chaining/          chain.py + app.py + tests/
    |-- p02_routing/
    |-- p03_parallel/          async with AsyncAnthropic
    |-- p04_eval_opt/
    |-- p05_react/
    |-- p06_plan_exec/
    |-- p07_hierarchical/
    `-- p08_peer/
```

## Documentation

Each pattern has a dedicated doc in [`docs/`](docs/) with:
- When to use (and when not to)
- Architecture diagram (Mermaid flowchart, renders on GitHub)
- Step-by-step data flow
- Full API reference with request/response shapes
- Code walkthrough with design rationale
- LLM calls summary

## Ecosystem

This repo is one part of a four-repo AI engineering toolkit. See [ECOSYSTEM.md](ECOSYSTEM.md)
for how `ai-agent-patterns`, `software-factory`, `llm-eval`, and `syed-eval-framework` fit
together — including the full build + eval workflow and an FDE customer conversation guide.

## How this was built

This repo was generated by the [Software Factory](https://github.com/majidraza1228/software-factory) —
a spec-driven AI development pipeline where every change starts from a written spec and passes
through a Planner → Test-writer → Builder → Reviewer pipeline before shipping.

The specific ticket was **[TASK-006: Evaluator-Optimizer loop for AI-powered task refinement](https://github.com/majidraza1228/software-factory/blob/main/specs/TASK-006-evaluator-optimizer-task-refinement.md)**,
which itself implements Pattern 4 from the blueprint. The spec was written first, reviewed via
Slack approval, then Claude Code sub-agents (planner, test-writer, builder, reviewer) executed
each pipeline stage in order.

**Pipeline used:**

```
Spec (TASK-006)
  └── /ship-ticket
        ├── planner agent    — reads spec, writes Design + Implementation plan
        ├── test-writer      — turns every AC into a failing pytest test
        ├── builder          — writes the smallest src/ change to make tests pass
        └── reviewer         — independent verdict against spec + conventions
```

The result: a fully working, documented, tested monorepo of all 8 patterns — written without
the developer touching any source file directly.

