import json
import subprocess
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="NOC Overview | AI IT Infrastructure Agent", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #070b14; color: #e2e8f0; }
    section[data-testid="stSidebar"] { background-color: #0b1120; border-right: 1px solid #1e293b; }
    .noc-header { font-size: 0.75rem; letter-spacing: 0.15em; color: #38bdf8; text-transform: uppercase; }
    .noc-title { font-size: 1.8rem; font-weight: 800; color: #f8fafc; margin-bottom: 1rem; }
    .kpi-card { background: linear-gradient(145deg, #0f172a, #0b1120); border: 1px solid #1e293b; border-radius: 12px; padding: 16px 18px; }
    .kpi-label { font-size: 0.72rem; letter-spacing: 0.1em; color: #94a3b8; text-transform: uppercase; }
    .kpi-value { font-size: 1.9rem; font-weight: 700; margin-top: 4px; }
    .gauge-box { background: #0f172a; border: 1px solid #1e293b; border-radius: 14px; padding: 18px; text-align: center; }
    .gauge-ring { width: 110px; height: 110px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 1.25rem; font-weight: 700; color: #f8fafc; margin-bottom: 8px; }
    .gauge-inner { width: 86px; height: 86px; border-radius: 50%; background: #0f172a; display: flex; align-items: center; justify-content: center; }
</style>
""", unsafe_allow_html=True)

report = json.loads(Path("report.json").read_text(encoding="utf-8")) if Path("report.json").exists() else {}
sec = json.loads(Path("sec_report.json").read_text(encoding="utf-8")) if Path("sec_report.json").exists() else {}

with st.sidebar:
    st.markdown("### 🛡️ **NEX-INFRA AGENT**")
    page = st.radio("Navigation", ["NOC Overview", "Systems & Processes", "Network Intelligence", "Security Audit"], label_visibility="collapsed")
    st.divider()
    if st.button("🔄 Run Live Scan", width="stretch"):
        with st.spinner("Scanning..."):
            subprocess.run(["python", "agent.py"], check=False)
            subprocess.run(["python", "sec_check.py"], check=False)
        st.rerun()

metrics = report.get("metrics", {})
cpu = float(metrics.get("cpu_percent", 0))
ram = float(metrics.get("ram_percent", 0))
disk = float(metrics.get("disk_c_percent", 0))
alerts = report.get("alerts", [])
http_checks = report.get("http_checks", [])
tcp_checks = report.get("tcp_checks", [])
conns = sec.get("established_connections_sample", [])
failed_logons = sec.get("failed_logons_count_sample", 0)

http_ok = sum(1 for c in http_checks if c.get("status") == 200)
tcp_ok = sum(1 for c in tcp_checks if c.get("ok"))
total_checks = len(http_checks) + len(tcp_checks)
net_health = round(((http_ok + tcp_ok) / total_checks) * 100, 1) if total_checks else 0.0

def ring(pct: float, color: str, label: str):
    st.markdown(f"""
    <div class="gauge-box">
        <div class="gauge-ring" style="background: conic-gradient({color} {pct}%, #1e293b 0);">
            <div class="gauge-inner">{pct:.1f}%</div>
        </div>
        <div class="kpi-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="noc-header">OPERATIONAL INTELLIGENCE ENGINE</div>', unsafe_allow_html=True)
st.markdown(f'<div class="noc-title">{page}</div>', unsafe_allow_html=True)

if page == "NOC Overview":
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f'<div class="kpi-card"><div class="kpi-label">HOST / OS</div><div class="kpi-value" style="color:#10b981;font-size:1.3rem;">{report.get("host", "N/A")}</div><div style="color:#64748b;font-size:0.8rem;">{report.get("os", "")}</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="kpi-card"><div class="kpi-label">CHECKS PASSED</div><div class="kpi-value" style="color:#38bdf8;">{http_ok + tcp_ok}<span style="font-size:1rem;color:#64748b;">/{total_checks}</span></div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="kpi-card"><div class="kpi-label">ACTIVE ALERTS</div><div class="kpi-value" style="color:{"#f59e0b" if alerts else "#10b981"};">{len(alerts)}</div></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="kpi-card"><div class="kpi-label">FAILED LOGONS</div><div class="kpi-value" style="color:{"#ef4444" if failed_logons > 0 else "#10b981"};">{failed_logons}</div></div>', unsafe_allow_html=True)
    st.write("")
    g1, g2, g3, g4 = st.columns(4)
    with g1: ring(net_health, "#10b981", "NETWORK HEALTH")
    with g2: ring(cpu, "#f59e0b" if cpu >= 75 else "#38bdf8", "CPU UTILIZATION")
    with g3: ring(ram, "#ef4444" if ram >= 85 else "#a855f7", "MEMORY USAGE")
    with g4: ring(disk, "#38bdf8", "DISK (C:) USAGE")
    if alerts:
        for a in alerts: st.warning(f"⚠️ {a}")
    left, right = st.columns(2)
    with left:
        st.markdown("#### 🖥️ Top Memory Processes")
        st.dataframe(report.get("top_memory_processes", []), width="stretch", hide_index=True)
    with right:
        st.markdown("#### 🔐 Active Connections Sample")
        st.dataframe(conns, width="stretch", hide_index=True)
elif page == "Systems & Processes":
    g1, g2, g3 = st.columns(3)
    with g1: ring(cpu, "#38bdf8", "CPU UTILIZATION")
    with g2: ring(ram, "#ef4444" if ram >= 85 else "#a855f7", "MEMORY USAGE")
    with g3: ring(disk, "#10b981", "DISK (C:) USAGE")
    st.dataframe(report.get("top_memory_processes", []), width="stretch", hide_index=True)
elif page == "Network Intelligence":
    st.markdown("#### HTTP Checks")
    st.dataframe(http_checks, width="stretch", hide_index=True)
    st.markdown("#### TCP Port Checks")
    st.dataframe(tcp_checks, width="stretch", hide_index=True)
elif page == "Security Audit":
    st.metric("Failed Logons Sample (Event 4625)", failed_logons)
    st.dataframe(conns, width="stretch", hide_index=True)
