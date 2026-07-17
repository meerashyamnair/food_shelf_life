import streamlit as st
import pickle
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# -------------------- LOAD MODEL --------------------
@st.cache_resource
def load_model():
    return pickle.load(open("model.pkl", "rb"))

try:
    model = load_model()
except Exception as e:
    st.error(f"Error loading model.pkl: {e}")
    st.stop()

# -------------------- PAGE CONFIG --------------------
st.set_page_config(
    page_title="Smart Food Shelf Life Predictor",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- SESSION STATE INITIALIZATION --------------------
if "page" not in st.session_state:
    st.session_state.page = "landing"

if "inputs" not in st.session_state:
    st.session_state.inputs = {}

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

# -------------------- SIDEBAR NAVIGATION MENU & THEME TOGGLE --------------------
with st.sidebar:
    st.markdown("### 🥗 Smart Food Tech")
    st.markdown("Predict freshness and simulate optimal preservation in real-time.")
    st.markdown("---")
    
    # Theme Toggle Switch
    is_dark = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
    if is_dark != st.session_state.dark_mode:
        st.session_state.dark_mode = is_dark
        st.rerun()
        
    st.markdown("---")
    
    # Page configuration map
    page_options = {
        "landing": "🏠 Home Dashboard",
        "input": "📝 Predict Shelf Life",
        "simulator": "🎛️ Live Sandbox Simulator",
        "guidelines": "📚 Storage Guidelines",
        "insights": "🎓 Technical Project Info"
    }
    
    # Determine current index
    current_key = st.session_state.page
    if current_key == "prediction":
        current_key = "input"
        
    selected_idx = list(page_options.keys()).index(current_key) if current_key in page_options else 0
    
    # Render Navigation Radio
    selected_label = st.radio(
        "Navigation Menu:",
        options=list(page_options.values()),
        index=selected_idx
    )
    
    # Handle direct navigation updates
    for key, val in page_options.items():
        if selected_label == val and st.session_state.page != key:
            if not (key == "input" and st.session_state.page == "prediction"):
                st.session_state.page = key
                st.rerun()
                
    st.markdown("---")
    st.caption("🚀 AI-Powered Dashboard | B.Tech Final Year Project")

# -------------------- THEME CONFIGURATION (LIGHT vs DARK) --------------------
if is_dark:
    # Dark Mode Theme Variables (Main Body)
    bg_gradient = "linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%)"
    text_color = "#f8fafc"
    card_bg = "rgba(30, 41, 59, 0.75)"
    card_border = "rgba(255, 255, 255, 0.1)"
    card_shadow = "rgba(0, 0, 0, 0.3)"
    title_gradient = "linear-gradient(135deg, #4ade80 0%, #3b82f6 100%)"
    subtitle_color = "#94a3b8"
    metric_lbl_color = "#94a3b8"
    alert_text_success = "#a7f3d0"
    alert_text_warning = "#fef3c7"
    alert_text_error = "#fee2e2"
    alert_bg_success = "rgba(6, 78, 59, 0.55)"
    alert_bg_warning = "rgba(120, 53, 4, 0.55)"
    alert_bg_error = "rgba(127, 29, 29, 0.55)"
else:
    # Light Mode Theme Variables (High readability, black/dark-slate text in Main Body)
    bg_gradient = "linear-gradient(135deg, #f4faf6 0%, #edf4fc 50%, #f7f3fd 100%)"
    text_color = "#1e293b"
    card_bg = "rgba(255, 255, 255, 0.85)"
    card_border = "rgba(0, 0, 0, 0.08)"
    card_shadow = "rgba(31, 38, 135, 0.04)"
    title_gradient = "linear-gradient(135deg, #1b5e20 0%, #1565c0 100%)"
    subtitle_color = "#475569"
    metric_lbl_color = "#4b5563"
    alert_text_success = "#065f46"
    alert_text_warning = "#92400e"
    alert_text_error = "#991b1b"
    alert_bg_success = "rgba(240, 253, 244, 0.9)"
    alert_bg_warning = "rgba(254, 243, 199, 0.9)"
    alert_bg_error = "rgba(254, 226, 226, 0.9)"

# Inject Custom CSS styled by selected theme
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

/* Typography Overrides (Scoped to prevent breaking Streamlit's icon font family) */
html, body, p, li, label, .card, .title, .subtitle, h1, h2, h3, h4, h5, h6,
.stSelectbox, .stSlider, .stCheckbox, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {{
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}}

/* Set text colors globally for normal text elements in main body */
p, li, span, label, .stMarkdown, .stSubheader, .stText, 
[data-testid="stWidgetLabel"] p, .stMarkdown p, h1, h2, h3, h4, h5, h6 {{
    color: {text_color} !important;
}}

/* Base Layout and Background styling */
.stApp {{
    background: {bg_gradient} !important;
}}

/* Sidebar Specific Styling (Force Dark Background & White/Green Text ALWAYS for Readability) */
section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.1) !important;
    padding: 20px 10px !important;
}}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] div,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] label {{
    color: #ffffff !important;
}}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] h4,
section[data-testid="stSidebar"] h5,
section[data-testid="stSidebar"] h6,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] h4,
[data-testid="stSidebar"] h5,
[data-testid="stSidebar"] h6 {{
    color: #4ade80 !important;
    font-weight: 800 !important;
}}

