"""Build reports/test-report.json from the actual results written by the tests."""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RESULTS = Path("reports/test-results.json")
REPORT = Path("reports/test-report.json")


def git(*args):
    try:
        return subprocess.check_output(["git", *args], text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


if not RESULTS.exists():
    sys.exit("No test results found. Run the tests before generating the report.")

tests = json.loads(RESULTS.read_text(encoding="utf-8"))
failed = sum(test["result"] == "failed" for test in tests)
env = os.environ.get

report = {
    "student": "Mansoor Ahmad",
    "registration": "FA23-BSE-037",
    "job_name": env("JOB_NAME", "local"),
    "build_number": env("BUILD_NUMBER", "local"),
    "build_url": env("BUILD_URL"),
    "agent_name": env("NODE_NAME", "local"),
    "repository": env("GIT_URL") or git("config", "--get", "remote.origin.url"),
    "branch": env("GIT_BRANCH") or git("branch", "--show-current"),
    "commit_sha": env("GIT_COMMIT") or git("rev-parse", "HEAD"),
    "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "overall_status": "failed" if failed else "passed",
    "total": len(tests),
    "passed": len(tests) - failed,
    "failed": failed,
    "tests": tests,
}

REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(f"{REPORT}: {report['overall_status'].upper()} "
      f"({report['passed']} passed, {failed} failed, {len(tests)} total)")
