# Kết quả kiểm tra LoginPage trên BUGGY

Ngày kiểm tra: 07/12/2026. Phạm vi: issue #48, trên baseline `cd05ce8` và các thay đổi
local cho #53/#48. Python 3.12.10, Chromium, cùng source và assertion trên PROD/BUGGY.

PROD: 39 passed. BUGGY: 35 passed, 4 failed, không skip/xfail. Bốn test đỏ được gộp
thành hai nhóm hành vi dưới đây; chưa có kết luận về nguyên nhân trong mã nguồn Toolshop.
Các test API, cấu hình, navigation và browser auth state đều đạt trên hai môi trường.

## LOGIN-BUG-01 — Menu không hiển thị tên tài khoản sau đăng nhập

**Chức năng:** đăng nhập và hiển thị danh tính người dùng.

**Tiền điều kiện:** tạo tài khoản riêng qua API của môi trường đang kiểm tra, với
`first_name=QA`, `last_name=Vu`, email duy nhất và mật khẩu mạnh ngẫu nhiên.

**Các bước tái hiện:**

1. Mở trang đăng nhập trong context ẩn danh.
2. Nhập email và mật khẩu của tài khoản vừa tạo, chọn Login.
3. Chờ trang My account xuất hiện.
4. Kiểm tra tên người dùng ở menu phía trên.

**Mong đợi:** trang My account xuất hiện và menu hiển thị `QA Vu`.

**Thực tế:** BUGGY mở được My account nhưng menu hiển thị `User Data not found`.
PROD hiển thị đúng `QA Vu` với cùng test.

**Test phát hiện:**
`tests/ui/test_login_page.py::test_login_valid_account_displays_authenticated_identity`.

**Phân loại:** sai hiển thị danh tính sau đăng nhập. Khác biệt locator đã được xử lý
trong POM (`nav-menu` trên PROD, `nav-user-menu` trên BUGGY); lần chạy cuối tìm được
menu nhưng assertion thất bại vì nội dung thực tế sai.

![Tên tài khoản trên BUGGY](screenshots/bug-login-user-name.png)

## LOGIN-BUG-02 — Form trống không hiển thị validation bắt buộc

**Chức năng:** kiểm tra email/password bắt buộc trước khi đăng nhập.

**Tiền điều kiện:** context ẩn danh, mở trang đăng nhập.

**Các bước tái hiện:**

1. Để trống email và password, chọn Login.
2. Kiểm tra thông báo cho từng trường.
3. Tái hiện riêng khi email trống nhưng password có giá trị.
4. Tái hiện riêng khi password trống nhưng email có giá trị đúng định dạng.

**Mong đợi:** hiển thị `Email is required` và/hoặc `Password is required` tương ứng
với trường bị bỏ trống, như trên PROD.

**Thực tế:** BUGGY hiển thị `Invalid email or password`, không có thông báo bắt buộc
cho từng trường. Cả ba bộ dữ liệu đều pass trên PROD và fail trên BUGGY.

**Test phát hiện:**
`tests/ui/test_login_page.py::test_login_required_fields_show_validation`
với các ID `email-empty`, `password-empty`, `both-empty`.

**Phân loại:** thiếu validation trường bắt buộc. Gộp ba test thành một nhóm lỗi,
không tính riêng mỗi bộ dữ liệu. Cần review chéo trước khi tổng hợp số lỗi cuối kỳ.

![Form trống trên BUGGY](screenshots/bug-login-required-fields.png)

## Bằng chứng và chạy lại

Ảnh được chọn từ lần chạy thật, lưu trong `docs/screenshots/` để không phụ thuộc
thư mục output tạm. HTML có ảnh nhúng: `report-buggy-login-evidence.html`.
Trace đã làm sạch thông tin xác thực nằm trong `test-results/buggy-login-evidence/`.
HTML/trace được ignore, không đưa vào source control.

Sau khi chọn BASE_URL/API_URL/ROUTE_PREFIX theo README:

```powershell
$env:PYTHONUTF8="1"
.\.venv\Scripts\python.exe -m pytest tests/ui/test_login_page.py --browser chromium -q --tracing retain-on-failure --screenshot only-on-failure --output=test-results/login-recheck --html=report-login-recheck.html --self-contained-html
```

Kết quả đối chiếu: PROD 5 passed; BUGGY 1 passed, 4 failed. Test với email không tồn
tại trả lỗi đúng trên cả hai môi trường. Không dùng tài khoản mẫu để đăng nhập sai.

Các vấn đề không tính là lỗi sản phẩm: hash routing, sessionStorage, khác tên test ID
của menu; chúng được xử lý trong cấu hình/fixture/POM. Lỗi quyền ghi trace trên Windows
trong quá trình kiểm chứng đã được sửa ở bước lưu ZIP; test lỗi có chủ đích chỉ dùng
kiểm tra artifact, không nằm trong suite bàn giao hoặc danh sách lỗi Toolshop.
