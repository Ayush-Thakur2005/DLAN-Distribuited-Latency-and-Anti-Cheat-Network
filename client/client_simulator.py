import requests
import random
import time
import threading
import sys
import argparse
from routing import get_edge_url, simulate_latency

actions = ["move", "shoot", "click_rate", "take_damage", "health_update"]
regions = ["Mumbai", "Delhi", "Bangalore"]

# Stats tracking
stats_lock = threading.Lock()
stats = {
    "total_events": 0,
    "cheats_injected": 0,
    "cheats_detected": 0
}

def simulate_client(client_id, stress_mode):
    player_id = f"player_{client_id}"
    region = random.choice(regions)
    edge_url = get_edge_url(region)
    print(f"[{player_id}] Started in region {region}, connecting to {edge_url}")
    
    last_event = None
    
    while True:
        action = random.choice(actions)
        value = random.uniform(0, 100)
        timestamp = time.time()
        
        event = {
            "player_id": player_id,
            "action": action,
            "value": value,
            "timestamp": timestamp
        }
        
        is_cheat = False
        
        # Occasional cheating
        if random.random() < 0.05:
            is_cheat = True
            cheat_type = random.choice(["speed_hack", "teleport", "god_mode", "replay"])
            if cheat_type == "speed_hack":
                event["action"] = "move"
                event["value"] = random.uniform(80, 200)
            elif cheat_type == "teleport":
                event["action"] = "move"
                event["value"] = event.get("value", 0) + 600 # Teleport jump > 500
            elif cheat_type == "god_mode":
                event["action"] = "health_update"
                event["value"] = 100 # Never decreases
            elif cheat_type == "replay" and last_event:
                event = last_event.copy() # Exact duplicate tuple
        
        if is_cheat:
            with stats_lock:
                stats["cheats_injected"] += 1

        last_event = event

        latency = simulate_latency(region, edge_url) if not stress_mode else 0
        
        try:
            r = requests.post(f"{edge_url}/event", json=event)
            result = r.json()
            if result.get("status") != "ok":
                print(f"[{player_id}] -> {result}")
                with stats_lock:
                    stats["cheats_detected"] += 1
        except Exception as e:
            if not stress_mode:
                print(f"[{player_id}] Error: {e}")

        with stats_lock:
            stats["total_events"] += 1

        sleep_time = random.uniform(0.05, 0.1) if stress_mode else random.uniform(0.5, 2.0)
        time.sleep(sleep_time)

def print_summary():
    print("\n\033[96m=== Simulation Summary ===\033[0m")
    print(f"\033[92mTotal Events Sent: {stats['total_events']}\033[0m")
    print(f"\033[93mCheats Injected: {stats['cheats_injected']}\033[0m")
    print(f"\033[91mCheats Detected: {stats['cheats_detected']}\033[0m")
    if stats["cheats_injected"] > 0:
        rate = (stats["cheats_detected"] / stats["cheats_injected"]) * 100
        print(f"\033[94mDetection Rate: {rate:.1f}%\033[0m")
    print("\033[96m==========================\033[0m")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stress", action="store_true", help="Enable stress test mode")
    args = parser.parse_args()

    print(f"Starting concurrent client simulator... (Stress Mode: {args.stress})")
    num_clients = 50 if args.stress else 10
    threads = []
    
    try:
        for i in range(num_clients):
            t = threading.Thread(target=simulate_client, args=(i, args.stress), daemon=True)
            t.start()
            threads.append(t)
            
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print_summary()
        sys.exit(0)