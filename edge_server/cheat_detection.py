import time
import collections

# In-memory store for player history: {player_id: [(timestamp, action, value), ...]}
# In a production system, this would be a distributed cache like Redis
PLAYER_HISTORY = collections.defaultdict(list)

def detect_cheat(event):
    now = time.time()
    history = PLAYER_HISTORY[event.player_id]
    
    # 1. Clean up old events (keep only last 15 seconds of history)
    history = [e for e in history if now - e[0] < 15]
    
    # Append the new event
    history.append((event.timestamp, event.action, event.value))
    PLAYER_HISTORY[event.player_id] = history
    
    # 2. Rule: Speed Hack (Unrealistic single movement burst)
    if event.action == "move" and event.value > 20 and event.value < 500: # adjusted to avoid overlap with teleport
        return True, "Speed Hack"
    
    # 3. Rule: Aimbot (Statistical - High average accuracy over recent shots)
    shots = [e[2] for e in history if e[1] == "shoot"]
    if len(shots) >= 3:
        avg_accuracy = sum(shots[-3:]) / 3.0
        if avg_accuracy > 95.0: # Value represents percentage or score
            return True, f"Aimbot Detected (Avg accuracy {avg_accuracy:.1f})"
            
    # 4. Rule: Macro Abuse (Abnormally high clicks-per-second value)
    if event.action == "click_rate" and event.value > 15: # more than 15 clicks a second is inhuman
        return True, f"Macro Abuse (High click rate: {event.value:.1f} cps)"

    # 5. Rule: Teleportation Hack
    if event.action == "move":
        last_moves = [e for e in history[:-1] if e[1] == "move"]
        if last_moves:
            last_move = last_moves[-1]
            if abs(event.value - last_move[2]) > 500 and (event.timestamp - last_move[0]) < 0.1:
                return True, "Teleportation Hack"

    # 6. Rule: God Mode
    recent_health = [e[2] for e in history if e[1] == "health_update"]
    recent_damage = [e for e in history if e[1] == "take_damage"]
    if len(recent_damage) >= 10 and len(recent_health) >= 10:
        last_10_health = recent_health[-10:]
        if len(set(last_10_health)) == 1:
            return True, "God Mode"

    # 7. Rule: Packet Replay Attack
    for past_event in history[:-1]:
        if past_event == (event.timestamp, event.action, event.value):
            return True, "Packet Replay Attack"

    return False, None