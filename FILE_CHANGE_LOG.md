# Nhật ký thay đổi 2.0

17/12/2026 · Thay đổi so với bản cài Ubuntu đầu đợt kiểm toán. Mã nguồn bàn giao có cả các sửa đổi cục bộ có từ trước so với upstream feat/local-qwen tại 9abb869. Không gộp main, không push, không đưa trọng số hoặc dữ liệu thực vào gói mã.

| Phase | Việc đã làm và ảnh hưởng | Bằng chứng kiểm tra và giới hạn |
|---|---|---|
| 1. Audit | Đọc launcher, mã cài đặt, bản Git đối chiếu, schema, 33 chủ đề và kho hồ sơ. Chỉ tạo bản sao riêng. | 38 ID, 37 hồ sơ có quảng bá. Thiếu 5 tên được yêu cầu, slide và bộ huấn luyện. |
| 2. Tái hiện | Kiểm tra grammar và validator cũ trên bản sao. Không thay đổi mã ở bước này. | Cả 6 HIGH chỉ do PMF qua kiểm tra cũ. LOW rỗng bị chặn. Mốc tái chạy có hành vi khác lịch sử. |
| 3. Phương pháp | Tách cấu hình, rủi ro và bao phủ. Xác định giả định theo từng kịch bản. | Đối chiếu nguồn và bảng kỳ vọng tổng hợp. Phân mức định tính thuộc đồ án. |
| 4. Tích hợp | Thay task, prompt, provider, điều kiện, kiểm tra, luồng lưu và UI tiếng Anh. Duy trì đọc lịch sử. | Tách lỗi AI với từ chối. Không dùng chi tiết Connected để chấm liên kết quảng bá. |
| 5. Kiểm thử | Chạy lại 37 hồ sơ và 13 ca GPU. Phân biệt group TKIP với lựa chọn pairwise. | 602 đạt, 3 bỏ qua do thiếu capture riêng. 109 tệp nguồn giữ nguyên. Số đo đầy đủ ở AI_EVALUATION_REPORT. |
| 6. Bàn giao | Tài liệu, hướng dẫn, ZIP mã nguồn, checkout cục bộ và chạy lại desktop. | Không gồm checkpoint, dữ liệu cá nhân, môi trường ảo hay khóa. Không thử dịch vụ ngoài hoặc thu trực tiếp. |

## Danh sách tệp và lý do

