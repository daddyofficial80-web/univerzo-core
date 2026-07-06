import os
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Transaction(BaseModel):
    sender_node: str
    receiver_node: str
    vp_amount: float

@app.get("/health")
def health():
    return {"status": "SOVEREIGN", "database": "CONNECTED"}

@app.post("/v1/transactions/process")
def process_transaction(tx: Transaction):
    fee = tx.vp_amount * 0.10
    return {"status": "MUTATED", "fee_collected": fee, "net": tx.vp_amount - fee}