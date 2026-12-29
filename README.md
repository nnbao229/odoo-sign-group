# Odoo Sign Student Project (Odoo 19.0 Community)

Hệ thống duyệt và tuyến ký điện tử nội bộ kèm AI chạy local/offline (`erp_sign_student`), chạy trên **Odoo 19.0 Community Edition** và **PostgreSQL 16**. Phạm vi và quy tắc nghiệp vụ xem tại [`docs/G0_scope_policy.md`](docs/G0_scope_policy.md).

## Khởi chạy local bằng Docker
1. Copy file `.env.example` thành `.env` và đổi `POSTGRES_PASSWORD`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Khởi động dịch vụ:
   ```powershell
   docker compose up -d
   docker compose ps
   ```
3. Cài sạch và chạy test khung module:
   ```powershell
   docker compose run --rm web odoo -d odoo_student_test -i erp_sign_student --test-enable --stop-after-init --test-tags /erp_sign_student
   ```
4. Truy cập `http://localhost:8069` (DB test tạo qua CLI dùng tài khoản mặc định `admin` / `admin`).

## Quy ước Git
- Không push trực tiếp vào `main`; mọi thay đổi đi qua branch `SIGN-XX-...` và PR theo mẫu `.github/PULL_REQUEST_TEMPLATE.md`.
- Không commit `.env`, mật khẩu, PII, dataset riêng hay trọng số model lớn.