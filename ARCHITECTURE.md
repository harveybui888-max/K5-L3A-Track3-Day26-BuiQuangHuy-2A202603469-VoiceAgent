# Hồ sơ kiến trúc — Trợ lý thông tin sinh viên

Tài liệu mô tả cấu hình trong `.env.example` và pipeline hiện có. Các số liệu runtime không được điền khi chưa chạy phiên thoại thật.

## 1. Tổng quan hệ thống

Domain là hướng dẫn tổng quát về dịch vụ sinh viên: cổng thông tin, học vụ, hỗ trợ công nghệ, thư viện và an toàn. Người dùng mục tiêu là sinh viên cần tìm đúng kênh và quy trình. Trợ lý không truy cập hồ sơ cá nhân, lịch thi hay giao dịch tài chính.

```mermaid
flowchart LR
    M[Micro trình duyệt] --> W[WebRTC]
    W --> V[Silero VAD / user aggregator]
    V --> S[OpenAI STT]
    S --> L[OpenAI LLM]
    L <-->|search_knowledge| K[(knowledge/faq.md)]
    L --> T[OpenAI TTS]
    T --> W --> O[Loa trình duyệt]
    V -. sự kiện lượt .-> J[(logs/transcript-*.jsonl)]
    L -. sự kiện lượt .-> J
```

## 2. Thành phần và cấu hình

| Thành phần | Provider / model cấu hình | Tham số chính | Lý do |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `STT_PROVIDER`, `STT_MODEL` | Cấu hình mặc định của starter kit, hỗ trợ nhận dạng đầu vào tiếng Việt qua API. |
| LLM | OpenAI `gpt-4.1-mini` | temperature `0.3`, max tokens `300` | Dùng model hội thoại có function calling; giới hạn đầu ra hợp lý cho thoại. |
| TTS | OpenAI `gpt-realtime-2.1-mini`, voice `marin` | speed `1.0`; hướng dẫn tiếng Việt | Cấu hình mặc định để trả lời bằng âm thanh. Chưa xác minh bằng phiên chạy của bài nộp. |
| VAD / turn-taking | Silero VAD | stop `0.2s`, confidence `0.7`, interruptions `true` | Giữ mặc định starter kit để có điểm bắt đầu tái lập; cần thử với giọng nói và môi trường thực. |
| Knowledge base | 20 mục hướng dẫn, tự biên soạn cho lab; không phải chính sách chính thức của trường | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Giữ phạm vi an toàn, chuyển câu hỏi cá nhân sang cổng chính thức. |
| Latency observer | `TurnLatencyObserver` trong `src/voice_agent/latency.py` | `UserStoppedSpeakingFrame` → `BotStartedSpeakingFrame` | Ghi latency đến âm thanh đầu tiên thật, không đo thời gian kết thúc lượt. |

## 3. Grounding và an toàn

System prompt yêu cầu trả lời tiếng Việt, ngắn gọn, không markdown, và gọi `search_knowledge` trước mọi câu hỏi kiến thức. Tool trả về các mục khớp theo unigram/bigram và điểm IDF; heading có trọng số cao hơn phần thân. Nếu `found=false`, prompt quy định từ chối lịch sự. Câu chào, cảm ơn và tạm biệt không cần tra cứu. Câu mơ hồ cần hỏi lại.

Transcript chỉ ghi nội dung lượt người dùng và trợ lý vào JSONL; không ghi audio hoặc API key. Tài liệu yêu cầu xoá dữ liệu nhận dạng cá nhân trước khi trích transcript. KB không chứa số liệu cá nhân hay thông tin cần xác thực. Các nội dung quy trình cần xác minh với kênh chính thức.

## 4. Thí nghiệm tuning

