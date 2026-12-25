from fastapi import FastAPI
from pydantic import BaseModel, Field
from .peer import debate

app = FastAPI(title="Pattern 08: Peer-to-Peer")

class DebateRequest(BaseModel):
    question: str
    rounds: int = Field(default=2, ge=1, le=4)

@app.post("/debate")
def run_debate(req: DebateRequest):
    return debate(req.question, rounds=req.rounds)
