# Bàn giao AccountPage và kiểm thử khách hàng — #51, #57

Ngày kiểm chứng: 09/12/2026. Branch: `feat/51-57-account-customer-tests`.
Baseline: `c664441`, đã có HomePage/ProductPage #38, Footer #39 và CartPage/ContactPage #49/#50.
Working tree sạch trước triển khai. Baseline local Chromium, hai worker: **67 passed**.

## #51 — Lưu hồ sơ và kiểm tra cách ly

`pages/account_page.py` kế thừa BasePage, dùng constructor `(page, base_url, route_prefix)`.
Các phương thức: `open_account`, `open_profile`, `read_profile`, `edit_profile`,
`save_profile`, `reload_profile`. `Profile` chứa first_name, last_name, email và phone.
Phạm vi chỉnh sửa là tên/họ/điện thoại; không đổi email hoặc mật khẩu, không sửa tài khoản dùng chung.

POM chờ form được điền dữ liệu trước khi thao tác, vì input xuất hiện trước response hồ sơ.
`save_profile()` trả response thực tế, không đổi mã lỗi thành thành công. Assertions nằm trong test.
Locator được kiểm trực tiếp trên DOM PROD và BUGGY; BasePage tiếp tục xử lý hash routing.

`tests/ui/test_account.py` đăng nhập bằng `mutable_user`, lưu dữ liệu mới, reload và đối chiếu
UI với GET `/users/me` của đúng user. Trong `finally`, test đọc lại tài khoản session và
so sánh toàn bộ profile với trước thao tác, kể cả khi lưu của user riêng thất bại.
Tái sử dụng auth/API fixtures hiện có, không tạo cơ chế đăng nhập mới.

