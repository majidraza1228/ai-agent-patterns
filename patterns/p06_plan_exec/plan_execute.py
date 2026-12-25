"""Pattern 06: Plan and Execute — Full plan created upfront; dispatcher works through each step."""
import anthropic

MODEL = "claude-sonnet-4-6"
_PLAN_TOOL = {
    "name": "create_plan",
    "description": "Create a numbered implementation plan.",
    "input_schema": {
        "type": "object",
        "properties": {"steps": {"type": "array", "items": {"type": "string"}, "minItems": 2}},
        "required": ["steps"],
    },
}
_EXEC_TOOL = {
    "name": "execute_step",
    "description": "Report the outcome of executing this step.",
    "input_schema": {
        "type": "object",
        "properties": {
            "outcome": {"type": "string"},
            "status": {"type": "string", "enum": ["done", "needs_revision", "blocked"]},
        },
        "required": ["outcome", "status"],
    },
}


def plan_and_execute(feature_request: str, *, client=None) -> dict:
    if client is None:
        client = anthropic.Anthropic()

    plan_r = client.messages.create(
        model=MODEL, max_tokens=512,
        system="You are a senior engineer. Create a clear, numbered implementation plan.",
        messages=[{"role": "user", "content": feature_request}],
        tools=[_PLAN_TOOL], tool_choice={"type": "tool", "name": "create_plan"},
    )
    plan = plan_r.content[0].input["steps"]

    execution, feedback = [], []
    for idx, step in enumerate(plan, 1):
        ctx = f"Execute step {idx}/{len(plan)}: {step}"
        if feedback:
            ctx += "\n\nPrevious outcomes:\n" + "\n".join(feedback)
        exec_r = client.messages.create(
            model=MODEL, max_tokens=256,
            system="Execute the given implementation step and report results.",
            messages=[{"role": "user", "content": ctx}],
            tools=[_EXEC_TOOL], tool_choice={"type": "tool", "name": "execute_step"},
        )
        res = exec_r.content[0].input
        execution.append({"step": step, "outcome": res["outcome"], "status": res["status"]})
        feedback.append(f"Step {idx} ({res['status']}): {res['outcome']}")

    overall = "done" if all(e["status"] == "done" for e in execution) else "partial"
    return {"plan": plan, "execution": execution, "overall_status": overall}
