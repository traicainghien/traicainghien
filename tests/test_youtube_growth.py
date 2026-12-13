import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from youtube_growth import caption_chunks, youtube_description, youtube_title


def test_compact_captions_preserve_narration_and_fit_screen():
    narration = "Bạn vừa ngồi vào bàn được năm phút đã vô thức cầm điện thoại lên kiểm tra. Hãy cất nó xa khỏi tầm tay."
    parts = caption_chunks(narration)
    assert " ".join(parts) == narration
    assert all(len(part) <= 62 for part in parts)
    assert len(parts) >= 2


def test_youtube_metadata_uses_specific_title_and_context():
    script = {
        "title": "Tìm lại khoảng lặng",
        "youtube_title": "Cách bớt xao nhãng khi làm việc tại văn phòng",
        "scenes": [["Bạn vừa ngồi vào bàn đã cầm điện thoại.", "Hãy thử cất nó đi."]],
    }
    assert youtube_title(script) == script["youtube_title"]
    description = youtube_description(script)
    assert "Bạn vừa ngồi vào bàn đã cầm điện thoại." in description
    assert "utm_source=youtube" in description
    assert "Z152guXjeEU" in description