- `README.md` — Liên kết tài liệu hiện hành, tách bối cảnh lịch sử.
- `ai_core/decision.py` — Dựng input giới hạn, kiểm tra quyết định, câu diễn giải, nguồn và kịch bản.
- `ai_core/input.py` — Chấp nhận đúng hai rubric hiện hành và lịch sử, giữ kiểm tra kỹ thuật.
- `ai_core/prompt.py` — Yêu cầu phân tích có điều kiện, không ép tạo finding âm.
- `ai_core/providers/local_qwen.py` — Suy luận LoRA theo schema và kiểm tra lại câu vượt phạm vi.
- `ai_core/providers/openai_compatible.py` — Dùng cùng dữ kiện và hợp đồng với provider cục bộ.
- `ai_core/providers/structured_output.py` — Giới hạn cú pháp sinh theo lựa chọn động, giữ đọc tương thích.
- `application/wifi_evidence/library.py` — Tách báo cáo riêng, kiểm tra nguồn khớp, đọc lịch sử mà không sửa Assessment.
- `application/wifi_evidence/workflow.py` — Bỏ lớp diễn giải cũ có thể gán nhãn khác kết quả đã xác thực.
- `contracts/ai_output.schema.json` — Thêm nhánh báo cáo 2.0 với điều kiện riêng cho từng mức.
- `contracts/compact_input.schema.json` — Cho phép phiên bản phương pháp mới trong envelope hiện tại.
- `docs/AI_ASSESSMENT_AUDIT.md` — Cập nhật tài liệu bàn giao và giới hạn tương ứng của phiên bản 2.0.
- `docs/AI_EVALUATION_REPORT.md` — Cập nhật tài liệu bàn giao và giới hạn tương ứng của phiên bản 2.0.
- `docs/AI_INPUT_CONTRACT.md` — Cập nhật tài liệu bàn giao và giới hạn tương ứng của phiên bản 2.0.
- `docs/AI_INTEGRATION_GUIDE.md` — Cập nhật tài liệu bàn giao và giới hạn tương ứng của phiên bản 2.0.
- `docs/AI_OUTPUT_CONTRACT.md` — Cập nhật tài liệu bàn giao và giới hạn tương ứng của phiên bản 2.0.
- `docs/DEMO_SCENARIOS.md` — Cập nhật tài liệu bàn giao và giới hạn tương ứng của phiên bản 2.0.
- `docs/KNOWLEDGE_BASE_GUIDE.md` — Cập nhật tài liệu bàn giao và giới hạn tương ứng của phiên bản 2.0.
- `docs/LOCAL_QWEN_SETUP.md` — Cập nhật tài liệu bàn giao và giới hạn tương ứng của phiên bản 2.0.
- `docs/SECURITY_ASSESSMENT_METHODOLOGY.md` — Cập nhật tài liệu bàn giao và giới hạn tương ứng của phiên bản 2.0.
- `gui/assessment_dialog.py` — Chuẩn hóa nhãn, trạng thái và điều hướng tiếng Anh. Không đổi Collector.
- `gui/components.py` — Chuẩn hóa nhãn, trạng thái và điều hướng tiếng Anh. Không đổi Collector.
- `gui/design.py` — Chuẩn hóa nhãn, trạng thái và điều hướng tiếng Anh. Không đổi Collector.
- `gui/main_window.py` — Chuẩn hóa nhãn, trạng thái và điều hướng tiếng Anh. Không đổi Collector.
- `gui/pages/capture_evidence.py` — Chuẩn hóa nhãn, trạng thái và điều hướng tiếng Anh. Không đổi Collector.
- `gui/pages/classroom.py` — Phân biệt ví dụ minh họa với bản ghi thực ngay trên Compare.
- `gui/pages/dashboard.py` — Chuẩn hóa nhãn, trạng thái và điều hướng tiếng Anh. Không đổi Collector.
- `gui/pages/history.py` — Phân biệt mức hợp lệ, chưa đánh giá, cần xem lại và từ chối kết luận.
- `gui/pages/results.py` — Hiển thị ba chỉ số, kịch bản, refs, giới hạn, input hiện hành và phản hồi cũ.
- `gui/pages/scanner.py` — Chuẩn hóa nhãn, trạng thái và điều hướng tiếng Anh. Không đổi Collector.
- `gui/pages/settings.py` — Chuẩn hóa nhãn, trạng thái và điều hướng tiếng Anh. Không đổi Collector.
- `knowledge_base/briefs.py` — Tóm tắt kiến thức theo ID liên quan và kiểm tra ID thiếu.
- `processing/methodology.py` — Tách phiên bản policy khỏi phiên bản input, cho phép LOW có căn cứ tích cực.
- `processing/scoped_assessment.py` — Xây dựng tiêu chí từng biến thể, bao phủ và điều kiện rủi ro riêng cho liên kết.
- `processing/validate_ai_output.py` — Xác thực lại toàn bộ báo cáo v2 theo input, giữ nhánh cũ.
- `tests/test_assessment_workflow.py` — Cập nhật kỳ vọng hồi quy cho giao diện tiếng Anh, provider hoặc luồng kết quả mới.
- `tests/test_connected_assessment.py` — Cập nhật kỳ vọng hồi quy cho giao diện tiếng Anh, provider hoặc luồng kết quả mới.
- `tests/test_scoped_assessment.py` — Kỳ vọng đặt trước, lỗi provider, giả mạo, Connected Only và mã hóa nhóm.
- `tests/test_unified_security_pipeline.py` — Cập nhật kỳ vọng hồi quy cho giao diện tiếng Anh, provider hoặc luồng kết quả mới.
- `tests/test_upgrade_workflow_ui.py` — Cập nhật kỳ vọng hồi quy cho giao diện tiếng Anh, provider hoặc luồng kết quả mới.
- `tools/evaluate_assessment.py` — Đo lặp offline trên fixture hoặc hồ sơ được cung cấp, không lưu dữ liệu nguồn.
- `FILE_CHANGE_LOG.md` — Tổng hợp thay đổi, tác động và giới hạn theo phase.
- `../HUONG_DAN_AI_UBUNTU.md` và `../KIEM_TRA_QWEN_LORA.md` — Đồng bộ hướng dẫn khởi chạy và xác minh adapter ở lớp đóng gói.

Giữ nguyên processing/technical_rules.py để bảo toàn kiểm tra kỹ thuật đã lưu. Phần đánh giá theo phạm vi dùng lại selector, profile và PMF hiện có. Không sửa bản gốc, archive đã tải, collector, tham số model hoặc tập huấn luyện.

