import os
import sys
import json
import hashlib
import argparse
import random
import requests
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from task_notifier import notify_task_success, notify_task_error
except (ImportError, RuntimeError) as notifier_error:
    print(f'[Autopilot] Task notifier unavailable: {notifier_error}', file=sys.stderr)
    def notify_task_success(*args, **kwargs): pass
    def notify_task_error(*args, **kwargs): pass

from buffer_config import BUFFER_TOKEN
from social_image_asset import render_social_card, upload_image_to_buffer, send_image_supply_alert, send_admin_message
INSTAGRAM_CHANNEL_ID = "6aff03ffece6dfde5f1f28e5"
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instagram_history.json")

# Kho ảnh Cinematic Conceptual chất lượng cao cho Instagram (Ảnh vuông hoặc dọc 4:5 / 16:9 sắc nét)
INSTA_IMAGE_POOL = [
    "https://images.unsplash.com/photo-1518241353330-0f7941c2d9b5?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1508672019048-805b876b67e2?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1506744038136-46273834b3fb?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1528715471579-d1bcf0ba5e83?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1516541196182-6bdb0516ed27?w=1200&auto=format&fit=crop&q=85"
]

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {"posts": []}

def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

def get_image_hash(image_url):
    try:
        r = requests.get(image_url, timeout=10)
        if r.status_code == 200:
            return hashlib.md5(r.content).hexdigest()
    except Exception as e:
        print(f"[Hash Error] {e}")
    return ""

def pick_unique_image(history):
    used_urls = set(p.get("image_url") for p in history.get("posts", []) if p.get("image_url"))
    used_hashes = set(p.get("image_hash") for p in history.get("posts", []) if p.get("image_hash"))

    shuffled_pool = list(INSTA_IMAGE_POOL)
    try:
        curated = json.loads((Path(ROOT_DIR) / 'scripts/curated_cinematic_pool.json').read_text(encoding='utf-8'))
        website = json.loads((Path(ROOT_DIR) / 'scripts/used_curated_images.json').read_text(encoding='utf-8'))
        threads = json.loads((Path(ROOT_DIR) / 'scripts/threads_history.json').read_text(encoding='utf-8'))
        blocked_ids = {item.get('unsplash_id') for item in website.get('records', [])}
        blocked_urls = {post.get('image_url', '').split('?')[0] for post in threads.get('posts', []) if post.get('image_url')}
        for item in curated.get('verified_pool', []):
            url = item.get('url')
            if url and item.get('unsplash_id') not in blocked_ids and url.split('?')[0] not in blocked_urls:
                shuffled_pool.append(url)
    except (OSError, ValueError, TypeError) as pool_error:
        print(f'[Autopilot] Curated image pool unavailable: {pool_error}', file=sys.stderr)
    random.shuffle(shuffled_pool)

    for url in shuffled_pool:
        base_url = url.split("?")[0]
        if any(base_url in u for u in used_urls if u):
            continue
        h = get_image_hash(url)
        if not h or h in used_hashes:
            continue
        return url, h
    return None, None

def make_original_card(text, target_date):
    image_bytes = render_social_card(text, "instagram", target_date)
    image_hash = hashlib.md5(image_bytes).hexdigest()
    asset = upload_image_to_buffer(
        image_bytes, BUFFER_TOKEN, f"tcn-instagram-{target_date.isoformat()}-{image_hash[:12]}.jpg"
    )
    return {"image": {"id": asset["id"]}}, asset.get("source", ""), image_hash


