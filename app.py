import streamlit as st
import random
import time
from datetime import datetime
from PIL import Image, ImageDraw, ImageColor
import pandas as pd

from utils.image_utils import process_image
from utils.vibration import generate_sample_vibration_data, analyze_vibration, plot_vibration_data
from utils.alerts import determine_overall_status

# --- PAGE CONFIG MUST BE FIRST ---
st.set_page_config(page_title="RailGuard AI", page_icon="🚆", layout="wide")

# --- GLOBAL STYLES (No Tailwind) ---
st.markdown("""
<style>
    /* Streamlit Background & Fonts */
    .stApp { background-color: #131313; color: #e5e2e1; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
    
    /* Header Gradient & Premium Look */
    .railguard-title {
        font-size: 2.5rem; 
        font-weight: 900; 
        background: linear-gradient(135deg, #ffb3ae, #ff5351); 
        -webkit-background-clip: text; 
        -webkit-text-fill-color: transparent;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-top: -1rem;
        margin-bottom: 1rem;
    }
    
    /* Glass Panel Markdown Wrappers for Text UI */
    .glass-header { 
        background-color: rgba(32, 31, 31, 0.5); 
        backdrop-filter: blur(15px); 
        border-radius: 0.5rem; 
        border: 1px solid rgba(255, 255, 255, 0.05); 
        padding: 1rem; 
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    /* Modify specific Streamlit elements natively to look premium */
    [data-testid="stMetricValue"] { color: #ffb3ae !important; font-weight: bold; }
    [data-testid="stMetricLabel"] { font-size: 1rem !important; color: #aaaaaa !important; }
</style>
""", unsafe_allow_html=True)

# --- INITIALIZE SESSION STATE ---
if 'image_status' not in st.session_state: st.session_state['image_status'] = "SAFE"
if 'image_confidence' not in st.session_state: st.session_state['image_confidence'] = 0.0
if 'has_vibration_anomaly' not in st.session_state: st.session_state['has_vibration_anomaly'] = False
if 'vibration_analyzed' not in st.session_state: st.session_state['vibration_analyzed'] = False
if 'live_monitoring' not in st.session_state: st.session_state['live_monitoring'] = False
if 'start_time' not in st.session_state: st.session_state['start_time'] = time.time()
if 'log_history' not in st.session_state: st.session_state['log_history'] = []
if 'last_uploaded_file' not in st.session_state: st.session_state['last_uploaded_file'] = None
if 'current_location' not in st.session_state: st.session_state['current_location'] = "Sector Alpha-9 - KM 120"
if 'last_update' not in st.session_state: st.session_state['last_update'] = datetime.now().strftime("%H:%M:%S")

def log_event(status, desc, location):
    now = datetime.now().strftime("%H:%M:%S")
    st.session_state['log_history'].insert(0, {"Time": now, "Status": status, "Description": desc, "Location": location})
    st.session_state['log_history'] = st.session_state['log_history'][:5]

def generate_location():
    sections = ['Sector Alpha-9', 'Sector Beta-2', 'North Corridor', 'South Line', 'Junction Delta']
    return f"{random.choice(sections)} - KM {random.randint(10, 300)}"

# System Health Simulation
health_penalty = len([log for log in st.session_state['log_history'] if log.get('Status') != "SAFE"]) * 5
SystemHealth = max(100 - health_penalty, 30)

# --- MAIN HEADER (Streamlit Markdown) ---
status_badge = "🔴 LIVE" if st.session_state['live_monitoring'] else "⚪ PAUSED"
st.markdown(f"""
    <div class="glass-header">
        <span class="railguard-title">RailGuard AI Dashboard</span>
        <div style="text-align: right;">
            <p style="margin: 0; font-family: monospace; font-size: 1.2rem; color: {'#00e38d' if st.session_state['live_monitoring'] else '#e5e2e1'}; font-weight: bold;">{status_badge}</p>
            <p style="margin: 0; font-family: monospace; font-size: 0.9rem; color: #888;">{st.session_state['last_update']} UTC</p>
        </div>
    </div>
    <br>
""", unsafe_allow_html=True)


# --- NATIVE STREAMLIT CONTROLS ---
col_upl, col_tog = st.columns([1, 1])
with col_upl:
    uploaded_file = st.file_uploader("Upload Track Camera Feed", type=['jpg', 'jpeg', 'png'])
    if uploaded_file is not None and uploaded_file.name != st.session_state['last_uploaded_file']:
        image_pil, status, confidence = process_image(uploaded_file)
        
        # Draw Bounding Box dynamically via PIL instead of HTML overrides
        if status == "FAULT":
            draw = ImageDraw.Draw(image_pil)
            width, height = image_pil.size
            x0, y0 = int(width * 0.3), int(height * 0.4)
            x1, y1 = int(width * 0.6), int(height * 0.7)
            draw.rectangle([x0, y0, x1, y1], outline=ImageColor.getrgb("#ffb3ae"), width=5)

        st.session_state['image_status'] = status
        st.session_state['image_confidence'] = confidence
        st.session_state['last_uploaded_file'] = uploaded_file.name
        st.session_state['display_image'] = image_pil
        
        if status == "FAULT": log_event("CRITICAL", "Visual defect detected by model", st.session_state['current_location'])

