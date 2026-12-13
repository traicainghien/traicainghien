"""Prepare seven website thumbnails plus seven reserves ahead of each week."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import urllib.request
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image

try:
    from social_image_asset import send_admin_message
except ImportError:
    from scripts.social_image_asset import send_admin_message


ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "public" / "images" / "articles"
SCRIPTS = ROOT / "scripts"
MANIFEST = SCRIPTS / "weekly_web_image_stock.json"
MAX_BYTES = 115 * 1024

SCENE_KEYWORDS = {
    "brainfog": ("suong-mu", "xao-nhang", "nao-bo", "dopamine", "dien-thoai"),
    "kaizen": ("kaizen", "1-phan-tram", "thoi-quen", "tich-luy"),
    "recovery": ("kiet-suc", "can-kiet", "nang-luong", "chua-lanh"),
    "deep-work": ("deep-work", "lam-viec-sau", "tap-trung", "don-nhiem"),
    "new-growth": ("bat-dau", "thay-doi", "tai-thiet", "lam-lai"),
    "one-path": ("muc-tieu", "hanh-trinh", "dinh-huong", "lo-trinh"),
    "mindful-rest": ("nghi-ngoi", "binh-yen", "giac-ngu", "ngu-ngon"),
    "threshold": ("bat-dau", "khoi-dau", "buoc-dau", "thay-doi"),
    "hourglass": ("thoi-gian", "thoi-luong", "cham-tre", "lang-phi"),
    "still-water": ("binh-tinh", "tinh-lang", "tam-tri", "hien-dien"),
    "single-seed": ("thoi-quen", "kaizen", "tung-buoc", "khoi-dau"),
    "quiet-lantern": ("nang-luong", "phuc-hoi", "nghi-ngoi", "kiet-suc"),
    "compass": ("dinh-huong", "muc-tieu", "lua-chon", "hanh-trinh"),
    "paper-boat": ("buong-bo", "xao-nhang", "chu-y", "binh-yen"),
}


def rank_local_covers(paths, target_slug: str | None, topic: str):
    """Prefer a relevant pre-approved concept while retaining uniqueness gates."""
    slug = (target_slug or "").lower()
    preferred = ("deep-work", "brainfog") if topic == "focus" else ("kaizen", "new-growth")

    def key(path):
        name = Path(path).name
        label = next((label for label in SCENE_KEYWORDS if f"-{label}-cinematic" in name), "")
        match = max((len(word) for word in SCENE_KEYWORDS.get(label, ()) if word in slug), default=0)
        fallback = preferred.index(label) if label in preferred else len(preferred)
        return (-match, fallback, name)

    return sorted(paths, key=key)


def _read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _thumbnail_names():
    content = (ROOT / "src" / "data" / "articles.ts").read_text(encoding="utf-8")
    return set(re.findall(r"[\"']thumbnail[\"']\s*:\s*[\"']([^\"']+)", content))


def _fingerprint(image):
    return np.asarray(image.convert("RGB").resize((64, 64)), dtype=np.float32)


def _distinct(image, references, threshold=18.0):
    candidate = _fingerprint(image)
    return all(float(np.mean(np.abs(candidate - ref))) >= threshold for ref in references)


def _render_webp(raw):
    with Image.open(io.BytesIO(raw)) as source:
        source = source.convert("RGB")
        width, height = source.size
        if width < 1200 or height < 675:
            raise ValueError("source resolution below 1200x675")
        ratio = 16 / 9
        if width / height > ratio:
            crop_width = round(height * ratio)
            source = source.crop(((width - crop_width) // 2, 0, (width + crop_width) // 2, height))
        else:
            crop_height = round(width / ratio)
            source = source.crop((0, (height - crop_height) // 2, width, (height + crop_height) // 2))
        image = source.resize((1200, 675), Image.Resampling.LANCZOS)
    for quality in range(85, 19, -5):
        output = io.BytesIO()
        image.save(output, format="WEBP", quality=quality, method=6)
        if output.tell() <= MAX_BYTES:
            return image, output.getvalue()
    raise ValueError("cannot compress to 1200x675 under 115KB")


def _save_manifest(records, rejected):
    temp = MANIFEST.with_suffix(".json.tmp")
    temp.write_text(json.dumps({"records": records, "rejected": rejected}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, MANIFEST)


def prepare_week(start_date: date, target_count: int = 14, announce: bool = True) -> dict:
    """Fill only the shortfall from pre-curated sources and report it once per week."""
    IMAGES.mkdir(parents=True, exist_ok=True)
    referenced = _thumbnail_names()
    used_registry = _read_json(SCRIPTS / "used_curated_images.json", {"records": []})
    social_urls = set()
    for name in ("instagram_history.json", "threads_history.json"):
        history = _read_json(SCRIPTS / name, {"posts": []})
        social_urls.update((p.get("image_url") or "").split("?")[0] for p in history.get("posts", []))
    manifest = _read_json(MANIFEST, {"records": []})
    records = manifest.get("records", [])
    rejected = manifest.get("rejected", {})
    blocked_ids = {p.get("unsplash_id") for p in used_registry.get("records", [])}
    blocked_ids.update(p.get("source_id") for p in records)

    references = []
    known_hashes = set()
    ready = []
    # Compare against every published thumbnail, including older filenames and
    # images larger than today's size ceiling. The live generator does this too.
    for thumbnail in referenced:
        published_path = ROOT / "public" / thumbnail.lstrip("/")
        try:
            with Image.open(published_path) as image:
                references.append(_fingerprint(image))
            known_hashes.add(hashlib.md5(published_path.read_bytes()).hexdigest())
        except (OSError, ValueError):
            continue
    for path in sorted(IMAGES.glob("*-cinematic.webp")):
        if "/images/articles/" + path.name in referenced:
            continue
        try:
            if path.stat().st_size > MAX_BYTES:
                continue
            with Image.open(path) as im:
                if im.size != (1200, 675):
                    continue
                if not _distinct(im, references):
                    continue
                fp = _fingerprint(im)
            data = path.read_bytes()
            digest = hashlib.md5(data).hexdigest()
            if digest in known_hashes:
                continue
            references.append(fp)
            known_hashes.add(digest)
            ready.append(path.name)
        except (OSError, ValueError):
            continue

    pool = _read_json(SCRIPTS / "curated_cinematic_pool.json", {"verified_pool": []})
    candidates = pool.get("verified_pool", [])
    added = 0
    errors = []
    for item in candidates:
        if len(ready) >= target_count:
            break
        source_id = item.get("unsplash_id") if isinstance(item, dict) else None
        url = item.get("url") if isinstance(item, dict) else None
        if not source_id or not url or source_id in blocked_ids or source_id in rejected or url.split("?")[0] in social_urls:
            continue
        filename = f"weekly-{start_date:%Y%m%d}-{source_id}-cinematic.webp"
        path = IMAGES / filename
        if path.exists():
            continue
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "traicainghien-publisher/1.0"})
            with urllib.request.urlopen(request, timeout=20) as response:
                raw = response.read(12 * 1024 * 1024 + 1)
            if len(raw) > 12 * 1024 * 1024:
                raise ValueError("source image too large")
            image, data = _render_webp(raw)
            digest = hashlib.md5(data).hexdigest()
            if digest in known_hashes or not _distinct(image, references):
                raise ValueError("duplicate or visually similar image")
            path.write_bytes(data)
            records.append({"source_id": source_id, "source_url": url, "file": filename, "hash": digest})
            _save_manifest(records, rejected)
            references.append(_fingerprint(image))
            known_hashes.add(digest)
            blocked_ids.add(source_id)
            ready.append(filename)
            added += 1
        except (OSError, ValueError) as error:
            errors.append(f"{source_id}: {error}")
            rejected[source_id] = str(error)
            _save_manifest(records, rejected)

    remaining_sources = sum(
        bool(isinstance(item, dict) and item.get("unsplash_id") not in blocked_ids
             and item.get("unsplash_id") not in rejected
             and item.get("url", "").split("?")[0] not in social_urls)
        for item in candidates
    )
    shortfall = max(0, target_count - len(ready))
    result = {"ready": len(ready), "target": target_count, "added": added,
              "shortfall": shortfall, "remaining_sources": remaining_sources, "errors": errors}
    status = "✅" if len(ready) >= target_count else "⚠️"
    message = (f"{status} Kho ảnh web tuần {start_date}: {len(ready)}/{target_count} ảnh thành phẩm sẵn dùng "
               f"1200×675 WebP <115KB; nạp mới {added}. "
               f"Pool URL cũ còn {remaining_sources} ứng viên (không tính là ảnh sẵn dùng).")
    if shortfall:
        message += f" Cần tạo và kiểm duyệt thêm {shortfall} ảnh mới trước lịch đăng."
    print(message)
    for error in errors:
        print("Bỏ qua:", error)
    if announce:
        send_admin_message(message)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default=date.today().isoformat())
    args = parser.parse_args()
    report = prepare_week(date.fromisoformat(args.start))
    if report["ready"] < report["target"]:
        raise SystemExit(1)
