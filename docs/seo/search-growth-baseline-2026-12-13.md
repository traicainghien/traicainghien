# Mốc đo tăng trưởng tìm kiếm — 13/12/2026

## Dữ liệu gốc

- Search Console, khoảng 14/11–11/12: **41 lượt hiển thị, 0 lượt nhấp**. Mẫu còn quá nhỏ để đánh giá CTR hay thứ hạng trung bình.
- Hai truy vấn được trả về ở mức query là `trai cai nghien` và `trại cai nghiện`, tổng 3 lượt hiển thị. Google có thể ẩn truy vấn ít người tìm; không cộng bảng query để suy ra tổng.
- Sitemap không có lỗi/cảnh báo khi Google tải. Trường `contents[].indexed` của Sitemaps API đã deprecated; không dùng nó để báo cáo số trang được lập chỉ mục.
- URL Inspection cho thấy trang chủ và bốn bài mẫu đã được lập chỉ mục; bài Deep Work đang ở trạng thái `Discovered - currently not indexed`. Đây là mẫu 6 URL, chưa phải số liệu toàn site.
- Lượt hiển thị cũ phần lớn ghi nhận ở `www`; chuyển hướng 308 từ `www` sang domain chuẩn `traicainghien.com` hoạt động khi kiểm tra ngày 13/12.
- GA4 property `567604900`, tuần 6–12/12: 2 người dùng hoạt động, 2 người dùng mới, 5 phiên, 2 phiên tương tác và 9 lượt xem trang. Bảng campaign có 3 phiên `(direct)`, 2 phiên `(referral)`, chưa có phiên mang tên chiến dịch UTM. Mẫu quá nhỏ để kết luận về hiệu quả từng kênh.
- Đối chiếu script đang chạy trên VPS cho thấy teaser Facebook 20:30, bình luận bài hành vi 10:10 và bình luận bài tự động đã gắn UTM cho link bài viết. Git `main` chưa chứa hết các chỉnh sửa trực tiếp trên VPS; không thay thế script VPS từ Git khi chưa đồng bộ đầy đủ. Không có campaign trong GA4 không chứng minh link UTM lỗi, vì có thể chưa có lượt nhấp được đo hoặc người đọc chưa đồng ý analytics.

## Việc đã làm

1. Thêm lộ trình đọc 5 bước trên `/bai-viet`, với liên kết HTML trực tiếp đến bài nền tảng, đặc biệt bài Deep Work hiện chưa được lập chỉ mục.
2. Thêm tóm tắt và một bước thực hành nhỏ vào 5 bài trong lộ trình để người đọc đi từ câu hỏi sang hành động.
3. Chuẩn hóa `datePublished` và Open Graph `publishedTime` thành ngày ISO 8601.
4. Sửa báo cáo SEO để không hiển thị trường đếm lập chỉ mục đã deprecated.
5. Thêm script chỉ đọc `scripts/search_opportunity_audit.js` để đối chiếu dữ liệu Search Console và URL Inspection định kỳ.

## Theo dõi sau phát hành

- Sau 7–14 ngày, chạy script kiểm tra lại trạng thái bài Deep Work và các bài trong lộ trình. Google quyết định việc crawl/index; liên kết nội bộ không bảo đảm bài được lập chỉ mục.
- Đo lượt nhấp, lượt hiển thị của landing page và truy vấn theo từng tuần, chỉ đánh giá CTR khi có đủ lượt hiển thị.
- Dùng GA4 để đối chiếu `source / medium` của traffic từ Facebook, Instagram, Threads, TikTok và YouTube với tương tác trên trang. Nếu thiếu dữ liệu GA4 do consent hoặc liên kết nền tảng, ghi là chưa đo được.
- Bài `dopamine-detox-7-ngay-thao-go-kich-thich-re-tien` có 7 lượt hiển thị nhưng chứa tuyên bố sinh học cần rà soát học thuật trước khi chủ động đẩy traffic; không dùng nó làm trang đích ưu tiên ở đợt này.

## Nguồn tham chiếu

- [Search Console Sitemaps API: `contents[].indexed` deprecated](https://developers.google.com/webmaster-tools/v1/sitemaps)
- [URL Inspection API](https://developers.google.com/webmaster-tools/v1/urlInspection.index/inspect)
- [Google hướng dẫn nội dung hữu ích](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
