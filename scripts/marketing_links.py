"""Consistent campaign URLs for project-owned social traffic."""

from datetime import date
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def tracked_url(url: str, source: str, content: str, when: date | None = None) -> str:
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc != "traicainghien.com":
        raise ValueError("Only the project website can receive campaign tags")
    if source not in {"facebook", "threads", "instagram", "youtube", "tiktok"}:
        raise ValueError("Unknown campaign source")
    if not content.replace("_", "").isalnum() or len(content) > 48:
        raise ValueError("Invalid campaign content")
    iso = (when or date.today()).isocalendar()
    params = [(key, value) for key, value in parse_qsl(parsed.query)
              if key not in {"utm_source", "utm_medium", "utm_campaign", "utm_content"}]
    params.extend((
        ("utm_source", source), ("utm_medium", "social"),
        ("utm_campaign", f"focus_{iso.year}w{iso.week:02d}"),
        ("utm_content", content),
    ))
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(params), parsed.fragment))
