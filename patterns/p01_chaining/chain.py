"""Pattern 01: Prompt Chaining — 3 sequential LLM calls, each output feeds the next."""
import anthropic

MODEL = "claude-sonnet-4-6"
CATALOG = ["CRM Pro", "Analytics Suite", "Support Hub", "DevOps Platform", "Data Warehouse"]

_KP_TOOL = {
    "name": "output_key_points",
    "description": "Return extracted business requirements.",
    "input_schema": {
        "type": "object",
        "properties": {"points": {"type": "array", "items": {"type": "string"}}},
        "required": ["points"],
    },
}
_OF_TOOL = {
    "name": "output_offerings",
    "description": "Return matched product names from the catalog.",
    "input_schema": {
        "type": "object",
        "properties": {"offerings": {"type": "array", "items": {"type": "string"}}},
        "required": ["offerings"],
    },
}


def run_chain(notes: str, *, client=None) -> dict:
    if client is None:
        client = anthropic.Anthropic()

    r1 = client.messages.create(
        model=MODEL, max_tokens=512,
        system="Extract the 3-5 most important business requirements from these meeting notes.",
        messages=[{"role": "user", "content": notes}],
        tools=[_KP_TOOL], tool_choice={"type": "tool", "name": "output_key_points"},
    )
    key_points = r1.content[0].input["points"]

    r2 = client.messages.create(
        model=MODEL, max_tokens=512,
        system=f"Select the most relevant products from: {CATALOG}.",
        messages=[{"role": "user", "content": f"Business needs: {key_points}"}],
        tools=[_OF_TOOL], tool_choice={"type": "tool", "name": "output_offerings"},
    )
    matched = r2.content[0].input["offerings"]

    prompt = "Key needs: " + str(key_points) + "\nProducts: " + str(matched)
    r3 = client.messages.create(
        model=MODEL, max_tokens=1024,
        system="Write a concise, professional sales proposal paragraph (3-5 sentences).",
        messages=[{"role": "user", "content": prompt}],
    )
    return {"key_points": key_points, "offerings": matched, "proposal": r3.content[0].text}
