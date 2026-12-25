from fastapi import FastAPI
from pydantic import BaseModel, Field
from .refine import refine

app = FastAPI(title="Pattern 04: Evaluator-Optimizer Loop")

class RefineRequest(BaseModel):
    raw_description: str
    max_iterations: int = Field(default=3, ge=1, le=5)

@app.post("/refine")
def refine_task(req: RefineRequest):
    return refine(req.raw_description, max_iterations=req.max_iterations)
