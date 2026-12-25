from fastapi import FastAPI
from pydantic import BaseModel
from .chain import run_chain

app = FastAPI(title="Pattern 01: Prompt Chaining")

class ChainRequest(BaseModel):
    notes: str

@app.post("/chain")
def chain(req: ChainRequest):
    return run_chain(req.notes)
