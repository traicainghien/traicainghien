"""Prepare a readable draft and exact publishing payload for review."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output_json")
    parser.add_argument("output_md")
    args = parser.parse_args()
    draft = json.loads(Path(args.input).read_text(encoding="utf-8"))
    article = draft["article"]
    if len(article["excerpt"]) < 140:
        article["excerpt"] += " nhé."
    caption = draft["facebook_post"].split("👉 Đọc bài viết đầy đủ tại đây:", 1)[0].rstrip()
    draft["facebook_post"] = (caption + "\n\n👉 Đường dẫn đọc bài đầy đủ ở bình luận đầu tiên."
                              + "\n\n======\n🌿 TRẠI CAI NGHIỆN — Trở về phiên bản tốt nhất của bạn")
    Path(args.output_json).write_text(json.dumps(draft, ensure_ascii=False, indent=2), encoding="utf-8")
    readable = (f"# {article['title']}\n\n"
                f"- Tóm tắt: {article['excerpt']}\n"
                f"- Slug: `{article['slug']}`\n"
                f"- Nguồn: {draft['source_url']}\n"
                f"- Ảnh: `{article['thumbnail']}`\n"
                f"- Số từ: {len(article['content'].split())}\n\n"
                f"{article['content']}\n\n"
                f"## Caption Facebook dự kiến\n\n{draft['facebook_post']}\n\n"
                f"## Caption Telegram dự kiến\n\n{draft['telegram_caption']}\n")
    Path(args.output_md).write_text(readable, encoding="utf-8")


if __name__ == "__main__":
    main()
