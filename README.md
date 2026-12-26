# AI IT Infrastructure Agent

Python 3.13 diagnostics and security monitoring agent built for Windows 11.

## Modules
- net_diag.py: Baseline CPU/RAM and HTTP connectivity checks.
- agent.py: System metrics, top memory processes, HTTP/TCP checks, threshold alerts, and report.json export.
- analyzer.py: Rule-based instant summary with optional Gemini API analysis.
- sec_check.py: Active established connections sample and Windows failed-logon check (sec_report.json).

## Setup
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

## Usage
python agent.py
python analyzer.py
python sec_check.py
