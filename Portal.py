import streamlit as st
import folium
from streamlit_folium import st_folium
import requests
import pandas as pd
from datetime import datetime
import time
from streamlit_autorefresh import st_autorefresh

# --- CONFIGURATION & STYLING ---
st.set_page_config(
    page_title="TRINETRA PORTAL | Command Center",
    page_icon="🪤",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load Custom CSS
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

try:
    local_css("assets/custom.css")
except FileNotFoundError:
    pass

# Auto-refresh every 10 seconds
count = st_autorefresh(interval=60000, key="framer")

# --- API CONSTANTS ---
API_BASE_URL = "https://honeypot-api-production-3c37.up.railway.app" 

def fetch_intel_data():
    """Fetches real-time dashboard data from the API."""
    try:
        response = requests.get(f"{API_BASE_URL}/api/dashboard", timeout=5)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    
    # Return empty/zero data when API fails or sends nothing
    return {
        "incidents": [],
        "global_metrics": {
            "total_calls": 0,
            "fraud_prevented_inr": 0
        }
    }

# --- HEADER ---
st.markdown(
    """
        <div style='display: flex; align-items: center; gap: 12px; margin-bottom: 24px;'>
            <h1 style='margin:0; font-size:2.2rem;'>TRINETRA PORTAL</h1>
            <div style='width:12px; height:12px; background:#00e87b; border-radius:50%;
                        animation: pulse 2s infinite;'></div>
            <span style='color:#94a3b8; font-size:0.9rem;'>LIVE FEED ACTIVE</span>
        </div>
        <style>
            @keyframes pulse {
                0% { box-shadow:0 0 0 0 rgba(0,232,123,0.4); }
                70% { box-shadow:0 0 0 10px rgba(0,232,123,0); }
                100% { box-shadow:0 0 0 0 rgba(0,232,123,0); }
            }
            .nav-item {
                color: #94a3b8;
                font-size: 0.9rem;
                font-weight: 500;
            }
        </style>
    """,
    unsafe_allow_html=True)

# --- NAVBAR ---
nav1, nav2, nav3, nav4 = st.columns([2, 3, 4, 2])
with nav1:
    st.button("RESET NEURAL FEED", use_container_width=True)
with nav2:
    st.markdown("<div style='padding-top: 8px; text-align: center;'><span style='color: #10b981; font-weight: bold;'>🟢 Operational Status: NOMINAL</span></div>", unsafe_allow_html=True)
with nav3:
    st.markdown("<div style='padding-top: 8px; text-align: center;'><span class='nav-item'>TRAP ANALYSIS v1.0 | Intelligence Command Center</span></div>", unsafe_allow_html=True)
with nav4:
    st.markdown("<div style='padding-top: 8px; text-align: right;'><span class='nav-item'>HackForIndia 2026</span></div>", unsafe_allow_html=True)

st.markdown("<hr style='margin-top: 10px; margin-bottom: 24px; border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)

# --- KPI SECTION ---
data = fetch_intel_data()
flags = data.get('incidents', [])
metrics = data.get('global_metrics', {})

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Threats Intercepted",
        value=f"{len(flags)}",
        delta="LIVE" if len(flags) > 0 else "NO DATA"
    )

with col2:
    st.metric(
        label="AI Engagements",
        value=f"{metrics.get('total_calls', 0)}",
        delta="SESSION"
    )

with col3:
    high_risk_count = sum(1 for f in flags if str(f.get('risk', '')).upper() == 'HIGH')
    st.metric(
        label="High Risk Flags",
        value=f"{high_risk_count}",
        delta="CRITICAL" if high_risk_count > 0 else "SAFE",
        delta_color="inverse" if high_risk_count > 0 else "normal"
    )

with col4:
    fraud_val = metrics.get('fraud_prevented_inr', 0)
    st.metric(
        label="Est. Fraud Prevented",
        value=f"₹{fraud_val:,}",
        delta="FINANCIAL"
    )

# --- LIVE INDICATORS ---
st.markdown("### 📈 Live Indicators")
col_a, col_b = st.columns(2)
with col_a:
    # Progress bar visualizing AI engagements as % of a 200‑call target
    progress = min(metrics.get('total_calls', 0) / 200, 1.0)
    st.progress(progress)
    st.caption("AI Engagements Progress")
with col_b:
    st.markdown(
        f"""<div style='font-size:1.5rem; color:var(--accent-cyan);
                animation: counter-glow 2s infinite;'>
                Total Flagged IPs: {len(flags)}
            </div>""",
        unsafe_allow_html=True,
    )


# --- MAIN CONTENT ---
tab1, tab2, tab3 = st.tabs(["🌍 INTEL MAP", "📋 LIVE INCIDENT FEED", "📂 DECRYPTION VAULT"] )

with tab1:
    st.markdown("### REAL-TIME SCAMMER GEOLOCATION")
    
    # Initialize Map
    m = folium.Map(location=[20.5937, 78.9629], zoom_start=5, tiles="CartoDB dark_matter")
    
    # Add Heatmap points / Markers
    for point in flags:
        lat = point.get('lat', 0)
        lon = point.get('lon', 0)
        risk = str(point.get('risk', 'LOW')).upper()
        
        # Color based on risk
        color = '#ef4444' if risk == 'HIGH' else '#f59e0b' if risk == 'MEDIUM' else '#10b981'
        
        folium.CircleMarker(
            location=[lat, lon],
            radius=8,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7,
            popup=f"IP: {point.get('ip', 'N/A')} | Type: {point.get('fraud_type', 'Unknown')}"
        ).add_to(m)
    
    # Display Map
    st_folium(m, width="100%", height=500)
    
    st.markdown("""
        <div style='font-family: monospace; font-size: 0.7rem; color: #94a3b8; margin-top: 10px;'>
            SYSTEM NOTE: Coordinates derived from honeytrap IP capture via API v2.1. Fallback geo-location applied to rate-limited pings.
        </div>
    """, unsafe_allow_html=True)

with tab2:
    st.markdown("### RECENTLY FLAGGED IPS")
    
    html_feed = ""
    for point in flags:
        ip = point.get('ip', 'Unknown')
        fraud = point.get('fraud_type', 'Unknown')
        risk = str(point.get('risk', 'LOW')).upper()
        calls = point.get('api_calls', 0)
        
        # Format timestamp safely
        ts_raw = point.get('timestamp', '')
        try:
            if "." in ts_raw:
                ts_obj = datetime.strptime(ts_raw, "%Y-%m-%dT%H:%M:%S.%f")
            else:
                ts_obj = datetime.strptime(ts_raw, "%Y-%m-%dT%H:%M:%SZ")
            ts = ts_obj.strftime("%H:%M:%S UTC")
        except:
            ts = ts_raw
            
        badge_class = f"badge-{risk.lower()}"
        
        html_feed += f"""
        <div class="incident-card">
            <div class="incident-main">
                <div class="incident-ip">{ip}</div>
                <div class="incident-meta">
                    <span class="badge {badge_class}">{risk} RISK</span>
                    <span class="badge badge-outline">{fraud}</span>
                </div>
            </div>
            <div class="incident-stats">
                <div style="font-weight:700; color:#fff;">{calls} Calls</div>
                <div class="incident-time">{ts}</div>
            </div>
        </div>
        """
        
    if html_feed:
        st.markdown(html_feed, unsafe_allow_html=True)
    else:
        st.info("No recent incidents reported by the Live API.")

with tab3:
    st.markdown("### ZERO-KNOWLEDGE EVIDENCE VAULT")
    
    token = st.text_input("ENTER POLICE DECRYPTION KEY (6-CHAR TOKEN)", placeholder="e.g. A9X-2B1")
    
    if token:
        st.info(f"VERIFYING TOKEN: {token}...")
        time.sleep(1) # Simulated network delay
        
        # Mock Transcript for Demo
        st.markdown(f"""
            <div style='background: #000; padding: 20px; border-left: 3px solid #00f3ff; font-family: "JetBrains Mono", monospace;'>
                <p style='color: #00f3ff;'>[SYSTEM] ACCESS GRANTED. DECRYPTING CHAT TRANSCRIPT...</p>
                <p style='color: #94a3b8;'>[OFFICER] TOKEN: {token}</p>
                <hr style='border-color: #1a1a1a;'>
                <p style='color: #fff;'><span style='color: #ffaa00;'>SCAMMER:</span> Hello, you have won ₹1,00,000. Please share your UPI ID.</p>
                <p style='color: #fff;'><span style='color: #00f3ff;'>AI_AGENT:</span> Oh wow! I really need that money for my sister's wedding. Is my ID enough?</p>
                <p style='color: #fff;'><span style='color: #ffaa00;'>SCAMMER:</span> Yes, just tell me the ID. Fast.</p>
                <p style='color: #fff;'><span style='color: #00f3ff;'>AI_AGENT:</span> It is rahul.pay@upi. But wait, my bank says I need a verification link first?</p>
                <p style='color: #fff;'><span style='color: #ffaa00;'>SCAMMER:</span> Click this: http://trinetra.live/receipt/tx_8392 (TRAP SET)</p>
                <p style='color: #00f3ff;'>[SYSTEM] SCAMMER IP CAPTURED: 103.22.141.66</p>
                <p style='color: #00f3ff;'>[SYSTEM] LAT: 28.61 | LON: 77.20 (DELHI, IN)</p>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.warning("Please enter a valid decryption token from a Victim's Incident Report PDF.")
