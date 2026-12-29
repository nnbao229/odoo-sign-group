# G0 Scope & Business Policy — Phân hệ Sign (Odoo 19.0 Community)

- **Ngày chốt:** 29/12/2026
- **Người lập (Leader):** Nguyễn Ngọc Bảo (MSSV: 075206010941)
- **Thẻ Jira:** `SIGN-1` (Epic `SIGN-5` — Demo 1 / G0)
- **Trạng thái:** Chốt nội bộ G0 để triển khai `SIGN-11` và giai đoạn G1

## 1. Quyết định môi trường & nền tảng
- **Edition:** Khóa cứng **Odoo 19.0 Community Edition** (tự host bằng Docker Compose kèm PostgreSQL 16).
- **Lý do không dùng app Sign có sẵn:** App **Sign** và **Documents** chỉ tồn tại trên bản Enterprise. Nhóm tự xây module `erp_sign_student` (`version: 19.0.1.0.0`, license `LGPL-3`) dựa trên `base` và `mail`, với model nghiệp vụ chính là `erp.sign.review`.
- **Định vị pháp lý:** Hệ thống giải quyết quy trình duyệt và tuyến ký điện tử nội bộ (xác minh danh tính người dùng, lưu checksum và bộ chứng cứ bất biến), **không** tích hợp chứng thư số hay chữ ký số pháp lý từ bên thứ ba.
- **Ràng buộc AI local/offline (`LOCAL-01..03`):** Toàn bộ bước suy luận, trích xuất và đánh giá AI chạy hoàn toàn nội bộ; không gọi API/cloud AI bên ngoài, không có cloud fallback.

## 2. Phạm vi chức năng (`SIG-MF-01..07`)
### Luồng Sign gốc (Demo 2 / G1)
1. **`SIG-MF-01`:** Tạo hồ sơ ký, chụp checksum `document_sha256`, khóa phiên bản tài liệu và cấu hình tuyến ký.
2. **`SIG-MF-02`:** Phát hành lời mời có invitation token giới hạn thời gian và xác minh người ký theo lượt.
3. **`SIG-MF-03`:** Màn hình đọc tài liệu, kiểm tra trường bắt buộc, đối chiếu checksum và ghi nhận quyết định ký/từ chối kèm `idempotency_key`.
4. **`SIG-MF-04`:** Hoàn tất tuyến ký, sinh file kết quả, khóa hash cuối và ghi nối tiếp bộ chứng cứ bất biến.
5. **`SIG-MF-05`:** Xử lý từ chối, hết hạn, thu hồi và bảo đảm nguyên tử (atomic/lock) khi ký đồng thời với thu hồi.

### Luồng tích hợp AI offline (Demo 3–4 / G2–G3)
6. **`SIG-MF-06` (`SIG-AI-01`):** Trích xuất điều khoản và thông tin quan trọng trước ký (hiển thị span/page/confidence và trạng thái `abstained`). AI chỉ đề xuất, tuyệt đối không có quyền tự ký.
7. **`SIG-MF-07` (`SIG-AI-02`):** Đối chiếu điều khoản với playbook đã duyệt theo 4 nhãn (`Compliant`, `deviation`, `missing`, `insufficient-context`). AI không tự từ chối hợp đồng và không đưa tư vấn pháp lý.

## 3. Quy tắc nghiệp vụ mặc định (chốt cho G1)
- **Thứ tự tuyến ký:** Mặc định hỗ trợ **tuần tự** (`order = 1, 2, ...`) và cho phép cấu hình **nhánh song song** (cùng giá trị `order` — tất cả người ký trong nhánh phải hoàn tất mới mở lượt kế tiếp).
- **Xác minh người ký & token:**
  - Người ký đăng nhập đúng tài khoản Odoo thuộc danh sách tuyến ký hoặc xác thực qua invitation token dùng một lần (không ghi secret/token vào log hay bản xuất).
  - Thời hạn token mặc định: **72 giờ** kể từ lúc phát hành (có thể thu hồi và gửi lại lời mời mới mà không tạo trùng người ký).
  - Giới hạn xác minh sai: tối đa **5 lần** liên tiếp trước khi tạm khóa lượt ký và ghi audit log.
- **Thay đổi tài liệu:** Bất kỳ chỉnh sửa/thay file nào làm đổi `document_sha256` đều vô hiệu lời mời cũ và chuyển các đề nghị AI liên quan sang `expired`.
- **Race ký – thu hồi / hết hạn:** Áp dụng transaction + row lock (`SELECT ... FOR UPDATE` trên hồ sơ/lượt ký) để hai thao tác đồng thời chỉ cho đúng **1 kết quả cuối duy nhất**. Không sửa lịch sử hồ sơ đã `Hoàn tất`.
- **Bộ chứng cứ bất biến:** Chỉ ghi nối tiếp (append-only); lưu `actor`, thời điểm, `document_sha256` bản gốc, hash bản kết quả, quyết định và lý do từ chối/thu hồi.
- **Tách quyền 3 tác nhân (chuẩn Odoo 19.0 dùng `privilege_id`):**
  - `Người khởi tạo`: tạo/quản lý hồ sơ do chính mình sở hữu trong đúng `company_id`, gửi lời mời, thu hồi trước khi hoàn tất, xem/tải bộ chứng cứ hồ sơ mình tạo.
  - `Người ký/Người duyệt`: chỉ xem và thao tác đúng lượt ký được giao (không đọc được hồ sơ owner-only của user khác cùng group).
  - `Quản lý hồ sơ`: giám sát, kiểm tra audit log và tải bộ chứng cứ trong phạm vi `company_id` được cấp quyền. Không dùng `sudo()` để vượt rào kiểm thử quyền.

## 4. Ranh giới tích hợp liên phân hệ
Các đầu nối chưa có trong bản Community hoặc chưa nằm trong đợt tích hợp này được giữ nguyên trạng thái **`pending`** (không giả lập/mock để báo hoàn tất E2E):
- `Documents`: `pending` (chỉ có trên Enterprise).
- `Employees`: `pending` (dự kiến liên kết khi mở rộng đợt sau).
- `Sales`: `pending` (dự kiến liên kết khi mở rộng đợt sau).
- `Purchase`: `pending` (dự kiến liên kết khi mở rộng đợt sau).

## 5. Ràng buộc kỹ thuật & an toàn dữ liệu Git
- Tách riêng trạng thái hồ sơ ký (`Nháp / Chờ ký / Đang ký / Hoàn tất / Từ chối / Hết hạn / Thu hồi`) khỏi trạng thái AI run/proposal (`requested → queued → running → proposed / abstained / failed → accepted / rejected / expired`).
- Cơ chế bất đồng bộ: OCA `queue_job` nhánh `19.0` (phương án dự phòng `ir.cron` chia lô); không gọi model AI dài trong `onchange`/`compute`/RPC đồng bộ.
- Không commit `.env`, password, PII, dataset riêng hoặc file trọng số model lớn lên GitHub.