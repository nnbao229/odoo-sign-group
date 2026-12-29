# Tài liệu Thiết kế Kỹ thuật G0 — `erp_sign_student`

## 0. Thông tin chung
- **Dự án:** Hệ thống ký duyệt điện tử nội bộ kèm AI offline (`odoo-sign-project`)
- **Ticket Jira:** `SIGN-11` (tham chiếu phạm vi từ `SIGN-1` / `docs/G0_scope_policy.md`, hạ tầng từ `SIGN-10`)
- **Module:** `erp_sign_student` (`v19.0.1.0.0`, License: `LGPL-3`)
- **Nền tảng:** Odoo `19.0-20261229 (Community Edition)` + PostgreSQL `16` (Docker Compose)
- **Database kiểm thử:** `odoo_student_test`
- **Phụ thuộc module:** `['base', 'mail']`

---

## 1. Kiến trúc tổng thể & ranh giới AI local/offline

### 1.1. Sơ đồ phân tầng
- **Tầng trình diễn (Web Client / Views):** Giao diện Odoo Backend (`views/student_views.xml`) gồm list view, form view có statusbar, nút hành động chuyển trạng thái và khung chatter (`mail.thread`).
- **Tầng nghiệp vụ (ORM Model & Workflow):** Module `custom_addons/erp_sign_student` xử lý vòng đời yêu cầu ký duyệt (`erp.sign.review`), kiểm tra ràng buộc chuyển trạng thái, ghi log lịch sử thao tác và phân quyền theo 3 tác nhân.
- **Tầng dữ liệu (PostgreSQL 16):** Lưu bản ghi yêu cầu ký duyệt, metadata tệp đính kèm (`ir.attachment`) và nhật ký trao đổi (`mail.message`).
- **Tầng AI hỗ trợ local/offline (ranh giới tích hợp):**
  - Mọi tác vụ AI (ví dụ: tóm tắt nội dung hồ sơ, gắn cờ rủi ro/kiểm tra thiếu mục cơ bản trước khi duyệt) **chỉ chạy local/offline** bên trong mạng nội bộ của máy/container.
  - **Không** gọi API cloud/LLM bên ngoài, **không** gửi dữ liệu nội bộ hay PII ra khỏi máy local, và **không** commit trọng số model lớn vào kho Git.
  - Kết quả từ tầng AI chỉ mang tính **gợi ý hỗ trợ người duyệt**; quyết định duyệt/từ chối/ký vẫn bắt buộc do người dùng thực hiện.
  - Nếu dịch vụ AI local chưa sẵn sàng hoặc bị tắt, luồng gửi duyệt — duyệt — ký vẫn phải hoạt động bình thường (graceful fallback).

---

## 2. Cấu trúc module `erp_sign_student`

```text
custom_addons/erp_sign_student/
├── __init__.py
├── __manifest__.py
├── demo/
│   └── student_demo.xml          # Dữ liệu mẫu kiểm thử (G1)
├── models/
│   ├── __init__.py               # Import file model erp_sign_review (G1)
│   └── erp_sign_review.py        # (Thêm ở G1) Model chính & workflow
├── security/
│   ├── groups.xml                # Định nghĩa 3 nhóm quyền theo privilege_id (Odoo 19)
│   ├── ir.model.access.csv       # Phân quyền CRUD mức model
│   └── rules.xml                 # Record rules giới hạn phạm vi bản ghi
├── tests/
│   ├── __init__.py               # Import test suite (G1)
│   └── test_sign_review.py       # (Thêm ở G1) Unit/access/workflow tests
└── views/
    └── student_views.xml         # Menu, action, list/form/search view
```

---

## 3. Thiết kế mô hình dữ liệu (`erp.sign.review`)

Model chính kế thừa **`mail.thread`** (và cân nhắc `mail.activity.mixin` nếu G1 cần nhắc việc), cho phép lưu vết toàn bộ thay đổi trạng thái và bình luận ngay trong chatter.

