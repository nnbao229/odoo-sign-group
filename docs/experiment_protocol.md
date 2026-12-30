# Experiment Protocol v1 — Phân hệ AI Offline (`erp_sign_student`)

- **Ticket Jira:** `SIGN-12` (G0)
- **Tham chiếu:** `docs/G0_data_feasibility.md` (`DATA-04`), `docs/G0_technical_design.md` (`SIGN-11`)
- **Trạng thái:** Bản nháp v1 — cần Leader hoặc giảng viên phê duyệt trước khi huấn luyện ở G2
- **Môi trường thực thi:** Local/offline hoàn toàn (cấm gọi API AI/cloud bên ngoài)

## 1. Quy mô & Bộ nhãn mục tiêu
- **`SIG-AI-01` (Trích xuất thông tin):** Tối thiểu 500 tài liệu độc lập, tối thiểu 20 biến thể layout khác nhau.
- **`SIG-AI-02` (Đối chiếu điều khoản với playbook):** Tối thiểu 2.000 đối tượng độc lập thuộc đúng 4 nhãn:
  - `Compliant`
  - `deviation`
  - `missing`
  - `insufficient-context`

## 2. Quy trình chia dữ liệu (Split 70/15/15) & Chống rò rỉ
- Tỷ lệ cố định: **70% Train / 15% Validation / 15% Test** (cố định `random_seed` khi tách để tái lập kết quả).
  - Mức tối thiểu `SIG-AI-01`: 350 / 75 / 75 tài liệu.
  - Mức tối thiểu `SIG-AI-02`: 1.400 / 300 / 300 đối tượng.
- **Chống data leakage (bắt buộc):**
  - Chia theo **nhóm tài liệu/layout gốc** (`group split`) — không để bản sao, trang phụ hoặc phiên bản chỉnh sửa của cùng một văn bản nằm ở cả Train và Test.
  - Với `SIG-AI-02`, phân tầng (`stratified`) theo 4 nhãn để đảm bảo tập Val/Test có đủ đại diện từng nhãn.
  - Mọi bước tiền xử lý (scaler, vectorizer, threshold, prompt/rule tuning) chỉ được khớp trên tập Train/Val; **tập Test chỉ mở đúng 1 lần** khi báo cáo nghiệm thu.

## 3. Gán nhãn kép & Kiểm tra độ đồng thuận
- Với tác vụ mang tính chủ quan (`SIG-AI-02`), bắt buộc thực hiện **gán nhãn kép (dual-labeling) tối thiểu 20% mẫu** (ít nhất 400 đối tượng) bởi 2 người độc lập.
- Đo độ đồng thuận giữa 2 người gán nhãn (ví dụ Cohen's Kappa hoặc tỷ lệ khớp nhãn) và thống nhất phân xử các mẫu bất đồng theo hướng dẫn playbook trước khi khóa tập dữ liệu.

## 4. Thiết kế Baseline & Ablation
- **Baseline công bằng:** Cả mô hình baseline lẫn mô hình đề xuất đều chạy trên **cùng tập dữ liệu split 70/15/15**, cùng điều kiện tiền xử lý offline và cùng metric đo lường.
  - `SIG-AI-01`: So sánh tối thiểu giữa rule/regex/template baseline với mô hình trích xuất đề xuất chạy local.
  - `SIG-AI-02`: So sánh tối thiểu giữa rule/keyword/TF-IDF + linear baseline với mô hình đối chiếu đề xuất chạy local.
- **Kế hoạch Ablation:** Giữ cố định seed và split, lần lượt bật/tắt từng thành phần (ví dụ: tiền xử lý layout/OCR, ngữ cảnh playbook, chuẩn hóa văn bản hoặc bước hậu xử lý ràng buộc) để đo đúng mức đóng góp của từng yếu tố.

## 5. Chỉ số đánh giá & Ngưỡng đạt (G2 -> G3 -> G4)
- **Metric chính:**
  - `SIG-AI-01`: Exact Match / Field-level F1 (kèm tỷ lệ lỗi trích xuất).
  - `SIG-AI-02`: Macro-F1 (ưu tiên vì 4 nhãn có thể lệch số lượng), Per-class Recall/F1 (đặc biệt với `deviation` và `missing`) và Confusion Matrix.
- **Ngưỡng vượt chuẩn bắt buộc:** Mô hình đề xuất phải **vượt baseline mạnh nhất tối thiểu 5%** trên metric chính **HOẶC giảm lỗi ít nhất 10%** so với baseline mạnh nhất.
- **Điều kiện vận hành (G3/G4):** Chạy offline ổn định, có fallback mượt mà trong `erp_sign_student` (`ai_status = 'unavailable'`) khi tắt dịch vụ AI.

## 6. Phê duyệt trước G2
- Không bắt đầu huấn luyện chính thức ở G2 cho đến khi:
  1. PR chứa `docs/G0_data_feasibility.md` và `docs/experiment_protocol.md` đã được merge vào `main`.
  2. Có xác nhận phê duyệt (`Approve` hoặc comment xác nhận) từ **Leader hoặc giảng viên**.