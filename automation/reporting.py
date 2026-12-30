from datetime import datetime, timezone
import json
from pathlib import Path

# Resolve the report directory independently of the working directory 
REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"

def summarize_results(results):
    summary = {
        "total": len(results),
        "PASS": 0,
        "FAIL": 0, 
        "UNKNOWN": 0  
    }

# Counts each compliance outcome for the device summary
    for result in results:
        status = result["status"]
        summary[status] += 1

    return summary

def get_compliance_status(summary):
    # Any confirmed policy violation makes the device noncompliant
    if summary["FAIL"] > 0:
        return "NONCOMPLIANT"
    
    # Insufficient evidence prevents us from confirming compliance 
    if summary["UNKNOWN"] > 0 or summary["total"] == 0:
        return "UNKNOWN"
    
    return "COMPLIANT"
    
def build_device_report(device, results):
    summary = summarize_results(results)

    return {
        "hostname": device["hostname"],
        "role": device["role"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "overall_status": get_compliance_status(summary),
        "summary": summary,
        "results": results
    }

def save_report(report):
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # Generate timestamped filenames 
    timestamp = datetime.fromisoformat(report["timestamp"])
    timestamp = timestamp.strftime("%Y%m%dT%H%M%S%fZ")

    filename = f"{report["hostname"]}_{timestamp}.json"
    report_path = REPORTS_DIR / filename

    # Prevents an existing report from being accidentally overwritten
    with report_path.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return report_path