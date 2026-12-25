"""Pattern 05: ReAct — Model reasons, calls a tool, reads result, decides again (on-the-fly)."""
import anthropic

MODEL = "claude-sonnet-4-6"
TOOLS = [
    {
        "name": "get_logs",
        "description": "Retrieve recent error logs for a service.",
        "input_schema": {
            "type": "object",
            "properties": {"service": {"type": "string"}, "minutes": {"type": "integer"}},
            "required": ["service"],
        },
    },
    {
        "name": "check_metrics",
        "description": "Check CPU/memory/RPS metrics for a service.",
        "input_schema": {
            "type": "object",
            "properties": {"service": {"type": "string"}},
            "required": ["service"],
        },
    },
    {
        "name": "query_db",
        "description": "Run a read-only SQL query.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    },
]

_RESULTS = {
    "get_logs":      lambda a: "ERROR: timeout in " + a.get("service", "api") + " (last " + str(a.get("minutes", 5)) + "m)",
    "check_metrics": lambda a: "CPU 94% | Mem 61% | RPS 1420 for " + a.get("service", "api"),
    "query_db":      lambda a: "42 rows | avg_ms=3200 for: " + a.get("query", "*"),
}

SYSTEM = (
    "You are an SRE incident investigator. Use tools to gather evidence. "
    "When you identify the root cause, reply with plain text — no tool call."
)


def investigate(incident: str, max_steps: int = 8, *, client=None) -> dict:
    if client is None:
        client = anthropic.Anthropic()
    messages = [{"role": "user", "content": "Incident: " + incident}]
    steps = []
    for _ in range(max_steps):
        r = client.messages.create(
            model=MODEL, max_tokens=1024, system=SYSTEM, messages=messages, tools=TOOLS,
        )
        if r.stop_reason == "end_turn":
            diag = next((b.text for b in r.content if b.type == "text"), "No diagnosis.")
            return {"steps": steps, "diagnosis": diag, "escalated": False}
        tool_results = []
        for b in r.content:
            if b.type != "tool_use":
                continue
            fn = _RESULTS.get(b.name, lambda a: "unknown tool")
            obs = fn(b.input)
            steps.append({"action": b.name, "args": b.input, "observation": obs})
            tool_results.append({"type": "tool_result", "tool_use_id": b.id, "content": obs})
        messages.append({"role": "assistant", "content": r.content})
        messages.append({"role": "user", "content": tool_results})
    return {"steps": steps, "diagnosis": "Max steps reached.", "escalated": True}
