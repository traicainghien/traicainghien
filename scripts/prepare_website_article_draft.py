"""Generate a reviewable Flow03 draft locally, without publishing or git push."""

import argparse
import json
from pathlib import Path

from generate_omnichannel_article import build_article_from_video
from youtube_content_miner import get_best_video_content

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", choices=("habit", "focus"), required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = Path(args.output).resolve()
    if ROOT not in output.parents:
        raise RuntimeError("Draft output must remain inside project directory")
    video = get_best_video_content(args.topic)
    if not video:
        raise RuntimeError("No unused source video available")
    artifacts = build_article_from_video(video, topic=video.get("topic", args.topic))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"video_id": video["id"], "source_url": video["url"],
                                  **artifacts}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DRAFT_READY slug={artifacts['article']['slug']} words={len(artifacts['article']['content'].split())}")


if __name__ == "__main__":
    main()
