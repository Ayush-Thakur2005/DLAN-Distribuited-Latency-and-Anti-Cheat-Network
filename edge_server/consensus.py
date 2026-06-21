import requests
from config import EDGE_NODE_ID

EDGE_SERVERS = [
    "http://edge1:8000",
    "http://edge2:8000",
    "http://edge3:8000"
]

def consensus_check(player_id, reason):
    import time
    
    votes = 1 # Self vote
    active_nodes = 1 # Self is active
    
    round_log = {
        "round_id": f"round_{int(time.time()*1000)}",
        "initiator": EDGE_NODE_ID,
        "player": player_id,
        "reason": reason,
        "votes": {EDGE_NODE_ID: True}
    }
    
    for server in EDGE_SERVERS:
        if EDGE_NODE_ID in server:
            continue
            
        try:
            r = requests.post(
                f"{server}/verify",
                json={"player_id": player_id, "reason": reason},
                timeout=2 # Fast fail for dead nodes
            )
            
            active_nodes += 1
            if r.status_code == 200:
                vote_res = r.json().get("vote")
                round_log["votes"][server[-5:]] = vote_res # record edge2, edge3 etc
                if vote_res == True:
                    votes += 1
            else:
                round_log["votes"][server[-5:]] = "ERROR"
                    
        except requests.exceptions.RequestException:
            # Node is down or unreachable
            round_log["votes"][server[-5:]] = "TIMEOUT"
            print(f"[{EDGE_NODE_ID}] Failed to reach {server} for consensus.")

    # Simple majority voting based on *active* nodes
    majority_needed = (active_nodes // 2) + 1
    
    result = votes >= majority_needed
    round_log["result"] = result
    round_log["majority_needed"] = majority_needed
    
    print(f"[{EDGE_NODE_ID}] Consensus round log: {round_log}")
    print(f"[{EDGE_NODE_ID}] Consensus result: {votes}/{active_nodes} votes. Needed: {majority_needed}")
    
    try:
        requests.post("http://coordinator:8001/log_consensus", json=round_log, timeout=2)
    except Exception as e:
        print(f"[{EDGE_NODE_ID}] Failed to send consensus log to coordinator: {e}")
        
    return result