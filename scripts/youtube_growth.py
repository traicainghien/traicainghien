"""YouTube-specific packaging for the shared short-video pipeline."""

import re


FOCUS_TERMS = ("tập trung", "điện thoại", "xao nhãng", "làm việc sâu", "thói quen")
PODCAST_URL = "https://www.youtube.com/watch?v=Z152guXjeEU"


def caption_chunks(text: str, max_chars: int = 62) -> list[str]:
    """Keep each on-screen caption readable without changing narration order."""
    words = text.split()
    if not words:
        return []
    chunks = []
    current = words[0]
    for word in words[1:]:
        if len(current) + 1 + len(word) <= max_chars:
            current += " " + word
        else:
            chunks.append(current)
            current = word
    chunks.append(current)
    return chunks


def youtube_title(script_data: dict) -> str:
    candidate = str(script_data.get("youtube_title") or "").strip()
    if 20 <= len(candidate) <= 65 and any(term in candidate.casefold() for term in FOCUS_TERMS):
        return candidate
    return str(script_data["title"]).strip()[:100]


def youtube_description(script_data: dict) -> str:
    first_scene = script_data.get("scenes", [[]])[0]
    hook = first_scene[0].strip() if first_scene else youtube_title(script_data)
    hook = re.sub(r"\s+", " ", hook)
    return (
        f"{hook}\n"
        "Một bước nhỏ để lấy lại sự tập trung hôm nay.\n\n"
        "Xem tập Podcast 01 về 5 nguyên nhân mất tập trung trên kênh:\n"
        f"{PODCAST_URL}\n\n"
        "Bài trắc nghiệm thói quen tập trung: https://traicainghien.com/trac-nghiem"
        "?utm_source=youtube&utm_medium=short&utm_campaign=focus_shorts\n\n"
        "#TraiCaiNghien #TapTrung #DeepWork"
    )
