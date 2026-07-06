from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict

app = FastAPI(title="UniVerzo Core Matrix", version="0.2.0")

# Hifadhidata ya muda (In-Memory Database) kwa ajili ya majaribio
# Tunaweka nodi/wallets za uongo zikiwa na salio la kuanzia (VP)
WALLETS_DB: Dict[str, float] = {
    "tanzania_hq": 100000.0,
    "zanzibar_branch": 5000.0,
    "dar_es_salaam_test_node": 25000.0,
    "alien_hq_test_node": 0.0
}

TRANSACTIONS_DB: List[dict] = []

class Transaction(BaseModel):
    sender_node: str
    receiver_node: str
    vp_amount: float

@app.get("/health")
def health_check():
    return {"status": "MATRIX_OPERATIONAL"}

# 1. API ya Kusindika Muamala (Iliyoboreshwa ili ikate salio halisi)
@app.post("/v1/transactions/process")
def process_transaction(tx: Transaction):
    if tx.vp_amount <= 0:
        raise HTTPException(status_code=400, detail="Kiasi cha muamala lazima kiwe zaidi ya 0 VP")
    
    # Hakikisha akaunti ya mtumaji ipo
    if tx.sender_node not in WALLETS_DB:
        raise HTTPException(status_code=404, detail=f"Mtumaji '{tx.sender_node}' hajapatikana")
        
    # Hakikisha akaunti ya mpokeaji ipo (Kama haipo tunaifungua kiotomatiki)
    if tx.receiver_node not in WALLETS_DB:
        WALLETS_DB[tx.receiver_node] = 0.0

    # Angalia kama mtumaji ana salio la kutosha
    if WALLETS_DB[tx.sender_node] < tx.vp_amount:
        raise HTTPException(status_code=400, detail="Salio lako halitoshi kufanya muamala huu")

    # Mahesabu ya kodi ya 10%
    fee = tx.vp_amount * 0.10
    net_amount = tx.vp_amount - fee

    # Kata na kuongeza salio kwenye Wallet DB
    WALLETS_DB[tx.sender_node] -= tx.vp_amount
    WALLETS_DB[tx.receiver_node] += net_amount
    
    # Akaunti ya Hazina (Treasury) inapokea kodi wetu
    if "univerzo_treasury" not in WALLETS_DB:
        WALLETS_DB["univerzo_treasury"] = 0.0
    WALLETS_DB["univerzo_treasury"] += fee

    # Hifadhi historia ya muamala huu
    tx_data = {
        "tx_id": len(TRANSACTIONS_DB) + 1,
        "sender": tx.sender_node,
        "receiver": tx.receiver_node,
        "gross": tx.vp_amount,
        "fee_collected": fee,
        "net": net_amount
    }
    TRANSACTIONS_DB.append(tx_data)

    return {
        "status": "MUTATED",
        "fee_collected": fee,
        "net": net_amount,
        "sender_remaining_balance": WALLETS_DB[tx.sender_node]
    }

# 2. API MPYA: Kuangalia Salio la Wallet
@app.get("/v1/wallets/{wallet_id}")
def get_wallet_balance(wallet_id: str):
    if wallet_id not in WALLETS_DB:
        raise HTTPException(status_code=404, detail="Wallet hiyo haijasajiliwa kwenye mfumo")
    return {
        "wallet_id": wallet_id,
        "balance": WALLETS_DB[wallet_id]
    }

# 3. API MPYA: Kuangalia Historia ya Miamala Yote
@app.get("/v1/transactions", response_model=List[dict])
def get_transaction_history():
    return TRANSACTIONS_DB