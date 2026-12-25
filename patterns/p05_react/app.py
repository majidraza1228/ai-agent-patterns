from fastapi import FastAPI
from pydantic import BaseModel
from .react import investigate

app = FastAPI(title="Pattern 05: ReAct")

class InvestigateRequest(BaseModel):
    incident: str
    max_steps: int = 8

@app.post("/investigate")
def run(req: InvestigateRequest):
    return investigate(req.incident, max_steps=req.max_steps)
