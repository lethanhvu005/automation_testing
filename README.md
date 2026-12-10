# Toolshop Automation Testing

[![Toolshop regression](https://github.com/lethanhvu005/automation_testing/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/lethanhvu005/automation_testing/actions/workflows/ci.yml?query=branch%3Amain)

Bộ kiểm thử cuối kỳ cho nhóm **Phan và Vũ**, Python 3.12 + Playwright + pytest.
Phạm vi source `2d9e4ec`: **92 node = 33 UI + 9 API + 4 BDD + 46 nền tảng**.
Đã kiểm chứng full suite Docker trên ba browser PROD; cùng source/assertion chạy BUGGY.
Các bảng dưới đây là phạm vi nghiệm thu #46/#47; nhật ký cũ giữ riêng ở cuối trang.

## Phân công và review ngang nhau

| Thành viên | Phạm vi được phân công | Phối hợp |
|---|---|---|
| **Phan** — #37–#47 (11 issue) | BasePage; HomePage/ProductPage/Footer; data-test/marker; Git workflow; PROD matrix/Docker/artifact; 7 nhóm UI catalogue, 3 API, 1 mock empty, 1 BDD tìm→giỏ; tài liệu catalogue/giá | Tái sử dụng fixture/API/auth và CartPage của Vũ; review PR của Vũ |
| **Vũ** — #48–#58 (11 issue) | Login/Cart/Contact/Account; API/auth/storage fixtures; config/dependencies; BUGGY CI/parallel/retry; 7 nhóm UI khách hàng, 3 API nghiệp vụ, 1 route block, 1 BDD quantity; tài liệu xác thực/giỏ | Tái sử dụng ProductPage/Footer và runner/artifact chung; review PR của Phan |

Hai người có trách nhiệm và quyền quyết định ngang nhau. Người còn lại review và Approve
trước khi merge. Quyền quản trị repo của Vũ phục vụ cấu hình GitHub. Các test/fixture bổ trợ
được thống kê riêng, không dùng số node để thay số yêu cầu nghiệp vụ hoặc chia thêm điểm công.

## Thiết kế và cách ly dữ liệu

```mermaid
flowchart LR
  E[BASE_URL / API_URL / ROUTE_PREFIX] --> F[Fixtures và settings]
  J[JSON và Examples] --> T[UI / API / BDD tests]
  F --> T
  T --> P[BasePage và Page Objects]
  P --> U[Toolshop UI]
  T --> A[APIRequestContext]
  U --> R[Toolshop API]
  A --> R
  T --> O[HTML / JUnit / ảnh / trace]
```

| Thành phần | Phụ trách | Trách nhiệm / đầu ra |
|---|---|---|
| [BasePage](pages/base_page.py) | Phan | Dựng URL từ config, mở đường dẫn và reload dùng chung |
| [HomePage](pages/home_page.py) | Phan | Catalogue/search/sort/category/brand/slider; đọc ProductSummary và mở đúng product |
| [ProductPage](pages/product_page.py) | Phan | Đọc detail/quantity, nhập/tăng/giảm, thêm giỏ và cung cấp toast/badge |
| [Footer](pages/components/footer.py) | Phan | Locator trong component; click GitHub với expect_popup và trả Page mới |
| [LoginPage](pages/login_page.py) | Vũ | Điền/login, trạng thái account/menu và lỗi từng trường |
| [CartPage](pages/cart_page.py) | Vũ | Đọc dòng/giá/tổng; đổi quantity, xóa, quan sát empty cart |
| [ContactPage](pages/contact_page.py) | Vũ | Điền form, file attachment, submit và đọc validation/kết quả |
| [AccountPage](pages/account_page.py) | Vũ | Mở/đọc/sửa/lưu/reload profile; trả response để test kiểm chứng |
| [API/auth fixtures](conftest.py) | Vũ; Phan bổ sung data-test | Session/function users, Bearer, state và context riêng; test ID autouse |
| [Runner/artifact](tools/run_regression.py) | Hai người tích hợp theo #43/#45/#55/#56 | Giới hạn worker/retry, giữ exit code, report/trace và kiểm tra bundle |

- `pages/`: BasePage, HomePage, ProductPage, LoginPage, CartPage, ContactPage, AccountPage,
  Footer. Locator/action trong POM; assertion trong test/step.
- Session autouse đặt `data-test` bằng Playwright selectors; `pytest.ini` chỉ khai báo markers/discovery.
- Session user/token và storage state theo worker/browser dùng để đọc; context/page mới mỗi test.
  Test ghi dữ liệu dùng user mới qua API và context function-scoped; hai BDD Outline đều cách ly theo Example.
- PROD khôi phục localStorage, BUGGY sessionStorage; state ràng buộc đúng môi trường và xóa khi teardown.
- ID, tên brand, giá, số lượng catalogue lấy động. Decimal dùng cho tiền; không cố định ID/tổng số sản phẩm.
  BUGGY hash route và schema đăng ký cũ xử lý tại config/fixture; giữ nguyên assertion nghiệp vụ.

## Cài đặt và chạy

Windows PowerShell, Python 3.12:

```powershell
git clone https://github.com/lethanhvu005/automation_testing.git
cd automation_testing
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m playwright install chromium firefox webkit
$env:PYTHONUTF8='1'
$env:BASE_URL='https://practicesoftwaretesting.com'
$env:API_URL='https://api.practicesoftwaretesting.com'
$env:ROUTE_PREFIX=''
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest -m smoke --browser chromium -q
.\.venv\Scripts\python.exe tools/run_regression.py --environment prod --workers 2 --browser chromium --output test-results/prod-new
```

Đổi đầy đủ ba biến để chạy cùng suite trên BUGGY public:

```powershell
$env:BASE_URL='https://with-bugs.practicesoftwaretesting.com'
$env:API_URL='https://api-with-bugs.practicesoftwaretesting.com'
$env:ROUTE_PREFIX='/#'
.\.venv\Scripts\python.exe tools/run_regression.py --environment buggy --workers 2 --browser chromium --output test-results/buggy-new
```

Lệnh pytest trực tiếp mặc định dùng `test-results/playwright-default/`, chỉ dọn thư mục con này;
report regression ở các output riêng được giữ. Muốn giữ nhiều lượt pytest trực tiếp, truyền
`--output=test-results/<ten-luot-moi>`. Ảnh lỗi dùng `--full-page-screenshot` để thấy cả giá/card
và vùng điều khiển; CI vẫn chỉ giữ ảnh khi fail. Runner luôn truyền output riêng từng attempt.

Output phải là thư mục mới dưới `test-results/`. Chọn browser bằng `--browser firefox` hoặc
`--browser webkit`; không chạy đồng thời hai môi trường vào cùng output.
Swagger: [UI](https://api.practicesoftwaretesting.com/api/documentation) và
[OpenAPI JSON](https://api.practicesoftwaretesting.com/docs?api-docs.json);
đối chiếu GET /products, POST /users/register và GET /users/me.

| Lựa chọn | Lệnh sau khi đặt env | Số node tại source trên |
|---|---|---:|
| Smoke | `python -m pytest -m smoke --browser chromium -q` | 7 |
| Regression | `python -m pytest -m regression --browser chromium -q` | 92 |
| UI marker (có BDD) | `python -m pytest -m ui --browser chromium -q` | 37 |
| UI theo thư mục | `python -m pytest tests/ui --browser chromium -q` | 33 |
| API | `python -m pytest -m api -q` | 9 |
| Route | `python -m pytest -m route --browser chromium -q` | 2 |
| BDD | `python -m pytest -m bdd --browser chromium -q` | 4 |
| Nền tảng | `python -m pytest -m "not (ui or api)" --browser chromium -q` | 46 |

Các lệnh rút gọn trong bảng dùng Python của venv. BDD mang marker UI nên không cộng
37 UI marker với 4 BDD để tính tổng. `pytest -n 2` chạy song song; runner giới hạn 1–2 worker.

## Test case toàn nhóm

Mỗi dòng mô tả một test function/Outline; cột input ghi số node sau parametrize/Examples.
Các bài kiểm tra kỹ thuật được tách ở bảng sau, không cộng thành tính năng nghiệp vụ.

### UI — 26 test function, 33 node

| ID | Chức năng và test | Các bước thực hiện | Input / số node | Kết quả mong đợi |
|---|---|---|---|---|
| UI-01 | Danh sách → chi tiết — [test_product.py::test_product_opened_from_catalog_shows_matching_details](tests/ui/test_product.py) | Mở home → chọn card → đọc detail | Sản phẩm lấy động; 1 | ID/tên/giá khớp card; mô tả có nội dung; quantity ban đầu 1 |
| UI-02 | Mở bằng ID — [test_product.py::test_product_open_by_dynamic_id_loads_correct_details](tests/ui/test_product.py) | Đọc ID hiện tại → mở đường dẫn detail | ID động; 1 | Đúng ID/tên/giá, không cố định ID |
| UI-03 | Chỉnh quantity — [test_product.py::test_product_quantity_buttons_update_selected_quantity](tests/ui/test_product.py) | Nhập 2 → tăng → giảm | 2 → 3 → 2; 1 | Input và giá trị đọc lại đúng từng bước |
| UI-04 | Search JSON — [test_search.py::test_search_keywords_return_expected_results](tests/ui/test_search.py) | Nhập keyword → Search → đọc card/empty state | search_cases.json; 3 | Tên chứa pliers/hammer; keyword lạ: 0 card + thông báo |
| UI-05 | Mở lại catalogue — [test_search.py::test_home_reopened_after_search_restores_initial_catalogue](tests/ui/test_search.py) | Lưu catalogue → tìm keyword lạ → mở lại home | Catalogue động; 1 | Ô search trống, card phục hồi đúng snapshot ban đầu |
| UI-06 | Sort giá — [test_sort.py::test_sort_price_low_to_high_returns_ascending_prices](tests/ui/test_sort.py) | Chọn label Price (Low - High) → đọc dãy giá | Label UI; 1 | Danh sách không rỗng và giá tăng dần |
| UI-07 | Category — [test_filter.py::test_filter_category_returns_matching_products](tests/ui/test_filter.py) | Chọn Hammer → đọc kết quả → bỏ chọn | Hammer; 1 | Checkbox đúng, sản phẩm đúng category, bỏ chọn phục hồi |
| UI-08 | Brand — [test_filter.py::test_filter_dynamic_brand_returns_matching_products](tests/ui/test_filter.py) | Lấy brand từ dữ liệu → chọn/bỏ chọn | Brand động; 1 | Checkbox đúng, không rỗng và đúng brand |
| UI-09 | Slider giá — [test_filter.py::test_price_slider_selected_range_limits_product_prices](tests/ui/test_filter.py) | Di chuyển hai tay nắm bằng phím → đọc giá | Min 10/max 20; 1 | ARIA đúng và mọi giá trong [10,20] |
| UI-10 | Thêm giỏ và toast — [test_product_cart.py::test_product_add_to_cart_shows_confirmation_and_quantity](tests/ui/test_product_cart.py) | User riêng → login → chọn product → Add 2 → cart | User API; product động; 1 | Toast thành công, badge 2, quantity/đơn giá/thành tiền/tổng đúng |
| UI-11 | Đọc giỏ — [test_cart_page.py::test_cart_reads_items_and_total](tests/ui/test_cart_page.py) | User riêng → thêm 2 sản phẩm → đọc cart | 2 product động; 1 | Đúng hai dòng, quantity 1, subtotal và total đúng |
| UI-12 | Đổi số lượng giỏ — [test_cart_page.py::test_cart_updates_only_selected_quantity](tests/ui/test_cart_page.py) | Tạo giỏ 2 dòng → đổi một dòng lên 3 | Quantity 3; 1 | Chỉ dòng chọn đổi; giá/tổng được tính đúng |
| UI-13 | Xóa giỏ — [test_cart_page.py::test_cart_removes_selected_item_then_last_item](tests/ui/test_cart_page.py) | Tạo giỏ → xóa dòng chọn → xóa dòng cuối | 2 product động; 1 | Dòng còn lại và tổng đúng; cuối cùng empty cart |
| UI-14 | Cách ly giỏ — [test_cart_page.py::test_cart_is_isolated_from_another_context](tests/ui/test_cart_page.py) | Hai API user/context riêng → tạo hai giỏ | 2 user; 1 | Một giỏ 2 dòng, giỏ kia 1 dòng; dữ liệu không lẫn |
| UI-15 | Login hợp lệ — [test_login_page.py::test_login_valid_account_displays_authenticated_identity](tests/ui/test_login_page.py) | Tạo user → điền login → đọc menu/account | User API mới; 1 | My account và đúng tên QA Vu |
| UI-16 | Login sai/thiếu JSON — [test_login_page.py::test_login_invalid_or_empty_is_rejected](tests/ui/test_login_page.py) | Chạy từng case JSON → submit → thử /account | login_cases.json; 4 | Đúng lỗi theo field; không truy cập account; không dùng account mẫu |
| UI-17 | Contact file rỗng — [test_contact_page.py::test_contact_submits_zero_byte_attachment](tests/ui/test_contact_page.py) | Điền form → chọn subject → attach empty.txt → Send | Email riêng; file 0 byte; 1 | FileList đúng name/size; phản hồi gửi thành công |
| UI-18 | Contact required — [test_contact_page.py::test_contact_requires_subject_and_message](tests/ui/test_contact_page.py) | Điền tên/email, bỏ subject/message → Send | Trường bắt buộc trống; 1 | Subject is required và Message is required; không success |
| UI-19 | Lưu hồ sơ — [test_account.py::test_account_profile_update_persists_after_reload](tests/ui/test_account.py) | User riêng → đổi tên/phone → Save → reload → GET me | Tên ngẫu nhiên/phone test; 1 | HTTP 200; UI/API lưu đúng; user session khác không đổi |
| UI-20 | Tab GitHub — [test_navigation.py::test_footer_github_opens_new_tab_and_original_remains_usable](tests/ui/test_navigation.py) | Click Footer → expect_popup → đóng popup → thao tác trang gốc | Link GitHub chuẩn; 1 | Đúng URL/opener; trang gốc còn dùng được |
| UI-21 | Điều hướng cấu hình — [test_navigation_smoke.py::test_navigation_configured_path_opens_toolshop](tests/ui/test_navigation_smoke.py) | BasePage mở từng path → kiểm URL/title | / và /auth/login; 2 | URL theo BASE_URL/ROUTE_PREFIX và title Toolshop |
| UI-22 | Chặn ảnh — [test_network_block.py::test_catalogue_search_and_details_work_with_images_blocked](tests/ui/test_network_block.py) | page.route abort image → home → search → detail | Ảnh bị chặn thật; 1 | Có requestfailed; tìm/mở sản phẩm và giá vẫn đúng |
| UI-23 | Mock rỗng — [test_network_mock.py::test_catalogue_mocked_empty_response_shows_empty_state_and_recovers](tests/ui/test_network_mock.py) | Fulfill đúng API catalogue data=[] → đọc UI → bỏ route → reload | 200 JSON rỗng; 1 | 0 card + empty message; dữ liệu thật phục hồi sau unroute |
| UI-24 | Context mới mỗi test — [test_auth_state.py::test_auth_fresh_test_context_starts_without_previous_changes](tests/ui/test_auth_state.py) | Khôi phục auth → kiểm probe rỗng → ghi probe | run 1/2; 2 | Mỗi test mở account, không nhận probe của test trước |
| UI-25 | Hai context dùng auth — [test_auth_state.py::test_auth_new_context_restores_session_without_shared_storage](tests/ui/test_auth_state.py) | Tạo 2 context từ state → xóa/đóng một → reload context kia | Session state đúng môi trường; 1 | Context còn lại vẫn đăng nhập |
| UI-26 | Context ẩn danh — [test_auth_state.py::test_auth_anonymous_page_remains_unauthenticated](tests/ui/test_auth_state.py) | Có auth fixture → mở account bằng page ẩn danh | Auth + anonymous; 1 | Page ẩn danh hiển thị form login, không hiện account |

### API — 8 test function, 9 node

| ID | Chức năng và test | Các bước thực hiện | Input / số node | Kết quả mong đợi |
|---|---|---|---|---|
| API-01 | Token session — [test_auth_fixtures.py::test_auth_session_token_returns_own_profile](tests/api/test_auth_fixtures.py) | GET /users/me bằng Bearer fixture | User API session riêng; 1 | 200; ID/email đúng tài khoản |
| API-02 | Thiếu token — [test_auth_fixtures.py::test_auth_missing_token_is_unauthorized](tests/api/test_auth_fixtures.py) | GET /users/me không header auth | Anonymous; 1 | 401; body là JSON object |
| API-03 | Cách ly fixture user — [test_auth_fixtures.py::test_auth_mutable_user_has_separate_identity](tests/api/test_auth_fixtures.py) | Tạo mutable user → GET me → so với reader | case 1/2; 2 | User/email riêng, đúng danh tính, khác reader |
| API-04 | Chi tiết API — [test_customer.py::test_customer_product_detail_matches_dynamic_catalogue](tests/api/test_customer.py) | GET /products → GET /products/{id} | ID động; 1 | 200; ID/tên/giá khớp catalogue và có mô tả |
| API-05 | Đăng ký hợp lệ — [test_customer.py::test_customer_registration_creates_usable_private_account](tests/api/test_customer.py) | POST register → POST login → GET me | Email duy nhất; mật khẩu mạnh ngẫu nhiên; 1 | 201 khi đăng ký; token dùng được, profile đúng user |
| API-06 | Schema catalogue — [test_products_api.py::test_products_catalogue_returns_valid_paginated_json_schema](tests/api/test_products_api.py) | GET /products → kiểm metadata và từng product | Catalogue động; 1 | 200; cấu trúc/kiểu dữ liệu/ID unique/giá hợp lệ |
| API-07 | Đăng ký thiếu dữ liệu — [test_users_api.py::test_users_registration_missing_fields_returns_422_validation](tests/api/test_users_api.py) | POST /users/register với {} | Payload rỗng; 1 | 422; required errors cho tên/email/password, không ID/token |
| API-08 | Bearer hai danh tính — [test_users_api.py::test_users_bearer_tokens_return_only_their_own_private_identity](tests/api/test_users_api.py) | Tạo hai user → GET me bằng từng token | 2 user/token riêng; 1 | 200; mỗi token đúng ID/email của mình |

### BDD — 2 Scenario Outline, 4 node

| ID | Luồng | Các bước thực hiện | Input / số node | Kết quả mong đợi |
|---|---|---|---|---|
| BDD-01 | Giỏ đổi quantity — [cart_quantity.feature → test_cart_quantity.py](tests/bdd/features/cart_quantity.feature) | User riêng → product → cart → đổi quantity | Examples 2/3; 2 | Một dòng; quantity/unit price/subtotal/total đúng |
| BDD-02 | Tìm → giỏ — [catalogue_checkout.feature → test_catalogue_checkout.py](tests/bdd/features/catalogue_checkout.feature) | User riêng → search → detail → Add → cart | pliers/1, hammer/2; 2 | Đúng product tìm thấy, quantity, unit price, subtotal và total |

### Nền tảng — 46 node

| Tệp trong tests/ | Số node | Mục tiêu |
|---|---:|---|
| test_base_page.py | 9 | Dựng URL theo cấu hình; từ chối URL ngoài/prefix sai |
| test_api_support.py | 3 | Xử lý lỗi JSON/status/token an toàn và dispose response |
| test_browser_auth.py | 9 | State đúng môi trường, cleanup, origin và storage isolation |
| test_cart_money.py | 9 | Parse tiền chính xác, từ chối chuỗi không hợp lệ |
| test_cart_page_stability.py | 1 | DOM thay node total/empty state bất đồng bộ |
| test_footer_contract.py | 2 | Scope locator Footer public/Docker |
| test_playwright_config.py | 1 | data-test thay cho test ID mặc định |
| test_ci_policy.py | 5 | Retry transport có giới hạn, không rerun assertion hoặc restart worker |
| test_config.py | 3 | Env ưu tiên dotenv, URL bắt buộc và prefix hợp lệ |
| test_report_security.py | 4 | Che credential/token/header/cookie trong report và trace |

Bảng phân công nghiệp vụ chi tiết: [Phan #46](docs/ISSUE_46.md),
[Vũ #51/#57](docs/ISSUES_51_57.md), [Cart/Contact #49/#50](docs/ISSUES_49_50.md).

## CI, Docker và chính sách chạy

`.github/workflows/ci.yml` kích hoạt trên push main, pull_request và workflow_dispatch.
Ubuntu matrix Chromium/Firefox/WebKit, `fail-fast: false`; mỗi job tự dựng/seed stack PROD
riêng bằng Docker, chạy full suite với 2 worker rồi dọn đúng stack/volume của job.
Job BUGGY Chromium chạy full suite cùng source, `ROUTE_PREFIX=/#`, `continue-on-error: true`.

PROD local Docker dùng Bash/Linux/WSL2 với Docker Compose v2:

```bash
export SPRINT=sprint5
export TOOLSHOP_PROJECT=toolshop-prod-local
export BASE_URL=http://localhost:4200
export API_URL=http://localhost:8091
export ROUTE_PREFIX=
bash toolshop/start.sh
python tools/run_regression.py --environment prod --workers 2 --browser chromium --output test-results/docker-prod-new
bash toolshop/start.sh logs
bash toolshop/start.sh stop
```

Dùng Python của môi trường đã cài requirements. Stop xóa stack/volume test của project đã chọn.
BUGGY local: [lệnh start/logs/stop](docs/ISSUES_55_56.md#lệnh-chạy-và-đọc-kết-quả).
Không chạy hai stack trên cùng host vì trùng cổng. Máy Windows đang kiểm chứng chưa có Docker/WSL;
bằng chứng container trong báo cáo đến từ Ubuntu Actions, không ghi là local Docker pass.

`pytest-rerunfailures` được pin và cài trong CI; runner tắt rerun trong cùng tiến trình
(`--reruns=0 --force-reruns=0`) để giữ lỗi assertion/BUGGY. PROD chỉ thử lại một lần
các lỗi transport đủ điều kiện ở pha call, giữ attempt riêng; phục hồi vẫn exit 7 (flaky).
BUGGY không retry; worker không tự restart. [Chi tiết policy](docs/ISSUES_55_56.md).

## Kết quả đối chứng và artifact

[CI source 2d9e4ec, run 48476468203](https://github.com/lethanhvu005/automation_testing/actions/runs/48476468203):

| Môi trường | Browser | Kết quả | Thời gian JUnit |
|---|---|---|---:|
| PROD Docker | Chromium | **92 passed** | 48,797 s |
| PROD Docker | Firefox | **92 passed** | 85,662 s |
| PROD Docker | WebKit | **92 passed** | 76,218 s |
| BUGGY Docker | Chromium | **73 passed, 19 failed** | 89,894 s |

Mỗi suite một attempt, không retry/error/skip. Cả bốn artifact đã tải và kiểm tra bằng
`tools/verify_artifacts.py`; BUGGY có 31 trace ZIP và 19 PNG nhúng. Workflow xanh do
BUGGY non-blocking không có nghĩa suite BUGGY pass.

![CI ba browser và BUGGY](docs/screenshots/issue46/01-ci-full-suite.png)

[HTML PROD](docs/screenshots/issue46/02-prod-docker-report.png),
[HTML BUGGY](docs/screenshots/issue46/03-buggy-docker-report.png),
[Trace Viewer localhost: Source](docs/screenshots/issue47/06-trace-viewer-mock-source.png),
[Trace Viewer localhost: Network](docs/screenshots/issue47/07-trace-viewer-mock-network.png).
Ảnh Trace Viewer mở trace mock của source 2d9e4ec trên localhost; ảnh thao tác #46 nằm trong
[bảng bằng chứng #46](docs/ISSUE_46.md#ci-docker-full-suite-và-ảnh-nghiệm-thu).

Artifact `report-prod-<browser>-<run>-<attempt>` và `report-buggy-<run>-<attempt>`
được upload `if: always()`, retention 5 ngày. Mở nguyên cây sau giải nén:
PROD `regression/attempt-1/report.html`; BUGGY `ci-buggy/attempt-1/report.html`.
Index ghi report, JUnit, suite exit code, danh sách trace và số PNG nhúng.

```powershell
.\.venv\Scripts\python.exe -m http.server 8876 --bind 127.0.0.1 --directory '<artifact>/ci-buggy/attempt-1'
```

Giữ server mở, truy cập `http://127.0.0.1:8876/report.html`. Trong PowerShell thứ hai:

```powershell
.\.venv\Scripts\python.exe -m playwright show-trace '<artifact>/ci-buggy/attempt-1/artifacts/<test>/trace-1.zip'
```

Cột Trace trong HTML tải ZIP tương đối; giữ cả `trace.zip` và `trace-*.zip` khi có nhiều context.
PROD pass thường không có trace/ảnh lỗi vì retain-on-failure/only-on-failure.
Index/bundle validator xác nhận cấu trúc và liên kết, không thay thế xem Trace Viewer hoặc review ảnh.

## Lỗi BUGGY và đối chiếu đề

[BUG_REPORT](docs/BUG_REPORT.md) ghi 11 nhóm hành vi đã xác minh; 19 node fail không phải 19 bug.
Mock empty bổ sung bằng chứng CAT-BUG-01; BDD tìm→giỏ bổ sung CART-BUG-01.
Không tính khác biệt môi trường, lỗi setup hoặc test hỏng thành bug. Báo cáo có bước tái hiện,
expected/actual, node phát hiện, ảnh/trace và giới hạn các assertion chưa được chạy sau điểm fail.

| Mục đề | Bằng chứng |
|---|---|
| 3.1 POM | 7 lớp trang/component + BasePage; session autouse data-test; assertion trong tests |
| 3.2 UI và 6 nhóm | 33 UI node; catalogue/filter/detail/cart/login/contact/account; slider, file 0 byte, tab mới |
| 3.3 Data-driven | Login JSON 4 case, Search JSON 3 case; thêm parametrize kỹ thuật |
| 3.4 Fixtures/marker | Session và function; state reuse/context mới; 6 marker ở bảng lệnh |
| 3.5 API | 9 node APIRequestContext; GET/POST; 401/422; schema JSON; Bearer |
| 3.6 Route | 1 chặn ảnh + 1 fulfill catalogue rỗng, đều có kiểm chứng UI |
| 3.7 BDD | 2 Outline, mỗi Outline 2 Examples, gọi lại POM |
| 3.8 Git | Repo public, main protected, 3 required PROD checks, PR/review/commit cả hai người; [bằng chứng #42](https://github.com/lethanhvu005/automation_testing/issues/42) |
| 3.9 CI Docker | 3 trigger, Ubuntu, 3 browser, fail-fast false, full suite trên stack private |
| 3.10 Report | HTML self-contained, trace/ảnh lỗi, upload always, artifact riêng/browser, retention 5 ngày |
| 3.11 Parallel/retry | xdist tối đa 2 worker, pytest-rerunfailures được cài; policy retry/exit code ghi rõ ở trên |
| 3.12–3.13 BUGGY | Full suite cùng assertion; PROD xanh, BUGGY non-blocking; 11 nhóm có bằng chứng, vượt mức 5 nhóm |

## Git workflow, AI và trách nhiệm bàn giao

[Quy trình Git/review](docs/PR_WORKFLOW.md) ghi bằng chứng hiện hành và nguồn xác nhận.
API công bố main protected và ba required checks. Phan xác nhận ngày 10/12/2026 rằng
Vũ đã bật Require a pull request before merging và Require approvals=1.
Tài khoản Phan chỉ có quyền Write; không khẳng định đọc được các thiết lập admin khác.

Codex hỗ trợ Phan phân tích đề, khảo sát API/POM, triển khai phần được phân công,
đối chiếu test/artifact, chụp ảnh thật và viết tài liệu. Theo các PR của Vũ,
Antigravity/Codex hỗ trợ rà soát fixture/auth/Cart/Contact/Account, CI BUGGY và báo cáo.
Phan và Vũ review chéo, chịu trách nhiệm giải thích phần code mình đứng tên.
Không dùng AI để dựng kết quả kiểm thử; ảnh chọn lọc đã mở kiểm tra trước khi chia sẻ.
Không commit .env, auth state, report, trace, venv hoặc test-results.

Tham khảo: [repo mẫu được cung cấp](https://github.com/jameboykks/toolshop-practice),
[Playwright Python](https://playwright.dev/python/docs/intro),
[pytest-bdd](https://pytest-bdd.readthedocs.io/en/stable/).

---

## Lịch sử bàn giao trước #47

Các phần dưới đây giữ nguyên mốc source/ngày và số liệu của từng đợt; hướng dẫn/bảng testcase
nghiệm thu hiện hành ở phía trên. Các ghi chú “chờ review/chưa merge” bên dưới phản ánh thời điểm
bàn giao cũ; trạng thái mới nhất xem issue/PR trên GitHub.

[![Toolshop regression](https://github.com/lethanhvu005/automation_testing/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/lethanhvu005/automation_testing/actions/workflows/ci.yml?query=branch%3Amain)

## Phạm vi catalogue/API/mock/BDD — #46

[Bảng 7 UI + 3 API + 1 Mock + 1 BDD và lệnh kiểm chứng](docs/ISSUE_46.md).
Sáu node bổ sung nâng collection từ 86 lên 92. Run 48476468203: PROD 92 passed trên ba browser,
BUGGY 73 passed/19 failed; ảnh quá trình và kết quả nằm trong tài liệu bàn giao. Chờ Vũ review.

## CI ba trình duyệt — #43 (đã merge PR #73)

[Run `48467474139`](https://github.com/lethanhvu005/automation_testing/actions/runs/48467474139),
source `3e104949608a6ad04ea5fbab26d6ea0537a69241`, ngày 10/12/2026.
Mỗi job chạy toàn bộ suite trên Docker PROD được seed riêng, 2 worker, **1 attempt, không retry**;
JUnit không có failure/error/skip:

| Browser | Kết quả | Thời gian JUnit | Báo cáo thật | UI Docker thật |
|---|---|---:|---|---|
| Chromium | **80 passed** | 53,932 s | [HTML](docs/screenshots/issue43/prod-chromium-report.png) | [Catalogue](docs/screenshots/issue43/prod-chromium-catalogue.png) |
| Firefox | **80 passed** | 68,659 s | [HTML](docs/screenshots/issue43/prod-firefox-report.png) | [Catalogue](docs/screenshots/issue43/prod-firefox-catalogue.png) |
| WebKit | **80 passed** | 55,299 s | [HTML](docs/screenshots/issue43/prod-webkit-report.png) | [Catalogue](docs/screenshots/issue43/prod-webkit-catalogue.png) |

[Ảnh tổng quan CI](docs/screenshots/issue43/01-ci-matrix.png) ghi nhận ba job PROD thành công.
BUGGY Chromium cùng source: **64 passed, 16 failed**, 0 error/skip, 93,616 s, exit `1`,
một attempt và không retry; [ảnh HTML](docs/screenshots/issue43/buggy-chromium-report.png).
Các ca đỏ khớp baseline và [báo cáo lỗi](docs/BUG_REPORT.md); job BUGGY được đánh dấu
non-blocking, không đổi assertion/skip/xfail để làm xanh.

Lệnh regression thực chạy cho từng job PROD:

```bash
python tools/run_regression.py --environment prod --workers 2 --browser "$BROWSER" --output "$CI_OUTPUT/regression"
python toolshop/evidence.py --browser "$BROWSER" --output "$CI_OUTPUT/evidence"
```

Biến URL/prefix và Docker được thiết lập trong `.github/workflows/ci.yml`;
`$BROWSER` lần lượt là `chromium`, `firefox`, `webkit`.
Artifact `report-prod-<browser>-48467474139-1` lưu riêng HTML self-contained, JUnit,
summary, logs và ba ảnh UI mỗi browser; upload/cleanup luôn chạy, retention 5 ngày.
PROD pass không có trace vì dùng `retain-on-failure`; BUGGY có trace/screenshot thực trong artifact.
Các ảnh đã mở kiểm tra trước khi chia sẻ. #43 đã được Vũ Approve và merge qua PR #73.
#45 tiếp tục kiểm chứng tải/mở trace bằng Trace Viewer. Badge đầu trang theo dõi matrix đã tích hợp trên `main`. Codex hỗ trợ triển khai cấu hình và đối chiếu artifact.

## Tải và kiểm chứng artifact — #45

[Run kiểm chứng `48471818521`](https://github.com/lethanhvu005/automation_testing/actions/runs/48471818521),
source `436ba5765f4083c17c8f06bdf86fded7034447f1`, ngày 10/12/2026, sau khi tích hợp PR #74.
Collection hiện tại **86 test**: 32 UI, 6 API, 2 BDD, 46 test nền tảng/policy/contract.
Tất cả job dùng 2 worker, một attempt, không retry/error/skip:

| Môi trường | Browser | Kết quả | Trace ZIP / ảnh lỗi nhúng | HTML đã tải và mở |
|---|---|---|---:|---|
| PROD | Chromium | **86 passed** | 0 / 0 | [Ảnh report](docs/screenshots/issue45/prod-chromium-report.png) |
| PROD | Firefox | **86 passed** | 0 / 0 | [Ảnh report](docs/screenshots/issue45/prod-firefox-report.png) |
| PROD | WebKit | **86 passed** | 0 / 0 | [Ảnh report](docs/screenshots/issue45/prod-webkit-report.png) |
| BUGGY | Chromium | **70 passed, 16 failed** | 25 / 16 | [Ảnh report](docs/screenshots/issue45/buggy-chromium-report.png) |

Bước validate và upload thành công ở cả bốn job, kể cả BUGGY pytest exit `1`:
[ảnh CI](docs/screenshots/issue45/01-ci-artifacts.png).
Đã tải đủ bốn artifact, mở từng HTML qua HTTP loopback và đối chiếu index.
Từ cột **Trace** của ca Product quantity, đã tải ZIP và đối chiếu byte với file trong bundle;
mở ZIP đó bằng Trace Viewer chạy trên localhost, chặn kết nối ra ngoài.
[Source và DOM snapshot](docs/screenshots/issue45/07-trace-viewer-source.png) hiển thị
assert mong đợi `3` trong khi UI còn `2`;
[Network/Fetch](docs/screenshots/issue45/08-trace-viewer-network.png) đọc được các request đã ghi.
[PNG lỗi gốc](docs/screenshots/issue45/06-failure-screenshot.png) khớp byte với ảnh nhúng trong HTML.
Ảnh đã mở kiểm tra trước khi chia sẻ; không chỉnh sửa ảnh hoặc dựng kết quả.

Probe trên bản sao bundle thật: sai browser, ZIP hỏng, thiếu trace và CSS ngoài đều trả exit `1`;
bundle khôi phục trả exit `0`, vẫn ghi nhận suite BUGGY exit `1`.
#45 chờ Vũ review trước khi merge; Codex hỗ trợ triển khai và đối chiếu bằng chứng.

CI dùng chung runner để sinh `--self-contained-html`, `--tracing=retain-on-failure`
và `--screenshot=only-on-failure` trên cả ba browser PROD. Bước kiểm tra bundle và
upload đều dùng `if: always()`, gồm cả BUGGY khi pytest trả exit 1.
Mỗi artifact giữ 5 ngày, tên chứa môi trường/browser và run/attempt để tránh ghi đè.

`tools/verify_artifacts.py` kiểm tra HTML không phụ thuộc CSS/JS ngoài, ảnh lỗi được nhúng PNG,
liên kết trace là đường dẫn tương đối còn tồn tại, ZIP và JSON event không hỏng, cùng
browser/environment và exit code của từng attempt. Kết quả ghi `artifact-index.json`
vào output ignored. Exit 0 của công cụ chỉ xác nhận **bundle hợp lệ**; kết quả suite
vẫn lấy từ runner/JUnit, BUGGY fail vẫn là fail.

Trên **Actions → Toolshop regression → run → Artifacts**, tải artifact cần xem rồi giải nén
**nguyên cây thư mục** vào một thư mục mới:

| Artifact | Report cần mở | Index và trace |
|---|---|---|
| `report-prod-<browser>-<run>-<attempt>` | `regression/attempt-1/report.html` | `regression/artifact-index.json`, `regression/attempt-*/artifacts/**/trace*.zip` |
| `report-buggy-<run>-<attempt>` | `ci-buggy/attempt-1/report.html` | `ci-buggy/artifact-index.json`, `ci-buggy/attempt-*/artifacts/**/trace*.zip` |

Nếu có retry, giữ và đọc cả `attempt-1` / `attempt-2` cùng `summary.json`.
PROD pass thường không có trace/ảnh lỗi; đây là chính sách retain-on-failure.
Một test có nhiều browser context có thể có nhiều file `trace-1.zip`, `trace-2.zip`;
không chỉ tìm đúng tên `trace.zip`.

Ví dụ sau khi tải BUGGY, chạy trong thư mục repo và thay đường dẫn bằng thư mục đã giải nén:

```powershell
.\.venv\Scripts\python.exe tools/verify_artifacts.py --output '<artifact>/ci-buggy' --environment buggy --browser chromium
.\.venv\Scripts\python.exe -m http.server 8876 --bind 127.0.0.1 --directory '<artifact>/ci-buggy/attempt-1'
```

Giữ cửa sổ HTTP server mở; truy cập `http://127.0.0.1:8876/report.html`, mở ca failed để xem Screenshot.
Cột **Trace** tải ZIP tương đối. Trong cửa sổ PowerShell thứ hai, mở file ZIP:

```powershell
.\.venv\Scripts\python.exe -m playwright show-trace '<artifact>/ci-buggy/attempt-1/artifacts/<test>/trace-1.zip'
```

Trong Trace Viewer, chọn action rồi xem **Before/After**, **Source**, **Call/Log** và **Network**.
Quy trình bàn giao dùng Trace Viewer trên localhost; xem
[hướng dẫn Playwright chính thức](https://playwright.dev/python/docs/trace-viewer).
Chỉ chia sẻ ảnh đã kiểm tra; không commit ZIP/report/auth state.

## Hướng dẫn vận hành hiện hành (#58)

Mốc `main` `f22489d` (ngày 10/12/2026, ~02:11 UTC):
[PROD Docker Chromium (`48454095464`)](https://github.com/lethanhvu005/automation_testing/actions/runs/48454095464)
**80 passed** (45,15 giây theo JUnit);
[BUGGY Docker Chromium (`48454095485`)](https://github.com/lethanhvu005/automation_testing/actions/runs/48454095485)
**64 passed, 16 failed** (86,87 giây theo JUnit, *expected non-blocking regression failure*),
không error/skip, một attempt mỗi môi trường. Trên PR #72 (`3da7464`, `8e13932`),
[BUGGY Docker Chromium (`48460523160`)](https://github.com/lethanhvu005/automation_testing/actions/runs/48460523160)
và [(`48463719829`)](https://github.com/lethanhvu005/automation_testing/actions/runs/48463719829)
tái hiện đồng nhất **64 passed, 16 failed**; workflow `PROD Docker verification`
chỉ kích hoạt theo bộ lọc `paths` khi thay đổi mã nguồn/test/workflow.
Ảnh báo cáo baseline `main` `f22489d`:
[PROD 80 passed](docs/screenshots/issue58/prod-baseline.png),
[BUGGY 64 passed / 16 failed](docs/screenshots/issue58/buggy-baseline.png).
Các mục theo ngày phía dưới là nhật ký lịch sử; cấu hình matrix ba trình duyệt (#43) nằm ngoài phạm vi PR #72.

### Clone, cài và chạy trên Windows

Cần Git và Python 3.12; Docker chỉ cần cho stack local. Dùng PowerShell:

```powershell
git clone https://github.com/lethanhvu005/automation_testing.git
cd automation_testing
$env:PYTHONUTF8='1'
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m playwright install chromium
```

Cài thêm `firefox` / `webkit` (hoặc `playwright install`) nếu cần chạy ngoài Chromium.
Chọn môi trường bằng biến PowerShell (ưu tiên cao hơn `.env`), hoặc tạo `.env` từ mẫu
(`Copy-Item .env.example .env`) rồi điền giá trị phù hợp. Đặt đủ ba biến mỗi lần đổi môi trường:

```powershell
# PROD public
$env:BASE_URL='https://practicesoftwaretesting.com'
$env:API_URL='https://api.practicesoftwaretesting.com'
$env:ROUTE_PREFIX=''

.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest -m smoke --browser chromium -q
.\.venv\Scripts\python.exe tools/run_regression.py --environment prod --workers 2 --browser chromium --output test-results/prod-first
```

Chạy cùng bộ test và cùng assertion trên BUGGY public:

```powershell
# BUGGY public
$env:BASE_URL='https://with-bugs.practicesoftwaretesting.com'
$env:API_URL='https://api-with-bugs.practicesoftwaretesting.com'
$env:ROUTE_PREFIX='/#'

.\.venv\Scripts\python.exe tools/run_regression.py --environment buggy --workers 2 --browser chromium --output test-results/buggy-first
```

Output của `tools/run_regression.py` phải là thư mục mới dưới `test-results/` để không ghi đè
bằng chứng lần trước. Collection mốc `f22489d` có **80 ca** (32 `tests/ui`, 6 `tests/api`,
2 `tests/bdd`, 40 test nền tảng/policy/contract), không phải 80 yêu cầu nghiệp vụ.
BUGGY trả exit code `1` do các lỗi sản phẩm đã xác minh — cần đọc báo cáo, không đổi
assertion hoặc skip/xfail để làm xanh. Dùng tài khoản test sinh tự động, không dùng tài khoản thật.

### Chạy theo nhóm, pytest-xdist và chính sách retry

Sau khi đặt `$env:PYTHONUTF8='1'` và ba biến môi trường:

```powershell
# Smoke tests (7 ca đại diện: cấu hình, API auth, điều hướng)
.\.venv\Scripts\python.exe -m pytest -m smoke --browser chromium -q

# Full suite trực tiếp với pytest-xdist (86 ca sau PR #74, 2 worker)
.\.venv\Scripts\python.exe -m pytest -n 2 --browser chromium -q

# Riêng UI (tests/ui: 32 ca; hoặc -m ui: 34 ca gồm 2 BDD UI)
.\.venv\Scripts\python.exe -m pytest tests/ui --browser chromium -q
.\.venv\Scripts\python.exe -m pytest tests/ui/test_login_page.py tests/ui/test_cart_page.py tests/ui/test_contact_page.py tests/ui/test_account.py --browser chromium -q

# Riêng API (6 ca), Mock chặn ảnh (1 ca) và BDD Cart (2 Examples)
.\.venv\Scripts\python.exe -m pytest -m api -q
.\.venv\Scripts\python.exe -m pytest -m route --browser chromium -q
.\.venv\Scripts\python.exe -m pytest tests/bdd --browser chromium -q

# Test nền tảng không gọi site/API công khai (46 ca sau PR #74; một số ca vẫn dùng Chromium)
.\.venv\Scripts\python.exe -m pytest -m "not (ui or api)" --browser chromium -q
```

Ưu tiên `tools/run_regression.py` khi chạy regression/CI để sinh đủ HTML, JUnit, `summary.json`,
`outcomes.json`, trace/screenshot khi lỗi và áp dụng đúng chính sách:
giới hạn 1–2 worker (mặc định 2, `--dist=load`), không khởi động lại worker (`--max-worker-restart=0`),
tắt rerun trong cùng tiến trình (`--reruns=0 --force-reruns=0`).
PROD chỉ retry **một lần** bằng tiến trình riêng với lỗi transport ở pha `call`
(`net::ERR_CONNECTION_RESET`, `net::ERR_CONNECTION_CLOSED`, `ECONNRESET`, không có `AssertionError`),
lưu `attempt-1/` và `attempt-2/` riêng; nếu hồi phục vẫn trả exit `7` để đánh dấu flaky.
BUGGY tuyệt đối không retry. Assertion, timeout thường, lỗi setup/teardown/collection không tự retry.
[Chi tiết policy và đối chiếu CI](docs/ISSUES_55_56.md).

### API/auth fixtures

| Fixture | Phạm vi và cách dùng |
|---|---|
| api/test_user/auth_headers | Session theo worker; tài khoản mới chỉ dùng đọc |
| api_context/mutable_user/mutable_auth_headers | Function; tài khoản riêng cho thao tác ghi |
| user_factory | Tạo danh tính bổ sung để kiểm tra cách ly |
| auth_state | Theo worker/browser, ràng buộc đúng môi trường; PROD localStorage, BUGGY sessionStorage |
| authenticated_context/logged_in_page | Context/page mới mỗi test |
| authenticated_context_factory | Context bổ sung do plugin quản lý artifact |

Token giữ trong bộ nhớ; state ở thư mục tạm riêng của pytest và xóa khi teardown. Tài khoản public
không tự xóa vì API xóa yêu cầu quyền admin. Không sửa hồ sơ/mật khẩu tài khoản session.
Hook `report_security.py` làm sạch credential/JWT trong report/trace nhưng không thay việc xem ảnh
trước khi chia sẻ; tránh chụp vùng thiết lập 2FA. `.env`, `.auth`, report và `test-results/` được ignore.

### Docker, CI và báo cáo

PROD dùng `toolshop/start.sh` (Bash trên Linux/WSL2 với Docker Compose v2);
BUGGY dùng `toolshop/buggy.py` (Docker Linux engine). UI/API local cùng dùng
`http://localhost:4200` và `http://localhost:8091`; `ROUTE_PREFIX` là rỗng với PROD và `/#` với BUGGY.
Không chạy đồng thời hai stack trên cùng host vì trùng cổng.

```powershell
# Chạy nhanh stack BUGGY local (khi Docker Linux engine đã khởi động, dùng tên project mới)
$env:SPRINT='sprint5-with-bugs'; $env:BASE_URL='http://localhost:4200'; $env:API_URL='http://localhost:8091'; $env:ROUTE_PREFIX='/#'
.\.venv\Scripts\python.exe toolshop/buggy.py start --project toolshop-buggy-local
.\.venv\Scripts\python.exe tools/run_regression.py --environment buggy --workers 2 --browser chromium --output test-results/buggy-docker-local
.\.venv\Scripts\python.exe toolshop/buggy.py logs --project toolshop-buggy-local
.\.venv\Scripts\python.exe toolshop/buggy.py stop --project toolshop-buggy-local
```

Lệnh đầy đủ và xử lý dọn dẹp ở [Docker PROD](#toolshop-docker-prod--issue-44) và
[Docker BUGGY](docs/ISSUES_55_56.md#lệnh-chạy-và-đọc-kết-quả).

Trên GitHub: mở **Actions → Toolshop regression → Run workflow → chọn nhánh**.
Workflow `.github/workflows/ci.yml` chạy trên PR, push vào `main` và thao tác thủ công.
Ba job PROD trên `ubuntu-latest` có tên ổn định **PROD / chromium**, **PROD / firefox**,
**PROD / webkit**; matrix đặt `fail-fast: false`, mỗi job chạy **full suite** với 2 worker,
khởi tạo/seed và dọn stack Docker riêng. Lỗi PROD làm workflow thất bại; lỗi một browser
không hủy hai browser còn lại. Workflow Chromium riêng `docker-prod.yml` của #44 được
tích hợp vào matrix #43 để tránh chạy trùng.

Job **BUGGY regression (non-blocking)** vẫn chạy Chromium, không retry và dùng
`continue-on-error: true`. Đọc Job Summary và artifact để xem kết quả thật;
BUGGY không chặn merge nhưng ba job PROD phải thành công. Các số liệu `f22489d` phía trên
là baseline trước matrix. #43 đã được Vũ Approve và merge qua PR #73.

Local runner tạo `<output>/summary.json`, `attempt-1/report.html`, `junit.xml`,
`outcomes.json`, `artifacts/`. CI PROD tải lên `report-prod-<browser>-<run>-<attempt>`
chứa `startup.log`, `containers.log`, `evidence/` và `regression/`; CI BUGGY tải lên
`report-buggy-<run>-<attempt>` chứa `ci-buggy/` và `ci-diagnostics/containers.log`
kể cả khi suite đỏ. Artifact CI lưu 5 ngày; ảnh chọn lọc trong `docs/screenshots/` giữ bằng chứng lâu dài.

Giải nén nguyên cây thư mục artifact để liên kết trace hoạt động. Nếu trình duyệt không hiện bảng
khi mở `report.html` trực tiếp theo `file://`, phục vụ thư mục báo cáo qua HTTP loopback rồi mở
`http://127.0.0.1:8876/report.html`:

```powershell
.\.venv\Scripts\python.exe -m http.server 8876 --bind 127.0.0.1 --directory <thư-mục-chứa-report-html>
.\.venv\Scripts\python.exe -m playwright show-trace <đường-dẫn-trace.zip>
```

PROD pass thường không có trace vì dùng `--tracing=retain-on-failure`.

| Triệu chứng | Xử lý |
|---|---|
| Thiếu browser executable | Chạy `.\.venv\Scripts\python.exe -m playwright install chromium` (hoặc browser tương ứng) |
| URL/prefix sai | Đặt lại đủ ba biến `BASE_URL`, `API_URL`, `ROUTE_PREFIX`, kiểm tra giá trị trong terminal |
| Output already exists | Chọn thư mục mới dưới `test-results/` để giữ bằng chứng lần trước |
| Docker engine chưa chạy | Khởi động Docker Linux engine, kiểm tra `docker info` |
| API timeout/không có response | Giữ trace/log, kiểm tra endpoint; chưa tính bug sản phẩm khi thiếu đối chứng |
| BUGGY fail nhưng artifact/cleanup đạt | Đối chiếu [BUG_REPORT](docs/BUG_REPORT.md), không đổi expected theo môi trường |

### Phạm vi kiểm thử và quy trình bàn giao

[Bảng đối chiếu 7 UI, 3 API, 1 Mock, 1 BDD](docs/ISSUES_51_57.md#57--đối-chiếu-phạm-vi-nghiệm-thu)
ánh xạ đầy đủ các kịch bản xác thực, giỏ hàng, liên hệ, hồ sơ, API khách hàng, chặn ảnh và BDD
vào file/node hiện tại (Login JSON có 4 bộ dữ liệu; BDD có 2 Examples).
[Báo cáo lỗi](docs/BUG_REPORT.md) ghi tiền điều kiện, các bước tái hiện, kết quả mong đợi/thực tế,
đối chứng PROD/BUGGY và ảnh minh chứng thật, gộp các ca cùng hành vi và tách bạch lỗi môi trường/hạ tầng
khỏi lỗi sản phẩm.

Công cụ AI (Codex/Antigravity) hỗ trợ đối chiếu mã nguồn/artifact, rà soát và hoàn thiện tài liệu.
PR #72 chỉ cập nhật tài liệu vận hành và ảnh minh chứng kiểm thử, không thay đổi mã nguồn, test case
hay workflow CI. PR chỉ được merge và issue chỉ đóng khi hoàn tất đầy đủ tiêu chí nghiệm thu và review chéo.

---

## Nhật ký bàn giao lịch sử (tham chiếu theo mốc ngày)

> Các mục bên dưới lưu trữ biên bản từng đợt bàn giao trước đây. Số lượng test, trạng thái review
> và ghi chú CI trong từng mục chỉ phản ánh thời điểm ghi nhận; luôn dùng
> [Hướng dẫn vận hành hiện hành](#hướng-dẫn-vận-hành-hiện-hành-58) phía trên khi vận hành.

### Đợt khởi tạo #54, #52 (lịch sử ngày 06/12/2026 — đã tích hợp)

Bộ kiểm thử sử dụng Python 3.12, Playwright và Pytest. Tại mốc đầu 06–07/12/2026,
phạm vi gồm cấu hình PROD/BUGGY, API context, đăng ký tài khoản test, xác thực Bearer token,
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
| [#38](https://github.com/lethanhvu005/automation_testing/issues/38) | HomePage/ProductPage, kiểm chứng catalogue và bàn giao hành động product | Phan |
| [#42](https://github.com/lethanhvu005/automation_testing/issues/42) | Git ignore, PR template và quy trình review chéo; chờ CI/bảo vệ main | Phan |
| [#44](https://github.com/lethanhvu005/automation_testing/issues/44) | Stack Docker PROD, startup/seed/readiness và kiểm chứng container | Phan |
| [#53](https://github.com/lethanhvu005/automation_testing/issues/53) | Auth state và context trình duyệt độc lập (đã tích hợp PR #62, đã đóng) | Vũ |
| [#48](https://github.com/lethanhvu005/automation_testing/issues/48) | LoginPage và kiểm tra xác thực (đã tích hợp PR #62, đã đóng) | Vũ |

Phần thay đổi ban đầu được gửi review tại [PR #59](https://github.com/lethanhvu005/automation_testing/pull/59)
và đã merge sau khi Phan review chéo. BasePage, cấu hình test ID và phần #53/#48 lần lượt tích hợp qua
PR #60, #61, #62; các POM, BDD và CI tiếp theo được ghi nhận theo từng mục bên dưới.

## Kết quả kiểm thử

Kết quả local lịch sử ngày 06/12/2026 trên Python 3.12 (10 test nền tảng ban đầu):

| Hạng mục | Kết quả |
|---|---|
| Cài dependencies và Chromium | Thành công |
| Kiểm tra dependencies bằng `pip check` | Không có xung đột |
| Thu thập test | 10 trường hợp |
| PROD, chạy song song với 2 worker | 10 passed |
| BUGGY, chạy tuần tự | 10 passed |
| BUGGY, chạy riêng test xác thực | 1 passed |
| Kiểm tra offline trước commit | 6 passed, 4 deselected |

Tại mốc 06/12/2026 chưa có workflow CI; hiện hệ thống đã có workflow GitHub Actions cho
Docker PROD Chromium và Docker BUGGY (xem [Hướng dẫn vận hành hiện hành](#hướng-dẫn-vận-hành-hiện-hành-58)).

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

## HomePage và ProductPage — issue #38

Phan phụ trách [#38](https://github.com/lethanhvu005/automation_testing/issues/38).
Baseline triển khai là `a0d5a4a` của #41. Ngày 08/12/2026, nhánh #38 đã
được cập nhật theo main `7a407af`, gồm PR #63 và CartPage/ContactPage từ PR #64.
Helper dựng giỏ của #49 đã chuyển sang ProductPage; assertion giỏ hàng giữ nguyên.
Bản bàn giao đã cập nhật theo main `8cc58bf` sau PR #65; giữ đầy đủ ignore,
PR template và quy trình review của #42. Phần cập nhật này chỉ đổi tài liệu/cấu hình Git;
mã Python và dữ liệu test khớp bản #38 đã kiểm chứng ở commit `847a289`.

### Thành phần và giao diện bàn giao

Hai lớp nhận cùng `(page, base_url, route_prefix='')`, kế thừa BasePage.
Locator cố định là thuộc tính; locator động được tạo trong phương thức POM.
Assertion nghiệp vụ nằm trong test. BasePage, LoginPage, fixture và pytest.ini
không thay đổi trong #38.

| Thành phần đã chốt trong ý tưởng | Giao diện thực hiện | Kiểm chứng |
|---|---|---|
| Mở catalogue và mở lại cùng URL hash | `HomePage.open()`, reload khi đã ở đúng URL home | H38-02; cùng thao tác trên hai môi trường |
| Tìm kiếm có/không kết quả | `search(keyword)`, `no_results` | H38-01, dữ liệu JSON |
| Sort theo nhãn người dùng thấy | `sort_by_label(label)` | H38-03, không chọn theo backend value |
| Category chọn/bỏ chọn | `filter_category(name, checked=True)` | H38-04, checkbox exact name trong nhóm category |
| Brand chọn/bỏ chọn, dữ liệu động | `filter_brand(name, checked=True)` | H38-05, lấy brand có sản phẩm từ dữ liệu hiện tại |
| Hai tay nắm giá, điều khiển bằng phím | `set_price_range(minimum, maximum)` | H38-06, đọc giới hạn aria và kiểm hai đầu mút |
| Đọc card và định danh động | `read_products() -> list[ProductSummary]` | P38-01/02; ID từ href thường/hash |
| Chọn tên sản phẩm chính xác | `product_card(name)`, `open_product(name) -> ProductPage` | P38-01; kiểm thêm Pliers không khớp Combination Pliers |
| Mở chi tiết trực tiếp từ ID động | `ProductPage.open_by_id(product_id)` | P38-02 |
| Đọc chi tiết | `read_details() -> ProductDetails` | ID, tên, giá, mô tả, quantity |
| Nhập/tăng/giảm quantity | `set_quantity()`, `increase_quantity()`, `decrease_quantity()` | P38-03; đọc min/max input, từ chối dữ liệu ngoài giới hạn |
| Thêm giỏ, thông báo và badge | `add_to_cart(quantity=1)`, `notification`, `cart_quantity`, `cart_link` | P38-04, tài khoản mutable riêng |

`ProductSummary` là dataclass bất biến gồm `product_id: str`, `name`,
`price: Decimal`. `ProductDetails` bổ sung `description`, `quantity`.
Giá được đọc từ giao diện bằng Decimal; không cố định ID, giá hay tổng sản phẩm.

### Đồng bộ và giữ nguyên ý nghĩa kiểm thử

- Mở/search/filter/sort chờ đúng response API rồi chờ DOM phản ánh ID, tên
  và giá của lượt cập nhật đó. Bộ chờ nhận cả QUERY của PROD và GET của BUGGY.
- Search dùng endpoint `/products/search`; danh sách/sort/filter dùng `/products`.
  Không bắt nhầm request ảnh hoặc `/products/{id}/related`.
- Dữ liệu response chỉ phục vụ đồng bộ DOM và đối chiếu metadata. Test vẫn
  kiểm tra riêng từ khóa, category/brand, thứ tự giá và khoảng giá.
- Sort chọn `Price (Low - High)` bằng label, để phát hiện BUGGY gắn nhãn
  này với giá trị backend đảo chiều. Không đổi cách chọn/assertion theo môi trường.
- Slider thao tác keyboard thật, đọc aria sau mỗi bước và chờ response;
  không kéo theo tọa độ, không ghi value bằng JavaScript, không sleep.
- POM chỉ chờ/đọc/thao tác. Ví dụ BUGGY trả toast lỗi thì `add_to_cart()`
  vẫn trả trang để test kiểm thông báo mong đợi, thay vì sửa thành kỳ vọng lỗi.
- Metadata `last_products` là snapshot công khai của lượt catalogue cuối,
  giúp test kiểm category/brand của chính các card đang hiển thị.

### Cách dùng và tích hợp với phần của Vũ

```python
home = HomePage(page, base_url, route_prefix).open()
selected = home.read_products()[0]
product = home.open_product(selected.name)
details = product.read_details()
# Assertion ID/name/price đặt ở test.
```

Test ghi giỏ dùng `mutable_user`, đăng nhập bằng LoginPage và đợi My account
trước khi mở catalogue. Không dùng session user quy ước chỉ đọc để ghi giỏ.
CartPage của Vũ từ PR #64 dùng ProductPage trên cùng `page` để dựng giỏ
ẩn danh trong context riêng. `/checkout` vẫn dùng BasePage và route prefix hiện có.

`add_to_cart()` cung cấp hành động và locator thông báo/badge.
Kiểm dòng giỏ, sửa/xóa sản phẩm, tính tổng và nghiệp vụ CartPage vẫn thuộc Vũ.
#38 không tạo phụ thuộc vòng giữa ProductPage và CartPage, không sửa fixture của Vũ.

### Bảng test case #38

| ID | Chức năng/mô tả | Tiền điều kiện | Input data | Các bước | Kết quả mong đợi |
|---|---|---|---|---|---|
| H38-01 | Tìm kiếm data-driven | Context mới, catalogue sẵn sàng | `data/search_cases.json`: pliers, hammer, chuỗi không tồn tại | Mở home, tìm từ khóa, đọc danh sách/thông báo | Có kết quả: mọi tên phù hợp; rỗng: đúng thông báo như PROD |
| H38-02 | Mở lại home sau search | Tự mở catalogue và lưu snapshot | Từ khóa không tồn tại | Search rỗng rồi open lại chính home | Ô tìm rỗng, danh sách ban đầu phục hồi; hash route không chờ request vắng mặt |
| H38-03 | Sort giá tăng | Danh sách có giá khác nhau | Nhãn Price (Low - High) | Chọn label, đọc giá Decimal | Dãy không giảm, không kiểm dropdown đơn thuần |
| H38-04 | Category chọn/bỏ | Category Hammer có dữ liệu | Tên Hammer, không ID cố định | Check, kiểm sản phẩm, uncheck | Checkbox đúng trạng thái; kết quả không rỗng và thuộc category |
| H38-05 | Brand chọn/bỏ | Brand được lấy từ sản phẩm hiện tại | Tên brand động | Check, kiểm metadata, uncheck | Kết quả thuộc brand đã chọn; không giả định tên/số brand giống PROD |
| H38-06 | Slider hai đầu | Range 10–20 có sản phẩm | Min 10, max 20 | Điều khiển phím, đọc aria và giá | Hai đầu mút đúng và mọi giá trong khoảng |
| P38-01 | Card sang chi tiết | Lưu snapshot card trước click | ID/name/price lấy động | Mở đúng tên, đọc chi tiết | ID/name/price khớp; mô tả có nội dung; quantity ban đầu 1 |
| P38-02 | Chi tiết bằng ID | ID lấy từ catalogue cùng môi trường | ID động | open_by_id rồi đọc chi tiết | Giữ đúng định danh/tên/giá, cả route thường và hash |
| P38-03 | Quantity | Sản phẩm đang mở | Nhập 2, tăng rồi giảm | set 2, increase, decrease, đọc lại | Lần lượt 3 rồi 2; dữ liệu đọc là int |
| P38-04 | Bàn giao thêm giỏ | Tài khoản mutable qua API, login UI, giỏ mới | Quantity 2 | Add qua ProductPage, kiểm toast/badge | Thông báo thành công và badge 2 |

10 hàm test tạo **12 node** do search có 3 bộ dữ liệu. Các ca chức năng này
được tiếp tục dùng trong #46, không tạo bản trùng để tăng số lượng.
Footer/tab mới thuộc #39; API/mocking/BDD còn lại thuộc #46.
Các ca hỗ trợ mở lại home, open_by_id, quantity và handoff phục vụ kiểm chứng POM.

### Kết quả kiểm chứng #38

Ngày 07/12/2026, Python 3.12, Chromium, cùng phiên bản dependencies:

| Kiểm tra | PROD | BUGGY |
|---|---|---|
| 12 node mới, tuần tự trước tích hợp | 12 passed | Đối chiếu trong full suite |
| Full suite 51 node, `-n 2` | **51 passed** | **42 passed, 9 failed** |
| 39 node baseline | 39 passed | 35 passed, 4 failed đã biết |
| 12 node #38 | 12 passed | 7 passed, 5 failed |
| Tên chính xác Pliers khi có Combination Pliers, kiểm riêng | Đúng | Đúng |
| Quantity ngoài min/max và bool, kiểm riêng | Từ chối | Từ chối |

Năm ca đỏ mới: empty search, sort label, price range, nút quantity, toast thêm giỏ.
Cùng code/assertion được giữ nguyên; [BUG_REPORT](docs/BUG_REPORT.md) có ảnh,
bước tái hiện và phân loại. Các ca LoginPage cũ giữ nguyên nội dung.

HTML và trace của lần chạy được giữ ở `test-results/issue38-review/`
(được ignore). Các ảnh chọn làm tài liệu ở `docs/screenshots/`.
Trace đã qua hook làm sạch hiện có; quét thêm các mẫu JWT/password sinh mới
không thấy khớp trong event trace. Môi trường chạy là venv Python 3.12/browser tạm.

Sau khi chọn PROD/BUGGY như hướng dẫn, chạy:

```powershell
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest tests/ui/test_search.py tests/ui/test_sort.py tests/ui/test_filter.py tests/ui/test_product.py tests/ui/test_product_cart.py --browser chromium -q --tracing retain-on-failure --screenshot only-on-failure --html=report-issue38.html --self-contained-html --output=test-results/issue38
.\.venv\Scripts\python.exe -m pytest --browser chromium -q -n 2 --tracing retain-on-failure --screenshot only-on-failure --html=report-full.html --self-contained-html --output=test-results/full
```

Codex hỗ trợ Phan triển khai POM, dữ liệu, test, kiểm chứng và tài liệu #38.
Vũ review chéo giao diện bàn giao và các lỗi mới trước khi chốt nghiệm thu.

### Cập nhật tích hợp #38 với PR #64 — 08/12/2026

Main đã pull đến `7a407af`; giữ đủ tài liệu và ảnh của cả hai thành viên.
Helper `_populate_cart` chuyển từ locator tạm sang ProductPage; bốn assertion
nghiệp vụ CartPage giữ nguyên. Context giỏ ẩn danh vẫn độc lập từng test.

Hai điểm setup đã sửa: chờ toast cũ ẩn trước lần Add tiếp theo để không có hai
alert trùng locator; chọn sản phẩm còn hàng cho quantity/cart vì sản phẩm đầu
BUGGY hiện có stock 0. Không sửa expected, không dùng skip/xfail hoặc rerun.
Các lỗi setup ở vòng đầu không tính là lỗi sản phẩm.

| Kiểm chứng cuối, Chromium, 2 worker | Kết quả |
|---|---|
| Full PROD | **66 passed**, 92.62 giây |
| Full BUGGY, cùng source/assertion | **53 passed, 13 failed**, 109.50 giây |
| Error / skip | 0 / 0 trên cả hai môi trường |

13 test đỏ thuộc 10 nhóm hành vi đã có trong BUG_REPORT: Login 4 test/2 nhóm,
catalogue 3/3, product 2/2, cart 3/2, contact 1/1. Vẫn chờ review chéo,
không xem số nhóm quan sát là kết quả chấm điểm đã xác nhận.

Báo cáo: `test-results/integration-38-64-prod-final-20261208.html` và
`test-results/integration-38-64-buggy-final-20261208.html`; thư mục artifact
cùng tên bỏ đuôi `.html`. BUGGY có 13 ảnh và 18 trace; quét mẫu JWT và mật khẩu
sinh mới không thấy khớp. Các output được ignore. Lệnh chạy như full suite phía
trên, chọn output riêng từng môi trường. Đây là kiểm chứng local Chromium;
CI ba browser vẫn thuộc #43.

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
| `pages/components/footer.py` | `Footer(page)`, locator `root` theo role contentinfo; `github_link` theo role link/tên bắt đầu GitHub trong footer, dùng chung public và Docker |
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
## CI BUGGY và chạy song song (#55, #56)

Workflow `Toolshop regression` chạy toàn suite trên Docker BUGGY với 2 worker,
không retry, xuất artifact `report-buggy-<run_id>-<attempt>` và dọn stack sau chạy.
Job không chặn merge; cần đọc HTML/JUnit để biết kết quả test thực tế.

Lệnh chạy PROD sau khi đặt `BASE_URL`, `API_URL`, `ROUTE_PREFIX`:

```powershell
.\.venv\Scripts\python.exe tools/run_regression.py --environment prod --workers 2 --browser chromium --output test-results/prod-review-new
```

Output phải là thư mục mới. PROD chỉ retry một lần với lỗi transport đã chỉ định;
test hồi phục vẫn trả exit 7 để báo flaky, trace lần đầu được giữ riêng.
Xem [báo cáo bàn giao và lệnh Docker](docs/ISSUES_55_56.md) cho bằng chứng,
phân loại lỗi và phần CI PROD #43/#44 đang chờ tích hợp.


### AccountPage và kiểm thử khách hàng — #51/#57

AccountPage hỗ trợ mở/sửa/lưu/reload hồ sơ bằng tài khoản riêng. Test đối chiếu dữ liệu
sau reload qua UI và API, đồng thời kiểm tra tài khoản session không bị ảnh hưởng.
Bộ khách hàng dùng các POM đã merge, bổ sung login JSON parametrize, API đăng ký/chi tiết
sản phẩm, `page.route` chặn ảnh và BDD Scenario Outline quantity 2/3.

Ngày 09/12/2026, baseline `c664441`, Chromium hai worker: PROD **73 passed**;
BUGGY **57 passed, 16 failed**, không error/skip/rerun. BDD tái hiện lỗi thành tiền đã biết;
Account phát hiện PUT cập nhật trả 404. Account chạy riêng đạt 1/1, BDD chạy riêng đạt 2/2 trên PROD.
Đây là kiểm chứng local; CI đa trình duyệt còn chờ #43.

Bảng đối chiếu đủ **7 nhóm UI, 3 API, 1 Mock, 1 Scenario Outline (2 Examples)**,
lệnh chạy, artifact và ảnh review: [bàn giao #51/#57](docs/ISSUES_51_57.md).
Chi tiết lỗi: [BUG_REPORT](docs/BUG_REPORT.md#account-bug-01--không-lưu-được-hồ-sơ).
Codex hỗ trợ triển khai và kiểm thử; Phan review chéo trước khi merge.

## Toolshop Docker PROD — issue #44

Phan triển khai [#44](https://github.com/lethanhvu005/automation_testing/issues/44)
trên baseline `be4252d`, đã gồm PR #68 và 73 test hiện có.
Stack dựa trên [repo mẫu môn học](https://github.com/jameboykks/toolshop-practice/tree/main/toolshop)
và [cấu hình upstream Testsmith](https://github.com/testsmith-io/practice-software-testing/blob/main/docker-compose.prod.yml).
Image sprint5 API/UI phiên bản 2.5 được pin digest; nginx và MariaDB cũng pin digest.

### Thành phần và vận hành

| Tệp | Vai trò |
|---|---|
| `toolshop/docker-compose.yml` | MariaDB, API PHP-FPM, nginx và Angular UI; volume riêng theo project, health check, chỉ bind loopback |
| `toolshop/start.sh` | start/logs/stop, password runtime ngẫu nhiên trong .auth, seed database mới, đợi health/readiness |
| `toolshop/nginx.conf` | Chuyển request API đến Laravel, dùng code volume chia sẻ từ API image |
| `toolshop/verify.py` | Kiểm tra status, catalogue đã seed và Angular root qua HTTP local |
| `toolshop/evidence.py` | Chụp catalogue/chi tiết/login thực tế, kiểm UI gọi đúng API local |
| `.github/workflows/docker-prod.yml` | Kiểm chứng hạ tầng #44 với full suite Chromium, log/report/ảnh/trace artifact |

Cần Docker Engine với Compose v2, Bash, Python 3.12 và curl trên Linux/WSL2.
Image API/UI được kiểm tra cho linux/amd64. Máy Windows phiên triển khai này chưa
có Docker/WSL, nên việc chạy container được kiểm chứng trên Ubuntu GitHub Actions.
Workflow này phục vụ nghiệm thu Docker #44; matrix ba browser vẫn thuộc #43.
PR #69 của Vũ dùng các tệp BUGGY riêng, không thay workflow ci.yml từ PR đó.

```bash
export TOOLSHOP_PROJECT=toolshop-prod-local
bash toolshop/start.sh
export BASE_URL=http://localhost:4200
export API_URL=http://localhost:8091
export ROUTE_PREFIX=
python tools/run_regression.py --environment prod --workers 2 --browser chromium --output test-results/docker-prod-review-new
bash toolshop/start.sh logs
bash toolshop/start.sh stop
```

start từ chối project đã có runtime/container/volume để tránh seed đè dữ liệu.
stop xóa container và volume của đúng project toolshop-prod đã chọn; đây là stack
test dùng một lần. Muốn tạo database mới, dừng project cũ trước rồi start lại.
Password và khóa ứng dụng không in log; không chia sẻ .auth hoặc docker compose config
vì có thể chứa cấu hình xác thực. Seed và migrate chỉ chạy trong container riêng;
không gọi endpoint refresh hoặc ghi vào database public.

UI dùng http://localhost:4200 và API http://localhost:8091 để khớp environment
development của image upstream. Bật một stack dùng các cổng này trên mỗi máy/job;
các job CI dùng runner riêng. Kết quả full suite có thể tải từ artifact docker-prod
cùng startup.log, containers.log, results.xml, report.html và ảnh evidence.

### Trạng thái kiểm chứng #44

Đã kiểm chứng trên Ubuntu GitHub Actions, commit `6926bc5`:
[run 48269498108 — success](https://github.com/lethanhvu005/automation_testing/actions/runs/48269498108).

| Kiểm chứng | Kết quả |
|---|---|
| Bash syntax, Python AST | Đạt local |
| Guard project sai / SPRINT không phải PROD | Đều dừng với exit 2 trước khi gọi Docker |
| Pull image, database, migrate/seed, health check | Đạt; bốn service healthy; catalogue có dữ liệu |
| Full suite trên container PROD, Chromium, 2 worker | **73 passed**, 0 failed/error/skip, 62.643 giây theo JUnit |
| UI gọi đúng API local | Đạt; origin quan sát là http://localhost:8091 |
| Ảnh UI thật trên runner | Catalogue, chi tiết và login được chụp thành công |
| Public Footer sau điều chỉnh locator, PROD/BUGGY | Mỗi môi trường **1 passed**, cùng assertion #39 |
| Artifact upload và xóa stack/volume riêng | Đạt |

Artifact `docker-prod-48269498108-1` trong run trên chứa startup.log,
containers.log, results.xml, report.html và evidence/. Bản tải về local nằm ở
`test-results/issue44-ci-48269498108/` (ignored). Mở report qua HTTP loopback
để trình duyệt hiển thị đủ bảng kết quả trong đường dẫn có dấu tiếng Việt:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory test-results/issue44-ci-48269498108
# Mở http://127.0.0.1:8765/report.html
```

Lượt đầu [48268834558](https://github.com/lethanhvu005/automation_testing/actions/runs/48268834558)
đã startup/seed/healthy thành công, **72 passed và 1 lỗi locator Footer**. Docker
image 2.5 có link tên GitHub repo, thiếu data-test footer-learn-github. Component
chuyển sang role link/tên bắt đầu GitHub trong contentinfo, dùng chung public và
Docker; toàn bộ assertion và test nghiệp vụ giữ nguyên. Đây là lỗi tích hợp đã
sửa, không tính là lỗi sản phẩm. Artifact vòng đầu vẫn được giữ để đối chiếu.

### Ảnh minh chứng #44

Ảnh 02–04 tải nguyên từ artifact của runner chạy Docker; ảnh 01/06 chụp trang
Actions thật; ảnh 05 chụp report pytest thật, xác nhận đủ 73 dòng được render.
Sáu ảnh đã được xem kiểm tra trước khi chia sẻ; email là dữ liệu giả, chưa submit.

| Ảnh | Nội dung |
|---|---|
| [01 — Lượt kiểm chứng đầu đang chạy](docs/screenshots/issue44/01-verification-running.png) | Tiến trình Actions |
| [02 — Catalogue local](docs/screenshots/issue44/02-local-catalogue.png) | Dữ liệu seed của stack riêng |
| [03 — Chi tiết sản phẩm local](docs/screenshots/issue44/03-local-product.png) | Điều hướng và dữ liệu POM |
| [04 — Điều hướng local](docs/screenshots/issue44/04-local-navigation.png) | Login nhận email giả |
| [05 — Report PROD](docs/screenshots/issue44/05-prod-report.png) | 73 passed, không lỗi/skip |
| [06 — Actions thành công](docs/screenshots/issue44/06-actions-success.png) | Startup, full suite, artifact và cleanup thành công |

Máy Windows local chưa có Docker/WSL; bằng chứng container ở trên đến từ runner
Ubuntu, không phải chạy Docker trên máy local. Workflow một browser phục vụ #44;
matrix Chromium/Firefox/WebKit vẫn thuộc #43. Codex hỗ trợ Phan khảo sát source,
triển khai, kiểm chứng, sửa tương thích Footer và tài liệu; Vũ review trước merge.

### Đồng bộ #44 với main sau PR #69 — 10/12/2026

Nhánh #44 đã merge main `57b37a6`, giữ nguyên CI BUGGY, runner/policy, locator
Profile, hai contract test Footer và tài liệu/ảnh của Vũ. Xung đột duy nhất là
Footer: giữ root contentinfo cùng app-footer > div được giới hạn bởi link GitHub
repo; locator link dùng test-id hoặc role/tên GitHub trong đúng component.
Các assertion UI và policy test giữ nguyên.

Workflow Docker PROD gọi tools/run_regression.py với environment prod, 2 worker,
Chromium. Exit code của runner được giữ nguyên; không dùng continue-on-error cho
PROD. Artifact test-results/docker-prod gồm startup.log, containers.log, evidence/
và regression/summary.json, regression/attempt-1/report.html, junit.xml,
outcomes.json, artifacts/. Khi có retry được phép, attempt-2 lưu riêng; hồi phục
vẫn trả exit 7 để báo flaky. Output runner phải là thư mục mới.
Workflow theo dõi cả tools/** để thay đổi policy được kiểm chứng lại; matrix ba
browser vẫn thuộc #43.

| Kiểm chứng sau đồng bộ, commit `cfbc0f0` | Kết quả |
|---|---|
| Local PROD: policy + Footer contract + navigation | **8 passed**, 12.84 giây |
| Local BUGGY: Footer contract + navigation | **3 passed**, 13.55 giây |
| [Docker PROD run 48442896449](https://github.com/lethanhvu005/automation_testing/actions/runs/48442896449) | **80 passed**, 45.669 giây theo JUnit, 0 error/skip |
| [Docker BUGGY run 48442896506](https://github.com/lethanhvu005/automation_testing/actions/runs/48442896506) | **64 passed, 16 failed**, 99.537 giây theo JUnit, 0 error/skip |
| PROD runner | first/final exit 0; attempts 1; retry_nodes rỗng |
| BUGGY runner | first/final exit 1; attempts 1; không retry |
| Startup/seed/readiness, artifact và cleanup hai stack | Đạt |

Đã tải và đối chiếu JUnit/summary của cả hai run. 16 ca đỏ BUGGY vẫn thuộc đúng
các nhóm trước đồng bộ: Account 1, BDD quantity 2, Cart 3, Contact 1, slider 1,
Login 4, Product quantity 1, toast thêm giỏ 1, search rỗng 1 và sort 1. Không phát
sinh lỗi locator Footer hoặc lỗi setup. BDD quantity tái hiện lỗi giỏ đã biết,
không cộng thành bug mới. Workflow BUGGY non-blocking vẫn giữ exit/test đỏ thật.

Các file CI BUGGY, tools/, AccountPage, contract/policy tests và báo cáo bàn giao
#55/#56 khớp main sau #69; thay đổi tích hợp nằm ở Footer, workflow PROD và README.
Bản tải artifact local tại test-results/sync70-ci-48442896449/ và
test-results/sync70-ci-48442896506/, được ignore. Report PROD hiện nằm ở
regression/attempt-1/report.html; BUGGY ở ci-buggy/attempt-1/report.html.

Ảnh cập nhật bên dưới chụp từ đúng các run tích hợp trên. Ba ảnh UI lấy nguyên từ
artifact PROD runner; report được mở qua HTTP loopback để hiển thị đủ 80 dòng;
ảnh Actions là trang run thật. Ảnh đã xem kiểm tra, email là dữ liệu giả, chưa
submit. Bộ ảnh/kết quả 73 test phía trên được giữ như lịch sử trước khi gộp #69.

| Minh chứng cập nhật | Ảnh |
|---|---|
| Catalogue Docker sau gộp | [01](docs/screenshots/issue44/integration69-20261210/01-local-catalogue.png) |
| Chi tiết sản phẩm Docker | [02](docs/screenshots/issue44/integration69-20261210/02-local-product.png) |
| Điều hướng/login Docker | [03](docs/screenshots/issue44/integration69-20261210/03-local-navigation.png) |
| Report PROD 80 passed | [04](docs/screenshots/issue44/integration69-20261210/04-prod-80-report.png) |
| Actions PROD thành công | [05](docs/screenshots/issue44/integration69-20261210/05-integrated-actions.png) |
| Report BUGGY 64 passed/16 failed | [06](docs/screenshots/issue44/integration69-20261210/06-buggy-report.png) |