| Trường dữ liệu | Kiểu Odoo ORM | Bắt buộc / Mặc định | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- |
| `name` | `Char` | Bắt buộc | Tiêu đề/mã hồ sơ cần ký duyệt (`tracking=True`) |
| `description` | `Text` / `Html` | Tùy chọn | Mô tả nội dung đề xuất cần trình ký |
| `requester_id` | `Many2one('res.users')` | Mặc định `self.env.user` | Người tạo/gửi yêu cầu ký duyệt |
| `reviewer_id` | `Many2one('res.users')` | Tùy chọn (bắt buộc khi gửi duyệt) | Người kiểm tra/duyệt nội dung |
| `signer_id` | `Many2one('res.users')` | Tùy chọn (bắt buộc khi duyệt) | Người có thẩm quyền ký xác nhận cuối |
| `attachment_ids` | `Many2many('ir.attachment')` | Tùy chọn | Tài liệu đính kèm phục vụ kiểm tra & ký |
| `state` | `Selection` | Mặc định `'draft'`, `tracking=True` | Trạng thái luồng xử lý |
| `submitted_date` | `Datetime` | `readonly=True` | Thời điểm gửi duyệt |
| `approved_date` | `Datetime` | `readonly=True` | Thời điểm người duyệt chấp thuận |
| `signed_date` | `Datetime` | `readonly=True` | Thời điểm hoàn tất ký xác nhận |
| `rejection_reason` | `Text` | Bắt buộc khi từ chối | Lý do trả về/từ chối hồ sơ |
| `ai_status` | `Selection` (`none`/`done`/`unavailable`) | Mặc định `'none'`, `readonly=True` | Trạng thái lần phân tích AI offline gần nhất |
| `ai_summary` | `Text` | `readonly=True` | Tóm tắt gợi ý do AI local sinh ra |
| `ai_note` | `Text` | `readonly=True` | Lưu ý/cảnh báo kiểm tra cơ bản (nếu có) |
| `active` | `Boolean` | Mặc định `True` | Cho phép lưu trữ mềm thay vì xóa cứng |

*Ghi chú thiết kế:* Mọi thao tác chuyển `state` và gán ngày giờ (`submitted_date`, `approved_date`, `signed_date`) chỉ được thực hiện qua phương thức nghiệp vụ trên server (button object), không cho người dùng sửa trực tiếp trên form để tránh bỏ qua bước kiểm duyệt.

---

## 4. Luồng trạng thái & quy tắc nghiệp vụ

```text
draft ──(Gửi duyệt)──► pending_review ──(Duyệt)──► approved ──(Ký)──► signed
  ▲                          │                        │
  │                          └──(Từ chối)──► rejected │
  └────────────(Đưa về nháp / Chỉnh sửa lại)─┘        └──(Từ chối)──► rejected
  │
  └──(Hủy)──► cancelled
```

| Từ trạng thái | Sang trạng thái | Hành động | Tác nhân được phép | Điều kiện kiểm tra |
| :--- | :--- | :--- | :--- | :--- |
| `draft` | `pending_review` | `action_submit` | Người đề xuất (Requester) | Đã nhập `name`, chọn `reviewer_id` |
| `pending_review` | `approved` | `action_approve` | Người duyệt (Reviewer) / Quản trị | Đúng `reviewer_id` được giao |
| `pending_review` | `rejected` | `action_reject` | Người duyệt (Reviewer) / Quản trị | Phải nhập `rejection_reason` |
| `approved` | `signed` | `action_sign` | Người ký (Signer) / Quản trị | Đúng `signer_id` được giao |
| `approved` | `rejected` | `action_reject` | Người ký (Signer) / Quản trị | Phải nhập `rejection_reason` |
| `rejected` | `draft` | `action_reset_draft` | Người đề xuất / Quản trị | Cho phép sửa lại và gửi lại |
| `draft` | `cancelled` | `action_cancel` | Người đề xuất / Quản trị | Chỉ hủy khi hồ sơ chưa ký |

