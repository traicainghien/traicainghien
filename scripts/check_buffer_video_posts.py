"""Read Buffer's final state for video posts recorded by this project."""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from urllib import request

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "scripts" / "short_video_history.json"
QUERY = "query VideoPost($id: PostId!) { post(input: {id: $id}) { id status externalLink } }"


def read_key():
    for line in (ROOT / ".env.local").read_text(encoding="utf-8").splitlines():
        if line.startswith("BUFFER_API_KEY="):
            return line.split("=", 1)[1].strip().strip("\"'")
    raise RuntimeError("BUFFER_API_KEY missing")


def fetch_status(token, post_id):
    body = json.dumps({"query": QUERY, "variables": {"id": post_id}}).encode()
    req = request.Request("https://api.buffer.com", data=body, headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    with request.urlopen(req, timeout=20) as response:
        payload = json.load(response)
    if payload.get("errors"):
        first = payload["errors"][0]
        return {"query_error_code": (first.get("extensions") or {}).get("code")}
    post = (payload.get("data") or {}).get("post") or {}
    return {"status": post.get("status"), "external_link": post.get("externalLink")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", default=datetime.now().date().isoformat())
    args = parser.parse_args()
    runs = json.loads(HISTORY.read_text(encoding="utf-8")).get("runs", [])
    token = read_key()
    for run in runs:
        if not run.get("time", "").startswith(args.date):
            continue
        for channel in ("ig", "tt"):
            info = (run.get("results", {}).get(channel) or {}).get("info", "")
            match = re.search(r"Buffer Post ID: ([a-zA-Z0-9]+)", info)
            if not match:
                continue
            print(json.dumps({"slot": run.get("time"), "channel": channel,
                              "post_id": match.group(1), **fetch_status(token, match.group(1))}))


if __name__ == "__main__":
    main()
