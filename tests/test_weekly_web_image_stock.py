import io
import json
from datetime import date

from PIL import Image

from scripts import weekly_web_image_stock as stock


def test_local_cover_ranking_prefers_article_theme():
    paths = ["weekly-20261211-kaizen-cinematic.webp", "weekly-20261211-brainfog-cinematic.webp"]
    assert stock.rank_local_covers(paths, "chong-suong-mu-nao-bo", "focus")[0].endswith("brainfog-cinematic.webp")
    assert stock.rank_local_covers(paths, "xay-dung-thoi-quen", "habit")[0].endswith("kaizen-cinematic.webp")


def test_weekly_preparation_is_valid_and_idempotent(tmp_path, monkeypatch, capsys):
    images = tmp_path / "public" / "images" / "articles"
    scripts = tmp_path / "scripts"
    articles = tmp_path / "src" / "data"
    images.mkdir(parents=True)
    scripts.mkdir()
    articles.mkdir(parents=True)
    (articles / "articles.ts").write_text("export const articles = [];", encoding="utf-8")
    (scripts / "curated_cinematic_pool.json").write_text(json.dumps({
        "verified_pool": [
            {"unsplash_id": "photo-a", "url": "https://example.com/a"},
            {"unsplash_id": "photo-b", "url": "https://example.com/b"},
        ]
    }))
    (scripts / "threads_history.json").write_text(json.dumps({"posts": [{"image_url": None}]}))
    monkeypatch.setattr(stock, "ROOT", tmp_path)
    monkeypatch.setattr(stock, "SCRIPTS", scripts)
    monkeypatch.setattr(stock, "IMAGES", images)
    monkeypatch.setattr(stock, "MANIFEST", scripts / "weekly_web_image_stock.json")

    payloads = {}
    for suffix, color in (("a", (50, 80, 120)), ("b", (120, 50, 60))):
        output = io.BytesIO()
        Image.new("RGB", (1600, 900), color).save(output, format="PNG")
        payloads[f"https://example.com/{suffix}"] = output.getvalue()

    class Response(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_):
            self.close()

    calls = []

    def fake_urlopen(request, timeout):
        calls.append(request.full_url)
        return Response(payloads[request.full_url])

    monkeypatch.setattr(stock.urllib.request, "urlopen", fake_urlopen)
    first = stock.prepare_week(date(2026, 12, 13), target_count=2, announce=False)
    second = stock.prepare_week(date(2026, 12, 13), target_count=2, announce=False)
    assert first["ready"] == second["ready"] == 2
    assert first["shortfall"] == second["shortfall"] == 0
    report_text = capsys.readouterr().out
    assert "Pool URL cũ còn 0 ứng viên" in report_text
    assert "Cần tạo và kiểm duyệt thêm" not in report_text
    assert first["added"] == 2 and second["added"] == 0
    assert len(calls) == 2
    assert all(Image.open(p).size == (1200, 675) and p.stat().st_size < 115 * 1024
               for p in images.glob("*.webp"))
