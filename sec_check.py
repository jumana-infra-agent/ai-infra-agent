import json
import subprocess
import psutil

def active_connections(limit: int = 10) -> list[dict]:
    items = []
    for conn in psutil.net_connections(kind="inet"):
        if conn.status == "ESTABLISHED" and conn.raddr:
            items.append({
                "pid": conn.pid,
                "local": f"{conn.laddr.ip}:{conn.laddr.port}",
                "remote": f"{conn.raddr.ip}:{conn.raddr.port}",
            })
    return items[:limit]

def recent_failed_logons(max_events: int = 5) -> list[dict]:
    ps_cmd = (
        f"Get-WinEvent -FilterHashtable @{{LogName='Security';Id=4625}} "
        f"-MaxEvents {max_events} -ErrorAction SilentlyContinue | "
        "Select-Object TimeCreated, Id | ConvertTo-Json"
    )
    proc = subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, text=True)
    if proc.returncode != 0 or not proc.stdout.strip():
        return []
    try:
        data = json.loads(proc.stdout)
        return data if isinstance(data, list) else [data]
    except Exception:
        return []

def main():
    conns = active_connections()
    failed = recent_failed_logons()
    out = {
        "established_connections_sample": conns,
        "failed_logons_count_sample": len(failed),
    }
    with open("sec_report.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"ESTABLISHED sample: {len(conns)} | Failed logons sample: {len(failed)}")
    print("Saved sec_report.json")

if __name__ == "__main__":
    main()
