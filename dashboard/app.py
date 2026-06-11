import sys
import os

# Ensure the root directory is in python path so local modules are visible
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
import json
import datetime

# Import python simulation modules
from python_simulation.gps_reader import generate_scenario_data, SAFE_LAT, SAFE_LON
from python_simulation.geofence import check_geofence
from python_simulation.theft_detector import detect_theft_status
from python_simulation.logger import save_log
from python_simulation.report_generator import generate_pdf_report

# --------------------------------------------------
# PAGE CONFIGURATION (Minimalist Corporate Blue)
# --------------------------------------------------
st.set_page_config(
    page_title="IoT FleetGuard - Corporate Fleet Telematics",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Minimalist Corporate Blue Design
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');

        /* Global Theme - Deep Slate & Navy */
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            background-color: #0B0F19;
            color: #E2E8F0;
        }

        .main {
            background-color: #0B0F19;
        }

        /* Corporate Title Header */
        .title-gradient {
            background: linear-gradient(90deg, #2563EB, #60A5FA);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-family: 'Outfit', sans-serif;
            font-weight: 800;
            font-size: 2.6rem;
            margin-bottom: 0px;
            padding-bottom: 4px;
        }
        
        .subtitle-text {
            color: #64748B;
            font-size: 1.05rem;
            font-family: 'Inter', sans-serif;
            margin-top: -8px;
            margin-bottom: 25px;
        }

        /* Minimalist Metric Cards */
        .metric-card {
            background: #111827;
            border: 1px solid #1F2937;
            padding: 20px;
            border-radius: 12px;
            text-align: left;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            transition: all 0.2s ease-in-out;
            position: relative;
            overflow: hidden;
        }
        
        .metric-card:hover {
            transform: translateY(-2px);
            border-color: #3B82F6;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.2);
        }

        /* Solid corporate indicator bars */
        .bar-speed::before { content: ''; position: absolute; top: 0; left: 0; width: 100%; height: 4px; background: #3B82F6; }
        .bar-dist::before { content: ''; position: absolute; top: 0; left: 0; width: 100%; height: 4px; background: #64748B; }
        .bar-safe::before { content: ''; position: absolute; top: 0; left: 0; width: 100%; height: 4px; background: #10B981; }
        .bar-theft::before { content: ''; position: absolute; top: 0; left: 0; width: 100%; height: 4px; background: #EF4444; }
        .bar-warn::before { content: ''; position: absolute; top: 0; left: 0; width: 100%; height: 4px; background: #F59E0B; }
        .bar-lock::before { content: ''; position: absolute; top: 0; left: 0; width: 100%; height: 4px; background: #1D4ED8; }

        .metric-title {
            color: #9CA3AF;
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 6px;
        }
        
        .metric-value {
            color: #F9FAFB;
            font-family: 'Outfit', sans-serif;
            font-size: 24px;
            font-weight: 700;
        }

        /* Custom Corporate Banners */
        .custom-alert-theft {
            background: rgba(239, 68, 68, 0.08);
            border-left: 4px solid #EF4444;
            color: #F87171;
            padding: 14px 18px;
            border-radius: 8px;
            margin: 15px 0;
            font-size: 0.95rem;
            font-weight: 500;
        }
        
        .custom-alert-warn {
            background: rgba(245, 158, 11, 0.08);
            border-left: 4px solid #F59E0B;
            color: #FBBF24;
            padding: 14px 18px;
            border-radius: 8px;
            margin: 15px 0;
            font-size: 0.95rem;
            font-weight: 500;
        }

        .custom-alert-safe {
            background: rgba(16, 185, 129, 0.06);
            border-left: 4px solid #10B981;
            color: #34D399;
            padding: 14px 18px;
            border-radius: 8px;
            margin: 15px 0;
            font-size: 0.95rem;
            font-weight: 500;
        }

        /* Clean Corporate Buttons */
        div.stButton > button {
            background: #2563EB;
            color: #FFFFFF !important;
            border: 1px solid #1D4ED8;
            padding: 8px 18px;
            border-radius: 6px;
            font-weight: 500;
            font-size: 0.95rem;
            box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
            transition: all 0.15s ease-in-out;
        }
        
        div.stButton > button:hover {
            background: #1D4ED8;
            border-color: #1E40AF;
            transform: translateY(-1px);
        }
        
        div.stButton > button:active {
            transform: translateY(0);
        }

        /* Danger state button overrides */
        .stButton button[aria-label*="LOCK"], .stButton button[aria-label*="Lock"] {
            background: #DC2626 !important;
            border-color: #B91C1C !important;
        }
        .stButton button[aria-label*="LOCK"]:hover, .stButton button[aria-label*="Lock"]:hover {
            background: #B91C1C !important;
            border-color: #991B1B !important;
        }

        /* Scrollbars */
        ::-webkit-scrollbar { width: 6px; height: 6px; }
        ::-webkit-scrollbar-track { background: #0B0F19; }
        ::-webkit-scrollbar-thumb { background: #374151; border-radius: 3px; }
    </style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# CONFIG & STATE MANAGEMENT
# --------------------------------------------------
CONTROL_FILE = "data/vehicle_control.json"
LOG_FILE = "outputs/location_log.csv"

# Initialize control file if missing
if not os.path.exists("data"):
    os.makedirs("data", exist_ok=True)

if not os.path.exists(CONTROL_FILE):
    with open(CONTROL_FILE, "w") as f:
        json.dump({"locked": False, "last_command_time": str(datetime.datetime.now())}, f)

# Helper function to read lock status
def get_lock_status():
    try:
        with open(CONTROL_FILE, "r") as f:
            data = json.load(f)
            return data.get("locked", False)
    except Exception:
        return False

# Helper function to write lock status
def set_lock_status(locked):
    with open(CONTROL_FILE, "w") as f:
        json.dump({
            "locked": locked,
            "last_command_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }, f)

# --------------------------------------------------
# SIDEBAR CONTROLLER (Virtual Environment Setup)
# --------------------------------------------------
st.sidebar.markdown("<h2 style='text-align: center; color: #3B82F6; font-family: Outfit;'>🛡️ Control Center</h2>", unsafe_allow_html=True)
st.sidebar.markdown("<p style='text-align: center; color: #4B5563; font-size:0.85rem;'>Remote Command Panel</p>", unsafe_allow_html=True)
st.sidebar.markdown("---")

# Section: Remote Engine Immobilizer (Relay Control Switch)
st.sidebar.subheader("🔒 Engine Immobilizer")
current_locked = get_lock_status()

if current_locked:
    st.sidebar.error("⚠️ ENGINE IS IMMOBILIZED")
    if st.sidebar.button("🔓 SEND UNLOCK COMMAND", key="unlock_btn", use_container_width=True):
        set_lock_status(False)
        st.toast("Ignition unlocked. Relay contacts closed.", icon="🔓")
        st.rerun()
else:
    st.sidebar.success("🟢 ENGINE IS RUNNING")
    if st.sidebar.button("🔒 SEND LOCK COMMAND", key="lock_btn", use_container_width=True):
        set_lock_status(True)
        st.toast("Ignition locked. Relay contacts opened.", icon="🔒")
        st.rerun()

st.sidebar.markdown("---")

# Section: Scenario Simulation Engine (Student Simulation Setup)
st.sidebar.subheader("🛰️ Virtual Scenario Simulator")
sim_scenario = st.sidebar.selectbox(
    "Select Telemetry Path:",
    ["Normal", "Parked", "Stolen", "Geofence Breach"]
)

sim_steps = st.sidebar.slider("Simulation Datapoints", min_value=10, max_value=50, value=25)

if st.sidebar.button("🚀 Run Simulation Path", use_container_width=True):
    with st.spinner("Generating vehicle path and processing geofence checks..."):
        # 1. Fetch current lock state to enforce theft condition matching
        lock_state = get_lock_status()
        
        # 2. Generate GPS coords based on scenario
        raw_gps = generate_scenario_data(scenario=sim_scenario, lock_state=lock_state, num_steps=sim_steps)
        
        # 3. Process each record through Geofence and Theft engines
        processed_logs = []
        for index, row in raw_gps.iterrows():
            lat = row["latitude"]
            lon = row["longitude"]
            speed = row["speed"]
            
            # Check geofence (500m radius)
            inside_geofence, distance = check_geofence(lat, lon)
            
            # Evaluate theft security status
            status, alert_type = detect_theft_status(inside_geofence, lock_state, speed)
            
            processed_logs.append({
                "timestamp": row["timestamp"],
                "latitude": lat,
                "longitude": lon,
                "speed": speed,
                "status": status,
                "alert_type": alert_type,
                "distance_m": distance
            })
            
        # 4. Save to CSV
        save_log(processed_logs)
        
        # 5. Compile PDF report programmatically
        generate_pdf_report()
        st.toast(f"Simulation completed for {sim_scenario}!", icon="✅")
        st.rerun()

# --------------------------------------------------
# DASHBOARD LAYOUT & ANALYTICS
# --------------------------------------------------

# Check if log data exists
if not os.path.exists(LOG_FILE):
    st.markdown("<h1 class='title-gradient'>🚗 IoT FleetGuard Telematics</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle-text'>Corporate dashboard visualizing location telemetry and geofence tracking.</p>", unsafe_allow_html=True)
    st.warning("⚠️ No telemetry logs found. Please select a scenario in the sidebar and click 'Run Simulation Path' to launch the virtual tracker.")
    st.stop()

# Load log data
df = pd.read_csv(LOG_FILE)
latest_record = df.iloc[-1]
total_records = len(df)

latest_lat = latest_record["latitude"]
latest_lon = latest_record["longitude"]
latest_speed = latest_record["speed"]
latest_status = latest_record["status"]
latest_alert = latest_record.get("alert_type", "NONE")
latest_dist = latest_record.get("distance_m", 0.0)

# --- HEADER SECTION ---
st.markdown("<h1 class='title-gradient'>🚗 IoT FleetGuard Telematics</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle-text'>Corporate dashboard visualizing location telemetry, safe zones, and engine immobilization status.</p>", unsafe_allow_html=True)

# --- KPI METRICS ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
        <div class="metric-card bar-speed">
            <div class="metric-title">⚡ Current Speed</div>
            <div class="metric-value">{latest_speed} <span style="font-size:13px; color:#4B5563; font-weight:normal;">km/h</span></div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="metric-card bar-dist">
            <div class="metric-title">📍 Geofence Displacement</div>
            <div class="metric-value">{latest_dist:.1f} <span style="font-size:13px; color:#4B5563; font-weight:normal;">m</span></div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    if latest_status == "THEFT DETECTED":
        status_class = "bar-theft"
        status_color = "#EF4444"
        status_icon = "🚨"
    elif latest_status == "GEOFENCE BREACH":
        status_class = "bar-warn"
        status_color = "#F59E0B"
        status_icon = "⚠️"
    else:
        status_class = "bar-safe"
        status_color = "#10B981"
        status_icon = "✅"
    
    st.markdown(f"""
        <div class="metric-card {status_class}">
            <div class="metric-title">🛡️ Security Status</div>
            <div class="metric-value" style="color: {status_color};">{status_icon} {latest_status}</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    lock_status_text = "IMMOBILIZED" if current_locked else "ACTIVE"
    lock_color = "#EF4444" if current_locked else "#3B82F6"
    st.markdown(f"""
        <div class="metric-card bar-lock">
            <div class="metric-title">🔑 Engine Relay State</div>
            <div class="metric-value" style="color: {lock_color};">{lock_status_text}</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)

# --- ALERT MESSAGE BANNER (Corporate Border Left) ---
if latest_status == "THEFT DETECTED":
    st.markdown(f"""
        <div class="custom-alert-theft">
            <b>SECURITY BREACH DETECTED:</b> Theft condition met. Remote engine immobilization active. Alert: <b>{latest_alert}</b>.
        </div>
    """, unsafe_allow_html=True)
elif latest_status == "GEOFENCE BREACH":
    st.markdown(f"""
        <div class="custom-alert-warn">
            <b>GEOFENCE NOTICE:</b> Asset resides outside safe boundaries. Displacement: <b>{latest_dist:.1f} meters</b>.
        </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
        <div class="custom-alert-safe">
            <b>SYSTEM PROTECTED:</b> Asset is tracking inside authorized geofence limits.
        </div>
    """, unsafe_allow_html=True)

# --- CORE COLUMNS (MAP & CHARTS) ---
map_col, chart_col = st.columns([3, 2])

with map_col:
    st.subheader("🛰️ Live Tracking Map & Safe Boundary")
    
    # Render Folium map centered on current location
    m = folium.Map(location=[latest_lat, latest_lon], zoom_start=15)
    
    # Add Safe Boundary Circle (500m geofence)
    folium.Circle(
        location=[SAFE_LAT, SAFE_LON],
        radius=500,
        popup="Predefined Safe Zone (500m)",
        color="#2563EB",
        fill=True,
        fill_opacity=0.08
    ).add_to(m)
    
    # Add Safe Center Marker
    folium.Marker(
        location=[SAFE_LAT, SAFE_LON],
        popup="Safe Center (Base Station)",
        icon=folium.Icon(color="blue", icon="home", prefix="fa")
    ).add_to(m)
    
    # Add vehicle path polyline
    path_coords = df[["latitude", "longitude"]].values.tolist()
    folium.PolyLine(
        path_coords,
        color="#2563EB",
        weight=4,
        opacity=0.8,
        tooltip="Vehicle Path"
    ).add_to(m)
    
    # Add Current Vehicle pin
    vehicle_color = "blue"
    if latest_status == "THEFT DETECTED":
        vehicle_color = "red"
    elif latest_status == "GEOFENCE BREACH":
        vehicle_color = "orange"
        
    folium.Marker(
        location=[latest_lat, latest_lon],
        popup=f"Current Coordinates: {latest_lat}, {latest_lon}<br>Speed: {latest_speed} km/h<br>Status: {latest_status}",
        icon=folium.Icon(color=vehicle_color, icon="car", prefix="fa")
    ).add_to(m)
    
    # Plot alert locations if any
    alerts_df = df[df["status"].isin(["THEFT DETECTED", "GEOFENCE BREACH"])]
    for idx, row in alerts_df.iterrows():
        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            popup=f"🚨 {row['status']}: {row['alert_type']}<br>Speed: {row['speed']} km/h",
            icon=folium.Icon(color="red" if row["status"] == "THEFT DETECTED" else "orange", icon="warning", prefix="fa")
        ).add_to(m)
        
    st_folium(m, width="100%", height=450, returned_objects=[])

with chart_col:
    st.subheader("⚡ Speed Profile & Analytics")
    
    # Plotly Speed Profile chart
    fig_speed = px.line(
        df, 
        y="speed", 
        title="Vehicle Speed Chart",
        labels={"index": "Time Sequence", "speed": "Speed (km/h)"},
        markers=True,
        template="plotly_dark"
    )
    fig_speed.update_traces(line_color="#2563EB", line_width=3, marker=dict(size=8, color="#60A5FA"))
    fig_speed.update_layout(
        plot_bgcolor="#111827",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=40, b=20),
        font_family="Inter",
        xaxis=dict(showgrid=True, gridcolor="#1F2937"),
        yaxis=dict(showgrid=True, gridcolor="#1F2937")
    )
    st.plotly_chart(fig_speed, use_container_width=True)
    
    # Quick Navigation
    google_maps_url = f"https://maps.google.com/?q={latest_lat},{latest_lon}"
    st.markdown("### 🗺️ Telemetry Navigators")
    st.link_button("🌐 View Current Coordinates on Google Maps", google_maps_url, use_container_width=True)

st.markdown("---")

# --- DETAILED LOGS & DOWNLOADS ---
log_col, download_col = st.columns([3, 1])

with log_col:
    st.subheader("📋 Coordinate Log History")
    st.dataframe(
        df[["timestamp", "latitude", "longitude", "speed", "status", "alert_type", "distance_m"]], 
        use_container_width=True
    )

with download_col:
    st.subheader("📥 Export Telematics")
    
    # Download CSV
    csv_data = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📄 Download CSV Report",
        data=csv_data,
        file_name=f"fleetguard_report_{datetime.date.today()}.csv",
        mime="text/csv",
        use_container_width=True
    )
    
    # Download PDF
    pdf_path = "outputs/vehicle_report.pdf"
    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()
        st.download_button(
            label="📕 Download PDF Report",
            data=pdf_bytes,
            file_name=f"fleetguard_report_{datetime.date.today()}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    else:
        st.warning("Generate PDF by running a simulation path.")
