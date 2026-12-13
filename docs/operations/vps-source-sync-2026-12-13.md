# Đồng bộ mã vận hành từ VPS — 13/12/2026

Phạm vi: chỉ mã của dự án trong `/root/traicainghien/scripts`. Đã đối chiếu bản VPS với `fork/main`, đưa các bản mã đang chạy vào Git để bản triển khai sau không quay lại logic cũ.

## Đã đưa vào Git

- Luồng bài viết và phân phối: `daily_news_dispatcher.py`, `generate_omnichannel_article.py`, `omnichannel_dispatcher.py`, `youtube_content_miner.py`, `weekly_web_image_stock.py`.
- Fanpage Trại Cai Nghiện: `bedtime_publisher.py`, `tcn_article_teaser_publisher.py`, `tcn_behavior_publisher.py`, `refresh_tcn_page_token.py`, `publisher_bridge_service.py`.
- Kênh Buffer: `buffer_config.py`, `social_buffer_publisher.py`, `social_image_asset.py`, `threads_daily_autopilot.py`, `instagram_daily_autopilot.py`, `short_video_autopilot.py`, `youtube_growth.py`.
- `marketing_links.py`, `task_notifier.py` và `telegram_reporter.py` đã trùng bản Git; không cần thay đổi.

Các file môi trường, token, lịch sử đăng bài, ảnh/video sinh ra, bản sao dự phòng và dữ liệu luồng n8n không được commit. Luồng và credential của các dự án khác không bị thao tác. Script riêng của Page Trạm Tích Cực được để nguyên vì nằm ngoài đợt đồng bộ này.

## Quy tắc cập nhật VPS tiếp theo

VPS hiện có checkout cũ và nhiều thay đổi vận hành chưa commit. **Không chạy `git pull`, `git reset --hard` hay sao chép cả thư mục từ Git vào checkout đang chạy.** Khi cần cập nhật runtime, kiểm tra file đích và triển khai từng file đã kiểm thử bằng đường dẫn chính xác; giữ bản dự phòng trong thư mục dự án.

Luồng bài viết dùng `isolated_article_publisher.py`: lấy `origin/main` mới nhất, tạo Git worktree tạm trong `scripts/.tmp`, chèn bài và ảnh, chạy audit, commit đúng bốn file liên quan rồi đẩy `HEAD:main`. Bản checkout đang chạy không bị pull/rebase/stash; sau khi đẩy, ảnh được ghi vào registry runtime để lần sau không chọn lại. Thử bằng một lần chạy thực tế vào lịch kế tiếp và kiểm tra URL bài, commit cùng log nếu luồng báo lỗi.

## Kiểm tra

- `ast.parse` qua 17 file Python được đồng bộ.
- 5 bài kiểm thử cho YouTube metadata/caption và xử lý lỗi bridge qua.
- Sau commit, kiểm tra Git chỉ có mã, tài liệu, test và `.gitignore`; không có token hay dữ liệu vận hành.
