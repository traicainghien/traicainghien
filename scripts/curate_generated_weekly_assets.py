"""Turn manually reviewed imagegen outputs into checked weekly web covers."""

from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path

import numpy as np
from PIL import Image

try:
    from weekly_web_image_stock import ROOT, IMAGES, _distinct, _fingerprint, _render_webp, _thumbnail_names
except ImportError:
    from scripts.weekly_web_image_stock import ROOT, IMAGES, _distinct, _fingerprint, _render_webp, _thumbnail_names


def curate(start: str, labeled_sources: dict[str, Path]) -> list[dict]:
    published = _thumbnail_names()
    references = []
    used_hashes = set()
    for thumbnail in published:
        path = ROOT / "public" / thumbnail.lstrip("/")
        try:
            with Image.open(path) as image:
                references.append(_fingerprint(image))
            used_hashes.add(hashlib.md5(path.read_bytes()).hexdigest())
        except (OSError, ValueError):
            continue
    IMAGES.mkdir(parents=True, exist_ok=True)
    # Reserve every approved local cover too, including images waiting for a
    # future article. Published-only comparisons could accept a duplicate of
    # last week's unused stock.
    for path in IMAGES.glob("*-cinematic.webp"):
        if "/images/articles/" + path.name in published:
            continue
        try:
            with Image.open(path) as image:
                references.append(_fingerprint(image))
            used_hashes.add(hashlib.md5(path.read_bytes()).hexdigest())
        except (OSError, ValueError):
            continue
    results = []
    for label, source in labeled_sources.items():
        if not re.fullmatch(r"[a-z0-9-]{3,40}", label):
            raise ValueError(f"Invalid label: {label}")
        try:
            image, data = _render_webp(source.read_bytes())
        except (OSError, ValueError) as error:
            results.append({"label": label, "accepted": False, "reason": str(error)})
            continue
        digest = hashlib.md5(data).hexdigest()
        scores = [float(np.mean(np.abs(_fingerprint(image) - ref))) for ref in references]
        min_diff = min(scores, default=255.0)
        if digest in used_hashes or not _distinct(image, references):
            results.append({"label": label, "accepted": False, "min_visual_diff": round(min_diff, 1)})
            continue
        filename = f"weekly-{start}-{label}-cinematic.webp"
        destination = IMAGES / filename
        if destination.exists() and destination.read_bytes() != data:
            raise FileExistsError(destination)
        if not destination.exists():
            destination.write_bytes(data)
        references.append(_fingerprint(image))
        used_hashes.add(digest)
        results.append({"label": label, "accepted": True, "file": str(destination),
                        "bytes": len(data), "hash": digest, "min_visual_diff": round(min_diff, 1)})
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True, help="YYYYMMDD")
    parser.add_argument("source", nargs="+", help="label=absolute-path-to-image")
    args = parser.parse_args()
    sources = dict(item.split("=", 1) for item in args.source)
    report = curate(args.start, {name: Path(path) for name, path in sources.items()})
    for item in report:
        print(item)
    if not all(item["accepted"] for item in report):
        raise SystemExit(1)
