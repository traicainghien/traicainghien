/** A small, editorially selected path through the site's existing focus articles. */
export const focusReadingPath = [
  {
    slug: "lay-lai-su-tap-trung-thoat-khoi-doomscrolling-20261123",
    step: "Nhận ra vòng lặp",
    summary: "Nếu cứ định xem một tin rồi lướt thêm nửa giờ, hãy nhận diện thời điểm và cảm xúc khiến tay bạn mở điện thoại.",
    action: "Trong một ngày, ghi lại lần bạn mở ứng dụng mà không có mục đích rõ ràng.",
  },
  {
    slug: "thoat-khoi-brain-rot-lay-lai-su-tap-trung-dinh-cao-20261112",
    step: "Giảm xao nhãng số",
    summary: "“Brain rot” là cách gọi phổ biến cho cảm giác đầu óc ì ạch sau khi tiêu thụ quá nhiều nội dung ngắn, không phải một chẩn đoán y khoa.",
    action: "Chọn một khoảng 15 phút không mở video ngắn và quan sát điều gì làm bạn muốn quay lại.",
  },
  {
    slug: "deep-work-nghe-thuat-tap-trung-sau-trai-cai-nghien-20261113",
    step: "Tập làm việc sâu",
    summary: "Làm việc sâu bắt đầu từ một việc quan trọng, một khoảng thời gian có giới hạn và ít điểm ngắt hơn, không cần ép mình tập trung hàng giờ ngay lập tức.",
    action: "Chọn một việc, tắt thông báo và thử làm liên tục 25 phút.",
  },
  {
    slug: "2-quy-tac-don-gian-cai-thien-su-tap-trung",
    step: "Giữ nhịp đơn nhiệm",
    summary: "Một quy tắc đủ nhỏ để lặp lại mỗi ngày thường hữu ích hơn một lịch làm việc hoàn hảo nhưng khó theo.",
    action: "Viết ra việc duy nhất bạn muốn hoàn thành trong phiên làm việc kế tiếp.",
  },
  {
    slug: "atomic-habits-ky-luat-khong-gong-20261201",
    step: "Duy trì thói quen",
    summary: "Sau một phiên tập trung, hãy giữ lại tín hiệu bắt đầu và một bước nhỏ để ngày mai có thể làm tiếp.",
    action: "Đặt sẵn tài liệu hoặc dụng cụ cần dùng trước khi kết thúc ngày.",
  },
] as const;

export const focusReadingPathBySlug = new Map<string, (typeof focusReadingPath)[number]>(focusReadingPath.map(item => [item.slug, item]));
