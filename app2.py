import streamlit as st
import json
import random
import time
import pandas as pd

# -----------------------------------------
# App Configuration & Styling
# -----------------------------------------
st.set_page_config(page_title="Race Control", layout="wide", initial_sidebar_state="collapsed")

# Custom CSS for Dark Motorsport Theme
st.markdown("""
    <style>
    .stApp { background-color: #0e1117; color: #ffffff; }
    .metric-box { background-color: #1a1c24; padding: 15px; border-radius: 8px; border-left: 4px solid #e10600; }
    .radio-msg { font-family: 'Courier New', monospace; color: #ffcc00; background-color: #2b2b2b; padding: 10px; border-radius: 5px; border-left: 3px solid #ffcc00; margin-bottom: 20px;}
    .log-box { font-family: 'Courier New', monospace; font-size: 14px; color: #00ffcc; max-height: 250px; overflow-y: auto; background-color: #1a1c24; padding: 10px; border-radius: 5px; }
    div.stButton > button { width: 100%; background-color: #2b2b2b; color: white; border: 1px solid #444; height: 60px; text-align: left; padding-left: 15px; transition: 0.3s; }
    div.stButton > button:hover { border-color: #e10600; color: #e10600; }
    h1, h2, h3 { color: #ffffff; font-family: 'Helvetica Neue', sans-serif; font-weight: 800; text-transform: uppercase; }
    </style>
""", unsafe_allow_html=True)

# -----------------------------------------
# State Initialization
# -----------------------------------------
def init_game():
    st.session_state.lap = 1
    st.session_state.total_laps = 50
    st.session_state.position = 8
    st.session_state.tyre = 100
    st.session_state.reliability = 100
    st.session_state.fuel = 100
    st.session_state.weather_conf = 50
    st.session_state.driver_conf = 80
    st.session_state.score = 0
    st.session_state.race_log = []
    st.session_state.game_over = False
    st.session_state.ending_title = ""
    st.session_state.ending_desc = ""
    st.session_state.scenarios_seen = []
    
    # Load JSON dataset
    try:
        with open("scenarios.json", "r") as f:
            st.session_state.all_scenarios = json.load(f)
    except FileNotFoundError:
        st.error("Error: scenarios.json not found. Please ensure the dataset is in the same directory.")
        st.stop()
        
    pick_next_scenario()


# -----------------------------------------
# Game Logic Engine
# -----------------------------------------
def pick_next_scenario():
    if st.session_state.lap >= st.session_state.total_laps:
        evaluate_ending()
        return

    valid_scenarios = []
    weights = []

    # Filter scenarios based on current state
    for s in st.session_state.all_scenarios:
        if s["id"] in st.session_state.scenarios_seen:
            continue
            
        cond = s.get("conditions", {})
        
        # Check conditions safely
        if "max_lap" in cond and st.session_state.lap > cond["max_lap"]: continue
        if "min_lap" in cond and st.session_state.lap < cond["min_lap"]: continue
        if "max_tyre" in cond and st.session_state.tyre > cond["max_tyre"]: continue
        if "max_reliability" in cond and st.session_state.reliability > cond["max_reliability"]: continue
        if "max_weather_conf" in cond and st.session_state.weather_conf > cond["max_weather_conf"]: continue
        if "max_position" in cond and st.session_state.position > cond["max_position"]: continue
        
        valid_scenarios.append(s)
        weights.append(s.get("weight", 50))

    if not valid_scenarios:
        # Fallback if filtered out, just advance laps
        st.session_state.lap += 5
        st.session_state.race_log.insert(0, f"Lap {st.session_state.lap}: Quiet phase of the race. Managing pace.")
        pick_next_scenario()
        return

    # Weighted random selection
    chosen = random.choices(valid_scenarios, weights=weights, k=1)[0]
    st.session_state.current_scenario = chosen
    st.session_state.scenarios_seen.append(chosen["id"])

def apply_decision(option):
    # Apply deltas to state
    d = option["deltas"]
    
    # Add slight randomization to simulate real-world racing variables (skill > luck, but luck exists)
    rand_factor = random.uniform(0.9, 1.1)
    
    st.session_state.position = max(1, min(20, st.session_state.position + d.get("position", 0)))
    st.session_state.tyre = max(0, min(100, int(st.session_state.tyre + (d.get("tyre", 0) * rand_factor))))
    st.session_state.reliability = max(0, min(100, int(st.session_state.reliability + (d.get("reliability", 0) * rand_factor))))
    st.session_state.fuel = max(0, min(100, int(st.session_state.fuel + (d.get("fuel", 0) * rand_factor))))
    st.session_state.weather_conf = max(0, min(100, st.session_state.weather_conf + d.get("weather_conf", 0)))
    st.session_state.driver_conf = max(0, min(100, st.session_state.driver_conf + d.get("driver_conf", 0)))
    
    # Scoring is absolute, heavily rewards smart management
    st.session_state.score += d.get("score", 0)
    
    # Log the action
    st.session_state.race_log.insert(0, f"Lap {st.session_state.lap}: {option['commentary']}")
    
    # Advance race
    st.session_state.lap += d.get("lap", 3)
    
    # Check for immediate DNF triggers
    if st.session_state.reliability <= 0:
        st.session_state.game_over = True
        st.session_state.ending_title = "DNF: Engine Failure"
        st.session_state.ending_desc = "Your aggressive engine modes caused a catastrophic power unit failure. Race over."
    elif st.session_state.fuel <= 0:
        st.session_state.game_over = True
        st.session_state.ending_title = "DNF: Out of Fuel"
        st.session_state.ending_desc = "You miscalculated the fuel numbers. The car sputtered to a halt on track."
    else:
        pick_next_scenario()