def schedule_instagram_post(text, due_at, image_asset, max_retries=3, history=None, target_date=None):
    if history is None:
        history = load_history()
    final_url = ""
    final_hash = ""
    mutation = """
    mutation CreatePost($input: CreatePostInput!) {
      createPost(input: $input) {
        ... on PostActionSuccess {
          post {
            id
            status
            dueAt
          }
        }
        ... on MutationError {
          message
        }
      }
    }
    """

    variables = {
        "input": {
            "channelId": INSTAGRAM_CHANNEL_ID,
            "text": text,
            "schedulingType": "automatic",
            "mode": "customScheduled",
            "dueAt": due_at,
            "assets": [
                {
                    "image": image_asset["image"]
                }
            ],
            "metadata": {
                "instagram": {
                    "type": "post",
                    "shouldShareToFeed": True
                }
            }
        }
    }

    headers = {
        "Authorization": f"Bearer {BUFFER_TOKEN}",
        "Content-Type": "application/json"
    }

    for attempt in range(1, max_retries + 1):
        try:
            r = requests.post("https://api.buffer.com", headers=headers, json={"query": mutation, "variables": variables}, timeout=25)
            data = r.json()
            post_res = data.get("data", {}).get("createPost", {})
            if "post" in post_res:
                pid = post_res["post"]["id"]
                return pid, None, variables["input"]["assets"][0], final_url, final_hash
            else:
                err = post_res.get("message") or data.get("errors")
                err_str = str(err).lower()
                print(f"   [Attempt {attempt}/{max_retries}] Lỗi Buffer Instagram: {err}")

                # --- CƠ CHẾ TỰ ĐỘNG CHẨN ĐOÁN & SỬA LỖI (AUTONOMOUS SELF-HEALING) ---
                if "image" in err_str or "asset" in err_str or "media" in err_str or "aspect" in err_str:
                    print("   🔄 [INSTAGRAM] Ảnh URL lỗi; tạo ảnh độc bản và upload file trực tiếp...")
                    if target_date and "id" not in variables["input"]["assets"][0]["image"]:
                        try:
                            new_asset, final_url, final_hash = make_original_card(text, target_date)
                            variables["input"]["assets"] = [new_asset]
                            continue
                        except Exception as image_error:
                            print(f"   [CARD ERROR] {image_error}", file=sys.stderr)

                elif "already" in err_str or "duplicate" in err_str:
                    print("   🔄 [TỰ SỬA LỖI INSTAGRAM] Buffer báo trùng bài. Đang thêm biến thể định danh...")
                    text = text + f"\n\n(Trại Cai Nghiện • Lời nhắc ngày {datetime.now().strftime('%d/%m')})"
                    variables["input"]["text"] = text
                    import time
                    time.sleep(2)
                    continue
        except Exception as e:
            print(f"   [Attempt {attempt}/{max_retries}] Exception: {e}")

        if attempt < max_retries:
            import time
            time.sleep(attempt * 5)

    return None, "Vượt quá số lần thử lại tối đa", None, final_url, final_hash

INSTA_POSTS_MATRIX = [
    {
        "title": "BẠN KHÔNG CẦN PHẢI KIỂM SOÁT MỌI THỨ 🌿",
        "caption": """BẠN KHÔNG CẦN PHẢI KIỂM SOÁT MỌI THỨ. 🌿

Đôi khi, điều dũng cảm nhất bạn có thể làm không phải là gồng mình lên chống chọi, mà chỉ đơn giản là buông tay, pha một tách trà nóng và lắng nghe tiếng mưa rơi ngoài ô cửa sổ.

Chúng ta thường tự dằn vặt mình vì những kế hoạch dang dở, những thói quen chưa hoàn hảo, hay những cơn xao nhãng trót lỡ trượt chân. Nhưng theo tinh thần Wabi Sabi của người Nhật: Cuộc sống vốn dĩ bất toàn, và chính sự bất toàn đó mới là vẻ đẹp chân thật nhất của con người.

Tối nay, hãy tha thứ cho sự vụng về của ngày hôm nay. Ngày mai, chúng ta lại bắt đầu tốt hơn 1%. 🕯️

---
🌿 Đo mức độ Dopamine & Nhận diện thói quen xao nhãng của bạn tại link ở bio @traicainghienvn nhé!

#traicainghien #wabisabi #buongbo #binhyen #thoilamviec #chualanh #songcochudich #tamlyhoc #sutaptrung"""
    },
    {
        "title": "VÌ SAO CÀNG GỒNG KỶ LUẬT, BẠN CÀNG NHANH KIỆT SỨC? 💡",
        "caption": """VÌ SAO CÀNG GỒNG KỶ LUẬT, BẠN CÀNG NHANH KIỆT SỨC? 💡

Khoa học thần kinh đã chứng minh: Ý chí (Willpower) là một nguồn tài nguyên hữu hạn trong não bộ. Mỗi lần bạn phải gồng mình để "cưỡng lại chiếc điện thoại đang rung", bạn đã tiêu tốn một phần năng lượng sinh học quý giá.

Người làm việc sâu giỏi không phải vì họ có ý chí thép phi thường. Bí quyết của họ là: THIẾT KẾ MÔI TRƯỜNG để sự xao nhãng không có cơ hội xảy ra:
1. Ném điện thoại sang phòng khác trước khi làm việc.
2. Dùng công cụ chặn web triệt để, không cho não bộ có cơ hội đắn đo.
3. Chia nhỏ ca làm việc 90 phút (Nhịp sinh học Ultradian).

Ngừng tự sỉ vả bản thân là "thiếu kỷ luật". Hãy học cách thiết kế môi trường thông minh hơn ý chí. 🌿

---
🌿 Đo mức độ Mất Tập Trung & Tải Cẩm nang Deep Work tại link bio @traicainghienvn nhé!

#traicainghien #deepwork #taptrungsau #kyluatkhonggong #hoichungsuongmunao #songcochudich #sutaptrung #thietkethoiquen"""
    },
    {
        "title": "CHIẾC BẪY CỦA SỰ TIỆN NGHI THỜI SỐ 🌿",
        "caption": """CHIẾC BẪY CỦA SỰ TIỆN NGHI THỜI SỐ 🌿

Trong cuốn 'Bẫy Tiện Nghi' (The Comfort Crisis), Michael Easter chỉ ra rằng: Con người nghiện kích thích ngắn vì chúng ta sợ cảm giác buồn chán và sự khó chịu lành mạnh.

Chỉ cần 3 giây yên ắng ở thang máy hay đèn đỏ, tay bạn đã tự động với lấy smartphone. Nhưng chính những khoảng lặng không kích thích đó lại là mảnh đất màu mỡ nhất để não bộ thanh lọc thông tin và tái lập lại thụ thể Dopamine D2.

Tối nay, hãy thử cho phép mình ngồi yên 10 phút trước khi ngủ mà không cần bất kỳ chiếc màn hình nào. Sự bình an thực sự luôn nằm ở phía sau sự tĩnh lặng 🕯️

---
🌿 Làm trắc nghiệm nhận diện mức độ nghiện xao nhãng tại link bio @traicainghienvn nhé!

#traicainghien #thecomfortcrisis #dopaminereset #chualanh #songcochudich #sutaptrung #tinhlang"""
    }
]

