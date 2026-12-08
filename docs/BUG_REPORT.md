# Kết quả kiểm tra trên BUGGY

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

## Đợt #49/#50 — CartPage và ContactPage

Ngày 07/12/2026, baseline `5b82854` cùng thay đổi local #49/#50, Python 3.12.10,
Chromium. Full PROD: 54 passed. Full BUGGY: 46 passed, 8 failed, không error/skip.
Bốn lỗi Login ở phần trên vẫn tái hiện; bốn test mới đỏ thuộc ba nhóm hành vi dưới đây.
Không suy đoán nguyên nhân mã nguồn, không tính lỗi setup vào số lỗi sản phẩm.

### CART-BUG-01 — Thành tiền dòng luôn bằng 0

**Tiền điều kiện:** context mới, thêm hai sản phẩm có sẵn qua UI; tên và giá lấy động
từ catalog/trang sản phẩm, không dùng cart API để setup.

**Tái hiện:** mở checkout, đối chiếu thành tiền với đơn giá nhân quantity; đổi quantity
của sản phẩm đầu từ 1 lên 3 và đối chiếu lại.

**Mong đợi:** mỗi dòng hiển thị đơn giá nhân quantity. **Thực tế BUGGY:** dòng
Combination Pliers hiển thị `$00.00` ở cả quantity 1 và 3, trong khi đơn giá quan sát
là `$14.15`. PROD trả đúng `$14.15` và `$42.45` với cùng test. Đây là giá của lần chạy,
không phải hằng số trong test. Hai ca đỏ được tính là một nhóm lỗi hiển thị thành tiền.

**Test:** `test_cart_reads_items_and_total`, `test_cart_updates_only_selected_quantity`
trong `tests/ui/test_cart_page.py`.

![Thành tiền trên BUGGY](screenshots/bug-cart-subtotal.png)

### CART-BUG-02 — Xóa không loại bỏ dòng sản phẩm

**Tái hiện:** với hai dòng hàng, bấm nút xóa trong đúng dòng Combination Pliers.

**Mong đợi:** dòng được xóa biến mất, Pliers còn nguyên và tổng tiền chỉ còn giá trị
của dòng còn lại. **Thực tế BUGGY:** sau 15 giây dòng được chọn vẫn hiện; cả hai sản
phẩm và tổng tiền `$26.16` còn nguyên. Click hoàn thành; bước chờ dòng biến mất bị timeout.
PROD đạt cả bước xóa một dòng và bước xóa sản phẩm cuối cùng.

**Test:** `test_cart_removes_selected_item_then_last_item`.
Trên BUGGY test dừng tại lần xóa đầu; không tuyên bố đã kiểm chứng bước xóa cuối ở môi trường này.

![Giỏ vẫn còn hai dòng sau thao tác xóa](screenshots/bug-cart-remove.png)

### CONTACT-BUG-01 — Subject đã chọn vẫn bị báo bắt buộc

**Tái hiện:** mở Contact, điền tên/email riêng/message, chọn Customer service, đính kèm
`empty.txt` có kích thước 0 byte và chọn Send. Test xác nhận `subject.value` là
`customer-service` và FileList chứa đúng `empty.txt`, size 0 trước khi submit.

**Mong đợi:** thông báo `Thanks for your message! We will contact you shortly.` như PROD.
**Thực tế BUGGY:** `Subject is required`; form không gửi thành công. Snapshot trong báo cáo lỗi
vẫn ghi Customer service được chọn. Ảnh chụp sau lỗi hiển thị validation và tệp đính kèm.

**Test:** `tests/ui/test_contact_page.py::test_contact_submits_zero_byte_attachment`.
Phân loại là lỗi validation subject chặn gửi form; chưa kết luận lỗi upload backend vì
luồng chưa vượt qua validation. Ca subject/message trống đạt trên cả hai môi trường.

![Contact bị chặn sau khi chọn subject và đính kèm](screenshots/bug-contact-subject.png)

Artifact đầy đủ của đợt này nằm trong `test-results/final-buggy-49-50/` (local, ignored).
Phạm vi tích hợp còn chờ #38 và hướng dẫn chạy tại [bàn giao #49/#50](ISSUES_49_50.md).
