# Kho ảnh tuần của Trại Cai Nghiện

## Lịch và cách cấp ảnh

- Thứ Bảy 09:00 (Asia/Saigon), tác vụ Codex trong chat này chuẩn bị và kiểm duyệt ảnh cho bảy ngày tiếp theo, rồi báo cáo Telegram. Cron dự án trên VPS vẫn có lượt chuẩn bị dự phòng sáng Chủ nhật qua hai script xã hội.
- Instagram lên lịch trước bảy bài trong Buffer. Asset ảnh được gắn ngay vào bài nên không hết hạn khi chờ đăng.
- Threads chuẩn bị 14 ảnh JPG 4:5 vào `scripts/weekly_social_stock/` trên VPS. Lịch hằng ngày upload hai ảnh cần dùng và lên lịch bốn bài. Buffer hiện giới hạn 10 bài chờ của kênh này; không được cố xếp 28 bài cả tuần vào hàng đợi.
- Website chuẩn bị tối thiểu 14 ảnh `1200×675` WebP dưới 120KB trong `public/images/articles/`: bảy ảnh dự kiến dùng và bảy ảnh dự phòng. Luồng tạo bài chỉ chọn ảnh local đã kiểm tra; nó không tải thử ảnh nguồn cũ mỗi ngày.

## Kiểm chuẩn và cảnh báo

- Website: kiểm MD5, độ khác biệt thị giác với **mọi ảnh đã đăng** và giữa ảnh mới, kích thước/dung lượng, kiểm tra thủ công ảnh không có chữ và hợp chủ đề. `scripts/weekly_web_image_stock.py` báo riêng số **ảnh thành phẩm sẵn dùng** và số **URL ứng viên trong pool cũ**, rồi gửi Telegram. Pool URL bằng 0 không có nghĩa kho ảnh đã cạn.
- Ảnh bị từ chối được ghi trong `scripts/weekly_web_image_stock.json` trên VPS để không thử lại mỗi ngày. File này là trạng thái vận hành, không chứa API key.
- Khi số ảnh web dưới 14, tác vụ tuần gửi cảnh báo ngay. Nếu thiếu ảnh vào ngày đăng, generator dừng có lỗi rõ ràng thay vì dùng lại ảnh cũ.
- `node scripts/audit_all_articles.js` tiếp tục là cổng kiểm toán trước build.

## Chạy thủ công trong thư mục dự án trên VPS

```bash
python3 scripts/weekly_web_image_stock.py --start YYYY-MM-DD
python3 scripts/threads_daily_autopilot.py --prepare-week --start YYYY-MM-DD
python3 scripts/instagram_daily_autopilot.py --prepare-week --start YYYY-MM-DD
```

Lệnh Instagram cũng kiểm kho web; thiếu ảnh web không làm kết quả lên lịch Instagram bị đánh dấu thất bại. Buffer trả về thành công khi **lên lịch**, còn trạng thái đăng công khai cần kiểm tra sau giờ hẹn.

## Nguồn ảnh mới

Pool ảnh stock cũ không đủ tin cậy: ID chưa dùng vẫn có thể trùng thị giác với ảnh đã đăng. Tác vụ Codex sáng thứ Bảy phải kiểm tra số ảnh thành phẩm chưa dùng; khi dưới 14, dùng imagegen tạo đúng số còn thiếu theo các ý niệm khác nhau, kiểm duyệt trực quan, chuyển thành WebP bằng `scripts/curate_generated_weekly_assets.py`, upload từng file đạt chuẩn lên VPS, chạy lại `scripts/weekly_web_image_stock.py` cho đến khi đủ 14 hoặc báo rõ lỗi/quota. Không nới ngưỡng chống trùng để đạt đủ số lượng. Tác vụ này chạy từ máy local; nếu máy không sẵn sàng vào thứ Bảy, lượt kiểm tra dự phòng trên VPS chỉ có thể báo thiếu ảnh vì VPS hiện không có nguồn tạo ảnh mới độc lập.
