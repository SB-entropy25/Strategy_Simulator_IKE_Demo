import streamlit as st
import pandas as pd
import random
import io

# --- Page Config ---
st.set_page_config(page_title="F1 War Room", page_icon="🏎️", layout="wide")

# --- Initialize Session State ---
if 'stage' not in st.session_state:
    st.session_state.update({
        'stage': 0,
        'team_name': '',
        'principal': '',
        'quiz_answers': [],
        'driver_type': '',
        'powerups': [],
        'race_phase': 1,
        'decisions': [],
        'scores': {
            'race_result': 0,
            'strategy': 0,
            'efficiency': 0,
            'risk': 0,
            'prediction': 0,
            'bonus': 0
        }
    })

# --- Helper Functions ---
def advance_stage():
    st.session_state.stage += 1

def reset_game():
    st.session_state.clear()
    st.rerun()

# --- STAGE 0: Registration ---
if st.session_state.stage == 0:
    st.title("🏁 F1 WAR ROOM: THE STRATEGIST'S CHALLENGE")
    st.markdown("Welcome to the pit wall. Your decisions will dictate the race outcome.")
    
    with st.container():
        st.subheader("Stage 0: Team Registration")
        # Defaulting to IKRG context for a seamless start
        st.session_state.team_name = st.text_input("Team Name", value="IKRG Motorsports")
        st.session_state.principal = st.text_input("Team Principal", value="Sachin")
        
        if st.button("Enter the Paddock") and st.session_state.team_name and st.session_state.principal:
            advance_stage()
            st.rerun()

# --- STAGE 1: Personality Assessment ---
elif st.session_state.stage == 1:
    st.title("🧠 Stage 1: Principal Assessment")
    st.markdown("Determine your management style and driver archetype.")
    
    with st.form("quiz_form"):
        q1 = st.radio("1. A Safety Car appears. You:", ["A. Pit immediately", "B. Wait and collect more information", "C. Stay out and gamble"])
        q2 = st.radio("2. Rain probability is 50%. You:", ["A. Trust weather models", "B. Wait for visual confirmation", "C. Take the risk and commit early"])
        q3 = st.radio("3. Your driver requests a pit stop. You:", ["A. Trust the driver", "B. Trust data", "C. Delay decision"])
        q4 = st.radio("4. You are P6 with 5 laps left. You:", ["A. Attack aggressively", "B. Secure points", "C. Create alternative strategy"])
        q5 = st.radio("5. What describes you best?", ["A. Calculator", "B. Risk Taker", "C. Opportunist"])
        
        submitted = st.form_submit_button("Analyze Profile")
        if submitted:
            answers = [q1[0], q2[0], q3[0], q4[0], q5[0]]
            a_count, b_count, c_count = answers.count('A'), answers.count('B'), answers.count('C')
            
            if a_count > b_count and a_count > c_count:
                st.session_state.driver_type = "The Aggressor"
            elif b_count > a_count and b_count > c_count:
                st.session_state.driver_type = "The Professor"
            elif c_count > a_count and c_count > b_count:
                st.session_state.driver_type = "The Rain Master"
            else:
                st.session_state.driver_type = "The Ice Man"
                
            advance_stage()
            st.rerun()

# --- STAGE 2: Team Development ---
elif st.session_state.stage == 2:
    st.title("⚙️ Stage 2: Team Development")
    st.markdown(f"**Principal:** {st.session_state.principal} | **Driver:** {st.session_state.driver_type}")
    st.markdown("You have **100 Development Credits**. Select up to 3 powerups.")
    
    powerup_db = {
        "Elite Pit Crew": 40, "Weather Center": 35, "Reliability Package": 30,
        "Aero Upgrade": 35, "Tire Whisperers": 30, "Spy Network": 40, "AI Strategy Assistant": 50
    }
    
    selected = st.multiselect("Select Powerups", list(powerup_db.keys()), max_selections=3)
    
    total_cost = sum([powerup_db[p] for p in selected])
    st.metric("Credits Used", f"{total_cost} / 100")
    
    if total_cost > 100:
        st.error("Budget Exceeded! Remove some upgrades.")
    elif st.button("Confirm Upgrades & Start Race"):
        st.session_state.powerups = selected
        advance_stage()
        st.rerun()

