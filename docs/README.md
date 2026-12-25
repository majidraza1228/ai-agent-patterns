# Pattern Documentation

Each file covers one pattern: when to use it, architecture diagram, API reference, and code walkthrough.

| File | Pattern | LLM calls |
|------|---------|-----------|
| [01-prompt-chaining.md](01-prompt-chaining.md) | Prompt Chaining | 3 sequential |
| [02-routing.md](02-routing.md) | Routing | 1 |
| [03-parallelization.md](03-parallelization.md) | Parallelization | 3 concurrent |
| [04-evaluator-optimizer.md](04-evaluator-optimizer.md) | Evaluator-Optimizer Loop | 2 per iteration |
| [05-react.md](05-react.md) | ReAct | 1 to max_steps |
| [06-plan-execute.md](06-plan-execute.md) | Plan and Execute | 1 + N steps |
| [07-hierarchical.md](07-hierarchical.md) | Hierarchical Multi-Agent | 3 sequential |
| [08-peer-to-peer.md](08-peer-to-peer.md) | Peer-to-Peer Multi-Agent | rounds x agents + 1 |
