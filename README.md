# Toolshop Automation Testing

[![Toolshop regression](https://github.com/lethanhvu005/automation_testing/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/lethanhvu005/automation_testing/actions/workflows/ci.yml?query=branch%3Amain)

Bộ kiểm thử cuối kỳ cho nhóm **Phan và Vũ**, Python 3.12 + Playwright + pytest.
Phạm vi source `bf88a47`: **92 node = 33 UI + 9 API + 4 BDD + 46 nền tảng**.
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

`pytest-rerunfailures` được dùng trực tiếp trên PROD (`--reruns=1`, `--only-rerun`, `--rerun-except`, `--fail-on-flaky`), chỉ thử lại lỗi kết nối phù hợp, không retry assertion hoặc timeout thông thường. Rerun được ghi trong `summary.json`/`outcomes.json`; nếu hồi phục thì vẫn exit 7. Playwright lưu artifact lần đầu và lần retry ở thư mục riêng. BUGGY dùng `--reruns=0 --force-reruns=0`; worker không tự restart. CI Chromium còn chạy probe offline để kiểm chứng chính sách và trace/PNG. [Chi tiết chính sách hiện hành](docs/RETRY_POLICY.md).

## Kết quả đối chứng và artifact (baseline trước cập nhật policy)

[CI source bf88a47, run 48479740933](https://github.com/lethanhvu005/automation_testing/actions/runs/48479740933):

| Môi trường | Browser | Kết quả | Thời gian JUnit |
|---|---|---|---:|
| PROD Docker | Chromium | **92 passed** | 65,448 s |
| PROD Docker | Firefox | **92 passed** | 68,590 s |
| PROD Docker | WebKit | **92 passed** | 92,011 s |
| BUGGY Docker | Chromium | **73 passed, 19 failed** | 105,039 s |

Mỗi suite một attempt, không retry/error/skip. Cả bốn artifact đã tải và kiểm tra bằng
`tools/verify_artifacts.py`; BUGGY có 31 trace ZIP và 19 PNG nhúng. Workflow xanh do
BUGGY non-blocking không có nghĩa suite BUGGY pass.

![CI ba browser và BUGGY](docs/screenshots/issue47/08-ci-handover.png)

[HTML PROD](docs/screenshots/issue47/09-prod-report.png),
[HTML BUGGY](docs/screenshots/issue47/10-buggy-report.png),
[Trace Viewer localhost: Source](docs/screenshots/issue47/06-trace-viewer-mock-source.png),
[Trace Viewer localhost: Network](docs/screenshots/issue47/07-trace-viewer-mock-network.png).
Ảnh Trace Viewer mở trace mock của source bf88a47 trên localhost; ảnh thao tác #46 nằm trong
[bảng bằng chứng #46](docs/ISSUE_46.md#ci-docker-full-suite-và-ảnh-nghiệm-thu).

Artifact `report-prod-<browser>-<run>-<attempt>` và `report-buggy-<run>-<attempt>`
được upload `if: always()`, retention 14 ngày. Mở nguyên cây sau giải nén:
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
| 3.10 Report | HTML self-contained, trace/ảnh lỗi, upload always, artifact riêng/browser, retention 14 ngày |
| 3.11 Parallel/retry | xdist tối đa 2 worker, pytest-rerunfailures retry có chọn lọc trên PROD, BUGGY không retry; CI probe kiểm tra exit và bằng chứng |
| 3.12–3.13 BUGGY | Full suite cùng assertion; PROD xanh, BUGGY non-blocking; 11 nhóm có bằng chứng, vượt mức 5 nhóm |

## Git workflow, AI và trách nhiệm bàn giao

[Quy trình Git/review](docs/PR_WORKFLOW.md) ghi bằng chứng hiện hành và nguồn xác nhận.
API công bố main protected và ba required checks. Phan xác nhận ngày 10/12/2026 rằng
Vũ đã bật Require a pull request before merging và Require approvals=1.
Tài khoản Phan chỉ có quyền Write; không khẳng định đọc được các thiết lập admin khác.

ChatGPT hỗ trợ rà soát rubric, cập nhật chính sách retry/CI, cấu hình readiness và tài liệu; kết quả nghiệm thu mới lấy từ Actions. Codex hỗ trợ Phan phân tích đề, khảo sát API/POM, triển khai phần được phân công,
đối chiếu test/artifact, chụp ảnh thật và viết tài liệu. Theo các PR của Vũ,
Antigravity/Codex hỗ trợ rà soát fixture/auth/Cart/Contact/Account, CI BUGGY và báo cáo.
Phan và Vũ review chéo, chịu trách nhiệm giải thích phần code mình đứng tên.
Không dùng AI để dựng kết quả kiểm thử; ảnh chọn lọc đã mở kiểm tra trước khi chia sẻ.
Không commit .env, auth state, report, trace, venv hoặc test-results.

Tham khảo: [repo mẫu được cung cấp](https://github.com/jameboykks/toolshop-practice),
[Playwright Python](https://playwright.dev/python/docs/intro),
[pytest-bdd](https://pytest-bdd.readthedocs.io/en/stable/).

---

## Nhật ký bàn giao

Các mốc cũ và kết quả kiểm thử lịch sử: [README_HISTORY.md](docs/README_HISTORY.md). Kết quả 92 ca trên commit `045ce4d` là baseline trước thay đổi này; kết quả mới phải lấy từ CI của commit mới, không sử dụng số liệu lịch sử làm kết quả mới.
