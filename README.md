# Toolshop Automation Testing

Bộ kiểm thử sử dụng Python 3.12, Playwright và Pytest. Phần bàn giao hiện tại
gồm cấu hình PROD/BUGGY, API context, đăng ký tài khoản test, xác thực Bearer token,
BasePage điều hướng, browser auth state và LoginPage.

## Phạm vi bàn giao

| Đầu việc | Nội dung | Phụ trách |
|---|---|---|
| [#54](https://github.com/lethanhvu005/automation_testing/issues/54) | Dependencies, cấu hình môi trường và hướng dẫn cài đặt | Vũ |
| [#52](https://github.com/lethanhvu005/automation_testing/issues/52) | API context, tài khoản test và token fixtures | Vũ |
| [#37](https://github.com/lethanhvu005/automation_testing/issues/37) | BasePage và smoke điều hướng PROD/BUGGY | Phan |
| [#39](https://github.com/lethanhvu005/automation_testing/issues/39) | Footer component, popup GitHub và kiểm tra trang gốc tiếp tục hoạt động | Phan |
| [#40](https://github.com/lethanhvu005/automation_testing/issues/40) | Fixture session/autouse cho test ID data-test | Phan |
| [#41](https://github.com/lethanhvu005/automation_testing/issues/41) | Marker, test discovery và cấu hình đường dẫn feature BDD | Phan |
| [#42](https://github.com/lethanhvu005/automation_testing/issues/42) | Git ignore, PR template và quy trình review chéo; chờ CI/bảo vệ main | Phan |
| [#53](https://github.com/lethanhvu005/automation_testing/issues/53) | Auth state và context trình duyệt độc lập; chờ review | Vũ |
| [#48](https://github.com/lethanhvu005/automation_testing/issues/48) | LoginPage và kiểm tra xác thực; chờ review | Vũ |

Phần thay đổi được gửi review tại [PR #59](https://github.com/lethanhvu005/automation_testing/pull/59).
PR #59 đã merge; Phan đã review chéo. BasePage và cấu hình test ID đã được tích hợp qua PR #60/#61.
Phần #53/#48 được bàn giao trên nhánh `feat/53-48-browser-auth-login` để review trước khi merge.
Các POM còn lại, BDD và CI tiếp tục theo phân công.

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
| auth_state | session | Lưu trạng thái đăng nhập, một lần mỗi worker/browser |
| authenticated_context_factory | function | Tạo thêm context có auth, được plugin quản lý artifact và đóng context |
| authenticated_context | function | Context xác thực mới cho từng test |
| logged_in_page | function | Page mới trong authenticated_context |

`User` có thuộc tính email/password/id; password bị loại khỏi repr.
Truyền `headers=auth_headers` hoặc `headers=mutable_auth_headers` khi gọi API bảo vệ.
Fixture session được khởi tạo một lần cho mỗi worker khi chạy xdist.
Email và mật khẩu được sinh ngẫu nhiên bằng `secrets`. Các test sử dụng tài khoản riêng.
Token API được giữ trong bộ nhớ; browser auth state được ghi vào thư mục tạm riêng
của pytest và xóa ở teardown. Khi chẩn đoán, cần loại bỏ thông tin xác thực khỏi log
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

Codex hỗ trợ xây dựng cấu hình, API fixtures, browser auth state, LoginPage,
test kiểm chứng và tài liệu cho #54/#52/#53/#48.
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
Cấu hình test ID (#40) và marker/discovery (#41) được mô tả ở các phần dưới.
LoginPage (#48) và auth state (#53) đã được tích hợp qua PR #62.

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

## Auth state và LoginPage — #53, #48

Baseline: `cd05ce8` trên `origin/main`, kiểm tra ngày 07/12/2026.
Các thay đổi được bàn giao trên nhánh `feat/53-48-browser-auth-login`, chờ Phan review.

### Cơ chế xác thực đã kiểm chứng

Đăng nhập UI bằng tài khoản mới cho thấy PROD lưu `auth-token` trong localStorage;
BUGGY lưu cùng khóa trong sessionStorage. Token lấy qua API cũng mở được trang
`My account` trong browser context mới trên cả hai môi trường.

Fixture `auth_state` tái sử dụng `test_user` và `auth_token` sẵn có, khởi tạo một
context tạm, mở trang tài khoản và xác nhận trạng thái trước khi gọi
`context.storage_state(path=...)`. Không đăng ký thêm session user hoặc đăng nhập
UI lại cho từng test. Context tạo state không ghi trace/video vì chứa bước nạp token.

Playwright storage state không lưu sessionStorage. Trên BUGGY, fixture chỉ lưu khóa
`auth-token` của origin cấu hình vào file tạm riêng; khôi phục bằng `add_init_script`
trước khi ứng dụng chạy. Script kiểm tra origin trước khi ghi. PROD chỉ nạp storage
state, không dùng chiến lược sessionStorage của BUGGY.

State được gắn với cả `BASE_URL`, `API_URL` và `ROUTE_PREFIX`; cấu hình khác bị từ chối
trước khi tạo context. Mỗi worker/browser có thư mục tạm riêng, mỗi lần chạy có đường
dẫn mới. Hai file state được xóa ở teardown, kể cả khi test lỗi; nếu tiến trình bị
dừng cưỡng bức thì thư mục tạm có thể còn lại và cần được dọn trước khi chia sẻ máy.

`authenticated_context_factory` gọi fixture `new_context` của pytest-playwright,
giữ cơ chế đóng context, trace và screenshot của plugin. Các fixture `page`, `context`,
`browser`, `new_context` và `configure_playwright` không bị thay thế.
Context ẩn danh không nhận auth state. Context xác thực dùng cùng user chỉ đọc;
test sửa hồ sơ/giỏ hàng phải dùng tài khoản riêng từ `mutable_user`.

```python
from playwright.sync_api import expect
from pages.login_page import LoginPage

def test_account_page(logged_in_page, base_url, route_prefix):
    account = LoginPage(logged_in_page, base_url, route_prefix).open('/account')
    expect(account.account_title).to_have_text('My account')
```

### LoginPage

`LoginPage` kế thừa BasePage, cung cấp `open_login()`, `fill_email()`,
`fill_password()`, `submit()` và `login()`. Locator được khai báo trong constructor;
assertion nằm trong test. Route `/auth/login` được ghép bằng BasePage hiện có.

Locator được kiểm tra trên trình duyệt thật. Menu PROD dùng `nav-menu`, BUGGY dùng
`nav-user-menu`; Page Object hỗ trợ cả hai, còn assertion vẫn kiểm cùng tên người dùng.
Không dùng tài khoản chung để thử mật khẩu sai.

### Bảo mật báo cáo và artifact

`report_security.py` ghi nhớ credential do helper/API/LoginPage tạo trong bộ nhớ
của worker. Hook `pytest_runtest_makereport` che các giá trị đó trong traceback/log,
bao gồm JWT đầy đủ hoặc rút gọn, và làm sạch trace ZIP sau khi plugin lưu artifact.
POST data dạng base64 cũng được xử lý. Ảnh và cấu trúc trace được giữ lại; nếu không
làm sạch được trace, artifact bị xóa và test báo lỗi teardown.

Đã chạy test lỗi có chủ đích ngoài suite chính trên mỗi môi trường: mỗi lần giữ được
2 trace và 1 screenshot, JSON event trong trace đọc được, không tìm thấy password,
token hoặc JWT rút gọn trong trace/HTML sau xử lý. Đây là kiểm chứng artifact, không
tính vào 39 test hoặc số lỗi sản phẩm. File HTML giữ ảnh nhúng để đối chiếu:
`report-artifact-probe-prod.html`, `report-artifact-probe-buggy.html` (được ignore).

Quá trình ghi trace vẫn có dữ liệu thô trong thư mục tạm trước bước làm sạch.
Chỉ chia sẻ artifact sau khi pytest kết thúc bình thường. Không bật debug log hoặc
đưa password/token ra nội dung trang; bộ lọc không xử lý credential hiển thị thành ảnh.

### Kết quả kiểm chứng #53/#48

Ngày 07/12/2026, Python 3.12.10, Chromium, dependencies giữ nguyên:

| Kiểm tra | PROD | BUGGY |
|---|---|---|
| Collection | 39 test | Cùng suite |
| Toàn suite tuần tự | 39 passed | 35 passed, 4 failed |
| Toàn suite song song `-n 2`, bản cuối | 39 passed | 35 passed, 4 failed |
| 22 test baseline | Đạt | Đạt |
| 4 test UI về auth state/context | Đạt | Đạt |
| Chạy riêng test auth/anonymous | 1 passed | 1 passed |
| Chạy riêng test login với email không tồn tại | 1 passed | 1 passed |
| Hai test cách ly chạy đảo thứ tự trong cùng worker | 2 passed | 2 passed |
| Skip/xfail | 0 | 0 |

Fixture API và `configure_playwright` được đối chiếu AST với baseline: thân hàm và
scope giữ nguyên. `api_support.py` chỉ bổ sung đăng ký giá trị nhạy cảm cho bộ lọc báo cáo.

Sau khi đặt ba biến môi trường và `PYTHONUTF8=1`:

```powershell
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest --browser chromium -q -n 2 --tracing retain-on-failure --screenshot only-on-failure --output=test-results/run-review --html=report-review.html --self-contained-html
.\.venv\Scripts\python.exe -m pytest tests/ui/test_auth_state.py --browser chromium -q --output=test-results/auth-review
.\.venv\Scripts\python.exe -m pytest tests/ui/test_login_page.py --browser chromium -q --tracing retain-on-failure --screenshot only-on-failure --output=test-results/login-review
```

Đổi tên `--output` và report cho mỗi lượt cần giữ bằng chứng. Plugin dọn thư mục output
khi bắt đầu lượt mới; không chạy với output mặc định `test-results` khi cần giữ các
thư mục bằng chứng nằm bên trong.

| ID | Chức năng | Tiền điều kiện / input | Bước kiểm tra | Kết quả mong đợi |
|---|---|---|---|---|
| AUTH-01 | State giữa hai test | Session user và auth state | Mở account trong mỗi test, kiểm rồi ghi probe vào hai storage | Mỗi test bắt đầu không có probe cũ |
| AUTH-02 | Context độc lập | Hai context từ cùng state | Xóa storage, đóng context đầu; reload context thứ hai | Context thứ hai vẫn mở My account |
| AUTH-03 | Phiên ẩn danh | Auth fixture và page mặc định | Mở account trên cả hai page | Page ẩn danh chuyển về form login |
| AUTH-04 | Ràng buộc môi trường | State và config khác base/API/prefix | Yêu cầu khôi phục state | Từ chối config khác trước khi dùng state |
| AUTH-05 | Giới hạn origin | HTML cục bộ thay cho hai origin | Khôi phục BUGGY, mở origin đúng rồi origin khác | Chỉ origin cấu hình có auth-token |
| AUTH-06 | Dọn state | Hai file state tạm | Gọi cleanup hai lần | File được xóa, cleanup lặp không lỗi |
| AUTH-07 | Chiến lược PROD | Config PROD, context giả lập | Khôi phục session | Không thêm script sessionStorage |
| LOGIN-01 | Đăng nhập hợp lệ | Tài khoản mới qua API | Nhập thông tin, submit | My account và tên QA Vu |
| LOGIN-02 | Đăng nhập sai | Email ngẫu nhiên không tồn tại | Submit rồi thử mở account | Invalid email or password; vẫn về login |
| LOGIN-03 | Validation | Thiếu email, thiếu password, cả hai trống | Submit từng bộ dữ liệu | Thông báo bắt buộc đúng từng trường |
| SEC-01 | Che credential | Password/JWT trong thông báo | Chạy bộ lọc và kiểm tra trace ZIP giả lập | Giá trị được che, dữ liệu ảnh giữ nguyên |

Bốn test đỏ trên BUGGY được ghi trong [báo cáo lỗi LoginPage](docs/BUG_REPORT.md),
gộp thành hai nhóm hành vi. Phần #53 đạt kiểm chứng local; phần #48 chạy đạt PROD và
phát hiện sai lệch trên BUGGY. Cần Phan review các thay đổi và tái hiện lỗi trước khi
nghiệm thu GitHub; chưa đóng issue.

## Marker và test discovery — issue #41

Phan phụ trách [#41](https://github.com/lethanhvu005/automation_testing/issues/41).
`pytest.ini` khai báo đủ sáu marker, bật `--strict-markers` và
`--strict-config`. Marker hoặc tùy chọn cấu hình viết sai sẽ được báo lỗi.

| Marker | Mục đích | Số test được chọn ở mốc #41 |
|---|---|---:|
| smoke | Kiểm tra nhanh đại diện cho cấu hình, API auth và điều hướng | 6 |
| regression | Chạy lại hành vi và kiểm tra nền tảng đang có | 39 |
| api | Gọi API Toolshop thật; có thể tạo tài khoản riêng | 4 |
| ui | Kiểm thử giao diện Toolshop qua Page Object | 11 |
| route | Chặn request hoặc giả lập phản hồi | 0, sẽ bổ sung ở #46/#57 |
| bdd | Luồng nghiệp vụ bằng pytest-bdd | 0, sẽ bổ sung ở #46/#57 |

Các nhóm có thể giao nhau: một test có thể vừa `ui`, vừa `regression`,
vừa `smoke`; không cộng các cột marker thành số test duy nhất.
Test nền tảng ở `tests/test_*.py` dùng marker `regression`.
Các module `tests/ui/` dùng `ui, regression`; `tests/api/` dùng
`api, regression`. Smoke được gắn riêng vào các test đại diện đã có.

### Quy ước và phạm vi thu thập

- Tệp: `test_<chuc_nang>.py`; hàm:
  `test_<chuc_nang>_<kich_ban>_<ket_qua_mong_doi>`; lớp test nếu dùng bắt đầu `Test`.
- Mỗi test có docstring mục tiêu, tiền điều kiện, kết quả mong đợi.
- Chạy mặc định từ repo thu thập trong `tests/`, gồm kiểm tra nền tảng,
  `tests/ui/`, `tests/api/`, `tests/bdd/`.
- `python_files = test_*.py` và `python_functions = test_*` quy định
  discovery. `norecursedirs` loại thư mục môi trường/cache/output và các
  bài thực hành `buoi*`, `clinic`, `exercises`.
- Test lỗi hoặc TODO ở các thư mục suite chính vẫn được phát hiện và phải
  hoàn thiện. Không dùng lọc marker, skip hoặc đổi assertion để che lỗi BUGGY.
- Tên hàm, docstring, decorator parametrize và assertion hiện có được giữ
  nguyên; thay đổi test chỉ thêm marker cấp module, cùng import pytest khi cần.
- Các tệp test nên có tên riêng để tránh trùng tên module khi pytest import.

Ví dụ module UI:

```python
import pytest

pytestmark = [pytest.mark.ui, pytest.mark.regression]
```

Module API dùng `api, regression`; module BDD dùng `bdd, regression`.
Test mock giao diện bổ sung `route` cùng `ui, regression`.
Khai báo marker mới trong pytest.ini trước khi sử dụng.

### Cấu trúc BDD

```text
tests/bdd/
  features/                 # các tệp .feature
  step_defs/test_*.py        # runner và step definitions
```

`bdd_features_base_dir = tests/bdd/features` tính từ pytest root.
Trong runner dùng `@scenario('ten.feature', 'Ten scenario')` hoặc
`scenarios('ten.feature')`; step gọi Page Object đã có. Đặt runner
`test_*.py` để pytest phát hiện, không ánh xạ cùng scenario ở hai runner.
Hai thư mục được giữ bằng `.gitkeep`; phần BDD nghiệp vụ thực hiện ở #46/#57.

### Lệnh chạy theo nhóm

Sau khi chọn BASE_URL/API_URL/ROUTE_PREFIX và bật UTF-8:

```powershell
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest -m smoke --browser chromium -q
.\.venv\Scripts\python.exe -m pytest -m regression --browser chromium -q
.\.venv\Scripts\python.exe -m pytest -m api -q
.\.venv\Scripts\python.exe -m pytest -m ui --browser chromium -q

# Nền tảng không gọi website/API công khai; một số test vẫn cần Chromium.
.\.venv\Scripts\python.exe -m pytest -m "not (ui or api)" --browser chromium -q
```

Chưa có test `route` hoặc `bdd` nghiệp vụ ở mốc này; chọn riêng nhóm
rỗng sẽ trả exit code 5 của pytest. Khi thêm test, cập nhật số lượng ở trên.

### Kiểm chứng #41

Ngày 07/12/2026, Python 3.12, Chromium, dependencies giữ nguyên:

| Kiểm tra | Kết quả |
|---|---|
| Collection so với main trước thay đổi | Cùng 39 node, không mất/trùng/đổi tên test |
| Full suite PROD | 39 passed |
| Smoke PROD | 6 passed, 33 deselected |
| Smoke BUGGY, chỉ đổi cấu hình | 6 passed, 33 deselected |
| Kiểm tra discovery/BDD trong project tạm | 3 passed: 1 test thường và 2 dòng Examples |
| Marker viết sai trong project tạm | Collection từ chối đúng, exit 2 |
| Đối chiếu AST các hàm/lớp test | Giữ nguyên nội dung và decorator cũ |

Project tạm dùng đúng cấu hình mới để xác minh bài thực hành/tệp sai tên
không được thu thập và runner lồng trong step_defs tìm được feature.
Các ca giả lập này không đưa vào repo hay tính là BDD nghiệp vụ đã hoàn thành.
Lần kiểm chứng #41 chạy full PROD và smoke trên hai môi trường; kết quả
full BUGGY cùng các lỗi LoginPage được theo dõi tại [BUG_REPORT](docs/BUG_REPORT.md).

Môi trường kiểm chứng là venv Python 3.12 và browser tạm đã chuẩn bị.
Codex hỗ trợ Phan cấu hình discovery/marker và tài liệu #41; Vũ review chéo
trước khi merge. CI ba trình duyệt tiếp tục ở #43.

Tham khảo: [pytest configuration](https://docs.pytest.org/en/stable/reference/reference.html#configuration-options),
[pytest-bdd feature paths](https://pytest-bdd.readthedocs.io/en/stable/#feature-file-paths).

### CartPage và ContactPage — #49/#50

Bổ sung POM cho đọc/cập nhật/xóa giỏ hàng và gửi Contact với tệp `.txt` 0 byte.
Baseline `5b82854`; collection hiện tại 54 test. Full PROD đạt 54/54; BUGGY đạt 46,
lỗi 8 (4 lỗi Login đã biết và 4 ca mới thuộc 3 nhóm lỗi Cart/Contact). Sáu UI test mới
chạy song song với hai worker đạt trên PROD. Không đổi assertion giữa hai môi trường.

Chi tiết phương thức, kết quả, artifact và giới hạn tích hợp ProductPage #38:
[bàn giao #49/#50](docs/ISSUES_49_50.md). Bằng chứng lỗi:
[BUG_REPORT](docs/BUG_REPORT.md). Phần #49/#50 được bàn giao trên branch
`feat/49-50-cart-contact` để Phan review trước khi merge.

## Git ignore và quy trình PR — issue #42

Phan phụ trách [#42](https://github.com/lethanhvu005/automation_testing/issues/42).

- `.gitignore` loại môi trường thật, venv/cache, auth state/session state, secrets,
  report/trace và output sinh ra; giữ `.env.example`, dữ liệu test và ảnh tài liệu.
- [Mẫu PR](.github/PULL_REQUEST_TEMPLATE.md) yêu cầu issue, thay đổi, lệnh/kết quả,
  CI run và reviewer là thành viên còn lại.
- [Quy trình Git và review](docs/PR_WORKFLOW.md) mô tả từ tạo nhánh đến nghiệm thu,
  cùng cấu hình bảo vệ main để người có quyền quản trị áp dụng.

Ngày 08/12/2026 đã có 6 PR merge và commit của cả hai người; GitHub Actions chưa
có lượt chạy, main chưa được bảo vệ. Phan có quyền push nhưng không có admin.
Chưa nghiệm thu #42 cho đến khi có PR được Vũ Approve, CI từ #43 và cấu hình
bảo vệ nhánh thực tế. Không đóng issue chỉ vì đã có template.

## Footer và tab GitHub — issue #39

Phan phụ trách [#39](https://github.com/lethanhvu005/automation_testing/issues/39).
Nhánh `feat/39-footer-new-tab` dựa trên main `8cc58bf`; PR #66 của #38 còn
chờ review tại thời điểm bắt đầu triển khai. Thành phần này dùng được với các
Page Object hiện có và tiếp tục dùng cho ca navigation của #46.

### Thành phần bàn giao

| Thành phần | Giao diện / trách nhiệm |
|---|---|
| `pages/components/footer.py` | `Footer(page)`, locator `root` theo role contentinfo; `github_link` theo data-test footer-learn-github bên trong footer |
| `Footer.open_github() -> Page` | Đăng ký `page.expect_popup()` trước khi click; chờ domcontentloaded rồi trả popup để test kiểm chứng và đóng |
| `tests/ui/test_navigation.py` | Một ca UI/regression kiểm tra tab mới và tiếp tục thao tác trên trang gốc |
| `pages/components/__init__.py` | Khởi tạo package component dùng chung |

Footer là component được ghép với Page, không tự tạo context hoặc cấu hình URL.
Điều hướng Toolshop dùng BasePage và BASE_URL/ROUTE_PREFIX từ fixture; phần kiểm
tra tương tác sau popup tái sử dụng LoginPage. Locator nằm trong POM/component,
assertion nằm trong test. API/auth fixtures và cấu hình pytest giữ nguyên.

Khảo sát trực tiếp cả PROD và BUGGY cho thấy link có target `_blank`, rel
`noopener`, cùng đích `https://github.com/testsmith-io/practice-software-testing`.
Test chốt URL ngoài này làm expected; BASE_URL/API_URL vẫn cấu hình ứng dụng
Toolshop. Link được click thật, popup được Playwright ghi nhận qua expect_popup.
`popup.opener()` kiểm tra quan hệ Page trong Playwright.

### Bảng test case #39

| ID | Chức năng / mô tả | Tiền điều kiện | Input | Các bước | Kết quả mong đợi |
|---|---|---|---|---|---|
| F39-UI-01 | GitHub mở tab mới, trang gốc tiếp tục hoạt động | Context mới, site theo cấu hình sẵn sàng và GitHub truy cập được | URL GitHub đã khảo sát; email giả footer-navigation@example.com | Mở home; kiểm href/target; gọi open_github; kiểm Page mới/opener/URL; kiểm URL và footer trang gốc; đóng popup trong finally; dùng LoginPage mở login và điền email | Popup khác Page gốc, đúng repo GitHub; trang gốc vẫn ở home trước khi điều hướng; popup đóng; Page gốc còn mở, đi đúng login URL và ô email nhận đúng giá trị |

Test có docstring mục tiêu/tiền điều kiện/kết quả mong đợi, marker `ui` và
`regression`; dùng context function-scoped hiện có. Dùng cùng source và assertion
cho PROD/BUGGY, chỉ đổi ba biến cấu hình. Thao tác email chỉ điền form.

### Kiểm chứng #39

Ngày 08/12/2026, Python 3.12.10, Chromium, dependencies theo requirements:

| Lần chạy | Kết quả | Thời gian |
|---|---|---|
| Riêng F39-UI-01, PROD | **1 passed**, có HTML/trace/screenshot | 6.47 giây |
| Riêng F39-UI-01, BUGGY | **1 passed**, cùng source/assertion, có HTML/trace/screenshot | 6.03 giây |
| Full PROD, vòng đầu | 50 passed, 1 failed, 4 errors | 52.27 giây |
| Full PROD, kiểm tra lại sau sự cố API/dữ liệu | **55 passed** | 80.98 giây |
| Full BUGGY | **47 passed, 8 failed**, không error/skip | 68.28 giây |

Full suite của nhánh này gồm 54 test main và 1 test mới; 12 node #38 còn trên PR
riêng nên chưa nằm trong số 55. Tám ca đỏ BUGGY thuộc Login 4, Cart 3, Contact 1
đã ghi nhận trong BUG_REPORT. F39-UI-01 đạt cả trong full suite hai môi trường.

Vòng PROD đầu: Login gặp GET /users/me trả 500; Cart gặp POST /carts trả 500
và catalogue không đủ hàng cho setup. ID catalogue quan sát đổi từ tiền tố
`01M99JMT` sang `01M99P33`, có dấu hiệu dữ liệu public được khởi tạo lại.
Sau khi API products trả 200 và có đủ sản phẩm, chạy lại toàn suite bằng cùng
source/assertion đạt 55/55. Giữ riêng báo cáo vòng đầu để đối chiếu. Không thay
test Login/Cart hoặc bật rerun/skip/xfail trong #39.

Bằng chứng local được ignore:

- `test-results/issue39-prod-20261208.html`, `test-results/issue39-buggy-20261208.html`: báo cáo ca mới; artifact nằm trong thư mục cùng tên bỏ .html.
- Mỗi môi trường có một trace.zip và một test-finished-1.png. Trace ghi home Toolshop, tab GitHub, rồi login Toolshop trên Page gốc; quét mẫu JWT/mật khẩu sinh mới không thấy khớp.
- `test-results/issue39-full-prod-20261208.html`: vòng PROD đầu có sự cố.
- `test-results/issue39-full-prod-recheck-20261208.html`: full PROD 55 passed.
- `test-results/issue39-full-buggy-20261208.html`: full BUGGY; trace/ảnh lỗi nằm trong thư mục cùng tên bỏ .html.

Chọn môi trường theo hướng dẫn BASE_URL/API_URL/ROUTE_PREFIX phía trên, rồi chạy:

```powershell
# Ca mới: lưu cả trace và screenshot khi pass để review quan hệ hai Page.
.\.venv\Scripts\python.exe -m pytest tests/ui/test_navigation.py --browser chromium -q --tracing on --screenshot on --html=report-footer.html --self-contained-html --output=test-results/footer-review

# Full suite: giữ trace và screenshot khi lỗi; dùng output riêng từng môi trường.
.\.venv\Scripts\python.exe -m pytest --browser chromium -q -n 2 --tracing retain-on-failure --screenshot only-on-failure --html=report-footer-full.html --self-contained-html --output=test-results/footer-full

# Xem trace ca mới đã ghi trong lần kiểm chứng.
$footerTrace = Get-ChildItem test-results/issue39-prod-20261208 -Recurse -Filter trace.zip | Select-Object -First 1 -ExpandProperty FullName
.\.venv\Scripts\python.exe -m playwright show-trace $footerTrace
```

Các lần chạy dùng venv Python 3.12 và Chromium tạm đã chuẩn bị; khi cài mới dùng
hướng dẫn Windows trong README. Chưa có bằng chứng CI ba browser; phần này thuộc #43.
Codex hỗ trợ Phan khảo sát DOM, triển khai component/test, chạy kiểm chứng và viết
tài liệu #39. Vũ review chéo trước khi merge; chỉ đóng issue khi đủ nghiệm thu.

### Ảnh minh chứng review #39

Ảnh bổ sung ngày 08/12/2026 được chụp trực tiếp khi chạy lại đúng luồng F39-UI-01
bằng BasePage, Footer và LoginPage. Cả PROD và BUGGY đều đạt kiểm tra URL,
Page mới/opener, trang gốc giữ home URL, popup đóng và trang gốc điền được email.
Đây là lần chụp bổ sung theo các điểm kiểm tra, dùng viewport 1440 × 1000;
các báo cáo pytest và trace gốc vẫn giữ riêng tại test-results như mô tả trên.

| Bước | PROD | BUGGY |
|---|---|---|
| 1. Footer trước khi click GitHub | [Xem ảnh](docs/screenshots/issue39/prod-01-footer.png) | [Xem ảnh](docs/screenshots/issue39/buggy-01-footer.png) |
| 2. Nội dung repo GitHub trong popup | [Xem ảnh](docs/screenshots/issue39/prod-02-github-popup.png) | [Xem ảnh](docs/screenshots/issue39/buggy-02-github-popup.png) |
| 3. Trang Toolshop sau khi đóng popup, mở login và nhập email | [Xem ảnh](docs/screenshots/issue39/prod-03-original-page.png) | [Xem ảnh](docs/screenshots/issue39/buggy-03-original-page.png) |

Ảnh thể hiện nội dung từng Page; quan hệ popup/Page gốc được xác minh bởi assertion
và trace. Sáu ảnh đã được xem kiểm tra; email là dữ liệu giả, form chưa submit.
Kết quả lần chụp bổ sung ghi ở test-results/issue39-review-evidence-20261208.json
(local, ignored). Ảnh chọn lọc được commit và nhúng trong PR để Vũ xem trực tiếp.
Quy ước tự commit/push/mở PR kèm ảnh cho các task tiếp theo được lưu trong AGENTS.md.
