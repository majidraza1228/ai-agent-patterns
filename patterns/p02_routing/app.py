from fastapi import FastAPI
from pydantic import BaseModel
from .router import route

app = FastAPI(title="Pattern 02: Routing")

class TriageRequest(BaseModel):
    message: str

@app.post("/triage")
def triage(req: TriageRequest):
    return route(req.message)
