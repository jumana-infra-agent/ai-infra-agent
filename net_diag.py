import platform, socket, psutil, requests
print(f"Host: {socket.gethostname()} | OS: {platform.system()} {platform.release()}")
print(f"CPU: {psutil.cpu_percent(interval=1)}% | RAM: {psutil.virtual_memory().percent}%")
for u in ["https://1.1.1.1", "https://www.google.com"]:
    try:
        r = requests.get(u, timeout=5)
        print(f"{u} -> HTTP {r.status_code} ({r.elapsed.total_seconds():.2f}s)")
    except Exception as e:
        print(f"{u} -> FAILED ({e})")
