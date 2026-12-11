"""Send reports/test-report.json to the Flask receiver on the host computer."""
import os
import sys
import time
from pathlib import Path

import requests

URL = os.environ.get("REPORT_RECEIVER_URL", "http://host.docker.internal:5001/report")
body = Path("reports/test-report.json").read_bytes()

for attempt in range(1, 4):
    try:
        response = requests.post(URL, data=body, headers={"Content-Type": "application/json"}, timeout=15)
        response.raise_for_status()
        print(f"Report sent to {URL}: {response.json()}")
        break
    except requests.RequestException as error:
        print(f"Attempt {attempt} failed: {error}", file=sys.stderr)
        if attempt == 3:
            sys.exit("Could not deliver the report. Is the receiver running on port 5001?")
        time.sleep(3)
