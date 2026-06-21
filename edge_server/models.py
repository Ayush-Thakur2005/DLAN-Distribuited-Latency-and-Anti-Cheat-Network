from pydantic import BaseModel

class GameEvent(BaseModel):
    player_id: str
    action: str
    value: float
    timestamp: float