Ảnh giao diện trong `docs/assets/assessment-v2/` gồm `low.png`, `criteria.png`, `medium.png` và `connected-only.png`. Các ảnh đã ẩn tên phiên để dùng cho tài liệu demo. Đã chạy lại hồi quy từ bản giải nén của gói nguồn.

## Cập nhật giao diện tiếng Việt

- Việt hóa thanh điều hướng, nhãn, xác nhận, thông báo và phần phân tích trong gui/main_window.py, gui/components.py, gui/design.py, gui/assessment_dialog.py cùng các trang scanner, capture_evidence, results, classroom, history, dashboard, settings và assessment.
- Thêm gui/vietnamese.py để diễn giải tình huống đã xác thực, mức đánh giá, giới hạn, khuyến nghị và 33 chủ đề kiến thức. Giữ phản hồi gốc và mã kỹ thuật. Không thay đổi quy tắc, trọng số hay hồ sơ.
- Cập nhật hướng dẫn sử dụng, kịch bản trình bày, các tài liệu có nhắc đến nhãn giao diện, ảnh minh họa và các bài kiểm thử giao diện. Thêm tests/test_vietnamese_display.py để xác nhận phần hiển thị không làm đổi báo cáo.

## 17/12/2026 · Rút gọn phần nhập tệp và đọc kết quả

- `gui/pages/capture_evidence.py` ưu tiên chọn tệp, chọn mạng và phân tích. Khi chỉ có một mạng, ứng dụng tự chọn. Công cụ bổ sung nằm trong Tùy chọn.
- `gui/pages/results.py` và `gui/pages/assessment_summary.py` tách kết luận ngắn khỏi tiêu chí, phần so sánh và dữ liệu kỹ thuật. Chỉ hiển thị hai khuyến nghị đầu ở phần tóm tắt. Giữ đầy đủ khuyến nghị trong Tiêu chí.
- `tests/test_assessment_workflow.py` và `tests/test_upgrade_workflow_ui.py` kiểm tra luồng nhập, thay đổi lựa chọn, mở lại kết quả và xem dữ liệu chi tiết.
- Cập nhật `HUONG_DAN_AI_UBUNTU.md` trong gói Ubuntu, `docs/AI_INTEGRATION_GUIDE.md`, `docs/DEMO_SCENARIOS.md`, `docs/AI_ASSESSMENT_AUDIT.md` và ảnh trong `docs/assets/assessment-v2/` để chỉ đúng vị trí thao tác.
- Giữ nguyên phần quét, hồ sơ gốc, mô hình và cách đánh giá rủi ro.

## 17/12/2026 · Đối chiếu tiêu chí và hiển thị số liệu đã thu

- `gui/main_window.py`, `gui/design.py` bỏ Tổng quan khỏi thanh điều hướng. Trên Ubuntu, luồng mở trang quét giữ nguyên. Nền tảng khác mở Nhập tệp. Tham số `--demo` mở kết quả và ẩn tên mạng ở tiêu đề.
- `gui/pages/results.py`, `gui/pages/assessment_summary.py` rút ngắn kết luận. Chuyển khuyến nghị, giả định, ghi chú và nguồn sang Chi tiết kỹ thuật. `gui/pages/history.py` và `gui/pages/capture_evidence.py` dùng cùng tên chỉ số.
- `gui/pages/assessment_tables.py` hiển thị tiêu chí, quan sát, điều kiện và trạng thái đã có trong hồ sơ. Thẻ Số liệu mạng thay So sánh, chỉ đọc các trường đã lưu. Không thay đổi bộ thu, suy luận AI hoặc cách xếp mức rủi ro.
- `tests/test_upgrade_workflow_ui.py` kiểm tra điều hướng, phiên trống, kết luận ngắn, tiêu chí và số liệu thiếu. Cập nhật `HUONG_DAN_AI_UBUNTU.md`, `docs/DEMO_SCENARIOS.md`, `docs/AI_INTEGRATION_GUIDE.md` và hình minh họa trong `docs/assets/assessment-v2/`.

## 17/12/2026 · Nêu cơ chế bảo vệ và hạn chế theo từng mạng

