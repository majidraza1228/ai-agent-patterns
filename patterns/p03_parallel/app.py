from fastapi import FastAPI
from pydantic import BaseModel
from .parallel import analyze_contract_async

app = FastAPI(title="Pattern 03: Parallelization")

class ContractRequest(BaseModel):
    contract: str

@app.post("/analyze")
async def analyze(req: ContractRequest):
    return await analyze_contract_async(req.contract)