def run_instagram_autopilot(target_date=None):
    if target_date is None:
        now_vn = datetime.now(timezone(timedelta(hours=7)))
        target_date = now_vn.date()
        # Khung giờ phát sóng Instagram là 20:30 tối
        if now_vn.hour >= 20:
            target_date = target_date + timedelta(days=1)

    date_str = target_date.strftime("%d/%m")
    # 20:30 VN = 13:30 UTC
    due_at = f"{target_date.strftime('%Y-%m-%d')}T13:30:00.000Z"
    if datetime.fromisoformat(due_at.replace("Z", "+00:00")) <= datetime.now(timezone.utc):
        print(f"⏭️ Bỏ qua {date_str}: lịch 20:30 đã qua.")
        return

    print(f"==================================================")
    print(f"📸 TRẠI CAI NGHIỆN - INSTAGRAM AUTOPILOT ENGINE")
    print(f"📅 Mục tiêu lên lịch: 20:30 Tối {date_str} ({due_at})")
    print(f"==================================================")

    history = load_history()
    already_scheduled = [p.get("due_at", "") for p in history.get("posts", []) if target_date.strftime("%Y-%m-%d") in p.get("due_at", "")]
    if already_scheduled:
        print(f"⏭️ Ngày {date_str} đã có bài Instagram được lên lịch. Bỏ qua để tránh trùng lặp.")
        return

    # Chọn bài từ ma trận
    idx = target_date.toordinal() % len(INSTA_POSTS_MATRIX)
    selected_post = INSTA_POSTS_MATRIX[idx]
    img_url, img_hash = pick_unique_image(history)
    try:
        if img_url:
            image_asset = {"image": {"url": img_url}}
        else:
            print("📦 Kho ảnh biên tập đã hết; tạo ảnh mới cho bài hiện tại.")
            image_asset, img_url, img_hash = make_original_card(selected_post["caption"], target_date)
    except Exception as image_error:
        print(f"❌ Không thể cấp ảnh mới: {image_error}", file=sys.stderr)
        send_image_supply_alert("Instagram", str(image_error))
        notify_task_error(
            task_name="Instagram image supply", channel="Instagram",
            error_msg=str(image_error),
        )
        return

    print(f"⏳ Đang lên lịch Instagram cho {date_str} lúc 20:30 VN...")
    print(f"   🖼️ Ảnh độc bản: {img_url[:60]}... | Hash: {img_hash[:8]}")
    print(f"   📝 Chủ đề: {selected_post['title']}")

    pid, err, used_asset, fallback_url, fallback_hash = schedule_instagram_post(
        selected_post["caption"], due_at, image_asset, history=history, target_date=target_date
    )
    if pid:
        if fallback_hash:
            img_url, img_hash = fallback_url, fallback_hash
        print(f"   ✅ Lên lịch Instagram thành công! Post ID: {pid}")
        history.setdefault("posts", []).append({
            "post_id": pid,
            "slot": f"20:30 (Tối {date_str})",
            "due_at": due_at,
            "title": selected_post["title"],
            "image_url": img_url,
            "image_hash": img_hash,
            "scheduled_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        save_history(history)

        notify_task_success(
            task_name=f"Lên lịch Instagram tự động ngày {target_date.strftime('%d/%m/%Y')}",
            channel="Instagram (@traicainghienvn)",
            time_str=datetime.now().strftime("%H:%M (%d/%m/%Y)"),
            post_url="https://www.instagram.com/traicainghienvn",
            title=f"Đã lên lịch thành công bài viết Instagram: {selected_post['title']}",
            extra_info=f"Khung giờ phát sóng: 20:30 Tối {date_str}\nBuffer Post ID: {pid}\nẢnh độc bản: MD5 {img_hash[:8]}..."
        )
    else:
        print(f"   ❌ Lên lịch Instagram thất bại: {err}")
        send_image_supply_alert("Instagram", f"Lên lịch thất bại: {err}")

def run_watchdog():
    now_vn = datetime.now(timezone(timedelta(hours=7)))
    today_str = now_vn.strftime("%d/%m")
    history = load_history()
    today_posts = [p for p in history.get("posts", []) if now_vn.strftime("%Y-%m-%d") in p.get("due_at", "")]
    print(f"🐕 [INSTAGRAM WATCHDOG] Kiểm tra hàng đợi ngày hôm nay ({today_str})...")
    if len(today_posts) >= 1:
        print(f"✅ [INSTAGRAM WATCHDOG OK] Đã có bài viết cho tối nay (20:30 {today_str}). Hệ thống ổn định!")
        return True
    else:
        print(f"⚠️ [INSTAGRAM WATCHDOG CẢNH BÁO] Chưa có bài viết cho tối nay ({today_str})! Đang kích hoạt NẠP BÙ KHẨN CẤP...")
        target = now_vn.date() if (now_vn.hour, now_vn.minute) < (20, 30) else now_vn.date() + timedelta(days=1)
        run_instagram_autopilot(target_date=target)
        return False


def prepare_week(start_date):
    """Attach seven days of images to scheduled posts before the week starts."""
    dates = [start_date + timedelta(days=offset) for offset in range(7)]
    for target in dates:
        run_instagram_autopilot(target_date=target)
    history = load_history().get("posts", [])
    ready = sum(
        any(target.isoformat() in post.get("due_at", "") and post.get("image_hash") for post in history)
        for target in dates
    )
    summary = f"Instagram: {ready}/7 ngày đã có ảnh và bài trong Buffer ({dates[0]}–{dates[-1]})."
    send_admin_message(("✅ " if ready == 7 else "⚠️ ") + summary)
    print(summary)
    return ready == 7

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", type=str, help="Target date YYYY-MM-DD")
    parser.add_argument("--watchdog", action="store_true", help="Chạy chế độ chó canh phòng kiểm tra & bù giờ")
    parser.add_argument("--prepare-week", action="store_true", help="Chuẩn bị và lên lịch đủ 7 ngày")
    parser.add_argument("--start", type=str, help="Ngày bắt đầu tuần YYYY-MM-DD")
    args = parser.parse_args()

    if args.watchdog:
        run_watchdog()
    elif args.prepare_week or (not args.date and datetime.now(timezone(timedelta(hours=7))).weekday() == 6):
        start = datetime.strptime(args.start, "%Y-%m-%d").date() if args.start else datetime.now(timezone(timedelta(hours=7))).date()
        instagram_ok = prepare_week(start)
        from weekly_web_image_stock import prepare_week as prepare_web_week
        prepare_web_week(start)
        if not instagram_ok:
            raise SystemExit(1)
    else:
        t_date = None
        if args.date:
            t_date = datetime.strptime(args.date, "%Y-%m-%d").date()
        run_instagram_autopilot(t_date)
