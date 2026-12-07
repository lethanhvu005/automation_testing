# Toolshop Automation Testing

Bộ kiểm thử sử dụng Python 3.12, Playwright và Pytest. Phần bàn giao hiện tại
gồm cấu hình PROD/BUGGY, API context, đăng ký tài khoản test, xác thực Bearer token và BasePage điều hướng.

## Phạm vi bàn giao

| Đầu việc | Nội dung | Phụ trách |
|---|---|---|
| [#54](https://github.com/lethanhvu005/automation_testing/issues/54) | Dependencies, cấu hình môi trường và hướng dẫn cài đặt | Vũ |
| [#52](https://github.com/lethanhvu005/automation_testing/issues/52) | API context, tài khoản test và token fixtures | Vũ |
| [#37](https://github.com/lethanhvu005/automation_testing/issues/37) | BasePage và smoke điều hướng PROD/BUGGY | Phan |
| [#40](https://github.com/lethanhvu005/automation_testing/issues/40) | Fixture session/autouse cho test ID data-test | Phan |

Phần thay đổi được gửi review tại [PR #59](https://github.com/lethanhvu005/automation_testing/pull/59).
PR #59 đã merge; Phan đã review chéo. BasePage và navigation smoke được bổ sung ở #37; POM chức năng, storage state, BDD và CI tiếp tục ở các đầu việc sau.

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
$env:PYTHONUTF8=1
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
| configure_playwright | session, autouse | Dùng data-test cho get_by_test_id trong mọi context |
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

## BasePage — issue #37

Phan phụ trách [#37](https://github.com/lethanhvu005/automation_testing/issues/37).
Lớp `pages.base_page.BasePage` nhận `page`, `base_url` và `route_prefix`
từ các fixture hiện có; không tự tạo cấu hình hay viết cứng hostname.

```python
from pages.base_page import BasePage

app = BasePage(page, base_url, route_prefix).open('/auth/login')
```

Page Object con có thể kế thừa BasePage và gọi
`super().open('/auth/login')`. `open()`, `reload()`, `go_back()` trả lại
chính Page Object để nối hành động. Các thao tác chờ `domcontentloaded`;
test dùng `expect()` để chờ và kiểm tra trạng thái cụ thể sau đó.
Không dùng `networkidle` hoặc sleep để chờ mọi request nền kết thúc.

`url_for(path)` nhận đường dẫn tương đối của ứng dụng, chấp nhận có hoặc
không có dấu `/` đầu. Với ROUTE_PREFIX rỗng, đường dẫn là `/auth/login`;
với ROUTE_PREFIX `/#`, đường dẫn là `/#/auth/login`. Query string được giữ.
Không truyền URL tuyệt đối, URL dạng `//host` hoặc hash prefix vào `path`;
cấu hình môi trường quyết định origin và kiểu routing.

BasePage chỉ chứa hành động điều hướng, không chứa assertion nghiệp vụ.
Cấu hình test ID (#40) được bổ sung ở phần dưới. Marker/discovery mở rộng (#41),
LoginPage (#48) và auth state (#53) tiếp tục ở các đầu việc tương ứng.

### Kiểm chứng #37

Kết quả local ngày 07/12/2026, Python 3.12, đúng phiên bản requirements:

| Kiểm tra | Kết quả |
|---|---|
| `pip check` | Không có xung đột |
| Offline: cấu hình, API helper cũ và BasePage mới | 15 passed |
| Chromium PROD: trang chủ và login | 2 passed |
| Chromium BUGGY: cùng hai đường dẫn, chỉ đổi cấu hình | 2 passed |

Môi trường Python 3.11 cũ ở thư mục cha không khởi chạy được, nên lần kiểm
chứng này sử dụng một venv Python 3.12 và browser đúng phiên bản ở thư mục tạm.
Khi chạy lại, tạo venv theo hướng dẫn Windows, bật `PYTHONUTF8=1` và cài
Chromium cho đúng phiên bản Playwright. Không cần sửa requirements.

Các lệnh dưới đây chạy trong thư mục repo, sau khi chọn môi trường:

```powershell
# Kiểm tra offline, không gọi site/API.
.\.venv\Scripts\python.exe -m pytest tests/test_config.py tests/test_api_support.py tests/test_base_page.py -q

# Chỉ kiểm tra UI navigation, không tạo tài khoản hay đổi dữ liệu.
.\.venv\Scripts\python.exe -m pytest tests/ui/test_navigation_smoke.py --browser chromium -q --tracing retain-on-failure --screenshot only-on-failure --html=report-navigation.html --self-contained-html
```

Lặp lệnh UI sau khi đổi BASE_URL/API_URL/ROUTE_PREFIX sang BUGGY.
`pytest -m "not api"` hiện gồm cả navigation UI, nên cần site hoạt động;
dùng danh sách tệp offline ở trên khi cần kiểm tra không có mạng.
Smoke này kiểm URL và tiêu đề ứng dụng; chưa thay thế các test chức năng
hoặc yêu cầu full suite/CI ba trình duyệt của đồ án.

| ID | Chức năng | Mô tả / tiền điều kiện | Bước thực hiện | Input | Kết quả mong đợi |
|---|---|---|---|---|---|
| BP-OFF-01 | Ghép URL | Cấu hình origin hợp lệ, Page giả lập | Khởi tạo BasePage, mở đường dẫn, kiểm lệnh navigation | Sáu bộ path/prefix, gồm query và dấu slash | URL thường/hash đúng, không lặp slash ở chỗ nối |
| BP-OFF-02 | Ràng buộc path | Origin do cấu hình quyết định | Truyền đường dẫn không hợp lệ | URL tuyệt đối, network-path, fragment | ValueError, không gọi browser navigation |
| BP-UI-01 | Mở trang chủ | Site đã cấu hình hoạt động | BasePage.open('/'), kiểm URL và tiêu đề | BASE_URL, ROUTE_PREFIX | Đúng trang Toolshop |
| BP-UI-02 | Mở login | Site đã cấu hình hoạt động | BasePage.open('/auth/login'), kiểm URL và tiêu đề | Cùng path cho PROD/BUGGY | Đúng URL login và tiêu đề Toolshop |

Codex hỗ trợ Phan triển khai BasePage, kiểm chứng và tài liệu #37.
Vũ review chéo phần này trước khi merge. Kết quả ở trên chỉ nghiệm thu
phạm vi điều hướng #37; CI và các chức năng khác tiếp tục theo issue riêng.

## Cấu hình test ID — issue #40

Phan phụ trách [#40](https://github.com/lethanhvu005/automation_testing/issues/40).
Fixture `configure_playwright(playwright)` trong `conftest.py` có
`scope='session'`, `autouse=True`, gọi
`playwright.selectors.set_test_id_attribute('data-test')`.
Các Page Object dùng `get_by_test_id()` theo cấu hình chung; không đặt tùy
chọn test ID trong `pytest.ini`. Fixture API/auth và scope hiện có giữ nguyên.

Test `tests/test_playwright_config.py` dùng HTML cục bộ gồm hai nút có
cùng giá trị ID nhưng khác thuộc tính `data-test` và `data-testid`.
Trong hai context mới, `get_by_test_id()` phải chọn đúng nút `data-test`,
được kiểm bằng `expect()`. Đây là kiểm tra cấu hình nền tảng, không thay
thế các test chức năng UI của đồ án.

### Kiểm chứng #40

Kết quả local ngày 07/12/2026, Python 3.12, Chromium, đúng requirements:

| Kiểm tra | Kết quả |
|---|---|
| Collection | 22 tests collected |
| Toàn bộ suite hiện có trên PROD, gồm API/auth và navigation smoke | 22 passed |
| Cùng suite trên BUGGY, chỉ đổi cấu hình môi trường | 22 passed |
| Đối chiếu AST fixture trước/sau | API/auth và scope không đổi |

Sau khi chọn môi trường theo hướng dẫn ở trên:

```powershell
# Riêng kiểm tra test ID, không gọi website/API.
.\.venv\Scripts\python.exe -m pytest tests/test_playwright_config.py --browser chromium -q

# Toàn bộ suite hiện có.
.\.venv\Scripts\python.exe -m pytest --browser chromium -q
```

Lần kiểm chứng dùng venv Python 3.12 và browser ở thư mục tạm đã chuẩn bị
cho #37. Bật UTF-8 và cài Chromium đúng phiên bản khi tạo môi trường mới.
Codex hỗ trợ Phan triển khai fixture, test và tài liệu #40; Vũ review chéo
trước khi merge.
