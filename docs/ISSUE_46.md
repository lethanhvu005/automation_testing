# Bàn giao #46 — Catalogue, Product API, mock và BDD

Phan phụ trách các mục bên dưới; Vũ review chéo. Hai thành viên có trách nhiệm ngang nhau.
Giữ và tái sử dụng UI/POM đã bàn giao ở #38/#39; không tạo bản sao test để tăng số lượng.
Phần bổ sung gồm 3 API test, 1 mock UI và 1 Scenario Outline có 2 Examples.

## Đối chiếu đầy đủ phạm vi issue

| ID | Chức năng và test | Bước thực hiện / input | Kết quả mong đợi |
|---|---|---|---|
| F46-UI-01 | Search — `tests/ui/test_search.py::test_search_keywords_return_expected_results` | Mở home; nhập từng keyword trong `data/search_cases.json`; Search | `pliers`/`hammer`: không rỗng và mọi tên chứa keyword; keyword không tồn tại: 0 card + thông báo chuẩn |
| F46-UI-02 | Sort — `tests/ui/test_sort.py` | Chọn label Price (Low - High); đọc giá card theo thứ tự | Không rỗng; dãy giá tăng dần |
| F46-UI-03 | Category — `tests/ui/test_filter.py::test_filter_category_returns_matching_products` | Chọn Hammer; đọc kết quả; bỏ chọn | Checkbox đúng; sản phẩm thuộc Hammer; catalogue phục hồi |
| F46-UI-04 | Brand — `tests/ui/test_filter.py::test_filter_dynamic_brand_returns_matching_products` | Lấy brand từ catalogue hiện tại; chọn rồi bỏ chọn | Checkbox đúng; danh sách không rỗng và đúng brand |
| F46-UI-05 | Slider — `tests/ui/test_filter.py::test_price_slider_selected_range_limits_product_prices` | Điều khiển hai tay nắm thật bằng phím về 10/20 | ARIA min/max đúng; mọi giá nằm trong [10,20] |
| F46-UI-06 | Detail — `tests/ui/test_product.py` | Mở card hoặc ID động; đọc tên/ID/giá/mô tả; chỉnh quantity | Danh tính và giá khớp catalogue; quantity theo thao tác |
| F46-UI-07 | Tab GitHub — `tests/ui/test_navigation.py` | Click link Footer trong expect_popup; kiểm URL/opener; đóng popup; thao tác trang gốc | Đúng repo GitHub; tab gốc vẫn mở và sử dụng được |
| F46-API-01 | `test_products_catalogue_returns_valid_paginated_json_schema` | APIRequestContext GET /products | 200; pagination kiểu int; product/related/image đúng cấu trúc; ID hợp lệ, không trùng; giá hữu hạn không âm |
| F46-API-02 | `test_users_registration_missing_fields_returns_422_validation` | POST /users/register với JSON rỗng | 422; first_name/last_name/email/password có lỗi required; không trả ID/token |
| F46-API-03 | `test_users_bearer_tokens_return_only_their_own_private_identity` | Tạo 2 user riêng qua API; GET /users/me với từng Bearer token | 200; ID/email trả về đúng user tương ứng và khác nhau, không dùng lại danh tính |
| F46-MOCK-01 | `tests/ui/test_network_mock.py` | Đăng ký page.route trước navigation; fulfill đúng API /products với data=[] và metadata rỗng; bỏ route rồi mở lại home | Route thực sự bị gọi; 0 card + empty message; bỏ mock thì catalogue thật phục hồi |
| F46-BDD-01 | `catalogue_checkout.feature` + `test_catalogue_checkout.py` | Outline: user API riêng → search → product khả dụng → add → cart; Examples pliers/1 và hammer/2 | Đúng một dòng hàng; tên/quantity/unit price/subtotal/total khớp product đã chọn |

Các ca reopen catalogue và product-to-cart đã có vẫn được giữ; chúng là kiểm tra bổ sung,
không dùng để bỏ qua bất kỳ mục nào trong 7 nhóm UI trên.

## Dữ liệu, cấu hình và cách ly

