import json
import os
from pathlib import Path
from dotenv import load_dotenv
import requests

load_dotenv()

def rule_based_summary(report: dict) -> str:
    metrics = report.get("metrics", {})
    cpu = metrics.get("cpu_percent", 0)
    ram = metrics.get("ram_percent", 0)
    disk = metrics.get("disk_c_percent", 0)
    top_procs = report.get("top_memory_processes", [])
    alerts = report.get("alerts", [])

    lines = [
        f"الجهاز: {report.get('host')} ({report.get('os')})",
        f"المؤشرات: CPU {cpu}% | RAM {ram}% | القرص C {disk}%",
    ]
    if alerts:
        lines.append("تنبيهات: " + "، ".join(alerts))
    else:
        lines.append("تنبيهات: لا توجد تجاوزات حرجة.")

    if top_procs:
        top_str = "، ".join(f"{p['name']} ({p['ram_percent']}%)" for p in top_procs[:3])
        lines.append(f"أعلى مستهلكي الرام: {top_str}")

    if ram >= 85:
        lines.append("التوصية: إغلاق تبويبات Chrome غير الضرورية أو تفعيل Memory Saver قبل تشغيل مهام ثقيلة.")
    return "\n".join(lines)

def gemini_summary(report: dict) -> str | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    prompt = (
        "أنت مهندس بنية تحتية. حلل تقرير التشخيص التالي باللغة العربية في 4 نقاط مختصرة "
        "مع أولوية الإجراء:\n" + json.dumps(report, ensure_ascii=False, indent=2)
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    r = requests.post(url, json=payload, timeout=20)
    r.raise_for_status()
    data = r.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]

def main():
    report_path = Path("report.json")
    if not report_path.exists():
        print("ملف report.json غير موجود؛ شغّلي python agent.py أولاً.")
        return

    report = json.loads(report_path.read_text(encoding="utf-8"))
    print("=== الملخص الفوري ===")
    print(rule_based_summary(report))

    try:
        ai_text = gemini_summary(report)
        if ai_text:
            print("\n=== تحليل Gemini ===")
            print(ai_text)
    except Exception as e:
        print(f"\nتعذر الاتصال بـ Gemini: {e}")

if __name__ == "__main__":
    main()
