"""Pattern 02: Routing — LLM classifies; deterministic code routes to the handler branch."""
import anthropic

MODEL = "claude-sonnet-4-6"
CATEGORIES = ["billing","shipping","returns","technical","general"]

_TOOL = {"name":"classify","description":"Classify the customer message.",
    "input_schema":{"type":"object","properties":{
        "category":{"type":"string","enum":CATEGORIES},
        "confidence":{"type":"string","enum":["high","medium","low"]}},
    "required":["category","confidence"]}}

_HANDLERS = {
    "billing":   lambda m: f"Billing team will review: {m[:60]}",
    "shipping":  lambda m: f"Shipping team will track: {m[:60]}",
    "returns":   lambda m: f"Returns team will process: {m[:60]}",
    "technical": lambda m: f"Tech support will investigate: {m[:60]}",
    "general":   lambda m: f"Our team will respond: {m[:60]}",
}


def route(message: str, *, client=None) -> dict:
    if client is None: client = anthropic.Anthropic()
    r = client.messages.create(model=MODEL, max_tokens=256,
        system="You are a customer support router. Classify messages accurately.",
        messages=[{"role":"user","content":message}],
        tools=[_TOOL], tool_choice={"type":"tool","name":"classify"})
    res = r.content[0].input
    return {"category":res["category"],"confidence":res["confidence"],
            "response":_HANDLERS.get(res["category"],_HANDLERS["general"])(message)}
