# Toolshop Automation Testing

Bộ kiểm thử sử dụng Python 3.12, Playwright và Pytest. Phần bàn giao hiện tại
gồm cấu hình PROD/BUGGY, API context, đăng ký tài khoản test và xác thực Bearer token.

## Phạm vi bàn giao

| Đầu việc | Nội dung | Phụ trách |
|---|---|---|
| [#54](https://github.com/lethanhvu005/automation_testing/issues/54) | Dependencies, cấu hình môi trường và hướng dẫn cài đặt | Vũ |
| [#52](https://github.com/lethanhvu005/automation_testing/issues/52) | API context, tài khoản test và token fixtures | Vũ |

Phần thay đổi được gửi review tại [PR #59](https://github.com/lethanhvu005/automation_testing/pull/59).
Phan phụ trách review chéo. POM/UI, storage state, BDD và CI được triển khai ở các đầu việc tiếp theo.

## Kết quả kiểm thử

Kết quả local ngày 06/12/2026 trên Python 3.12:

| Hạng mục | Kết quả |
|---|---|
| Cài dependencies và Chromium | Thành công |
| Kiểm tra dependencies bằng `pip check` | Không có xung đột |
| Thu thập test | 10 trường hợp |
| PROD, chạy song song với 2 worker | 10 passed |
| BUGGY, chạy tuần tự | 10 passed |
| BUGGY, chạy riêng test xác thực | 1 passed |
| Kiểm tra offline trước commit | 6 passed, 4 deselected |

CI chưa được triển khai. Các kết quả trên phục vụ nghiệm thu hai đầu việc nền tảng;
chưa bao phủ toàn bộ yêu cầu kiểm thử của đồ án.

## Cài đặt trên Windows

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

Sử dụng biến môi trường trong PowerShell hoặc tạo `.env` từ `.env.example` nếu chưa có file cấu hình.
Biến terminal được ưu tiên hơn `.env`, kể cả khi `ROUTE_PREFIX` rỗng.
Thiếu URL hoặc URL không hợp lệ sẽ làm fixture báo lỗi cấu hình.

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
Khi tích hợp POM, sử dụng `base_url` và `route_prefix` cho điều hướng; API sử dụng `api_url`.

## Kiểm tra

```powershell
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest -m "not api" -q
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q -n 2
.\.venv\Scripts\python.exe -m pytest -m smoke -q
```

Test có marker `api` gọi API thật và tạo tài khoản mới. PROD và BUGGY sử dụng cùng
bộ test và assertion. Rerun mặc định được tắt để ghi nhận kết quả của lần chạy đầu tiên.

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
Fixture session được khởi tạo một lần cho mỗi worker khi chạy xdist.
Email và mật khẩu được sinh ngẫu nhiên bằng `secrets`. Các test sử dụng tài khoản riêng.
Token được giữ trong bộ nhớ. Khi chẩn đoán, cần loại bỏ thông tin xác thực khỏi log
và tránh xuất biến cục bộ chứa password/token.

Context được giải phóng trong `finally`; response của helper cũng được giải phóng khi xảy ra lỗi.

## Giới hạn hiện tại

- Tài khoản test còn trên server sau khi chạy. Theo Swagger, API xóa user yêu cầu
  quyền admin; fixture hiện tại không thực hiện thao tác này.
- Token session chưa có cơ chế tự refresh. Suite chạy lâu có thể nhận lỗi 401 khi
  token hết hạn; cần bổ sung cơ chế quản lý vòng đời token khi mở rộng suite.

## Hợp đồng API

Đã đối chiếu Swagger PROD/BUGGY: POST /users/register trả 201,
POST /users/login trả 200 với access_token/token_type,
GET /users/me trả 200 khi xác thực và 401 khi thiếu token.
PROD nhận address object; BUGGY nhận address chuỗi cùng city/state/country/postcode.

## Nội dung cần review

- Thứ tự ưu tiên biến môi trường và cách chuyển PROD/BUGGY.
- Payload đăng ký theo schema của từng môi trường.
- Scope của API context và việc tách tài khoản chỉ đọc khỏi tài khoản dùng để ghi.
- Xử lý lỗi xác thực, giải phóng tài nguyên và bảo mật thông tin trong log.

## Sử dụng AI

Codex hỗ trợ xây dựng cấu hình, API fixtures, test kiểm chứng và tài liệu cho #54/#52.
Vũ phụ trách phần code bàn giao; Phan review chéo theo phân công.
