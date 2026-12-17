# Lịch sử phiên bản

## [LukaSec 2.0.0](https://github.com/tuicodengu/lukasec/releases/tag/v2.0.0) · 17/12/2026

- Giao diện tiếng Việt hiển thị riêng cơ chế bảo vệ, rủi ro liên kết và mức độ đầy đủ của bằng chứng.
- Hỗ trợ nhập tệp PCAP và PCAPNG, xem tiêu chí đánh giá và mở lại hồ sơ trong lịch sử.
- Tích hợp Qwen3-1.7B và LoRA chạy cục bộ trên CPU hoặc GPU NVIDIA tương thích.
- Cung cấp bộ cài cho Ubuntu 24.04 LTS, hướng dẫn PDF và mã SHA-256 cho các tệp phát hành.

Xem [phương pháp đánh giá](docs/SECURITY_ASSESSMENT_METHODOLOGY.md) và [kết quả thực nghiệm](docs/AI_EVALUATION_REPORT.md).

## Lịch sử dự án gốc

Mục bên dưới ghi lại phiên bản của [Secure Wave Analyzer](docs/UPGRADE_REPORT_V2.md). LukaSec có hệ thống phiên bản riêng.

### Secure Wave Analyzer 2.1.0 - AI Edition V2 - 2026-12-07

- Added explicit Chat Completions and Responses API adapters, optional SSE, model catalog fetching and masked TOML provider import.
- Simplified Basic/Advanced AI settings; protected custom headers alongside API keys; added specific diagnostics, origin confirmation and no automatic inference retry.
- Unified Analyze Network with optional consented AI, retained offline rules, separate retry and one saved assessment per operation.
- Added readable Overview and complete Technical Details, grouped manual input and import summaries.
- Reduced navigation to six pages; combined history/reports, local-time display, scope-aware comparison and direct selected-record export.
- Redesigned PDF as a readable report plus technical appendix; retained CSV/JSON and atomic export.
- Consolidated AI Edition code under src/secure_wave, split active GUI pages and organized user/developer/research/archive documentation.
- Preserved 12 criteria, 18 rules, 9 Quick and 18 Advanced checks, LOW/MEDIUM/HIGH ratings, grouped max-severity logic, the original 53 tests, SQLite history, LICENSE and OUI attribution.
- Documented baseline, regressions, hardware investigation, screenshots and unverified live providers in docs/UPGRADE_REPORT_V2.md.
