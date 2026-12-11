"""List today's post IDs on the project's Facebook Page without exposing tokens."""

import json
from datetime import datetime
from pathlib import Path
from urllib import parse, request

ROOT = Path(__file__).resolve().parents[1]
PAGE_ID = "1232949796570940"


def main():
    token = ""
    for line in (ROOT / ".env.local").read_text(encoding="utf-8").splitlines():
        if line.startswith("FB_PAGE_ACCESS_TOKEN="):
            token = line.split("=", 1)[1].strip().strip("\"'")
            break
    if not token:
        raise RuntimeError("Project Page token missing")
    query = parse.urlencode({"fields": "id,created_time,message,permalink_url", "limit": 30,
                             "access_token": token})
    with request.urlopen(f"https://graph.facebook.com/v20.0/{PAGE_ID}/feed?{query}", timeout=20) as response:
        posts = json.load(response).get("data", [])
    print(json.dumps({"feed_count": len(posts)}))
    print(json.dumps({"latest_timestamp": posts[0].get("created_time") if posts else None}))
    today = datetime.now().date().isoformat()
    for post in posts:
        when = post.get("created_time", "")
        if when.startswith(today):
            print(json.dumps({"id": post.get("id"), "created_time": when,
                              "message_start": (post.get("message") or "")[:100],
                              "permalink": post.get("permalink_url")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
