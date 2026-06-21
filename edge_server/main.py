from fastapi import FastAPI
from models import GameEvent
from cheat_detection import detect_cheat
from consensus import consensus_check

app = FastAPI()

from prometheus_fastapi_instrumentator import Instrumentator
Instrumentator().instrument(app).expose(app)

@app.get("/")
def health():
    return {"status": "edge server running"}

@app.post("/event")
def receive_event(event: GameEvent):

    cheat, reason = detect_cheat(event)

    if cheat:

        consensus = consensus_check(event.player_id, reason)

        if consensus:
            import requests
            from config import EDGE_NODE_ID
            try:
                requests.post("http://coordinator:8001/log", json={
                    "player": event.player_id,
                    "reason": reason,
                    "detected_by": EDGE_NODE_ID
                }, timeout=2)
            except Exception as e:
                print(f"Error logging to coordinator: {e}")
                
            return {
                "status": "CHEATER CONFIRMED",
                "player": event.player_id,
                "reason": reason
            }

    return {"status": "ok"}

@app.post("/verify")
def verify_vote(data: dict):

    return {"vote": True}