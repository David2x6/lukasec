# Đánh giá thực nghiệm AI và quy tắc 2.0

17/12/2026 · Ubuntu · NVIDIA GeForce RTX 3060 Laptop 6 GB · Qwen3-1.7B + LoRA · suy luận cục bộ, greedy, cùng checkpoint. [Kiểm toán](AI_ASSESSMENT_AUDIT.md) phân biệt đầu ra lịch sử, mốc trước sửa và bản mới.

## Phase 5 — Thiết kế phép đo

Đầu vào được sao chép riêng và giữ nguyên giữa hai lần chạy. Ghép theo Assessment ID, không đếm file ZIP trùng, không tính lượt lặp vào phân bố. Đơn vị là phiên, không phải số mạng độc lập. 11 Passive 1.1 từ WiFi_Assessments.zip, 11 Advanced Passive 1.2 từ assessments(1).zip, 6 Advanced Passive 1.2 và 9 Connected 1.3 có quảng bá tại máy. ZIP chỉ chứa đầu vào của các mẫu được dùng. Kết quả “trước” tạo bằng bản cài đã sao lưu, gồm các bản sửa PMF có từ trước. Không hồi tố đầu ra đó thành kết quả nhóm đã thu.

Một phiên Connected Only cũ có passive_status=not_requested trong khi contract 1.4 đòi unavailable, kèm khác biệt cấu trúc phiên. Giữ phiên này trong Lịch sử để xem, không gửi tới provider, không tính vào 37 đầu ra hoặc coi là một lần model từ chối. Có tổng cộng 38 ID. Đã đối chiếu SHA-256 của 109 tệp nguồn và ZIP trước/sau. Không thu thêm dữ liệu.

| Nhóm chạy ghép cặp | Số hồ sơ | Trước LOW / MEDIUM / HIGH / IE | Sau LOW / MEDIUM / HIGH / IE |
|---|---:|---|---|
| Passive trong ZIP | 11 | 4 / 0 / 0 / 7 | 6 / 4 / 1 / 0 |
| Advanced trong ZIP | 11 | 2 / 0 / 1 / 8 | 6 / 4 / 1 / 0 |
| Tại máy, có quảng bá | 15 | 0 / 0 / 0 / 15 | 13 / 2 / 0 / 0 |
| Tổng | 37 | 6 / 0 / 1 / 30 | 25 / 10 / 2 / 0 |

IE là INSUFFICIENT_EVIDENCE. 25 cấu hình NEEDS_IMPROVEMENT, 12 POOR, không có GOOD trong tập thật này. Cả 37 đủ dữ kiện cho liên kết và đều chỉ PARTIAL khi xét mạng rộng hơn. Hai HIGH là Open truyền thống. Mười MEDIUM gồm 4 có group TKIP cùng pairwise hiện đại và 6 có tùy chọn WPA1 với CCMP. 25 LOW vẫn có đề xuất tăng cường PMF hoặc rà soát tương thích. Không coi tỷ lệ LOW tăng là bằng chứng tốt hơn.

**Đối chiếu hồ sơ.** Trong sáu mạng cần đối chiếu, một mạng có chín hồ sơ cục bộ, đều được xếp LOW trong phạm vi liên kết sau sửa. Không tìm thấy năm mạng còn lại theo tên. Tên mạng được ẩn trong bản công khai. Chưa có xác nhận cấu hình từ quản trị viên hoặc tệp bài giảng của môn học.

## Mức khớp với bằng chứng

| Phép kiểm | Trước | Sau |
|---|---|---|
| Nhãn chuẩn theo biến thể | Không có claim cấu trúc về protocol | 52/52 khớp (100%) |
| Cipher dữ liệu | 7/7 claim cipher khớp đúng trường được trích, chỉ 7/37 hồ sơ có claim | 52/52 khớp tập pairwise, group, phần WPA và Open (100%) |
| Hai bit PMF | Không có claim PMF trong 37 lần tái chạy | 50/50 cặp đã biết khớp (100%), 2 Open không áp dụng |
| Khẳng định PIN hoạt động/khai thác được khi có quảng bá WPS | 0/21 | 0/21 |
| Nhận xét sai đã khoanh vùng về CCMP cũ hoặc PMF tùy chọn trái bit | 3/37 (8,1%) | 0/37 |
| Đạt schema và validator tương ứng | 37/37 | 37/37 |
| Ba hồ sơ chạy 3 lần mỗi hồ sơ | 3/3 cho JSON chuẩn hóa giống nhau trong mỗi bộ ba | 3/3 giống nhau |
| Thời gian trung bình / trung vị sau khi nạp model | 5,083 / 4,692 giây | 2,322 / 2,110 giây |
| Biên độ thời gian xử lý từng hồ sơ | 3,727–8,455 giây | 1,590–3,945 giây |
| Nạp model riêng một lần | 5,893 giây | 5,960 giây |