with col_tog:
    st.write("<br>", unsafe_allow_html=True)
    st.session_state['live_monitoring'] = st.toggle("Activate Autonomous Monitoring", value=st.session_state['live_monitoring'])

# Backend Simulation Processing
if st.session_state['live_monitoring']:
    vib_df = generate_sample_vibration_data()
    vib_df, has_anomaly = analyze_vibration(vib_df)
    st.session_state['has_vibration_anomaly'] = has_anomaly
    
    fig = plot_vibration_data(vib_df)
    
    # Customize the Matplotlib Chart Theme Natively
    fig.patch.set_facecolor('#1e1e1e')
    for ax in fig.axes: 
        ax.patch.set_facecolor('#1e1e1e')
        ax.xaxis.label.set_color('#e5e2e1')
        ax.yaxis.label.set_color('#e5e2e1')
        ax.title.set_color('#e5e2e1')
        ax.tick_params(colors='#e5e2e1')
        for spine in ax.spines.values():
            spine.set_color('#333333')
            
    st.session_state['fig'] = fig
    st.session_state['vibration_analyzed'] = True
    st.session_state['current_location'] = generate_location()
    st.session_state['last_update'] = datetime.now().strftime("%H:%M:%S")
    
    if has_anomaly:
        log_event("WARNING", "Abnormal telemetry spike", st.session_state['current_location'])

overall_status, message, color_hex, icon = determine_overall_status(
    st.session_state['image_status'], 
    st.session_state['has_vibration_anomaly']
)


# --- NATIVE STREAMLIT LAYOUT (Rows & Columns) ---

st.divider()

# ROW 1: Alerts and Visuals
col_vis, col_alrt = st.columns([1, 1], gap="large")

with col_vis:
    st.subheader("📷 AI Vision Model")
    if 'display_image' in st.session_state:
           st.image(
            st.session_state['display_image'],
            use_container_width=True,
            caption=f"Confidence: {st.session_state['image_confidence']}%"
        )
    else:
        st.info("No visual data captured. Upload an image to analyze the track.")

with col_alrt:
    st.subheader("⚠️ System Alerts")
    
    # Natively styling alerts with standard Streamlit components
    if overall_status == "CRITICAL":
        st.error(f"**CRITICAL FAULT DETECTED**\n\n{message}")
        st.warning("Impact Risk: SEVERE | Time to Failure: EST < 2H")
        st.button("🔴 DISPATCH EMERGENCY REPAIR CREW", type="primary", use_container_width=True)
    elif overall_status == "WARNING":
        st.warning(f"**SYSTEM WARNING**\n\n{message}")
        st.info("Impact Risk: MODERATE | Requires Review")
    else:
        st.success(f"**SYSTEM SECURE**\n\n{message}")
        st.info("Impact Risk: OPTIMAL | Stable")


st.divider()

# ROW 2: Telemetry & Insights
col_tel, col_met = st.columns([1, 1], gap="large")

with col_tel:
    st.subheader("📈 Vibration Telemetry (Analyzer)")
    if st.session_state.get('vibration_analyzed') and st.session_state.get('fig') is not None:
        st.pyplot(st.session_state['fig'])
    else:
        st.info("Awaiting Telemetry Sync... Activate Autonomous Monitoring to view realtime charts.")

with col_met:
    st.subheader("📊 System Insights")
    m1, m2 = st.columns(2)
    m3, m4 = st.columns(2)
    
    # Native Streamlit Metrics Output
    m1.metric("Location", st.session_state['current_location'].split(' - ')[0], st.session_state['current_location'].split(' - ')[1])
    m2.metric("CNN Confidence", f"{st.session_state['image_confidence']}%", "Model Active")
    
    vib_stat = 'Anomaly' if st.session_state['has_vibration_anomaly'] else 'Normal'
    vib_delta = '- Critical' if st.session_state['has_vibration_anomaly'] else 'Optimal'
    m3.metric("Telemetry Status", vib_stat, vib_delta, delta_color="inverse")
    
    heath_delta = "Stable" if SystemHealth == 100 else "Degrading"
    m4.metric("Calculated Health", f"{SystemHealth}%", heath_delta)

st.divider()

# ROW 3: Event Logs
st.subheader("📋 Live Event Logs")
if not st.session_state['log_history']: 
    st.info("No active logs. Awaiting sensor inputs...")
else:
    # Native Streamlit Dataframe display for logs
    log_df = pd.DataFrame(st.session_state['log_history'])
    st.dataframe(log_df, use_container_width=True, hide_index=True)


# --- REFRESH LOOP ---
if st.session_state['live_monitoring']:
    time.sleep(3.5)
    st.rerun()
