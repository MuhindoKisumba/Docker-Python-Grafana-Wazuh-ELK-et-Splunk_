from fastapi import FastAPI
from pydantic import BaseModel
import psycopg2
import requests
import asyncio
import json
from sklearn.ensemble import IsolationForest
import websockets
import threading

DB = {
    "host": "postgres",
    "database": "logistique",
    "user": "postgres",
    "password": "1234"
}

TELEGRAM_TOKEN = "TON_TOKEN"
CHAT_ID = "TON_CHAT_ID"

app = FastAPI()
clients = set()

class Event(BaseModel):
    user_id: int
    action: str
    ip: str
    country: str
    city: str

def conn():
    return psycopg2.connect(**DB)

def alert(msg):
    requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": msg}
    )

def save_event(e):
    c = conn()
    cur = c.cursor()
    cur.execute("""
        INSERT INTO logistique.audit_logs(utilisateur_id, action)
        VALUES (%s,%s)
    """, (e.user_id, f"{e.action}|{e.ip}|{e.country}|{e.city}"))
    c.commit()
    c.close()

def detect():
    c = conn()
    cur = c.cursor()
    cur.execute("""
        SELECT id, utilisateur_id
        FROM logistique.audit_logs
        ORDER BY id DESC
        LIMIT 100
    """)
    rows = cur.fetchall()
    c.close()

    if len(rows) < 10:
        return

    X = [[r[0], r[1]] for r in rows]
    model = IsolationForest(contamination=0.05)
    pred = model.fit_predict(X)

    if -1 in pred:
        alert(" UEBA anomalie détectée")

async def broadcast(msg):
    dead = set()
    for ws in clients:
        try:
            await ws.send(msg)
        except:
            dead.add(ws)
    clients.difference_update(dead)

@app.post("/event")
async def event(e: Event):
    save_event(e)
    detect()
    await broadcast(e.json())
    return {"status": "ok"}

async def ws_handler(websocket):
    clients.add(websocket)
    try:
        while True:
            await asyncio.sleep(1)
    finally:
        clients.remove(websocket)

async def ws_server():
    async with websockets.serve(ws_handler, "0.0.0.0", 6789):
        await asyncio.Future()

def run_ws():
    asyncio.run(ws_server())

threading.Thread(target=run_ws, daemon=True).start()