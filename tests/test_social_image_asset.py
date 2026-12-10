from datetime import date
from io import BytesIO

from PIL import Image

from scripts.social_image_asset import render_social_card, upload_image_to_buffer


def test_cards_are_valid_and_distinct_for_different_days():
    a = render_social_card("Úp điện thoại xuống rồi tập trung vào một việc.", "instagram", date(2026, 12, 11))
    b = render_social_card("Úp điện thoại xuống rồi tập trung vào một việc.", "instagram", date(2026, 12, 12))
    assert a != b
    assert Image.open(BytesIO(a)).size == (1080, 1350)


def test_upload_uses_file_bytes_and_returns_ready_asset(monkeypatch):
    class Response:
        status_code = 201

        def json(self):
            return {"id": "asset-1", "type": "image", "status": "ready"}

    def fake_post(url, *, headers, data, timeout):
        assert url == "https://uploads.buffer.com/uploads"
        assert headers["Upload-Length"] == str(len(data))
        assert headers["Authorization"] == "Bearer token"
        assert data == b"image-data"
        return Response()

    monkeypatch.setattr("scripts.social_image_asset.requests.post", fake_post)
    assert upload_image_to_buffer(b"image-data", "token", "test.jpg")["id"] == "asset-1"
