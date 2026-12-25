"""Pattern 03: Parallelization — 3 async LLM calls via asyncio.gather; latency = slowest call."""
import asyncio, time
import anthropic

MODEL = "claude-sonnet-4-6"

def _tool(task):
    return {"name":f"output_{task}","description":f"Return {task} findings.",
            "input_schema":{"type":"object","properties":{"findings":{"type":"string"}},"required":["findings"]}}

async def _call(client, system, task, text):
    tool = _tool(task)
    r = await client.messages.create(model=MODEL, max_tokens=512, system=system,
        messages=[{"role":"user","content":text}],
        tools=[tool], tool_choice={"type":"tool","name":tool["name"]})
    return r.content[0].input["findings"]

async def analyze_contract_async(contract: str, *, client=None) -> dict:
    if client is None: client = anthropic.AsyncAnthropic()
    t0 = time.monotonic()
    financials, obligations, compliance = await asyncio.gather(
        _call(client,"Summarise financial terms and payment obligations.","financials",contract),
        _call(client,"List key legal obligations for each party.","obligations",contract),
        _call(client,"Flag compliance and regulatory issues.","compliance",contract),
    )
    return {"financials":financials,"legal_obligations":obligations,"compliance_flags":compliance,
            "parallel_calls":3,"elapsed_ms":int((time.monotonic()-t0)*1000)}

def analyze_contract(contract: str, *, client=None) -> dict:
    return asyncio.run(analyze_contract_async(contract, client=client))
