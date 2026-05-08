import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time
import random

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LogiTemp · Sensor Command",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;700&display=swap');

/* Root Theme */
:root {
    --bg-dark: #0a0e1a;
    --bg-card: #111827;
    --bg-card2: #1a2235;
    --accent-cyan: #00d4ff;
    --accent-green: #00ff9d;
    --accent-orange: #ff7c2a;
    --accent-red: #ff3b5c;
    --accent-yellow: #ffd60a;
    --text-primary: #e8f0fe;
    --text-muted: #8899aa;
    --border: #1e2d42;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--bg-dark) !important;
    color: var(--text-primary);
}

.stApp { background-color: var(--bg-dark) !important; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1424 0%, #0a0e1a 100%) !important;
    border-right: 1px solid var(--border);
}

/* Metric Cards */
.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px 24px;
    margin: 6px 0;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, var(--accent-cyan), transparent);
}
.metric-label {
    font-family: 'Space Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
    color: var(--text-muted);
    text-transform: uppercase;
    margin-bottom: 8px;
}
.metric-value {
    font-family: 'Space Mono', monospace;
    font-size: 28px;
    font-weight: 700;
    color: var(--accent-cyan);
    line-height: 1;
}
.metric-sub {
    font-size: 12px;
    color: var(--text-muted);
    margin-top: 6px;
}

