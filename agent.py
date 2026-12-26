import json
import platform
import socket
from datetime import datetime
import psutil
import requests

RAM_WARN = 85.0
CPU_WARN = 80.0

def check_tcp(host: str, port: int, timeout: float = 2.5) -> dict:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return {"host": host, "port": port, "ok": True}
    except Exception as e:
        return {"host": host, "port": port, "ok": False, "error": str(e)}

def check_http(url: str, timeout: float = 5.0) -> dict:
    try:
        r = requests.get(url, timeout=timeout)
        return {"url": url, "status": r.status_code, "ms": round(r.elapsed.total_seconds() * 1000, 1)}
    except Exception as e:
        return {"url": url, "error": str(e)}

def run_agent():
    cpu = psutil.cpu_percent(interval=1)
    vm = psutil.virtual_memory()
    disk = psutil.disk_usage("C:\\")

    top_procs = sorted(
        psutil.process_iter(["name", "memory_percent"]),
        key=lambda p: p.info["memory_percent"] or 0,
        reverse=True,
    )[:5]

    alerts = []
    if vm.percent >= RAM_WARN:
        alerts.append(f"HIGH RAM: {vm.percent}% (>= {RAM_WARN}%)")
    if cpu >= CPU_WARN:
        alerts.append(f"HIGH CPU: {cpu}% (>= {CPU_WARN}%)")

    report = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "host": socket.gethostname(),
        "os": f"{platform.system()} {platform.release()}",
        "metrics": {
            "cpu_percent": cpu,
            "ram_percent": vm.percent,
            "disk_c_percent": disk.percent,
        },
        "top_memory_processes": [
            {"name": p.info["name"], "ram_percent": round(p.info["memory_percent"] or 0, 1)}
            for p in top_procs
        ],
        "http_checks": [
            check_http("https://1.1.1.1"),
            check_http("https://www.google.com"),
        ],
        "tcp_checks": [
            check_tcp("1.1.1.1", 53),
            check_tcp("www.google.com", 443),
        ],
        "alerts": alerts,
    }

    with open("report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"[{report['timestamp']}] Host={report['host']} | CPU={cpu}% | RAM={vm.percent}% | Disk(C)={disk.percent}%")
    for item in report["http_checks"]:
        print("HTTP:", item)
    for item in report["tcp_checks"]:
        print("TCP:", item)
    if alerts:
        print("ALERTS:", " ; ".join(alerts))
    else:
        print("ALERTS: None")
    print("Saved report.json")

if __name__ == "__main__":
    run_agent()
