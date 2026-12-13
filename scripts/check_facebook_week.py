"""Read-only cadence check for the Trại Cai Nghiện Facebook Page."""

import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parents[1]
VN = timezone(timedelta(hours=7))


def env_values():
    return dict(line.split("=", 1) for line in (ROOT / ".env.local").read_text(encoding="utf-8").splitlines()
                if "=" in line and not line.lstrip().startswith("#"))


def fetch_daily_counts():
    env = env_values()
    page = env["FB_PAGE_ID"].strip().strip("\"'")
    token = env["FB_PAGE_ACCESS_TOKEN"].strip().strip("\"'")
    now = datetime.now(VN)
    start = (now.date() - timedelta(days=6))
    since = datetime.combine(start, datetime.min.time(), VN)
    url = f"https://graph.facebook.com/v20.0/{page}/published_posts"
    params = {"fields": "id,created_time,permalink_url", "since": int(since.timestamp()),
              "limit": 100, "access_token": token}
    counts = Counter()
    while url:
        response = requests.get(url, params=params, timeout=20)
        response.raise_for_status()
        payload = response.json()
        if payload.get("error"):
            raise RuntimeError("Facebook published_posts query failed")
        for post in payload.get("data", []):
            created = datetime.fromisoformat(post["created_time"].replace("Z", "+00:00"))
            day = created.astimezone(VN).date()
            if start <= day <= now.date():
                counts[day.isoformat()] += 1
        url = (payload.get("paging") or {}).get("next")
        params = None
    return {str(start + timedelta(days=i)): counts[(start + timedelta(days=i)).isoformat()]
            for i in range(7)}


def main():
    print(json.dumps({"days": fetch_daily_counts()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