- `gui/pages/assessment_summary.py` trình bày chuẩn Wi-Fi, xác thực, mã hóa riêng và nhóm, PMF theo dữ liệu quan sát. Mỗi hạn chế lấy từ tiêu chí tương ứng, kể cả khi cùng một mạng có nhiều hạn chế. Dữ liệu mâu thuẫn hoặc chưa xác minh được tách riêng.
- `gui/pages/capture_evidence.py` dùng chung cách diễn giải cho kết quả xem trước khi nhập tệp. Không thay đổi cách quét hoặc xếp mức rủi ro.
- `tests/test_upgrade_workflow_ui.py` bổ sung 13 trường hợp kiểm tra, gồm bản tin lặp, cấu hình hỗn hợp và bộ mã nhóm lỗi thời. Cập nhật `docs/DEMO_SCENARIOS.md` và ảnh `low.png`, `medium.png` trong `docs/assets/assessment-v2/`.

## 17/12/2026 · Hai nút phục vụ trình bày kết quả

- `gui/pages/results.py` thay sáu lệnh trong Tùy chọn bằng Căn cứ đánh giá và Đầu vào AI. Tách dữ liệu đầu vào dựng lại khỏi quyết định AI đã lưu. Bỏ chức năng ghi chú và sao chép trên màn hình này. Giữ mở thư mục và xuất dữ liệu trong Lịch sử. Giữ nguyên hồ sơ cũ.
- `gui/pages/result_design.py` thêm biểu tượng, dải tên mạng, ba thẻ chỉ số và cửa sổ đối chiếu. `gui/components.py` cho phép trang kết quả bố trí tiêu đề cùng hai nút và đặt thanh tiến trình bên dưới trạng thái. `gui/vietnamese.py` cập nhật hướng dẫn xem nguồn.
- `tests/test_upgrade_workflow_ui.py`, `tests/test_assessment_workflow.py` kiểm tra điều hướng, nội dung đầu vào, kết quả đã xác minh, phiên thiếu dữ liệu và xuất qua Lịch sử.
- Cập nhật `HUONG_DAN_AI_UBUNTU.md`, `docs/AI_INTEGRATION_GUIDE.md`, `docs/DEMO_SCENARIOS.md`, `docs/AI_ASSESSMENT_AUDIT.md` và ảnh trong `docs/assets/assessment-v2/`. Không thay đổi bộ thu, mô hình hoặc cách đánh giá.

## 17/12/2026 · Sóng AI và bố cục theo kích thước cửa sổ

- `config/settings.py`, `app.py`, `gui/main_window.py`, `gui/design.py`, `gui/song-ai.png`, `src/secure_wave/reports/security_report.py` cập nhật tên hiển thị, biểu tượng, màu và tiêu đề. Giữ nguyên tên kho mã, dữ liệu, mã định danh và lệnh khởi động. Cập nhật lối tắt ứng dụng trên máy Ubuntu đã cài.
- `gui/pages/results.py`, `gui/pages/result_design.py`, `gui/pages/assessment_summary.py` và `gui/pages/assessment_tables.py` điều chỉnh kích thước chữ, độ rộng và khoảng cách theo cửa sổ. Các thay đổi ở `gui/pages/scanner.py`, `gui/pages/capture_evidence.py` và `gui/pages/settings.py` chỉ áp dụng bảng màu.
- `gui/pages/network_charts.py` vẽ khoảng RSSI và số khung theo loại từ hồ sơ đang mở. Thiếu dữ liệu hoặc tổng số không khớp thì không vẽ tỉ lệ. Không thay đổi mô hình, kết quả xếp loại hoặc dữ liệu đã thu.
- `tests/test_upgrade_workflow_ui.py` kiểm tra số liệu, phiên thiếu trường, số lượng không nhất quán và ba kích thước biểu đồ. Cập nhật README, `HUONG_DAN_AI_UBUNTU.md`, `docs/AI_INTEGRATION_GUIDE.md`, `docs/DEMO_SCENARIOS.md` và ảnh minh họa đã ẩn tên mạng trong `docs/assets/assessment-v2/`.

## 17/12/2026 · Sắp xếp lại trang Quét Wi-Fi và đổi sang xanh dương, trắng