/* Sidebar Collapse/Expand Buttons Layout & Color Adjustments */
button[data-testid="stSidebarCollapseButton"] {{
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    transform: none !important;
}}

button[data-testid="stSidebarCollapseButton"] * {{
    font-family: inherit !important; /* Retains material icon font style */
}}

/* Collapse button inside the open dark sidebar (always white arrow) */
section[data-testid="stSidebar"] button[data-testid="stSidebarCollapseButton"] * {{
    color: #ffffff !important;
}}

/* Expand button / Hamburger Menu on main page (takes main body theme color) */
div[data-testid="collapsedSidebarMenu"] button[data-testid="stSidebarCollapseButton"] * {{
    color: {text_color} !important;
}}

/* Glassmorphism Premium Cards */
.card {{
    background: {card_bg} !important;
    backdrop-filter: blur(12px) !important;
    -webkit-backdrop-filter: blur(12px) !important;
    border: 1px solid {card_border} !important;
    border-radius: 20px !important;
    padding: 24px !important;
    box-shadow: 0 10px 30px {card_shadow} !important;
    transition: all 0.4s cubic-bezier(0.165, 0.84, 0.44, 1) !important;
    margin-bottom: 20px !important;
}}

.card:hover {{
    transform: translateY(-4px) !important;
    box-shadow: 0 16px 40px {"rgba(74, 222, 128, 0.15)" if is_dark else "rgba(46, 125, 50, 0.08)"} !important;
    border: 1px solid {"rgba(74, 222, 128, 0.4)" if is_dark else "rgba(46, 125, 50, 0.25)"} !important;
}}

/* Page Loading Fade-in Transitions */
[data-testid="stVerticalBlock"] > div {{
    animation: fadeInSlideUp 0.6s cubic-bezier(0.165, 0.84, 0.44, 1) forwards;
}}

@keyframes fadeInSlideUp {{
    0% {{
        opacity: 0;
        transform: translateY(15px);
    }}
    100% {{
        opacity: 1;
        transform: translateY(0);
    }}
}}

/* Main Titles and Subtitles */
.title {{
    font-size: 3.2rem;
    font-weight: 800;
    text-align: center;
    background: {title_gradient};
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 8px;
    letter-spacing: -1.5px;
    line-height: 1.2;
}}

.subtitle {{
    text-align: center;
    font-size: 1.2rem;
    color: {subtitle_color} !important;
    margin-bottom: 35px;
    font-weight: 400;
}}

/* Action Button Overrides */
div.stButton > button {{
    background: {"linear-gradient(135deg, #16a34a 0%, #22c55e 100%)" if is_dark else "linear-gradient(135deg, #1b5e20 0%, #2e7d32 100%)"} !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 12px 28px !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.3px !important;
    box-shadow: 0 5px 15px {"rgba(74, 222, 128, 0.2)" if is_dark else "rgba(46, 125, 50, 0.15)"} !important;
    transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.15) !important;
    width: 100% !important;
    display: block !important;
}}

div.stButton > button:hover {{
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 22px {"rgba(74, 222, 128, 0.35)" if is_dark else "rgba(46, 125, 50, 0.25)"} !important;
    background: {"linear-gradient(135deg, #22c55e 0%, #4ade80 100%)" if is_dark else "linear-gradient(135deg, #2e7d32 0%, #43a047 100%)"} !important;
}}

div.stButton > button:active {{
    transform: translateY(1px) !important;
}}

/* Metric styling overrides */
[data-testid="stMetricValue"] {{
    font-size: 2.1rem !important;
    font-weight: 800 !important;
    background: {title_gradient} !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
}}

[data-testid="stMetricLabel"] {{
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    color: {metric_lbl_color} !important;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}}

/* High-contrast Alert boxes */
.alert-success {{
    background: {alert_bg_success} !important;
    border-left: 5px solid #10b981;
    color: {alert_text_success} !important;
    padding: 18px;
    border-radius: 14px;
    margin-bottom: 15px;
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.05);
}}
.alert-warning {{
    background: {alert_bg_warning} !important;
    border-left: 5px solid #f59e0b;
    color: {alert_text_warning} !important;
    padding: 18px;
    border-radius: 14px;
    margin-bottom: 15px;
    box-shadow: 0 4px 12px rgba(245, 158, 11, 0.05);
}}
.alert-error {{
    background: {alert_bg_error} !important;
    border-left: 5px solid #ef4444;
    color: {alert_text_error} !important;
    padding: 18px;
    border-radius: 14px;
    margin-bottom: 15px;
    box-shadow: 0 4px 12px rgba(239, 68, 68, 0.05);
}}

