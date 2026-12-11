"""Edit unsupported scientific claims in the current review draft."""

import json
from pathlib import Path

SOURCE = Path("docs/drafts/website-2026-12-11-review.json")
TARGET = Path("docs/drafts/website-2026-12-11-reviewed.json")

REPLACEMENTS = {
    "cái bánh ngọt trước mắt sẽ giải phóng một lượng lớn Dopamine ngay lập tức, giúp nó xoa dịu nỗi lo âu hiện tại.":
        "cái bánh ngọt trước mắt đem lại cảm giác dễ chịu tức thì, dù cảm giác đó không giải quyết được nỗi lo lâu dài.",
    "Và khi bạn hoàn thành cái hít đất đó, não bộ sẽ giải phóng một chút Dopamine – phần thưởng cho sự thành công. Chính lượng Dopamine nhỏ bé này lại là 'nhiên liệu' để Con Voi hưng phấn và muốn làm thêm cái thứ hai, thứ ba.":
        "Khi hoàn thành một bước nhỏ, bạn có bằng chứng rằng mình bắt đầu được. Cảm giác tiến bộ ấy có thể khiến bước tiếp theo bớt đáng ngại.",
    "Người Cưỡi Voi (The Rider) – đại diện cho vỏ não trước trán (Prefrontal Cortex - PFC). Đây là nơi ngự trị của lý trí, khả năng lập kế hoạch, phân tích số liệu và nhìn về tương lai.":
        "Người Cưỡi Voi (The Rider) là hình ảnh ẩn dụ cho phần suy nghĩ có kế hoạch trong ta. Ẩn dụ này giúp ta nhìn rõ một kiểu xung đột nội tâm; nó không phải sơ đồ giải phẫu não.",
    "Con Voi (The Elephant) – đại diện cho hệ thống cảm xúc và bản năng (Limbic System), nơi có hạch hạnh nhân (Amygdala) luôn nhạy bén với những mối đe dọa và phần thưởng tức thì.":
        "Con Voi (The Elephant) là hình ảnh ẩn dụ cho cảm xúc và những thôi thúc tức thời. Thay vì xem cảm xúc là kẻ thù, ta có thể tìm cách hiểu điều nó đang muốn bảo vệ.",
    "Mỗi quyết định bạn đưa ra trong ngày, từ việc chọn mặc áo màu gì đến việc nhịn không mắng đồng nghiệp, đều tiêu tốn năng lượng của PFC.":
        "Sau nhiều quyết định và áp lực trong ngày, bạn có thể thấy mình khó tập trung hơn vào buổi tối.",
    "Đến cuối ngày, khi 'bình xăng' ý chí cạn kiệt, Người Cưỡi Voi sẽ gục ngã vì mệt mỏi.":
        "Đến cuối ngày, sự mệt mỏi có thể khiến kế hoạch tốt từ buổi sáng trở nên khó làm theo.",
    "Khoa học thần kinh gọi đây là hiện tượng 'Ego Depletion' (Sự cạn kiệt cái tôi).":
        "Có người gọi trải nghiệm đó là cảm giác cạn sức tự kiểm soát; đây vẫn là chủ đề còn được tranh luận trong nghiên cứu.",
    "Hãy nhìn vào cơ chế của các thụ thể D2 trong não. Khi mục tiêu quá xa vời hoặc không rõ ràng, lượng Dopamine Baseline (mức độ Dopamine nền) của bạn sẽ tụt giảm, khiến bạn cảm thấy mất động lực.":
        "Khi mục tiêu quá xa hoặc quá mơ hồ, bạn khó biết nên bắt đầu ở đâu. Chia mục tiêu thành một hành động cụ thể giúp bước đầu bớt nặng nề.",
    "Sự rõ ràng này giúp giảm bớt gánh nặng phân tích cho PFC.":
        "Sự rõ ràng này giúp bạn bớt phải quyết định lại từ đầu.",
    "Khi con đường đã được vạch sẵn, Người Cưỡi Voi chỉ việc điều khiển Con Voi đi theo.":
        "Khi con đường đã được vạch sẵn, việc bắt đầu có thể dễ hơn.",
    "Cảm giác chinh phục này cực kỳ quan trọng để duy trì nhịp sinh học Ultradian Rhythm – nhịp làm việc và nghỉ ngơi tự nhiên của cơ thể. Đừng bắt Con Voi chạy liên tục 4 tiếng, hãy cho nó chạy 90 phút rồi nghỉ 15 phút.":
        "Một dấu X trên lịch có thể giúp bạn nhìn thấy tiến bộ. Bạn cũng nên nghỉ khi thấy mệt, rồi thử chọn khoảng làm việc phù hợp với nhịp của mình.",
    "Thói quen thực chất là những đường rãnh thần kinh trong não. Khi một hành động được lặp đi lặp lại đủ nhiều, nó sẽ chuyển từ sự kiểm soát của PFC (Người Cưỡi Voi) sang hạch nền (Basal Ganglia) – trung tâm điều khiển tự động của não.":
        "Khi một hành động được lặp lại trong bối cảnh quen thuộc, ta thường thấy nó dễ bắt đầu hơn. Đó là lý do chuẩn bị sẵn môi trường có thể hữu ích hơn việc chờ động lực xuất hiện.",
}


def main():
    draft = json.loads(SOURCE.read_text(encoding="utf-8"))
    body = draft["article"]["content"]
    for old, new in REPLACEMENTS.items():
        if old not in body:
            raise RuntimeError(f"Draft changed before replacement: {old[:45]}")
        body = body.replace(old, new)
    draft["article"]["content"] = body
    TARGET.write_text(json.dumps(draft, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"REVIEWED_DRAFT_READY words={len(body.split())}")


if __name__ == "__main__":
    main()
