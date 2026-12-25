"""Pattern 04: Evaluator-Optimizer Loop — Generator drafts; Evaluator scores; loop until pass or cap."""
import anthropic

MODEL = "claude-sonnet-4-6"
THRESHOLD = 3

_GEN_TOOL = {
    "name": "output_task",
    "description": "Output a structured task definition.",
    "input_schema": {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "description": {"type": "string"},
            "acceptance_criteria": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["title", "description", "acceptance_criteria"],
    },
}
_EVAL_TOOL = {
    "name": "output_scores",
    "description": "Score the task on three quality axes (1-5) with reasoning.",
    "input_schema": {
        "type": "object",
        "properties": {
            "clarity": {"type": "integer"},
            "actionability": {"type": "integer"},
            "testability": {"type": "integer"},
            "reasoning": {"type": "string"},
        },
        "required": ["clarity", "actionability", "testability", "reasoning"],
    },
}


def _all_pass(s: dict) -> bool:
    return all(s[k] >= THRESHOLD for k in ("clarity", "actionability", "testability"))


def refine(raw_description: str, max_iterations: int = 3, *, client=None) -> dict:
    if client is None:
        client = anthropic.Anthropic()

    feedback, best = "", {}
    for i in range(1, max_iterations + 1):
        user = raw_description
        if feedback:
            user = user + "\n\nEvaluator feedback:\n" + feedback

        gen_r = client.messages.create(
            model=MODEL, max_tokens=1024,
            system="You are a senior engineer writing precise, testable task definitions.",
            messages=[{"role": "user", "content": user}],
            tools=[_GEN_TOOL], tool_choice={"type": "tool", "name": "output_task"},
        )
        draft = gen_r.content[0].input

        eval_r = client.messages.create(
            model=MODEL, max_tokens=512,
            system="Score on clarity(1-5), actionability(1-5), testability(1-5). Provide reasoning.",
            messages=[{"role": "user", "content": str(draft)}],
            tools=[_EVAL_TOOL], tool_choice={"type": "tool", "name": "output_scores"},
        )
        scores = eval_r.content[0].input
        feedback = scores.pop("reasoning", "")

        best = {
            "title": draft["title"],
            "description": draft["description"],
            "acceptance_criteria": draft["acceptance_criteria"],
            "scores": {k: scores[k] for k in ("clarity", "actionability", "testability")},
            "iterations": i,
            "passed": _all_pass(scores),
        }
        if best["passed"]:
            break
    return best
