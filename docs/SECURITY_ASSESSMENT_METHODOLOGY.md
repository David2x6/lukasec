# Phương pháp đánh giá cấu hình Wi-Fi 2.0

## Phase 3 — Phạm vi và căn cứ

Đơn vị phân tích là các biến thể quảng bá của cùng một hồ sơ. Câu hỏi là mức bảo vệ liên kết nếu một máy khách sử dụng lựa chọn đã quảng bá dưới các giả định được ghi rõ. Cách đặt điều kiện, khả năng xảy ra, tác động và rủi ro định tính tham khảo [NIST SP 800-30 Rev.1, mục 3.2, nhiệm vụ 2-4 đến 2-6](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-30r1.pdf). Các mức gắn với Wi-Fi bên dưới là chính sách định tính của đồ án. NIST không ấn định các mức này. Không có trọng số, xác suất đo được hay điểm 0–100.

Định nghĩa kỹ thuật tham chiếu [danh mục IEEE 802.11-2024](https://standards.ieee.org/ieee/802.11/10548/), [hướng dẫn cấu hình Wi-Fi của Apple](https://support.apple.com/en-ca/102766), [bảo mật Wi-Fi trên thiết bị Apple](https://support.apple.com/en-ie/guide/security/sec8a67fa93d/web), [triển khai WPA3 của Cisco, mục Personal và Transition](https://www.cisco.com/c/en/us/td/docs/wireless/controller/9800/technical-reference/wpa3-dg.pdf#page=6), [RFC 8110, mục 2 và 5](https://www.rfc-editor.org/rfc/rfc8110.html) và [CERT VU#723755 về WPS PIN](https://www.kb.cert.org/vuls/id/723755). Không xác nhận độc lập số điều khoản IEEE hoặc bản đầy đủ Wi-Fi Alliance. Không dùng 800-97 đã rút làm căn cứ phân mức hiện hành. Không tìm được ZIP bài giảng để đối chiếu.

## Ba kết quả độc lập

**Cấu hình bảo mật** đánh giá cơ chế đã quan sát. GOOD là phù hợp trong phạm vi, NEEDS_IMPROVEMENT là có điểm cần cải thiện, POOR là thiếu sót quan trọng, UNKNOWN là không xác định và NOT_APPLICABLE là ngoài tiêu chí. Xung đột hoặc thiếu quảng bá cho tổng thể UNKNOWN. Khi có bằng chứng trực tiếp POOR, giữ POOR ngay cả nếu còn thiếu tiêu chí khác. Sau đó ưu tiên UNKNOWN nếu thiếu điều kiện, rồi NEEDS_IMPROVEMENT, rồi GOOD. WPS chưa xác minh và Connected riêng không quyết định tổng thể quảng bá.

**Bằng chứng liên kết** đo việc có đủ dữ kiện áp dụng tiêu chí liên kết. INSUFFICIENT nếu không có quảng bá hoặc không nhận diện được cơ chế liên quan. PARTIAL nếu có dữ kiện nhưng thiếu điều kiện, chất lượng nguồn chưa đạt hoặc xung đột. SUFFICIENT khi đủ cho phạm vi này. Một profile OWE đầy đủ vẫn có thể chưa đủ cơ sở chọn kịch bản vì thiếu yêu cầu xác thực danh tính. **Mức độ đầy đủ khi xét toàn mạng** tối đa PARTIAL với mẫu quảng bá hoặc phiên đã xác minh, ngược lại INSUFFICIENT. Chưa kiểm tra mật khẩu, firmware, quản trị, firewall và cô lập máy. Không tính RSSI, tốc độ, số frame hoặc Internet thành mức an toàn.

**Rủi ro theo AI** đánh giá kịch bản. Rules xác nhận tiền đề và thu hẹp danh sách hợp lệ. Qwen chọn kịch bản hoặc từ chối, chọn góc phân tích, giải thích và ưu tiên một hành động. Hệ thống gắn mức quy định sẵn với kịch bản được chọn. Một đề xuất có thể cải thiện cấu hình mà không tạo finding rủi ro. Không có AI hợp lệ thì hiển thị Chưa đánh giá hoặc lỗi. INSUFFICIENT_EVIDENCE là kết luận về giới hạn bằng chứng.

## Cách đọc cơ chế

| Tiêu chí | Điều kiện và diễn giải | Giới hạn, hành động |
|---|---|---|
| Protocol | Open truyền thống cần privacy=false, nguồn đạt yêu cầu, không xung đột và không quan sát thấy RSN/WPA, AKM, cipher trên dữ liệu đủ. WPA1 hoặc WEP đã giải mã là POOR. RSN với AKM nhận diện được là ứng viên profile. PSK cùng SAE là Transition, NEEDS_IMPROVEMENT. | Privacy=true riêng lẻ không xác nhận WEP. Không suy TKIP từ WPA. Kiểm tra khả năng bỏ lựa chọn cũ. |
| Encryption | So sánh riêng pairwise, group, các suite WPA. CCMP/GCMP hiện đại ở cả hai vai trò và profile rõ là GOOD. WEP40/104, TKIP hoặc Open rõ là POOR. | BIP quản lý không phải mã hóa dữ liệu. Không biết lựa chọn thực tế của client. Xem riêng lưu lượng nhóm. |
| Authentication | PSK, SAE, 802.1X trong profile phù hợp là chỉ báo kiểm soát truy nhập. Open truyền thống không có xác thực. OWE có mã hóa nhưng thiếu xác thực ngang hàng. | Không suy chất lượng khóa, kiểm tra chứng thư hay đăng nhập thành công. Đối chiếu yêu cầu danh tính. |
| PMF | Đọc MFPC và MFPR theo thứ tự. Với WPA2, 11 là GOOD, 10 hoặc 00 là đề xuất tăng cường. Với SAE-only thường cần 11. Transition cơ sở thường là 10. 00 ở Transition hoặc thiếu bit bắt buộc đã xác định ở SAE-only cần xem lại. | Thiếu bit, 01 bất nhất, profile mơ hồ hoặc ngoại lệ chưa xử lý thì không tự kết luận. Transition 11 cần xác minh. Xem xét profile hiệu lực, override và tương thích. Chỉ áp dụng cho khung quản lý thuộc phạm vi PMF. |
| WPS | Quảng bá WPS là một quan sát. Trạng thái đăng ký PIN vẫn UNKNOWN dù có hoặc không thấy thông tin. | CERT mô tả điều kiện riêng của PIN. Xác minh độc lập và tắt phương thức không dùng. |
| Legacy compatibility | WPA1 hoặc cipher cũ là POOR. PSK và SAE cùng quảng bá là lựa chọn tương thích, không chứng minh hạ cấp. | Kiểm tra client trước khi loại bỏ chế độ cũ. |
| Connected security | Chỉ ghi các trường phiên đã báo rõ khi xác minh đúng liên kết. Kết luận chất lượng phiên vẫn UNKNOWN khi chưa có chính sách đánh giá tương ứng. | Không dùng kết nối thành công, thất bại, DHCP, DNS, gateway hoặc IP để nâng/hạ rủi ro. Không suy sự cố từ sự kiện rời rạc. |

## Điều kiện phân mức

| Kịch bản | Điều kiện, khả năng và tác động trong phạm vi | Mức |
|---|---|---|
| protected_link | Profile xác thực nhất quán, mã hóa dữ liệu hiện đại ở cả hai vai trò, PMF đã đọc và phù hợp hoặc chỉ cần tăng cường trên WPA2. Giả định khóa, triển khai và lựa chọn của máy khách phù hợp. Khả năng mất bảo vệ qua cơ chế mã hóa đã quan sát là thấp trong giả định này. | LOW, cần phát hiện tích cực và refs. Không yêu cầu điểm yếu. |
| legacy_option | Máy khách tương thích có thể chọn chế độ cũ bên cạnh chế độ hiện đại. Suy giảm bảo vệ phụ thuộc lựa chọn thực tế. | MEDIUM |
| legacy_group | Group cipher cũ dù pairwise có lựa chọn hiện đại. Nhược điểm áp dụng khi dùng suite nhóm đó, kể cả khi unicast hiện đại. Tác động xét riêng lưu lượng nhóm. | MEDIUM |
| pmf_gap | Profile cơ sở cụ thể yêu cầu bảo vệ nhưng bit đã đọc không đáp ứng. Nếu không có ngoại lệ, có khả năng thiếu bảo vệ khung quản lý liên quan hoặc vấn đề tương thích. | MEDIUM |
| open_link | Mẫu xác định Open truyền thống. Dữ liệu nhạy cảm chỉ dựa vào lớp Wi-Fi sẽ thiếu bảo mật đường truyền tại lớp đó. Bảo vệ ứng dụng có thể giảm tác động. | HIGH |
| obsolete_data | Có cipher dữ liệu lỗi thời trực tiếp, không có lựa chọn pairwise hiện đại phù hợp. Khi dùng cho dữ liệu nhạy cảm có khả năng mất đáng kể tính bí mật hoặc toàn vẹn. | HIGH |
| unresolved | Thiếu tiền đề, xung đột, nhiều kịch bản chưa thể phân xử, OWE thiếu yêu cầu danh tính, hoặc AI không đủ cơ sở chọn. | INSUFFICIENT_EVIDENCE |

Các biến thể được đọc riêng. Không ghép AKM từ biến thể này với cipher của biến thể khác. Trường mâu thuẫn được đánh dấu UNKNOWN và liệt kê ID. Khi nhiều biến thể không thống nhất về kịch bản, hệ thống từ chối phân mức. Các kết luận quan trọng có evidence_refs và knowledge_refs tại tiêu chí hoặc kịch bản. Hàng không có quan sát không được bịa ID. Kiểm tra bằng [ma trận thử](AI_EVALUATION_REPORT.md) và [mã chính sách](../processing/scoped_assessment.py).

## Mật khẩu Wi-Fi trong phiên Có kết nối

LukaSec kiểm tra cục bộ mật khẩu do người dùng cung cấp. Sau khi xác thực thành công với đúng điểm truy cập bằng PSK hoặc SAE, hồ sơ có thể chứa một trong ba kết quả ở trường `connected.connected_security.passphrase_check`. Mã bằng chứng là `connected-link`, mã kiến thức là `wifi.passphrase_policy`.

| Kết quả cơ bản | Điều kiện | Cách hiển thị |
|---|---|---|
| `below_minimum` | Dưới 12 ký tự Unicode | Cần cải thiện |
| `repeating` | Từ 12 ký tự nhưng toàn bộ giá trị lặp lại cùng một mẫu ngắn hơn | Cần cải thiện |
| `basic_checks_met` | Từ 12 ký tự, không trùng mẫu lặp toàn chuỗi | Đạt tiêu chí cơ bản |

Mốc 12 ký tự là chính sách của đồ án theo PASS-001, tách biệt với yêu cầu định dạng khóa khi kết nối. [NIST SP 800-63B-4, mục 3.1.1.2](https://pages.nist.gov/800-63-4/sp800-63b.html) là tài liệu tham khảo chung về độ dài và giá trị dễ đoán trong xác thực tập trung. Tiêu chí này không kiểm tra danh sách mật khẩu bị lộ, giá trị mặc định, việc dùng lại hay khả năng chống đoán thực tế.

Ứng dụng không lưu mật khẩu, mã băm, mẫu ký tự hay độ dài chính xác. Khi có bản tin quảng bá, AI nhận kết quả phân loại để chọn một khuyến nghị riêng trong `credential_action`. Bộ kiểm tra chỉ chấp nhận khuyến nghị phù hợp với kết quả này. Xếp hạng rủi ro và mức bảo vệ liên kết vẫn chỉ xét cơ chế được quảng bá. Nếu chỉ xác minh được kết nối thì hiển thị kiểm tra cục bộ, không xếp rủi ro liên kết bằng AI.

Phiên thụ động, bản nhập từ tệp, mạng mở, lần xác thực thất bại, khóa PSK thô 64 ký tự hệ 16, phiên chưa xác minh được việc dùng mật khẩu và hồ sơ cũ không có dữ liệu này đều không sinh thêm nhận định về mật khẩu. Không suy diễn từ tên chuẩn bảo mật.

Một số phiên đã xác thực nhưng hệ điều hành không trả về phương thức xác thực đã thỏa thuận (AKM). Nếu hệ thống xác minh đúng mật khẩu của hồ sơ cá nhân tạm thời và hoàn tất phiên trên đúng điểm truy cập, `personal_profile_verified` cho phép giữ kết quả kiểm tra cục bộ. Các trường AKM và giao thức chưa quan sát được vẫn giữ giá trị chưa biết. Không dùng thông số quảng bá để điền thay thông số phiên.

Khi mở hồ sơ cá nhân đã kết nối nhưng thiếu kết quả kiểm tra mật khẩu, giao diện hiển thị mục **Mật khẩu Wi-Fi** ở trạng thái chưa đánh giá. Thông báo này chỉ xuất hiện trên giao diện, không sửa bằng chứng, báo cáo AI hay mức rủi ro cũ.
