# SEO & Analytics Upgrade Design

## Intent

Nâng cấp SEO kỹ thuật và bổ sung hệ thống đo lường để bố có thể biết người dùng đến từ đâu, đọc nội dung nào, rời ở bước nào và CTA nào tạo ra hành động. Hệ thống phải nhẹ, không làm lộ dữ liệu cá nhân và không làm giảm Core Web Vitals.

## Current state

- Website đã có metadata nền tảng, canonical cho bài viết, sitemap, robots và Article JSON-LD.
- Bài viết có internal links trong nội dung và khối bài liên quan.
- Chưa có lớp analytics/behavior tracking được tích hợp trong giao diện.
- Dữ liệu cấu hình nhạy cảm đang được quản lý qua environment variables trên Vercel.

## Goals

- Bổ sung Web Analytics và Speed Insights của Vercel cho page views, hiệu năng và Core Web Vitals.
- Bổ sung GA4 để đo nguồn traffic, landing page, funnel và conversion events.
- Bổ sung Microsoft Clarity để xem heatmap/session recording khi người dùng đã đồng ý.
- Chuẩn hóa event names và event parameters có cardinality thấp, không gửi email, IP, nội dung confession hoặc dữ liệu định danh.
- Cải thiện SEO kỹ thuật: metadata mặc định, Open Graph/Twitter, canonical, sitemap freshness, breadcrumb/schema và kiểm tra link nội bộ.
- Có test tự động cho cấu hình SEO, event contract, consent gate và route không bị index sai.

## Non-goals

- Không thu thập hoặc lưu nội dung confession, email, IP, access token hay thông tin sức khỏe/tâm lý cá nhân trong analytics.
- Không triển khai dashboard quản trị riêng trong phiên đầu.
- Không bật session recording mặc định trước khi có consent.
- Không thay đổi logic xuất bản tự động, n8n, VPS hoặc database nghiệp vụ hiện có.

## Anti-goals

- Không chèn script analytics trực tiếp vào từng trang.
- Không dùng Google Tag Manager nếu chỉ để thêm vài event đơn giản và làm tăng độ phức tạp tải trang.
- Không dùng metric name hoặc tag chứa slug đầy đủ, email, user ID hay URL động có tham số cá nhân.

## Approaches considered

### A. Privacy-first only

Vercel Web Analytics + Speed Insights + Search Console + event nội bộ. Nhẹ và ít rủi ro riêng tư nhưng thiếu heatmap/session replay và phân tích marketing sâu.

### B. Full growth stack

GA4 + Google Tag Manager + Search Console + Microsoft Clarity. Phân tích mạnh nhưng thêm nhiều script, cần consent/privacy policy và tăng chi phí vận hành.

### C. Combined approach — selected

Vercel Web Analytics + Speed Insights làm lớp nền nhẹ; GA4 đo traffic/funnel; Clarity chỉ tải sau consent. Event tracking dùng một adapter nội bộ để cùng lúc phát event cho GA4 và Vercel/website metrics khi phù hợp. Không thêm GTM ở phiên đầu để giảm một lớp runtime trung gian.

## Architecture

1. `src/components/analytics/AnalyticsProvider.tsx` là client boundary duy nhất, tải Vercel Analytics/Speed Insights và điều phối event.
2. `src/lib/analytics.ts` định nghĩa event names, parameter allowlist và các hàm `trackEvent`/`trackConversion` an toàn.
3. `src/components/analytics/ConsentBanner.tsx` lưu lựa chọn consent ở localStorage; Vercel Web Analytics vẫn có thể chạy theo cấu hình privacy, còn GA4/Clarity chỉ tải sau opt-in.
4. `NEXT_PUBLIC_GA_MEASUREMENT_ID` và `NEXT_PUBLIC_CLARITY_PROJECT_ID` là cấu hình public, không phải secret. Nếu thiếu ID, integration tự tắt và build vẫn chạy.
5. Metadata và schema dùng các helper nhỏ, tránh copy-paste giữa layout, article page, course page và các trang landing.
6. `scripts/seo_monitor.js` hoặc audit mới sẽ kiểm tra canonical, sitemap URL, broken internal links và event contract trong CI.

## Event contract

Các event ban đầu:

- `article_view`: `content_type`, `pillar`, `read_time_bucket`.
- `article_scroll_depth`: `content_type`, `depth_bucket` với các mức 25/50/75/90.
- `article_related_click`: `source_pillar`, `target_pillar`.
- `cta_click`: `cta_name`, `placement`, `destination_type`.
- `course_gate_open`: `course_slug` đã được bucket/allowlist, không có email.
- `course_otp_verified`: `course_slug`, `outcome`.
- `quiz_start` và `quiz_complete`: `outcome`, `score_bucket`, không gửi câu trả lời chi tiết.

Không được gửi `email`, `ip`, `confession.content`, token, raw query string hoặc ID người dùng vào event.

## SEO upgrades

- Hoàn thiện `metadataBase`, Open Graph mặc định, Twitter card và `robots` metadata.
- Thêm BreadcrumbList JSON-LD cho article/course pages.
- Đảm bảo Article JSON-LD có ảnh absolute URL, author/publisher ổn định và canonical đồng nhất.
- Kiểm tra mọi URL trong sitemap trả về route hợp lệ và internal links không trỏ tới slug không tồn tại.
- Giữ `noindex` cho route nội bộ/không có giá trị tìm kiếm nếu phát sinh trong tương lai.

## Privacy and performance

- GA4 và Clarity không tải trước consent.
- Không dùng session recording cho các form nhạy cảm; các vùng nhập liệu phải được mask/block.
- Script bên thứ ba tải non-blocking và chỉ ở client.
- Không để thiếu environment variable làm fail build hoặc fail request.

## Success criteria

- Production vẫn build thành công và không tăng lỗi runtime khi thiếu analytics IDs.
- Vercel Analytics/Speed Insights được nhận diện trên production.
- GA4 nhận page view và các event contract sau opt-in.
- Clarity chỉ tạo session sau opt-in.
- Test xác nhận event không chứa dữ liệu cấm và SEO routes/schema hợp lệ.
- Core Web Vitals không bị suy giảm đáng kể do integration.