/* Status Badge */
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-family: 'Space Mono', monospace;
    font-weight: 700;
    letter-spacing: 1px;
}
.badge-ok    { background: rgba(0,255,157,0.15); color: #00ff9d; border: 1px solid #00ff9d44; }
.badge-warn  { background: rgba(255,214,10,0.15); color: #ffd60a; border: 1px solid #ffd60a44; }
.badge-crit  { background: rgba(255,59,92,0.15);  color: #ff3b5c; border: 1px solid #ff3b5c44; }

/* Section headers */
.section-header {
    font-family: 'Space Mono', monospace;
    font-size: 11px;
    letter-spacing: 3px;
    color: var(--accent-cyan);
    text-transform: uppercase;
    border-bottom: 1px solid var(--border);
    padding-bottom: 8px;
    margin: 24px 0 16px 0;
}

/* Alert box */
.alert-box {
    background: rgba(255,59,92,0.08);
    border: 1px solid #ff3b5c44;
    border-left: 3px solid #ff3b5c;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 6px 0;
    font-size: 13px;
}
.alert-box-warn {
    background: rgba(255,214,10,0.06);
    border: 1px solid #ffd60a33;
    border-left: 3px solid #ffd60a;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 6px 0;
    font-size: 13px;
}

/* Logo */
.logo-text {
    font-family: 'Space Mono', monospace;
    font-size: 18px;
    font-weight: 700;
    color: var(--accent-cyan);
    letter-spacing: -0.5px;
}
.logo-sub {
    font-size: 10px;
    letter-spacing: 3px;
    color: var(--text-muted);
    text-transform: uppercase;
}

/* Sensor table rows */
.sensor-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 16px;
    background: var(--bg-card2);
    border-radius: 8px;
    margin: 4px 0;
    border: 1px solid var(--border);
}
.sensor-name { font-weight: 500; font-size: 14px; }
.sensor-loc  { font-size: 11px; color: var(--text-muted); }
.sensor-temp {
    font-family: 'Space Mono', monospace;
    font-size: 16px;
    font-weight: 700;
}

/* Plotly chart bg */
.js-plotly-plot .plotly .bg { fill: transparent !important; }

/* Streamlit overrides */
div[data-testid="stMetric"] { display: none; }
.stSelectbox label, .stSlider label { font-size: 12px; color: var(--text-muted); }
</style>
""", unsafe_allow_html=True)


# ─── Data Generation ─────────────────────────────────────────────────────────────
SENSORS = {
    "WH-A · Freezer Bay":    {"zone": "Warehouse A", "target": -18.0, "range": (-22, -14), "unit": "°C", "critical_low": -25, "critical_high": -10},
    "WH-A · Cold Room":      {"zone": "Warehouse A", "target": 4.0,   "range": (2, 7),     "unit": "°C", "critical_low": 0,   "critical_high": 10},
    "WH-B · Chiller 1":      {"zone": "Warehouse B", "target": 2.0,   "range": (0, 5),     "unit": "°C", "critical_low": -2,  "critical_high": 8},
    "WH-B · Chiller 2":      {"zone": "Warehouse B", "target": 2.0,   "range": (0, 5),     "unit": "°C", "critical_low": -2,  "critical_high": 8},
    "Transit · Truck #07":   {"zone": "Fleet",       "target": -20.0, "range": (-24, -16), "unit": "°C", "critical_low": -28, "critical_high": -12},
    "Transit · Truck #12":   {"zone": "Fleet",       "target": 4.0,   "range": (1, 8),     "unit": "°C", "critical_low": -1,  "critical_high": 12},
    "Dock · Receiving Bay":  {"zone": "Loading",     "target": 8.0,   "range": (5, 12),    "unit": "°C", "critical_low": 2,   "critical_high": 16},
    "Pharm · Storage Vault": {"zone": "Pharma Wing", "target": 5.0,   "range": (2, 8),     "unit": "°C", "critical_low": 1,   "critical_high": 10},
}

def gen_history(sensor_name, hours=24):
    cfg = SENSORS[sensor_name]
    now = datetime.now()
    timestamps = [now - timedelta(minutes=10 * i) for i in range(hours * 6)][::-1]
    base = cfg["target"]
    noise = np.cumsum(np.random.randn(len(timestamps)) * 0.3)
    noise = noise - noise.mean()
    temps = base + noise
    # Inject a spike for pharma sensor (for demo drama)
    if "Pharm" in sensor_name:
        temps[80:90] += 5.5
    temps = np.clip(temps, cfg["range"][0] - 3, cfg["range"][1] + 3)
    return pd.DataFrame({"timestamp": timestamps, "temperature": temps})

def get_live_reading(sensor_name):
    cfg = SENSORS[sensor_name]
    lo, hi = cfg["range"]
    return round(random.uniform(lo - 0.5, hi + 0.5), 1)

def sensor_status(temp, cfg):
    if temp <= cfg["critical_low"] or temp >= cfg["critical_high"]:
        return "CRITICAL", "badge-crit"
    lo, hi = cfg["range"]
    margin = (hi - lo) * 0.2
    if temp < lo + margin or temp > hi - margin:
        return "WARNING", "badge-warn"
    return "NOMINAL", "badge-ok"


# ─── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo-text">🌡 LogiTemp</div>', unsafe_allow_html=True)
    st.markdown('<div class="logo-sub">Sensor Command · v2.4</div>', unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("**Navigation**")
    page = st.radio("", ["📊 Live Dashboard", "📈 Trend Analysis", "🚨 Alerts", "📋 Sensor Registry"], label_visibility="collapsed")

    st.markdown("---")
    st.markdown("**Auto-Refresh**")
    auto_refresh = st.toggle("Enable live updates", value=True)
    refresh_rate = st.slider("Interval (sec)", 5, 60, 15, disabled=not auto_refresh)

    st.markdown("---")
    st.markdown("**Filter by Zone**")
    zones = list(set(v["zone"] for v in SENSORS.values()))
    selected_zones = st.multiselect("", zones, default=zones, label_visibility="collapsed")

    st.markdown("---")
    st.caption(f"🕐 Last sync: {datetime.now().strftime('%H:%M:%S')}")
    st.caption("8 sensors online · 0 offline")


# ─── Filter sensors ──────────────────────────────────────────────────────────────
filtered = {k: v for k, v in SENSORS.items() if v["zone"] in selected_zones}
live_readings = {name: get_live_reading(name) for name in filtered}


# ══════════════════════════════════════════════════════════════════════════════════
# PAGE: LIVE DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════════
if "Live Dashboard" in page:
    st.markdown("## 📊 Live Sensor Dashboard")
    st.caption(f"Real-time cold-chain monitoring · {datetime.now().strftime('%A, %d %b %Y  %H:%M')}")

    # ── KPI Row ──
    col1, col2, col3, col4 = st.columns(4)
    all_temps   = list(live_readings.values())
    statuses    = [sensor_status(t, SENSORS[n]) for n, t in live_readings.items()]
    n_crit      = sum(1 for s, _ in statuses if s == "CRITICAL")
    n_warn      = sum(1 for s, _ in statuses if s == "WARNING")
    n_ok        = sum(1 for s, _ in statuses if s == "NOMINAL")

    with col1:
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Sensors Online</div>
          <div class="metric-value">{len(live_readings)}</div>
          <div class="metric-sub">of {len(SENSORS)} total</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Nominal</div>
          <div class="metric-value" style="color:#00ff9d">{n_ok}</div>
          <div class="metric-sub">within target range</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        color = "#ffd60a" if n_warn else "#00ff9d"
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Warnings</div>
          <div class="metric-value" style="color:{color}">{n_warn}</div>
          <div class="metric-sub">approaching limits</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        color = "#ff3b5c" if n_crit else "#00ff9d"
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Critical</div>
          <div class="metric-value" style="color:{color}">{n_crit}</div>
          <div class="metric-sub">immediate action needed</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("")

    # ── Sensor Grid ──
    left_col, right_col = st.columns([3, 2])

    with left_col:
        st.markdown('<div class="section-header">Sensor Readings · All Zones</div>', unsafe_allow_html=True)

        for name, temp in live_readings.items():
            cfg = SENSORS[name]
            status_label, badge_cls = sensor_status(temp, cfg)
            lo, hi = cfg["range"]
            # Gauge bar: map temp between critical_low and critical_high
            pct = (temp - cfg["critical_low"]) / (cfg["critical_high"] - cfg["critical_low"])
            pct = max(0, min(1, pct)) * 100
            bar_color = "#00ff9d" if status_label == "NOMINAL" else ("#ffd60a" if status_label == "WARNING" else "#ff3b5c")

            st.markdown(f"""
            <div class="sensor-row">
              <div>
                <div class="sensor-name">{name}</div>
                <div class="sensor-loc">Zone: {cfg['zone']} · Target: {cfg['target']}°C · Range: [{lo}, {hi}]°C</div>
                <div style="margin-top:6px;height:4px;background:#1e2d42;border-radius:2px;width:180px">
                  <div style="width:{pct}%;height:100%;background:{bar_color};border-radius:2px;transition:width .3s"></div>
                </div>
              </div>
              <div style="text-align:right">
                <div class="sensor-temp" style="color:{bar_color}">{temp}{cfg['unit']}</div>
                <div style="margin-top:6px"><span class="badge {badge_cls}">{status_label}</span></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

    with right_col:
        st.markdown('<div class="section-header">Temperature Map · Gauge</div>', unsafe_allow_html=True)

        # Gauge chart for selected/first sensor
        sel = st.selectbox("Select sensor", list(live_readings.keys()), label_visibility="collapsed")
        t = live_readings[sel]
        cfg = SENSORS[sel]

        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=t,
            delta={"reference": cfg["target"], "valueformat": ".1f"},
            title={"text": sel.split("·")[1].strip() if "·" in sel else sel,
                   "font": {"color": "#8899aa", "size": 13, "family": "Space Mono"}},
            number={"suffix": "°C", "font": {"size": 36, "color": "#00d4ff", "family": "Space Mono"}},
            gauge={
                "axis": {"range": [cfg["critical_low"] - 2, cfg["critical_high"] + 2],
                         "tickcolor": "#8899aa", "tickfont": {"size": 10, "family": "Space Mono"}},
                "bar": {"color": "#00d4ff", "thickness": 0.25},
                "bgcolor": "#111827",
                "bordercolor": "#1e2d42",
                "steps": [
                    {"range": [cfg["critical_low"] - 2, cfg["range"][0]], "color": "rgba(255,59,92,0.2)"},
                    {"range": [cfg["range"][0], cfg["range"][1]], "color": "rgba(0,255,157,0.15)"},
                    {"range": [cfg["range"][1], cfg["critical_high"] + 2], "color": "rgba(255,59,92,0.2)"},
                ],
                "threshold": {"line": {"color": "#ff3b5c", "width": 2},
                              "thickness": 0.75, "value": cfg["critical_high"]},
            }
        ))
        fig_gauge.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=280,
            margin=dict(t=40, b=20, l=20, r=20),
            font={"color": "#e8f0fe"},
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

        # Mini spark for this sensor
        hist = gen_history(sel, hours=4)
        fig_spark = go.Figure()
        fig_spark.add_trace(go.Scatter(
            x=hist["timestamp"], y=hist["temperature"],
            mode="lines", line=dict(color="#00d4ff", width=1.5),
            fill="tozeroy", fillcolor="rgba(0,212,255,0.05)"
        ))
        fig_spark.add_hline(y=cfg["target"], line_dash="dot", line_color="#00ff9d", line_width=1)
        fig_spark.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            height=130, margin=dict(t=10, b=10, l=0, r=0),
            xaxis=dict(showgrid=False, showticklabels=False, color="#8899aa"),
            yaxis=dict(showgrid=True, gridcolor="#1e2d42", color="#8899aa",
                       tickfont=dict(size=9, family="Space Mono")),
            showlegend=False,
        )
        st.plotly_chart(fig_spark, use_container_width=True)
        st.caption(f"↑ Last 4 hrs · dashed = target ({cfg['target']}°C)")

    # ── Zone Heatmap ──
    st.markdown('<div class="section-header">Zone Temperature Heatmap</div>', unsafe_allow_html=True)
    zone_data = {}
    for name, temp in live_readings.items():
        zone = SENSORS[name]["zone"]
        zone_data.setdefault(zone, []).append(temp)

    zone_avgs  = {z: round(np.mean(ts), 1) for z, ts in zone_data.items()}
    zone_names = list(zone_avgs.keys())
    zone_temps = list(zone_avgs.values())

    fig_bar = go.Figure(go.Bar(
        x=zone_names, y=zone_temps,
        marker=dict(
            color=zone_temps,
            colorscale=[[0, "#00d4ff"], [0.5, "#00ff9d"], [1, "#ff3b5c"]],
            showscale=False,
            line=dict(color="#1e2d42", width=1),
        ),
        text=[f"{t}°C" for t in zone_temps],
        textposition="outside",
        textfont=dict(color="#e8f0fe", family="Space Mono", size=11),
    ))
    fig_bar.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=220, margin=dict(t=20, b=20, l=0, r=0),
        xaxis=dict(showgrid=False, color="#8899aa", tickfont=dict(family="Space Mono", size=11)),
        yaxis=dict(showgrid=True, gridcolor="#1e2d42", color="#8899aa",
                   tickfont=dict(family="Space Mono", size=10)),
        bargap=0.4,
    )
    st.plotly_chart(fig_bar, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════════
# PAGE: TREND ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════════
elif "Trend Analysis" in page:
    st.markdown("## 📈 Trend Analysis")
    st.caption("Historical temperature patterns over time")

    col_a, col_b = st.columns([1, 3])
    with col_a:
        sensor_sel = st.selectbox("Sensor", list(filtered.keys()))
        hours_sel  = st.select_slider("Time window", [4, 8, 12, 24, 48, 72], value=24)

    hist = gen_history(sensor_sel, hours=hours_sel)
    cfg  = SENSORS[sensor_sel]
    rolling_avg = hist["temperature"].rolling(window=6, min_periods=1).mean()

    fig = go.Figure()
    fig.add_hrect(y0=cfg["range"][0], y1=cfg["range"][1],
                  fillcolor="rgba(0,255,157,0.05)", line_width=0, annotation_text="Safe Zone",
                  annotation_font=dict(color="#00ff9d", size=10))
    fig.add_trace(go.Scatter(
        x=hist["timestamp"], y=hist["temperature"],
        mode="lines", name="Raw", line=dict(color="rgba(0,212,255,0.4)", width=1),
    ))
    fig.add_trace(go.Scatter(
        x=hist["timestamp"], y=rolling_avg,
        mode="lines", name="Rolling Avg", line=dict(color="#00d4ff", width=2),
        fill="tonexty", fillcolor="rgba(0,212,255,0.04)",
    ))
    fig.add_hline(y=cfg["target"], line_dash="dash", line_color="#00ff9d",
                  annotation_text=f"Target {cfg['target']}°C",
                  annotation_font=dict(color="#00ff9d", size=10))
    fig.add_hline(y=cfg["critical_high"], line_dash="dot", line_color="#ff3b5c",
                  annotation_text="Critical High", annotation_font=dict(color="#ff3b5c", size=10))
    fig.add_hline(y=cfg["critical_low"], line_dash="dot", line_color="#ff3b5c",
                  annotation_text="Critical Low", annotation_font=dict(color="#ff3b5c", size=10))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=380, margin=dict(t=30, b=30, l=0, r=0),
        legend=dict(font=dict(color="#8899aa", family="Space Mono", size=10),
                    bgcolor="rgba(0,0,0,0)", bordercolor="#1e2d42"),
        xaxis=dict(showgrid=True, gridcolor="#1e2d42", color="#8899aa",
                   tickfont=dict(family="Space Mono", size=9)),
        yaxis=dict(showgrid=True, gridcolor="#1e2d42", color="#8899aa",
                   tickfont=dict(family="Space Mono", size=10), ticksuffix="°C"),
    )
    st.plotly_chart(fig, use_container_width=True)

    # Stats row
    c1, c2, c3, c4, c5 = st.columns(5)
    for col, label, val in [
        (c1, "Min", f"{hist['temperature'].min():.1f}°C"),
        (c2, "Max", f"{hist['temperature'].max():.1f}°C"),
        (c3, "Mean", f"{hist['temperature'].mean():.1f}°C"),
        (c4, "Std Dev", f"{hist['temperature'].std():.2f}°C"),
        (c5, "% In Range", f"{((hist['temperature'] >= cfg['range'][0]) & (hist['temperature'] <= cfg['range'][1])).mean()*100:.1f}%"),
    ]:
        col.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">{label}</div>
          <div class="metric-value" style="font-size:20px">{val}</div>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════════
