# AI IT Infrastructure Agent

Python 3.13 diagnostics and security monitoring agent built for Windows 11.

## Modules
- `net_diag.py`: Baseline CPU/RAM and HTTP connectivity checks.
- `agent.py`: System metrics, top memory processes, HTTP/TCP checks, threshold alerts, and `report.json` export.
- `analyzer.py`: Rule-based instant summary with optional Gemini API analysis.
- `sec_check.py`: Active established connections sample and Windows failed-logon check (`sec_report.json`).
- `app.py` / `app_basic.py`: NOC dashboard entry points.

## Setup
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Usage
```powershell
python net_diag.py
python agent.py
python analyzer.py
python sec_check.py
```

## Notes
- Sample telemetry and exported reports (`report.json`, `sec_report.json`) are for testing/portfolio review; avoid committing secrets or `.env`.
## Dashboard Preview

![NOC Overview](1.jpeg)
![Systems & Processes](2.jpeg)
![Network Intelligence](3.jpeg)
![Security Audit](4.jpeg)
