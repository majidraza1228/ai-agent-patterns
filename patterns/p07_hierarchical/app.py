from fastapi import FastAPI
from pydantic import BaseModel
from .hierarchical import hierarchical_research

app = FastAPI(title="Pattern 07: Hierarchical")

class ResearchRequest(BaseModel):
    question: str

@app.post("/research")
def research(req: ResearchRequest):
    return hierarchical_research(req.question)