PROD trả PUT `/users/{id}` 200; dữ liệu vẫn đúng sau reload và qua API.
BUGGY gửi PUT `/user/{id}` và nhận 404, UI báo `Resource not found`; probe bổ sung xác nhận
reload vẫn là dữ liệu cũ. Chi tiết tại [ACCOUNT-BUG-01](BUG_REPORT.md#account-bug-01--không-lưu-được-hồ-sơ).

## #57 — Đối chiếu phạm vi nghiệm thu

Giữ tên file test đã merge để không tạo bộ test trùng. Bảy nhóm UI nghiệp vụ tương ứng
10 node do login invalid/empty có bốn bộ dữ liệu JSON. Các test nền tảng và ca bổ sung
vẫn được giữ ngoài bảng dưới đây; không tính chúng thay cho yêu cầu nghiệp vụ.

| ID | Yêu cầu | Test triển khai / tái sử dụng | Kết quả mong đợi |
|---|---|---|---|
| V57-UI-01 | Login thành công | `test_login_page.py::test_login_valid_account_displays_authenticated_identity` | My account và đúng tên tài khoản |
| V57-UI-02 | Login invalid/empty qua JSON | `test_login_page.py::test_login_invalid_or_empty_is_rejected` | Thông báo đúng từng case, không vào account |
| V57-UI-03 | Thêm hàng, toast và giá | `test_product_cart.py::test_product_add_to_cart_shows_confirmation_and_quantity` | Toast thành công, quantity 2, đơn giá/thành tiền/tổng đúng |
| V57-UI-04 | Đổi quantity/tổng | `test_cart_page.py::test_cart_updates_only_selected_quantity` | Chỉ dòng chọn thay đổi, tổng đúng |
| V57-UI-05 | Xóa hàng/tổng | `test_cart_page.py::test_cart_removes_selected_item_then_last_item` | Đúng dòng còn lại và tổng, sau đó giỏ rỗng |
| V57-UI-06 | Contact upload 0 byte | `test_contact_page.py::test_contact_submits_zero_byte_attachment` | Xác nhận file trên đĩa/FileList và phản hồi gửi thành công |
| V57-UI-07 | Hồ sơ lưu bền | `test_account.py::test_account_profile_update_persists_after_reload` | UI/API sau reload đúng, user khác không đổi |
| V57-API-01 | GET chi tiết ID động | `test_customer.py::test_customer_product_detail_matches_dynamic_catalogue` | 200, ID/tên/giá khớp catalogue, có mô tả |
| V57-API-02 | POST đăng ký hợp lệ | `test_customer.py::test_customer_registration_creates_usable_private_account` | 201, đăng nhập được và profile đúng user vừa tạo |
| V57-API-03 | Request thiếu token | `test_auth_fixtures.py::test_auth_missing_token_is_unauthorized` | GET `/users/me` trả 401 |
| V57-MOCK-01 | Chặn ảnh bằng page.route | `test_network_block.py::test_catalogue_search_and_details_work_with_images_blocked` | Request ảnh thật bị abort; vẫn đọc/tìm/mở đúng sản phẩm và giá |
| V57-BDD-01 | Scenario Outline quantity | `cart_quantity.feature`, `step_defs/test_cart_quantity.py` | Hai Examples 2 và 3, quantity/đơn giá/thành tiền/tổng đúng |

API-03 dùng lựa chọn 401 đã được contract xác nhận, đúng phương án cho phép trong issue;
không thêm test 404 giả định ID không tồn tại. API-02 kiểm HTTP 201 qua helper `register_user`
hiện có rồi xác minh tài khoản sử dụng được. Không dùng tài khoản mẫu hoặc ID cố định.

`data/login_cases.json` chứa bốn case `nonexistent`, `email-empty`, `password-empty`,
`both-empty`. Email được sinh riêng lúc chạy. Các password trong JSON chỉ là chuỗi dữ liệu
negative test, không phải thông tin xác thực của tài khoản có thật. Hai hàm negative login
cũ được hợp nhất thành một test parametrized, giữ đủ bốn case và kỳ vọng cũ.

Test chặn ảnh cài route trước navigation, chỉ abort resource type `image`, tiếp tục các request
khác và kiểm `requestfailed` cho URL đã abort; luôn gỡ route/listener trong `finally`.
Ca này chứng minh catalogue vẫn thao tác được, không thay thế kiểm thử độ chính xác tìm kiếm #46.
BDD dùng HomePage/ProductPage/CartPage hiện có, mỗi Examples có context riêng; không gọi cart API,
không hard-code giá, không lặp selector trong step definitions.

## Lệnh chạy

Chọn biến môi trường như README; dùng Python trong `.venv` và `$env:PYTHONUTF8='1'`.

```powershell
python -m pytest --collect-only -q
python -m pytest tests/ui/test_account.py -q --browser chromium --output=test-results/account-isolated
python -m pytest tests/bdd -q --browser chromium --output=test-results/bdd-isolated
python -m pytest -q -n 2 --browser chromium --tracing=retain-on-failure --screenshot=only-on-failure --html=test-results/customer.html --self-contained-html --output=test-results/customer
```

Chỉ đổi BASE_URL/API_URL/ROUTE_PREFIX khi chuyển PROD sang BUGGY. Không skip/xfail/rerun.
Giữ thư mục output riêng từng lần chạy. `.env`, state, token, report/trace sinh ra không đưa vào Git.

## Kết quả kiểm chứng

Python 3.12.10, Chromium, cùng source/assertions, không retry:

| Lần chạy | Passed | Failed | Error / Skip | Thời gian |
|---|---:|---:|---:|---:|
| Baseline PROD, 2 worker | 67 | 0 | 0 / 0 | 85,56 s |
| Nhóm bổ sung/thay đổi PROD, 2 worker | 12 | 0 | 0 / 0 | 40,82 s |
| Nhóm bổ sung/thay đổi BUGGY, 2 worker | 4 | 8 | 0 / 0 | 54,44 s |
| Full PROD, 2 worker | 73 | 0 | 0 / 0 | 132,02 s |
| Full BUGGY, 2 worker | 57 | 16 | 0 / 0 | 143,85 s |
| AccountPage PROD chạy riêng | 1 | 0 | 0 / 0 | 15,35 s |
| BDD PROD chạy riêng | 2 | 0 | 0 / 0 | 17,51 s |

Collection tăng từ 67 lên 73: thêm Account 1, API 2, Mock 1, BDD Examples 2.
Login vẫn có năm node (một hợp lệ, bốn JSON negative), không làm mất case cũ.
Full BUGGY có 13 ca đỏ thuộc các nhóm đã ghi nhận, thêm hai Examples tái hiện CART-BUG-01
và một ca ACCOUNT-BUG-01. Không tính hai Examples thành hai lỗi sản phẩm mới.
API khách hàng và test chặn ảnh đạt cả PROD/BUGGY. Không có sự cố setup/hạ tầng trong các lần chạy này.

HTML, JUnit và trace local nằm tại `test-results/51-57-full-prod*`,
`test-results/51-57-full-buggy*`; nhóm bổ sung ở `test-results/51-57-new-*`.
Trace test lỗi qua hook che credential hiện có. Report/trace là output ignored;
chỉ ảnh được chọn và tài liệu được đưa vào commit.

## Bằng chứng review

Ảnh dưới đây được chụp bổ sung trực tiếp bằng cùng POM/thao tác. Hồ sơ dùng dữ liệu test riêng;
ảnh chỉ chụp form Profile để không đưa vùng cấu hình 2FA vào tài liệu. Các ảnh đã được xem kiểm tra.

| Giai đoạn | PROD | BUGGY |
|---|---|---|
| Trước sửa | [Profile](screenshots/issue51/prod-01-profile-before.png) | [Profile](screenshots/issue51/buggy-01-profile-before.png) |
| Kết quả lưu | [Thành công](screenshots/issue51/prod-02-profile-save.png) | [Resource not found](screenshots/issue51/buggy-02-profile-save.png) |
| Sau reload | [Dữ liệu mới](screenshots/issue51/prod-03-profile-reload.png) | [Dữ liệu cũ](screenshots/issue51/buggy-03-profile-reload.png) |
| Catalogue chặn ảnh | [Catalogue](screenshots/issue57/prod-01-images-blocked.png) | [Catalogue](screenshots/issue57/buggy-01-images-blocked.png) |
| Tìm kiếm khi chặn ảnh | [Kết quả](screenshots/issue57/prod-02-search-without-images.png) | [Kết quả](screenshots/issue57/buggy-02-search-without-images.png) |

Codex hỗ trợ triển khai, chạy test và viết tài liệu. Chưa có xác nhận review của Phan.
CI đa trình duyệt chưa có workflow, phụ thuộc #43; kiểm chứng local không thay cho CI.
Không triển khai thay #43–#46, không merge hoặc đóng issue trong đợt bàn giao này.
