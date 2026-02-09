import streamlit as st
import contextlib
import pandas as pd
import os
import requests
import json
import numpy as np
from streamlit_lottie import st_lottie
import backend  # The new Backend Module

# --- Configuration ---
st.set_page_config(page_title="SENTINEL | COMMAND CENTER", page_icon="🛡️", layout="wide")

# --- MASTER BLUEPRINT: DEEP SPACE THEME ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=JetBrains+Mono:wght@400;700&display=swap');
    
    /* GLOBAL AESTHETIC */
    .stApp {
        background: radial-gradient(circle at center, #0a192f 0%, #020c1b 100%);
    }
    .stApp::before {
        content: "";
        position: fixed;
        top: 0; left: 0; width: 100vw; height: 100vh;
        background-image: radial-gradient(rgba(0, 212, 255, 0.05) 1px, transparent 1px);
        background-size: 30px 30px;
        pointer-events: none;
        z-index: 0;
    }
    
    /* TYPOGRAPHY */
    h1, h2, h3, .stMetricLabel { font-family: 'Orbitron', sans-serif !important; letter-spacing: 2px; text-transform: uppercase; color: #00D4FF !important; }
    p, div, input, label { font-family: 'JetBrains Mono', monospace; color: #E0E6ED; }
    
    /* GLASSMORPHISM CARDS */
    .glass-container {
        background: rgba(10, 25, 47, 0.7);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(0, 212, 255, 0.2);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.5);
        border-radius: 15px;
        padding: 30px;
        margin-bottom: 30px;
        position: relative;
        overflow: hidden;
    }
    
    /* VERDICT SHIELD */
    .verdict-card {
        padding: 25px;
        border-radius: 12px;
        text-align: center;
        margin-top: 15px;
        transition: all 0.3s ease;
        text-transform: uppercase;
        font-family: 'Orbitron';
    }
    .v-malign {
        background: rgba(255, 75, 75, 0.15);
        border: 2px solid #FF4B4B;
        box-shadow: 0 0 40px rgba(255, 75, 75, 0.6), inset 0 0 20px rgba(255, 75, 75, 0.3);
        animation: pulse-red 1.5s infinite;
    }
    .v-benign {
        background: rgba(0, 255, 65, 0.1);
        border: 2px solid #00FF41;
        box-shadow: 0 0 30px rgba(0, 255, 65, 0.4), inset 0 0 10px rgba(0, 255, 65, 0.2);
    }
    @keyframes pulse-red { 0% { box-shadow: 0 0 20px rgba(255, 75, 75, 0.4); } 50% { box-shadow: 0 0 50px rgba(255, 75, 75, 0.9); } 100% { box-shadow: 0 0 20px rgba(255, 75, 75, 0.4); } }

    /* UI COMPONENTS */
    .stButton > button {
        background: transparent;
        border: 1px solid #00D4FF;
        color: #00D4FF;
        font-family: 'Orbitron';
        letter-spacing: 1.5px;
        transition: 0.3s;
    }
    .stButton > button:hover {
        background: rgba(0, 212, 255, 0.1);
        box-shadow: 0 0 20px rgba(0, 212, 255, 0.6);
        color: #fff;
    }
    
    /* SLIDER GLOW */
    div[data-baseweb="slider"] > div {
        background: linear-gradient(90deg, #00d4ff, #ff4b4b);
        height: 6px;
        box-shadow: 0 0 15px rgba(0, 212, 255, 0.5);
    }
</style>
""", unsafe_allow_html=True)

# --- Initialize Engine ---
@st.cache_resource
def get_engine():
    return backend.InsiderThreatEngine()

@st.cache_resource
def get_simulator():
    return backend.FeatureSimulator()

ENGINE = get_engine()
SIMULATOR = get_simulator()

TEST_FILE = '../data/processed/testing.csv'
ARTIFACTS_DIR = '../artifacts'

# --- Lottie Loader ---
@st.cache_data
def load_lottieurl(url: str):
    try:
        r = requests.get(url, timeout=5)
        if r.status_code != 200: return None
        return r.json()
    except: return None

lottie_scan = load_lottieurl("https://assets10.lottiefiles.com/packages/lf20_5tl1xxnz.json")

# --- Sidebar Navigation & Status ---
with st.sidebar:
    # 1. Branding & Session
    lottie_security = load_lottieurl("https://assets5.lottiefiles.com/packages/lf20_qp1q7mct.json")
    st_lottie(lottie_security, height=150, key="security_sidebar")
    
    # Security Badge
    st.markdown("""
    <div style="background: rgba(0, 212, 255, 0.1); border: 1px solid #00D4FF; padding: 10px; border-radius: 5px; text-align: center; margin-bottom: 20px; box-shadow: 0 0 15px rgba(0, 212, 255, 0.2);">
        <span style="color: #fff; font-size: 0.8rem;">ID:</span> <span style="font-family: 'Orbitron'; color: #00D4FF; font-weight: bold;">ADMIN_ALPHA</span>
        <div style="display: flex; align-items: center; justify-content: center; gap: 5px; font-size: 0.6rem; color: #00FF41; margin-top: 5px; letter-spacing: 1px;">
            <div style="width: 6px; height: 6px; background: #00FF41; border-radius: 50%; box-shadow: 0 0 8px #00FF41; animation: blink 1s infinite;"></div>
            LIVE UPLINK
        </div>
        <style>@keyframes blink { 0% { opacity: 1; } 50% { opacity: 0.4; } 100% { opacity: 1; } }</style>
    </div>
    """, unsafe_allow_html=True)
    
    # 2. Module Navigation
    st.markdown("### 🧭 MODULE SELECTION")
    selected_module = st.radio(
        "Navigate to:", 
        ["THREAT ANALYTICS", "ATTACK SIMULATOR", "ENTITY PROFILING"],
        label_visibility="collapsed"
    )
    st.markdown("---")
    
    # 3. System Monitor (Traffic & Health)
    st.markdown("### 📡 SYSTEM TELEMETRY")
    
    # Traffic Sparkline
    st.caption("NETWORK TRAFFIC [LIVE]")
    traffic_data = pd.DataFrame(
        np.random.randn(20, 1),
        columns=['Traffic']
    )
    st.line_chart(traffic_data, height=80)
    

    
    st.markdown("---")
    st.caption("v2.4.0 | SHIELD-AI")

def styled_header(text, tag="h2"):
    st.markdown(f'<{tag} style="color: #00d4ff; text-shadow: 0 0 15px rgba(0, 212, 255, 0.5); margin-top:0;">{text}</{tag}>', unsafe_allow_html=True)

# --- UI Loader ---
@contextlib.contextmanager
def master_loader(text="INITIALIZING SYSTEM..."):
    loader_placeholder = st.empty()
    css_scan = """
    <div style="position:fixed;top:0;left:0;width:100vw;height:100vh;background:rgba(5,11,24,0.96);z-index:999999;display:flex;flex-direction:column;align-items:center;justify-content:center;">
        <div style="width:100%;height:2px;background:#00D4FF;box-shadow:0 0 20px #00D4FF;animation:scan 1.5s infinite;"></div>
        <div style="margin-top:20px;font-family:'Orbitron';color:#00D4FF;letter-spacing:5px;">""" + text + """</div>
        <style>@keyframes scan { 0% {top:10%;opacity:0;} 50% {opacity:1;} 100% {top:90%;opacity:0;} }</style>
    </div>
    """
    loader_placeholder.markdown(css_scan, unsafe_allow_html=True)
    try: yield
    finally: loader_placeholder.empty()

# --- MAIN CONTENT RENDER ---

# Page Header
st.title(f"{selected_module}")
st.markdown("---")

if selected_module == "THREAT ANALYTICS":

    st.markdown('<div class="glass-container">', unsafe_allow_html=True)
    styled_header("THREAT ANALYTICS ENGINE [BATCH]")
    
    if st.button("INGEST TELEMETRY DATA"):
        # --- CUSTOM COMMAND SYSTEM LOAD ---
        st.markdown("""
        <style>
            /* Custom Styling for the Streamlit Progress Bar */
            div[data-baseweb="progress-bar"] > div > div {
                background: linear-gradient(90deg, #00d4ff, #005f73, #00d4ff);
                background-size: 200% 100%;
                animation: gradient-move 2s linear infinite;
                box-shadow: 0 0 15px rgba(0, 212, 255, 0.6);
                height: 6px !important;
                border-radius: 10px;
            }
            @keyframes gradient-move {
                0% { background-position: 100% 0%; }
                100% { background-position: -100% 0%; }
            }
            /* Styling the 'DECRYPTING' text animation */
            .decrypt-text {
                font-family: 'Orbitron', sans-serif;
                color: #00D4FF;
                letter-spacing: 5px;
                text-align: center;
                animation: glitch 1s linear infinite;
                margin-bottom: 20px;
            }
            @keyframes glitch {
                0% { opacity: 1; } 50% { opacity: 0.7; transform: skewX(2deg); } 100% { opacity: 1; }
            }
        </style>
        """, unsafe_allow_html=True)


        if not os.path.exists(TEST_FILE):
             st.error(f"{TEST_FILE} missing.")
        else:
            df = pd.read_csv(TEST_FILE)
            
            # --- New Real-Time Loading Interface ---
            status_placeholder = st.empty()
            prog_placeholder = st.empty()
            
            results = []
            correct, processed = 0, 0
            total_records = len(df)

            # localized "DECRYPTING" visual
            status_placeholder.markdown('<div class="decrypt-text">DECRYPTING LOGS...</div>', unsafe_allow_html=True)
            prog = prog_placeholder.progress(0)
            
            for i, row in df.iterrows():
                # Simulate processing delay for effect
                if i % 10 == 0: 
                    import time
                    time.sleep(0.005)
                
                raw_src = row.get('source', row.get('source_file', ''))
                domain = ENGINE.clean_source_name(raw_src)
                actual_raw = row.get('is_insider_threat', row.get('target', None))
                
                if domain and actual_raw is not None:
                    try:
                        actual = int(float(actual_raw))
                        final_df = ENGINE.prepare_vector(domain, row.to_dict())
                        if final_df is not None:
                            pred, conf = ENGINE.predict_vector(domain, final_df)
                            match = (pred == actual)
                            if match: correct += 1
                            processed += 1
                            results.append({"User": row.get('User_ID','Unk'), "Source": domain, "Actual": actual, "Predicted": pred, "Result": "✅" if match else "❌"})
                    except: pass
                
                # Update bar in real-time
                if i % 10 == 0:  # Higher frequency for smoother motion
                    prog.progress(min((i + 1) / total_records, 1.0))
            
            # Clear loader and show success
            prog.progress(100)
            status_placeholder.success(f"ACCESS GRANTED: {len(df)} records decrypted.")
            prog_placeholder.empty() # Remove bar after completion
            
            if processed > 0:
                acc = (correct/processed)*100
                st.metric("NEURAL ACCURACY", f"{acc:.1f}%")
                st.dataframe(pd.DataFrame(results), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

elif selected_module == "ATTACK SIMULATOR":
    st.markdown('<div class="glass-container">', unsafe_allow_html=True)
    styled_header("BEHAVIORAL ATTACK SIMULATOR")
    
    # --- ANTI-GRAVITY UI ENGINE ---
    st.markdown("""
    <style>
        .ops-container {
            background: rgba(0, 20, 40, 0.6);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(0, 212, 255, 0.3);
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.5);
            border-radius: 10px;
            padding: 25px;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }
        .param-label {
            font-family: 'Share Tech Mono', monospace;
            font-size: 0.75rem;
            color: #00D4FF;
            letter-spacing: 1.5px;
            margin-bottom: 4px;
            text-transform: uppercase;
            text-shadow: 0 0 5px rgba(0, 212, 255, 0.3);
        }
        .status-glow {
            height: 4px;
            width: 100%;
            background: #00FF41;
            box-shadow: 0 0 15px #00FF41;
            border-radius: 2px;
            animation: pulse-green 2s infinite;
            margin-top: 15px;
        }
        @keyframes pulse-green {
            0% { opacity: 0.4; } 50% { opacity: 1; } 100% { opacity: 0.4; }
        }
    </style>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1.5])
    
    # Used for capturing injection state across reruns
    if 'sim_status' not in st.session_state:
        st.session_state['sim_status'] = None

    # --- LEFT: CONTROL OPS ---
    with col1:
        st.markdown('<div class="ops-container">', unsafe_allow_html=True)
        
        # 1. Selectors
        st.caption("VECTOR CONFIGURATION")
        domain_choice = st.selectbox("ATTACK VECTOR", backend.DOMAINS)
        
        scenarios = {
            'logon': ["Safe (Morning/Weekday)", "High Risk (3 AM / Sunday)"],
            'device': ["Normal Usage", "Aggressive (Late Night Connect)"],
            'http': ["Standard Browsing", "Malicious (Hacker Site)"],
            'email': ["Routine Comms", "High Exfiltration"],
            'file': ["Routine Access", "Sensitive Access"],
            'psychometric': ["Stable Profile", "Disgruntled Insider"]
        }
        scenario = st.selectbox("SCENARIO PRESET", scenarios.get(domain_choice, ["Default"]))
        
        st.write("---")
        
        # 2. Controls
        if st.button("INJECT SCENARIO DATA", use_container_width=True):
             sim_func = getattr(SIMULATOR, f"simulate_{domain_choice}", None)
             if sim_func:
                 sim_data = sim_func(scenario)
                 st.session_state['sim_data'] = sim_data
                 st.session_state['sim_status'] = "INJECTED"
        
        st.write("")
        
        execute_clicked = st.button("EXECUTE NEURAL ANALYSIS", use_container_width=True)
        
        # 3. Status Bar
        if st.session_state['sim_status'] == "INJECTED":
             st.markdown('<div class="status-glow"></div>', unsafe_allow_html=True)
             st.caption(">> PARAMETERS LOADED TO MEMORY")
             
        st.markdown('</div>', unsafe_allow_html=True)
        
    # --- RIGHT: PARAMETER STREAM ---
    with col2:
        st.markdown('<div class="ops-container">', unsafe_allow_html=True)
        input_data = {}
        defaults = st.session_state.get('sim_data', {})
        
        if domain_choice in ENGINE.features_meta:
             st.caption("LIVE VECTOR DATA STREAM")
             keys = defaults.keys() if defaults else ["date", "activity"]
             
             with st.container():
                 for k in keys:
                     # High-Fidelity Label Mapping
                     label_map = {
                         "date": "[SYSTEM_TIMESTAMP]",
                         "filename": "[RESOURCE_IDENTIFIER]",
                         "content": "[RAW_TELEMETRY_DATA]",
                         "url": "[DESTINATION_ENDPOINT]",
                         "activity": "[EVENT_ACTION_TYPE]",
                         "size": "[PAYLOAD_SIZE_BYTES]",
                         "pc": "[HOST_MACHINE_ID]",
                         "attachment_count": "[ATTACHMENT_COUNT]",
                         "usb_count": "[USB_DEVICE_COUNT]",
                         "files_copied": "[FILES_TRANSFERRED]",
                         "failure_count": "[AUTH_FAILURES]",
                         "recipients": "[RECIPIENT_LIST]",
                         "file_tree": "[DIRECTORY_PATH]"
                     }
                     display_label = label_map.get(k.lower(), f"[{k.upper().replace('_', '_')}]")
                     
                     st.markdown(f'<div class="param-label">{display_label}</div>', unsafe_allow_html=True)
                     val = defaults.get(k, "0")
                     
                     # Smart Widget Rendering
                     if 'count' in k.lower() or 'size' in k.lower() or 'copied' in k.lower():
                         # Numeric Input
                         try:
                             int_val = int(val)
                             input_data[k] = st.number_input(k, value=int_val, step=1, label_visibility="collapsed")
                         except:
                             input_data[k] = st.text_input(k, str(val), label_visibility="collapsed")
                     
                     elif 'activity' in k.lower():
                         # Dropdown for Activity
                         options = ["Logon", "Logoff", "Connect", "Disconnect", "Download", "Upload", "View", "Browse", "Email", "FileAccess"]
                         # Ensure current val is in options
                         current = str(val)
                         if current not in options: options.append(current)
                         input_data[k] = st.selectbox(k, options, index=options.index(current), label_visibility="collapsed")
                         
                     else:
                         # Default Text Input
                         input_data[k] = st.text_input(k, str(val), label_visibility="collapsed")
                         
                     st.write("") 

        st.markdown('</div>', unsafe_allow_html=True)

    # --- EXECUTION RESULT (Outside columns to span width, or inside left? User asked for buttons in left) 
    # Logic: Button in Left, Result Display needs to be visible. 
    # Usually results below.
    
    if execute_clicked:
        with master_loader("TRAVERSING NEURAL LAYERS..."):
            final_df = ENGINE.prepare_vector(domain_choice, input_data)
            if final_df is not None:
                pred, conf = ENGINE.predict_vector(domain_choice, final_df)
                
                st.divider()
                if pred == 1:
                    st.markdown(f'<div class="verdict-card v-malign"><h2>CRITICAL BREACH</h2><h1>{conf*100:.1f}%</h1><p>THREAT DETECTED</p></div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="verdict-card v-benign"><h2>SYSTEM SECURE</h2><h1>{(1-conf)*100:.1f}%</h1><p>NORMAL ACTIVITY</p></div>', unsafe_allow_html=True)
            else:
                st.error("Vectorization Failed.")
    st.markdown('</div>', unsafe_allow_html=True)

# --- TAB 3: PROFILING ---
elif selected_module == "ENTITY PROFILING":
    st.markdown('<div class="glass-container">', unsafe_allow_html=True)
    styled_header("USER RISK PROFILING [ENSEMBLE]")
    
    if os.path.exists(TEST_FILE):
         df_users = pd.read_csv(TEST_FILE)
         user_col = 'User_ID' if 'User_ID' in df_users.columns else 'user'
         if user_col in df_users.columns:
             users = df_users[user_col].unique().tolist()
             selected_user = st.selectbox("Select Entity ID:", users)
             
             if st.button("INITIATE DEEP SCAN"):
                 user_rows = df_users[df_users[user_col] == selected_user]
                 st.caption(f"Parsing {len(user_rows)} footprints...")
                 
                 user_profile = {}
                 src_col = 'source' if 'source' in df_users.columns else 'source_file'
                 
                 for idx, row in user_rows.iterrows():
                     raw_src = row.get(src_col, '')
                     dom = ENGINE.clean_source_name(raw_src)
                     if dom and dom not in user_profile:
                         user_profile[dom] = row.to_dict()
                 
                 # Visualization (Heatmap)
                 try:
                     import plotly.graph_objects as go
                     hm_data = []
                     for _, row in user_rows.iterrows():
                         d = ENGINE.clean_source_name(row.get(src_col, ''))
                         date = row.get('date', None)
                         if d and date:
                             hm_data.append({'Domain': d, 'Hour': pd.to_datetime(date).hour})
                     
                     if hm_data:
                         hm_df = pd.DataFrame(hm_data)
                         cnt = hm_df.groupby(['Domain', 'Hour']).size().reset_index(name='Count')
                         piv = cnt.pivot(index='Domain', columns='Hour', values='Count').fillna(0)
                         for h in range(24): 
                             if h not in piv.columns: piv[h] = 0
                         piv = piv.reindex(sorted(piv.columns), axis=1)
                         
                         fig = go.Figure(data=go.Heatmap(z=piv.values, x=piv.columns, y=piv.index, colorscale=[[0,'#050b18'],[1,'#00FF41']], showscale=False))
                         fig.update_layout(title="TEMPORAL DENSITY", template="plotly_dark", height=250, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'family':'Share Tech Mono'})
                         st.plotly_chart(fig, use_container_width=True)
                 except: pass

                 if user_profile:
                     with master_loader("AGGREGATING RISK FACTORS..."):
                         risk = ENGINE.predict_user_risk(user_profile)
                         verdict = risk['final_verdict']
                         score = risk['risk_score']
                         
                         st.divider()
                         if verdict == "MALIGN":
                              st.markdown(f'<div class="verdict-card v-malign"><h2>INSIDER THREAT CONFIRMED</h2><h1>{score:.1f}%</h1></div>', unsafe_allow_html=True)
                         else:
                              st.markdown(f'<div class="verdict-card v-benign"><h2>ENTITY CLEARED</h2><h1>{score:.1f}%</h1></div>', unsafe_allow_html=True)
                         
                         st.write("---")
                         cols = st.columns(3)
                         for i, (k, v) in enumerate(risk['details'].items()):
                             with cols[i%3]:
                                 name = k.replace('_model', '').upper()
                                 if v == 'Threat': st.error(f"**{name}**: DETECTED")
                                 elif v == 'Safe': st.success(f"**{name}**: SECURE")
                                 else: st.warning(f"**{name}**: {v}")
                 else:
                     st.warning("No traceable footprints.")
    st.markdown('</div>', unsafe_allow_html=True)
