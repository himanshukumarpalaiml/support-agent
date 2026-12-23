import os
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
import store
from agent import run

store.init()
app = FastAPI()
TOKENS = {"demo-token": "himanshu"}          # demo only, not real login

class Msg(BaseModel):
    message: str = Field(..., min_length=2, max_length=500)

@app.post("/chat")
def chat(m: Msg, x_token: str = Header()):
    if x_token not in TOKENS:
        raise HTTPException(401, "bad token")
    answer, trace = run(m.message, TOKENS[x_token])
    return {"answer": answer, "trace": trace}

@app.post("/admin/approve/{order_id}")
def approve(order_id: str, x_admin_key: str = Header()):
    if not os.environ.get("ADMIN_KEY") or x_admin_key != os.environ["ADMIN_KEY"]:
        raise HTTPException(403, "not allowed")
    with store.db() as c:
        n = c.execute("UPDATE refunds SET status='approved' WHERE order_id=? AND status='pending'",
                      (order_id.upper(),)).rowcount
    if not n:
        raise HTTPException(404, "no pending refund")
    return {"approved": order_id.upper()}