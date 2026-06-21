import time

REGIONS = {
    "Mumbai": "http://edge1:8000",
    "Delhi": "http://edge2:8000",
    "Bangalore": "http://edge3:8000"
}

# Distances mapped to sleep times (seconds) for latency simulation
LATENCIES = {
    "Mumbai": {"Mumbai": 0.01, "Delhi": 0.05, "Bangalore": 0.03},
    "Delhi": {"Mumbai": 0.05, "Delhi": 0.01, "Bangalore": 0.06},
    "Bangalore": {"Mumbai": 0.03, "Delhi": 0.06, "Bangalore": 0.01}
}

# Default server region mapping
EDGE_REGION_MAPPING = {
    "http://edge1:8000": "Mumbai",
    "http://edge2:8000": "Delhi",
    "http://edge3:8000": "Bangalore"
}

def get_edge_url(region):
    return REGIONS.get(region, "http://edge1:8000")
    
def simulate_latency(client_region, selected_edge_url):
    edge_region = EDGE_REGION_MAPPING.get(selected_edge_url, "Mumbai")
    latency = LATENCIES.get(client_region, {}).get(edge_region, 0.05)
    time.sleep(latency)
    return latency