Transcript thực của phiên demo có trong `logs/`: có lượt trả lời đúng, từ chối ngoài phạm vi và cờ `interrupted=true`. Chưa ghi nhận ba vòng tuning có ít nhất năm câu/cấu hình, nên latency và tỷ lệ chất lượng mỗi cấu hình vẫn chưa đo. Ba cấu hình dưới đây là kế hoạch chạy có kiểm soát. Đo latency từ lúc ngừng nói đến âm thanh đầu tiên, dùng cùng máy, mạng và tai nghe.

| # | Cấu hình cần chạy | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| A | Đã chạy: VAD `0.2s`, model `gpt-4.1-mini`, max tokens `300` | Chưa đo đến âm thanh đầu tiên | Chưa có lượt ngắt trong 5 câu | 4/5 | Transcript `86a76d48`; thời gian đến khi bot nói xong TB 11.587s, không phải latency. Một câu tài liệu học thuật bị từ chối nhầm. |
| B | Đã chạy: VAD `0.6s`, model `gpt-4.1-mini`, max tokens `300` | Chưa đo đến âm thanh đầu tiên | Chưa có lượt ngắt trong 5 câu | 4/5 | Transcript `759268f3`; thời gian đến khi bot nói xong TB 11.598s, không phải latency. Câu học thuật bị từ chối nhầm; lần đầu STT nghe thành “tài liệu ảo thuật”. |
| C | Đã chạy: VAD `0.2s`, model `gpt-4.1-mini`, max tokens `150` | Chưa đo đến âm thanh đầu tiên | Chưa có lượt ngắt trong 5 câu | 4/5 | Transcript `759268f3`; thời gian đến khi bot nói xong TB 10.648s, không phải latency. Câu tài liệu học thuật vẫn bị từ chối nhầm. |

**Kết luận:** retrieval offline hiện đạt 22/22. Ba vòng thử cho thời gian từ lúc chốt lượt hỏi đến khi bot nói xong lần lượt là A `11.587s`, B `11.598s`, C `10.648s`; cấu hình C ngắn hơn khoảng `0.94s` so với A trong chỉ số này, với độ đúng 4/5 như hai cấu hình còn lại. Đây không phải latency đến âm thanh đầu tiên, do vậy chưa đủ để kết luận C giảm latency theo rubric. Cả ba lần đều từ chối nhầm câu về tài liệu học thuật; cần cải thiện retrieval rồi đo lại nếu muốn chọn cấu hình tối ưu.

## 5. Chính sách lỗi

| Tình huống | Hành vi mong muốn | Trạng thái kiểm chứng |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý hỏi về chủ đề có trong hướng dẫn | Đã thấy từ chối câu giá vàng trong transcript `ba80c03c`. |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | Đã thấy câu mơ hồ được hỏi lại; một câu khác có STT bất thường cần kiểm tra thêm. |
| Người dùng ngắt lời | Dừng lời bot và nhận lượt mới khi interruptions bật | Transcript có `interrupted=true` và lượt người dùng tiếp theo; âm thanh dừng tức thời chưa được đo. |
| Provider lỗi 401/429/timeout | Dừng hoặc báo lỗi rõ trong log; người dùng kiểm tra key/quota/kết nối | Chưa kiểm tra runtime. |
| Người dùng im lặng lâu | Không tự tạo câu trả lời; giữ kết nối đến khi có lượt mới hoặc client đóng | Chưa kiểm tra runtime. |

## 6. Tái lập

- Python: dự án yêu cầu `>=3.11,<3.15`; CI cấu hình Python 3.12.
- Pipecat: dependency khai báo `pipecat-ai[openai,anthropic,deepgram,cartesia,runner,silero,webrtc]>=1.18,<2`; chưa có lockfile nên phiên bản cài thực tế phụ thuộc thời điểm cài.
- Môi trường được tham chiếu: `.env.example`; không lưu key thật trong repo.
- Chạy offline: `voice-agent eval`; chạy giao diện: `voice-agent run`, mở `http://localhost:7860/client`.
- Phần cứng, mạng, phiên bản cài thực tế và số đo latency: chưa được ghi nhận trong workspace.