- `gui/pages/scanner.py`, `gui/pages/scan_design.py` và `gui/wifi-start.png` đưa các nút USB cạnh danh sách thiết bị, rút gọn thanh tiến trình, đặt bộ lọc và số lượng bên cạnh danh sách mạng. Hiển thị hướng dẫn riêng khi chưa chọn thiết bị, đang xử lý, chưa có mạng hoặc bộ lọc không khớp. Ẩn bảng và thanh thao tác khi danh sách trống.
- `gui/design.py`, `gui/main_window.py`, `gui/song-ai.png` cập nhật bảng màu, biểu tượng và thanh điều hướng. Các tệp `assessment_summary.py`, `assessment_tables.py`, `capture_evidence.py`, `network_charts.py`, `result_design.py`, `results.py` và `settings.py` trong `gui/pages/` áp dụng màu mới. Giữ màu phân biệt mức rủi ro, bộ thu và cách đánh giá.
- `tests/test_upgrade_workflow_ui.py` kiểm tra các trạng thái danh sách, lọc, chọn thiết bị và nút Dừng bằng dữ liệu mô phỏng. Kiểm tra trực quan ở 1000 × 635, 1210 × 782 và 2494 × 1371. Bộ kiểm thử có 639 ca đạt, 3 ca bỏ qua do thiếu tệp thu riêng.
- Cập nhật `README.md`, `HUONG_DAN_AI_UBUNTU.md`, `docs/DEMO_SCENARIOS.md` và các ảnh trong `docs/assets/assessment-v2/`. Ảnh `scanlist.png` chỉ minh họa bằng dữ liệu mô phỏng.

## 17/12/2026 · Bố cục Kết quả phân tích, Lịch sử và Cài đặt

- `gui/design.py`, `gui/main_window.py`, `gui/pages/result_design.py` và `gui/pages/results.py` bỏ biểu tượng ở thanh điều hướng và nội dung báo cáo. Ghép ba chỉ số thành một hàng, giữ nhãn và màu theo kết quả. Giữ biểu tượng ứng dụng trong hệ điều hành.
- `gui/pages/workspace_design.py` và `gui/pages/history.py` dùng thẻ, thanh lọc, bảng và các nút theo lựa chọn. Gộp hai lệnh xem báo cáo cũ trùng chức năng. Giữ nguyên cách lưu, đọc và xuất hồ sơ.
- `gui/pages/settings.py` tách AI và lưu trữ khỏi phần API bên ngoài. Chỉ hiện các lựa chọn chuyển chế độ phù hợp. Giữ nút lưu và thử kết nối ở cuối thẻ API khi cuộn. Che khóa khi đổi thẻ hoặc rời trang. Chuyển lệnh xóa cấu hình vào cài đặt nâng cao.
- `tests/test_upgrade_workflow_ui.py` kiểm tra giao diện chữ, trạng thái sau khi lọc, lựa chọn chế độ và ẩn khóa. Thử bố cục Lịch sử và Cài đặt ở 1000 × 635, 1210 × 782, 1540 × 850 và 2494 × 1371. Bộ kiểm thử có 642 ca đạt, 3 ca bỏ qua vì thiếu tệp thu riêng.
- Cập nhật `README.md`, `HUONG_DAN_AI_UBUNTU.md`, `docs/AI_INTEGRATION_GUIDE.md`, `docs/DEMO_SCENARIOS.md` và ảnh trong `docs/assets/assessment-v2/`. Ảnh Lịch sử dùng dữ liệu mô phỏng, ảnh Cài đặt dùng đường dẫn minh họa. Không thay đổi bộ thu, mô hình hay phương pháp đánh giá.

## 17/12/2026 · Căn thẳng tiêu đề và làm rõ nhóm điều hướng

- `gui/design.py` tăng cỡ chữ và độ tương phản của **ĐÁNH GIÁ** và **HỆ THỐNG**. Rút nhãn điều hướng thành **Kết quả**. Giữ nguyên tiêu đề **Kết quả phân tích** trong trang.
- `gui/pages/scanner.py`, `gui/pages/capture_evidence.py`, `gui/pages/results.py`, `gui/pages/workspace_design.py` và `gui/pages/settings.py` dùng chung lề, cỡ chữ và cách đặt tiêu đề. Không thay đổi dữ liệu phiên, tên trang nội bộ hay luồng phân tích.
- `tests/test_upgrade_workflow_ui.py` kiểm tra nhãn và căn lề. Đo vị trí thực của năm tiêu đề ở bốn kích thước cửa sổ. Cập nhật ảnh minh họa trong `docs/assets/assessment-v2/`.

## 17/12/2026 · Căn lại thanh điều hướng

