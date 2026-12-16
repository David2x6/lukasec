# Knowledge Base và Retrieval

## Kiểm kê cho phiên bản 2.0

Đã rà soát 33 chủ đề trong [index](../knowledge_base/index.json). [Bộ tóm tắt](../knowledge_base/briefs.py) giữ 16 ID, chọn theo tiêu chí. Provider đối chiếu danh sách retrieved với kết quả truy xuất tại chỗ. ID bắt buộc bị thiếu làm dừng suy luận. Các tóm tắt là nội dung biên soạn theo ID, không cắt tùy ý nội dung từ hồ sơ.

| Nhóm ID | Ý nghĩa và giới hạn sử dụng |
|---|---|
| wifi.protocol, authentication, rsn, akm, psk, sae | Kiểm tra selector, version và profile. Không suy chất lượng khóa hoặc chứng thư. Dùng tóm tắt AKM và profile tương ứng để tránh lặp. |
| wifi.open, wep, wpa, wpa2_personal, wpa2_enterprise, wpa3_personal, wpa3_enterprise, transition, owe | Bảo vệ truy nhập và truyền dữ liệu theo profile. Xác nhận AKM, cipher và ngoại lệ. Phân biệt OWE, Open và lựa chọn cũ. Không chứng nhận thương hiệu. |
| wifi.cipher, pmf, wps | Tách dữ liệu, khung quản lý và đăng ký thiết bị. Kiểm tra cả hai bit PMF và vai trò group. Không suy PIN. Xem xét loại lựa chọn cũ và phương thức đăng ký thừa. |
| evidence.passive_capture, assessment.risk_uncertainty | Giới hạn của mẫu và giả định rủi ro. Đối chiếu biến thể trước khi phân mức. |
| wifi.association_observations, disconnect_observations, evidence.advanced_management | Metadata sự kiện để đối chiếu cục bộ. Cần bằng chứng bổ sung trước mọi kết luận về nguyên nhân. Không gửi để suy đoán tấn công. |
| wifi.negotiated_connection, evidence.connected_limits, network.dhcp, dns, ipv6 | Chỉ báo điều kiện phiên khi được báo rõ. Kiểm tra đúng liên kết. Có địa chỉ, phân giải tên hoặc kết nối không chứng minh an toàn. |
| network.client_isolation, guest_isolation, segmentation, management_exposure, captive_portal | Các chính sách riêng cần điều kiện và bằng chứng độc lập. Thiếu kiểm chứng là chưa biết. Giữ ngoài rủi ro quảng bá. |

Nguồn và điều kiện đánh giá chi tiết trong [phương pháp](SECURITY_ASSESSMENT_METHODOLOGY.md). Phần bên dưới mô tả thư viện đầy đủ.

Kho kiến thức không dùng embedding, vector database hoặc dịch vụ inference. knowledge_base/index.json ánh xạ Knowledge ID, topic, tags, file và nguồn cho chín chủ đề trong knowledge_base/topics/.

retrieve_knowledge(evidence, enabled=True, limit=6) so tag không phân biệt hoa thường với Compact Evidence. Các mục có nhiều tag khớp hơn xếp trước. Khi cùng điểm thì sắp theo ID để kết quả ổn định. Đây là truy xuất tài liệu, không đánh giá rủi ro. enabled=False trả về danh sách rỗng.

Nguồn tham khảo lấy từ catalog đã có trong repository, gồm IEEE, Wi-Fi Alliance, RFC Editor, CERT/CC và NIST. Mỗi mục trả Knowledge ID và URL để provider trích dẫn. Phiên bản nguồn chỉ được ghi khi catalog xác định được. Nội dung ngắn trong KB hỗ trợ giải thích kỹ thuật, không thay thế tiêu chuẩn gốc.
