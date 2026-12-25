"""Pattern 07: Hierarchical — Supervisor delegates to sub-agents with isolated context windows."""
import anthropic

MODEL = "claude-sonnet-4-6"
_TOOL = {
    "name": "output",
    "description": "Return the agent result.",
    "input_schema": {"type": "object", "properties": {"result": {"type": "string"}}, "required": ["result"]},
}


def _sub_agent(client, system: str, task: str) -> str:
    r = client.messages.create(
        model=MODEL, max_tokens=512, system=system,
        messages=[{"role": "user", "content": task}],
        tools=[_TOOL], tool_choice={"type": "tool", "name": "output"},
    )
    return r.content[0].input["result"]


def hierarchical_research(question: str, *, client=None) -> dict:
    if client is None:
        client = anthropic.Anthropic()

    research = _sub_agent(
        client,
        "You are a research specialist. Gather factual information.",
        "Research: " + question,
    )
    analysis = _sub_agent(
        client,
        "You are an analyst. Draw conclusions from research findings.",
        "Findings:\n" + research + "\n\nQuestion: " + question,
    )
    critique = _sub_agent(
        client,
        "You are a critical reviewer. Assess accuracy, gaps, and confidence.",
        "Analysis:\n" + analysis,
    )
    return {
        "question": question,
        "research": research,
        "analysis": analysis,
        "critique": critique,
        "sub_agents_used": 3,
    }
