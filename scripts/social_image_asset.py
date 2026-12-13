"""Generate an original social card and upload its bytes directly to Buffer."""

from __future__ import annotations

import base64
import hashlib
import io
import os
from datetime import date
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "assets" / "fonts" / "BeVietnamPro-Medium.ttf"
ORGANIZATION_ID = "6aff01c55793de4c8c3b088e"
PALETTES = [
    ((250, 247, 242), (44, 71, 55), (194, 125, 83)),
    ((235, 239, 228), (41, 66, 58), (168, 106, 70)),
    ((242, 232, 216), (49, 63, 52), (122, 148, 106)),
    ((226, 233, 227), (40, 59, 54), (192, 131, 89)),
    ((243, 238, 230), (53, 73, 63), (163, 111, 88)),
]


def _wrap(draw, text, font, max_width):
    lines = []
    line = ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if line and draw.textbbox((0, 0), candidate, font=font)[2] > max_width:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines


def render_social_card(text: str, channel: str, target_date: date) -> bytes:
    """Build a date and topic specific 4:5 card without any finite photo pool."""
    if not FONT.is_file():
        raise FileNotFoundError(f"Missing project font: {FONT.name}")
    seed = hashlib.sha256(f"{channel}|{target_date.isoformat()}|{text}".encode()).digest()
    bg, ink, accent = PALETTES[seed[0] % len(PALETTES)]
    image = Image.new("RGB", (1080, 1350), bg)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((75, 75, 1005, 1275), radius=25, outline=accent, width=3)
    draw.line((130, 169, 280, 169), fill=accent, width=5)
    label_font = ImageFont.truetype(str(FONT), 30)
    date_font = ImageFont.truetype(str(FONT), 24)
    draw.text((130, 125), "TRẠI CAI NGHIỆN  •  SỰ TẬP TRUNG", font=label_font, fill=ink)

    # Use the post's own opening thought; keep Vietnamese diacritics intact.
    headline = text.strip().split("\n\n", 1)[0].strip()
    headline = headline[:260].rsplit(" ", 1)[0] if len(headline) > 260 else headline
    if not headline:
        raise ValueError("Cannot create an image without post content")
    for font_size in (76, 68, 60, 52, 46):
        body_font = ImageFont.truetype(str(FONT), font_size)
        lines = _wrap(draw, headline, body_font, 800)
        line_height = int(font_size * 1.45)
        if len(lines) * line_height <= 650:
            break
    y = max(330, 650 - len(lines) * line_height // 2)
    for line in lines:
        draw.text((130, y), line, font=body_font, fill=ink)
        y += line_height

    draw.line((130, 1115, 950, 1115), fill=accent, width=3)
    draw.text((130, 1150), "Làm chủ sự tập trung, sống có chủ đích.", font=label_font, fill=ink)
    draw.text((130, 1202), target_date.strftime("%d/%m/%Y"), font=date_font, fill=accent)
    output = io.BytesIO()
    image.save(output, format="JPEG", quality=87, optimize=True, progressive=True)
    return output.getvalue()


def upload_image_to_buffer(image_bytes: bytes, token: str, filename: str) -> dict:
    """Single-request tus upload; return a ready Buffer asset."""
    if not image_bytes or not token:
        raise ValueError("Missing image bytes or Buffer token")
    metadata = ",".join(
        f"{key} {base64.b64encode(value.encode()).decode()}"
        for key, value in (("filename", filename), ("organizationId", ORGANIZATION_ID))
    )
    response = requests.post(
        "https://uploads.buffer.com/uploads",
        headers={
            "Authorization": f"Bearer {token}",
            "Tus-Resumable": "1.0.0",
            "Content-Type": "application/offset+octet-stream",
            "Upload-Length": str(len(image_bytes)),
            "Upload-Metadata": metadata,
        },
        data=image_bytes,
        timeout=45,
    )
    if response.status_code != 201:
        raise RuntimeError(f"Buffer image upload failed: HTTP {response.status_code}")
    asset = response.json()
    if asset.get("status") != "ready" or not asset.get("id") or asset.get("type") != "image":
        raise RuntimeError("Buffer image upload did not return a ready image asset")
    return asset


def send_admin_message(message: str) -> bool:
    """Send a stock summary or failure to the project's admin chat."""
    values = {}
    env_file = ROOT / ".env.local"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip().strip('"').strip("'")
    token = os.environ.get("TELEGRAM_BOT_TOKEN") or values.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_ADMIN_CHAT_ID") or values.get("TELEGRAM_ADMIN_CHAT_ID")
    if not token or not chat_id:
        return False
    try:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": message[:1000]},
            timeout=10,
        )
        return response.ok and bool(response.json().get("ok"))
    except (requests.RequestException, ValueError):
        return False


def send_image_supply_alert(channel: str, detail: str) -> bool:
    return send_admin_message(f"⚠️ Trại Cai Nghiện · {channel}: không cấp được ảnh. {detail[:500]}")
