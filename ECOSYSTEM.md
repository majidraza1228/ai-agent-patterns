# AI Engineering Ecosystem — How the 4 Repos Work Together

This repo is one part of a four-repo AI engineering toolkit. Here is how they fit together
and how to use them as an FDE or AI agent engineer.

---

## The Four Repos

| Repo | Purpose | Use when |
|------|---------|----------|
| [ai-agent-patterns](https://github.com/majidraza1228/ai-agent-patterns) | 8 reference implementations (FastAPI + tests) | Picking the right agent architecture |
| [software-factory](https://github.com/majidraza1228/software-factory) | Spec-driven build pipeline (Plan → Test → Build → Review) | Building any new feature with AI sub-agents |
| [llm-eval](https://github.com/majidraza1228/llm-eval) | Python library to run, score, and log evals | Measuring if the agent actually works |
| [syed-eval-framework](https://github.com/majidraza1228/syed-eval-framework) | Claude Code skills — eval design playbooks | Knowing *what* to eval and *how* to design cases |

---

## Mental Model

```
WHAT TO BUILD         HOW TO BUILD IT        IS IT WORKING?
─────────────         ───────────────        ──────────────
ai-agent-patterns  →  software-factory   →   llm-eval
(reference impl)      (build pipeline)       (run evals)
                                             ↑
                      syed-eval-framework ───┘
                      (guides eval design)
```

**The key insight:** Most teams build first and eval never. This stack forces eval-first —
you define what PASS looks like before writing a line of code.

---

## The Complete Workflow

For any new feature or customer PoC, follow these six steps in order.

### Step 1 — Define success (syed-eval-framework)
Before writing any code, run `/design-eval` in Claude Code to decide what a passing output
looks like. Then `/spec-eval` to write `EvalCase` objects with inputs and expected outputs.

### Step 2 — Pick the architecture (ai-agent-patterns)
Map the use case to one of the 8 patterns using the control dial:

```
HIGH CONTROL ◄────────────────────────────────────────────► HIGH AGENCY
  Workflows (p01–p04)   Agents (p05–p06)   Multi-Agent (p07–p08)
```

Fork the matching pattern and swap in domain-specific prompts.

### Step 3 — Build it (software-factory)
Write a spec in `specs/TASK-NNN-<name>.md`, then run `/ship-ticket` in Claude Code.
Four AI sub-agents handle planning, test writing, building, and reviewing.

### Step 4 — Measure it (llm-eval)
Write `evals/suite_<feature>.py` (labeled cases) and `evals/run_<feature>.py` (adapter).

```bash
make eval-install          # one-time: creates .venv-evals/ with Python 3.12
export ANTHROPIC_API_KEY=your-key-here
make eval-02               # run p02 routing accuracy eval
```

### Step 5 — Gate it (CI)
The eval runner exits non-zero if pass rate falls below the threshold (default 80%).
Wire it into CI to block deploys that regress eval quality.

### Step 6 — Observe it (syed-eval-framework)
Run `/observe-eval` to set up JSONL drift detection and token cost tracking.
Compare `run_id` values across releases to catch regressions over time.

---

## Pattern Quick-Reference

| Pattern | When to use |
|---------|-------------|
| p01 Prompt Chaining | Fixed sequence — sales proposals, document pipelines |
| p02 Routing | LLM classifies → code routes — support triage |
| p03 Parallelization | Independent sub-tasks — contract review (3 parallel LLM calls) |
| p04 Evaluator-Optimizer | Quality loop with retry cap — task description refinement |
| p05 ReAct | Reason → tool → observe loop — incident investigation |
| p06 Plan and Execute | Full plan upfront then step-by-step — feature development |
| p07 Hierarchical | Supervisor + sub-agents — research with isolated context windows |
| p08 Peer-to-Peer | Multi-agent debate — high-stakes business decisions |

**Golden rule:**
1. Build a workflow whenever you can map the steps in advance
2. Build an autonomous agent when the next step depends on what is discovered
3. Build multi-agent ONLY when evals empirically prove a single agent fails

---

## Eval Scorer Cheat Sheet (llm-eval)

| Scorer | Use for |
|--------|---------|
| `ExactMatchScorer` | Classification, routing, structured outputs |
| `BLEUScorer` | Generated text with a reference answer |
| `ROUGELScorer` | Longer generated text, summaries |
| `LLMJudge` | Open-ended quality — uses Claude tool use for structured verdicts |

---

## syed-eval-framework Skills Map

| Skill | When to use |
|-------|-------------|
| `/start` | First time — routes you to the right skill |
| `/design-eval` | Before writing code — define what PASS looks like |
| `/spec-eval` | Write the eval spec (inputs, outputs, scorers, threshold) |
| `/build-eval` | Implement suite + runner files |
| `/run-eval` | Execute and interpret results |
| `/analyze-results` | Understand why cases failed |
| `/error-discovery` | Find systematic failure patterns |
| `/improve-eval` | Harden cases after failures |
| `/observe-eval` | JSONL logging, drift detection, token cost tracking |
| `/red-team` | Adversarial cases — find edge cases before prod |
| `/report-eval` | Stakeholder-ready summary |

---

## For FDEs — Customer Conversation Guide

**Customer asks:** *"What agent pattern fits our use case?"*
→ Show the control dial above. Map their workflow to p01–p08.

**Customer asks:** *"How do we know it actually works?"*
→ Show `llm-eval` pass rate + JSONL log. The threshold exit code blocks regressions in CI.

**Customer asks:** *"How do we build this without a big team?"*
→ Show `software-factory`. Spec-driven sub-agents handle planner / test-writer / builder / reviewer.

**The story:**
> "We don't just build it — we define what success looks like first, build against that
> definition, and ship a CI gate that blocks regressions automatically."

---

## Backlog

| Item | Repo | Status |
|------|------|--------|
| Async batch evaluation | llm-eval | Planned (TASK-002) |
| SQLite persistence for runs | llm-eval | Planned (TASK-003) |
| Evals for p03–p08 patterns | ai-agent-patterns | Not started |
| Multi-agent eval (layer B/C) | llm-eval + syed-eval-framework | Not started |