# PAGE: ALERTS
# ══════════════════════════════════════════════════════════════════════════════════
elif "Alerts" in page:
    st.markdown("## 🚨 Active Alerts & Event Log")

    crits, warns = [], []
    for name, temp in live_readings.items():
        status, _ = sensor_status(temp, SENSORS[name])
        if status == "CRITICAL":
            crits.append((name, temp))
        elif status == "WARNING":
            warns.append((name, temp))

    if not crits and not warns:
        st.success("✅ All sensors nominal — no alerts at this time.")
    else:
        if crits:
            st.markdown('<div class="section-header">Critical Alerts</div>', unsafe_allow_html=True)
            for name, temp in crits:
                cfg = SENSORS[name]
                st.markdown(f"""
                <div class="alert-box">
                  🔴 <strong>{name}</strong> — reading <strong>{temp}°C</strong><br>
                  <small>Critical range: [{cfg['critical_low']}, {cfg['critical_high']}]°C · Zone: {cfg['zone']}</small>
                </div>""", unsafe_allow_html=True)

        if warns:
            st.markdown('<div class="section-header">Warnings</div>', unsafe_allow_html=True)
            for name, temp in warns:
                cfg = SENSORS[name]
                st.markdown(f"""
                <div class="alert-box-warn">
                  🟡 <strong>{name}</strong> — reading <strong>{temp}°C</strong><br>
                  <small>Target range: [{cfg['range'][0]}, {cfg['range'][1]}]°C · Zone: {cfg['zone']}</small>
                </div>""", unsafe_allow_html=True)

    # Simulated event log
    st.markdown('<div class="section-header">Event Log (Last 24h)</div>', unsafe_allow_html=True)
    events = [
        {"time": "10:42", "sensor": "Pharm · Storage Vault", "event": "Temperature spike +5.5°C detected", "level": "CRIT"},
        {"time": "10:50", "sensor": "Pharm · Storage Vault", "event": "Temperature returning to nominal",   "level": "WARN"},
        {"time": "09:15", "sensor": "WH-B · Chiller 1",      "event": "Sensor heartbeat restored",         "level": "OK"},
        {"time": "08:30", "sensor": "Transit · Truck #07",    "event": "Door open event — 4 min",           "level": "WARN"},
        {"time": "06:00", "sensor": "All Sensors",            "event": "Daily calibration check passed",    "level": "OK"},
    ]
    lvl_colors = {"CRIT": "#ff3b5c", "WARN": "#ffd60a", "OK": "#00ff9d"}
    for ev in events:
        c = lvl_colors[ev["level"]]
        st.markdown(f"""
        <div style="display:flex;align-items:center;padding:10px 16px;background:#111827;border-radius:8px;margin:4px 0;border:1px solid #1e2d42">
          <span style="font-family:'Space Mono',monospace;font-size:11px;color:#8899aa;width:50px">{ev['time']}</span>
          <span style="width:8px;height:8px;border-radius:50%;background:{c};margin:0 12px;flex-shrink:0"></span>
          <span style="font-size:13px;flex:1"><strong>{ev['sensor']}</strong> — {ev['event']}</span>
          <span class="badge badge-{'ok' if ev['level']=='OK' else 'warn' if ev['level']=='WARN' else 'crit'}">{ev['level']}</span>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════════
# PAGE: SENSOR REGISTRY
# ══════════════════════════════════════════════════════════════════════════════════
elif "Sensor Registry" in page:
    st.markdown("## 📋 Sensor Registry")
    st.caption("Configuration and metadata for all registered sensors")

    rows = []
    for name, cfg in SENSORS.items():
        temp  = live_readings.get(name, "—")
        st, _ = sensor_status(temp, cfg) if isinstance(temp, float) else ("N/A", "")
        rows.append({
            "Sensor ID": name,
            "Zone": cfg["zone"],
            "Target °C": cfg["target"],
            "Safe Min": cfg["range"][0],
            "Safe Max": cfg["range"][1],
            "Crit Low": cfg["critical_low"],
            "Crit High": cfg["critical_high"],
            "Live °C": temp,
            "Status": st,
        })
    df = pd.DataFrame(rows)
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Live °C":  st.column_config.NumberColumn(format="%.1f °C"),
            "Status":   st.column_config.TextColumn(),
        },
    )


# ─── Auto-refresh ─────────────────────────────────────────────────────────────────
if auto_refresh:
    time.sleep(refresh_rate)
    st.rerun()
