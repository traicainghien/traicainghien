# Liên kết đo nguồn truy cập từ hồ sơ mạng xã hội

Các URL này dùng cho liên kết cố định trong bio/hồ sơ. GA4 đọc `utm_source`, `utm_medium`, `utm_campaign` và `utm_content` khi khách mở trang đích và đồng ý đo lường. Chiến dịch `profile_evergreen` giữ nguyên theo tuần để không phải sửa bio hằng tuần.

| Kênh | URL đặt trong hồ sơ |
| --- | --- |
| Instagram | `https://traicainghien.com/bai-viet?utm_source=instagram&utm_medium=social&utm_campaign=profile_evergreen&utm_content=bio` |
| TikTok | `https://traicainghien.com/bai-viet?utm_source=tiktok&utm_medium=social&utm_campaign=profile_evergreen&utm_content=bio` |
| Facebook Page | `https://traicainghien.com/bai-viet?utm_source=facebook&utm_medium=social&utm_campaign=profile_evergreen&utm_content=page_profile` |
| YouTube | `https://traicainghien.com/bai-viet?utm_source=youtube&utm_medium=social&utm_campaign=profile_evergreen&utm_content=channel_profile` |

Các bài đăng tự động dùng UTM riêng theo nguồn và tuần qua `scripts/marketing_links.py`. Bài Threads 12:00 trỏ vào lộ trình đọc với `utm_content=daily_focus_path`. Giữ `source` là tên nền tảng, `medium=social`; so sánh số phiên có UTM với lượt nhấp trong insight từng nền tảng. Nếu GA4 chưa ghi nhận phiên, kiểm tra consent, URL thực tế và độ trễ xử lý trước khi kết luận luồng lỗi.

Trạng thái 13/12/2026: hồ sơ Instagram Trại Cai Nghiện đã có liên kết về trang chủ với `utm_source=ig&utm_medium=social&utm_content=link_in_bio`. Chuyển hướng `www` → domain chuẩn giữ nguyên các tham số và trả HTTP 200. Trong GA4, báo cáo gộp `ig / social` với `instagram / social` khi đánh giá kênh; đổi bio sang URL chuẩn trong bảng trên chỉ khi đã đăng nhập đúng tài khoản `traicainghienvn`. Phiên Brave được kiểm tra đang đăng nhập một tài khoản khác nên chưa chỉnh sửa bio.
