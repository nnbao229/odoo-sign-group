# Báo cáo Khảo sát Tính khả thi Dữ liệu (`DATA-04`) — `erp_sign_student`

- **Ticket Jira:** `SIGN-12` (Epic Demo 1 - G0)
- **Phạm vi áp dụng:** 2 tác vụ AI chạy local/offline (`SIG-AI-01`, `SIG-AI-02`)
- **Nguyên tắc lưu trữ:** Chỉ ghi nhận metadata, đường dẫn chính thức và thống kê kiểm tra; **không commit dataset thô hay trọng số model lớn vào Git**.

## 1. Nguồn dữ liệu `SIG-AI-01` (Trích xuất thông tin)
- **Tên bộ dữ liệu & link gốc:** (ghi đúng tên dataset và URL chính thức nhóm chọn)
- **Giấy phép (License):** (ghi rõ tên license cho phép nghiên cứu/học thuật)
- **Số tài liệu độc lập:** ... (yêu cầu `DATA-04`: ≥ 500)
- **Số biến thể layout:** ... (yêu cầu `DATA-04`: ≥ 20)
- **Kiểm tra PII:** Xác nhận không chứa dữ liệu cá nhân thật / đã ẩn danh toàn bộ
- **Kết luận sơ bộ:** Đạt / Chưa đạt ngưỡng sàn `DATA-04` (nêu phương án bổ sung nếu chưa đủ)

## 2. Nguồn dữ liệu `SIG-AI-02` (Đối chiếu điều khoản với playbook)
- **Tên bộ dữ liệu & link gốc:** (ghi đúng tên dataset và URL chính thức nhóm chọn)
- **Giấy phép (License):** (ghi rõ tên license cho phép nghiên cứu/học thuật)
- **Số đối tượng độc lập:** ... (yêu cầu `DATA-04`: ≥ 2.000)
- **Phân bố 4 nhãn bắt buộc:**
  - `Compliant`: ... mẫu
  - `deviation`: ... mẫu
  - `missing`: ... mẫu
  - `insufficient-context`: ... mẫu
- **Kế hoạch gán nhãn kép (dual-labeling):** ... mẫu (tối thiểu 20%, tương đương ≥ 400 đối tượng)
- **Kiểm tra PII:** Xác nhận không chứa dữ liệu cá nhân thật / đã ẩn danh toàn bộ
- **Kết luận sơ bộ:** Đạt / Chưa đạt ngưỡng sàn `DATA-04`

## 3. Khả năng chạy offline & rủi ro dữ liệu
- **Dung lượng & phần cứng dự kiến:** Ghi nhận dung lượng ổ đĩa, RAM/VRAM máy thành viên chạy thử nghiệm.
- **Rủi ro mất cân bằng nhãn / nhiễu layout:** Ghi chú các nhãn ít mẫu (đặc biệt `missing`, `insufficient-context`) hoặc layout mờ/scan lệch và cách xử lý ở G2.
- **Tuân thủ bảo mật:** Toàn bộ tiền xử lý, huấn luyện và suy luận chạy local/offline; không gọi API cloud bên ngoài.