**Ràng buộc nguyên tắc:**
- Không cho phép tự gửi và tự duyệt/tự ký trên cùng một hồ sơ đối với người dùng thường (kiểm soát tách bạch nhiệm vụ — *separation of duties*, trừ tài khoản quản trị khi kiểm thử).
- Hồ sơ đã ở trạng thái `signed` bị khóa chỉnh sửa nội dung và không cho phép xóa.

---

## 5. Thiết kế phân quyền 3 tác nhân (Odoo 19)

Khai báo trong `security/groups.xml` theo cơ chế **`privilege_id`** của Odoo 19 (gắn nhóm quyền vào cùng một privilege/chuyên mục ứng dụng cho module `erp_sign_student`), kết hợp `ir.model.access.csv` và `rules.xml`:

| Tác nhân / Nhóm quyền | Read | Write | Create | Unlink | Record Rule (`rules.xml`) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Người đề xuất** (`Requester`) | Có | Có | Có | Không | Chỉ xem/sửa hồ sơ do mình tạo (`requester_id = user.id`) ở trạng thái `draft`/`rejected` |
| **Người duyệt / ký** (`Approver / Signer`) | Có | Có | Không | Không | Xem/xử lý hồ sơ mình là `requester_id`, `reviewer_id` hoặc `signer_id` |
| **Quản trị module** (`Manager / Admin`) | Có | Có | Có | Có (trừ `signed`) | Xem và quản lý toàn bộ hồ sơ của `erp.sign.review` |

*Lưu ý G1:* Khi cài thật trên Odoo 19.0, cần xác nhận chính xác cú pháp khai báo `res.groups.privilege` và tham chiếu `privilege_id` trong `security/groups.xml` bằng lệnh nâng cấp sạch (`-u erp_sign_student --test-enable --stop-after-init`) để tránh lỗi schema XML.

---

## 6. Kế hoạch kiểm thử G1 (`tests/`)

Toàn bộ test case sẽ đặt trong `custom_addons/erp_sign_student/tests/` và chạy bằng lệnh:

```powershell
docker compose run --rm web odoo -d odoo_student_test -u erp_sign_student --test-enable --stop-after-init --test-tags /erp_sign_student
```

| Mã TC | Nhóm kiểm thử | Nội dung kiểm tra | Kết quả mong đợi |
| :--- | :--- | :--- | :--- |
| `TC-01` | Happy path | `Requester` tạo hồ sơ -> `submit` -> `Reviewer` `approve` -> `Signer` `sign` | Chuyển đủ 4 trạng thái, ghi đủ mốc thời gian và chatter |
| `TC-02` | Validation | Gọi `action_reject` nhưng để trống `rejection_reason` | Raise `ValidationError` / `UserError`, giữ nguyên trạng thái |
| `TC-03` | Phân quyền | `Requester A` đọc/sửa hồ sơ do `Requester B` tạo | Bị chặn bởi `AccessError` |
| `TC-04` | Luồng trạng thái | Cố gọi `action_sign` trực tiếp từ `draft` hoặc sửa hồ sơ đã `signed` | Bị chặn bởi kiểm tra server-side |
| `TC-05` | Tách bạch nhiệm vụ | `Requester` tự duyệt chính hồ sơ mình tạo (user thường) | Bị chặn bởi `AccessError` / `UserError` |
| `TC-06` | Ranh giới AI local | Mô phỏng dịch vụ AI local không phản hồi (`ai_status = 'unavailable'`) | Luồng duyệt — ký vẫn chạy trọn vẹn, không phát sinh request ra ngoài |

---

## 7. An toàn dữ liệu & Definition of Done (G0 -> G1)
- Không lưu mật khẩu, file `.env`, PII thật, dataset riêng hay trọng số model lớn trong Git.
- Không sửa trực tiếp trên `main`; mọi thay đổi ở G1 đi qua nhánh `SIGN-XX-...` và PR có review trước khi merge.
- Tài liệu này được xem là hoàn tất (`SIGN-11` -> `Done`) khi đã được PR merge vào `main` kèm ít nhất 1 lượt `Approve` từ thành viên khác trong nhóm.