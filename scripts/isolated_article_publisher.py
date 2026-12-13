"""Publish a website article from the latest remote main in a temporary worktree."""

import os
import json
import hashlib
import shutil
import subprocess
import tempfile
from pathlib import Path

from website_article_publisher import BASE_DIR, insert_article_to_website


def _git(*args, cwd, check=True):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=check, capture_output=True, text=True,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    )


def _thumbnail_paths(article):
    thumbnail = article.get("thumbnail", "")
    relative = thumbnail.lstrip("/")
    if not thumbnail.startswith("/images/articles/") or ".." in Path(relative).parts or Path(relative).is_absolute():
        raise ValueError("Thumbnail must be within /images/articles/")
    return relative, Path(BASE_DIR) / "public" / relative


def _record_published_image(article, image_path):
    """Keep the runtime image selector aware of covers published in the worktree."""
    db_path = Path(BASE_DIR) / "scripts" / "used_curated_images.json"
    data = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {"records": []}
    records = data["records"] if isinstance(data, dict) else data
    digest = hashlib.md5(image_path.read_bytes()).hexdigest()
    if any(record.get("hash") == digest for record in records):
        return
    records.append({
        "slug": article["slug"],
        "title": article["title"],
        "local_file": image_path.name,
        "hash": digest,
        "size_kb": round(image_path.stat().st_size / 1024, 1),
    })
    if isinstance(data, dict):
        data["total_curated"] = len(records)
    tmp_path = db_path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp_path, db_path)


def publish_article_to_website(article, commit_message):
    """Keep the running checkout dirty and untouched; only commit article assets."""
    import fcntl

    tmp_dir = Path(BASE_DIR) / "scripts" / ".tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    with (tmp_dir / "website_article_publish.lock").open("a+b") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        worktree = None
        attached = False
        try:
            relative_image, source_image = _thumbnail_paths(article)
            if not source_image.is_file():
                raise FileNotFoundError(f"Missing generated thumbnail: {source_image}")

            _git("fetch", "origin", "main", cwd=BASE_DIR)
            worktree = Path(tempfile.mkdtemp(prefix="article_publish_", dir=tmp_dir))
            _git("worktree", "add", "--detach", str(worktree), "FETCH_HEAD", cwd=BASE_DIR)
            attached = True

            destination = worktree / "public" / relative_image
            destination.parent.mkdir(parents=True, exist_ok=True)
            if not destination.exists():
                shutil.copy2(source_image, destination)

            if not insert_article_to_website(article, str(worktree)):
                return False

            files = [
                "src/data/articles.ts",
                "src/data/articleComments.ts",
                "src/data/article_registry.json",
                f"public/{relative_image}",
            ]
            _git("add", "--", *files, cwd=worktree)
            staged = _git("diff", "--cached", "--quiet", cwd=worktree, check=False)
            if staged.returncode == 0:
                print("ℹ️ Bài đã có trên remote main; không tạo commit trùng.")
                return True
            if staged.returncode != 1:
                raise RuntimeError("Unable to inspect staged article files")

            _git("commit", "-m", commit_message, cwd=worktree)
            _record_published_image(article, source_image)
            _git("push", "origin", "HEAD:main", cwd=worktree)
            print("🚀 Đã đẩy bài viết từ worktree sạch lên GitHub.")
            return True
        except Exception as exc:
            # Never print subprocess stderr: the remote may contain a credentialed URL.
            print(f"❌ Xuất bản bài viết thất bại: {type(exc).__name__}")
            return False
        finally:
            if attached:
                _git("worktree", "remove", "--force", str(worktree), cwd=BASE_DIR, check=False)
            if worktree and worktree.is_dir():
                shutil.rmtree(worktree)
            fcntl.flock(lock_file, fcntl.LOCK_UN)
