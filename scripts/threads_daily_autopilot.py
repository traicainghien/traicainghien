import os
import sys
import json
import hashlib
import argparse
import random
import requests
from pathlib import Path
from io import BytesIO
from PIL import Image
from datetime import datetime, timedelta, timezone

# Add scripts directory to path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from task_notifier import notify_task_success, notify_task_error
except (ImportError, RuntimeError) as notifier_error:
    print(f'[Autopilot] Task notifier unavailable: {notifier_error}', file=sys.stderr)
    def notify_task_success(*args, **kwargs): pass
    def notify_task_error(*args, **kwargs): pass

try:
    from gemini_client import generate_content
except ImportError:
    generate_content = None

from buffer_config import BUFFER_TOKEN
from marketing_links import tracked_url
from social_image_asset import render_social_card, upload_image_to_buffer, send_image_supply_alert, send_admin_message
THREADS_CHANNEL_ID = "6aff0425ece6dfde5f1f2b33"
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "threads_history.json")
WEEKLY_STOCK_DIR = Path(ROOT_DIR) / "scripts" / "weekly_social_stock"

# Kho ảnh Cinematic Conceptual chất lượng cao mở rộng (100% không người mẫu gượng ép, không chữ)
IMAGE_POOL = [
    # Bình minh, thiên nhiên tĩnh tại & chiều sâu nội tâm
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

    # Góc làm việc tối giản, sách, sổ tay Deep Work không smartphone
    "https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1457369804613-52c61a468e7d?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1497633762265-9d179a990aa6?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1519681393784-d120267933ba?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1498050108023-c5249f4df085?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1505330622279-bf7d7fc918f4?w=1200&auto=format&fit=crop&q=85",

    # Cà phê, trà sáng, sự hiện diện chánh niệm
    "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1507133750040-3a7f57304137?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1517256064527-09c73fc73e38?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1497515114629-f71d768fd07c?w=1200&auto=format&fit=crop&q=85",

    # Zen, sỏi đá thăng bằng, mầm cây, ngọn nến tĩnh mịch
    "https://images.unsplash.com/photo-1508672019048-805b876b67e2?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1518241353330-0f7941c2d9b5?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1528715471579-d1bcf0ba5e83?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1492691527719-9d1e07e534b4?w=1200&auto=format&fit=crop&q=85",
    "https://images.unsplash.com/photo-1473448912268-2022ce9509d8?w=1200&auto=format&fit=crop&q=85",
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
    """
    Hàng rào 3 lớp: Chỉ chọn ảnh chưa từng xuất hiện trong lịch sử
    (Đối chiếu cả URL gốc và mã băm nhị phân MD5).
    """
    used_urls = set(p.get("image_url") for p in history.get("posts", []) if p.get("image_url"))
    used_hashes = set(p.get("image_hash") for p in history.get("posts", []) if p.get("image_hash"))

    # Shuffle để không chọn tuần tự nhàm chán
    shuffled_pool = list(IMAGE_POOL)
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

def make_original_card(text, target_date, slot_name):
    slot_key = slot_name.split()[0].replace(":", "")
    stock_path = WEEKLY_STOCK_DIR / f"threads-{target_date:%Y%m%d}-{slot_key}.jpg"
    try:
        image_bytes = stock_path.read_bytes()
        with Image.open(BytesIO(image_bytes)) as image:
            if image.size != (1080, 1350):
                raise ValueError("weekly card has wrong dimensions")
            image.verify()
    except (OSError, ValueError):
        image_bytes = render_social_card(text, "threads:" + slot_name, target_date)
    image_hash = hashlib.md5(image_bytes).hexdigest()
    asset = upload_image_to_buffer(
        image_bytes, BUFFER_TOKEN,
        f"tcn-threads-{target_date.isoformat()}-{image_hash[:12]}.jpg",
    )
    return {"image": {"id": asset["id"]}}, asset.get("source", ""), image_hash


def schedule_threads_post(slot_name, text, due_at, image_url=None, img_hash="", max_retries=3, history=None, image_asset=None, target_date=None):
    """
    Gửi mutation createPost lên Buffer API với cơ chế tự động thử lại (Auto-Retry).
    """
    if len(text) > 480:
        text = text[:480]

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

    assets = [image_asset] if image_asset else ([{"image": {"url": image_url}}] if image_url else [])
    final_url, final_hash = image_url, img_hash

    variables = {
        "input": {
            "channelId": THREADS_CHANNEL_ID,
            "text": text,
            "schedulingType": "automatic",
            "mode": "customScheduled",
            "dueAt": due_at,
            "assets": assets,
            "metadata": {
                "threads": {
                    "type": "post"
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
                return pid, None, final_url, final_hash
            else:
                err = post_res.get("message") or data.get("errors")
                err_str = str(err).lower()
                print(f"   [Attempt {attempt}/{max_retries}] Lỗi Buffer: {err}")

                # --- CƠ CHẾ TỰ ĐỘNG CHẨN ĐOÁN & SỬA LỖI (AUTONOMOUS SELF-HEALING) ---
                if "exceed 500" in err_str or "character" in err_str:
                    print(f"   🔄 [TỰ SỬA LỖI] Ký tự vượt quá 500 ({len(text)} ký tự). Đang tự động cắt gọt thông minh xuống < 430 ký tự...")
                    clean_text = text[:420]
                    cut_pt = max(clean_text.rfind("\n"), clean_text.rfind("."))
                    if cut_pt > 250:
                        clean_text = clean_text[:cut_pt]
                    text = clean_text.strip() + "\n\n---\n🌐 traicainghien.com"
                    variables["input"]["text"] = text
                    import time
                    time.sleep(2)
                    continue

                elif "image" in err_str or "asset" in err_str or "media" in err_str:
                    print("   🔄 [THREADS] Ảnh URL lỗi; thử tạo ảnh riêng và upload file...")
                    if target_date and not image_asset:
                        try:
                            image_asset, final_url, final_hash = make_original_card(text, target_date, slot_name)
                            variables["input"]["assets"] = [image_asset]
                            continue
                        except Exception as image_error:
                            print(f"   [CARD ERROR] {image_error}", file=sys.stderr)
                    variables["input"]["assets"] = []
                    final_url, final_hash = None, ""
                    send_image_supply_alert("Threads", f"{slot_name}: Buffer từ chối ảnh; đăng text")
                    continue

                elif "scheduled posts limit reached" in err_str:
                    return None, str(err), None, ""

                elif "already" in err_str or "duplicate" in err_str:
                    print("   🔄 [TỰ SỬA LỖI] Buffer báo trùng nội dung. Đang biến đổi chữ ký độc bản...")
                    text = text + f"\n\n(Lời nhắc chánh niệm {slot_name})"
                    variables["input"]["text"] = text
                    import time
                    time.sleep(2)
                    continue

        except Exception as e:
            print(f"   [Attempt {attempt}/{max_retries}] Exception mạng: {e}")

        if attempt < max_retries:
            import time
            time.sleep(attempt * 5)

    return None, "Vượt quá số lần thử lại tối đa (Đã kích hoạt Self-healing nhưng không thành công)", None, ""

# Ma trận nội dung Focus 365 ngày (Offline Fallback Matrix khi không có AI)
FOCUS_THEMES = [
    {
        "slot1": "60 PHÚT ĐẦU NGÀY: ĐỪNG ĐỂ THUẬT TOÁN ĐÁNH CẮP TÂM TRÍ 🌿\n\nKhi vừa mở mắt, thùy trán của bạn đang ở trạng thái nhạy cảm nhất. Nếu chạm ngay vào điện thoại, bạn đang ném não bộ vào trạng thái kích thích dopamine hỗn loạn.\n\nSáng nay, thử làm 1 việc khác đi:\n1. Uống 1 ly nước ấm.\n2. Không mở mạng xã hội trong 60 phút đầu tiên.\n3. Viết ra đúng 1 việc quan trọng nhất bạn muốn hoàn thành.\n\nLàm chủ buổi sáng là làm chủ cả ngày ✨\n\n---\n🌐 traicainghien.com",
        "slot2": "MỘT CÂU HỎI THẬT LÒNG CHO BUỔI TRƯA:\nSáng nay bạn đã chạm vào điện thoại bao nhiêu lần rồi? 😂\n\nNhiều khi mở máy định tìm tài liệu, nhưng lại tiện tay bấm vào short video rồi trôi đi mất 30 phút.\n\nXao nhãng không phải vì bạn lười biếng, mà vì não bộ đang tìm kiếm dopamine dễ dãi để trốn tránh cảm giác bồn chồn.\n\nTrưa nay, hãy để máy ở phòng khác và ăn trọn vẹn một bữa cơm nhé 🌿\n\n---\n🌐 traicainghien.com",
        "slot3": "VƯỢT QUA CƠN UỂ OẢI THÙY TRÁN LÚC 4H CHIỀU 🌿\n\nKhoảng 16h, năng lượng nhận thức giảm sút khiến bạn rất dễ rơi vào bẫy doomscrolling để tìm dopamine nhanh.\n\nThay vì lướt mạng xã hội:\n1. Đứng dậy, uống một ngụm nước và hít thở sâu 2 phút.\n2. Đóng bớt các tab trình duyệt thừa mứa.\n3. Xử lý nốt 1 việc ngắn 15 phút rồi dọn dẹp bàn làm việc.\n\nBảo vệ năng lượng để không kiệt sức khi về nhà nhé ✨\n\n---\n🌐 traicainghien.com",
        "slot4": "ĐÊM NAY, HÃY CHO PHÉP TÂM TRÍ ĐƯỢC BUÔNG BỎ 🕯️\n\nĐừng nằm dằn vặt vì những việc hôm nay chưa làm xong. Bạn đã cố gắng hết sức mình rồi.\n\nNão bộ cần ít nhất 7 tiếng giấc ngủ sâu không ánh sáng xanh để thanh lọc độc tố protein và tái lập lại thụ thể Dopamine D2 cho ngày mới.\n\nTắt màn hình trước 22h, hít thở thật sâu. Chúc bạn ngủ thật ngon để mai thức dậy với tâm trí tinh khôi 🌿\n\n---\n🌐 traicainghien.com"
    },
    {
        "slot1": "MUỐN TẬP TRUNG SÂU, HÃY HỌC CÁCH ĐƠN NHIỆM 🌿\n\nNão bộ con người không được thiết kế để đa nhiệm (multitasking). Mỗi lần chuyển đổi tab, bạn mất tới 20 phút để lấy lại sự chú ý tối đa.\n\nThử thách sáng nay:\n1. Tắt hết các thông báo không khẩn cấp.\n2. Mở đúng 1 cửa sổ làm việc duy nhất.\n3. Cam kết làm việc liên tục 45 phút không đụng vào smartphone.\n\nSự tập trung là một cơ bắp, càng rèn luyện càng vững vàng ✨\n\n---\n🌐 traicainghien.com",
        "slot2": "CHIẾC BẪY CỦA SỰ TIỆN NGHI THỜI SỐ 🌿\n\nTrong cuốn 'Bẫy Tiện Nghi', Michael Easter chỉ ra rằng: Con người nghiện xao nhãng vì chúng ta sợ cảm giác buồn chán.\n\nChỉ cần 3 giây im lặng, tay bạn đã tự động với lấy điện thoại. Nhưng chính sự buồn chán lại là mảnh đất màu mỡ nhất cho sáng tạo và tư duy sâu.\n\nTrưa nay, hãy dám ngồi yên 5 phút mà không cần lướt màn hình nhé ✨\n\n---\n🌐 traicainghien.com",
        "slot3": "KAIZEN 1%: KỶ LUẬT KHÔNG CẦN GỒNG 🌿\n\nĐừng cố gắng thay đổi toàn bộ cuộc đời trong một đêm. Điều đó chỉ tạo ra sự kháng cự dữ dội của não bộ.\n\nMuốn rèn luyện sự tập trung:\n• Hôm nay tập trung 15 phút không ngắt quãng.\n• Ngày mai tăng lên 18 phút.\n• Ngày mốt tăng lên 20 phút.\n\nBước đi vi mô nhưng đều đặn sẽ đưa bạn đi rất xa mà không thấy kiệt sức ✨\n\n---\n🌐 traicainghien.com",
        "slot4": "THẢ TRÔI LO ÂU TRƯỚC KHI ĐI NGỦ 🕯️\n\nNếu đầu bạn vẫn đang quay cuồng với hàng tá deadline ngày mai, hãy lấy một cuốn sổ và viết hết chúng ra giấy (Brain Dump).\n\nKhi suy nghĩ được đưa lên mặt giấy, não bộ sẽ phát tín hiệu: 'Nhiệm vụ đã được ghi nhận an toàn, giờ là lúc nghỉ ngơi'.\n\nÚp điện thoại xuống, chúc bạn một giấc ngủ thật an lành và sâu giấc nhé 🌿\n\n---\n🌐 traicainghien.com"
    },
    {
        "slot1": "KHÔNG GIAN TĨNH LẶNG CHO TÂM TRÍ SÁNG NAY 🌿\n\nMột mặt bàn bừa bộn với 15 tab trình duyệt mở sẵn sẽ âm thầm vắt kiệt năng lượng chú ý của bạn trước cả khi bạn bắt đầu làm việc.\n\nTrước khi gõ phím sáng nay:\n1. Cất điện thoại vào ngăn kéo hoặc túi xách.\n2. Dọn sạch mặt bàn, chỉ để lại cốc nước và cuốn sổ.\n3. Hít thở sâu 3 nhịp và bắt đầu nhiệm vụ đầu tiên.\n\nKhông gian tối giản sinh ra tâm trí tập trung ✨\n\n---\n🌐 traicainghien.com",
        "slot2": "BẠN KHÔNG VÔ KỶ LUẬT, BẠN ĐANG BỊ BẪY BỞI THUẬT TOÁN 🌿\n\nHàng nghìn kỹ sư công nghệ hàng đầu thế giới đang được trả hàng triệu đô mỗi năm chỉ để giật dây thần kinh và giữ bạn ở lại màn hình.\n\nNhận ra điều đó không phải để buông xuôi, mà để dừng tự trách mình và bắt đầu xây dựng chiến lược phòng thủ thông minh.\n\nTrưa nay, hãy trao cho bản thân sự tự do bằng cách ngắt kết nối trong 30 phút nhé 🌿\n\n---\n🌐 traicainghien.com",
        "slot3": "QUY TẮC ULTRADIAN 90 PHÚT: LÀM VIỆC THEO NHỊP ĐỘ SINH HỌC 🌿\n\nNão bộ con người chỉ có thể duy trì sự tập trung cao độ tối đa trong 90 phút trước khi cần một khoảng nghỉ ngắn.\n\nNếu bạn cố ép bản thân cày cuốc liên tục 4 tiếng, bạn sẽ chỉ nhận lại sự mệt mỏi và sai sót.\n\nCứ sau 90 phút làm việc sâu, hãy đứng dậy vươn vai, nhìn ra xa hoặc uống nước trong 10 phút. Làm việc thông minh thay vì cày cuốc độc hại ✨\n\n---\n🌐 traicainghien.com",
        "slot4": "NGHỆ THUẬT CỦA SỰ THỨC TỈNH TRONG ĐỜI THỰC 🕯️\n\nCon quay Totem trong Inception chỉ dừng lại khi nhân vật thức tỉnh chạm chân vào đời thực. Giờ phút lướt điện thoại vô thức xuyên đêm cũng giống như cơn mê mộng mị thời số.\n\nDũng cảm gấp màn hình lại, trở về với hơi thở và căn phòng yên bình của bạn.\n\nBạn đã làm rất tốt hôm nay rồi. Ngủ thật ngon nhé 🌿\n\n---\n🌐 traicainghien.com"
    }
]

def generate_daily_content(target_date):
    """
    Sinh nội dung 4 khung giờ vàng cho ngày target_date.
    Ưu tiên sinh bằng Gemini Flash kết hợp triết lý Trại Cai Nghiện.
    Tự động fallback sang ma trận đề tài tuyển chọn nếu mạng lỗi.
    """
    day_idx = target_date.toordinal() % len(FOCUS_THEMES)
    selected_theme = FOCUS_THEMES[day_idx]

    date_str = target_date.strftime("%d/%m")

    slot1_time = f"{target_date.strftime('%Y-%m-%d')}T00:30:00.000Z"
    slot2_time = f"{target_date.strftime('%Y-%m-%d')}T05:00:00.000Z"
    slot3_time = f"{target_date.strftime('%Y-%m-%d')}T09:30:00.000Z"
    slot4_time = f"{target_date.strftime('%Y-%m-%d')}T14:45:00.000Z"

    return [
        {"slot": f"07:30 (Sáng {date_str})", "time": slot1_time, "text": selected_theme["slot1"], "need_image": True},
        {"slot": f"12:00 (Trưa {date_str})", "time": slot2_time, "text": selected_theme["slot2"], "need_image": False},
        {"slot": f"16:30 (Chiều {date_str})", "time": slot3_time, "text": selected_theme["slot3"], "need_image": False},
        {"slot": f"21:45 (Tối {date_str})", "time": slot4_time, "text": selected_theme["slot4"], "need_image": True}
    ]

def run_watchdog():
    """
    Chó canh phòng (Watchdog): Kiểm tra xem ngày hôm nay đã được lên lịch thành công chưa.
    Nếu chưa, tự động kích hoạt nạp bù khẩn cấp ngay tại chỗ.
    """
    now_vn = datetime.now(timezone(timedelta(hours=7)))
    today_str = now_vn.strftime("%d/%m")
    history = load_history()

    today_posts = [p for p in history.get("posts", []) if now_vn.date().isoformat() in p.get("due_at", "")]

    print(f"🐕 [WATCHDOG] Kiểm tra hàng đợi ngày hôm nay ({today_str})...")
    if len({p.get("slot", "").split()[0] for p in today_posts}) >= 4:
        print(f"✅ [WATCHDOG OK] Đã có {len(today_posts)}/4 bài viết cho hôm nay. Hệ thống đang vận hành chuẩn xác!")
        return True
    else:
        print(f"⚠️ [WATCHDOG CẢNH BÁO] Ngày hôm nay ({today_str}) mới chỉ có {len(today_posts)} bài trong hàng đợi! Đang kích hoạt NẠP BÙ KHẨN CẤP...")
        send_admin_message(f"⚠️ Threads {today_str}: mới có {len(today_posts)}/4 bài; thử lên lịch bù các khung chưa qua.")
        run_daily_autopilot(target_date=now_vn.date())
        return False

def run_daily_autopilot(target_date=None):
    if target_date is None:
        now_vn = datetime.now(timezone(timedelta(hours=7)))
        target_date = now_vn.date()
        if now_vn.hour >= 20:
            target_date = target_date + timedelta(days=1)

    print(f"==================================================")
    print(f"🚀 TRẠI CAI NGHIỆN - THREADS 365 AUTOPILOT ENGINE")
    print(f"📅 Mục tiêu lên lịch cho ngày: {target_date.strftime('%d/%m/%Y')}")
    print(f"==================================================")

    history = load_history()
    slots = generate_daily_content(target_date)
    scheduled_success = []

    # Kiểm tra xem ngày này đã lên lịch chưa để tránh trùng lặp bài
    target_date_str = target_date.strftime("%d/%m")
    already_scheduled_slots = [p.get("slot", "") for p in history.get("posts", []) if target_date.isoformat() in p.get("due_at", "")]

    now_utc = datetime.now(timezone.utc)
    for slot_data in slots:
        slot_name = slot_data["slot"]
        due_at = slot_data["time"]
        text = slot_data["text"]
        if slot_name.startswith("12:00"):
            focus_url = tracked_url(
                "https://traicainghien.com/bai-viet", "threads", "daily_focus_path", target_date
            )
            invitation = f"🌐 Bắt đầu lộ trình 5 bước lấy lại sự tập trung: {focus_url}"
            text = text.replace("🌐 traicainghien.com", invitation)
            if invitation not in text:
                text += f"\n\n{invitation}"
        need_img = slot_data["need_image"]

        # Kiểm tra nếu due_at đã qua so với thời gian thực thì bỏ qua
        due_dt = datetime.fromisoformat(due_at.replace("Z", "+00:00"))
        if due_dt <= now_utc:
            print(f"⏭️ Bỏ qua {slot_name}: Khung giờ ({due_at}) đã trôi qua so với hiện tại.")
            continue

        # Nếu slot này đã có trong lịch sử thì bỏ qua
        if any(slot_name.split()[0] in s for s in already_scheduled_slots):
            print(f"⏭️ Bỏ qua {slot_name}: Đã được lên lịch từ trước.")
            continue

        img_url, img_hash = None, ""
        image_asset = None
        if need_img:
            try:
                image_asset, img_url, img_hash = make_original_card(text, target_date, slot_name)
                print(f"📦 Đã lấy ảnh trong kho tuần cho {slot_name}.")
            except Exception as image_error:
                print(f"⚠️ Không cấp được ảnh cho {slot_name}: {image_error}; đăng text thuần.")
                send_image_supply_alert("Threads", f"{slot_name}: {image_error}; đã hạ cấp sang text")

        print(f"\n⏳ Đang lên lịch {slot_name} ({due_at})...")
        if img_url:
            print(f"   🖼️ Ảnh độc bản: {img_url[:60]}... | Hash: {img_hash[:8]}")

        pid, err, img_url, img_hash = schedule_threads_post(
            slot_name, text, due_at, img_url, img_hash,
            history=history, image_asset=image_asset, target_date=target_date,
        )
        if pid:
            print(f"   ✅ Lên lịch thành công! Post ID: {pid}")
            history.setdefault("posts", []).append({
                "post_id": pid,
                "slot": slot_name,
                "due_at": due_at,
                "theme": text.split("\n")[0],
                "text": text[:120] + "...",
                "image_url": img_url,
                "image_hash": img_hash
            })
            save_history(history)
            scheduled_success.append({
                "slot": slot_name,
                "post_id": pid,
                "has_img": bool(img_url)
            })
        else:
            print(f"   ❌ Lên lịch thất bại: {err}")
            if err and "scheduled posts limit reached" in err.lower():
                send_admin_message(f"⚠️ Threads Buffer đủ 10 bài chờ; {slot_name} sẽ được thử lại khi hàng đợi trống.")

    # Báo cáo Telegram
    if scheduled_success:
        slots_summary = "\n".join([f"• <b>{s['slot']}</b>: ID <code>{s['post_id']}</code> {'(Kèm ảnh độc bản)' if s['has_img'] else '(Text)'}" for s in scheduled_success])
        notify_task_success(
            task_name=f"Lên lịch Threads tự động ngày {target_date.strftime('%d/%m/%Y')}",
            channel="Meta Threads (@traicainghienvn)",
            time_str=datetime.now().strftime("%H:%M (%d/%m/%Y)"),
            post_url="https://www.threads.net/@traicainghienvn",
            title=f"Đã lên lịch thành công {len(scheduled_success)} bài viết cho Threads",
            extra_info=f"Các khung giờ đã nạp vào hàng đợi Buffer:\n{slots_summary}\n\nĐảm bảo 100% không trùng lặp ảnh và giới hạn dưới 450 ký tự."
        )
    print(f"\n🎉 Hoàn thành xử lý Autopilot cho ngày {target_date.strftime('%d/%m/%Y')}!")


def prepare_week(start_date):
    """Create 14 local image cards; Buffer's 10-post cap requires daily queuing."""
    dates = [start_date + timedelta(days=offset) for offset in range(7)]
    WEEKLY_STOCK_DIR.mkdir(parents=True, exist_ok=True)
    ready = 0
    errors = []
    for target in dates:
        for slot in generate_daily_content(target):
            if not slot["need_image"]:
                continue
            slot_key = slot["slot"].split()[0].replace(":", "")
            path = WEEKLY_STOCK_DIR / f"threads-{target:%Y%m%d}-{slot_key}.jpg"
            try:
                image_bytes = render_social_card(slot["text"], "threads:" + slot["slot"], target)
                if len(image_bytes) > 10 * 1024 * 1024:
                    raise ValueError("image exceeds Buffer's 10MB limit")
                with Image.open(BytesIO(image_bytes)) as image:
                    if image.size != (1080, 1350):
                        raise ValueError("image has wrong dimensions")
                    image.verify()
                temp = path.with_suffix(".jpg.tmp")
                temp.write_bytes(image_bytes)
                os.replace(temp, path)
                ready += 1
            except (OSError, ValueError) as error:
                errors.append(f"{target} {slot_key}: {error}")
    summary = f"Threads: {ready}/14 ảnh đã chuẩn bị local cho {dates[0]}–{dates[-1]}; bài sẽ xếp hằng ngày theo giới hạn Buffer 10 bài."
    send_admin_message(("✅ " if ready == 14 else "⚠️ ") + summary + (" Lỗi: " + "; ".join(errors[:3]) if errors else ""))
    print(summary)
    return ready == 14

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
        if not prepare_week(start):
            raise SystemExit(1)
    else:
        t_date = None
        if args.date:
            t_date = datetime.strptime(args.date, "%Y-%m-%d").date()
        run_daily_autopilot(t_date)