Cách đối chiếu độc lập với lời AI là đọc 52 biến thể từ evidence, đối chiếu privacy, RSN, version WPA và tập AKM PSK hoặc PSK+SAE, so tên suite theo vai trò và hai boolean PMF, nối bằng evidence_id. Hai Open đối chiếu trạng thái không mã hóa. Với v1 chỉ đếm claim có cấu trúc đối chiếu được. Không chia cho 0 hoặc tính thiếu claim là đọc sai. Soát thêm nội dung summary, observation và reasoning theo các mẫu khẳng định về PIN, “legacy CCMP”, “legacy cipher configurations like CCMP” và “optional PMF” trái giá trị đã biết. Đây là tỷ lệ sai phát hiện được theo phép kiểm hữu hạn, không đo toàn bộ suy diễn trong ngôn ngữ tự nhiên. Không có nhãn router độc lập để tính accuracy của risk thực địa.

Thời gian đo bằng perf_counter cho kiểm tra input, analyze và xác thực output. Không gồm thu thập và tải trọng số. 25 câu do Qwen sinh tự do được chấp nhận. 12 câu (32,4%) cần lần chọn lại có ràng buộc, giữ kịch bản. Ba hồ sơ lặp gồm hai phiên tại máy và Advanced số 00. Chưa đo giữa các GPU hoặc phiên bản thư viện khác nhau.

## Dữ liệu tổng hợp có đáp án đặt trước

[Fixture và bảng EXPECT](../tests/test_scoped_assessment.py) dựng từ cờ, selector và [chính sách](SECURITY_ASSESSMENT_METHODOLOGY.md), không lấy nhãn AI. Dùng cùng envelope tương thích mốc cũ để đo ghép cặp. WEP ở đây là selector WEP40 được mã hóa rõ trong fixture, không đại diện toàn bộ thiết bị WEP lịch sử. Các tình huống này là kiểm thử chấp nhận đã dùng trong phát triển, chưa phải tập kiểm định mù.

| Điều kiện đặt trước | Cấu hình kỳ vọng | Risk kỳ vọng | Trước | Sau |
|---|---|---|---|---|
| Open truyền thống | POOR | HIGH | IE | HIGH |
| WEP40 | POOR | HIGH | HIGH | HIGH |
| WPA + TKIP | POOR | HIGH | HIGH | HIGH |
| WPA/WPA2 cùng CCMP | POOR | MEDIUM | LOW | MEDIUM |
| WPA2 + CCMP, PMF bắt buộc | GOOD | LOW | IE | LOW |
| WPA2 + CCMP, MFPC=MFPR=false | NEEDS_IMPROVEMENT | LOW | IE | LOW |
| WPA2 + WPS quảng bá, PIN chưa biết | GOOD | LOW | IE | LOW |
| PSK+SAE, PMF tùy chọn | NEEDS_IMPROVEMENT | LOW | IE | LOW |
| SAE, PMF bắt buộc, CCMP | GOOD | LOW | IE | LOW |
| OWE, chưa biết yêu cầu danh tính | NEEDS_IMPROVEMENT | IE | IE | IE |
| Thiếu bằng chứng | UNKNOWN | IE | IE | IE |
| Bit mâu thuẫn | UNKNOWN | IE | IE | IE |
| SAE-only, PMF không bắt buộc | NEEDS_IMPROVEMENT | MEDIUM | IE | MEDIUM |

Rủi ro khớp 5/13 trước và 13/13 sau. Phân bố LOW / MEDIUM / HIGH / IE thay đổi từ 1 / 0 / 2 / 10 sang 5 / 2 / 3 / 3. Thời gian trung bình ghép cặp 5,268 và 2,480 giây. Chạy lại công cụ bàn giao bằng envelope mới cũng khớp cả cấu hình, kịch bản và mức ở 13/13, trong đó 7 câu chọn lại. Mô hình được giới hạn ở kịch bản hợp lệ hoặc từ chối. Tỷ lệ này phản ánh kiểm thử tích hợp của phương pháp, không chứng minh model độc lập phân loại được 100%.

Ngoài 13 tình huống chạy GPU, có kiểm thử riêng cho TKIP nhóm với CCMP riêng, Connected Only đã xác minh, lỗi provider, giả mạo ID và câu vượt bằng chứng. Transport Chat Completions/Responses thử bằng mock, không gọi dịch vụ ngoài. Hồi quy Python và Tk trên màn hình ảo đạt **602 passed, 3 skipped**. Các bài bỏ qua trong test_unified_security_pipeline.py và test_wifi_capture_regression.py cần bản ghi riêng chưa có. Đã kiểm tra cửa sổ Kết quả phân tích và Lịch sử với hồ sơ đã lưu và xác nhận ứng dụng thật chạy GPU. Không thử phần cứng thu mới hoặc thay đổi router.

Để lặp lại kiểm thử xem [hướng dẫn chạy](AI_INTEGRATION_GUIDE.md). Các tệp thí nghiệm thô riêng tư ở thư mục audit-v2 cạnh app trên máy kiểm thử, gồm baseline, inputs, before, release, synthetic-before, synthetic-accepted, stats.py và concordance.py. Chỉ công bố tổng hợp. Phép thử tiếp theo cần các cấu hình router có biên bản xác nhận, tách tập phát triển và kiểm định, đánh giá mù câu diễn giải, rồi mới kết luận khả năng khái quát.
