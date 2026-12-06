# SEO & Analytics vận hành

## Environment variables

Thiết lập trong Vercel Project `traicainghien-1`:

- `NEXT_PUBLIC_GA_MEASUREMENT_ID`: Measurement ID của GA4, dạng `G-XXXXXXXXXX`.
- `NEXT_PUBLIC_CLARITY_PROJECT_ID`: Project ID của Microsoft Clarity.

Hai biến này là public identifiers, không phải secret. Không đưa API key, access token, email, IP hoặc database URL vào các biến `NEXT_PUBLIC_*`.

Nếu một biến bị bỏ trống, integration tương ứng tự tắt và website vẫn build/chạy bình thường.

## Consent

- Vercel Web Analytics và Speed Insights là lớp đo lường nền của website.
- GA4 và Clarity chỉ tải sau khi người dùng bấm `Đồng ý`.
- Lựa chọn được lưu ở localStorage key `tcn_analytics_consent` với giá trị `granted` hoặc `denied`.
- Khi cần kiểm tra lại consent ở trình duyệt, xóa key này rồi tải lại trang.

## Event contract

| Event | Ý nghĩa | Tham số an toàn |
| --- | --- | --- |
| `article_view` | Mở một bài viết | `content_type`, `pillar`, `read_time_bucket` |
| `article_scroll_depth` | Đọc tới mốc 25/50/75/90% | `content_type`, `depth_bucket` |
| `article_related_click` | Bấm bài liên quan | `source_pillar`, `target_pillar` |
| `cta_click` | Bấm CTA | `cta_name`, `placement`, `destination_type` |
| `course_gate_open` | Mở form khóa học | `course_slug` |
| `course_otp_verified` | OTP thành công/thất bại | `course_slug`, `outcome` |
| `quiz_start` / `quiz_complete` | Bắt đầu/kết thúc trắc nghiệm | `outcome`, `score_bucket` |

Không gửi email, IP, nội dung confession, token, raw query string hoặc user ID.

## Báo cáo định kỳ

Mỗi tuần xem 5 nhóm chỉ số:

1. Search Console: impressions, CTR, query và landing page tăng trưởng.
2. GA4: nguồn traffic, landing page, engaged sessions và đường đi tới bài viết/khóa học.
3. Bài viết: `article_view`, scroll depth và click bài liên quan.
4. Funnel: `article_view` → `cta_click` → `course_gate_open` → `course_otp_verified`.
5. Clarity: heatmap và session recording để tìm vùng người dùng bỏ đọc hoặc CTA khó thấy.

Không ra quyết định từ một session đơn lẻ. Chỉ thay đổi tiêu đề, CTA hoặc bố cục khi tín hiệu lặp lại trong ít nhất 7 ngày hoặc trên một nhóm traffic đủ lớn.

## Verification sau deploy

```text
npm test
npx tsc --noEmit
npm run seo:audit
npx next build --webpack
```

Trong production: mở trang ở cửa sổ ẩn danh, xác nhận chưa đồng ý thì không có request tới GA/Clarity; bấm đồng ý rồi mở bài viết, cuộn tới các mốc và kiểm tra event trong GA4 DebugView/Clarity.
