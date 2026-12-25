from fastapi import FastAPI
from pydantic import BaseModel
from .plan_execute import plan_and_execute

app = FastAPI(title="Pattern 06: Plan and Execute")

class FeatureRequest(BaseModel):
    feature_request: str

@app.post("/develop")
def develop(req: FeatureRequest):
    return plan_and_execute(req.feature_request)
