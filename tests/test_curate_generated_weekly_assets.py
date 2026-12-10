from PIL import Image

from scripts import curate_generated_weekly_assets as curate
from scripts import weekly_web_image_stock as stock


def test_curator_rejects_image_matching_unpublished_stock(tmp_path, monkeypatch):
    images = tmp_path / "public" / "images" / "articles"
    images.mkdir(parents=True)
    source = tmp_path / "source.png"
    Image.new("RGB", (1600, 900), (40, 80, 120)).save(source)
    _, webp = stock._render_webp(source.read_bytes())
    (images / "weekly-old-unused-cinematic.webp").write_bytes(webp)

    monkeypatch.setattr(curate, "ROOT", tmp_path)
    monkeypatch.setattr(curate, "IMAGES", images)
    monkeypatch.setattr(curate, "_thumbnail_names", lambda: set())

    result = curate.curate("20261211", {"duplicate": source})
    assert result[0]["accepted"] is False
    assert not (images / "weekly-20261211-duplicate-cinematic.webp").exists()
