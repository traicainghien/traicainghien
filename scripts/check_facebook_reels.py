"""Read final Meta state for today's recorded project Reels."""

import argparse
import json
import re
from pathlib import Path
from urllib import parse, request

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "scripts" / "short_video_history.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    args = parser.parse_args()
    token = next(line.split("=", 1)[1].strip().strip("\"'")
                 for line in (ROOT / ".env.local").read_text(encoding="utf-8").splitlines()
                 if line.startswith("FB_PAGE_ACCESS_TOKEN="))
    runs = json.loads(HISTORY.read_text(encoding="utf-8")).get("runs", [])
    for run in runs:
        if not run.get("time", "").startswith(args.date):
            continue
        info = (run.get("results", {}).get("fb") or {}).get("info", "")
        match = re.search(r"Video ID: (\d+)", info)
        if not match:
            continue
        video_id = match.group(1)
        query = parse.urlencode({"fields": "id,status,permalink_url", "access_token": token})
        try:
            with request.urlopen(f"https://graph.facebook.com/v20.0/{video_id}?{query}", timeout=20) as response:
                video = json.load(response)
            print(json.dumps({"run": run.get("time"), "id": video_id,
                              "status": video.get("status"), "permalink": video.get("permalink_url")}))
        except Exception as exc:
            print(json.dumps({"run": run.get("time"), "id": video_id, "error_type": type(exc).__name__}))


if __name__ == "__main__":
    main()
