# Báo cáo lỗi Toolshop trên BUGGY

## Tổng hợp báo cáo lỗi hiện hành (#58) — 10/12/2026

Mốc `main` `f22489d` (ngày 10/12/2026, ~02:11 UTC):
[PROD Docker Chromium (`48454095464`)](https://github.com/lethanhvu005/automation_testing/actions/runs/48454095464)
**80 passed** (45,15 giây theo JUnit);
[BUGGY Docker Chromium (`48454095485`)](https://github.com/lethanhvu005/automation_testing/actions/runs/48454095485)
**64 passed, 16 failed** (86,87 giây theo JUnit). Trên PR #72 (`3da7464`, `8e13932`),
[BUGGY Docker Chromium (`48460523160`)](https://github.com/lethanhvu005/automation_testing/actions/runs/48460523160)
và [(`48463719829`)](https://github.com/lethanhvu005/automation_testing/actions/runs/48463719829)
tái hiện đồng nhất **64 passed, 16 failed**. Cùng source/assertion, 2 worker, không retry/error/skip.
Các số 39/54/73 test phía dưới là lịch sử từng đợt, không cộng dồn giữa các lần chạy.

| Nhóm lỗi | Test hiện tại | Ca đỏ BUGGY | PROD (`48454095464`) |
|---|---|---:|---|
| LOGIN-BUG-01 | `tests/ui/test_login_page.py::test_login_valid_account_displays_authenticated_identity` | 1 | Pass |
| LOGIN-BUG-02 | `tests/ui/test_login_page.py::test_login_invalid_or_empty_is_rejected` (`email-empty`, `password-empty`, `both-empty`) | 3 | Pass |
| CART-BUG-01 | `tests/ui/test_cart_page.py::test_cart_reads_items_and_total`, `test_cart_updates_only_selected_quantity`; `tests/bdd/step_defs/test_cart_quantity.py::test_changing_quantity_recalculates_the_line_and_cart_total` (`[2]`, `[3]`) | 4 | Pass |
| CART-BUG-02 | `tests/ui/test_cart_page.py::test_cart_removes_selected_item_then_last_item` | 1 | Pass |
| CONTACT-BUG-01 | `tests/ui/test_contact_page.py::test_contact_submits_zero_byte_attachment` | 1 | Pass |
| ACCOUNT-BUG-01 | `tests/ui/test_account.py::test_account_profile_update_persists_after_reload` | 1 | Pass |

Sáu nhóm lỗi thuộc phạm vi xác thực, giỏ hàng, liên hệ và hồ sơ tương ứng **11 test đỏ**,
không phải 11 bug độc lập. Năm test đỏ còn lại (`CAT-BUG-01..03`, `PRODUCT-BUG-01..02`) thuộc
nhóm catalogue và chi tiết sản phẩm, giữ nguyên mô tả đối chứng bên dưới (tổng 16 test đỏ
thuộc 11 nhóm hành vi quan sát, chưa khẳng định nguyên nhân mã nguồn). Hai BDD Examples không
tạo thêm hai bug giỏ mới. Ca thêm giỏ
`tests/ui/test_product_cart.py::test_product_add_to_cart_shows_confirmation_and_quantity` dừng tại toast
đã ghi chung `PRODUCT-BUG-02`, không tạo mã CART mới cho cùng hiện tượng.

Các ca kiểm thử khác trong cùng phạm vi đều **Pass trên cả PROD và BUGGY** ở mốc `f22489d`:
login `nonexistent`, Contact thiếu subject/message, cách ly giỏ hai context,
3 ca API (`test_customer.py`, `test_auth_missing_token_is_unauthorized`) và 1 ca Mock chặn ảnh (`test_network_block.py`).

Mỗi mục bên dưới có tiền điều kiện, các bước tái hiện, kết quả mong đợi/thực tế và ảnh thật.
Tái hiện thủ công bằng tài khoản mới đúng môi trường, không sửa tài khoản session của suite.
Tên node required-fields cũ được giữ trong lịch sử kèm chú thích ánh xạ sang test JSON hiện hành.

Không tính thành bug sản phẩm: hash route, schema address/ID, `localStorage` so với
`sessionStorage`, test ID Footer/Profile cũ, mạng không có response, quyền chạy
Playwright và probe transport cố ý tạo lỗi. POM đã xử lý locator trước lần CI `main`;
Account đi đến `PUT /user/{id}` trả HTTP 404. Contact bị chặn ở validation subject, chưa
kết luận backend upload hỏng vì request chưa qua bước validation. BUGGY xóa cart dừng ở
dòng đầu, chưa chứng minh bước xóa dòng cuối.

Bằng chứng lâu dài: ảnh từng lỗi phía dưới và ảnh report chụp trực tiếp từ artifact thật của `main` `f22489d`:
[PROD `48454095464` (80 passed)](screenshots/issue58/prod-baseline.png),
[BUGGY `48454095485` (64 passed, 16 failed)](screenshots/issue58/buggy-baseline.png).
Kiểm tra trực tiếp artifact CI `48454095464`, `48454095485` và `48460523160` xác nhận 23 trace ZIP
mở/parse hợp lệ, không rò rỉ plaintext password, JWT, Bearer token, cookie, storage state hay DB password
(riêng API BUGGY `/users/register` và `/users/me` tự trả trường `"password"` dạng hash SHA-256 64 ký tự hex
của tài khoản tạm trong container đã bị hủy sau job).
Artifact CI giữ 5 ngày; tải nguyên cây để mở HTML/trace trước khi hết hạn.
Hướng dẫn cài đặt, cấu hình và vận hành ở đầu [README](../README.md).
Công cụ AI (Codex/Antigravity) hỗ trợ đối chiếu mã nguồn/artifact và tổng hợp tài liệu; báo cáo được chuyển review chéo trước khi nghiệm thu #58.

---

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
(sau #57 đã hợp nhất vào `tests/ui/test_login_page.py::test_login_invalid_or_empty_is_rejected`)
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

## Catalogue và ProductPage — cập nhật #38

Ngày 07/12/2026, cùng code/assertion trên hai site công khai, Chromium, 2 worker.
Full suite: **PROD 51 passed; BUGGY 42 passed, 9 failed**.
Bốn test LoginPage cũ thuộc hai nhóm LOGIN-BUG-01/02; năm test mới bên dưới
là năm nhóm hành vi để review chéo. Không cộng mỗi bộ dữ liệu thành một lỗi riêng.

| Mã | Hành vi | Số test đỏ |
|---|---|---:|
| LOGIN-BUG-01 | Tên user sau login | 1 |
| LOGIN-BUG-02 | Validation email/password bắt buộc | 3 |
| CAT-BUG-01 | Thiếu thông báo empty state chuẩn | 1 |
| CAT-BUG-02 | Nhãn sort Low-High cho giá giảm | 1 |
| CAT-BUG-03 | Slider không giới hạn giá | 1 |
| PRODUCT-BUG-01 | Nút quantity không đổi giá trị | 1 |
| PRODUCT-BUG-02 | Toast lỗi khi thêm giỏ | 1 |

### CAT-BUG-01 — Search rỗng thiếu thông báo như PROD

- **Chức năng:** tìm kiếm sản phẩm, trạng thái không có kết quả.
- **Tiền điều kiện/input:** context mới; từ khóa `zzqa_no_product_20261207_79q`, không có sản phẩm phù hợp.
- **Các bước:** (1) mở home; (2) nhập từ khóa, bấm Search; (3) chờ danh sách hoàn tất; (4) đọc vùng kết quả.
- **Mong đợi:** không có card và hiển thị `There are no products found.`, như PROD.
- **Thực tế:** không có card; BUGGY có caption `0 products found ...` nhưng thiếu thông báo chuẩn/phần tử `no-results`.
- **Test:** `tests/ui/test_search.py::test_search_keywords_return_expected_results[chromium-missing]`.
- **Đối chứng:** cùng test pass PROD, fail BUGGY; không sửa locator/expected theo môi trường.
- **Bằng chứng:** ảnh toàn trang dưới đây; trace của test trong output `buggy/`, xem cuối báo cáo.
- **Review:** Phan đã tái hiện; chờ Vũ kiểm tra chéo trước khi chốt số lỗi cuối kỳ.

![Search rỗng trên BUGGY](screenshots/catalogue-search-buggy.png)

### CAT-BUG-02 — Price (Low - High) trả dãy giá giảm

- **Chức năng:** sắp xếp theo lựa chọn trên giao diện.
- **Tiền điều kiện/input:** catalogue mới, chọn đúng label `Price (Low - High)`.
- **Các bước:** (1) mở home; (2) chọn label; (3) chờ update; (4) đọc các giá theo thứ tự card.
- **Mong đợi:** giá tăng dần, như PROD.
- **Thực tế:** BUGGY trả 125.23, 119.24, 100.79, 80.19, 73.59, 66.54, 58.48, 48.41, 46.50. Label Low-High gắn value `price,desc`.
- **Test:** `tests/ui/test_sort.py::test_sort_price_low_to_high_returns_ascending_prices[chromium]`.
- **Đối chứng:** PROD pass cùng thao tác chọn label; không chọn trực tiếp `price,asc` để làm BUGGY xanh.
- **Bằng chứng:** ảnh dropdown và toàn dãy giá dưới đây; trace của test.
- **Review:** Phan đã tái hiện; chờ Vũ kiểm tra chéo.

![Sort Low-High trên BUGGY](screenshots/catalogue-sort-buggy.png)

### CAT-BUG-03 — Hai đầu slider 10–20 nhưng kết quả ngoài khoảng

- **Chức năng:** bộ lọc khoảng giá.
- **Tiền điều kiện/input:** catalogue mới; min 10, max 20.
- **Các bước:** (1) mở home; (2) điều khiển hai tay nắm bằng phím; (3) kiểm aria 10/20; (4) đọc giá sau response cuối.
- **Mong đợi:** mọi giá trong khoảng 10–20 và danh sách không rỗng, như PROD.
- **Thực tế:** slider hiển thị đúng 10/20 nhưng BUGGY còn Bolt Cutters 48.41 và Slip Joint Pliers 9.17.
- **Test:** `tests/ui/test_filter.py::test_price_slider_selected_range_limits_product_prices[chromium]`.
- **Đối chứng:** PROD pass cùng cách điều khiển và assertion; không có khác biệt kiểu ID hoặc route gây lỗi này.
- **Bằng chứng:** ảnh toàn trang cho thấy slider và giá; trace có từng thao tác phím.
- **Review:** Phan đã tái hiện; chờ Vũ kiểm tra chéo.

![Slider 10–20 trên BUGGY](screenshots/catalogue-slider-buggy.png)

### PRODUCT-BUG-01 — Nút tăng/giảm quantity không thay đổi giá trị

- **Chức năng:** điều khiển quantity trên trang chi tiết.
- **Tiền điều kiện/input:** mở sản phẩm lấy động từ catalogue; quantity hợp lệ 2.
- **Các bước:** (1) nhập 2; (2) bấm tăng; (3) đọc quantity. Khi tái hiện riêng, đặt lại 2 rồi bấm giảm.
- **Mong đợi:** tăng từ 2 thành 3; giảm riêng từ 2 thành 1. Trong test chuỗi 2 → tăng → giảm, kết quả lần lượt 3 và 2.
- **Thực tế:** BUGGY vẫn 2 sau cả hai nút trong tái hiện riêng. Nhập trực tiếp bằng input vẫn hoạt động.
- **Test:** `tests/ui/test_product.py::test_product_quantity_buttons_update_selected_quantity[chromium]`, fail ở bước tăng đầu tiên.
- **Đối chứng:** PROD pass test chuỗi; tái hiện riêng cho ra tăng 3/giảm 1. Cùng ProductPage và cùng nút data-test.
- **Bằng chứng:** ảnh nút tăng đã được focus và quantity vẫn 2; trace ghi thao tác click.
- **Review:** gộp hành vi hai nút thành một nhóm, chờ Vũ kiểm tra chéo; chưa khẳng định nguyên nhân trong mã nguồn Toolshop.

![Quantity không tăng trên BUGGY](screenshots/product-quantity-buggy.png)

### PRODUCT-BUG-02 — Thêm giỏ có badge nhưng toast báo lỗi

- **Chức năng:** thông báo sau Add to cart từ trang chi tiết.
- **Tiền điều kiện/input:** tạo user riêng qua API, login UI, giỏ mới; sản phẩm từ catalogue, quantity 2.
- **Các bước:** (1) đăng nhập user riêng; (2) mở product; (3) nhập 2, bấm Add to cart; (4) đọc toast và badge.
- **Mong đợi:** `Product added to shopping cart.` và badge 2, như PROD.
- **Thực tế:** BUGGY hiện `Oeps, something went wrong.` trong khi badge đã là 2.
- **Test:** `tests/ui/test_product_cart.py::test_product_add_to_cart_shows_confirmation_and_quantity[chromium]`, fail ở assertion toast.
- **Đối chứng:** PROD pass với tài khoản mới khác; cùng code/expected, không dùng account mẫu hoặc session user chỉ đọc.
- **Bằng chứng:** ảnh failure giữ được toast đỏ và badge; trace của context test có thông báo sau click.
- **Review:** Phan đã tái hiện; chờ Vũ kiểm tra chéo. Đây là lỗi phản hồi UI, chưa thay thế kiểm chứng dữ liệu dòng giỏ thuộc #49/#57.

![Toast thêm giỏ trên BUGGY](screenshots/product-cart-notification-buggy.png)

### Bằng chứng #38 và phân loại không tính lỗi

- Output cục bộ được giữ ở `test-results/issue38-review/`, gồm report PROD/BUGGY và thư mục `prod/`, `buggy/`. Chúng được ignore, không commit.
- Mỗi folder test lỗi trong `buggy/` có ảnh và `trace*.zip`; test mở nhiều context có thể có trace-1.zip/trace-2.zip thay vì trace.zip.
- Ba ảnh catalogue được chụp lại toàn trang bằng cùng POM/thao tác để thấy đồng thời lựa chọn và giá. Hai ảnh ProductPage lấy nguyên từ screenshot lúc test fail.
- Ảnh chọn làm tài liệu được commit trong docs/screenshots, không phụ thuộc tuổi thọ thư mục tạm. Trace qua hook làm sạch credential hiện có trước khi chia sẻ.
- Các khác biệt không tính lỗi: QUERY/GET, hash route, ID chuỗi/số, tên brand khác, và điều hướng lại cùng URL hash. POM/config đã xử lý chúng, test dùng cùng assertion.
- Dữ liệu public có thể thay đổi; không assert tổng số sản phẩm, ID, số brand hoặc giá cố định. Các số ở báo cáo là giá thực tế tại lần tái hiện, không phải hằng số trong test.
- Không có skip/xfail hoặc đổi assertion để làm BUGGY xanh. Một test quantity dừng ở nút tăng không được tính thêm một lỗi thứ hai cho nút giảm.

## Kiểm chứng sau tích hợp #38 + PR #64 — 08/12/2026

Main baseline `7a407af`, cùng code/assertion, Chromium với 2 worker:
PROD **66 passed**; BUGGY **53 passed, 13 failed**, không error/skip.
Các mục phía trên giữ nguyên bằng chứng của lần phát hiện ban đầu.

| Nhóm lỗi | Số test đỏ trong lần tích hợp |
|---|---:|
| LOGIN-BUG-01 / LOGIN-BUG-02 | 1 / 3 |
| CAT-BUG-01 / CAT-BUG-02 / CAT-BUG-03 | 1 / 1 / 1 |
| PRODUCT-BUG-01 / PRODUCT-BUG-02 | 1 / 1 |
| CART-BUG-01 / CART-BUG-02 | 2 / 1 |
| CONTACT-BUG-01 | 1 |

Setup đã xử lý toast cũ còn tồn tại và không chọn hàng hết stock cho quantity/cart.
Trong lần cuối, Pliers thay sản phẩm hết hàng: quantity vẫn 2 sau nút tăng;
cart subtotal 0 thay vì 12.01, cập nhật quantity 3 vẫn subtotal 0. Đây là số liệu
quan sát, không phải giá/ID cố định trong test. Không cộng lỗi setup vòng trước
vào 10 nhóm hành vi và không nhân số lượng lỗi theo số test đỏ.

Bằng chứng cuối ở `test-results/integration-38-64-buggy-final-20261208.html`
và thư mục cùng tên bỏ `.html`: 13 ảnh, 18 trace. Trace qua hook hiện có và
quét thêm mẫu JWT/mật khẩu sinh mới không thấy khớp. Output local được ignore.
Báo cáo PROD ở `test-results/integration-38-64-prod-final-20261208.html`.
Chưa thay thế review chéo hoặc bằng chứng CI ba browser.
## Đối chiếu regression Docker #55 — 09/12/2026

Run [48267599953](https://github.com/lethanhvu005/automation_testing/actions/runs/48267599953)
tại SHA `d6a3088` chạy toàn bộ 72 test trên Docker BUGGY: **58 passed, 14 failed**.
Trong đó 13 test đỏ thuộc các nhóm hành vi đã ghi nhận bên dưới; lỗi thứ 14 là
locator footer không tương thích DOM image Docker cũ, không tính là bug sản phẩm.
Footer đã được bổ sung locator phù hợp và hai contract test; assertion nghiệp vụ
và kiểm tra popup không thay đổi. Kết quả CI sau sửa được cập nhật trong PR #69.

PROD public kiểm tra độc lập đạt **72 passed** với 2 worker; lần trước có timeout
điều hướng/API được lưu riêng, chưa đủ cơ sở kết luận bug sản phẩm. Probe retry
cố ý tạo lỗi transport không thuộc danh sách lỗi nghiệp vụ.
Chi tiết và ảnh kiểm chứng: [bàn giao #55/#56](ISSUES_55_56.md).


## ACCOUNT-BUG-01 — Không lưu được hồ sơ

Ngày 09/12/2026, baseline `c664441` cùng thay đổi #51/#57; Chromium, cùng test/assertions.

**Tiền điều kiện:** tài khoản mới riêng qua API, đăng nhập UI thành công, mở Profile.
Không chỉnh sửa tài khoản session dùng chung hoặc mật khẩu.

**Tái hiện:** sửa first name, last name và phone thành dữ liệu khác; chọn Update Profile;
quan sát response và thông báo; reload trang.

**Mong đợi:** lưu thành công, dữ liệu mới còn sau reload và GET `/users/me` trả cùng giá trị.
**Thực tế BUGGY:** PUT `/user/{id}` trả 404, form hiển thị `Resource not found`.
Lần chụp bổ sung xác nhận reload vẫn hiển thị dữ liệu cũ. PROD gọi PUT `/users/{id}`,
trả 200, hiển thị `Your profile is successfully updated!`; UI sau reload và API đều đúng.

**Test:** `tests/ui/test_account.py::test_account_profile_update_persists_after_reload`.
Trên BUGGY assertion dừng ở HTTP 404; không báo bước đối chiếu persistence của test đã chạy qua.
Kiểm tra tài khoản session không bị thay đổi nằm trong `finally` và vẫn thực hiện.

![PROD lưu thành công](screenshots/issue51/prod-02-profile-save.png)

![PROD dữ liệu sau reload](screenshots/issue51/prod-03-profile-reload.png)

![BUGGY không lưu được](screenshots/issue51/buggy-02-profile-save.png)

![BUGGY dữ liệu cũ sau reload](screenshots/issue51/buggy-03-profile-reload.png)

Ảnh chụp trực tiếp riêng form Profile, không đưa vùng thiết lập 2FA vào bằng chứng chia sẻ.
Tên/email/điện thoại là dữ liệu test. Chưa kết luận thêm lỗi khác từ các trường ngoài phạm vi assertion.

## Hồi quy #51/#57 — 09/12/2026

Full PROD **73 passed**; full BUGGY **57 passed, 16 failed**, không error/skip/xfail/rerun.
Giữ nguyên kỳ vọng nghiệp vụ trên hai môi trường.

| Nhóm hành vi | Số ca đỏ BUGGY |
|---|---:|
| Login identity / required fields | 1 / 3 |
| Catalogue search / sort / price filter | 1 / 1 / 1 |
| Product quantity button / add toast | 1 / 1 |
| Cart subtotal, gồm hai BDD Examples / remove | 4 / 1 |
| Contact subject | 1 |
| Account profile update | 1 |

Login negative hiện dùng `test_login_invalid_or_empty_is_rejected` và bốn case JSON;
các node cũ trong báo cáo lịch sử đã được ánh xạ vào test này, không mất coverage.
Hai BDD Examples quantity 2/3 đều đỏ vì thành tiền dòng bằng 0, cùng nhóm CART-BUG-01,
không phải hai lỗi mới. Test thiếu token, hai API mới và test chặn ảnh đều đạt.
Report/trace local: `test-results/51-57-full-buggy.html` và thư mục `51-57-full-buggy/`.
Đối chứng: `test-results/51-57-full-prod.html`. Bảng test case/lệnh chạy ở
[bàn giao #51/#57](ISSUES_51_57.md). Tại mốc 09/12/2026 chưa có CI (hiện CI Docker PROD
Chromium và BUGGY đã hoạt động trên `main`; matrix ba browser vẫn thuộc #43).