# --- STAGE 3: Race Simulation ---
elif st.session_state.stage == 3:
    st.title("🚦 Race Dashboard: Bharat Grand Prix")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Laps", "57")
    col2.metric("Track Temp", "42°C")
    col3.metric("Rain Prob", "40%")
    
    st.divider()
    
    # Phase 1
    if st.session_state.race_phase == 1:
        st.subheader("Phase 1: Opening Stint")
        st.info("Driver Radio: 'Tires are holding up, but cars behind are pushing.'")
        choice = st.radio("Strategy Command:", ["Conservative (Save tires)", "Balanced (Hold position)", "Attack (Push for track position)"])
        if st.button("Execute Order"):
            st.session_state.decisions.append(choice)
            st.session_state.scores['strategy'] += 50 if "Balanced" in choice else 30
            st.session_state.race_phase = 2
            st.rerun()
            
    # Phase 2
    elif st.session_state.race_phase == 2:
        st.subheader("Phase 2: Virtual Safety Car (Lap 18)")
        st.warning("VSC Deployed! Debris on turn 4.")
        choice = st.radio("Pit Wall Command:", ["Pit immediately", "Stay Out", "Split Strategy"])
        if st.button("Execute Order"):
            st.session_state.decisions.append(choice)
            st.session_state.scores['risk'] += 50 if "Pit" in choice else 20
            st.session_state.race_phase = 3
            st.rerun()
            
    # Phase 3
    elif st.session_state.race_phase == 3:
        st.subheader("Phase 3: Weather Chaos (Lap 35)")
        st.info("Spy Network Alert: Rival team is prepping intermediate tires.")
        choice = st.radio("Weather Command:", ["Pit Early for Inters", "Wait one more lap", "Ignore Forecast (Stay on slicks)"])
        if st.button("Execute Order"):
            st.session_state.decisions.append(choice)
            st.session_state.scores['prediction'] += 60 if "Wait" in choice else 20
            st.session_state.race_phase = 4
            st.rerun()
            
    # Phase 4
    elif st.session_state.race_phase == 4:
        st.subheader("Phase 4: Dynamic Event - Safety Car (Lap 48)")
        st.error("Safety Car deployed! The pack is bunching up.")
        choice = st.radio("Dynamic Command:", ["Box for Softs (Give up track pos)", "Stay out (Defend on old hards)"])
        if st.button("Execute Order"):
            st.session_state.decisions.append(choice)
            st.session_state.scores['strategy'] += 70 if "Softs" in choice else 10
            st.session_state.race_phase = 5
            st.rerun()
            
    # Phase 5
    elif st.session_state.race_phase == 5:
        st.subheader("Phase 5: Final Sprint (Lap 52-57)")
        st.info("Driver Radio: 'I have ERS deployed, let me loose!'")
        choice = st.radio("Final Command:", ["Full Attack (Maximum ERS)", "Defend Position", "Alternative Lines"])
        if st.button("Take the Checkered Flag"):
            st.session_state.decisions.append(choice)
            st.session_state.scores['bonus'] += 50 if "Alternative" in choice else 20
            
            # Generate final race results randomly mixed with skill
            st.session_state.scores['race_result'] = random.choice([250, 280, 300]) 
            st.session_state.scores['efficiency'] = 150 - (len(st.session_state.powerups) * 10)
            
            advance_stage()
            st.rerun()

# --- STAGE 4: Results & Export ---
elif st.session_state.stage == 4:
    st.title("🏆 Post-Race Analysis")
    st.balloons()
    
    total_score = sum(st.session_state.scores.values())
    
    st.header(f"Total Strategic Performance Score: {total_score} / 1000")
    
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Team:** {st.session_state.team_name}")
        st.write(f"**Principal:** {st.session_state.principal}")
        st.write(f"**Driver Archetype:** {st.session_state.driver_type}")
    with col2:
        for key, val in st.session_state.scores.items():
            st.write(f"**{key.replace('_', ' ').title()}:** {val}")

    # Generate DataFrame for Excel export
    df = pd.DataFrame([{
        "Team Name": st.session_state.team_name,
        "Principal": st.session_state.principal,
        "Driver Type": st.session_state.driver_type,
        "Powerups": ", ".join(st.session_state.powerups),
        "Race Result Score": st.session_state.scores['race_result'],
        "Strategy Score": st.session_state.scores['strategy'],
        "Efficiency Score": st.session_state.scores['efficiency'],
        "Risk Score": st.session_state.scores['risk'],
        "Prediction Score": st.session_state.scores['prediction'],
        "Bonus": st.session_state.scores['bonus'],
        "Total Score": total_score
    }])
    
    st.dataframe(df)

    # Convert DataFrame to Excel in memory
    towrite = io.BytesIO()
    with pd.ExcelWriter(towrite, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Race Results')
    towrite.seek(0)
    
    st.download_button(
        label="📥 Download results.xlsx",
        data=towrite,
        file_name="results.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    
    if st.button("Start New Simulation"):
        reset_game()