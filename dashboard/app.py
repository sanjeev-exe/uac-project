import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime

st.set_page_config(page_title="UAC Care Transition Analytics", page_icon="https://img.icons8.com/fluency/48/combo-chart.png", layout="wide", initial_sidebar_state="expanded")

# =====================================================================
# MAXIMUM PREMIUM CSS DESIGN SYSTEM
# =====================================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&display=swap');

/* ===== GLOBAL ===== */
*, *::before, *::after { box-sizing: border-box; }
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: radial-gradient(circle at top left, #0b1426, #02050a 60%); }
#MainMenu, footer { visibility: hidden; }

/* ===== CUSTOM SCROLLBAR ===== */
::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: #02050a; }
::-webkit-scrollbar-thumb { background: linear-gradient(180deg, #3b82f6, #8b5cf6); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: linear-gradient(180deg, #60a5fa, #a78bfa); }

/* ===== KEYFRAMES ===== */
@keyframes fadeUp { from{opacity:0;transform:translateY(40px) scale(0.95)} to{opacity:1;transform:translateY(0) scale(1)} }
@keyframes fadeRight { from{opacity:0;transform:translateX(-40px)} to{opacity:1;transform:translateX(0)} }
@keyframes shimmer { 0%{background-position:-200% center} 100%{background-position:200% center} }
@keyframes pulseRing { 0%{transform:scale(0.8);opacity:1} 100%{transform:scale(2.5);opacity:0} }
@keyframes float { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }
@keyframes glowPulse { 0%,100%{box-shadow:0 0 15px rgba(59,130,246,0.2), inset 0 0 10px rgba(255,255,255,0.05)} 50%{box-shadow:0 0 15px rgba(59,130,246,0.3), inset 0 0 5px rgba(255,255,255,0.05)} }
@keyframes borderRotate { 100% { transform: rotate(1turn); } }
@keyframes cardEnter { from{opacity:0; transform:perspective(1000px) rotateX(10deg) translateY(30px)} to{opacity:1; transform:perspective(1000px) rotateX(0deg) translateY(0)} }

/* ===== DOT GRID BACKGROUND ===== */
.stApp::before {
    content:'';position:fixed;top:0;left:0;width:100%;height:100%;z-index:0;pointer-events:none;
    background-image: radial-gradient(rgba(139,92,246,0.08) 1px, transparent 1px);
    background-size: 40px 40px; animation: float 10s ease-in-out infinite;
}

/* ===== HEADER (Cinematic) ===== */
.hero-header {
    position:relative; overflow:hidden;
    background: rgba(10, 20, 35, 0.4);
    backdrop-filter: blur(25px); -webkit-backdrop-filter: blur(25px);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 24px; padding: 3rem 3.5rem; margin-bottom: 2.5rem;
    box-shadow: 0 30px 60px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.1);
    animation: fadeUp 1s cubic-bezier(0.16, 1, 0.3, 1) both;
}
.hero-header::before {
    content:''; position:absolute; top:0;left:0;right:0;bottom:0;
    background: linear-gradient(90deg, transparent, rgba(139,92,246,0.1), transparent);
    background-size:200% 100%; animation: shimmer 4s linear infinite; pointer-events:none;
}
.hero-header::after {
    content:''; position:absolute; top:-50%;right:-10%; width:500px;height:500px;
    background: radial-gradient(circle, rgba(59,130,246,0.15) 0%, transparent 60%);
    pointer-events:none; border-radius:50%; mix-blend-mode: screen;
}
.hero-badge {
    display:inline-flex; align-items:center; gap:8px;
    background: linear-gradient(90deg, rgba(59,130,246,0.1), rgba(139,92,246,0.1));
    border: 1px solid rgba(139,92,246,0.3); color: #c4b5fd;
    padding: 6px 16px; border-radius: 30px; font-size: 0.75rem; font-weight: 800;
    text-transform: uppercase; letter-spacing: 0.15em; margin-bottom: 18px;
    animation: fadeRight 0.8s cubic-bezier(0.16, 1, 0.3, 1) 0.2s both;
    box-shadow: none;
}
.hero-badge .pulse-dot { width:8px;height:8px;border-radius:50%;background:#8b5cf6;position:relative;display:inline-block; }
.hero-badge .pulse-dot::after { content:'';position:absolute;top:0;left:0;width:100%;height:100%;border-radius:50%;background:#8b5cf6;animation:pulseRing 2s ease-out infinite; }
.hero-header h1 {
    margin:0; font-weight:900; font-size:2.6rem; letter-spacing:-0.04em;
    background: linear-gradient(135deg, #ffffff 0%, #93c5fd 50%, #c4b5fd 100%);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    animation: fadeRight 0.8s cubic-bezier(0.16, 1, 0.3, 1) 0.3s both;
}
.hero-header .hero-sub { margin:12px 0 0; font-weight:500; color:#94a3b8; font-size:1.05rem; animation:fadeRight 0.8s cubic-bezier(0.16, 1, 0.3, 1) 0.4s both; }
.hero-header .hero-meta { margin-top:24px; display:flex; gap:28px; animation:fadeRight 0.8s cubic-bezier(0.16, 1, 0.3, 1) 0.5s both; }
.hero-header .meta-item { display:flex; align-items:center; gap:8px; font-size:0.85rem; color:#cbd5e1; font-weight:600; }
.hero-header .meta-dot { width:6px;height:6px;border-radius:50%; display:inline-block; box-shadow: 0 0 10px currentColor; }

/* ===== STATS ROW (3D Holographic Cards) ===== */
.stats-grid { display:grid; grid-template-columns:repeat(5,1fr); gap:20px; margin-bottom:2.5rem; perspective: 1000px; }
.stat-card {
    position:relative; overflow:hidden;
    background: linear-gradient(165deg, rgba(30,41,59,0.7), rgba(15,23,42,0.9));
    backdrop-filter: blur(25px); -webkit-backdrop-filter: blur(25px);
    border: 1px solid rgba(255,255,255,0.07); border-radius: 20px;
    padding: 1.6rem 1.4rem; text-align: center;
    transition: all 0.5s cubic-bezier(0.2, 0.8, 0.2, 1);
    transform-style: preserve-3d;
    animation: cardEnter 0.8s cubic-bezier(0.2, 0.8, 0.2, 1) both;
}
.stat-card:nth-child(1){animation-delay:0.1s} .stat-card:nth-child(2){animation-delay:0.2s}
.stat-card:nth-child(3){animation-delay:0.3s} .stat-card:nth-child(4){animation-delay:0.4s}
.stat-card:nth-child(5){animation-delay:0.5s}
.stat-card::before {
    content:''; position:absolute; top:0;left:0;right:0; height:3px;
    background: linear-gradient(90deg, transparent, var(--accent, #3b82f6), transparent); opacity:0;
    transition: opacity 0.5s ease, height 0.3s ease;
}
.stat-card:hover { 
    transform: translateY(-12px) rotateX(5deg) scale(1.03); 
    border-color: var(--accent); 
    box-shadow: 0 15px 30px rgba(0,0,0,0.4), 0 0 10px var(--glow, rgba(59,130,246,0.1));
}
.stat-card:hover::before { opacity:1; height: 5px; }
.stat-card .sc-icon { font-size:1.8rem; margin-bottom:12px; filter: drop-shadow(0 0 10px var(--accent)); transition: transform 0.3s; }
.stat-card:hover .sc-icon { transform: scale(1.2) translateY(-5px); }
.stat-card .sc-label { font-size:0.75rem; color:#94a3b8; font-weight:700; text-transform:uppercase; letter-spacing:0.15em; margin-bottom:8px; }
.stat-card .sc-value {
    font-family:'JetBrains Mono',monospace; font-size:2rem; font-weight:800; color:#f8fafc;
    text-shadow: none; transition: all 0.3s;
}
.stat-card:hover .sc-value { color: var(--accent); text-shadow: 0 0 10px var(--accent); }
.stat-card .sc-sub { font-size:0.8rem; color:#64748b; margin-top:8px; font-weight:600; }

/* ===== KPI GAUGE CARDS ===== */
.gauge-card {
    position:relative; overflow:hidden;
    background: linear-gradient(145deg, rgba(15,23,42,0.8), rgba(2,5,10,0.95));
    backdrop-filter: blur(30px); border: 1px solid rgba(255,255,255,0.05);
    border-radius: 24px; padding: 2rem 1.5rem 1rem; text-align: center;
    transition: all 0.6s cubic-bezier(0.16, 1, 0.3, 1);
    box-shadow: 0 20px 40px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.05);
}
.gauge-card::before {
    content:''; position:absolute; inset:-2px; z-index:-1;
    background: conic-gradient(from 0deg, transparent, var(--accent), transparent 30%);
    animation: borderRotate 4s linear infinite; opacity: 0; transition: opacity 0.4s;
}
.gauge-card:hover { transform: translateY(-10px) scale(1.02); border-color: transparent; }
.gauge-card:hover::before { opacity: 1; }
.gauge-card .gc-label { font-size:0.85rem; color:#cbd5e1; font-weight:800; text-transform:uppercase; letter-spacing:0.15em; margin-bottom:4px; }
.gauge-card .gc-method { font-size:0.75rem; color:#64748b; font-weight:600; margin-bottom:12px; }

.gauge-blue { --accent:#3b82f6; --glow:rgba(59,130,246,0.3); }
.gauge-emerald { --accent:#10b981; --glow:rgba(16,185,129,0.3); }
.gauge-violet { --accent:#8b5cf6; --glow:rgba(139,92,246,0.3); }

/* ===== ALERTS (Glowing Neon) ===== */
.alert-bar {
    padding: 1.2rem 1.8rem; border-radius: 16px; margin-bottom: 2rem;
    font-size: 0.95rem; display: flex; align-items: center; gap: 18px;
    backdrop-filter: blur(15px); animation: fadeUp 0.6s ease-out 0.4s both;
    position: relative; overflow: hidden;
}
.alert-bar::after {
    content:''; position:absolute; top:0; left:0; width:100%; height:100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.05), transparent);
    animation: shimmer 3s linear infinite; pointer-events: none;
}
.alert-danger {
    background: rgba(244,63,94,0.08); border: 1px solid rgba(244,63,94,0.3);
    border-left: 6px solid #f43f5e; color: #ffe4e6;
    animation: fadeUp 0.6s ease-out 0.4s both, glowPulse 3s infinite;
}
.alert-danger strong { color: #fecdd3; font-weight: 800; letter-spacing: 0.05em; text-shadow: none; }
.alert-ok { background: rgba(16,185,129,0.08); border: 1px solid rgba(16,185,129,0.3); border-left: 6px solid #10b981; color: #d1fae5; box-shadow: none; }
.alert-ok strong { color: #a7f3d0; font-weight: 800; text-shadow: none; }

/* ===== SECTION HEADERS ===== */
.sec-head { display:flex; align-items:center; gap:16px; margin-bottom:10px; animation:fadeRight 0.7s cubic-bezier(0.16, 1, 0.3, 1) both; }
.sec-head .sec-dot { width:12px;height:12px; border-radius:50%; display:inline-block; box-shadow: 0 0 5px var(--dot-color); }
.sec-head .sec-title { color:#f8fafc; font-size:1.4rem; font-weight:800; letter-spacing:-0.02em; }
.sec-desc { color:#94a3b8; font-size:0.95rem; line-height:1.7; margin-bottom:2rem; animation:fadeRight 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.1s both; }

/* ===== CHART WRAPPERS ===== */
.chart-wrap {
    background: rgba(15,23,42,0.4); border: 1px solid rgba(255,255,255,0.03);
    border-radius: 24px; padding: 1.5rem; margin-bottom: 1.8rem;
    transition: all 0.5s cubic-bezier(0.16, 1, 0.3, 1); animation: fadeUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) both;
    backdrop-filter: blur(20px);
}
.chart-wrap:hover { border-color: rgba(139,92,246,0.3); box-shadow: 0 10px 30px rgba(0,0,0,0.4); transform: scale(1.01); }

/* ===== ANIMATED SEPARATOR ===== */
.sep {
    height: 2px; margin: 3rem 0;
    background: linear-gradient(90deg, transparent, rgba(59,130,246,0.5), rgba(139,92,246,0.5), transparent);
    box-shadow: 0 0 20px rgba(139,92,246,0.4); animation: fadeUp 0.6s ease-out both;
}

/* ===== TABS & NAVIGATION (Cinematic) ===== */
div[data-baseweb="tab-list"] { gap:10px !important; border-bottom: 2px solid rgba(255,255,255,0.05) !important; margin-bottom: 2.5rem !important; }
button[data-baseweb="tab"] {
    font-size: 1rem !important; font-weight: 600 !important; color: #64748b !important;
    background: transparent !important; border: none !important;
    padding: 1rem 2rem !important; transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1) !important;
    letter-spacing: 0.05em !important; cursor: pointer !important; text-transform: uppercase !important;
    position: relative; overflow: hidden; border-radius: 8px 8px 0 0 !important;
}
button[data-baseweb="tab"]::before {
    content: ''; position: absolute; bottom: 0; left: 0; width: 100%; height: 3px;
    background: linear-gradient(90deg, #3b82f6, #8b5cf6); transform: scaleX(0); transform-origin: left; transition: transform 0.4s ease;
}
button[data-baseweb="tab"]:hover { color: #e2e8f0 !important; background: rgba(255,255,255,0.03) !important; }
button[data-baseweb="tab"]:hover::before { transform: scaleX(1); }
button[data-baseweb="tab"][aria-selected="true"] {
    color: #ffffff !important; font-weight: 800 !important;
    background: linear-gradient(180deg, rgba(59,130,246,0.1) 0%, transparent 100%) !important;
    text-shadow: none;
}
button[data-baseweb="tab"][aria-selected="true"]::before { transform: scaleX(1); box-shadow: none; }

/* ===== TAB PANEL TRANSITIONS (3D Slide & Scale) ===== */
div[data-baseweb="tab-panel"] {
    animation: tabPanelEpic 0.9s cubic-bezier(0.16, 1, 0.3, 1) both; will-change: transform, opacity, filter;
}
@keyframes tabPanelEpic {
    0% { opacity: 0; transform: translateY(40px) scale(0.95) rotateX(5deg); filter: blur(10px); }
    100% { opacity: 1; transform: translateY(0) scale(1) rotateX(0); filter: blur(0); }
}

/* ===== CURSOR & SIDEBAR ===== */
a, button, [data-baseweb="tab"], select, label, .stat-card, .gauge-card, .backlog-card, input { cursor: pointer !important; }
section[data-testid="stSidebar"] { 
    background: rgba(5,11,24,0.8) !important; backdrop-filter: blur(30px) !important; 
    border-right: 1px solid rgba(255,255,255,0.05) !important; 
}
section[data-testid="stSidebar"] .stMarkdown h3 { color: #f8fafc !important; font-size: 1.1rem !important; font-weight: 800 !important; letter-spacing: 0.1em !important; text-transform: uppercase !important; }

/* ===== BACKLOG CARDS ===== */
.backlog-card {
    background: rgba(244,63,94,0.05); border: 1px solid rgba(244,63,94,0.2);
    border-radius: 16px; padding: 1.2rem 1.8rem; margin-bottom: 15px;
    display: flex; align-items: center; justify-content: space-between;
    transition: all 0.5s cubic-bezier(0.16, 1, 0.3, 1); animation: fadeUp 0.6s ease-out both;
    position: relative; overflow: hidden;
}
.backlog-card::before { content:''; position:absolute; left:0; top:0; height:100%; width:4px; background: #f43f5e; box-shadow: none; }
.backlog-card:hover { 
    background: rgba(244,63,94,0.1); transform: translateX(10px) scale(1.01); 
    border-color: rgba(244,63,94,0.4); box-shadow: 0 8px 15px rgba(0,0,0,0.2); 
}
.backlog-dates { color: #fecdd3; font-weight: 700; font-size: 1rem; letter-spacing: 0.05em; }
.backlog-dur { color: #ffffff; font-size: 0.9rem; font-weight: 800; background: linear-gradient(135deg, #f43f5e, #be123c); padding: 6px 16px; border-radius: 20px; box-shadow: none; }

/* ===== STREAMLIT OVERRIDES ===== */
.stMetric div[data-testid="stMetricValue"] { color:#f8fafc !important; font-family:'JetBrains Mono',monospace !important; text-shadow: none; }
</style>
""", unsafe_allow_html=True)

# =====================================================================
# DATA & BACKLOG
# =====================================================================
@st.cache_data
def load_data():
    p = Path(__file__).resolve().parent.parent / "data" / "processed" / "uac_database.db"
    if not p.exists(): st.error("Database not found. Run src/db_ingest.py first."); st.stop()
    import sqlite3
    conn = sqlite3.connect(p)
    d = pd.read_sql("SELECT * FROM kpi_data", conn)
    conn.close()
    d['date'] = pd.to_datetime(d['date'])
    return d

df = load_data()

def get_backlogs(data, methodology="corrected"):
    w = 14
    if methodology == "corrected":
        prev = data['hhs_care'].shift(1).fillna(data['hhs_care'].iloc[0])
        eff = data['discharged'] / (prev + data['transferred']).replace(0, 1)
    else:
        eff = data['discharged'] / data['hhs_care'].replace(0, 1)
    ch = data['hhs_care'].diff(w); roll = eff.rolling(w).mean(); med = eff.median()
    flags = (ch > 0) & (roll < med); wins = []; ins = False; si = None
    for i, f in enumerate(flags):
        if f and not ins: ins = True; si = i
        elif not f and ins:
            ins = False
            if (i - si) >= w: wins.append((data['date'].iloc[si], data['date'].iloc[i-1]))
            si = None
    if ins and (len(data) - si) >= w: wins.append((data['date'].iloc[si], data['date'].iloc[-1]))
    return wins, flags

# =====================================================================
# PLOTLY DARK THEME
# =====================================================================
def dark_fig(fig, h=420):
    fig.update_layout(
        font=dict(family="Inter", color="#94a3b8", size=11),
        title_font=dict(family="Inter", size=14, color="#e2e8f0"),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(10,22,40,0.4)",
        xaxis=dict(gridcolor="rgba(148,163,184,0.05)", linecolor="rgba(148,163,184,0.1)", zeroline=False),
        yaxis=dict(gridcolor="rgba(148,163,184,0.05)", linecolor="rgba(148,163,184,0.1)", zeroline=False),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#64748b", size=10)),
        margin=dict(l=50, r=30, t=50, b=40), height=h,
        hoverlabel=dict(bgcolor="#0f172a", font_size=12, font_family="Inter", bordercolor="rgba(59,130,246,0.3)")
    )
    return fig

# =====================================================================
# SIDEBAR
# =====================================================================
st.sidebar.markdown("### Control Panel")
mn, mx = df['date'].min().to_pydatetime(), df['date'].max().to_pydatetime()
sd, ed = st.sidebar.date_input("Reporting Interval", value=[mn, mx], min_value=mn, max_value=mx)
s_dt, e_dt = pd.to_datetime(sd), pd.to_datetime(ed)
kpi_type = st.sidebar.radio("KPI Methodology", ["Corrected Pool-Based", "Literal (Raw)"],
    help="Corrected: flow / (prev stock + inflow), bounded 0-100%. Literal: flow / same-day stock, unbounded.")

# Compute backlogs dynamically based on selected methodology
methodology = "corrected" if kpi_type == "Corrected Pool-Based" else "literal"
backlog_windows, backlog_flags = get_backlogs(df, methodology)
df['backlog_active'] = backlog_flags.astype(int)

mask = (df['date'] >= s_dt) & (df['date'] <= e_dt)
dff = df[mask].reset_index(drop=True)

# =====================================================================
# HEADER
# =====================================================================
now_str = datetime.now().strftime("%B %d, %Y at %I:%M %p")
st.markdown(f"""
<div class="hero-header">
    <div class="hero-badge"><span class="pulse-dot"></span> Operational Intelligence Platform</div>
    <h1>Care Transition Efficiency & Placement Outcome Analytics</h1>
    <div class="hero-sub">HHS Unaccompanied Alien Children Program  |  Process-Efficiency Dashboard</div>

</div>
""", unsafe_allow_html=True)

# =====================================================================
# SUMMARY STATS
# =====================================================================
if not dff.empty:
    lr = dff.iloc[-1]
    t_app = int(dff['apprehended'].sum()); t_tr = int(dff['transferred'].sum()); t_dis = int(dff['discharged'].sum())
    avg_hhs = int(dff['hhs_care'].mean()); cur_hhs = int(lr['hhs_care'])

    st.markdown(f"""
    <div class="stats-grid">
        <div class="stat-card" style="--accent:#f43f5e;"><div class="sc-icon">&#9656;</div>
            <div class="sc-label">Apprehended</div><div class="sc-value">{t_app:,}</div>
            <div class="sc-sub">Entered CBP custody</div></div>
        <div class="stat-card" style="--accent:#f97316;"><div class="sc-icon">&#8644;</div>
            <div class="sc-label">Transferred</div><div class="sc-value">{t_tr:,}</div>
            <div class="sc-sub">CBP to HHS transitions</div></div>
        <div class="stat-card" style="--accent:#10b981;"><div class="sc-icon">&#10003;</div>
            <div class="sc-label">Discharged</div><div class="sc-value">{t_dis:,}</div>
            <div class="sc-sub">Placed with sponsors</div></div>
        <div class="stat-card" style="--accent:#3b82f6;"><div class="sc-icon">&#9878;</div>
            <div class="sc-label">Avg. Population</div><div class="sc-value">{avg_hhs:,}</div>
            <div class="sc-sub">Mean shelter occupancy</div></div>
        <div class="stat-card" style="--accent:#8b5cf6;"><div class="sc-icon">&#9673;</div>
            <div class="sc-label">Current Stock</div><div class="sc-value">{cur_hhs:,}</div>
            <div class="sc-sub">Latest HHS care count</div></div>
    </div>
    """, unsafe_allow_html=True)

    # ALERT
    is_bl = lr['backlog_active'] == 1
    hhs_ch = lr['hhs_care'] - dff['hhs_care'].iloc[0]
    if is_bl:
        st.markdown(f'<div class="alert-bar alert-danger"><span class="alert-icon">&#9888;</span><div><strong>ACTIVE BACKLOG DETECTED</strong> Discharge outflows are failing to keep pace. Current stock: {cur_hhs:,} ({hhs_ch:+,.0f} net change).</div></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="alert-bar alert-ok"><span class="alert-icon">&#10004;</span><div><strong>OPERATIONAL EQUILIBRIUM</strong> Transition capacity is matching or exceeding inflows. Current stock: {cur_hhs:,} ({hhs_ch:+,.0f} net change).</div></div>', unsafe_allow_html=True)

# =====================================================================
# TABS
# =====================================================================
tab1, tab2, tab3, tab4 = st.tabs(["Pipeline Flow", "Efficiency KPIs", "Bottleneck Analysis", "Operational Trends"])

# =====================================================================
# TAB 1: PIPELINE FLOW
# =====================================================================
with tab1:
    st.markdown('<div class="sec-head"><span class="sec-dot" style="--dot-color:#3b82f6;background:#3b82f6;"></span><span class="sec-title">Interactive Pipeline Flow</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-desc">Volumetric flow from border apprehension through CBP holding, transfer to HHS care, and final sponsor placement.</div>', unsafe_allow_html=True)

    if not dff.empty:
        cbp_ch = dff['cbp_custody'].iloc[-1] - dff['cbp_custody'].iloc[0]
        hhs_ch2 = dff['hhs_care'].iloc[-1] - dff['hhs_care'].iloc[0]
        labels = ["Apprehended","CBP Custody","HHS Care","Sponsor Placement","CBP Accum.","HHS Accum."]
        colors = ["#f43f5e","#f97316","#3b82f6","#10b981","#475569","#eab308"]
        src,tgt,val,lc = [],[],[],[]
        src.append(0);tgt.append(1);val.append(t_app);lc.append("rgba(244,63,94,0.15)")
        src.append(1);tgt.append(2);val.append(t_tr);lc.append("rgba(249,115,22,0.15)")
        src.append(2);tgt.append(3);val.append(t_dis);lc.append("rgba(16,185,129,0.15)")
        if cbp_ch>0: src.append(1);tgt.append(4);val.append(cbp_ch);lc.append("rgba(71,85,105,0.1)")
        elif cbp_ch<0: src.append(4);tgt.append(1);val.append(abs(cbp_ch));lc.append("rgba(71,85,105,0.1)")
        if hhs_ch2>0: src.append(2);tgt.append(5);val.append(hhs_ch2);lc.append("rgba(234,179,8,0.1)")
        elif hhs_ch2<0: src.append(5);tgt.append(2);val.append(abs(hhs_ch2));lc.append("rgba(234,179,8,0.1)")

        fs = go.Figure(data=[go.Sankey(node=dict(pad=22,thickness=26,line=dict(color="rgba(255,255,255,0.05)",width=0.5),label=labels,color=colors),
            link=dict(source=src,target=tgt,value=val,color=lc))])
        fs = dark_fig(fs, 520); fs.update_layout(title_text="UAC Operational Pipeline")
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True); st.plotly_chart(fs, width="stretch"); st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="sep"></div>', unsafe_allow_html=True)
        st.markdown('<div class="sec-head"><span class="sec-dot" style="--dot-color:#8b5cf6;background:#8b5cf6;"></span><span class="sec-title">Stock and Flow Time Series</span></div>', unsafe_allow_html=True)

        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=dff['date'],y=dff['hhs_care'],name='HHS Care',line=dict(color='#3b82f6',width=2.5),fill='tozeroy',fillcolor='rgba(59,130,246,0.06)'))
        fig2.add_trace(go.Scatter(x=dff['date'],y=dff['cbp_custody'],name='CBP Custody',line=dict(color='#f97316',width=2),yaxis='y2'))
        fig2.add_trace(go.Scatter(x=dff['date'],y=dff['apprehended'],name='Apprehended',line=dict(color='#f43f5e',width=1.2,dash='dot')))
        fig2.add_trace(go.Scatter(x=dff['date'],y=dff['transferred'],name='Transferred',line=dict(color='#a78bfa',width=1.2,dash='dot')))
        fig2.add_trace(go.Scatter(x=dff['date'],y=dff['discharged'],name='Discharged',line=dict(color='#34d399',width=1.2,dash='dot')))
        fig2 = dark_fig(fig2, 440)
        fig2.update_layout(title="System Stocks and Daily Flows",hovermode="x unified",
            yaxis=dict(title="HHS Care"),yaxis2=dict(title="CBP Custody",overlaying='y',side='right',showgrid=False))
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True); st.plotly_chart(fig2, width="stretch"); st.markdown('</div>', unsafe_allow_html=True)

# =====================================================================
# TAB 2: EFFICIENCY KPIs
# =====================================================================
with tab2:
    st.markdown('<div class="sec-head"><span class="sec-dot" style="--dot-color:#10b981;background:#10b981;"></span><span class="sec-title">Performance KPI Dashboard</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-desc">Track rolling averages of transition KPIs. Toggle between corrected (pool-based) and literal methodologies in the sidebar.</div>', unsafe_allow_html=True)

    if not dff.empty:
        ic = kpi_type == "Corrected Pool-Based"
        tc = 'transfer_eff_corrected' if ic else 'transfer_eff_literal'
        dc = 'discharge_eff_corrected' if ic else 'discharge_eff_literal'
        ml = "Corrected" if ic else "Literal"
        lt = lr[tc]; ld = lr[dc]; ltp = lr['throughput_overall_7d']
        fr = dff.iloc[0]; dt_t = lt - fr[tc]; dt_d = ld - fr[dc]; dt_p = ltp - fr['throughput_overall_7d']

        # Gauge Charts
        def make_gauge(value, title, color, ref_delta):
            fig = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=value*100,
                number=dict(suffix="%", font=dict(size=32, color="#f1f5f9", family="JetBrains Mono")),
                delta=dict(reference=(value - ref_delta)*100, suffix="%", font=dict(size=14),
                    increasing=dict(color="#34d399"), decreasing=dict(color="#fb7185")),
                gauge=dict(
                    axis=dict(range=[0, 100 if ic else max(value*100*2, 100)], tickcolor="#334155", dtick=20,
                        tickfont=dict(color="#475569", size=9)),
                    bar=dict(color=color, thickness=0.7),
                    bgcolor="rgba(15,23,42,0.8)",
                    borderwidth=0,
                    steps=[
                        dict(range=[0, 30], color="rgba(244,63,94,0.08)"),
                        dict(range=[30, 70], color="rgba(234,179,8,0.06)"),
                        dict(range=[70, 100], color="rgba(16,185,129,0.06)")
                    ],
                    threshold=dict(line=dict(color="#f43f5e", width=2), thickness=0.8, value=25)
                )
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", font=dict(family="Inter", color="#94a3b8"),
                height=220, margin=dict(l=30, r=30, t=30, b=10)
            )
            return fig

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f'<div class="gauge-card gauge-blue" style="animation:fadeUp 0.5s ease-out 0.1s both;"><div class="gc-label">Transfer Efficiency</div><div class="gc-method">{ml} methodology</div></div>', unsafe_allow_html=True)
            st.plotly_chart(make_gauge(lt, "Transfer Eff.", "#3b82f6", dt_t), width="stretch", config={'displayModeBar': False})
        with c2:
            st.markdown(f'<div class="gauge-card gauge-emerald" style="animation:fadeUp 0.5s ease-out 0.2s both;"><div class="gc-label">Discharge Effectiveness</div><div class="gc-method">{ml} methodology</div></div>', unsafe_allow_html=True)
            st.plotly_chart(make_gauge(ld, "Discharge Eff.", "#10b981", dt_d), width="stretch", config={'displayModeBar': False})
        with c3:
            st.markdown(f'<div class="gauge-card gauge-violet" style="animation:fadeUp 0.5s ease-out 0.3s both;"><div class="gc-label">Pipeline Throughput (7d)</div><div class="gc-method">Rolling window</div></div>', unsafe_allow_html=True)
            st.plotly_chart(make_gauge(ltp, "Throughput", "#8b5cf6", dt_p), width="stretch", config={'displayModeBar': False})

        st.markdown('<div class="sep"></div>', unsafe_allow_html=True)

        # Rolling KPI Charts
        st.markdown('<div class="sec-head"><span class="sec-dot" style="--dot-color:#3b82f6;background:#3b82f6;"></span><span class="sec-title">KPI Rolling Averages</span></div>', unsafe_allow_html=True)
        fk = go.Figure()
        fk.add_trace(go.Scatter(x=dff['date'],y=dff[f'{tc}_7d'],name='Transfer Eff. (7d)',line=dict(color='#3b82f6',width=2.5)))
        fk.add_trace(go.Scatter(x=dff['date'],y=dff[f'{tc}_30d'],name='Transfer Eff. (30d)',line=dict(color='#60a5fa',width=1.5,dash='dash')))
        fk.add_trace(go.Scatter(x=dff['date'],y=dff[f'{dc}_7d'],name='Discharge Eff. (7d)',line=dict(color='#10b981',width=2.5)))
        fk.add_trace(go.Scatter(x=dff['date'],y=dff[f'{dc}_30d'],name='Discharge Eff. (30d)',line=dict(color='#34d399',width=1.5,dash='dash')))
        fk = dark_fig(fk, 400); fk.update_layout(title="Operational Ratios Over Time",hovermode="x unified",yaxis=dict(tickformat=".1%"))
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True); st.plotly_chart(fk, width="stretch"); st.markdown('</div>', unsafe_allow_html=True)

        # Throughput
        st.markdown('<div class="sec-head"><span class="sec-dot" style="--dot-color:#8b5cf6;background:#8b5cf6;"></span><span class="sec-title">Pipeline Throughput</span></div>', unsafe_allow_html=True)
        ft = go.Figure()
        ft.add_trace(go.Scatter(x=dff['date'],y=dff['throughput_overall_7d'],name='Overall (7d)',line=dict(color='#8b5cf6',width=2.5),fill='tozeroy',fillcolor='rgba(139,92,246,0.05)'))
        ft.add_trace(go.Scatter(x=dff['date'],y=dff['throughput_overall_30d'],name='Overall (30d)',line=dict(color='#a78bfa',width=1.5,dash='dot')))
        ft.add_trace(go.Scatter(x=dff['date'],y=dff['throughput_hhs_7d'],name='HHS Only (7d)',line=dict(color='#ec4899',width=1.5)))
        ft.add_shape(type="line",x0=dff['date'].min(),x1=dff['date'].max(),y0=1.0,y1=1.0,line=dict(color="rgba(244,63,94,0.4)",width=1.5,dash="dash"))
        ft = dark_fig(ft, 380); ft.update_layout(title="Rolling Throughput (100% = equilibrium)",hovermode="x unified",yaxis=dict(tickformat=".0%"))
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True); st.plotly_chart(ft, width="stretch"); st.markdown('</div>', unsafe_allow_html=True)

# =====================================================================
# TAB 3: BOTTLENECK ANALYSIS
# =====================================================================
with tab3:
    st.markdown('<div class="sec-head"><span class="sec-dot" style="--dot-color:#f43f5e;background:#f43f5e;"></span><span class="sec-title">Systemic Bottleneck Detection</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-desc">Shaded regions highlight sustained backlog periods (14+ days) where care stock accumulates while discharge rates fall below historical median levels.</div>', unsafe_allow_html=True)

    if not dff.empty:
        fb = go.Figure()
        fb.add_trace(go.Scatter(x=dff['date'],y=dff['hhs_care'],name='HHS Care Stock',line=dict(color='#3b82f6',width=2.5),fill='tozeroy',fillcolor='rgba(59,130,246,0.05)'))
        for sw, ew in backlog_windows:
            if sw <= e_dt and ew >= s_dt:
                fb.add_vrect(x0=max(sw,s_dt),x1=min(ew,e_dt),fillcolor="rgba(244,63,94,0.08)",layer="below",line_width=0,
                    annotation_text="Backlog",annotation_position="top left",annotation=dict(font_size=9,font_color="rgba(244,63,94,0.6)"))
        fb = dark_fig(fb, 480); fb.update_layout(title="HHS Care Stock with Detected Backlog Windows",hovermode="x unified",yaxis_title="Children in HHS Care")
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True); st.plotly_chart(fb, width="stretch"); st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="sep"></div>', unsafe_allow_html=True)
        active = [(w[0],w[1]) for w in backlog_windows if w[0] <= e_dt and w[1] >= s_dt]
        if active:
            st.markdown(f'<div class="sec-head"><span class="sec-dot" style="--dot-color:#f43f5e;background:#f43f5e;"></span><span class="sec-title">Detected Backlog Periods ({len(active)})</span></div>', unsafe_allow_html=True)
            for i, (s, e) in enumerate(active):
                os_dt, oe_dt = max(s, s_dt), min(e, e_dt)
                dur = (oe_dt - os_dt).days + 1
                st.markdown(f'<div class="backlog-card" style="animation-delay:{i*0.1}s;"><div class="backlog-dates">{os_dt.strftime("%b %d, %Y")} &rarr; {oe_dt.strftime("%b %d, %Y")}</div><div class="backlog-dur">{dur} days</div></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="alert-bar alert-ok"><span class="alert-icon">&#10004;</span><div><strong>No backlogs detected</strong> in the selected date range.</div></div>', unsafe_allow_html=True)

# =====================================================================
# TAB 4: OPERATIONAL TRENDS
# =====================================================================
with tab4:
    st.markdown('<div class="sec-head"><span class="sec-dot" style="--dot-color:#eab308;background:#eab308;"></span><span class="sec-title">Operational Trend Analysis</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-desc">Identify processing patterns by day of week and month. Statistical tests confirm discharge rates are significantly higher on weekends.</div>', unsafe_allow_html=True)

    if not dff.empty:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="sec-head" style="font-size:1rem;"><span class="sec-dot" style="--dot-color:#f97316;background:#f97316;"></span><span class="sec-title">Day-of-Week Pattern</span></div>', unsafe_allow_html=True)
            wl = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
            dw = dff.groupby('weekday')[['transferred','discharged']].mean().reset_index()
            dw['d'] = dw['weekday'].map(lambda x: wl[x])
            fw = go.Figure()
            fw.add_trace(go.Bar(x=dw['d'],y=dw['transferred'],name='Transfers',marker=dict(color='#f97316',cornerradius=6)))
            fw.add_trace(go.Bar(x=dw['d'],y=dw['discharged'],name='Discharges',marker=dict(color='#10b981',cornerradius=6)))
            fw = dark_fig(fw, 380); fw.update_layout(title="Avg. Daily Flows by Weekday",barmode='group')
            st.markdown('<div class="chart-wrap">', unsafe_allow_html=True); st.plotly_chart(fw, width="stretch"); st.markdown('</div>', unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="sec-head" style="font-size:1rem;"><span class="sec-dot" style="--dot-color:#8b5cf6;background:#8b5cf6;"></span><span class="sec-title">Monthly Volume Trends</span></div>', unsafe_allow_html=True)
            dff['ym'] = dff['date'].dt.to_period('M').astype(str)
            dm = dff.groupby('ym')[['apprehended','transferred','discharged']].sum().reset_index()
            fm = go.Figure()
            fm.add_trace(go.Bar(x=dm['ym'],y=dm['apprehended'],name='Apprehended',marker=dict(color='#f43f5e',cornerradius=6)))
            fm.add_trace(go.Bar(x=dm['ym'],y=dm['transferred'],name='Transferred',marker=dict(color='#f97316',cornerradius=6)))
            fm.add_trace(go.Bar(x=dm['ym'],y=dm['discharged'],name='Discharged',marker=dict(color='#10b981',cornerradius=6)))
            fm = dark_fig(fm, 380); fm.update_layout(title="Monthly Total Volumes",barmode='group',xaxis=dict(tickangle=45))
            st.markdown('<div class="chart-wrap">', unsafe_allow_html=True); st.plotly_chart(fm, width="stretch"); st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="sep"></div>', unsafe_allow_html=True)

        # Heatmap
        st.markdown('<div class="sec-head"><span class="sec-dot" style="--dot-color:#06b6d4;background:#06b6d4;"></span><span class="sec-title">Processing Intensity Heatmap</span></div>', unsafe_allow_html=True)
        dff['mn'] = dff['date'].dt.strftime('%b %Y')
        dff['dn'] = dff['date'].dt.day_name()
        do = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
        hd = dff.groupby(['dn','mn'])['discharged'].mean().reset_index()
        hp = hd.pivot(index='dn',columns='mn',values='discharged').reindex(do)
        fh = go.Figure(data=go.Heatmap(z=hp.values,x=hp.columns,y=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],
            colorscale=[[0,'#050b18'],[0.2,'#0f2847'],[0.4,'#1d4ed8'],[0.6,'#3b82f6'],[0.8,'#60a5fa'],[1.0,'#93c5fd']],
            hovertemplate='%{y}, %{x}<br>Avg Discharges: %{z:.1f}<extra></extra>'))
        fh = dark_fig(fh, 320); fh.update_layout(title="Average Daily Discharges by Weekday and Month")
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True); st.plotly_chart(fh, width="stretch"); st.markdown('</div>', unsafe_allow_html=True)


