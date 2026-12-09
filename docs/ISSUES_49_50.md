# Bàn giao CartPage và ContactPage — #49, #50

Ngày kiểm tra: 07/12/2026. Nền tảng: Python 3.12.10, Chromium, dependencies hiện có.

## Phạm vi và baseline

- Baseline triển khai: `5b82854`, ban đầu detached tại `origin/main`.
- Main đã có BasePage #37, data-test #40, discovery/marker #41,
  API fixtures #52, browser authentication #53 và LoginPage #48.
- Working tree sạch trước triển khai. Không có PR mở tại thời điểm rà soát.
- #38 còn mở, giao PhanHoang12; chưa có HomePage/ProductPage trong checkout.
  #49 và #50 còn mở, giao lethanhvu005; chưa có comment trên ba issue này.
- Baseline thu thập 39 test. Nhóm BasePage, browser auth và data-test đạt 16/16.

Giữ nguyên BasePage, LoginPage, browser_auth, api_support, settings, conftest,
report_security và pytest.ini. Không thay đổi auth state, marker hay quy tắc che secret.

## #49 — CartPage

`pages/cart_page.py` kế thừa BasePage, dùng constructor và URL routing hiện có.

| Phương thức | Chức năng |
|---|---|
| `open_cart()` | Mở `/checkout`, chờ tổng tiền hoặc thông báo giỏ đã rỗng |
| `get_cart_items()` | Trả danh sách CartItem: tên, quantity, đơn giá, thành tiền |
| `get_item_quantity(name)` | Đọc số lượng tại đúng dòng |
| `get_item_unit_price(name)` | Đọc đơn giá bằng Decimal |
| `get_item_subtotal(name)` | Đọc thành tiền bằng Decimal |
| `get_cart_total()` | Đọc tổng tiền; trả 0 khi UI xác nhận giỏ rỗng và không còn dòng |
| `update_quantity(name, quantity)` | Điền quantity, phát sự kiện blur, chờ tổng tiền thay đổi |
| `remove_item(name)` | Xóa dòng khớp tên chính xác, chờ dòng biến mất và tổng tiền cập nhật |
| `is_cart_empty()` | Kiểm tra thông báo rỗng và số dòng bằng 0 |

Locator tập trung trong POM; nút xóa dùng `a.btn-danger` trong đúng dòng vì DOM
không có test ID, accessible name hoặc href cho anchor này. Tiền được chuyển bằng
Decimal; dữ liệu không đúng định dạng gây lỗi rõ ràng. Không dùng sleep hay `/carts`
API để dựng giỏ hoặc đồng bộ thao tác. Các phép đối chiếu tiền nằm trong test.

`tests/ui/test_cart_page.py` có bốn ca độc lập:

1. Đọc hai sản phẩm và đối chiếu đơn giá, quantity, thành tiền, tổng tiền.
2. Đổi quantity một sản phẩm lên 3, kiểm tra dòng còn lại không đổi.
3. Xóa một trong hai sản phẩm, kiểm tra dòng còn lại và tổng tiền; xóa tiếp để kiểm tra giỏ rỗng.
4. Tạo hai context riêng: giỏ A có hai sản phẩm, giỏ B có một sản phẩm; xác nhận không dùng chung giỏ.

Giá kỳ vọng lấy từ UI trang sản phẩm, ID và tên lấy từ catalog tại thời điểm chạy.
Mỗi test dùng context ẩn danh riêng; không ghi vào tài khoản session dùng chung.
Helper `_populate_cart` chỉ mở sản phẩm và thêm vào giỏ bằng các locator đã kiểm tra.
Đây là setup tạm cho CartPage, không phải phần triển khai ProductPage #38.
Sau khi #38 được tích hợp, cần thay helper bằng ProductPage và chạy lại luồng liên trang.

Giới hạn quan sát: trên PROD, truy cập checkout khi context chưa từng tạo giỏ chỉ
hiển thị các bước checkout, không có bảng hoặc thông báo giỏ rỗng. `open_cart()`
không suy diễn màn hình này thành giỏ rỗng; nó báo timeout. Ca xóa hết hàng kiểm tra
trạng thái rỗng của giỏ đã được tạo. Ca cách ly kiểm tra hai giỏ thực tế khác nhau.
Đồng bộ đổi quantity hiện dựa trên thay đổi tổng tiền, phù hợp sản phẩm có đơn giá
dương đang kiểm tra; chưa xác minh sản phẩm miễn phí hoặc dòng áp dụng khuyến mãi.

`tests/test_cart_money.py` bổ sung chín trường hợp cho Decimal và định dạng không hợp lệ.

## #50 — ContactPage

`pages/contact_page.py` kế thừa BasePage và tập trung các locator của form.
Các phương thức: `open_contact`, `fill_first_name`, `fill_last_name`, `fill_email`,
`select_subject`, `fill_message`, `fill_contact_form`, `attach_file`, `get_attachment`,
`submit`, `get_validation_message`, `get_success_message`.
Validation được kiểm chứng cho subject và message. UI tests và BDD steps có thể
gọi trực tiếp các phương thức này; đợt này không bổ sung runner BDD ngoài phạm vi.

`tests/ui/test_contact_page.py` kiểm tra gửi tệp rỗng và validation khi thiếu subject/message.
Email riêng được sinh cho mỗi test. File `empty.txt` tạo bằng tmp_path, ghi `b''`,
kiểm tra `stat().st_size == 0`, sau đó kiểm tra tên và kích thước trong FileList
của trình duyệt. Test chỉ đạt khi form trả đúng thông báo gửi thành công.

