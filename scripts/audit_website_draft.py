"""Check a Flow03 draft against content, link and thumbnail gates without publishing."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("draft")
    args = parser.parse_args()
    draft_path = Path(args.draft).resolve()
    if ROOT not in draft_path.parents:
        raise RuntimeError("Draft must be inside project")
    draft = json.loads(draft_path.read_text(encoding="utf-8"))
    article = draft["article"]
    body = article["content"]
    articles = (ROOT / "src" / "data" / "articles.ts").read_text(encoding="utf-8")
    image = ROOT / "public" / article["thumbnail"].lstrip("/")
    image_hash = hashlib.md5(image.read_bytes()).hexdigest()
    existing_thumbs = re.findall(r'"thumbnail":\s*"([^"]+)"', articles)
    existing_hashes = set()
    for thumb in existing_thumbs:
        path = ROOT / "public" / thumb.lstrip("/")
        if path.is_file():
            existing_hashes.add(hashlib.md5(path.read_bytes()).hexdigest())
    with Image.open(image) as picture:
        dimensions = list(picture.size)
        format_name = picture.format
    links = re.findall(r"\]\(/bai-viet/([a-z0-9-]+)\)", body)
    checks = {
        "word_count": len(body.split()),
        "title_chars": len(article["title"]),
        "excerpt_chars": len(article["excerpt"]),
        "internal_links": links,
        "internal_links_exist": all(f'"slug": "{slug}"' in articles for slug in links),
        "quiz_link": "](/trac-nghiem)" in body,
        "image_dimensions": dimensions,
        "image_format": format_name,
        "image_bytes": image.stat().st_size,
        "image_unique_hash": image_hash not in existing_hashes,
        "slug_unique": f'"slug": "{article["slug"]}"' not in articles,
        "facebook_caption_has_link": "https://" in draft.get("facebook_post", ""),
    }
    print(json.dumps(checks, ensure_ascii=False))
    valid = (checks["word_count"] >= 2500 and 50 <= checks["title_chars"] <= 62
             and 140 <= checks["excerpt_chars"] <= 160 and len(links) >= 2
             and checks["internal_links_exist"] and checks["quiz_link"]
             and dimensions == [1200, 675] and format_name == "WEBP"
             and checks["image_bytes"] < 120000 and checks["image_unique_hash"]
             and checks["slug_unique"] and not checks["facebook_caption_has_link"])
    if not valid:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