- `gui/design.py` dùng một lề cho tên ứng dụng, hai tiêu đề nhóm, năm mục và thông tin mô hình. Năm nút cao bằng nhau và có cùng khoảng cách. Khối thông tin AI nằm dưới Cài đặt.
- `gui/main_window.py` chỉ tô xanh mục đang mở. Khi chuyển trang, kích thước và vị trí của các nút giữ nguyên.
- `tests/test_upgrade_workflow_ui.py` kiểm tra căn lề, độ cao các mục và trạng thái lựa chọn khi chuyển trang. Cập nhật ảnh trong `docs/assets/assessment-v2/`.

## 17/12/2026 · Đổi tên hiển thị thành LukaSec

- `config/settings.py`, `app.py` và `gui/main_window.py` dùng tên LukaSec trên cửa sổ và thanh điều hướng. Cập nhật tên lối tắt trên Ubuntu. Giữ nguyên đường dẫn hồ sơ, cơ sở dữ liệu, khóa lưu trữ và lệnh khởi động.
- `src/secure_wave/reports/security_report.py` cập nhật tên trong báo cáo văn bản, nội dung và tác giả PDF xuất mới. Giữ nguyên tệp báo cáo đã lưu.
- `tests/test_upgrade_workflow_ui.py` và `tests/test_upgrade_persistence_reports.py` kiểm tra tên trên giao diện và báo cáo. Đồng bộ `README.md`, `HUONG_DAN_AI_UBUNTU.md`, `docs/AI_INTEGRATION_GUIDE.md`, `docs/DEMO_SCENARIOS.md` và ảnh minh họa trong `docs/assets/assessment-v2/`.

## LukaSec • Thanh điều hướng và tiêu chí mật khẩu

- Thanh bên co giãn theo cả hai chiều, căn cùng lề cho tiêu đề, nút và thẻ mô hình. Tiêu điểm bàn phím dùng nền màu, không có khung chấm. Thẻ Qwen đặt ở đáy.
- Phiên Có kết nối kiểm tra tiêu chí mật khẩu tại máy. Hồ sơ chỉ ghi một loại kết quả sau khi xác nhận đúng phiên PSK/SAE. AI chọn khuyến nghị độc lập với mức rủi ro liên kết. Thay đổi tương thích với hồ sơ cũ.
- Bổ sung kiểm thử trên dữ liệu mô phỏng cho giao diện, ngưỡng ký tự, mẫu lặp, loại trừ khóa PSK thô, tính riêng tư, đối chiếu đầu ra AI và mở lại lịch sử.
- Các tệp chương trình và kiểm thử đã sửa hoặc bổ sung gồm `ai_core/decision.py`, `ai_core/prompt.py`, `application/wifi_evidence/workflow.py`, `contracts/ai_output.schema.json`, `contracts/compact_input.schema.json`, `gui/assessment_dialog.py`, `gui/design.py`, `gui/pages/assessment_summary.py`, `gui/pages/assessment_tables.py`, `gui/pages/results.py`, `gui/vietnamese.py`, `knowledge_base/briefs.py`, `knowledge_base/index.json`, `knowledge_base/topics/passphrase_policy.md`, `processing/connected.py`, `processing/passphrase_policy.py`, `processing/scoped_assessment.py`, `tests/test_passphrase_policy.py`, `tests/test_upgrade_workflow_ui.py`.

## LukaSec • Hiển thị kết quả mật khẩu khi thiếu thông số phiên

- Giữ kết quả kiểm tra mật khẩu khi đã xác minh hồ sơ cá nhân nhưng hệ điều hành không báo AKM. Không tự điền bộ mã hay phương thức xác thực đã thỏa thuận.
- Bỏ dòng nhận xét độ dài trong hộp nhập. Đưa mục Mật khẩu Wi-Fi vào Kết luận và Tiêu chí. Phiên cũ không có dữ liệu hiển thị trạng thái chưa đánh giá.
- Kiểm thử luồng kết nối mô phỏng khi thiếu AKM, xác nhận dữ liệu cũ giữ nguyên và kiểm tra hộp nhập không còn dòng xem trước.
- Tệp thay đổi gồm `application/wifi_evidence/workflow.py`, `collector/connected_nm.py`, `contracts/compact_input.schema.json`, `gui/assessment_dialog.py`, `gui/pages/assessment_summary.py`, `gui/pages/assessment_tables.py`, `gui/pages/results.py`, `processing/connected.py`, `processing/passphrase_policy.py`, `tests/test_connected_assessment.py`, `tests/test_passphrase_policy.py`, `docs/SECURITY_ASSESSMENT_METHODOLOGY.md`, `docs/AI_INTEGRATION_GUIDE.md`.