- Locator/action tiếp tục dùng HomePage, ProductPage, CartPage, Footer; assertion ở tests/steps.
- API lấy API_URL qua fixture; UI lấy BASE_URL/ROUTE_PREFIX. Không dùng requests.
- Không cố định ID, tổng số sản phẩm hoặc giá; chấp nhận ID chuỗi/số theo hợp đồng hai môi trường.
- BDD dùng `mutable_logged_in_page`: tài khoản API và context riêng cho từng Example; không ghi vào tài khoản session.
- Mock chỉ fulfill đúng origin/path catalogue GET/QUERY, giữ nguyên request khác; unroute trong finally.
- Schema API/endpoint đối chiếu Swagger: [UI](https://api.practicesoftwaretesting.com/api/documentation),
  [OpenAPI JSON](https://api.practicesoftwaretesting.com/docs?api-docs.json).
- Không thêm sleep, skip/xfail hoặc nhánh assertion theo môi trường.

## Kiểm chứng local trước CI — 10/12/2026

Python 3.12.10, Chromium, 2 worker; cùng source/assertion, chỉ đổi biến môi trường:

| Phạm vi | PROD public | BUGGY public |
|---|---|---|
| 6 node mới | **6 passed**, 29,21 s | **3 passed, 3 failed**, 16,25 s |
| Retry / error / skip | 0 / 0 / 0 | 0 / 0 / 0 |

Ba API test pass cả hai môi trường. Hai BDD Example fail tại subtotal bằng 0 trên BUGGY,
khớp nhóm CART-BUG-01 đã có; mock fail do thiếu empty message, gộp vào CAT-BUG-01.
Không tính ba node mới đỏ thành ba bug mới và không khẳng định root cause trong mã nguồn.

Collection hiện tại: **92 node** = 33 UI + 9 API + 4 BDD + 46 test nền tảng.
BDD có marker UI nhưng được thống kê riêng theo thư mục để tránh cộng hai lần.

```powershell
python tools/run_regression.py --environment prod --workers 2 --browser chromium --output test-results/issue46-prod-new tests/api/test_products_api.py tests/api/test_users_api.py tests/ui/test_network_mock.py tests/bdd/step_defs/test_catalogue_checkout.py
# Đổi đủ BASE_URL/API_URL/ROUTE_PREFIX sang BUGGY rồi chạy cùng danh sách:
python tools/run_regression.py --environment buggy --workers 2 --browser chromium --output test-results/issue46-buggy-new tests/api/test_products_api.py tests/api/test_users_api.py tests/ui/test_network_mock.py tests/bdd/step_defs/test_catalogue_checkout.py
```

Report/trace và auth state giữ ignored. CI phải chạy full suite Docker trên ba browser PROD
và full BUGGY trước khi bàn giao; không dùng kết quả targeted thay cho CI.
#46 chờ Vũ review trước khi merge/đóng. Codex hỗ trợ triển khai, khảo sát API và kiểm chứng;
Phan/Vũ kiểm tra và chịu trách nhiệm phần code mình đứng tên.

## CI Docker full suite và ảnh nghiệm thu

[Run `48476468203`](https://github.com/lethanhvu005/automation_testing/actions/runs/48476468203),
source `2d9e4ec326da3b2f001bdffb9ac2fcd87428d9bb`:

| Môi trường | Browser | Kết quả | Thời gian JUnit |
|---|---|---|---:|
| PROD | Chromium | **92 passed** | 48,797 s |
| PROD | Firefox | **92 passed** | 85,662 s |
| PROD | WebKit | **92 passed** | 76,218 s |
| BUGGY | Chromium | **73 passed, 19 failed** | 89,894 s |

Mỗi suite một attempt, không retry/error/skip. Đã tải bốn artifact, đọc JUnit/summary
và chạy lại trình kiểm tra bundle. BUGGY giữ exit `1`, có 31 trace ZIP và 19 ảnh nhúng.
So với baseline 86 node, ba API mới pass; ba node mới đỏ vẫn thuộc CART-BUG-01/CAT-BUG-01.
Có **11 nhóm hành vi lỗi**, không tính 19 node fail là 19 bug.

| Bằng chứng | Nguồn thật |
|---|---|
| [CI full suite](screenshots/issue46/01-ci-full-suite.png) | Trang Actions của run trên |
| [Report PROD](screenshots/issue46/02-prod-docker-report.png) | HTML Docker Chromium, 92 dòng |
| [Report BUGGY](screenshots/issue46/03-buggy-docker-report.png) | HTML Docker Chromium, 73/19 |
| [Mock rỗng](screenshots/issue46/04-prod-public-mock-empty.png) | PROD public; gọi test mock hiện hành, chụp khi empty message đã xuất hiện |
| [Bỏ mock phục hồi](screenshots/issue46/05-prod-public-mock-restored.png) | Cùng test, card/tên/giá thật đã phục hồi |
| [BDD search](screenshots/issue46/06-prod-public-bdd-search.png) | Hook after-step trong pytest thật, Example pliers/1 |
| [BDD product](screenshots/issue46/07-prod-public-bdd-product.png) | Cùng Example, sau khi assertion danh tính/giá đạt |
| [BDD cart](screenshots/issue46/08-prod-public-bdd-cart.png) | Cùng Example, sau khi toàn bộ quantity/giá/tổng đạt; pytest 1 passed |
| [BUGGY mock](screenshots/issue46/09-buggy-docker-mock-empty.png) | PNG failure gốc từ artifact Docker; không có thông báo empty |
| [BUGGY BDD cart](screenshots/issue46/10-buggy-docker-bdd-cart.png) | PNG failure gốc; unit price 14,15, quantity 1 nhưng subtotal 0 |

Ảnh local public là minh chứng bổ sung thao tác, không được ghi là UI Docker.
Các số giá ở ảnh là quan sát của lần chạy, không cố định trong test.
Đã mở kiểm tra cả 10 ảnh trước khi chia sẻ; không chỉnh sửa hay dựng kết quả.
Trên BUGGY, BDD dừng tại subtotal sai nên không ghi nhận assertion grand total phía sau là đã chạy.
