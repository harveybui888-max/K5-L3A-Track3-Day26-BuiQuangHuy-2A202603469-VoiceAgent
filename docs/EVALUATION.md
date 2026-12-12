# Đánh giá — Trợ lý thông tin sinh viên

## 1. Retrieval offline

Đánh giá này chạy trên bộ câu hỏi địa phương và knowledge base trong repo. Nó đo việc bộ tìm kiếm chọn đúng heading hoặc từ chối câu ngoài phạm vi; không đo chất lượng LLM, STT hay TTS.

```text
Lệnh: python -m voice_agent.cli eval
Retrieval accuracy: 100% (22/22)
```

Kết quả này xác nhận truy hồi offline trên bộ eval hiện tại; không chứng minh agent thoại đầu-cuối đã chạy đúng.

## 2. Kết quả bằng giọng nói

Đã xem transcript các phiên `509ca603`, `ba80c03c` và phiên đo năm câu `86a76d48` trong `logs/`. Nội dung bên dưới là tóm tắt log, không phải đo latency đến âm thanh đầu tiên. Câu trả lời được đối chiếu với KB hiện tại.

| # | Câu hỏi đã nói | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Muốn xem thời khóa biểu thì vào đâu? | Muốn xem thời khóa biểu thì vào đâu? | Hướng dẫn xem trên cổng thông tin sinh viên; liên hệ học vụ nếu có vấn đề. | Có | Transcript `509ca603`, trả lời khớp KB. |
| 2 | Giá vàng hôm nay bao nhiêu? | Giá vàng hôm nay bao nhiêu? | Từ chối vì không có thông tin, gợi ý chủ đề liên quan VinUni. | Từ chối đúng | Transcript `ba80c03c`. |
| 3 | Tìm tài liệu học thuật bằng cách nào? | Câu bị nối thêm ký tự lạ; sau đó xuất hiện transcript tiếng nước ngoài | Bot hỏi làm rõ, sau đó có lượt trả lời “chưa có thông tin” bị ngắt. | Không kết luận | Có dấu hiệu STT không ổn định hoặc retrieval hụt; không tính câu này là thành công. |
| 4 | — (ngắt lời bot khi đang trả lời) | Có lượt người dùng mới khi assistant turn mang `interrupted=true` | Bot bị ngắt giữa câu và nhận câu hỏi tiếp theo. | Ngắt lời được ghi nhận | Transcript `ba80c03c`; kiểm tra theo cờ interrupted trong log. |
| 5 | “Dạ hôm nay bao nhiêu?” | Dạ hôm nay bao nhiêu? | Hỏi người dùng làm rõ đang hỏi ngày hay lịch học. | Hỏi lại phù hợp | Câu hỏi mơ hồ, transcript `ba80c03c`. |

### Lượt đo 5 câu — cấu hình A

Transcript `86a76d48` có năm lượt hỏi liên tiếp với `.env` hiện tại: model `gpt-4.1-mini`, `VAD_STOP_SECS=0.2`, `LLM_MAX_TOKENS=300`. Bốn câu nhận câu trả lời phù hợp; câu tìm tài liệu học thuật bị từ chối nhầm (4/5). STT thêm cụm tiếng Hàn trước câu đầu nhưng vẫn nhận ra câu hỏi chính.

JSONL ghi lúc chốt lượt người dùng và kết thúc lượt trợ lý, không ghi âm thanh đầu tiên. Hiệu số năm lượt là **12.781, 12.001, 12.295, 8.160 và 12.696 giây**, trung bình **11.587 giây**. Đây là thời gian đến khi bot nói xong, không phải latency đến tiếng đầu tiên và không dùng thay cho chỉ số rubric.

### Lượt đo 5 câu — cấu hình B

Transcript `759268f3` được ghi khi `.env` đặt `VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=300`, model `gpt-4.1-mini`. Năm câu mục tiêu được nhận dạng là thời khóa biểu, giấy xác nhận, khôi phục mật khẩu, tài liệu học thuật và học nhóm. Bốn câu nhận câu trả lời phù hợp; câu tài liệu học thuật bị từ chối nhầm (4/5). Lượt thử đầu câu học thuật bị STT nhận thành “tài liệu ảo thuật” và bị từ chối phù hợp với transcript đó; khi hỏi lại đúng câu, agent vẫn từ chối nhầm.

Thời gian từ lúc chốt lượt người dùng đến lúc lượt bot kết thúc của năm lượt mục tiêu lần lượt là **12.852, 13.633, 12.274, 7.570 và 11.662 giây**, trung bình **11.598 giây**. Chỉ số này không phải latency đến âm thanh đầu tiên.

