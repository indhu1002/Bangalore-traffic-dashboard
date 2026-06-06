import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ---------- PAGE SETUP ----------
st.set_page_config(
    page_title="Bengaluru Traffic Intelligence",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- CUSTOM CSS ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@700;900&family=Exo+2:wght@300;400;600&display=swap');

.stApp {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1b2a 50%, #0a1628 100%);
    color: #e0f0ff;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1f3c 0%, #0a1628 100%);
    border-right: 2px solid rgba(0,212,255,0.2);
}
[data-testid="stSidebar"] * {
    color: #c8e6ff !important;
    font-family: 'Exo 2', sans-serif !important;
}
html, body, [class*="css"] {
    font-family: 'Exo 2', sans-serif;
    color: #e0f0ff;
}
h1, h2, h3 {
    font-family: 'Orbitron', monospace !important;
    color: #00d4ff !important;
    text-shadow: 0 0 20px rgba(0,212,255,0.4);
}
[data-testid="metric-container"] {
    background: linear-gradient(135deg, #0d2040 0%, #0a1830 100%);
    border: 1px solid rgba(0,212,255,0.3);
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 0 20px rgba(0,212,255,0.1);
}
[data-testid="metric-container"] label {
    color: #7ecfff !important;
    font-size: 0.8rem !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    font-family: 'Exo 2', sans-serif !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #00d4ff !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 1.8rem !important;
}
.section-header {
    font-family: 'Orbitron', monospace;
    color: #00d4ff;
    font-size: 1.1rem;
    border-left: 4px solid #00d4ff;
    padding-left: 12px;
    margin: 20px 0 10px 0;
}
hr { border-color: rgba(0,212,255,0.2) !important; }
.stCheckbox label { color: #c8e6ff !important; }
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0a0e1a; }
::-webkit-scrollbar-thumb { background: rgba(0,212,255,0.4); border-radius: 4px; }

/* Dropdown/Selectbox - option text visible */
.stSelectbox div[data-baseweb="select"] {
    background-color: #0d2040 !important;
    border: 1px solid rgba(0,212,255,0.4) !important;
    border-radius: 8px !important;
}
.stSelectbox div[data-baseweb="select"] span,
.stSelectbox div[data-baseweb="select"] div {
    color: #00d4ff !important;
    background-color: #0d2040 !important;
}
/* Dropdown popup list */
ul[data-baseweb="menu"] {
    background-color: #0d2040 !important;
    border: 1px solid rgba(0,212,255,0.3) !important;
}
ul[data-baseweb="menu"] li {
    background-color: #0d2040 !important;
    color: #c8e6ff !important;
}
ul[data-baseweb="menu"] li:hover {
    background-color: rgba(0,212,255,0.15) !important;
    color: #00d4ff !important;
}


/* Multiselect tags */
.stMultiSelect div[data-baseweb="select"] {
    background-color: #0d2040 !important;
    border: 1px solid rgba(0,212,255,0.4) !important;
    border-radius: 8px !important;
}
.stMultiSelect span[data-baseweb="tag"] {
    background-color: rgba(0,212,255,0.2) !important;
    color: #00d4ff !important;
    border: 1px solid rgba(0,212,255,0.4) !important;
}
.stMultiSelect input {
    color: #c8e6ff !important;
}
/* Slider */
.stSlider [data-testid="stTickBar"] {
    color: #7ecfff !important;
}
/* Input text general */
input, textarea, select {
    color: #c8e6ff !important;
    background-color: #0d2040 !important;
}
</style>
""", unsafe_allow_html=True)

# ---------- LOAD DATA ----------
@st.cache_data
def load_data():
    df = pd.read_csv("data/traffic_data.csv")
    return df

df = load_data()

# ---------- SIDEBAR ----------
st.sidebar.markdown("## 🚦 TRAFFIC COMMAND")
st.sidebar.markdown("---")

st.sidebar.markdown("### 📍 Area Filter")
selected_areas = st.sidebar.multiselect(
    "Select Areas",
    options=df["area"].unique(),
    default=df["area"].unique()
)

st.sidebar.markdown("### 📅 Day Type")
selected_day = st.sidebar.selectbox(
    "Select Day Type",
    options=["All", "Weekday", "Weekend"]
)

st.sidebar.markdown("### ⚡ Congestion Alert Level")
alert_threshold = st.sidebar.slider(
    "Show areas above congestion level:",
    min_value=1, max_value=10, value=7
)

st.sidebar.markdown("### 🌧️ Rainfall Filter")
show_rainy_only = st.sidebar.checkbox("Show only rainy day data")

st.sidebar.markdown("### 📊 Chart Theme")
chart_theme = st.sidebar.selectbox(
    "Color Theme",
    ["Plasma", "Viridis", "Turbo", "Inferno"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📈 Quick Stats")
st.sidebar.metric("Total Records", len(df))
st.sidebar.metric("Areas Tracked", df["area"].nunique())
st.sidebar.metric("Peak Hour", f"{df.groupby('hour')['congestion_level'].mean().idxmax()}:00")

st.sidebar.markdown("---")
st.sidebar.markdown(
    "<small style='color:#7ecfff'>🛰️ Bengaluru Traffic Intelligence v2.0<br>Built with Streamlit + Plotly</small>",
    unsafe_allow_html=True
)

# ---------- APPLY FILTERS ----------
filtered_df = df[df["area"].isin(selected_areas)] if selected_areas else df.copy()
if selected_day != "All":
    filtered_df = filtered_df[filtered_df["day_type"] == selected_day]
if show_rainy_only:
    filtered_df = filtered_df[filtered_df["rainfall_mm"] > 0]

# ---------- SHARED LAYOUT SETTINGS ----------
PAPER_BG = "rgba(0,0,0,0)"
PLOT_BG  = "rgba(10,20,40,0.8)"
GRID_COL = "rgba(0,212,255,0.08)"
TICK_COL = "#c3ced4"
FONT_FAM = "Exo 2"
FONT_COL = "#c8e6ff"

def base_layout():
    return dict(
        paper_bgcolor=PAPER_BG,
        plot_bgcolor=PLOT_BG,
        font=dict(color=FONT_COL, family=FONT_FAM),
        margin=dict(l=10, r=10, t=10, b=10),
    )

def axis_style():
    return dict(gridcolor=GRID_COL, tickfont=dict(color=TICK_COL))

# ---------- HEADER ----------
st.markdown("""
<h1 style='text-align:center; font-size:2.5rem; margin-bottom:0;'>
🚦 BENGALURU TRAFFIC INTELLIGENCE
</h1>
<p style='text-align:center; color:#7ecfff; font-family:Exo 2; letter-spacing:4px; font-size:0.9rem; margin-top:4px;'>
REAL-TIME CONGESTION ANALYTICS DASHBOARD
</p>
""", unsafe_allow_html=True)
st.markdown("---")

# ---------- EMPTY DATA GUARD ----------
if filtered_df.empty:
    st.warning("No data found. Please select at least one Area from the sidebar.")
    st.stop()

# ---------- TOP METRICS ----------
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    avg_congestion = filtered_df["congestion_level"].mean()
    st.metric("🔴 Avg Congestion", f"{avg_congestion:.1f}/10",
              delta=f"{avg_congestion - 7:.1f} vs target")
with col2:
    avg_travel = filtered_df["travel_time_min"].mean()
    st.metric("⏱️ Avg Travel Time", f"{avg_travel:.0f} mins")
with col3:
    max_area = filtered_df.groupby("area")["congestion_level"].mean().idxmax()
    st.metric("🔥 Worst Hotspot", max_area)
with col4:
    rainy_pct = (filtered_df["rainfall_mm"] > 0).mean() * 100
    st.metric("🌧️ Rainy Hours", f"{rainy_pct:.0f}%")
with col5:
    high_alert = filtered_df[filtered_df["congestion_level"] >= alert_threshold].shape[0]
    st.metric("🚨 High Alert Records", high_alert)

st.markdown("---")

# ---------- ROW 1 ----------
col_a, col_b = st.columns(2)

with col_a:
    st.markdown('<div class="section-header">📊 PEAK TRAFFIC HOURS</div>', unsafe_allow_html=True)
    hourly = filtered_df.groupby("hour")["congestion_level"].mean().reset_index()
    fig1 = px.bar(
        hourly, x="hour", y="congestion_level",
        color="congestion_level",
        color_continuous_scale=chart_theme,
        labels={"hour": "Hour of Day", "congestion_level": "Congestion Level"},
    )
    fig1.update_layout(**base_layout(), coloraxis_showscale=False)
    fig1.update_xaxes(**axis_style())
    fig1.update_yaxes(**axis_style())
    st.plotly_chart(fig1, use_container_width=True)

with col_b:
    st.markdown('<div class="section-header">🗺️ CONGESTION HOTSPOTS</div>', unsafe_allow_html=True)
    area_avg = filtered_df.groupby("area")["congestion_level"].mean().reset_index()
    area_avg = area_avg.sort_values("congestion_level", ascending=True)
    fig2 = px.bar(
        area_avg, x="congestion_level", y="area", orientation="h",
        color="congestion_level",
        color_continuous_scale=chart_theme,
        labels={"area": "", "congestion_level": "Avg Congestion"}
    )
    fig2.update_layout(**base_layout(), coloraxis_showscale=False)
    fig2.update_xaxes(**axis_style())
    fig2.update_yaxes(**axis_style())
    st.plotly_chart(fig2, use_container_width=True)

# ---------- ROW 2 ----------
col_c, col_d = st.columns(2)

with col_c:
    st.markdown('<div class="section-header">⏱️ TRAVEL TIME PREDICTION</div>', unsafe_allow_html=True)
    travel_hourly = filtered_df.groupby("hour")["travel_time_min"].mean().reset_index()
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=travel_hourly["hour"],
        y=travel_hourly["travel_time_min"],
        mode="lines+markers",
        line=dict(color="#00d4ff", width=3),
        marker=dict(size=8, color="#ff6b35"),
        fill="tozeroy",
        fillcolor="rgba(0,212,255,0.1)",
        name="Travel Time"
    ))
    fig3.update_layout(
        **base_layout(),
        showlegend=False,
        xaxis=dict(title="Hour of Day", **axis_style()),
        yaxis=dict(title="Avg Travel Time (mins)", **axis_style()),
    )
    st.plotly_chart(fig3, use_container_width=True)

with col_d:
    st.markdown('<div class="section-header">🌧️ RAINFALL vs CONGESTION</div>', unsafe_allow_html=True)
    fig4 = px.scatter(
        filtered_df, x="rainfall_mm", y="congestion_level",
        color="area", size="travel_time_min",
        color_discrete_sequence=px.colors.qualitative.Bold,
        labels={"rainfall_mm": "Rainfall (mm)", "congestion_level": "Congestion Level"}
    )
    fig4.update_layout(
        **base_layout(),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=FONT_COL)),
    )
    fig4.update_xaxes(**axis_style())
    fig4.update_yaxes(**axis_style())
    st.plotly_chart(fig4, use_container_width=True)

# ---------- ROW 3 ----------
col_e, col_f = st.columns(2)

with col_e:
    st.markdown('<div class="section-header">📅 WEEKDAY vs WEEKEND</div>', unsafe_allow_html=True)
    day_area = filtered_df.groupby(["day_type", "area"])["congestion_level"].mean().reset_index()
    fig5 = px.bar(
        day_area, x="area", y="congestion_level", color="day_type",
        barmode="group",
        color_discrete_map={"Weekday": "#00d4ff", "Weekend": "#ff6b35"},
        labels={"area": "Area", "congestion_level": "Avg Congestion", "day_type": "Day Type"}
    )
    fig5.update_layout(
        **base_layout(),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=FONT_COL)),
    )
    fig5.update_xaxes(**axis_style())
    fig5.update_yaxes(**axis_style())
    st.plotly_chart(fig5, use_container_width=True)

with col_f:
    st.markdown('<div class="section-header">🚨 HIGH ALERT ZONES</div>', unsafe_allow_html=True)
    alert_df = filtered_df[filtered_df["congestion_level"] >= alert_threshold]
    if len(alert_df) > 0:
        alert_count = alert_df.groupby("area")["congestion_level"].count().reset_index()
        alert_count.columns = ["area", "alert_count"]
        fig6 = px.pie(
            alert_count, names="area", values="alert_count",
            color_discrete_sequence=px.colors.sequential.Plasma_r,
            hole=0.5
        )
        fig6.update_layout(
            **base_layout(),
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=FONT_COL)),
        )
        fig6.update_traces(textfont_color="#ffffff")
        st.plotly_chart(fig6, use_container_width=True)
    else:
        st.info("No high alert zones for selected filters.")

# ---------- HEATMAP ----------
st.markdown('<div class="section-header">🌡️ CONGESTION HEATMAP — HOUR × AREA</div>', unsafe_allow_html=True)
heatmap_data = filtered_df.groupby(["area", "hour"])["congestion_level"].mean().reset_index()
heatmap_pivot = heatmap_data.pivot(index="area", columns="hour", values="congestion_level")
fig7 = px.imshow(
    heatmap_pivot,
    color_continuous_scale=chart_theme,
    labels=dict(x="Hour of Day", y="Area", color="Congestion"),
    aspect="auto"
)
fig7.update_layout(**base_layout())
fig7.update_xaxes(tickfont=dict(color=TICK_COL))
fig7.update_yaxes(tickfont=dict(color=TICK_COL))
st.plotly_chart(fig7, use_container_width=True)

# ---------- RAW DATA ----------
st.markdown("---")
st.markdown('<div class="section-header">📋 RAW DATA EXPLORER</div>', unsafe_allow_html=True)
if st.checkbox("Show raw data table"):
    st.dataframe(filtered_df, use_container_width=True)

st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#7ecfff; font-family:Exo 2; font-size:0.8rem; letter-spacing:2px;'>"
    "🛰️ BENGALURU TRAFFIC INTELLIGENCE v2.0 &nbsp;|&nbsp; Built with Streamlit + Plotly"
    "</p>",
    unsafe_allow_html=True
)