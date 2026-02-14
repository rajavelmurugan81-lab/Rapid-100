
import streamlit as st
import time
import pandas as pd
import threading
from call_manager import CallManager
from utils import setup_logger
import ui_styles  # Import the new UI module

logger = setup_logger(__name__)

# 1. PAGE CONFIGURATION
st.set_page_config(layout="wide", page_title="RAPID-100 Control Deck", page_icon="🚨")

# 2. INJECT CUSTOM CSS & HEADER
st.markdown(ui_styles.get_css(), unsafe_allow_html=True)
st.markdown(ui_styles.header_layout(), unsafe_allow_html=True)

# 3. INITIALIZE STATE
if "call_manager" not in st.session_state:
    try:
        with st.spinner("SYSTEM INITIALIZING..."):
            st.session_state.call_manager = CallManager()
    except Exception as e:
        st.error(f"SYSTEM FAILURE: {e}")
        st.stop()

call_manager = st.session_state.call_manager

if "selected_call_id" not in st.session_state:
    st.session_state.selected_call_id = None

# 4. SIDEBAR NAVIGATION & CONTROLS
with st.sidebar:
    st.markdown("### 📡 CONTROL PANEL")
    
    # Navigation Items (Visual Only)
    nav_options = ["Dashboard", "Live Emergency Calls", "AI Risk Detection", "Map View", "Reports", "Settings"]
    st.radio("NAVIGATION", nav_options, label_visibility="collapsed")
    
    st.markdown("---")
    st.markdown("### 📥 INGESTION STREAM")
    uploaded_files = st.file_uploader("Upload Audio Stream", accept_multiple_files=True, label_visibility="collapsed")
    
    if uploaded_files:
        for uploaded_file in uploaded_files:
            if f"processed_{uploaded_file.name}" not in st.session_state:
                import uuid
                ext = uploaded_file.name.split('.')[-1]
                temp_filename = f"temp_{uuid.uuid4()}.{ext}"
                with open(temp_filename, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                call_id = call_manager.process_call(temp_filename)
                st.session_state[f"processed_{uploaded_file.name}"] = call_id
                # Auto-select the new call
                st.session_state.selected_call_id = call_id
                time.sleep(0.1) # Debounce
                st.rerun()

    st.markdown("---")
    if st.button("🔴 SYSTEM RESET", type="primary"):
        st.session_state.clear()
        st.rerun()

# 5. DATA PREPARATION
all_calls = call_manager.get_all_calls()

# Sorting Logic
def get_sort_key(call_id):
    data = all_calls[call_id]
    risk = data.get("risk_score", 0)
    status = data.get("status", "")
    is_active = 1 if status not in ["Completed", "Failed"] and not status.startswith("Error") else 0
    timestamp = data.get("timestamp", 0)
    return (risk, is_active, timestamp)

sorted_call_ids = sorted(all_calls.keys(), key=get_sort_key, reverse=True)

# Update Selected Call logic
if not st.session_state.selected_call_id and sorted_call_ids:
    st.session_state.selected_call_id = sorted_call_ids[0]

# 6. DASHBOARD STATISTICS (Top Row)
total_calls = len(sorted_call_ids)
active_cases = len([c for c in all_calls.values() if c.get("status") not in ["Completed", "Failed", "Error"]])
high_risk = len([c for c in all_calls.values() if c.get("risk_score", 0) >= 80])

m1, m2, m3, m4 = st.columns(4)
with m1: st.markdown(ui_styles.metric_card("RESPONSE TIME", "1.2s", color="#00E5FF"), unsafe_allow_html=True)
with m2: st.markdown(ui_styles.metric_card("ACTIVE CASES", str(active_cases), color="#FFA726"), unsafe_allow_html=True)
with m3: st.markdown(ui_styles.metric_card("HIGH RISK", str(high_risk), color="#FF4B4B"), unsafe_allow_html=True)
with m4: st.markdown(ui_styles.metric_card("TOTAL RESOLVED", str(total_calls - active_cases), color="#B0BEC5"), unsafe_allow_html=True)

st.write("") # Spacer

# 7. MAIN INTERFACE (2 Columns)
if not sorted_call_ids:
    st.info("WAITING FOR INCOMING STREAM...")
else:
    col_feed, col_detail = st.columns([1, 1.5]) # 40% Feed, 60% Detail

    # --- LEFT COLUMN: LIVE INCIDENT FEED ---
    with col_feed:
        st.markdown("### 📍 LIVE INCIDENT FEED")
        for cid in sorted_call_ids:
            c_data = all_calls[cid]
            risk = c_data.get("risk_score", 0)
            status = c_data.get("status", "Unknown")
            e_type = c_data.get("emergency_type", "Analyzing...")
            
            # Styling based on state
            border_color = "rgba(0, 229, 255, 0.3)" # Default Cyan
            if risk >= 80: border_color = "#FF4B4B" # Red
            elif risk >= 40: border_color = "#FFA726" # Amber
            
            # Active/Selected styling
            selected_style = ""
            if cid == st.session_state.selected_call_id:
                selected_style = "border: 1px solid #00E5FF; background: rgba(0, 229, 255, 0.1);"

            # Render summary card
            with st.container():
                # We can't put buttons inside HTML easily, so we use a container
                # Visual Card
                st.markdown(f"""
                <div class="glass-card" style="border-left: 4px solid {border_color}; padding: 15px; margin-bottom: 10px; {selected_style}">
                    <div style="display:flex; justify-content:space-between;">
                        <span style="color:white; font-weight:bold;">ID: {cid[:8]}</span>
                        <span class="badge" style="background:{border_color}20; color:{border_color}">{risk}% RISK</span>
                    </div>
                    <div style="margin-top:5px; color:#ccc; font-size:0.9rem;">{e_type}</div>
                    <div style="font-size:0.8rem; color:#888;">Status: {status}</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Hidden interaction (Button to select)
                if st.button(f"OPEN LINK > {cid[:4]}", key=f"btn_{cid}", use_container_width=True):
                    st.session_state.selected_call_id = cid
                    st.rerun()

    # --- RIGHT COLUMN: CALL INTERFACE ---
    with col_detail:
        st.markdown("### 🛡️ EMERGENCY CALL INTERFACE")
        
        if st.session_state.selected_call_id:
            sel_id = st.session_state.selected_call_id
            sel_data = all_calls.get(sel_id)
            
            if sel_data:
                # 1. Header Info
                risk = sel_data.get("risk_score", 0)
                status = sel_data.get("status", "Unknown")
                
                # Critical Alert Animation
                glow_class = "glow-red" if risk >= 80 else ""
                
                st.markdown(f"""
                <div class="glass-card {glow_class}" style="padding: 20px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                         <h2 style="margin:0;">{sel_data.get('emergency_type', 'ANALYZING...')}</h2>
                         <div style="text-align:right;">
                             <div style="font-size:3rem; font-weight:900; color:{'#FF4B4B' if risk>=80 else '#00E5FF'}; line-height:1;">{risk}</div>
                             <div style="font-size:0.8rem; letter-spacing:2px;">RISK SCORE</div>
                         </div>
                    </div>
                    <div style="margin-top:10px; display:flex; gap:10px;">
                        <span class="badge" style="border:1px solid #555;">Urgency: {sel_data.get('urgency', '--')}</span>
                         <span class="badge" style="border:1px solid #555;">Fake Prob: {sel_data.get('fake_probability', 0)}%</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # 2. Main content split
                c1, c2 = st.columns([1, 1])
                
                with c1:
                    st.markdown("**🔊 LIVE TRANSCRIPT STREAM**")
                    transcript = sel_data.get("transcript", "")
                    if not transcript: transcript = "Establishing connection..."
                    
                    st.markdown(f"""
                    <div class="terminal-box">
                        > SYSTEM_CONNECTED<br>
                        > STREAM_ID: {sel_id[:8]}<br>
                        > RECORDING...<br><br>
                        {transcript}
                        <br><br>
                        <span class="blink">_</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if sel_data.get("fake_reasons"):
                        st.warning(f"⚠️ FAKE INDICATORS: {', '.join(sel_data['fake_reasons'])}")

                with c2:
                    st.markdown("**🧠 AI TACTICAL ANALYSIS**")
                    llm = sel_data.get("llm_analysis", {})
                    
                    if llm:
                        st.info(llm.get("summary", "Awaiting sufficient data..."))
                        if "threat_explanation" in llm:
                            st.caption(llm["threat_explanation"])
                        
                        st.markdown("**RECOMMENDED ACTIONS:**")
                        for q in llm.get("follow_up_questions", []):
                            st.markdown(f"- {q}")
                    else:
                        st.markdown("""
                        <div style="padding:20px; text-align:center; color:#555; border:1px dashed #333;">
                            AI PROCESSING NEURAL NET...
                        </div>
                        """, unsafe_allow_html=True)
                
                # 3. Actions Footer
                st.markdown("---")
                ac1, ac2 = st.columns(2)
                with ac1:
                    st.button("🚀 DISPATCH UNITS", key=f"disp_main_{sel_id}", type="primary", use_container_width=True)
                with ac2:
                    st.button("❌ IGNORE / CLOSE", key=f"ign_main_{sel_id}", use_container_width=True)

            else:
                st.error("Selected call data unavailable.")
        else:
            st.info("Select a call to view details.")

# Auto-refresh logic for active calls
if len([c for c in all_calls.values() if c["status"] not in ["Completed", "Failed", "Error"]]) > 0:
     time.sleep(1)
     st.rerun()
