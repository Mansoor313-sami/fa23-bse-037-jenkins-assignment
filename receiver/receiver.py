"""Local report receiver. Run on the host computer, outside Docker."""
import json
import re
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
app.json.sort_keys = False
FOLDER = Path(__file__).resolve().parent / "received-reports"
LATEST = FOLDER / "test-report.json"


@app.post("/report")
def receive_report():
    report = request.get_json(silent=True)
    tests = report.get("tests") if isinstance(report, dict) else None
    if not isinstance(tests, list) or not all(key in report for key in ("total", "passed", "failed", "overall_status")):
        return jsonify(error="Not a valid test report"), 400

    report["received_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    text = json.dumps(report, indent=2) + "\n"
    name = re.sub(r"[^\w-]", "_", f"build-{report.get('build_number')}-{report['overall_status']}") + ".json"
    FOLDER.mkdir(exist_ok=True)
    (FOLDER / name).write_text(text, encoding="utf-8")
    LATEST.write_text(text, encoding="utf-8")
    print(f"RECEIVED build #{report.get('build_number')} | {str(report['overall_status']).upper()} | "
          f"passed {report['passed']} | failed {report['failed']} | saved {name}", flush=True)
    return jsonify(status="received", file=name)


@app.get("/report")
def latest_report():
    if not LATEST.exists():
        return jsonify(error="No report received yet"), 404
    return jsonify(json.loads(LATEST.read_text(encoding="utf-8")))


@app.get("/")
def health():
    return jsonify(status="ready", reports=sorted(file.name for file in FOLDER.glob("build-*.json")))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
