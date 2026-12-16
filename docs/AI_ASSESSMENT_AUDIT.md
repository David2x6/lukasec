# Kiểm toán AI đánh giá Wi-Fi

Ngày 17/12/2026 · Secure Wave Analyzer · Ubuntu. Đọc cùng [phương pháp](SECURITY_ASSESSMENT_METHODOLOGY.md) và [số đo](AI_EVALUATION_REPORT.md).

## Phase 1 — Kiểm kê

Launcher `Chay_Qwen_Ubuntu.sh` gọi `~/ATM-Qwen-Ubuntu/chay.sh`. Thư mục làm việc ban đầu và bản cài không chứa metadata Git hay AGENTS.md áp dụng. Bản đối chiếu của [ATMKD](https://github.com/Sugar062/ATMKD) là `feat/local-qwen` ở `9abb869392f7ac79eb91ac9d13a1ec7795492a63`, main quan sát ở `0c649862b4b5ee761fcb28ef992d44a9eb2dff05`. Bản cài đã khác upstream. Mốc “trước” là bản cài được sao lưu ngay trước sửa, không đồng nhất với commit trên GitHub. Không sửa collector, không gửi hồ sơ ra ngoài. Không có báo cáo AI_EVALUATION_REPORT.md ở mốc này.

Đã đối chiếu input, output, rubric, schema, prompt, providers, các kiểm tra kỹ thuật, pipeline lưu và chạy lại, Kết quả phân tích, Lịch sử, 33 chủ đề Knowledge cùng chỉ mục nguồn. Có 16 phiên trong thư viện và 22 Assessment trong hai ZIP riêng biệt. Loại ZIP trùng. Có 38 ID phân biệt, 37 đầu vào có quảng bá hợp lệ. Bản sao thí nghiệm và đầu ra thô nằm riêng trong thư mục riêng tư của người dùng. Không đính kèm định danh mạng trong gói mã.

### AI thật sự nhận gì?

1. `application/wifi_evidence` dựng Full, Compact, các kiểm tra, danh sách kiến thức liên quan. `ai_input.json` là đối tượng gồm `evidence` và `knowledge`. Hồ sơ có thể chứa metadata quản lý, Connected và các kiểm tra mà model không được nhận.
2. Upstream giới hạn adapter vào advertisement-only. Bản cài cũ đã cho phép chiếu phần quảng bá từ hồ sơ nâng cao. Ví dụ mẫu nội bộ số 06 có 12 trường chọn lọc và 8 tóm tắt. Các sự kiện, IP, trạng thái phiên và toàn bộ tài liệu tham chiếu không phải ngữ cảnh suy luận của LoRA. Việc mở được một hồ sơ Connected không chứng minh model hiểu toàn bộ phiên.
3. Bản mới dùng `ai_core/decision.py::task`. Mô hình nhận tiêu chí quảng bá theo biến thể, ID, mức bao phủ liên kết, tóm tắt có ID, điều kiện và tác động các kịch bản hợp lệ, hành động và góc nhìn được phép. Các hàng trùng nội dung được gộp nhưng giữ refs. Không gửi tên mạng, BSSID, gói thô, IP, ghi chú router hoặc sự kiện ngắt kết nối. Xem **Kết quả phân tích → Đầu vào AI**. Lần chọn câu thay thế chỉ nhận các hàng bằng chứng, kịch bản và hai câu phù hợp.
4. Cả hai provider kiểm tra nguồn kiến thức cục bộ trước khi suy luận. `knowledge_base/briefs.py` chứa 16 tóm tắt có ID nằm trong chỉ mục. Chỉ những ID cần thiết mới vào prompt. Connected security chỉ hiển thị cục bộ. Phần ngữ cảnh quản lý và mạng IP được giữ để tra cứu.

## Phase 2 — Tái hiện và nguyên nhân

**Lịch sử thực tế** gồm 14 đầu ra đã lưu, trong đó 6 HIGH, 1 LOW, 7 INSUFFICIENT_EVIDENCE. Hai phiên khác không có đầu ra. Cả 6 HIGH chỉ trích dẫn PMF false. Nạp đúng input của từng phiên và chạy validator cùng schema sinh câu của bản sao cũ cho kết quả chấp nhận cả 6. Với bản sao đối chứng đổi thành LOW và danh sách finding rỗng, cả hai bước đều từ chối. Trạng thái từ chối kết luận được chấp nhận. Không chỉnh file gốc.

| Vị trí trước khi sửa | Quan sát có thể kiểm tra | Hệ quả |
|---|---|---|
| processing/methodology.py | LOW yêu cầu một thiếu sót nhẹ | Không có cách trình bày LOW có căn cứ tích cực mà không thêm thiếu sót |
| ai_core/prompt.py và ai_core/providers/structured_output.py | Yêu cầu mức của finding khớp nhãn, minItems bằng 1 cho cả ba mức | Cấu hình tốt dễ rơi vào từ chối hoặc tìm điểm yếu gượng ép |
| processing/validate_ai_output.py | Kiểm tra đúng giá trị, ID và severity tương ứng, thiếu kiểm tra điều kiện áp dụng PMF theo profile | Trích đúng một bit vẫn cho phép suy luận HIGH sai |
| application/wifi_evidence/library.py và GUI cũ | Tính lại nhãn theo bộ review ở giao diện, kể cả HIGH khi thấy WPA1, tách khỏi đáp án Qwen | Người dùng khó phân biệt nhận xét của quy tắc và AI |

**Chạy lại mốc cũ** trên cùng 6 input PMF chỉ ra 6 lần từ chối kết luận. Bản cài đã có lời nhắc xử lý PMF trước đợt kiểm toán này. Không chứng minh được model hiện tại luôn sinh HIGH. Không thấy đường mặc định HIGH khi lỗi. Không thấy bằng chứng đủ để quy kết cho tập huấn luyện hoặc khẳng định model coi mọi null là false.

**Ví dụ lỗi khác** trong phép chạy ghép cặp. Mẫu Advanced số 00 nhận LOW trong khi tóm tắt nói “This legacy configuration does not justify a LOW risk rating alone.” Hai mẫu Passive số 02 và 03 gọi CCMP-128 là cũ và PMF tùy chọn khi MFPC=false, MFPR=false. Mẫu Advanced số 08 nhận HIGH với lý do coi CCMP-128 là cipher cũ. WPA1 và cipher là hai thuộc tính độc lập. Kiểm tra schema đơn thuần đã bỏ lọt cả ba.

## Mô hình và giới hạn chứng minh

GPU NVIDIA RTX 3060 Laptop 6 GB. Qwen3-1.7B + PEFT LoRA rank 8, q_proj/v_proj, 56 lớp adapter. Đối chiếu 112 tensor với tệp riêng và thử bật/tắt/bật lại cho thấy adapter thực sự tác động lên logits. Không có tập huấn luyện, nhãn, tỷ lệ chia tập hoặc thông tin đủ để xác nhận cách lượng tử hóa khi huấn luyện. Không khẳng định đã huấn luyện trên phương pháp 2.0, Advanced hay Connected. Không huấn luyện lại.

Bộ thử cho thấy model dùng được cho việc chọn kịch bản có giới hạn, ưu tiên hành động và diễn giải có kiểm tra. Khả năng viết tự do còn hạn chế. 12/37 đầu ra cuối dùng câu có sẵn sau lần kiểm tra đầu. Các phép đo là của hệ thống kết hợp. Không dùng để tuyên bố độ chính xác của Qwen độc lập hay hiệu quả nhân quả của fine-tuning. Nếu cần diễn giải mở, bước tiếp theo là đối chiếu mù trên cấu hình được quản trị viên xác nhận và cùng bộ test giữ riêng trước khi thay model. Chưa có căn cứ buộc phải thay phần cứng.

Hai phase đầu chỉ đọc và tái hiện trên bản sao. Các thay đổi từ phase 3 trở đi được liệt kê trong [nhật ký](../FILE_CHANGE_LOG.md).
