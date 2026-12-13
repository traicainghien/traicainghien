"""Refresh only Trại Cai Nghiện's Page token from its existing user grant."""

import json
import os
import tempfile
from pathlib import Path
from urllib import error, parse, request

ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT / ".env.local"
PAGE_ID = "1232949796570940"
KEYS = {"FB_PAGE_ACCESS_TOKEN", "FB_PAGE_TOKEN"}


def main():
    original = ENV_FILE.read_text(encoding="utf-8")
    lines = original.splitlines(keepends=True)
    values = {}
    for line in lines:
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            values[key] = value.strip().strip("\"'")

    user_token = values.get("FB_USER_TOKEN", "")
    if not user_token or not KEYS.issubset(values):
        raise RuntimeError("Required Meta keys missing from project env")

    query = parse.urlencode({"fields": "id,access_token,tasks", "access_token": user_token})
    with request.urlopen(f"https://graph.facebook.com/v20.0/me/accounts?{query}", timeout=20) as response:
        accounts = json.load(response).get("data", [])
    match = next((page for page in accounts if page.get("id") == PAGE_ID), None)
    if not match or not match.get("access_token"):
        raise RuntimeError("Project Page absent from user account grant")
    new_token = match["access_token"]

    verify_query = parse.urlencode({"fields": "id,can_post", "access_token": new_token})
    with request.urlopen(f"https://graph.facebook.com/v20.0/{PAGE_ID}?{verify_query}", timeout=20) as response:
        page = json.load(response)
    if page.get("id") != PAGE_ID or page.get("can_post") is not True:
        raise RuntimeError("New Page token cannot publish to project Page")

    replaced = {key: 0 for key in KEYS}
    updated = []
    for line in lines:
        key = line.split("=", 1)[0] if "=" in line else ""
        if key in KEYS:
            newline = "\r\n" if line.endswith("\r\n") else "\n"
            updated.append(f"{key}={new_token}{newline}")
            replaced[key] += 1
        else:
            updated.append(line)
    if any(count != 1 for count in replaced.values()):
        raise RuntimeError("Page token keys were not updated exactly once")

    fd, temporary = tempfile.mkstemp(prefix=".env.local.", dir=ROOT)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as output:
            output.writelines(updated)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, ENV_FILE)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    print("TCN_PAGE_TOKEN_REFRESHED_AND_VERIFIED")


def get_valid_page_token():
    """Validate the configured Page token and rotate it only on Meta expiry."""
    def configured_token():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if line.startswith("FB_PAGE_ACCESS_TOKEN="):
                return line.split("=", 1)[1].strip().strip("\"'")
        return ""

    token = configured_token()
    if not token:
        main()
        return configured_token()
    query = parse.urlencode({"fields": "id,can_post", "access_token": token})
    try:
        with request.urlopen(f"https://graph.facebook.com/v20.0/{PAGE_ID}?{query}", timeout=15) as response:
            page = json.load(response)
        if page.get("id") == PAGE_ID and page.get("can_post") is True:
            return token
        raise RuntimeError("Configured TCN Page token lacks publish permission")
    except error.HTTPError as exc:
        try:
            body = json.load(exc)
            graph_error = body.get("error") or {}
        except (ValueError, OSError):
            graph_error = {}
        if graph_error.get("code") != 190:
            raise RuntimeError(f"TCN Page token preflight failed (HTTP {exc.code}, code {graph_error.get('code')})") from None
    except OSError as exc:
        raise RuntimeError(f"TCN Page token preflight unavailable ({type(exc).__name__})") from None
    try:
        main()
    except error.HTTPError as exc:
        raise RuntimeError(f"TCN Page token refresh failed (HTTP {exc.code})") from None
    return configured_token()


if __name__ == "__main__":
    try:
        main()
    except error.HTTPError as exc:
        raise SystemExit(f"Meta Graph request failed with HTTP {exc.code}") from None
