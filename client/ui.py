import streamlit as st
import requests
import time
import pandas as pd
import plotly.express as px
from routing import get_edge_url, simulate_latency

st.set_page_config(page_title="Anti-Cheat Ops", layout="wide")

# Custom CSS for dark theme + neon accents
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #c9d1d9;
    }
    .neon-text {
        text-shadow: 0 0 5px #00ffcc, 0 0 10px #00ffcc;
        color: #00ffcc;
    }
    .status-card {
        padding: 15px; border-radius: 10px; background: #161b22; text-align: center; border: 1px solid #30363d;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("<h1 class='neon-text'>Distributed Anti-Cheat | Operations Dashboard</h1>", unsafe_allow_html=True)

if 'events' not in st.session_state:
    st.session_state.events = []

# --- Sidebar: Player Input ---
st.sidebar.header("Player Configuration")
player_id = st.sidebar.text_input("Player ID", value="player_ui_1")
region = st.sidebar.selectbox("Region", ["Mumbai", "Delhi", "Bangalore"])

st.sidebar.header("Gameplay Event")
action = st.sidebar.selectbox("Action", ["move", "shoot", "click_rate", "take_damage", "health_update", "teleport"])
value = st.sidebar.slider("Value", 0.0, 1000.0, 10.0)

if st.sidebar.button("Send Event"):
    event_data = {
        "player_id": player_id,
        "action": action,
        "value": value,
        "timestamp": time.time()
    }
    edge_url = get_edge_url(region)
    latency = simulate_latency(region, edge_url)
    
    try:
        response = requests.post(f"{edge_url}/event", json=event_data, timeout=2)
        result = response.json()
        status_msg = "✅ OK" if result.get("status") == "ok" else f"❌ CHEATER: {result.get('reason')}"
    except Exception as e:
        status_msg = f"⚠️ ERROR: {e}"
        
    st.session_state.events.insert(0, f"[{time.strftime('%H:%M:%S')}] {region} | {player_id} -> {action}({value}) | {status_msg}")
    if len(st.session_state.events) > 20:
        st.session_state.events.pop()

# --- Main Layout: 3 Columns ---
col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    st.subheader("Live Event Feed")
    feed_html = "<div style='height: 400px; overflow-y: scroll; background: #0d1117; padding: 10px; border: 1px solid #30363d; border-radius: 5px; font-family: monospace;'>"
    for ev in st.session_state.events:
        feed_html += f"<div style='margin-bottom: 5px; border-bottom: 1px solid #21262d; padding-bottom: 2px;'>{ev}</div>"
    feed_html += "</div>"
    st.markdown(feed_html, unsafe_allow_html=True)

with col2:
    st.subheader("Cluster Health")
    edges = ["http://edge1:8000", "http://edge2:8000", "http://edge3:8000"]
    for e in edges:
        try:
            r = requests.get(f"{e}/", timeout=1)
            status = "🟢 ONLINE" if r.status_code == 200 else "🔴 ERROR"
        except:
            status = "🔴 OFFLINE"
        st.markdown(f"<div class='status-card'><strong>{e}</strong><br/>{status}</div><br/>", unsafe_allow_html=True)

with col3:
    st.subheader("Cheat Types Breakdown")
    try:
        stats = requests.get("http://coordinator:8001/stats", timeout=2).json()
        breakdown = stats.get("breakdown", {})
        if breakdown:
            df = pd.DataFrame(list(breakdown.items()), columns=['Cheat Type', 'Count'])
            fig = px.pie(df, values='Count', names='Cheat Type', hole=0.4)
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#c9d1d9")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No cheats logged yet.")
    except Exception as e:
        st.error(f"Cannot connect to coordinator: {e}")