Contract quan sát trên PROD: trợ giúp yêu cầu tệp `.txt`, 0 KB. Khi gửi thử thực tế,
`POST /messages` và `POST /messages/{id}/attach-file` trả 200; UI hiển thị
`Thanks for your message! We will contact you shortly.`
BUGGY có nội dung trợ giúp khác (.txt/.pdf/.jpg, nhỏ hơn 500 KB), nhưng test vẫn dùng
cùng tệp `.txt` 0 byte và cùng kỳ vọng gửi thành công như PROD.

## Chạy lại

Chọn BASE_URL, API_URL và ROUTE_PREFIX theo README, đặt `$env:PYTHONUTF8='1'`.

```powershell
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest tests/ui/test_cart_page.py --browser chromium -q --output=test-results/cart-only
.\.venv\Scripts\python.exe -m pytest tests/ui/test_contact_page.py --browser chromium -q --output=test-results/contact-only
.\.venv\Scripts\python.exe -m pytest --browser chromium -q --output=test-results/full --screenshot=only-on-failure --tracing=retain-on-failure
.\.venv\Scripts\python.exe -m pytest tests/ui/test_cart_page.py tests/ui/test_contact_page.py -n 2 --browser chromium -q --output=test-results/parallel
```

Dùng thư mục output riêng cho mỗi lần chạy để không xóa bằng chứng lần trước.
Trace/report nằm trong test-results đã được ignore; không đưa auth state hoặc token vào Git.

## Kết quả kiểm chứng

| Lần chạy | Passed | Failed | Error / Skip |
|---|---:|---:|---:|
| Full PROD | 54 | 0 | 0 / 0 |
| Full BUGGY, cùng source và assertion | 46 | 8 | 0 / 0 |
| UI mới trên PROD | 6 | 0 | 0 / 0 |
| UI mới trên BUGGY | 2 | 4 | 0 / 0 |
| UI mới PROD, xdist 2 worker | 6 | 0 | 0 / 0 |
| ContactPage PROD chạy riêng | 2 | 0 | 0 / 0 |
| CartPage PROD chạy riêng | 4 | 0 | 0 / 0 |

Collection sau thay đổi: 54 test, gồm 39 test cũ, 6 UI test mới và 9 ca chuyển đổi tiền.
Toàn bộ 39 test cũ đạt trên PROD. BUGGY giữ nguyên 35 test cũ đạt và 4 lỗi Login đã biết.
Không dùng skip, xfail hoặc rerun để đổi kết quả. Bốn UI test mới đỏ được gộp thành
ba nhóm hành vi: thành tiền dòng bằng 0 (hai ca), xóa không có hiệu lực (một ca),
Contact báo thiếu subject đã chọn (một ca). Chi tiết tại [BUG_REPORT](BUG_REPORT.md).

Artifact local:

- `test-results/full-prod-49-50.xml`: 54 passed, 100,67 giây.
- `test-results/final-buggy-49-50.xml`: 46 passed, 8 failed, 118,75 giây.
- `test-results/final-buggy-49-50/`: ảnh và trace các test lỗi, qua hook che secret hiện có.
- `test-results/parallel-prod-49-50.xml`: 6 passed, 31,81 giây.

Trong vòng kiểm tra đầu, đã sửa bộ lọc ECO làm loại hết catalog BUGGY và setup cách ly
giỏ chưa khởi tạo trên PROD. Đây là lỗi/giới hạn setup, không được tính vào lỗi nghiệp vụ.
Các số liệu phía trên là kết quả chạy lại sau khi sửa; không thay đổi business assertion.

## Trạng thái bàn giao

Branch bàn giao: `feat/49-50-cart-contact`. Sau khi kiểm chứng, chủ repository đã cho phép
commit, push và mở PR để Phan review. Chưa merge hoặc đóng issue.
Codex hỗ trợ triển khai và chạy kiểm thử; chưa có xác nhận review của thành viên nhóm.
Trước khi merge cần Phan review POM, helper tạm cho #38 và các kết quả BUGGY;
phần tích hợp ProductPage tiếp tục sau khi #38 hoàn thành.

## Cập nhật tích hợp ProductPage — 08/12/2026

PR #64 đã merge; các mô tả chờ merge ở trên là trạng thái bàn giao ngày 07/12.
Nhánh #38 của Phan đã cập nhật theo main `7a407af`. Helper `_populate_cart`
hiện gọi `ProductPage.open_by_id`, `read_details`, `add_to_cart` và locator
thuộc POM; không còn locator sản phẩm viết trong helper test. Dữ liệu chọn hàng
vẫn từ API, giá kỳ vọng vẫn từ UI; toàn bộ assertion giỏ của Vũ giữ nguyên.

ProductPage chờ toast cũ ẩn trước lần thêm kế tiếp để tránh alert trùng trên
BUGGY. Không yêu cầu toast BUGGY phải thành công trong setup CartPage; assertion
thông báo thành công vẫn do test ProductPage kiểm và tiếp tục phát hiện lỗi.

Full suite cuối: PROD 66 passed; BUGGY 53 passed, 13 failed; không error/skip.
Ba ca cart BUGGY vẫn phát hiện subtotal 0 và xóa không có hiệu lực; ca cách ly
hai context đạt. Contact vẫn bị chặn bởi subject validation. Report và trace
ở `test-results/integration-38-64-*-final-20261208*` (ignored).
Chưa đóng #49/#50 tự động; đối chiếu đủ nghiệm thu qua issue/review trước khi đóng.
