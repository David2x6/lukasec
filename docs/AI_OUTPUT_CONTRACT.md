# AI Output 2.0.0

[Schema](../contracts/ai_output.schema.json) giữ nhánh lịch sử và nhánh hoàn tất 2.0.0. Phân biệt phiên bản input thu thập, phiên bản phương pháp và phiên bản đầu ra.

- Provider nhận quyết định gồm scenario, synthesis, priority và emphasis. Server ứng dụng kiểm tra enum theo bằng chứng, liên kết ID với trường đúng và dựng báo cáo. Không cho model ghi đè dữ kiện, severity hoặc coverage.
- Báo cáo gồm assessment_id, model, analysis_status, methodology_version, configuration, scope, coverage, broader_coverage, criteria, positive_findings, findings, overall_risk, scenario, decision, synthesis_mode, summary, recommendations, unknown_information và limitations.
- Mỗi tiêu chí có criterion, observation, status, evidence_refs và knowledge_refs. Hiển thị UNKNOWN hoặc NOT_APPLICABLE khi thích hợp. Các mục không quan sát được có thể có danh sách refs rỗng. Kịch bản có condition, likelihood, impact và hai danh sách refs.
- LOW cần bằng chứng tích cực, coverage đủ và không cần finding âm. MEDIUM/HIGH cần finding phù hợp. INSUFFICIENT_EVIDENCE không tạo finding rủi ro. generative là câu được chấp nhận, extractive là câu thuộc danh sách đã kiểm chứng.
- Validator dựng lại báo cáo từ quyết định và input, đối chiếu toàn bộ đối tượng. Khớp JSON đơn thuần chưa đủ. Bộ lọc văn bản có giới hạn và không chứng minh mọi phát biểu tự nhiên.
- Lỗi provider không sinh mức. Báo cáo lịch sử chỉ dùng đối chiếu. Xem [phương pháp](SECURITY_ASSESSMENT_METHODOLOGY.md) và [hướng dẫn](AI_INTEGRATION_GUIDE.md).
