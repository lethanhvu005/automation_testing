# Automation testing — nền tảng của Vũ (#54, #52)

Python 3.12, Playwright và Pytest. Phạm vi hiện tại: cấu hình môi trường,
APIRequestContext, đăng ký tài khoản riêng và Bearer authentication.
Chưa triển khai POM/UI, storage_state, BDD hoặc CI của toàn đồ án.

## Cài trên Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m playwright install chromium
$env:PYTHONUTF8="1"
```

Bật UTF-8 trước khi chạy xdist trong đường dẫn có dấu tiếng Việt.
Không cần activate venv khi dùng đường dẫn Python như trên.

## Chọn môi trường

Có thể sao chép `.env.example` thành `.env` **nếu chưa có `.env`**.
Biến terminal ưu tiên hơn `.env`, kể cả ROUTE_PREFIX rỗng. Nếu thiếu URL,
fixture báo lỗi rõ ràng; không ngầm chuyển sang hệ thống public.

PROD:

```powershell
$env:BASE_URL="https://practicesoftwaretesting.com"
$env:API_URL="https://api.practicesoftwaretesting.com"
$env:ROUTE_PREFIX=""
```

BUGGY:

```powershell
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
```

Đặt cả ba biến khi đổi môi trường. URL Docker có thể dùng tương tự.
Adapter chọn schema địa chỉ cũ khi ROUTE_PREFIX là `/#`, không dựa vào hostname.
POM sau này lấy `base_url` và `route_prefix`; API chỉ dùng `api_url`.

## Kiểm tra

```powershell
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest -m "not api" -q
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q -n 2
.\.venv\Scripts\python.exe -m pytest -m smoke -q
```

Test có marker `api` gọi API thật và tạo tài khoản mới. Dùng cùng lệnh/test/assertion
cho PROD và BUGGY. Không bật rerun mặc định để che lỗi.

## Giao diện fixture

| Fixture | Scope | Cách dùng |
|---|---|---|
| settings/base_url/api_url/route_prefix | session | Cấu hình chung |
| api | session | Context API dùng chung; không thay đổi cookie/header toàn cục |
| api_context | function | Context độc lập mỗi test |
| test_user/auth_token/auth_headers | session | User mới, chỉ dành cho test đọc |
| user_factory | function | Gọi factory để tạo user riêng cho test hiện tại |
| mutable_user/mutable_auth_headers | function | User/token riêng cho test ghi |

`User` có thuộc tính email/password/id; password bị loại khỏi repr.
Truyền `headers=auth_headers` hoặc `headers=mutable_auth_headers` khi gọi API bảo vệ.
Session scope là một lần **mỗi worker**, không phải một lần cho toàn bộ xdist.
Email sinh ngẫu nhiên, password sinh bằng secrets; không dùng tài khoản mẫu.
Token chỉ ở bộ nhớ. Không in header/body auth hoặc bật dump locals khi chẩn đoán.

Context luôn dispose qua finally; response của helper cũng dispose khi lỗi.
Swagger yêu cầu admin để DELETE user, nên fixture không tự xóa tài khoản trên public
và không sử dụng admin dùng chung. Các tài khoản test sẽ còn trên server.
Token session chưa có cơ chế refresh cho suite kéo dài; nếu hết hạn phải điều tra
và mở rộng vòng đời auth, không bỏ qua lỗi 401.

## Contract và phạm vi nghiệm thu

Đã đối chiếu Swagger PROD/BUGGY: POST /users/register trả 201,
POST /users/login trả 200 với access_token/token_type,
GET /users/me trả 200 khi xác thực và 401 khi thiếu token.
PROD nhận address object; BUGGY nhận address chuỗi cùng city/state/country/postcode.

Các test hiện tại là kiểm chứng nền tảng hai issue; chưa đại diện đủ số test cuối kỳ.
Vũ phụ trách cấu hình/API fixture; Phan review và tích hợp phần chung theo phân công.
Mã và test trong đợt này có Codex hỗ trợ; thành viên cần review, hiểu và giải thích
trước khi đứng tên commit. Phần nền tảng #54/#52 được bàn giao qua Pull Request;
review chéo và merge là bước nghiệm thu tiếp theo.