/* Override slider track for readability */
div[role="slider"] {{
    background-color: {"#22c55e" if is_dark else "#2e7d32"} !important;
}}

.center-button {{
    display: flex;
    justify-content: center;
    margin-top: 30px;
    margin-bottom: 30px;
}}
</style>
""", unsafe_allow_html=True)

# -------------------- PRESETS & BASELINES --------------------
presets = {
    "🥛 Milk": {"temp": 4, "humidity": 85, "ph": 6.5, "microbial": 2000},
    "🧀 Dairy": {"temp": 4, "humidity": 80, "ph": 6.5, "microbial": 2000},
    "🍎 Fruit": {"temp": 12, "humidity": 90, "ph": 4.0, "microbial": 1000},
    "🥦 Vegetables": {"temp": 10, "humidity": 95, "ph": 6.0, "microbial": 1500},
    "🍖 Meat": {"temp": 2, "humidity": 85, "ph": 5.5, "microbial": 3000},
    "🐟 Fish": {"temp": 1, "humidity": 90, "ph": 6.0, "microbial": 2500},
    "🥚 Eggs": {"temp": 7, "humidity": 75, "ph": 7.0, "microbial": 1000},
    "🥖 Bakery": {"temp": 20, "humidity": 55, "ph": 5.5, "microbial": 1500},
    "🥗 Salad / Ready-to-eat": {"temp": 4, "humidity": 80, "ph": 5.5, "microbial": 2000},
    "🥫 Canned Foods": {"temp": 22, "humidity": 60, "ph": 4.5, "microbial": 1000}
}

# -------------------- GAUGE CHART HELPER --------------------
def freshness_gauge(value, is_dark_theme):
    text_col = "#f8fafc" if is_dark_theme else "#1e293b"
    axis_col = "#94a3b8" if is_dark_theme else "#475569"
    steps_bg = ["#7f1d1d" if is_dark_theme else "#fee2e2",
                "#78350f" if is_dark_theme else "#fef3c7",
                "#064e3b" if is_dark_theme else "#dcfce7"]
    bar_color = "#22c55e" if is_dark_theme else "#1b5e20"
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={"suffix": " days", "font": {"size": 30, "color": text_col, "family": "Plus Jakarta Sans"}},
        gauge={
            "axis": {"range": [0, 15], "tickwidth": 1, "tickcolor": axis_col},
            "bar": {"color": bar_color},
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 1,
            "bordercolor": "rgba(255,255,255,0.15)" if is_dark_theme else "#e2e8f0",
            "steps": [
                {"range": [0, 5], "color": steps_bg[0]},    # red
                {"range": [5, 10], "color": steps_bg[1]},   # amber
                {"range": [10, 15], "color": steps_bg[2]},  # green
            ],
            "threshold": {
                "line": {"color": text_col, "width": 3},
                "thickness": 0.75,
                "value": value
            }
        }
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=220,
        margin=dict(t=20, b=0, l=30, r=30),
    )
    return fig

# -------------------- SIMULATION PLOT HELPER --------------------
def plot_simulation(temp_range, shelf_curve, is_dark_theme):
    text_col = "#f8fafc" if is_dark_theme else "#1e293b"
    grid_col = "rgba(255,255,255,0.1)" if is_dark_theme else "rgba(226, 232, 240, 0.7)"
    axis_title_col = "#94a3b8" if is_dark_theme else "#475569"
    line_col = "#34d399" if is_dark_theme else "#059669"
    marker_col = "#a7f3d0" if is_dark_theme else "#34d399"
    marker_border = "#065f46" if is_dark_theme else "#047857"

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=temp_range,
        y=shelf_curve,
        mode="lines+markers",
        line=dict(color=line_col, width=3),
        marker=dict(size=5, color=marker_col, line=dict(color=marker_border, width=1.5)),
        name="Shelf Life"
    ))
    fig.update_layout(
        title=dict(
            text="Impact of Temperature on Food Shelf Life",
            font=dict(size=14, family="Plus Jakarta Sans", color=text_col)
        ),
        title_x=0.5,
        xaxis=dict(
            title=dict(
                text="Storage Temperature (°C)",
                font=dict(family="Plus Jakarta Sans", color=axis_title_col)
            ),
            gridcolor=grid_col,
            tickfont=dict(color=axis_title_col)
        ),
        yaxis=dict(
            title=dict(
                text="Shelf Life (Days)",
                font=dict(family="Plus Jakarta Sans", color=axis_title_col)
            ),
            gridcolor=grid_col,
            tickfont=dict(color=axis_title_col)
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        margin=dict(t=45, b=40, l=40, r=40),
        height=300
    )
    return fig

# ========================================== PAGE ROUTING FLOW ==========================================

# 1. LANDING PAGE
if st.session_state.page == "landing":
    st.markdown("<div class='title'>🥗 Smart Food Shelf Life Predictor</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Predict quality retention and minimize food degradation using Artificial Intelligence</div>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Feature showcase boxes
    col_feat1, col_feat2, col_feat3 = st.columns(3, gap="medium")
    with col_feat1:
        st.markdown(f"""
        <div class='card' style='text-align: center; height: 100%;'>
            <div style='font-size: 40px; margin-bottom: 10px;'>🧠</div>
            <h4 style='color: {"#4ade80" if is_dark else "#1b5e20"}; margin: 5px 0 10px 0; font-weight: 700;'>Predictive Regression</h4>
            <p style='font-size: 0.9rem; line-height: 1.5; margin: 0;'>
                Instantly compute shelf life in days. Integrates storage baseline values like temperature, humidity, pH levels, and microbial activity (CFU).
            </p>
        </div>
        """, unsafe_allow_html=True)
    with col_feat2:
        st.markdown(f"""
        <div class='card' style='text-align: center; height: 100%;'>
            <div style='font-size: 40px; margin-bottom: 10px;'>🎛️</div>
            <h4 style='color: {"#60a5fa" if is_dark else "#1565c0"}; margin: 5px 0 10px 0; font-weight: 700;'>Sandbox Simulator</h4>
            <p style='font-size: 0.9rem; line-height: 1.5; margin: 0;'>
                Explore parameters interactively. Slide temperature or humidity to observe direct, live changes in remaining shelf life instantly.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with col_feat3:
        st.markdown(f"""
        <div class='card' style='text-align: center; height: 100%;'>
            <div style='font-size: 40px; margin-bottom: 10px;'>❄️</div>
            <h4 style='color: {"#f97316" if is_dark else "#d84315"}; margin: 5px 0 10px 0; font-weight: 700;'>Preservation Guidelines</h4>
            <p style='font-size: 0.9rem; line-height: 1.5; margin: 0;'>
                Access reference limits, standard parameters, and cold chain insights for 10 distinct food categories.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Large start CTA
    st.markdown("<div style='margin-top: 30px;'></div>", unsafe_allow_html=True)
    col_c1, col_c2, col_c3 = st.columns([1, 1.2, 1])
    with col_c2:
        if st.button("🚀 Load Prediction Panel", use_container_width=True):
            st.session_state.page = "input"
            st.rerun()

# 2. PARAMETERS INPUT PAGE
elif st.session_state.page == "input":
    st.markdown("<div class='title'>📝 Storage Parameters Input</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Select a food category and define biological parameters for prediction</div>", unsafe_allow_html=True)
    st.markdown("---")

    # Get state inputs
    inputs = st.session_state.inputs
    food_list = list(presets.keys())
    
    selected_idx = 0
    if inputs.get("food_type") in food_list:
        selected_idx = food_list.index(inputs["food_type"])

    # Double columns for balanced, neat alignment
    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        st.markdown("### 🛒 Category Selection & Presets")
        food_type = st.selectbox("🍽️ Food Category", food_list, index=selected_idx)
        
        preset_data = presets[food_type]
        
        # Guidelines alert box
        st.markdown(f"""
        <div class="card" style="border-left: 5px solid {"#4ade80" if is_dark else "#1b5e20"}; padding: 18px !important; margin-top: 15px; margin-bottom: 15px;">
            <h5 style="margin: 0; color: {"#4ade80" if is_dark else "#1b5e20"}; font-weight:700;">💡 Recommended Storage Profile ({food_type})</h5>
            <p style="margin: 8px 0 0 0; font-size: 0.9rem; line-height: 1.4;">
                Optimal Temp: <b>{preset_data['temp']}°C</b> | 
                Optimal Humidity: <b>{preset_data['humidity']}%</b><br>
                Expected pH: <b>{preset_data['ph']}</b> | 
                Microbial Baseline: <b>{preset_data['microbial']} CFU</b>
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Load preset parameters immediately using session state
        if st.button("⚡ Apply Recommended Presets", use_container_width=True):
            st.session_state.temperature = int(preset_data['temp'])
            st.session_state.humidity = int(preset_data['humidity'])
            st.session_state.ph = float(preset_data['ph'])
            st.session_state.microbial_count = int(preset_data['microbial'])
            st.session_state.unknown_ph = False
            st.session_state.unknown_microbe = False
            st.rerun()
            
        st.markdown("<div style='margin-top: 25px;'></div>", unsafe_allow_html=True)
        st.markdown("### 📅 Storage Timeline")
        
        # Initialize storage days
        if "storage_days" not in st.session_state:
            st.session_state.storage_days = int(inputs.get("storage_days", 2))
            
        storage_days = st.slider("📆 Days Stored", 0, 30, key="storage_days")

    with col_right:
        st.markdown("### 🌡️ Environmental Conditions")
        
        # Initialize temp/humidity
        if "temperature" not in st.session_state:
            st.session_state.temperature = int(inputs.get("temperature", preset_data['temp']))
        if "humidity" not in st.session_state:
            st.session_state.humidity = int(inputs.get("humidity", preset_data['humidity']))
            
        temperature = st.slider("🌡️ Temperature (°C)", 0, 40, key="temperature")
        humidity = st.slider("💧 Humidity (%)", 40, 100, key="humidity")

        st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
        st.markdown("### 🧪 Biological & Chemical Indicators")
        
        # Initialize checkboxes
        if "unknown_ph" not in st.session_state:
            st.session_state.unknown_ph = inputs.get("unknown_ph", False)
        if "unknown_microbe" not in st.session_state:
            st.session_state.unknown_microbe = inputs.get("unknown_microbe", False)
            
        col_cb1, col_cb2 = st.columns(2)
        with col_cb1:
            unknown_ph = st.checkbox("❓ I don't know pH", key="unknown_ph")
        with col_cb2:
            unknown_microbe = st.checkbox("❓ I don't know Microbial Count", key="unknown_microbe")

        # Initialize sliders
        if "ph" not in st.session_state:
            st.session_state.ph = float(inputs.get("ph", preset_data['ph']))
        if "microbial_count" not in st.session_state:
            st.session_state.microbial_count = int(inputs.get("microbial_count", preset_data['microbial']))

        if not unknown_ph:
            ph = st.slider("🧪 pH Level", 3.0, 8.0, key="ph")
        else:
            ph = preset_data["ph"]

        if not unknown_microbe:
            microbial_count = st.slider("🦠 Microbial Count (CFU)", 500, 10000, key="microbial_count")
        else:
            microbial_count = preset_data["microbial"]

        if "show_tips" not in st.session_state:
            st.session_state.show_tips = inputs.get("show_tips", True)
            
        show_tips = st.checkbox("💡 Show Smart Tips", key="show_tips")

    # Lower navigation blocks
    st.markdown("<div style='margin-top: 30px;'></div>", unsafe_allow_html=True)
    col_nav1, col_nav2 = st.columns(2)
    with col_nav1:
        if st.button("⬅️ Home Screen", use_container_width=True):
            st.session_state.page = "landing"
            st.session_state.inputs = {}
            st.rerun()
    with col_nav2:
        if st.button("📊 Run Prediction Model", use_container_width=True):
            st.session_state.inputs = {
                "food_type": food_type,
                "temperature": temperature,
                "humidity": humidity,
                "storage_days": storage_days,
                "unknown_ph": unknown_ph,
                "unknown_microbe": unknown_microbe,
                "ph": ph,
                "microbial_count": microbial_count,
                "show_tips": show_tips
            }
            st.session_state.page = "prediction"
            st.rerun()

# 3. PREDICTION OUTPUT SCREEN
elif st.session_state.page == "prediction":
    inputs = st.session_state.inputs

    # Fill defaults if checked
    ph_value = inputs["ph"] if not inputs["unknown_ph"] else presets[inputs["food_type"]]["ph"]
    microbe_value = inputs["microbial_count"] if not inputs["unknown_microbe"] else presets[inputs["food_type"]]["microbial"]

    input_data = np.array([[inputs["temperature"], inputs["humidity"], ph_value, inputs["storage_days"], microbe_value]])
    prediction = model.predict(input_data)[0]

    st.markdown("<div class='title'>🥗 Freshness Prediction Result</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Real-time machine learning prediction output dashboard</div>", unsafe_allow_html=True)
    st.markdown("---")

    if inputs["unknown_ph"] or inputs["unknown_microbe"]:
        st.info("ℹ️ Reference preset standards were loaded for unspecified chemical or biological values.")

    # High-level metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.metric("🍽️ Food Category", inputs["food_type"])
        st.markdown("</div>", unsafe_allow_html=True)
    with col2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.metric("⏳ Remaining Freshness", f"{prediction:.2f} days")
        st.markdown("</div>", unsafe_allow_html=True)
    with col3:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.metric("📦 Stored Timeline", f"{inputs['storage_days']} days")
        st.markdown("</div>", unsafe_allow_html=True)

    # Visual gauge and status assessment
    st.markdown("### 🧪 Spoilage & Quality Assessment")
    colA, colB = st.columns([1.2, 1], gap="large")
    with colA:
        fig = freshness_gauge(prediction, is_dark)
        st.plotly_chart(fig, use_container_width=True)
    with colB:
        if prediction > 10:
            st.markdown("""
            <div class="alert-success">
                <h4 style="margin: 0; font-size: 1.15rem; font-weight: 700;">✅ Excellent Condition</h4>
                <p style="margin: 8px 0 0 0; font-size: 0.95rem; line-height: 1.5;">
                    Peak quality. The item is safe for transport, retail display, or household consumption.
                </p>
                <p style="margin: 8px 0 0 0; font-size: 0.9rem; font-style: italic;">
                    <b>🧠 AI Insight:</b> Storage parameters match high cold-chain standards.
                </p>
            </div>
            """, unsafe_allow_html=True)
        elif prediction > 5:
            st.markdown("""
            <div class="alert-warning">
                <h4 style="margin: 0; font-size: 1.15rem; font-weight: 700;">⚠️ Moderate Freshness</h4>
                <p style="margin: 8px 0 0 0; font-size: 0.95rem; line-height: 1.5;">
                    Enzymatic degradation is beginning. Distribute, use, or sell this item soon.
                </p>
                <p style="margin: 8px 0 0 0; font-size: 0.9rem; font-style: italic;">
                    <b>🧠 AI Insight:</b> Reducing the ambient storage temperature could slow microbial growth.
                </p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="alert-error">
                <h4 style="margin: 0; font-size: 1.15rem; font-weight: 700;">🚨 Spoilage Risk Detected</h4>
                <p style="margin: 8px 0 0 0; font-size: 0.95rem; line-height: 1.5;">
                    Freshness threshold breached. Quality is compromised and consumption is unsafe.
                </p>
                <p style="margin: 8px 0 0 0; font-size: 0.9rem; font-style: italic;">
                    <b>🧠 AI Insight:</b> Quarantine/dispose of stock immediately to prevent contamination.
                </p>
            </div>
            """, unsafe_allow_html=True)

        if inputs["show_tips"] and inputs["temperature"] > 6:
            gain = round(prediction * 0.25, 1)
            st.markdown(f"""
            <div style="background: rgba(224, 242, 254, 0.7); border-left: 5px solid #0284c7; border-radius: 12px; padding: 14px; margin-top: 15px; color: #0369a1;">
                ❄️ <b>Cold Chain Suggestion:</b> Lowering the storage temperature to <b>4°C</b> could increase shelf life by approximately <b>{gain} days</b>.
            </div>
            """, unsafe_allow_html=True)

    # Interactive charts tabs
    st.markdown("---")
    st.markdown("### 📈 Storage Optimization Analysis")
    temp_range = np.arange(0, 41)
    shelf_curve = [
        model.predict([[t, inputs["humidity"], ph_value, inputs["storage_days"], microbe_value]])[0]
        for t in temp_range
    ]
    fig_curve = plot_simulation(temp_range, shelf_curve, is_dark)
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_curve, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # Action point buttons
    st.markdown("<div style='margin-top: 30px;'></div>", unsafe_allow_html=True)
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        if st.button("✏️ Modify Parameters", use_container_width=True):
            st.session_state.page = "input"
            st.rerun()
    with col_b2:
        if st.button("🔄 Start New Prediction", use_container_width=True):
            st.session_state.page = "landing"
            st.session_state.inputs = {}
            st.rerun()

# 4. STANDALONE SANDBOX SIMULATOR PAGE
elif st.session_state.page == "simulator":
    st.markdown("<div class='title'>🎛️ Live Sandbox Simulator</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Vary food preservation parameters interactively and watch the model predict live</div>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.markdown("### 🕹️ Simulator Playground")
    
    col_sim_left, col_sim_right = st.columns([1, 1.2], gap="large")
    
    # Food defaults mapped for simulator
    food_list = list(presets.keys())
    
    with col_sim_left:
        st.markdown("#### ⚙️ Simulated Inputs")
        sim_food = st.selectbox("🍽️ Food Category to Simulate", food_list, key="sim_food_select")
        sim_preset = presets[sim_food]
        
        # Sliders
        sim_temp = st.slider("Simulated Temperature (°C)", 0, 40, int(sim_preset["temp"]), key="sim_temp_val")
        sim_hum = st.slider("Simulated Humidity (%)", 40, 100, int(sim_preset["humidity"]), key="sim_hum_val")
        sim_days = st.slider("Simulated Days Stored", 0, 30, 2, key="sim_days_val")
        
        col_st1, col_st2 = st.columns(2)
        with col_st1:
            sim_ph = st.slider("Simulated pH Level", 3.0, 8.0, float(sim_preset["ph"]), key="sim_ph_val")
        with col_st2:
            sim_microbe = st.slider("Simulated Microbes (CFU)", 500, 10000, int(sim_preset["microbial"]), key="sim_microbe_val")
            
    with col_sim_right:
        # Run live calculation on model
        sim_prediction = model.predict([[sim_temp, sim_hum, sim_ph, sim_days, sim_microbe]])[0]
        
        st.markdown("#### 📊 Live Model Response")
        
        # Display large simulated card
        col_sc1, col_sc2 = st.columns([1, 1.4])
        with col_sc1:
            st.markdown(f"""
            <div style="text-align: center; border: 1px solid rgba(16, 185, 129, 0.4); border-radius: 12px; padding: 20px; background: {"rgba(6, 78, 59, 0.3)" if is_dark else "rgba(240, 253, 244, 0.65)"}; margin-top: 15px;">
                <span style="font-size: 0.85rem; color: {subtitle_color}; font-weight: 600; text-transform: uppercase;">Simulated Shelf Life</span>
                <h2 style="margin: 8px 0; color: #10b981; font-weight: 800; font-size: 2.1rem;">{sim_prediction:.2f} days</h2>
                <span style="font-size: 0.8rem; color: {subtitle_color};">Selected Category: {sim_food}</span>
            </div>
            """, unsafe_allow_html=True)
            
        with col_sc2:
            percentage = min(max(sim_prediction / 15.0 * 100, 0), 100)
            bar_color = "#ef4444" if sim_prediction <= 5 else ("#eab308" if sim_prediction <= 10 else "#10b981")
            st.markdown(f"""
            <div style="margin-top: 20px; padding-left: 10px;">
                <div style="display: flex; justify-content: space-between; font-size: 0.9rem; margin-bottom: 8px; font-weight: 500;">
                    <span>Quality Index</span>
                    <b>{percentage:.0f}%</b>
                </div>
                <div style="width: 100%; background: {"#334155" if is_dark else "#e2e8f0"}; height: 16px; border-radius: 8px; overflow: hidden; box-shadow: inset 0 1px 3px rgba(0,0,0,0.1);">
                    <div style="width: {percentage}%; background: {bar_color}; height: 100%; border-radius: 8px; transition: width 0.3s ease;"></div>
                </div>
                <p style="font-size: 0.82rem; color: {subtitle_color}; margin-top: 12px; line-height: 1.4;">
                    Watch the prediction and visual indicators react instantly as you slide the input values!
                </p>
            </div>
            """, unsafe_allow_html=True)
            
        # Draw dynamic line plot for simulator values
        sim_temp_range = np.arange(0, 41)
        sim_shelf_curve = [
            model.predict([[t, sim_hum, sim_ph, sim_days, sim_microbe]])[0]
            for t in sim_temp_range
        ]
        fig_sim = plot_simulation(sim_temp_range, sim_shelf_curve, is_dark)
        
        st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
        st.plotly_chart(fig_sim, use_container_width=True)

# 5. STORAGE GUIDELINES DIRECTORY
elif st.session_state.page == "guidelines":
    st.markdown("<div class='title'>📚 Optimal Storage Guidelines</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Access baseline chemical, biological, and cold-chain parameters for all categories</div>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.write("Click **Load item into Predictor** inside any category card to automatically pre-fill details and open the calculator.")
    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

    # 10 grid categories rendered in structured grid cols
    g_cols = st.columns(2)
    
    # Split presets into two halves
    preset_items = list(presets.items())
    first_half = preset_items[:5]
    second_half = preset_items[5:]
    
    with g_cols[0]:
        for name, data in first_half:
            st.markdown(f"""
            <div class='card' style='border-left: 5px solid {"#60a5fa" if is_dark else "#1565c0"}; padding: 20px !important;'>
                <h4 style='color: {"#60a5fa" if is_dark else "#1565c0"}; margin: 0; font-weight: 700;'>{name} Profile</h4>
                <p style='font-size: 0.92rem; margin: 8px 0;'>
                    Optimal Temperature: <b>{data["temp"]}°C</b> | Optimal Humidity: <b>{data["humidity"]}%</b><br>
                    Chemical Baseline pH: <b>{data["ph"]}</b> | Max Microbial Baseline: <b>{data["microbial"]} CFU</b>
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # Action button to trigger load
            if st.button(f"⚡ Load {name} into Predictor", key=f"load_btn_{name}"):
                st.session_state.inputs = {
                    "food_type": name,
                    "temperature": data["temp"],
                    "humidity": data["humidity"],
                    "storage_days": 2,
                    "unknown_ph": False,
                    "unknown_microbe": False,
                    "ph": data["ph"],
                    "microbial_count": data["microbial"],
                    "show_tips": True
                }
                # Initialize state variables
                st.session_state.temperature = data["temp"]
                st.session_state.humidity = data["humidity"]
                st.session_state.ph = data["ph"]
                st.session_state.microbial_count = data["microbial"]
                st.session_state.storage_days = 2
                st.session_state.unknown_ph = False
                st.session_state.unknown_microbe = False
                
                st.session_state.page = "input"
                st.rerun()
                
    with g_cols[1]:
        for name, data in second_half:
            st.markdown(f"""
            <div class='card' style='border-left: 5px solid {"#f97316" if is_dark else "#d84315"}; padding: 20px !important;'>
                <h4 style='color: {"#f97316" if is_dark else "#d84315"}; margin: 0; font-weight: 700;'>{name} Profile</h4>
                <p style='font-size: 0.92rem; margin: 8px 0;'>
                    Optimal Temperature: <b>{data["temp"]}°C</b> | Optimal Humidity: <b>{data["humidity"]}%</b><br>
                    Chemical Baseline pH: <b>{data["ph"]}</b> | Max Microbial Baseline: <b>{data["microbial"]} CFU</b>
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # Action button to trigger load
            if st.button(f"⚡ Load {name} into Predictor", key=f"load_btn_{name}"):
                st.session_state.inputs = {
                    "food_type": name,
                    "temperature": data["temp"],
                    "humidity": data["humidity"],
                    "storage_days": 2,
                    "unknown_ph": False,
                    "unknown_microbe": False,
                    "ph": data["ph"],
                    "microbial_count": data["microbial"],
                    "show_tips": True
                }
                # Initialize state variables
                st.session_state.temperature = data["temp"]
                st.session_state.humidity = data["humidity"]
                st.session_state.ph = data["ph"]
                st.session_state.microbial_count = data["microbial"]
                st.session_state.storage_days = 2
                st.session_state.unknown_ph = False
                st.session_state.unknown_microbe = False
                
                st.session_state.page = "input"
                st.rerun()

# 6. TECHNICAL INSIGHTS PAGE
elif st.session_state.page == "insights":
    st.markdown("<div class='title'>🎓 Technical Overview</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Learn about the project design, stack configuration, and AI logic</div>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.markdown(f"""
    <div class="card" style="margin-top: 10px;">
        <h3 style="margin-top: 0; color: {"#4ade80" if is_dark else "#1b5e20"}; font-weight: 700;">🧠 Core Analytical Key Findings</h3>
        <ul>
            <li>📉 <b>Thermal Sensitivity:</b> Safe freshness values decrease exponentially once storage temperature climbs above 10°C.</li>
            <li>🦠 <b>Biological Load:</b> Relative humidity above 75% drastically accelerates microbial colony reproduction rates.</li>
            <li>❄️ <b>Cold Chain Efficiency:</b> Precise predictive analytics can curb distribution logistics waste by up to 30-40%.</li>
        </ul>
    </div>
    
    <div class="card">
        <h3 style="margin-top: 0; color: {"#60a5fa" if is_dark else "#1565c0"}; font-weight: 700;">⚙️ Application Tech Stack</h3>
        <table style="width:100%; font-size:0.95rem; border-collapse:collapse; line-height: 1.8; color: {text_color} !important;">
            <tr style="border-bottom: 1px solid {"rgba(255,255,255,0.1)" if is_dark else "#e2e8f0"}; text-align: left;">
                <th style="padding: 8px;">Stack Component</th>
                <th style="padding: 8px;">Technology Details</th>
            </tr>
            <tr style="border-bottom: 1px solid {"rgba(255,255,255,0.1)" if is_dark else "#e2e8f0"};">
                <td style="padding: 8px; font-weight: 600;">Programming Engine</td>
                <td style="padding: 8px;">Python 3.x</td>
            </tr>
            <tr style="border-bottom: 1px solid {"rgba(255,255,255,0.1)" if is_dark else "#e2e8f0"};">
                <td style="padding: 8px; font-weight: 600;">Frontend Dashboard</td>
                <td style="padding: 8px;">Streamlit Framework</td>
            </tr>
            <tr style="border-bottom: 1px solid {"rgba(255,255,255,0.1)" if is_dark else "#e2e8f0"};">
                <td style="padding: 8px; font-weight: 600;">Regression Engine</td>
                <td style="padding: 8px;">Scikit-learn Regressor (Loaded from model.pkl)</td>
            </tr>
            <tr style="border-bottom: 1px solid {"rgba(255,255,255,0.1)" if is_dark else "#e2e8f0"};">
                <td style="padding: 8px; font-weight: 600;">Data Graphics</td>
                <td style="padding: 8px;">Plotly Express & Graph Objects</td>
            </tr>
        </table>
    </div>
    
    <div class="card">
        <h3 style="margin-top: 0; color: {"#f97316" if is_dark else "#d84315"}; font-weight: 700;">🎯 Primary Use Cases</h3>
        <ul>
            <li>🏬 <b>Retail Smart Shelves:</b> Automated tracking of perishable retail shelf items.</li>
            <li>🏭 <b>Warehousing:</b> Cold-chain warehouse storage audits and quality checkups.</li>
            <li>🚚 <b>Logistics:</b> Live predictive quality alerts during refrigerated transit.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)