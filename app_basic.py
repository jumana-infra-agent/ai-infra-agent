import json
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="AI IT Infrastructure Agent", layout="wide")
st.title("AI IT Infrastructure Agent")

report_path = Path("report.json")
sec_path = Path("sec_report.json")

if report_path.exists():
    report = json.loads(report_path.read_text(encoding="utf-8"))
    metrics = report.get("metrics", {})

    col1, col2, col3 = st.columns(3)
    col1.metric("CPU", f"{metrics.get('cpu_percent', 0)}%")
    col2.metric("RAM", f"{metrics.get('ram_percent', 0)}%")
    col3.metric("Disk (C:)", f"{metrics.get('disk_c_percent', 0)}%")

    st.subheader("Alerts")
    alerts = report.get("alerts", [])
    if alerts:
        for a in alerts:
            st.warning(a)
    else:
        st.success("No active alerts")

    st.subheader("Top Memory Processes")
    st.dataframe(report.get("top_memory_processes", []), use_container_width=True)

    st.subheader("HTTP & TCP Checks")
    st.json({"http": report.get("http_checks", []), "tcp": report.get("tcp_checks", [])})
else:
    st.info("Run python agent.py first to generate report.json")

if sec_path.exists():
    sec = json.loads(sec_path.read_text(encoding="utf-8"))
    st.subheader("Security Audit Sample")
    st.write(f"Failed logons sample: {sec.get('failed_logons_count_sample', 0)}")
    st.dataframe(sec.get("established_connections_sample", []), use_container_width=True)
