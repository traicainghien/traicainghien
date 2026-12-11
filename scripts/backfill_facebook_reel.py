"""Retry one Facebook Reel from a failed project run without reposting Buffer channels."""

import argparse
import json
import os
from pathlib import Path

from short_video_autopilot import load_env, publish_facebook_reel

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "scripts" / "short_video_history.json"
VIDEOS = ROOT / "public" / "videos" / "shorts"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    parser.add_argument("--slot", choices=("noon", "evening"), required=True)
    args = parser.parse_args()

    history = json.loads(HISTORY.read_text(encoding="utf-8"))
    matches = [run for run in history.get("runs", []) if run.get("time", "").startswith(args.date)]
    matches.sort(key=lambda run: run.get("time", ""))
    index = 0 if args.slot == "noon" else 1
    if len(matches) <= index:
        raise RuntimeError("Selected project run missing")
    run = matches[index]
    if (run.get("results", {}).get("fb") or {}).get("ok"):
        print("SKIP_FB_ALREADY_RECORDED_SUCCESS")
        return
    video = VIDEOS / Path(run.get("file", "")).name
    if not video.is_file():
        raise RuntimeError("Original video missing; no backfill attempted")

    title = run.get("title") or "Giành lại sự tập trung"
    caption = f"{title}\n\nMột bước nhỏ hôm nay để làm chủ sự tập trung. 🌿\n\n#traicainghien #sutaptrung #deepwork"
    comment = "Tìm thêm bài thực hành tại https://traicainghien.com"
    ok, info = publish_facebook_reel(load_env(), str(video), caption, comment)
    if not ok:
        print(json.dumps({"slot": args.slot, "ok": False, "error_type": info[:180]}, ensure_ascii=False))
        raise SystemExit(1)
    run["results"]["fb"] = {"ok": True, "info": info}
    temporary = HISTORY.with_name(HISTORY.name + ".backfill-tmp")
    temporary.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temporary, HISTORY)
    print(json.dumps({"slot": args.slot, "ok": True, "info": info}, ensure_ascii=False))


if __name__ == "__main__":
    main()
