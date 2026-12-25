"""Pattern 08: Peer-to-Peer — Agents debate directly without a supervisor; highest token cost."""
import anthropic

MODEL = "claude-sonnet-4-6"
AGENTS = {
    "demand":     "You are a demand analyst. Advocate for market opportunity and customer value.",
    "competitor": "You are a competitive intelligence analyst. Stress-test with competitor threats.",
    "regulatory": "You are a regulatory affairs expert. Surface compliance risks.",
}
_OPINION_TOOL = {
    "name": "state_opinion",
    "description": "State your position on the question.",
    "input_schema": {"type": "object", "properties": {"opinion": {"type": "string"}}, "required": ["opinion"]},
}
_SYNTH_TOOL = {
    "name": "synthesize",
    "description": "Synthesize perspectives into a recommendation.",
    "input_schema": {
        "type": "object",
        "properties": {
            "recommendation": {"type": "string"},
            "key_risks": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["recommendation", "key_risks"],
    },
}


def debate(question: str, rounds: int = 2, *, client=None) -> dict:
    if client is None:
        client = anthropic.Anthropic()

    agent_views = {n: "" for n in AGENTS}
    debate_log = []

    for round_num in range(1, rounds + 1):
        round_responses = {}
        for name, system in AGENTS.items():
            peer_parts = [p + ": " + v + "\n" for p, v in agent_views.items() if p != name and v]
            user_msg = "Question: " + question
            if peer_parts:
                user_msg += "\n\nPeer perspectives:\n" + "".join(peer_parts)
            r = client.messages.create(
                model=MODEL, max_tokens=256, system=system,
                messages=[{"role": "user", "content": user_msg}],
                tools=[_OPINION_TOOL], tool_choice={"type": "tool", "name": "state_opinion"},
            )
            opinion = r.content[0].input["opinion"]
            round_responses[name] = opinion
            agent_views[name] = opinion
        debate_log.append({"round": round_num, "responses": round_responses})

    all_views = "\n".join(n + ": " + v for n, v in agent_views.items())
    synth_r = client.messages.create(
        model=MODEL, max_tokens=512,
        system="You are a neutral facilitator. Synthesise expert perspectives into one recommendation.",
        messages=[{"role": "user", "content": "Question: " + question + "\n\nFinal views:\n" + all_views}],
        tools=[_SYNTH_TOOL], tool_choice={"type": "tool", "name": "synthesize"},
    )
    synthesis = synth_r.content[0].input
    return {
        "question": question,
        "rounds": rounds,
        "debate": debate_log,
        "recommendation": synthesis["recommendation"],
        "key_risks": synthesis["key_risks"],
        "total_llm_calls": rounds * len(AGENTS) + 1,
    }
