#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TRẠI CAI NGHIỆN - SHORT VIDEO AUTOPILOT (4 NỀN TẢNG: FB REELS • INSTA REELS • TIKTOK • YOUTUBE SHORTS)
Tần suất: 2 video/ngày (11:45 Trưa - Giọng Nam | 19:30 Tối - Giọng Nữ)
Chuẩn kỹ thuật đã duyệt của Bố (03/12/2026):
- Ảnh tĩnh dọc 1080x1920 (9:16) sắc nét, KHÔNG zoompan.
- Xoay vòng 4 nhóm chủ đề ảnh: Văn phòng, Thiên nhiên, Truyền động lực, Thiền định.
- Giọng đọc đan xen Nam (vi-VN-NamMinhNeural) & Nữ (vi-VN-HoaiMyNeural), tốc độ 1.05x.
- Vùng an toàn chung (Safe Zone) cho TikTok, Facebook Reels, Instagram Reels và YouTube Shorts.
- Xuất bản: Facebook Reels (Meta Graph API) + Instagram Reels/TikTok (Buffer #1) + YouTube Shorts (Buffer #2).
- Báo cáo tức thì về Telegram HĐQT Topic 19 & Bố.
"""

import os
import sys
import json
import time
import random
import shutil
import asyncio
import argparse
import tempfile
import datetime
import subprocess
import urllib.request
import requests
import edge_tts
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.append(SCRIPTS_DIR)

FONT_PATH = os.path.join(BASE_DIR, "assets", "fonts", "BeVietnamPro-Medium.ttf")
SHORTS_PUBLIC_DIR = os.path.join(BASE_DIR, "public", "videos", "shorts")
HISTORY_FILE = os.path.join(SCRIPTS_DIR, "short_video_history.json")
PUBLIC_BASE_URL = "https://traicainghien.com/videos/shorts"

LOCAL_FFMPEG = os.path.join(BASE_DIR, "bin", "ffmpeg")
LOCAL_FFPROBE = os.path.join(BASE_DIR, "bin", "ffprobe")
FFMPEG_BIN = LOCAL_FFMPEG if os.path.exists(LOCAL_FFMPEG) else "ffmpeg"
FFPROBE_BIN = LOCAL_FFPROBE if os.path.exists(LOCAL_FFPROBE) else "ffprobe"

INSTAGRAM_CHANNEL_ID = "6aff03ffece6dfde5f1f28e5"
TIKTOK_CHANNEL_ID = "6b102c488541f09ecb1d4054"
YOUTUBE_CHANNEL_ID = "6b1d2baa5ead0a865da79a39"

VOICES = {
    "nam": {"id": "vi-VN-NamMinhNeural", "label": "Giọng Nam (Nam Minh)"},
    "nu": {"id": "vi-VN-HoaiMyNeural", "label": "Giọng Nữ (Hoài My)"}
}

# 4 NHÓM CHỦ ĐỀ HÌNH ẢNH ĐA DẠNG (CHỐNG LẶP LẠI ĐƠN ĐIỆU)
THEME_POOLS = {
    "office_focus": {
        "label": "🏢 Văn phòng & Tập trung làm việc",
        "sources": [
            os.path.join(BASE_DIR, "public", "curated_visuals", "office_focus_1.jpg"),
            os.path.join(BASE_DIR, "public", "curated_visuals", "office_focus_2.jpg"),
            os.path.join(BASE_DIR, "public", "curated_visuals", "office_focus_3.jpg"),
            os.path.join(BASE_DIR, "public", "curated_visuals", "office_focus_4.jpg"),
            os.path.join(BASE_DIR, "public", "curated_visuals", "office_focus_5.jpg"),
            "https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1498050108023-c5249f4df085?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1505330622279-bf7d7fc918f4?w=1200&auto=format&fit=crop&q=85",
        ]
    },
    "nature_calm": {
        "label": "🌲 Thiên nhiên tĩnh lặng",
        "sources": [
            "https://images.unsplash.com/photo-1506744038136-46273834b3fb?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1426604966848-d7adac402bff?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1472214103451-9374bd1c798e?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1501785888041-af3ef285b470?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1470240731273-7821a6eeb6bd?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1475921088768-be2243d4c7a5?w=1200&auto=format&fit=crop&q=85",
        ]
    },
    "motivation_lifestyle": {
        "label": "🔥 Truyền động lực & Sống có chủ đích",
        "sources": [
            "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1457369804613-52c61a468e7d?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1497633762265-9d179a990aa6?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1507133750040-3a7f57304137?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1517256064527-09c73fc73e38?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=1200&auto=format&fit=crop&q=85",
        ]
    },
    "zen_stillness": {
        "label": "🌿 Thiền định & Chữa lành nội tâm",
        "sources": [
            "https://images.unsplash.com/photo-1508672019048-805b876b67e2?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1518241353330-0f7941c2d9b5?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1528715471579-d1bcf0ba5e83?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1492691527719-9d1e07e534b4?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1473448912268-2022ce9509d8?w=1200&auto=format&fit=crop&q=85",
            "https://images.unsplash.com/photo-1516541196182-6bdb0516ed27?w=1200&auto=format&fit=crop&q=85",
        ]
    }
}

# KHO KỊCH BẢN DỰ PHÒNG CHẤT LƯỢNG CAO (CHỦ ĐỀ SỰ TẬP TRUNG)
FALLBACK_SCRIPTS = [
    {
        "title": "Quy tắc 2 mét bảo vệ sự tập trung",
        "theme": "office_focus",
        "scenes": [
            ["Tám giờ tối, bạn mở máy tính định làm nốt một việc nhỏ.", "Nhưng ngoảnh lại đã mười một giờ đêm, tay vẫn cầm điện thoại."],
            ["Nhiều người tự trách mình thiếu kỷ luật.", "Sự thật là não bạn bị vắt kiệt vì chuyển sự chú ý liên tục."],
            ["Muốn lấy lại sự tập trung, đừng cố gồng ý chí.", "Hãy thử quy tắc hai mét: cất điện thoại ra khỏi tầm với."],
            ["Chỉ cần tạo ra một chút bất tiện vật lý như vậy,", "phản xạ cầm máy vô thức sẽ giảm ngay bảy mươi phần trăm."],
            ["Làm chủ sự tập trung bắt đầu từ việc dọn sạch không gian,", "để tâm trí bạn thực sự thuộc về công việc trước mắt."]
        ],
        "fb_caption": "Tám giờ tối mở máy tính định làm nốt một việc nhỏ mà ngoảnh lại đã gần nửa đêm, có ai thấy quen không? Đừng vội tự trách mình thiếu kỷ luật nữa, đôi khi bạn chỉ cần cất chiếc điện thoại xa khỏi tầm với hai mét là sự tập trung sẽ tự nhiên quay trở lại. Hôm nay bạn thử đặt máy sang góc phòng khác xem sao nhé!",
        "fb_comment": "🌿 Đo thử mức độ mất tập trung của bản thân qua bài trắc nghiệm 25 câu miễn phí tại đây nhé: https://traicainghien.com/trac-nghiem",
        "ig_caption": "Đừng cố gồng ý chí để chống lại thuật toán, hãy dùng quy tắc 2 mét để bảo vệ sự tập trung của mình nhé 🌿 Lưu lại để tối nay thử ngay!\n\n#traicainghien #sutaptrung #deepwork #songcochudich #tamlyhoc",
        "tiktok_caption": "Đừng gồng ý chí nữa, thử quy tắc 2 mét tối nay để lấy lại sự tập trung nhé 🌿 #traicainghien #sutaptrung #deepwork #thoiquen #tamlyhoc"
    },
    {
        "title": "60 phút buổi sáng quyết định cả ngày dài",
        "theme": "nature_calm",
        "scenes": [
            ["Điều đầu tiên bạn chạm vào mỗi sáng khi mở mắt là gì?", "Nếu là màn hình điện thoại, bạn vừa trao quyền điều khiển ngày mới cho người khác."],
            ["Mười lăm phút lướt tin tức lúc vừa thức dậy,", "bơm một lượng dopamine quá tải khiến não rơi vào trạng thái phân tán."],
            ["Hãy thử giữ sáu mươi phút đầu ngày hoàn toàn không mạng xã hội.", "Uống một ly nước ấm, đón ánh nắng sớm và viết ra đúng một việc quan trọng nhất."],
            ["Khi buổi sáng bắt đầu trong sự tĩnh lặng và chủ động,", "bạn sẽ thấy cả ngày làm việc trôi qua nhẹ nhàng và sâu sắc hơn hẳn."],
            ["Bảo vệ một giờ đầu ngày chính là cách đơn giản nhất", "để bạn làm chủ sự tập trung và sống có chủ đích hơn."]
        ],
        "fb_caption": "Điều đầu tiên bạn chạm vào mỗi sáng khi vừa mở mắt thường quyết định nhịp điệu của cả một ngày dài. Khi ta vội vàng mở điện thoại và để hàng chục luồng tin tức tràn vào đầu, bộ não đã sớm mệt mỏi trước cả khi bắt tay vào công việc. Hãy thử dành sáu mươi phút đầu ngày cho sự tĩnh lặng, uống một ly nước ấm và hít thở khí trời, bạn sẽ bất ngờ với sự tỉnh táo của chính mình.",
        "fb_comment": "🌿 Khám phá thêm cẩm nang phục hồi sự tập trung và bài trắc nghiệm hành vi miễn phí tại: https://traicainghien.com/trac-nghiem",
        "ig_caption": "Giữ 60 phút đầu ngày không màn hình là món quà tử tế nhất bạn có thể tặng cho bộ não của mình ☀️ Lưu lại để sáng mai áp dụng nhé!\n\n#traicainghien #sutaptrung #buoisang #songcochudich #deepwork",
        "tiktok_caption": "Thử 60 phút sáng mai không chạm điện thoại, bạn sẽ thấy đầu óc nhẹ bẫng luôn ☀️ #traicainghien #sutaptrung #thoiquen #deepwork #learnontiktok"
    },
    {
        "title": "Làm một việc duy nhất trong 25 phút",
        "theme": "motivation_lifestyle",
        "scenes": [
            ["Càng mở nhiều tab trên máy tính, bạn càng dễ thấy kiệt sức.", "Bộ não con người sinh ra để làm sâu một việc, chứ không phải đa nhiệm."],
            ["Mỗi lần bạn nhảy sang trả lời một tin nhắn ngắn,", "não cần trung bình hơn hai mươi phút mới quay lại được độ tập trung cũ."],
            ["Hôm nay, hãy thử tắt hết các cửa sổ không cần thiết.", "Đặt đồng hồ đếm ngược hai mươi lăm phút và chỉ giải quyết duy nhất một đầu việc."],
            ["Bạn sẽ nhận ra lượng công việc hoàn thành trong nửa tiếng đơn nhiệm", "còn chất lượng hơn cả một buổi chiều làm việc đứt quãng."],
            ["Sự tập trung sâu giống như một cơ bắp.", "Mỗi ngày rèn luyện một hiệp ngắn, bạn sẽ sớm lấy lại phong độ đỉnh cao."]
        ],
        "fb_caption": "Có những ngày ngồi trước màn hình suốt tám tiếng nhưng khi đứng dậy đầu óc vẫn rỗng rang và kiệt sức. Thủ phạm lớn nhất chính là thói quen nhảy tab liên tục giữa công việc, tin nhắn và thông báo. Hãy thử đóng hết mọi cửa sổ thừa và chỉ giữ lại đúng một đầu việc trong hai mươi lăm phút, bạn sẽ thấy cảm giác làm chủ thời gian quay trở lại ngay lập tức.",
        "fb_comment": "🌿 Kiểm tra xem mức độ xao nhãng của bạn đang ở ngưỡng nào với 25 câu hỏi miễn phí tại: https://traicainghien.com/trac-nghiem",
        "ig_caption": "Đơn nhiệm 25 phút còn giá trị hơn cả buổi chiều làm việc đứt quãng ✨ Lưu lại để áp dụng cho phiên làm việc tiếp theo nhé!\n\n#traicainghien #sutaptrung #deepwork #nangsuat #tamlyhoc",
        "tiktok_caption": "Bí mật để làm việc ít giờ hơn mà vẫn xong hết việc: Đơn nhiệm 25 phút 🔥 #traicainghien #sutaptrung #deepwork #thoiquen #vanphong"
    },
    {
        "title": "Làm bạn với sự nhàm chán để chữa sương mù não",
        "theme": "zen_stillness",
        "scenes": [
            ["Lần gần nhất bạn ngồi yên mười phút mà không cầm điện thoại là khi nào?", "Chỉ cần đợi thang máy vài giây, tay ta đã vô thức rút máy ra lướt."],
            ["Khi bạn lấp đầy mọi khoảng trống bằng kích thích ngắn,", "bộ não mất dần không gian để sắp xếp ký ức và nảy ra ý tưởng mới."],
            ["Đó là lý do đầu óc bạn luôn cảm thấy đặc quánh như có sương mù.", "Muốn tâm trí sáng rõ trở lại, hãy tập làm bạn với những phút giây nhàm chán."],
            ["Tối nay hãy thử đi dạo mười lăm phút không đeo tai nghe,", "chỉ ngắm nhìn phố phường và lắng nghe nhịp thở của chính mình."],
            ["Trong sự tĩnh lặng tưởng chừng trống rỗng ấy,", "sự sáng suốt và nguồn năng lượng tập trung của bạn đang lặng lẽ hồi sinh."]
        ],
        "fb_caption": "Chúng ta đang sống trong thời đại mà chỉ cần rảnh tay năm giây là lập tức rút điện thoại ra lấp đầy sự trống trải. Nhưng chính những khoảng lặng tưởng chừng nhàm chán ấy mới là lúc bộ não được thở, tự sắp xếp lại ký ức và khôi phục năng lực tập trung. Hôm nay hãy thử cho mình mười phút ngồi yên bên tách trà mà không chạm vào bất kỳ màn hình nào nhé.",
        "fb_comment": "🌿 Tìm hiểu cách giải tỏa sương mù não và đo mức độ tập trung tại: https://traicainghien.com/trac-nghiem",
        "ig_caption": "Hãy cho phép bản thân được nhàm chán 10 phút mỗi ngày để bộ não thực sự được thở 🌿\n\n#traicainghien #sutaptrung #chualanh #binhan #songcochudich",
        "tiktok_caption": "Lần gần nhất bạn ngồi yên 10 phút không cầm điện thoại là khi nào? 🌿 #traicainghien #sutaptrung #tamlyhoc #suckhoetinhthan #deepwork"
    }
]


def load_env():
    env_vars = {}
    for p in [os.path.join(BASE_DIR, ".env.local"), "/root/traicainghien/.env.local"]:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        env_vars[k.strip()] = v.strip().strip('"').strip("'")
            break
    return env_vars


def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"used_titles": [], "last_theme": None, "last_voice": None, "runs": []}


def save_history(data):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def generate_script_with_gemini(env_vars, next_theme: str, used_titles: list):
    keys_raw = env_vars.get("GEMINI_API_KEYS", "") or env_vars.get("GEMINI_API_KEY", "")
    keys = [k.strip() for k in keys_raw.split(",") if k.strip()]
    if not keys:
        return None

    theme_label = THEME_POOLS[next_theme]["label"]
    avoid_str = ", ".join(used_titles[-15:]) if used_titles else "chưa có"

    prompt = f"""Bạn là biên kịch Short Video của thương hiệu Trại Cai Nghiện (trọng tâm: SỰ TẬP TRUNG, Deep Work, thoát xao nhãng số, lối sống có chủ đích).
Hãy viết 1 kịch bản video ngắn dài 25-35 giây theo chủ đề hình ảnh: {theme_label} (mã theme: "{next_theme}").
Tránh trùng lặp với các tiêu đề đã làm: {avoid_str}.

QUY TẮC VIẾT NGHIÊM NGẶT:
- Tuyệt đối KHÔNG dùng văn mẫu AI (không mở đầu "Trong thế giới hiện đại...", không dùng cấu trúc "không phải là X mà là Y").
- Đúng 5 cảnh (scenes), mỗi cảnh gồm đúng 2 câu ngắn gọn, tự nhiên, đọc lên nghe như người bạn tâm sự (mỗi câu 10-16 từ).
- `fb_caption`: Viết thành 1 đoạn văn xuôi liền mạch (3 câu, KHÔNG xuống dòng vụn, KHÔNG gạch đầu dòng, KHÔNG chèn link).
- `fb_comment`: 1 câu dịu dàng chứa link https://traicainghien.com/trac-nghiem
- `ig_caption`: 1-2 câu ngắn + kêu gọi Lưu bài + 5 hashtag tiếng Việt không dấu.
- `tiktok_caption`: 1 câu ngắn chạm tâm lý + 5 hashtag.
- `youtube_title`: 35-60 ký tự, nêu rõ vấn đề hoặc bước thực hành về sự tập trung; chứa từ khóa tự nhiên như "tập trung", "điện thoại", "xao nhãng". Tránh tiêu đề chung chung kiểu "Tìm lại khoảng lặng".
- Cảnh đầu phải chạm đúng một tình huống cụ thể ngay câu đầu; mỗi cảnh dẫn tới cùng một bước thực hành nhỏ, không viết đoạn khái quát về chữa lành.

Chỉ trả về JSON hợp lệ đúng định dạng sau (không bọc markdown):
{{
  "title": "Tiêu đề ngắn dưới 55 ký tự",
  "youtube_title": "Tiêu đề YouTube rõ vấn đề và giá trị",
  "theme": "{next_theme}",
  "scenes": [
    ["Câu 1 cảnh 1", "Câu 2 cảnh 1"],
    ["Câu 1 cảnh 2", "Câu 2 cảnh 2"],
    ["Câu 1 cảnh 3", "Câu 2 cảnh 3"],
    ["Câu 1 cảnh 4", "Câu 2 cảnh 4"],
    ["Câu 1 cảnh 5", "Câu 2 cảnh 5"]
  ],
  "fb_caption": "...",
  "fb_comment": "...",
  "ig_caption": "...",
  "tiktok_caption": "..."
}}"""

    random.shuffle(keys)
    for model in ("gemini-3-flash-preview", "gemini-flash-lite-latest"):
        for idx, key in enumerate(keys[:5], 1):
            try:
                resp = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    headers={"x-goog-api-key": key},
                    json={"contents": [{"parts": [{"text": prompt}]}],
                          "generationConfig": {"responseMimeType": "application/json"}},
                    timeout=30,
                )
                if resp.status_code != 200:
                    print(f"⚠️ Gemini {model} Key #{idx}: HTTP {resp.status_code}")
                    continue
                text = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                text = text.replace("```json", "").replace("```", "").strip()
                parsed = json.loads(text)
                if len(parsed.get("scenes", [])) == 5:
                    parsed["theme"] = next_theme
                    print(f"🧠 Gemini AI sinh kịch bản thành công ({model}, Key #{idx}): {parsed['title']}")
                    return parsed
                print(f"⚠️ Gemini {model} Key #{idx}: kịch bản không đủ 5 cảnh")
            except (requests.RequestException, ValueError, KeyError, IndexError) as error:
                print(f"⚠️ Gemini {model} Key #{idx}: {type(error).__name__}")
    return None


def pick_theme_and_voice(history, slot=None, force_voice=None):
    all_themes = list(THEME_POOLS.keys())
    last_theme = history.get("last_theme")
    candidates = [t for t in all_themes if t != last_theme]
    next_theme = random.choice(candidates)

    if force_voice in VOICES:
        voice_key = force_voice
    elif slot == "noon":
        voice_key = "nam"
    elif slot == "evening":
        voice_key = "nu"
    else:
        voice_key = "nu" if history.get("last_voice") == "nam" else "nam"

    return next_theme, voice_key


def resolve_scene_images(theme_key: str, tmp_dir: str, count: int = 5):
    """Chọn 5 ảnh khác nhau cho 5 cảnh từ nhóm chủ đề, tự tải nếu là URL, fallback an toàn."""
    pool = list(THEME_POOLS[theme_key]["sources"])
    random.shuffle(pool)
    resolved = []
    fallback_locals = [
        os.path.join(BASE_DIR, "public", "curated_visuals", f"office_focus_{i}.jpg")
        for i in range(1, 6)
        if os.path.exists(os.path.join(BASE_DIR, "public", "curated_visuals", f"office_focus_{i}.jpg"))
    ]

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    for idx, src in enumerate(pool):
        if len(resolved) >= count:
            break
        if src.startswith("http"):
            dst = os.path.join(tmp_dir, f"src_{idx}.jpg")
            try:
                req = urllib.request.Request(src, headers=headers)
                with urllib.request.urlopen(req, timeout=15) as r, open(dst, "wb") as f:
                    f.write(r.read())
                Image.open(dst).verify()
                resolved.append(dst)
            except Exception as e:
                print(f"⚠️ Bỏ qua ảnh URL lỗi ({e}), thử ảnh tiếp theo...")
        elif os.path.exists(src):
            resolved.append(src)

    # Nếu chưa đủ 5 ảnh, bổ sung từ pool thiên nhiên/local
    extra_pool = fallback_locals + THEME_POOLS["nature_calm"]["sources"]
    for idx, src in enumerate(extra_pool):
        if len(resolved) >= count:
            break
        if not src.startswith("http") and os.path.exists(src) and src not in resolved:
            resolved.append(src)

    return resolved[:count]


def get_audio_duration(path: str) -> float:
    cmd = [
        FFPROBE_BIN, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ]
    return float(subprocess.check_output(cmd, text=True).strip())


async def synth_full_narration(full_text: str, voice_id: str, out_mp3: str):
    """Đọc liền mạch toàn bộ kịch bản trong 1 luồng duy nhất để giữ trọn ngữ điệu, hơi thở tự nhiên
    và lấy mốc thời gian chính xác từng câu (SentenceBoundary) để khớp phụ đề & chuyển cảnh."""
    for attempt in range(5):
        try:
            communicate = edge_tts.Communicate(text=full_text, voice=voice_id)
            boundaries = []
            with open(out_mp3, "wb") as audio_file:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio_file.write(chunk["data"])
                    elif chunk["type"] == "SentenceBoundary":
                        boundaries.append({
                            "start": chunk["offset"] / 1e7,
                            "end": (chunk["offset"] + chunk["duration"]) / 1e7,
                            "text": chunk["text"].strip()
                        })
            if os.path.getsize(out_mp3) > 1000 and boundaries:
                return boundaries
        except Exception:
            if attempt == 4:
                raise
            await asyncio.sleep(2.0 * (attempt + 1))
    raise RuntimeError("Không thể tổng hợp giọng đọc liền mạch từ edge-tts.")


def prepare_bg_9_16(img_path: str, out_jpg: str):
    src = Image.open(img_path).convert("RGB")
    target_w, target_h = 1080, 1920
    aspect_target = target_w / target_h
    aspect_src = src.width / src.height

    if aspect_src > aspect_target:
        new_w = int(src.height * aspect_target)
        left = (src.width - new_w) // 2
        cropped = src.crop((left, 0, left + new_w, src.height))
    else:
        new_h = int(src.width / aspect_target)
        top = (src.height - new_h) // 2
        cropped = src.crop((0, top, src.width, top + new_h))

    resized = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    resized = ImageEnhance.Brightness(resized).enhance(0.72)

    overlay = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for y in range(target_h):
        if y < 380:
            alpha = int(95 * (1 - y / 380))
        elif y > target_h - 380:
            alpha = int(95 * ((y - (target_h - 380)) / 380))
        else:
            alpha = 0
        if alpha > 0:
            draw.line([(0, y), (target_w, y)], fill=(12, 18, 15, alpha))

    Image.alpha_composite(resized.convert("RGBA"), overlay).convert("RGB").save(out_jpg, "JPEG", quality=95)


def wrap_text_px(draw, text: str, font, max_w: int):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        cand = f"{cur} {w}".strip() if cur else w
        bbox = draw.textbbox((0, 0), cand, font=font)
        if (bbox[2] - bbox[0]) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render_overlay_png(text: str, out_png: str, compact: bool = False):
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    badge_font = ImageFont.truetype(FONT_PATH, 26)
    badge_text = "TRẠI CAI NGHIỆN  •  SỰ TẬP TRUNG"
    bb = draw.textbbox((0, 0), badge_text, font=badge_font)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    bx, by = (w - bw) // 2, 265
    draw.rounded_rectangle(
        [bx - 26, by - 12, bx + bw + 26, by + bh + 16],
        radius=24, fill=(20, 32, 26, 175), outline=(194, 125, 83, 180), width=2
    )
    draw.text((bx, by), badge_text, font=badge_font, fill=(250, 247, 242, 240))

    font_size = 58 if compact else 46
    sub_font = ImageFont.truetype(FONT_PATH, font_size)
    lines = wrap_text_px(draw, text, sub_font, 760 if compact else 720)
    line_h = int(font_size * 1.45)
    total_h = len(lines) * line_h
    start_y = 980 - total_h // 2

    max_line_w = max(draw.textbbox((0, 0), ln, font=sub_font)[2] for ln in lines)
    pad_x, pad_y = 34, 22
    draw.rounded_rectangle(
        [(w - max_line_w) // 2 - pad_x, start_y - pad_y, (w + max_line_w) // 2 + pad_x, start_y + total_h + pad_y - 8],
        radius=24, fill=(15, 22, 18, 190)
    )

    for idx, ln in enumerate(lines):
        lb = draw.textbbox((0, 0), ln, font=sub_font)
        draw.text(((w - (lb[2] - lb[0])) // 2, start_y + idx * line_h), ln, font=sub_font, fill=(250, 247, 242, 255))

    img.save(out_png, "PNG")


async def build_short_video(script_data: dict, voice_key: str, output_mp4: str,
                            compact_captions: bool = False):
    os.makedirs(os.path.dirname(output_mp4), exist_ok=True)
    tmp_dir = tempfile.mkdtemp(prefix="tcn_autopilot_")
    voice_id = VOICES[voice_key]["id"]
    theme_key = script_data["theme"]
    tempo = 1.04  # Nhanh nhẹ 4% giữ 100% độ tự nhiên và cảm xúc

    try:
        scene_imgs = resolve_scene_images(theme_key, tmp_dir, count=len(script_data["scenes"]))
        bg_files = []
        for s_idx in range(len(scene_imgs)):
            bg_jpg = os.path.join(tmp_dir, f"bg_{s_idx}.jpg")
            prepare_bg_9_16(scene_imgs[s_idx], bg_jpg)
            bg_files.append(bg_jpg)

        # Ghép toàn bộ kịch bản thành 1 bài đọc liền mạch (ngăn cách mỗi cảnh bằng xuống đoạn để AI tự ngắt hơi tự nhiên)
        paragraphs = [" ".join(chunks).strip() for chunks in script_data["scenes"]]
        full_text = "\n\n".join(paragraphs)
        print(f"🎙️ Đang tổng hợp 1 luồng giọng đọc liền mạch ({voice_key.upper()}) cho toàn bộ {len(paragraphs)} cảnh...")

        raw_mp3 = os.path.join(tmp_dir, "full_narration_raw.mp3")
        boundaries = await synth_full_narration(full_text, voice_id, raw_mp3)

        # Xử lý 1 luồng audio duy nhất: nhịp 1.04x + thêm 0.6s khoảng lặng kết video + trộn nhạc nền ambient ấm áp
        paced_wav = os.path.join(tmp_dir, "full_narration_paced.wav")
        subprocess.run([
            FFMPEG_BIN, "-y", "-v", "error", "-i", raw_mp3,
            "-af", f"atempo={tempo},apad=pad_dur=0.6",
            "-ar", "44100", "-ac", "2",
            paced_wav
        ], check=True)
        total_dur = get_audio_duration(paced_wav)

        final_audio = os.path.join(tmp_dir, "final_audio.m4a")
        subprocess.run([
            FFMPEG_BIN, "-y", "-v", "error",
            "-i", paced_wav,
            "-f", "lavfi", "-i", f"sine=frequency=174:duration={total_dur:.2f}",
            "-f", "lavfi", "-i", f"sine=frequency=261.63:duration={total_dur:.2f}",
            "-filter_complex",
            f"[1:a][2:a]amix=inputs=2:duration=shortest,volume=0.022,afade=t=in:st=0:d=1.5,afade=t=out:st={max(0, total_dur - 1.5):.2f}:d=1.5[amb];"
            "[0:a][amb]amix=inputs=2:duration=first:dropout_transition=0[aout]",
            "-map", "[aout]",
            "-c:a", "aac", "-b:a", "192k",
            final_audio
        ], check=True)

        # Quy đổi mốc thời gian từng câu theo tốc độ tempo và dựng khung hình tĩnh khớp từng mili-giây
        scaled_bounds = [
            {"start": b["start"] / tempo, "end": b["end"] / tempo, "text": b["text"]}
            for b in boundaries
        ]

        concat_lines = []
        frame_index = 0
        n_bounds = len(scaled_bounds)
        for i, b in enumerate(scaled_bounds):
            seg_start = 0.0 if i == 0 else b["start"]
            seg_end = scaled_bounds[i + 1]["start"] if i + 1 < n_bounds else total_dur
            seg_dur = max(0.3, seg_end - seg_start)

            # Phân bổ đều 5 ảnh nền theo tiến độ các câu
            bg_idx = min(len(bg_files) - 1, int(i * len(bg_files) / max(1, n_bounds)))
            if compact_captions:
                from youtube_growth import caption_chunks
                captions = caption_chunks(b["text"]) or [b["text"]]
            else:
                captions = [b["text"]]
            for caption in captions:
                ovl_png = os.path.join(tmp_dir, f"ovl_{frame_index}.png")
                frame_jpg = os.path.join(tmp_dir, f"frame_{frame_index}.jpg")
                render_overlay_png(caption, ovl_png, compact=compact_captions)

                # Ghép nền + phụ đề thành 1 frame ảnh tĩnh 1080x1920
                bg_rgba = Image.open(bg_files[bg_idx]).convert("RGBA")
                ovl_rgba = Image.open(ovl_png).convert("RGBA")
                Image.alpha_composite(bg_rgba, ovl_rgba).convert("RGB").save(frame_jpg, "JPEG", quality=95)

                safe_f = frame_jpg.replace("\\", "/")
                concat_lines.append(f"file '{safe_f}'\n")
                concat_lines.append(f"duration {seg_dur / len(captions):.4f}\n")
                frame_index += 1

        # Lặp lại frame cuối theo chuẩn concat demuxer của ffmpeg
        if frame_index:
            last_f = os.path.join(tmp_dir, f"frame_{frame_index - 1}.jpg").replace("\\", "/")
            concat_lines.append(f"file '{last_f}'\n")

        concat_txt = os.path.join(tmp_dir, "frames_concat.txt")
        with open(concat_txt, "w", encoding="utf-8") as f:
            f.writelines(concat_lines)

        # Xuất video cuối cùng: ghép luồng hình tĩnh khớp câu + 1 luồng âm thanh liền mạch hoàn toàn
        subprocess.run([
            FFMPEG_BIN, "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-i", final_audio,
            "-map", "0:v", "-map", "1:a",
            "-vf", "fps=30",
            "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "copy",
            "-shortest", "-movflags", "+faststart",
            output_mp4
        ], check=True)

        return total_dur
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def publish_facebook_reel(env_vars: dict, video_path: str, caption: str, first_comment: str):
    page_id = env_vars.get("FB_PAGE_ID")
    if not page_id:
        return False, "Thiếu FB_PAGE_ID"
    try:
        from refresh_tcn_page_token import get_valid_page_token
        token = get_valid_page_token()
    except Exception as exc:
        return False, f"Facebook Page token preflight: {type(exc).__name__}"

    try:
        # Bước 1: Start session
        r1 = requests.post(
            f"https://graph.facebook.com/v20.0/{page_id}/video_reels",
            data={"upload_phase": "start", "access_token": token},
            timeout=30
        ).json()
        video_id = r1.get("video_id")
        upload_url = r1.get("upload_url")
        if not video_id or not upload_url:
            return False, f"FB Start lỗi: {r1}"

        # Bước 2: Upload binary
        file_size = os.path.getsize(video_path)
        with open(video_path, "rb") as f:
            r2 = requests.post(
                upload_url,
                headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(file_size)},
                data=f.read(),
                timeout=120
            ).json()
        if not r2.get("success"):
            return False, f"FB Upload lỗi: {r2}"

        # Bước 3: Finish & Publish
        r3 = requests.post(
            f"https://graph.facebook.com/v20.0/{page_id}/video_reels",
            data={
                "upload_phase": "finish",
                "video_id": video_id,
                "video_state": "PUBLISHED",
                "description": caption,
                "access_token": token
            },
            timeout=60
        ).json()
        if not r3.get("success"):
            return False, f"FB Finish lỗi: {r3}"

        # Bước 4: Thả bình luận đầu tiên dẫn link
        if first_comment:
            time.sleep(3)
            requests.post(
                f"https://graph.facebook.com/v20.0/{video_id}/comments",
                data={"message": first_comment, "access_token": token},
                timeout=30
            )
        return True, f"Video ID: {video_id}"
    except Exception as e:
        return False, str(e)


def upload_public_video(video_path: str):
    """Upload file .mp4 lên máy chủ tệp trung gian HTTPS trực tiếp (Pomf -> qu.ax fallback) để Buffer tải về."""
    # Ưu tiên 1: pomf.lain.la (giữ nguyên đuôi .mp4 & trả về Content-Type: video/mp4)
    try:
        with open(video_path, "rb") as f:
            r = requests.post(
                "https://pomf.lain.la/upload.php",
                files={"files[]": (os.path.basename(video_path), f, "video/mp4")},
                timeout=90
            ).json()
        if r.get("success") and r.get("files"):
            url = r["files"][0]["url"]
            print(f"☁️ Đã tạo Public Video URL (Pomf): {url}")
            return url
    except Exception as e:
        print(f"⚠️ Pomf upload lỗi ({e}), chuyển sang qu.ax...")

    # Dự phòng 2: qu.ax
    try:
        with open(video_path, "rb") as f:
            r = requests.post(
                "https://qu.ax/upload.php",
                files={"files[]": (os.path.basename(video_path), f, "video/mp4")},
                timeout=90
            ).json()
        if r.get("success") and r.get("files"):
            url = r["files"][0]["url"]
            print(f"☁️ Đã tạo Public Video URL (qu.ax): {url}")
            return url
    except Exception as e:
        print(f"⚠️ qu.ax upload lỗi: {e}")

    return None


def upload_video_to_buffer(env_vars: dict, video_path: str):
    # Upload bytes directly to Buffer so social channels never fetch a preview page.
    token = env_vars.get("BUFFER_API_KEY", "").strip()
    organization_id = env_vars.get("BUFFER_ORGANIZATION_ID", "6aff01c55793de4c8c3b088e").strip()
    if not token:
        return None, "Thiếu BUFFER_API_KEY"
    if not organization_id:
        return None, "Thiếu BUFFER_ORGANIZATION_ID"
    import base64
    filename = os.path.basename(video_path)
    metadata = ",".join([
        "filename " + base64.b64encode(filename.encode()).decode(),
        "organizationId " + base64.b64encode(organization_id.encode()).decode(),
    ])
    try:
        with open(video_path, "rb") as video_file:
            response = requests.post(
                "https://uploads.buffer.com/uploads",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Tus-Resumable": "1.0.0",
                    "Content-Type": "application/offset+octet-stream",
                    "Upload-Length": str(os.path.getsize(video_path)),
                    "Upload-Metadata": metadata,
                },
                data=video_file,
                timeout=180,
            )
        if response.status_code not in (200, 201):
            return None, f"Buffer asset upload HTTP {response.status_code}: {response.text[:300]}"
        asset = response.json()
        if asset.get("status") not in (None, "ready"):
            return None, f"Buffer asset chưa sẵn sàng: {asset}"
        asset_id = asset.get("id")
        if not asset_id:
            return None, f"Buffer asset response thiếu id: {asset}"
        return asset_id, None
    except Exception as exc:
        return None, str(exc)


def asset_id_seen_in_posts(payload: dict, asset_id: str) -> bool:
    if not asset_id:
        return False
    edges = payload.get("data", {}).get("posts", {}).get("edges", [])
    return any(asset_id == asset.get("id") for edge in edges for asset in (edge.get("node", {}).get("assets") or []))

def buffer_asset_already_published(env_vars: dict, channel_id: str, asset_id: str):
    organization_id = env_vars.get("BUFFER_ORGANIZATION_ID", "6aff01c55793de4c8c3b088e").strip()
    query = """
    query ExistingPosts($organizationId: OrganizationId!, $channelIds: [ChannelId!]) {
      posts(first: 100, input: {organizationId: $organizationId, filter: {channelIds: $channelIds}}) {
        edges { node { assets { id } } }
      }
    }
    """
    try:
        response = requests.post(
            "https://api.buffer.com",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {env_vars.get('BUFFER_API_KEY', '')}"},
            json={"query": query, "variables": {"organizationId": organization_id, "channelIds": [channel_id]}},
            timeout=30,
        ).json()
        if response.get("errors"):
            return False, str(response["errors"])
        return asset_id_seen_in_posts(response, asset_id), None
    except Exception as exc:
        return False, str(exc)


def publish_buffer_video(env_vars: dict, channel_id: str, text: str, asset_id: str, platform: str, title: str = ""):
    token = env_vars.get("BUFFER_API_KEY")
    if not token:
        return False, "Thiếu BUFFER_API_KEY"

    already_seen, check_error = buffer_asset_already_published(env_vars, channel_id, asset_id)
    if check_error:
        return False, f"Không thể kiểm tra asset trùng trước khi đăng: {check_error}"
    if already_seen:
        return False, f"Bỏ qua asset đã từng đăng trên {platform}: {asset_id}"

    mutation = """
    mutation CreatePost($input: CreatePostInput!) {
      createPost(input: $input) {
        ... on PostActionSuccess {
          post {
            id
            status
          }
        }
        ... on MutationError {
          message
        }
      }
    }
    """

    metadata = {}
    if platform == "instagram":
        metadata = {"instagram": {"type": "reel", "shouldShareToFeed": True}}
    elif platform == "tiktok":
        metadata = {"tiktok": {"title": title[:90] if title else "Trại Cai Nghiện - Sự Tập Trung"}}
    elif platform == "youtube":
        metadata = {"youtube": {"title": title[:100], "categoryId": "27", "type": "short", "isAiGenerated": True, "madeForKids": False}}

    payload = {
        "query": mutation,
        "variables": {
            "input": {
                "channelId": channel_id,
                "text": text,
                "schedulingType": "automatic",
                "mode": "shareNow",
                "assets": [{"video": {"id": asset_id, "metadata": {"thumbnailOffset": 2000}}}],
                "metadata": metadata
            }
        }
    }

    try:
        resp = requests.post(
            "https://api.buffer.com",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
            json=payload,
            timeout=45
        ).json()
        res_node = resp.get("data", {}).get("createPost", {})
        if "post" in res_node:
            post = res_node["post"]
            status = post.get("status", "unknown")
            accepted = status in ("scheduled", "sending", "sent")
            return accepted, f"Buffer Post ID: {post['id']} ({status})"
        return False, str(res_node.get("message") or resp.get("errors") or resp)
    except Exception as e:
        return False, str(e)


def youtube_quota_hold(history: dict, now: datetime.datetime):
    """Buffer Free allows two YouTube Shorts per rolling 24 hours."""
    recent = []
    for run in history.get("runs", []):
        result = run.get("results", {}).get("yt") or {}
        if not result.get("ok") or "Buffer Post ID:" not in result.get("info", ""):
            continue
        try:
            posted_at = datetime.datetime.fromisoformat(result.get("published_at") or run["time"])
        except (KeyError, ValueError):
            continue
        age = (now - posted_at).total_seconds()
        if 0 <= age < 86400:
            recent.append(age)
    if len(recent) >= 2:
        return "SKIPPED_QUOTA: đã có 2 Shorts trong 24 giờ gần đây"
    if recent and min(recent) < 3 * 3600:
        return "SKIPPED_SPACING: video thử vừa đăng, chờ ít nhất 3 giờ"
    return None


def cleanup_old_videos(days: int = 7):
    if not os.path.exists(SHORTS_PUBLIC_DIR):
        return
    cutoff = time.time() - days * 86400
    for fn in os.listdir(SHORTS_PUBLIC_DIR):
        if fn.endswith(".mp4"):
            fp = os.path.join(SHORTS_PUBLIC_DIR, fn)
            if os.path.getmtime(fp) < cutoff:
                try:
                    os.remove(fp)
                except Exception:
                    pass


def send_telegram_summary(script_data, voice_key, duration, public_url, results):
    try:
        from telegram_reporter import send_to_hdqt_topic
        theme_label = THEME_POOLS[script_data["theme"]]["label"]
        voice_label = VOICES[voice_key]["label"]
        now_str = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")

        def buffer_result(result):
            if result[1].startswith("SKIPPED_"):
                return f"⏸️ Tạm hoãn ({result[1]})"
            if not result[0]:
                return f"🔴 Lỗi ({result[1]})"
            if "(sent)" in result[1]:
                return f"🟢 Đã đăng ({result[1]})"
            return f"🟡 Buffer đã tiếp nhận, chờ xác nhận đăng ({result[1]})"

        lines = [
            f"🎬 <b>BÁO CÁO XUẤT BẢN SHORT VIDEO 4 NỀN TẢNG</b> ({now_str})",
            "",
            f"📌 <b>Tiêu đề:</b> {script_data['title']}",
            f"🎨 <b>Chủ đề ảnh:</b> {theme_label}",
            f"🎙️ <b>Giọng đọc:</b> {voice_label} (1.05x)",
            f"⏱️ <b>Thời lượng:</b> {duration:.1f}s (Chuẩn 9:16 tĩnh sắc nét)",
            f"🔗 <b>File gốc:</b> {public_url}",
            "",
            "📡 <b>Kết quả phân phối 4 kênh:</b>",
            f"• 📘 <b>Facebook Reels:</b> {'🟢 Thành công' if results['fb'][0] else '🔴 Lỗi'} ({results['fb'][1]})",
            f"• 📸 <b>Instagram Reels:</b> {buffer_result(results['ig'])}",
            f"• 🎵 <b>TikTok (@traicainghienhn):</b> {buffer_result(results['tt'])}",
            f"• ▶️ <b>YouTube Shorts:</b> {buffer_result(results['yt'])}",
        ]
        send_to_hdqt_topic("\n".join(lines))
    except Exception as e:
        print(f"⚠️ Lỗi gửi báo cáo Telegram: {e}")


async def main():
    parser = argparse.ArgumentParser(description="Trại Cai Nghiện Short Video Autopilot")
    parser.add_argument("--slot", choices=["noon", "evening"], default=None, help="Ca chạy: noon (11:45 Nam) / evening (19:30 Nữ)")
    parser.add_argument("--voice", choices=["nam", "nu"], default=None, help="Ép giọng đọc nam hoặc nu")
    parser.add_argument("--theme", choices=list(THEME_POOLS.keys()), default=None, help="Ép nhóm chủ đề ảnh")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ dựng video, không đăng lên 4 nền tảng")
    args = parser.parse_args()

    env_vars = load_env()
    history = load_history()

    next_theme, voice_key = pick_theme_and_voice(history, slot=args.slot, force_voice=args.voice)
    if args.theme:
        next_theme = args.theme

    print("=" * 60)
    print(f"🎬 KHỞI CHẠY SHORT VIDEO AUTOPILOT")
    print(f"🎨 Chủ đề ảnh: {THEME_POOLS[next_theme]['label']}")
    print(f"🎙️ Giọng đọc: {VOICES[voice_key]['label']}")
    print("=" * 60)

    script_data = generate_script_with_gemini(env_vars, next_theme, history.get("used_titles", []))
    if not script_data:
        unused = [s for s in FALLBACK_SCRIPTS if s["title"] not in history.get("used_titles", [])]
        if not unused:
            try:
                from telegram_reporter import send_to_hdqt_topic
                send_to_hdqt_topic("⚠️ Video tự động tạm dừng: Gemini không tạo được kịch bản và kho kịch bản dự phòng đã dùng hết. Không đăng lại nội dung cũ.")
            except Exception:
                pass
            raise RuntimeError("Gemini unavailable and no unused fallback script remains")
        script_data = random.choice(unused).copy()
        script_data["theme"] = next_theme
        print(f"📜 Sử dụng kịch bản dự phòng: {script_data['title']}")

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"short_{ts}_{voice_key}.mp4"
    output_mp4 = os.path.join(SHORTS_PUBLIC_DIR, filename)
    public_url = f"{PUBLIC_BASE_URL}/{filename}"

    duration = await build_short_video(script_data, voice_key, output_mp4)
    size_mb = os.path.getsize(output_mp4) / (1024 * 1024)
    print(f"✅ Dựng video xong: {output_mp4} ({duration:.1f}s | {size_mb:.2f} MB)")

    if args.dry_run:
        print("🧪 Chế độ --dry-run: Bỏ qua bước đăng 4 nền tảng.")
        return

    results = {}
    from marketing_links import tracked_url
    quiz_url = "https://traicainghien.com/trac-nghiem"
    fb_comment = script_data["fb_comment"].replace(
        quiz_url, tracked_url(quiz_url, "facebook", "reel_first_comment"))
    print("📘 Đang đăng Facebook Reels...")
    results["fb"] = publish_facebook_reel(env_vars, output_mp4, script_data["fb_caption"], fb_comment)
    print("   ->", results["fb"])

    asset_id, asset_error = upload_video_to_buffer(env_vars, output_mp4)
    if asset_id:
        print(f"☁️ Đã upload video trực tiếp lên Buffer: {asset_id}")
        print("📸 Đang đăng Instagram Reels qua Buffer...")
        results["ig"] = publish_buffer_video(env_vars, INSTAGRAM_CHANNEL_ID, script_data["ig_caption"], asset_id, "instagram", script_data["title"])
        print("   ->", results["ig"])

        print("🎵 Đang đăng TikTok qua Buffer...")
        results["tt"] = publish_buffer_video(env_vars, TIKTOK_CHANNEL_ID, script_data["tiktok_caption"], asset_id, "tiktok", script_data["title"])
        print("   ->", results["tt"])
    else:
        results["ig"] = (False, f"Không upload được asset lên Buffer: {asset_error}")
        results["tt"] = (False, f"Không upload được asset lên Buffer: {asset_error}")

    youtube_key = env_vars.get("BUFFER_YOUTUBE_API_KEY", "").strip()
    youtube_org = env_vars.get("BUFFER_YOUTUBE_ORGANIZATION_ID", "").strip()
    quota_hold = youtube_quota_hold(history, datetime.datetime.now())
    if args.slot == "evening":
        results["yt"] = (False, "SKIPPED_PLAN: YouTube thử nghiệm 1 Short/ngày lúc 11:45")
    elif quota_hold:
        results["yt"] = (False, quota_hold)
    elif youtube_key and youtube_org:
        youtube_env = dict(env_vars, BUFFER_API_KEY=youtube_key, BUFFER_ORGANIZATION_ID=youtube_org)
        youtube_file = os.path.join(SHORTS_PUBLIC_DIR, "youtube_" + filename)
        try:
            await build_short_video(script_data, voice_key, youtube_file, compact_captions=True)
            youtube_asset, youtube_error = upload_video_to_buffer(youtube_env, youtube_file)
        except Exception as error:
            youtube_asset, youtube_error = None, f"YouTube render: {type(error).__name__}: {error}"
        if youtube_asset:
            from youtube_growth import youtube_description, youtube_title
            print("▶️ Đang đăng YouTube Shorts qua Buffer thứ hai...")
            results["yt"] = publish_buffer_video(
                youtube_env, YOUTUBE_CHANNEL_ID, youtube_description(script_data),
                youtube_asset, "youtube", youtube_title(script_data))
        else:
            results["yt"] = (False, f"Không upload được asset YouTube: {youtube_error}")
    else:
        results["yt"] = (False, "Thiếu BUFFER_YOUTUBE_API_KEY hoặc BUFFER_YOUTUBE_ORGANIZATION_ID")

    # Cập nhật lịch sử & dọn file cũ
    history.setdefault("used_titles", []).append(script_data["title"])
    history["used_titles"] = history["used_titles"][-60:]
    history["last_theme"] = next_theme
    history["last_voice"] = voice_key
    history.setdefault("runs", []).append({
        "time": datetime.datetime.now().isoformat(),
        "title": script_data["title"],
        "theme": next_theme,
        "voice": voice_key,
        "file": filename,
        "results": {k: {"ok": v[0], "info": v[1], **({"published_at": datetime.datetime.now().isoformat()} if k == "yt" and v[0] else {})} for k, v in results.items()}
    })
    history["runs"] = history["runs"][-40:]
    save_history(history)
    cleanup_old_videos(days=7)

    send_telegram_summary(script_data, voice_key, duration, public_url, results)
    failures = [channel for channel, result in results.items()
                if not result[0] and not result[1].startswith("SKIPPED_")]
    if failures:
        print(f"⚠️ SHORT VIDEO CHƯA HOÀN TẤT: lỗi ở {', '.join(failures)}")
        raise SystemExit(1)
    if results["yt"][1].startswith("SKIPPED_"):
        print("⏸️ Facebook/Instagram/TikTok đã xử lý; YouTube Shorts tạm hoãn theo giới hạn đăng.")
    elif any("(sending)" in results[channel][1] for channel in ("ig", "tt", "yt")):
        print("🟡 Buffer đã tiếp nhận video; đang chờ xác nhận trạng thái sent.")
    else:
        print("✅ SHORT VIDEO ĐÃ HOÀN TẤT TRÊN 4 KÊNH.")


if __name__ == "__main__":
    asyncio.run(main())
