#!/usr/bin/env python3
"""Read-only watchdog for the official Trại Cai Nghiện Flow 03.

This script is intentionally limited to the official workflow ID and the
project publisher bridge. It never changes n8n, credentials, or schedules.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request


FLOW_ID = "Lj3wvfAe0CEqnWbQ"
EXPECTED_SCHEDULE = "0 10,21 * * *"


def fail(message: str) -> int:
    print(f"FLOW03_WATCHDOG_FAIL: {message}")
    return 1


def export_flow() -> dict:
    containers = subprocess.run(
        ["docker", "ps", "--filter", "name=n8n", "--format", "{{.Names}}"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    if len(containers) != 1:
        raise RuntimeError(f"expected exactly one n8n container, found {len(containers)}")
    raw = subprocess.run(
        ["docker", "exec", containers[0], "n8n", "export:workflow", f"--id={FLOW_ID}"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    start = min(index for index in (raw.find("["), raw.find("{")) if index >= 0)
    payload = json.loads(raw[start:])
    if isinstance(payload, list):
        matches = [item for item in payload if isinstance(item, dict) and item.get("id") == FLOW_ID]
        if len(matches) != 1:
            raise RuntimeError("official workflow was not uniquely exported")
        return matches[0]
    if isinstance(payload, dict):
        return payload
    raise RuntimeError("n8n export returned an unsupported JSON shape")


def main() -> int:
    try:
        flow = export_flow()
    except (OSError, subprocess.CalledProcessError, RuntimeError, json.JSONDecodeError) as error:
        return fail(f"n8n export unavailable ({type(error).__name__})")

    if flow.get("id") != FLOW_ID:
        return fail("official workflow ID mismatch")
    if flow.get("active") is not True:
        return fail("official workflow is not active")

    serialized = json.dumps(flow, ensure_ascii=False)
    if re.search(r"https://api\.telegram\.org/bot\d{6,}:[A-Za-z0-9_-]{20,}", serialized):
        return fail("Telegram credential appears in workflow JSON")
    if "/flow03-report" not in serialized or "/publish" not in serialized:
        return fail("publisher bridge endpoints are missing")
    if EXPECTED_SCHEDULE not in serialized:
        return fail("expected 10:00/21:00 schedule is missing")

    try:
        with urllib.request.urlopen("http://127.0.0.1:5005/health", timeout=5) as response:
            if response.status != 200:
                return fail(f"publisher bridge returned HTTP {response.status}")
    except OSError as error:
        return fail(f"publisher bridge health check failed ({type(error).__name__})")

    print(f"FLOW03_WATCHDOG_OK: active, scoped, bridge healthy ({FLOW_ID})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