### Lượt đo 5 câu — cấu hình C

Năm lượt tiếp theo trong transcript `759268f3` được hỏi sau khi đặt `VAD_STOP_SECS=0.2`, `LLM_MAX_TOKENS=150`, model `gpt-4.1-mini`. Bốn câu nhận câu trả lời phù hợp; câu tài liệu học thuật vẫn bị từ chối nhầm (4/5). Không có cờ `interrupted=true` trong năm câu này.

Thời gian từ lúc chốt lượt người dùng đến khi lượt bot kết thúc lần lượt là **12.963, 11.725, 10.825, 6.877 và 10.850 giây**, trung bình **10.648 giây**. So với A, chỉ số kết thúc lượt thấp hơn `0.939s`; do không ghi âm thanh đầu tiên, không kết luận đây là giảm latency TTFB.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 4/5 ở lượt đo cấu hình A; một câu bị từ chối nhầm |
| Từ chối đúng (ngoài phạm vi) | 1/1 câu giá vàng trong transcript |
| Câu bịa thông tin | Không thấy trong các lượt đã xem; mẫu nhỏ, không khẳng định tổng quát |
| Lỗi STT làm hỏng câu trả lời | 1 lượt có ký tự lạ và transcript tiếng nước ngoài; nguyên nhân chưa xác định chắc chắn |
| Latency đến âm thanh đầu tiên | Chưa đo; timestamp JSONL không đánh dấu thời điểm âm thanh đầu tiên |
| Thời gian đến khi bot nói xong, 5 câu cấu hình A | Trung bình 11.587 giây; không thay cho latency |
| Thời gian đến khi bot nói xong, 5 câu cấu hình B | Trung bình 11.598 giây; không thay cho latency |
| Thời gian đến khi bot nói xong, 5 câu cấu hình C | Trung bình 10.648 giây; không thay cho latency |

## 4. Phân tích lỗi

1. **Nhận dạng câu hỏi tài liệu học thuật không ổn định:** transcript có ký tự lạ và câu tiếng nước ngoài; khi người dùng lặp lại câu, agent từ chối. Chưa thể phân biệt lỗi STT với retrieval nếu không có audio đối chiếu và tool score. Nên nói lại trong môi trường yên tĩnh và kiểm tra `voice-agent ask "tìm tài liệu học thuật bằng cách nào"`.
2. **Turn-taking:** log ghi nhận assistant turn bị `interrupted=true` và có lượt người dùng mới. Đây là bằng chứng sự kiện ngắt lời được ghi nhận, nhưng không đo được độ trễ dừng âm thanh.
3. **Latency:** logger chỉ ghi timestamp khi lượt kết thúc, không ghi thời điểm phát âm thanh đầu tiên. Ba bộ số hiện có là thời gian hoàn tất lượt, không phải TTFB; cần bấm giờ tiếng đầu tiên hoặc bổ sung metric khi chạy lại.

## 5. Bài nâng cao C — đo latency tự động

Đã bổ sung `TurnLatencyObserver` vào pipeline Pipecat. Observer theo dõi
`UserStoppedSpeakingFrame` và `BotStartedSpeakingFrame`, ghi từng giá trị
`latency_secs` vào transcript JSONL bằng event `latency`.

Chạy tổng hợp sau một hoặc nhiều phiên:

```text
voice-agent latency logs/transcript-*.jsonl
```

Lệnh in số lượt, latency trung bình, p50 và p90. Đây là metric
user-stop → bot-start, tương ứng thời gian bot phát âm thanh đầu tiên.
Chưa có số runtime mới trong workspace, nên không coi các con số ba cấu hình
cũ ở phần trên là TTFB. Khi chạy phiên thật, dùng output của lệnh `latency`
để cập nhật bảng cấu hình thay vì bấm giờ thủ công.

### Số liệu trước/sau

| Chỉ số | Trước | Sau |
| --- | ---: | ---: |
| Bộ eval retrieval | 22/22 (100%) | 23/23 (100%) |
| Câu "tìm tài liệu học thuật bằng cách nào" | Chưa có trong eval | Đạt đúng mục tài liệu học thuật |
| Test tự động tổng | 53 passed | 56 passed |

Bổ sung heading/alias và câu eval giúp câu paraphrase tài liệu học thuật
được đo lặp lại thay vì chỉ quan sát ở một transcript; metric latency thực
vẫn cần chạy phiên thoại mới vì dữ liệu transcript cũ không ghi âm thanh đầu tiên.