def evaluate_ending():
    st.session_state.game_over = True
    pos = st.session_state.position
    score = st.session_state.score
    
    if pos == 1:
        st.session_state.ending_title = "Grand Prix Winner! 🏆"
        st.session_state.ending_desc = "A flawless strategic masterclass. You brought the car home in P1."
    elif pos <= 3:
        st.session_state.ending_title = "Podium Finish 🍾"
        st.session_state.ending_desc = "Excellent race management. You maximized the car's potential to secure silverware."
    elif pos <= 10 and st.session_state.score > 80:
        st.session_state.ending_title = "Strategic Masterclass 🧠"
        st.session_state.ending_desc = "You didn't have the fastest car, but your pit wall decisions dragged the team into the points."
    elif pos > 15:
        st.session_state.ending_title = "Strategy Disaster 📉"
        st.session_state.ending_desc = "Poor calls under pressure pushed the car down the order. The debrief will be painful."
    else:
        st.session_state.ending_title = "Solid Points Finish 🏁"
        st.session_state.ending_desc = "A decent, drama-free race. Good points for the constructors' championship."
if "lap" not in st.session_state:
    init_game()
# -----------------------------------------
# UI Rendering
# -----------------------------------------
if st.session_state.game_over:
    st.markdown(f"<h1 style='text-align: center; color: #e10600; font-size: 60px;'>{st.session_state.ending_title}</h1>", unsafe_allow_html=True)
    st.markdown(f"<h3 style='text-align: center;'>{st.session_state.ending_desc}</h3>", unsafe_allow_html=True)
    
    st.divider()
    col1, col2, col3 = st.columns(3)
    col1.metric("Final Position", f"P{st.session_state.position}")
    col2.metric("Management Score", st.session_state.score)
    col3.metric("Final Lap", f"{min(st.session_state.lap, 50)}/50")
    
    st.divider()
    st.subheader("Race Control Log")
    for log in st.session_state.race_log:
        st.write(log)
        
    if st.button("Restart Simulator", type="primary"):
        init_game()
        st.rerun()
        
    st.stop()

# Main Dashboard
st.title("🏁 Race Control: The Strategist's Challenge")

dash_cols = st.columns(6)
dash_cols[0].metric("Lap", f"{min(st.session_state.lap, 50)}/50")
dash_cols[1].metric("Position", f"P{st.session_state.position}")
dash_cols[2].metric("Driver Conf.", f"{st.session_state.driver_conf}%")
dash_cols[3].metric("Weather Radar", f"{st.session_state.weather_conf}%")
dash_cols[4].metric("Score", st.session_state.score)

st.markdown("<br>", unsafe_allow_html=True)

bar_cols = st.columns(3)
with bar_cols[0]:
    st.write("🏎️ Tyre Life")
    st.progress(st.session_state.tyre / 100)
with bar_cols[1]:
    st.write("⚙️ Reliability")
    st.progress(st.session_state.reliability / 100)
with bar_cols[2]:
    st.write("⛽ Fuel Load")
    st.progress(st.session_state.fuel / 100)

st.divider()

# Main Interaction Area
col_main, col_sidebar = st.columns([2, 1])

with col_main:
    scen = st.session_state.current_scenario
    st.subheader(f"⚠️ {scen['category']}: {scen['title']}")
    st.write(scen['description'])
    
    st.markdown(f"<div class='radio-msg'>📻 DRIVER RADIO: \"{scen['driver_radio']}\"</div>", unsafe_allow_html=True)
    
    st.write("### PIT WALL DECISION:")
    for idx, opt in enumerate(scen['options']):
        # Using a callback button
        if st.button(opt['text'], key=f"btn_{st.session_state.lap}_{idx}"):
            apply_decision(opt)
            st.rerun()

with col_sidebar:
    st.subheader("📡 Race Telemetry Log")
    log_html = "<div class='log-box'>"
    if st.session_state.race_log:
        for entry in st.session_state.race_log:
            log_html += f"<p>{entry}</p>"
    else:
        log_html += "<p>System initialized. Waiting for race start...</p>"
    log_html += "</div>"
    st.markdown(log_html, unsafe_allow_html=True)