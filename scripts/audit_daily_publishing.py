"""Verify project social posts at their final platform state, not just Buffer queueing."""

import argparse
import json
import re
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from urllib import request


ROOT = Path(__file__).resolve().parents[1]
VN = timezone(timedelta(hours=7))
POST_QUERY = "query($id: PostId!) { post(input: {id: $id}) { id status externalLink } }"
SLOTS = {"threads": ("07:30", "12:00", "16:30", "21:45"), "instagram": ("20:30",)}
VIDEO_SLOTS = ("11:45", "19:30")


def env_keys():
    values = {}
    for line in (ROOT / ".env.local").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            name, value = line.split("=", 1)
            if name in ("BUFFER_API_KEY", "BUFFER_YOUTUBE_API_KEY"):
                values[name] = value.strip().strip("\"'")
    return values


def buffer_post(token, post_id):
    if not token:
        return {"status": "unknown", "reason": "Buffer key missing"}
    body = json.dumps({"query": POST_QUERY, "variables": {"id": post_id}}).encode()
    req = request.Request("https://api.buffer.com", data=body, headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    try:
        with request.urlopen(req, timeout=15) as response:
            payload = json.load(response)
        if payload.get("errors"):
            return {"status": "unknown", "reason": "Buffer query error"}
        post = (payload.get("data") or {}).get("post") or {}
        return {"status": post.get("status") or "unknown", "url": post.get("externalLink")}
    except Exception as exc:
        return {"status": "unknown", "reason": type(exc).__name__}


def due_today(post, target):
    try:
        due = datetime.fromisoformat(post["due_at"].replace("Z", "+00:00"))
        return due.astimezone(VN).date() == target
    except (KeyError, ValueError):
        return False


def audit(target, now=None):
    now = now or datetime.now(VN)
    keys = env_keys()
    items = []
    for channel, slots in SLOTS.items():
        path = ROOT / "scripts" / f"{channel}_history.json"
        history = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        posts = [post for post in history.get("posts", []) if due_today(post, target)]
        for slot in slots:
            expected = datetime.combine(target, time.fromisoformat(slot), VN)
            candidates = [post for post in posts if post.get("slot", "").startswith(slot)]
            post = candidates[-1] if candidates else None
            item = {"channel": channel, "slot": slot, "due": expected.isoformat()}
            if not post:
                item["status"] = "missing" if now >= expected + timedelta(minutes=15) else "pending"
            elif not post.get("post_id") or post["post_id"].startswith("prev_"):
                item["status"] = "unknown"
                item["reason"] = "post id unavailable"
            else:
                state = buffer_post(keys.get("BUFFER_API_KEY"), post["post_id"])
                item.update(state)
                if state["status"] == "scheduled" and now >= expected + timedelta(minutes=30):
                    item["status"] = "late"
            items.append(item)

    video_path = ROOT / "scripts" / "short_video_history.json"
    video_history = json.loads(video_path.read_text(encoding="utf-8")) if video_path.exists() else {}
    runs = [run for run in video_history.get("runs", []) if run.get("time", "").startswith(target.isoformat())]
    for slot in VIDEO_SLOTS:
        expected = datetime.combine(target, time.fromisoformat(slot), VN)
        matching = [run for run in runs if datetime.fromisoformat(run["time"]).hour == expected.hour]
        run = matching[-1] if matching else None
        for channel in ("fb_reel", "ig_reel", "tiktok", "youtube_short"):
            item = {"channel": channel, "slot": slot, "due": expected.isoformat()}
            if not run:
                item["status"] = "missing" if now >= expected + timedelta(minutes=25) else "pending"
                items.append(item)
                continue
            key = {"fb_reel": "fb", "ig_reel": "ig", "tiktok": "tt", "youtube_short": "yt"}[channel]
            result = run.get("results", {}).get(key) or {}
            info = result.get("info", "")
            if info.startswith("SKIPPED_"):
                item["status"] = "skipped"
                item["reason"] = info
            elif not result.get("ok"):
                item["status"] = "failed"
                item["reason"] = info[:100]
            elif channel == "fb_reel":
                item["status"] = "accepted"
                item["reason"] = "Graph API accepted; public feed not verified"
            else:
                match = re.search(r"Buffer Post ID: ([a-zA-Z0-9]+)", info)
                token_name = "BUFFER_YOUTUBE_API_KEY" if channel == "youtube_short" else "BUFFER_API_KEY"
                state = buffer_post(keys.get(token_name), match.group(1)) if match else {"status": "unknown"}
                item.update(state)
                if state["status"] == "sending" and now >= expected + timedelta(minutes=30):
                    item["status"] = "late"
            items.append(item)
    return {"date": target.isoformat(), "items": items,
            "counts": {status: sum(item["status"] == status for item in items)
                       for status in ("sent", "accepted", "pending", "missing", "late", "failed", "unknown", "skipped")}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", default=datetime.now(VN).date().isoformat())
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = audit(date.fromisoformat(args.date))
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        for item in result["items"]:
            print(f"{item['slot']} {item['channel']}: {item['status']} {item.get('url') or item.get('reason') or ''}")
        print("COUNTS", result["counts"])
    if any(result["counts"][status] for status in ("missing", "late", "failed", "unknown")):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
