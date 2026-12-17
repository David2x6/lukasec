# LukaSec

[![LukaSec 2.0.0](https://img.shields.io/badge/LukaSec-v2.0.0-0969da)](https://github.com/tuicodengu/lukasec/releases/tag/v2.0.0)
![Ubuntu 24.04 LTS](https://img.shields.io/badge/Ubuntu-24.04_LTS-E95420?logo=ubuntu&logoColor=white)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
[![Giấy phép MIT](https://img.shields.io/badge/License-MIT-16835A)](LICENSE)

**LukaSec giúp bạn đọc và đánh giá cấu hình bảo mật Wi-Fi trên Ubuntu.** Khi mở một tệp Wi-Fi, bạn có thể xem liên kết đang dùng cơ chế bảo vệ nào, vì sao ứng dụng đưa ra mức rủi ro đó và còn thiếu bằng chứng gì.

Giao diện dùng tiếng Việt. Bạn có thể nhập tệp mà chưa cần cài AI. Khi bật phân tích cục bộ, LukaSec chạy Qwen3-1.7B với bộ LoRA đã tinh chỉnh ngay trên máy.

**[Tải mã nguồn ZIP](https://github.com/David2x6/lukasec/archive/refs/heads/main.zip)** · [Cài đặt](#cài-đặt-lần-đầu) · [Hướng dẫn PDF](docs/HUONG_DAN_SU_DUNG_LukaSec.pdf) · [LoRA và SHA-256 của bản gốc](https://github.com/tuicodengu/lukasec/releases/tag/v2.0.0)

![Kết luận của LukaSec với dữ liệu mô phỏng](docs/assets/assessment-v2/ket-luan.png)

*Ảnh minh họa dùng dữ liệu mô phỏng. Chỉ đánh giá mạng và tệp mà bạn có quyền sử dụng.*

## Cài đặt lần đầu

| Bạn muốn làm gì? | Các bước trên Ubuntu |
| --- | --- |
| Mở giao diện và nhập tệp có sẵn | Chạy `bash cai_dat.sh --basic`, sau đó chạy `bash chay.sh`. |
| Phân tích tệp bằng AI cục bộ | Cài bản cơ bản, sau đó làm bước 2 và 3. |
| Dùng USB Wi-Fi tương thích | Cài đầy đủ ở bước 1. Làm thêm bước 2 và 3 nếu cần AI. |

Dùng **Ubuntu Desktop 24.04 LTS x86-64** với Python 3.12 và Internet. Nên dành khoảng 20 GB trống cho mô hình, thư viện và tệp tải tạm. Chạy AI bằng CPU cần ít nhất 8 GiB RAM khả dụng. Giao diện và chức năng nhập tệp có thể hoạt động khi chưa cài AI.

Giải nén ZIP vào thư mục cá nhân, mở Terminal trong thư mục có `cai_dat.sh` và `chay.sh`. Nếu dùng Git, lấy mã nguồn bằng hai lệnh sau.

```bash
git clone https://github.com/David2x6/lukasec.git
cd lukasec
```

### 1. Cài ứng dụng

Để dùng đầy đủ tính năng trên máy có USB Wi-Fi tương thích, chạy lệnh sau bằng tài khoản thường.

```bash
bash cai_dat.sh
```

Ubuntu sẽ hỏi quyền quản trị để cài các gói hệ thống và thành phần hỗ trợ USB Wi-Fi. Nếu có thông báo thiếu quyền Wireshark, làm theo [hướng dẫn Ubuntu](docs/UBUNTU_SETUP.md), đăng xuất rồi đăng nhập lại và chạy `bash cai_dat.sh --check`. Không chạy giao diện bằng `sudo`.

**Nếu chỉ nhập tệp hoặc xem giao diện**, có thể chọn `bash cai_dat.sh --basic` thay cho bước cài đầy đủ. Sau đó dùng `bash chay.sh --demo` để mở trang kết quả. Máy mới chưa có lịch sử. Lệnh này không tạo hồ sơ mẫu.

### 2. Cài AI trên máy

Chọn **một** lệnh phù hợp.

| Máy sử dụng | Lệnh cài |
| --- | --- |
| CPU hoặc chưa rõ loại GPU | `bash cai_dat.sh --ai` |
| GPU NVIDIA hỗ trợ BF16, trình điều khiển tương thích CUDA 12.8 | `bash cai_dat.sh --ai-cuda` |

Trình cài tải [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B) từ nhà phát hành và [LoRA của LukaSec](https://github.com/tuicodengu/lukasec/releases/download/v2.0.0/LukaSec-LoRA.zip) từ GitHub, kiểm tra [SHA-256](scripts/models.sha256) rồi lưu trong `models/`. Nếu đã có tệp LoRA, có thể chạy `bash cai_dat.sh --ai ~/Downloads/LukaSec-LoRA.zip`. Khi chạy AI cục bộ, bạn không cần khóa API.

### 3. Kiểm tra và mở LukaSec

```bash
bash chay.sh --test
bash chay.sh
```

Lệnh kiểm tra dùng dữ liệu mô phỏng và xác minh bộ LoRA thực sự tác động đến mô hình. Khi thấy `LoRA OK`, `Status: completed`, `JSON valid: True` và `Contract valid: True`, lượt thử đã hoàn tất. Các lần sau chỉ cần chạy **`bash chay.sh`**. Dùng `bash chay.sh --cpu` nếu muốn chạy bằng CPU.

## Đọc kết quả

- **Nhập tệp** mở tệp `.pcap` hoặc `.pcapng` có thông tin Wi-Fi. Chọn mạng cần xem và nhấn **Phân tích bằng AI**.
- **Kết luận** tóm tắt cấu hình, mức rủi ro và dữ liệu đánh giá. [**Tiêu chí**](docs/assets/assessment-v2/tieu-chi.png) cho biết từng thông tin đã thu được và điều kiện tương ứng. **Căn cứ đánh giá** cung cấp mã bằng chứng và tài liệu tham khảo.
- **Mật khẩu Wi-Fi** chỉ có nhận định mới khi phiên kết nối được xác minh. Việc thấy WPA2 hoặc WPA3 khi quét không cho biết độ mạnh của mật khẩu. AI chỉ nhận loại kết quả kiểm tra.
- **Lịch sử** cho phép mở lại hồ sơ. Không chia sẻ tệp gốc có thông tin nhận diện mạng hoặc thiết bị.

Phạm vi đánh giá là cấu hình liên kết Wi-Fi quan sát được. Mức rủi ro thấp không bảo đảm toàn bộ mạng nội bộ, bộ định tuyến hay ứng dụng đều an toàn. LoRA hiện cần thông tin bảo mật quảng bá. Hồ sơ chỉ có dữ liệu phiên kết nối vẫn xem được trên giao diện.

## Tài liệu

- [Cài AI và sử dụng từng màn hình](docs/AI_INTEGRATION_GUIDE.md) · [Hướng dẫn Ubuntu](docs/UBUNTU_SETUP.md)
- [Phương pháp đánh giá](docs/SECURITY_ASSESSMENT_METHODOLOGY.md) · [Kết quả thử nghiệm](docs/AI_EVALUATION_REPORT.md) · [Kịch bản trình bày](docs/DEMO_SCENARIOS.md)
- [LukaSec 2.0.0 gốc](https://github.com/tuicodengu/lukasec) · [Mã nguồn ban đầu của nhóm Secure Wave Analyzer](https://github.com/Sugar062/ATMKD) · [Giấy phép mã nguồn MIT](LICENSE) · [Nguồn dữ liệu nhà sản xuất](data/oui_vendors_ATTRIBUTION.txt)

Mã nguồn không kèm khóa API, dữ liệu quét cá nhân, môi trường Python hoặc trọng số Qwen. Mô hình gốc có [giấy phép riêng](https://huggingface.co/Qwen/Qwen3-1.7B/blob/main/LICENSE).

## Đóng góp

Xem [lịch sử phiên bản](CHANGELOG.md) và [hướng dẫn đóng góp](CONTRIBUTING.md). Khi [báo lỗi](https://github.com/David2x6/lukasec/issues/new/choose), hãy dùng dữ liệu mô phỏng và che thông tin nhận diện mạng trong ảnh chụp màn hình.
