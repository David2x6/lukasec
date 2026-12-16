# Local Qwen3-1.7B + PEFT LoRA

Để cài AI sau khi đã cài LukaSec, chạy `bash cai_dat.sh --ai` cho CPU hoặc `bash cai_dat.sh --ai-cuda` cho NVIDIA. Kiểm tra bằng `bash chay.sh --test`.

Xem [cài đặt và chạy Ubuntu](AI_INTEGRATION_GUIDE.md) và [kết quả GPU](AI_EVALUATION_REPORT.md). Provider nạp checkpoint và adapter từ ổ đĩa cục bộ, không tải mô hình khi thiếu file. Trên hệ điều hành khác, chuẩn bị PyTorch thích hợp, requirements.txt, requirements-ai-local.txt, rồi cấu hình SECURE_WAVE_QWEN_BASE_MODEL và SECURE_WAVE_QWEN_ADAPTER trỏ đến hai thư mục riêng. Chưa kiểm thử lại Windows.

Provider sử dụng phần quảng bá hợp lệ của Passive, Advanced Passive và Connected có quảng bá. Các sự kiện quản lý và chi tiết phiên không vào prompt. Hồ sơ chỉ có kết nối vẫn xem được. Mô hình sử dụng quyết định có cấu trúc và đầu ra cuối 2.0.0. Không có xác nhận về tập huấn luyện hoặc quy trình QLoRA gốc.
