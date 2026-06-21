from fastapi import FastAPI, Query
from pydantic import BaseModel
import time

app = FastAPI()

logs_db = []

class LogEntry(BaseModel):
    level: str
    message: str
    source: str
    timestamp: float = None

@app.post("/ingest")
def ingest_log(entry: LogEntry):
    if entry.timestamp is None:
        entry.timestamp = time.time()
    logs_db.append(entry.model_dump() if hasattr(entry, 'model_dump') else entry.dict())
    return {"status": "ok"}

@app.get("/logs")
def get_logs(level: str = None, limit: int = Query(50, le=1000)):
    filtered = logs_db
    if level:
        filtered = [l for l in filtered if l.get("level") == level]
    
    # Return the most recent logs up to limit
    return sorted(filtered, key=lambda x: x["timestamp"], reverse=True)[:limit]
