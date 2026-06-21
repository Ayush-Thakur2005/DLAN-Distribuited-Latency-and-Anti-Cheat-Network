from fastapi import FastAPI
import json
import requests
import threading
import time
import os
from collections import defaultdict
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()

os.makedirs("logs", exist_ok=True)
Instrumentator().instrument(app).expose(app)

EDGE_SERVERS = [
    "http://edge1:8000",
    "http://edge2:8000",
    "http://edge3:8000"
]

START_TIME = time.time()
stats_cache = {
    "total_cheats": 0,
    "breakdown": defaultdict(int),
    "players": defaultdict(int) 
}
consensus_history = []
last_status = {}

def load_initial_cache():
    if os.path.exists("logs/cheat_logs.json"):
        with open("logs/cheat_logs.json", "r") as f:
            for line in f:
                try:
                    data = json.loads(line)
                    stats_cache["total_cheats"] += 1
                    stats_cache["breakdown"][data.get("reason", "Unknown")] += 1
                    stats_cache["players"][data.get("player", "Unknown")] += 1
                except:
                    pass

load_initial_cache()

def heartbeat_monitor():
    global last_status
    while True:
        status_log = {}
        for server in EDGE_SERVERS:
            try:
                r = requests.get(f"{server}/", timeout=2)
                status_log[server] = "UP" if r.status_code == 200 else "DOWN"
            except:
                status_log[server] = "DOWN"
        
        last_status = status_log
        
        # Log status if any server is DOWN
        if "DOWN" in status_log.values():
            with open("logs/health_logs.json", "a") as f:
                f.write(json.dumps({"timestamp": time.time(), "status": status_log}) + "\\n")
        
        time.sleep(5)

# Start heartbeat monitor in a background thread
threading.Thread(target=heartbeat_monitor, daemon=True).start()

LOG_FILE = "logs/cheat_logs.json"

@app.post("/log")
def log_cheat(data: dict):
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(data) + "\n")
        
    stats_cache["total_cheats"] += 1
    stats_cache["breakdown"][data.get("reason", "Unknown")] += 1
    stats_cache["players"][data.get("player", "Unknown")] += 1

    return {"status": "logged"}

@app.get("/stats")
def get_stats():
    most_flagged = None
    if stats_cache["players"]:
        most_flagged = max(stats_cache["players"], key=stats_cache["players"].get)
        
    return {
        "uptime_seconds": time.time() - START_TIME,
        "total_cheats": stats_cache["total_cheats"],
        "breakdown": dict(stats_cache["breakdown"]),
        "most_flagged_player": most_flagged,
        "cluster_status": last_status
    }

@app.get("/leaderboard")
def get_leaderboard():
    sorted_players = sorted(stats_cache["players"].items(), key=lambda x: x[1], reverse=True)
    top_5 = [{"player": k, "cheats": v} for k, v in sorted_players[:5]]
    return top_5

@app.post("/log_consensus")
def log_consensus(data: dict):
    consensus_history.insert(0, data)
    if len(consensus_history) > 50:
        consensus_history.pop()
    return {"status": "logged"}

@app.get("/consensus_history")
def get_consensus_history():
    return consensus_history