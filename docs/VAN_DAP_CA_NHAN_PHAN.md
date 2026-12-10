# Vấn đáp cá nhân 2 điểm — Phan

Tài liệu ôn tập cho **Phan (PhanHoang12)**, nhóm hai thành viên **Phan và Vũ**, vai trò ngang nhau. Biên soạn ngày **10/12/2026**, đối chiếu source `main` tại commit **`045ce4d086bcfb5bc958d306752a59bb89968b93`** và PDF **“Yêu cầu project cuối kỳ”**, đặc biệt Mục 1, 3, 5, 6, 7.

**Đây là bộ câu hỏi dự kiến và hướng dẫn giải thích source thực tế; không phải danh sách câu hỏi giảng viên đã công bố.** Giảng viên có thể chọn ngẫu nhiên đoạn code trong commit của sinh viên. Học theo đường đi dữ liệu và lý do thiết kế, sau đó tự mở source và nói lại bằng lời của mình.

## 0. Hiểu đúng 2 điểm và cách dùng tài liệu

| Phần chấm riêng từng sinh viên | Điểm | Cần thể hiện | Phần ôn tương ứng |
|---|---:|---|---|
| Giải thích code mình đứng tên, kể cả code có AI hỗ trợ | 1,0 | Biết đầu vào, từng bước xử lý, đầu ra, assertion, fixture, lỗi có thể xảy ra và lý do chọn cách viết | Câu 01–43; 58–66; 75; 78; bài tập cuối tài liệu |
| Trả lời câu hỏi thiết kế và khái niệm ở Mục 7 của đề | 1,0 | Hiểu kiểm thử, Playwright/pytest, API, BDD, Git/CI; liên hệ được với repo | Câu 03; 07–14; 44–57; 67–80; bảng thuật ngữ |
| Thời gian theo đề | — | **Trình bày 10 phút + hỏi đáp 10 phút cho cả nhóm** | Kịch bản ở cuối tài liệu; chia thời gian ngang nhau |

Đề còn quy định: không giải thích được phần code đứng tên thì **cá nhân có thể mất điểm nhóm của phần đó**. Vì vậy, không chỉ học câu định nghĩa.

Cách học mỗi câu: **trả lời mẫu → mở file được dẫn → chỉ ra câu lệnh tương ứng → tự trả lời câu hỏi sâu hoặc tình huống thay đổi**. Các đường dẫn source bên dưới tính từ vị trí tài liệu trong `docs/`.

### Mốc nghiệm thu để trả lời thống nhất

| Nội dung | Trạng thái đã kiểm chứng |
|---|---|
| Tổng số ca sau collection | **92 node = 33 UI + 9 API + 4 BDD + 46 kiểm tra nền tảng** |
| Hàm kiểm thử và dữ liệu | 26 hàm UI tạo 33 node; 8 hàm API tạo 9 node; 2 Scenario Outline tạo 4 node |
| UI marker | 37 node vì 4 node BDD cũng mang marker UI; **không cộng trùng** |
| PROD Docker trên CI | Chromium/Firefox/WebKit đều **92 passed** |
| BUGGY Docker trên CI | Chromium **73 passed, 19 failed**, job không chặn workflow |
| Lỗi đã báo cáo | **11 nhóm hành vi**, không phải 19 lỗi độc lập |
| CI cuối trên main ở mốc tài liệu | [Run 48488066472](https://github.com/lethanhvu005/automation_testing/actions/runs/48488066472), commit `045ce4d` |
| Git | #78 đã được Vũ Approve đúng HEAD và merge; các issue công việc đã đóng ở mốc trên |
| Minh chứng | [README](../README.md), [BUG_REPORT](BUG_REPORT.md), [bằng chứng #46](ISSUE_46.md), [10 ảnh #47](screenshots/issue47/08-ci-handover.png) |

Số liệu là **mốc nghiệm thu**, không phải kết quả một lần chạy mới của tài liệu này. Máy đã dùng để chuẩn bị tài liệu chưa có Docker/WSL; container được kiểm chứng trên Ubuntu GitHub Actions. Không nói “đã chạy Docker local” khi chưa làm.

### Bản đồ phần Phan phải mở được ngay

| Nhóm phần việc | Source cần hiểu | Độ sâu cần ôn |
|---|---|---|
| BasePage và cấu hình điều hướng | [base_page.py](../pages/base_page.py), [settings.py](../settings.py), [test_base_page.py](../tests/test_base_page.py) | Từng câu lệnh và ca biên URL |
| HomePage/catalogue | [home_page.py](../pages/home_page.py) | Toàn bộ method, đặc biệt `_update` và slider |
| Chi tiết sản phẩm | [product_page.py](../pages/product_page.py) | Helper, dataclass, load/quantity/toast |
| Footer/tab mới | [footer.py](../pages/components/footer.py), [test_navigation.py](../tests/ui/test_navigation.py) | Scope locator, popup, cleanup |
| Test nghiệp vụ catalogue/giá | [search](../tests/ui/test_search.py), [sort](../tests/ui/test_sort.py), [filter](../tests/ui/test_filter.py), [product](../tests/ui/test_product.py), [product→cart](../tests/ui/test_product_cart.py) | Input, bước thao tác, oracle, bug bắt được |
| API/mock/BDD Phan | [products API](../tests/api/test_products_api.py), [users API](../tests/api/test_users_api.py), [mock](../tests/ui/test_network_mock.py), [BDD steps](../tests/bdd/step_defs/test_catalogue_checkout.py), [feature](../tests/bdd/features/catalogue_checkout.feature) | Từng assertion và lý do kiểm tra |
| CI/artifact/Git/tài liệu | [ci.yml](../.github/workflows/ci.yml), [verify_artifacts.py](../tools/verify_artifacts.py), [PR_WORKFLOW](PR_WORKFLOW.md), [BUG_REPORT](BUG_REPORT.md) | Luồng thực thi, dữ liệu đầu ra, giới hạn kiểm chứng |
| Thành phần Vũ viết và Phan tái sử dụng | [conftest.py](../conftest.py), [api_support.py](../api_support.py), [browser_auth.py](../browser_auth.py), [CartPage](../pages/cart_page.py), [runner](../tools/run_regression.py) | Hiểu hợp đồng gọi vào/nhận ra; phân biệt đúng người phụ trách |

Không nói toàn bộ source là Phan viết. Phân công #37–#47 của Phan và #48–#58 của Vũ là phạm vi công việc; một số file được cả hai tích hợp. Muốn xác định chính xác tác giả một đoạn, dùng `git blame` và `git show`, xem Câu 78.

## 1. Kiến trúc và giải thích Page Object

### Câu 01. Em phụ trách gì và đóng góp của em ở đâu?

**Trả lời mẫu:** “Em là Phan. Em phụ trách BasePage, HomePage, ProductPage, Footer và các test catalogue/search/sort/filter/slider/chi tiết/thêm giỏ; bổ sung ba test API, mock catalogue rỗng và BDD tìm kiếm đến giỏ. Em còn phụ trách phần PROD CI/Docker/artifact và tài liệu catalogue/giá theo phân công. Vũ phụ trách các trang khách hàng, API/auth/fixture và phần BUGGY/parallel/retry; chúng em tích hợp và review chéo, không có trưởng nhóm.”

**Giải thích:** Nêu đường dẫn một file POM, một test, một PR có commit của mình. Các commit ví dụ: `69040b3` cho BasePage; `3dd8527` và `847a289` cho Home/Product; `17ac7ff` cho Footer; `2d9e4ec` cho API/mock/BDD; `436ba57` cho validator artifact. Git là bằng chứng tác giả, không chỉ bảng phân công.

**Nếu hỏi sâu:** “Tái sử dụng CartPage không có nghĩa em viết CartPage. Em phải giải thích được giá trị mà test của em truyền vào và nhận ra từ nó.”

### Câu 02. Một test đi qua những thành phần nào?

**Trả lời mẫu:** “pytest đọc cấu hình, collect test và giải quyết fixture. Fixture nạp BASE_URL/API_URL/ROUTE_PREFIX, cung cấp page hoặc user/context riêng. Test tạo POM, gọi thao tác, đọc quan sát rồi assert. Khi chạy bằng runner, pytest còn tạo HTML/JUnit/ảnh/trace; CI kiểm tra bundle và upload artifact.”

Ví dụ `test_search_keywords_return_expected_results`:

1. Module đọc `data/search_cases.json`; decorator tạo ba biến thể.
2. Fixture cung cấp `page`, `base_url`, `route_prefix`.
3. `HomePage(...).open().search(keyword)` thực hiện UI và chờ response/DOM.
4. `read_products()` trả danh sách `ProductSummary`.
5. Test kiểm tên chứa keyword hoặc zero card kèm empty message.
6. Fixture/plugin teardown context; runner/CI giữ bằng chứng lỗi theo chính sách.

**Kiến thức:** Arrange–Act–Assert là chuẩn bị–thực hiện–kiểm chứng. POM không thay test; fixture không phải assertion nghiệp vụ của tình huống search.

### Câu 03. POM giải quyết gì, và tại sao không assert trong POM?

**Trả lời mẫu:** “Page Object Model gom locator và thao tác theo trang/thành phần. Khi UI đổi, em sửa locator ở một chỗ; UI test và BDD cùng dùng lại thao tác. POM trả dữ liệu quan sát, còn test quyết định đúng sai theo yêu cầu nghiệp vụ.”

`ProductPage.add_to_cart(2)` chờ toast xuất hiện nhưng không quyết định toast phải là thành công. Test riêng mới dùng `expect(product.notification).to_have_text(...)`. Nhờ đó BDD có thể kiểm subtotal độc lập và phát hiện lỗi giỏ dù toast đang sai.

**Nếu hỏi:** POM có `ValueError`/`RuntimeError`/`wait_for_function` thì có vi phạm không? Đây là kiểm đầu vào hoặc điều kiện hoàn tất thao tác; không chứa `assert` nghiệp vụ. Tuy vậy, chờ DOM đúng với API cũng là một ràng buộc kỹ thuật và có thể timeout khi UI/API lệch; phải giải thích giới hạn này, không nói POM hoàn toàn không thể làm test fail.

### Câu 04. Giải thích từng phần BasePage.

Source: [BasePage](../pages/base_page.py).

```python
parts = urlsplit(path)
if parts.scheme or parts.netloc or parts.fragment:
    raise ValueError(...)
return f"{self.base_url}{self.route_prefix}/{path.lstrip('/')}"
```

| Câu lệnh/thành phần | Ý nghĩa và lý do |
|---|---|
| `__init__(page, base_url, route_prefix='')` | Nhận dependency do fixture/test truyền vào; không tự tạo browser hoặc đọc URL viết cứng |
| `self.page = page` | Giữ đối tượng tab để các method dùng chung |
| `base_url.rstrip('/')` | Bỏ slash cuối, tránh tạo hai slash ở ranh giới ghép URL |
| `urlsplit(path)` | Phân tích đường dẫn; query được phép, scheme/netloc/fragment không được phép |
| Điều kiện `scheme/netloc/fragment` | Chỉ nhận path của ứng dụng; tránh truyền URL ngoài hoặc lặp `/#` |
| `path.lstrip('/')` | Chấp nhận cả `auth/login` và `/auth/login` |
| `wait_until='domcontentloaded'` | Chờ DOM ban đầu, không giả định dữ liệu API/SPA đã render xong |
| `return self` và kiểu `Self` | Trả chính object để chain method; `Self` là type hint |
| `reload`/`go_back` | Thao tác chung; test tự kiểm URL/trạng thái sau thao tác |

**Ví dụ:** Với base `https://practicesoftwaretesting.com` và path `/auth/login`, prefix rỗng tạo `https://practicesoftwaretesting.com/auth/login`; prefix `/#` tạo `https://practicesoftwaretesting.com/#/auth/login`.

**Ca biên:** URL tuyệt đối, `//host/path` và `/#/auth/login` bị từ chối. Đây là quy ước helper, không phải một bộ lọc bảo mật URL đầy đủ cho mọi đầu vào không tin cậy. Base URL hợp lệ được kiểm thêm ở settings.

### Câu 05. Vì sao không chờ networkidle? Vì sao hash route cần reload khi mở lại home?

**Trả lời mẫu:** “DOMContentLoaded chỉ là điểm bắt đầu. Với catalogue, em chờ response đúng endpoint và DOM phản ánh response. Chờ mạng hoàn toàn im có thể bị ảnh hưởng bởi request nền. Khi URL home không đổi, điều hướng lại cùng hash có thể không phát request mới, nên HomePage.open chủ động reload.”

`HomePage.open` so sánh `page.url == self.url_for('/')`. Nếu bằng nhau gọi `reload()`; nếu khác gọi `super(HomePage, self).open('/')`. Cả hai nằm trong `_update(..., '/products')`.

**Nếu hỏi sâu:** `super(HomePage, self)` trong hàm lồng `navigate` gọi implementation của BasePage, tránh gọi lại HomePage.open rồi đệ quy. Sau DOMContentLoaded vẫn cần đồng bộ API/DOM ở `_update`.

### Câu 06. URL lấy từ đâu? .env và biến môi trường ai ưu tiên?

Source: [settings.py](../settings.py), [conftest.py](../conftest.py).

**Trả lời mẫu:** “load_settings gộp giá trị .env với os.environ; biến môi trường ghi đè .env. BASE_URL dành cho UI, API_URL dành cho request context, ROUTE_PREFIX chọn kiểu đường dẫn. Settings là dataclass frozen để hạn chế thay cấu hình giữa lượt chạy.”

`{**dotenv_values(env_file), **os.environ}` lấy phía sau thắng khi trùng key. URL bắt buộc HTTP(S), có netloc, không query/fragment. Prefix chỉ cho `''` hoặc `'/#'`. Session fixtures trả ba giá trị này cho test/POM.

**Phân biệt:** Endpoint tương đối `'/products'` là hợp đồng API, không phải hard-code host. URL GitHub mong đợi trong test Footer là liên kết ngoài cần kiểm chứng, không phải URL của môi trường Toolshop.

### Câu 07. Locator là gì? Vì sao dùng get_by_test_id trước?

**Trả lời mẫu:** “Locator mô tả cách tìm phần tử để thao tác hoặc kiểm chứng. Toolshop có data-test ổn định nên em ưu tiên test id; nếu không có thì dùng role/name hoặc label; CSS chỉ dùng khi cần scope mà các lựa chọn trước chưa đủ.”

Trong [conftest.py](../conftest.py), fixture session autouse gọi `playwright.selectors.set_test_id_attribute('data-test')`. Do đó `get_by_test_id('search-query')` tìm `data-test='search-query'`, không phải `data-testid`. Đây không phải tùy chọn của pytest.ini.

**Kiến thức:** Locator được giải quyết lại khi sử dụng, giúp làm việc với DOM render lại. Locator quá rộng có thể vi phạm strictness khi nhiều phần tử khớp. Test id ổn định không thay thế việc chọn đúng scope.

### Câu 08. get_by_role, filter, and_, or_ được dùng thế nào?

**Trả lời mẫu:** “Em dùng role/name để mô tả phần tử như người dùng nhận biết, filter để thu hẹp theo nội dung/con, and_ để lấy giao và or_ để hỗ trợ các DOM đã khảo sát.”

Ví dụ `get_by_role('checkbox', name=name, exact=True).and_(self.category_filters)` tránh nhầm checkbox category với brand trùng tên. `product_cards` là các link chứa product name. Footer kết hợp root semantic `contentinfo` với root legacy có link GitHub thật.

**Nếu hỏi sâu:** `or_` không có nghĩa tự ưu tiên phần tử đầu. Nếu hai phần tử khác nhau cùng khớp thì có thể gây strict-mode error. [test_footer_contract.py](../tests/test_footer_contract.py) kiểm root/link chỉ một phần tử ngay cả khi có link GitHub giả bên ngoài footer.

### Câu 09. Auto-wait và expect khác time.sleep thế nào?

**Trả lời mẫu:** “Auto-wait đợi điều kiện cần cho thao tác, ví dụ click khi phần tử có thể tương tác. expect trên locator đợi trạng thái mong đợi trong timeout. sleep chờ một khoảng cố định, có thể vẫn quá ngắn khi máy chậm hoặc lãng phí khi máy nhanh.”

Ví dụ `expect(product.quantity).to_have_value('3')` kiểm giá trị sau bấm tăng; không ngủ rồi đọc một lần. `assert product.quantity.input_value() == '3'` chỉ so sánh snapshot tại thời điểm đọc, không tự retry điều kiện.

Nguồn đối chiếu: [Playwright auto-waiting](https://playwright.dev/python/docs/actionability). Project vẫn cần chờ API/DOM cụ thể; auto-wait của click không chứng minh dữ liệu nghiệp vụ đã cập nhật.

### Câu 10. Vì sao code vừa dùng expect vừa dùng assert Python?

**Trả lời mẫu:** “Em dùng expect với UI còn thay đổi bất đồng bộ; dùng assert cho dữ liệu Python đã được lấy sau bước đồng bộ, như danh sách Decimal hoặc response JSON. Hai công cụ có vai trò khác nhau.”

`expect(home.no_results).to_have_text(...)` chờ thông báo xuất hiện. `assert prices == sorted(prices)` kiểm một danh sách Python đã được `_update` đồng bộ. Nếu dữ liệu lấy quá sớm thì assert sẽ dễ flaky; không khắc phục bằng tăng timeout tùy tiện.

### Câu 11. Giải thích HomePage._update theo thứ tự.

Source: [home_page.py](../pages/home_page.py).

```python
with self.page.expect_response(
    lambda response: urlsplit(response.url).path.rstrip('/') == path
) as event:
    action()
response = event.value
body = response.json()
products = body.get('data') if isinstance(body, dict) else None
```

1. `action` là callable không tham số: click, select option hoặc navigate.
2. Đăng ký đợi response **trước** khi chạy action để tránh bỏ lỡ request nhanh.
3. Predicate so endpoint path; không cố định method vì UI PROD dùng QUERY ở một số thao tác, BUGGY dùng GET.
4. Lấy response, parse JSON và kiểm `data` có là list.
5. Nếu là list, lưu `last_products = tuple(products)`; chờ số name/price và từng ID/tên/giá UI khớp response đó.
6. Nếu response không có list, đặt `last_products = ()`; test tự kiểm trường hợp UI phù hợp.
7. Trả `self` để method public chain được.

**Giới hạn phải nói đúng:** Predicate của helper hiện so path, chưa lọc origin/status/query/method; một request cạnh tranh cùng path có thể làm match nhầm. Không khẳng định helper đã kiểm schema hoặc HTTP status đầy đủ. Các thao tác của test được thực hiện tuần tự; nếu hệ thống thêm request trùng path, có thể cần tăng độ đặc hiệu sau khi khảo sát.

### Câu 12. Vì sao có response rồi vẫn phải chờ DOM? JS trong wait_for_function làm gì?

**Trả lời mẫu:** “Response hoàn tất không có nghĩa Angular đã render xong. Hàm JS truy vấn lại name/price, kiểm số phần tử bằng số data và từng card khớp ID/tên/giá theo đúng thứ tự. Nhờ đó đọc prices không lấy dữ liệu của lần search trước.”

`new URL(link.href, location.href)` phân tích URL; hash route dùng `url.hash.slice(1)`, route thường dùng `pathname`. Lấy đoạn cuối, `decodeURIComponent`, đổi ID API thành chuỗi để so. `Number(...)` ở JS chỉ hỗ trợ đồng bộ giá hiển thị với response; assertion tiền nghiệp vụ dùng Decimal phía Python.

**Câu hỏi sâu:** Nếu API trả thứ tự sai nhưng UI render đúng response sai, `_update` vẫn qua; chính test sort mới bắt sai thứ tự theo yêu cầu. Nếu UI/API không khớp, helper timeout; phải xem trace để phân biệt lỗi render với lỗi chờ.

### Câu 13. last_products khác read_products thế nào? Có nguy cơ chỉ test API mà bỏ qua UI không?

**Trả lời mẫu:** “last_products lấy từ response để biết metadata như brand/category/stock; read_products đọc ID, tên, giá thật từ card UI. Em kết hợp hai nguồn sau khi đồng bộ để kiểm đúng sản phẩm và đúng hành vi.”

`tuple` hạn chế sửa danh sách ngoài ý muốn nhưng các dict bên trong **vẫn có thể sửa**, không phải deep immutable. Test filter kiểm metadata API sau thao tác UI; không chứng minh riêng bằng UI rằng mọi backend metadata đều chính xác. Test sort/slider/detail/cart kiểm giá và nhận diện đã render trên UI.

**Nếu hỏi cách tăng độ mạnh:** Mở từng detail hoặc dùng nguồn hợp đồng độc lập khi cần xác minh dữ liệu backend; không nói một phép so UI↔API đủ để phát hiện mọi lỗi khi cả hai cùng sai.


### Câu 14. Search/sort/filter public method làm gì? Vì sao set_checked thay vì click?

**Trả lời mẫu:** “search điền keyword rồi bấm Search, chờ /products/search. sort_by_label chọn option theo nhãn nhìn thấy rồi chờ /products. filter_category/filter_brand tìm đúng checkbox, chỉ đổi khi trạng thái hiện tại khác yêu cầu.”

`set_checked(True/False)` mô tả trạng thái đích, tránh click làm đảo ngược khi checkbox đã đúng. Nếu đã đúng thì method trả `self` ngay, không chờ một response không được phát sinh. Sort dùng label `Price (Low - High)` để kiểm lựa chọn mà người dùng thấy; chọn thẳng value đúng có thể né lỗi nhãn–giá trị trên BUGGY.

### Câu 15. Slider được thao tác ra sao? Tại sao không gọi API hoặc sửa DOM trực tiếp?

**Trả lời mẫu:** “Em tương tác hai tay nắm thật bằng phím. set_price_range kiểm input và ARIA bounds, chọn thứ tự dịch chuyển để hai tay nắm không cản nhau. _move_slider dùng PageUp/PageDown để đi nhanh, ArrowLeft/Right để đến đúng đích, mỗi lần chờ response/DOM.”

| Đoạn trong [HomePage](../pages/home_page.py) | Lý do |
|---|---|
| Từ chối bool hoặc không phải int | Trong Python bool là subclass của int; không nhận True như giá 1 |
| Kiểm `minimum <= maximum` | Không tạo khoảng đảo ngược |
| Đọc `aria-valuemin/max/now` | Dùng giới hạn và giá trị thật của widget |
| `page_jump = max(1, (maximum-minimum)//10)` | Ước lượng bước lớn để giảm số lần bấm |
| `for ... range((maximum-minimum)*2+2)` | Chặn vòng lặp vô hạn nếu widget không đạt đích |
| Nếu overshoot thì tắt page keys | Quay về phím mũi tên để đi chính xác |
| Nếu giá trị không đổi thì RuntimeError | Báo thao tác slider không tiến triển |
| Nếu min đích lớn hơn max hiện tại, dịch max trước | Tránh min bị chặn bởi max đang thấp |

Không dùng `evaluate` để gán giá trị slider rồi gọi API vì có thể bỏ qua cơ chế event và lỗi của control thật. Cách dùng phím vẫn là thao tác người dùng hợp lệ.

**Nếu hỏi sâu:** Phụ thuộc ARIA và hành vi phím là hợp đồng đã khảo sát của widget; không phải thuật toán phổ quát cho mọi slider. Nếu timeout trước khi đến 10/20, đó chưa đủ bằng chứng cho lỗi lọc giá; phải xem actual và trace.

### Câu 16. read_products/product_card/open_product làm gì?

**Trả lời mẫu:** “read_products duyệt các card hiện tại, lấy ID từ href, tên từ data-test và giá bằng Decimal. product_card dùng tên exact trong đúng link card. open_product lấy ID động, đợi response /products/{id} quanh click rồi tạo ProductPage.”

`re.escape(name)` khiến ký tự như `(`, `+` được coi là ký tự thật khi dựng regex. `^\\s*...\\s*$` cho phép khoảng trắng đầu/cuối nhưng không match một phần tên khác. `Locator.all()` trả các locator của tập hiện có, không tự đợi cả danh sách ổn định; ở đây đã có `_update` trước khi đọc.

**Giới hạn:** Định danh card theo tên giả định tên chọn đủ duy nhất trong kết quả hiện tại. Nếu xuất hiện hai sản phẩm cùng tên, cần định vị theo ID/link sau khi khảo sát, không dùng `first` tùy tiện để che lỗi strictness.

### Câu 17. Vì sao ProductSummary/ProductDetails là dataclass frozen? Vì sao dùng Decimal?

Source: [product_page.py](../pages/product_page.py).

**Trả lời mẫu:** “ProductSummary giữ snapshot ID/tên/giá lúc chọn card; ProductDetails kế thừa thêm description/quantity. frozen giúp không vô tình sửa trường khi dùng làm expected. Decimal tính tiền theo thập phân để tránh sai số nhị phân của float.”

`parse_price` bỏ ký hiệu dollar/dấu phẩy rồi gọi `Decimal` trên chuỗi, ví dụ `'$1,234.50' → Decimal('1234.50')`. Không nên dùng `Decimal(0.1)` vì float đã mang sai số; API test dùng `Decimal(str(product['price']))`.

**Giới hạn thực tế:** `parse_price` của ProductPage là parser đơn giản cho hiển thị USD/English; không hỗ trợ mọi locale và không kiểm định dạng chặt như `CartPage.parse_money`. `frozen=True` không tự làm mọi dữ liệu lồng nhau bất biến.

### Câu 18. product_id_from_url và open_by_id xử lý hai môi trường thế nào?

**Trả lời mẫu:** “product_id_from_url dùng fragment nếu có, ngược lại dùng path; yêu cầu đúng hai segment product/id và decode ID. open_by_id nhận str hoặc int lấy động, chuyển thành chuỗi rồi URL-encode để ghép path.”

`quote(str(product_id), safe='')` encode phần ID trước khi nối `/product/`; tránh ID có ký tự đặc biệt bị hiểu thành cấu trúc đường dẫn. `unquote` là chiều đọc lại. Helper kiểm dạng URL của product nhưng **không kiểm origin**; destination điều hướng do BasePage/settings kiểm soát.

**Nếu hỏi:** Vì sao chuyển ID int sang str? UI URL luôn là chuỗi; PROD/BUGGY có thể trả hai kiểu ID khác nhau. Test vẫn kiểm đúng danh tính, không buộc một ID cụ thể.

### Câu 19. ProductPage._wait_for_loaded và read_details có vai trò gì?

**Trả lời mẫu:** “_wait_for_loaded parse response detail, chờ unit price visible rồi kiểm DOM/URL đã bind đúng ID/tên/giá. read_details đọc snapshot UI và trả ProductDetails, không tự assert mô tả hay số lượng đúng.”

`read_details` đọc quantity bằng `input_value()` vì quantity là input; tên/giá/mô tả dùng `inner_text()`. Không dùng `inner_text` để đọc value input.

**Giới hạn:** Helper chưa kiểm schema/status detail đầy đủ. Nếu detail JSON sai hoặc thiếu field, có thể lỗi kỹ thuật trước assertion test. Khi bảo vệ, nói rõ lỗi phát sinh ở đâu và cần đọc response/trace, không mặc nhiên coi mọi timeout là bug nghiệp vụ.

### Câu 20. set_quantity, increase/decrease và add_to_cart hoạt động thế nào?

**Trả lời mẫu:** “set_quantity từ chối input sai kiểu, đọc min/max đang render, fill chuỗi số và nhấn Tab để blur. increase/decrease click nút tương ứng. add_to_cart đặt số lượng, đợi toast cũ ẩn, click Add rồi đợi toast mới hiện.”

`bool` phải loại trước kiểm int. `max` có thể không tồn tại nên chỉ kiểm khi có giá trị. Không sửa input bằng JS; `fill` và blur đi qua hành vi control thực tế. Đợi toast cũ tránh lấy notification của lần thêm trước làm kết quả của lần sau.

**Câu hỏi sâu:** “Đợi toast xuất hiện có khẳng định thêm thành công chưa?” Chưa. Test phải kiểm nội dung toast, badge, dòng giỏ, quantity, đơn giá, subtotal và tổng. Việc set quantity kiểm bounds ở frontend cũng không thay thế kiểm backend stock.

### Câu 21. Vì sao Footer là component độc lập, không kế thừa BasePage?

**Trả lời mẫu:** “Footer xuất hiện trong nhiều trang, nên em gắn component vào page hiện tại bằng composition. Nó chỉ có locator và mở link; không cần tự quản URL của ứng dụng như một page.”

Root hỗ trợ `contentinfo` ở DOM semantic và legacy `app-footer > div` có link `GitHub repo`. Link được tìm **trong root**, không tìm toàn trang; tránh nhầm GitHub link khác ở navbar. Sự khác markup public/Docker được xử lý tại component, không phân nhánh expected của test.

### Câu 22. Vì sao expect_popup phải bao quanh click? Đóng popup thế nào?

Source: [Footer](../pages/components/footer.py), [test_navigation.py](../tests/ui/test_navigation.py).

```python
with self.page.expect_popup() as event:
    self.github_link.click()
popup = event.value
popup.wait_for_load_state('domcontentloaded')
return popup
```

**Trả lời mẫu:** “Listener được đăng ký trước click để bắt được tab mới dù mở rất nhanh. Method trả Page mới; test kiểm đúng URL, opener và trang gốc vẫn dùng được. finally đóng popup kể cả khi assertion fail.”

Test còn kiểm `target='_blank'` nhưng không dừng ở thuộc tính HTML: phải quan sát popup thật. Sau khi đóng popup, test mở login từ trang gốc và nhập email để chứng minh trang gốc còn thao tác được.

**Nếu hỏi:** `popup is not page` so identity object; `popup.opener() is page` xác nhận tab nguồn. BrowserContext là phiên, Page là tab; mở popup không có nghĩa tạo context độc lập.

### Câu 23. Locator là thuộc tính “lớp” trong đề được triển khai thế nào?

**Trả lời mẫu:** “Locator của từng trang được khai báo tập trung thành thuộc tính self trong constructor, như self.search_box, self.quantity. Chúng gắn với page cụ thể của instance. Các selector string dùng cho JS chờ được đặt thành hằng thuộc tính lớp như _NAME_SELECTOR.”

Không tạo locator dùng chung cho mọi browser tại class body vì chưa có Page của từng test và có thể chia sẻ sai context. Khi giảng viên hỏi đúng từ “thuộc tính lớp”, giải thích phân biệt **class attribute** trong Python với **thuộc tính đối tượng của lớp POM**; chỉ rõ implementation thật, không gọi tất cả `self.x` là class-level static attribute.

### Câu 24. Vì sao dùng wait_for_function mà không giữ ElementHandle cũ?

**Trả lời mẫu:** “UI có thể thay node khi render lại. wait_for_function trong Home/Product và CartPage truy vấn DOM ở mỗi lần kiểm tra, nên quan sát node hiện tại. Giữ handle của node đã detached có thể chờ mãi hoặc đọc dữ liệu cũ.”

Phần Cart do Vũ phụ trách: `_wait_for_total_change` query lại selector total và chờ text thay đổi, không đoán trước giá đúng. Test mới so total với công thức. Điều này phân biệt đồng bộ render với oracle nghiệp vụ.

**Giới hạn:** Chờ text “đã thay đổi” không chứng minh giá đúng; đôi khi giá sai thay đổi thì wait vẫn qua. Vì vậy bắt buộc có assertion phía test.

### Câu 25. Nếu giảng viên yêu cầu thêm test cho một trang mới, em tổ chức thế nào?

**Trả lời mẫu:** “Em khảo sát UI/API trước, tạo Page Object mới nếu có trách nhiệm riêng, kế thừa BasePage khi cần điều hướng, đặt locator ổn định trong constructor. Test ở đúng thư mục và marker; fixture riêng nếu thay dữ liệu; dùng expect cho UI và assert cho dữ liệu đã đồng bộ. Cuối cùng kiểm PROD, BUGGY cùng assertion, review PR và minh chứng.”

Không thêm assertion vào POM để “tiện dùng chung”. Không tạo helper quá tổng quát trước khi có tình huống dùng. Thay đổi nghiệp vụ phải cập nhật testcase và đánh giá lỗi BUGGY, không chỉ tăng số node.

## 2. Giải thích test UI, API, route và BDD của Phan

### Câu 26. Một hàm search tạo ba test thế nào? JSON được đọc ở đâu?

Source: [test_search.py](../tests/ui/test_search.py), [search_cases.json](../data/search_cases.json).

```python
CASES = json.loads(
    (Path(__file__).parents[2] / 'data/search_cases.json').read_text(encoding='utf-8')
)
@pytest.mark.parametrize('case', CASES, ids=[case['id'] for case in CASES])
```

**Trả lời mẫu:** “Dữ liệu đọc lúc import module/collection, không phải mỗi lần gọi test. parents[2] từ tests/ui/test_search.py đi về root repo. parametrize truyền lần lượt dict vào biến case; ids làm tên node dễ đọc: pliers, hammer, missing.”

Hai keyword có kết quả và một keyword lạ kiểm empty state. JSON sai cú pháp hoặc thiếu key có thể làm collection fail, chưa phải test phát hiện lỗi Toolshop.

**Kiến thức:** Data-driven tách dữ liệu khỏi cùng một logic kiểm thử. Không có nghĩa mọi expected phải lấy từ API; JSON vẫn nêu hành vi dự kiến của mỗi case.

### Câu 27. Vì sao test search kiểm nonempty trước all()? casefold dùng làm gì?

**Trả lời mẫu:** “all trên danh sách rỗng trả True, nên em assert products trước rồi mới kiểm tất cả tên chứa keyword. casefold chuẩn hóa chữ hoa/thường để tập trung vào hành vi tìm từ.”

Nhánh empty kiểm cả `to_have_count(0)` và `to_have_text('There are no products found.')`. Zero card chưa đủ: giao diện phải phản hồi rõ trạng thái rỗng. Test mở lại home lưu snapshot ban đầu, search keyword lạ, mở home lại rồi kiểm ô query trống và snapshot được phục hồi.

**Nếu hỏi:** So snapshot ban đầu giả định dữ liệu không đổi giữa hai thao tác. Nếu catalogue bị thay đổi đồng thời, phải điều tra điều kiện dữ liệu, không gọi ngay là lỗi reopen.

### Câu 28. Sort và filter dùng oracle nào? Làm sao tránh assertion quá lỏng?

**Trả lời mẫu:** “Sort so dãy giá đọc từ UI với sorted(prices) và yêu cầu có hơn một mức giá, tránh danh sách toàn giá bằng nhau vẫn qua. Category/brand phải có kết quả và metadata đúng lựa chọn; checkbox có trạng thái đúng. Slider phải đúng ARIA 10/20 và mọi giá UI trong khoảng đó.”

Không kiểm “có card là pass”. Không assert tổng sản phẩm cố định vì dữ liệu hai môi trường khác nhau. Brand được lấy từ catalogue hiện tại; tên category `Hammer` là lựa chọn nghiệp vụ đã khảo sát, không phải ID seed.

**Giới hạn code hiện tại:** Category sau bỏ chọn chỉ kiểm checkbox tắt và danh sách không rỗng; brand sau bỏ chọn chỉ kiểm checkbox tắt. Không khẳng định các test này đã so nguyên snapshot catalogue trước–sau, vì source chưa làm vậy.

### Câu 29. Ba test product kiểm gì, và tại sao chọn sản phẩm động còn hàng?

**Trả lời mẫu:** “Ca từ catalogue sang detail đối chiếu ID/tên/giá với snapshot, kiểm mô tả và quantity mặc định 1. Ca mở trực tiếp lấy ID hiện tại để kiểm routing. Ca quantity chọn sản phẩm không rental, còn stock đủ rồi kiểm 2→3→2.”

Tập `available_ids` lấy từ response; chọn `ProductSummary` UI có ID trong tập đó. `next((...), None)` trả sản phẩm đầu phù hợp hoặc None; assert có sản phẩm phân biệt thiếu tiền điều kiện với hành vi nút tăng sai.

**Giới hạn:** `item.get('stock', 99)` là fallback khi schema không có stock; không phải chứng minh backend luôn có 99 hàng. Báo đúng rằng test dùng điều kiện đã khảo sát và tối thiểu cần sản phẩm dùng được.

### Câu 30. Test thêm giỏ đi qua LoginPage và CartPage của Vũ ra sao?

Source: [test_product_cart.py](../tests/ui/test_product_cart.py).

**Trả lời mẫu:** “Test nhận mutable_user mới, đăng nhập bằng UI qua LoginPage, đợi My account, chọn product động, Add 2 rồi kiểm success toast và badge. Tiếp theo mở CartPage, kiểm đơn giá bằng snapshot, quantity 2, subtotal và total bằng giá nhân hai.”

Đây là luồng tích hợp qua POM của hai người. `__tracebackhide__ = True` hạn chế hiển thị frame có credential trong traceback; **không tự mã hóa hoặc xóa mọi secret khỏi trace**.

**Điểm dễ bị hỏi:** Test dừng ngay khi toast sai; các assertion giỏ phía sau chưa chạy trên BUGGY trong ca đó. BDD được thiết kế kiểm giỏ riêng nên vẫn có bằng chứng subtotal sai. Không báo rằng một lần chạy test toast đã chứng minh mọi assertion sau nó.

### Câu 31. APIRequestContext khác requests và Page thế nào?

**Trả lời mẫu:** “APIRequestContext là client HTTP của Playwright, gọi API mà không cần đi qua UI; phù hợp đúng yêu cầu đề không dùng requests. Page là tab để tương tác trình duyệt. Hai loại có thể dùng chung dữ liệu tài khoản nhưng không phải cùng một object.”

Fixture `api_context` tạo bằng `playwright.request.new_context(base_url=api_url, extra_http_headers=..., timeout=30000)` và dispose trong finally. Request context độc lập này không tự có token trong browser; test phải truyền header hoặc fixture chuẩn bị auth.

**Giải thích helper:** `request_json` gọi `api.fetch(path, method=...)`, kiểm status mong đợi, parse JSON object rồi dispose response. Helper dùng RuntimeError với thông tin an toàn để hạn chế log raw credential. Không nhận mọi JSON array như thành công vì hợp đồng helper hiện yêu cầu object.

### Câu 32. Test schema products kiểm những gì? Đây có phải JSON Schema library không?

Source: [test_products_api.py](../tests/api/test_products_api.py).

**Trả lời mẫu:** “Đây là kiểm cấu trúc/kiểu JSON bằng assertion thủ công, không dùng thư viện JSON Schema. Test kiểm metadata pagination là int hợp lệ, data là list không rỗng, mỗi product có ID hợp lệ và không trùng, tên/mô tả có nội dung, price số hữu hạn không âm, category/brand đúng cấu trúc và product_image.file_name là chuỗi.”

| Câu lệnh | Kiến thức và lý do |
|---|---|
| `type(body[field]) is int` | Loại bool vì isinstance(True, int) là True |
| `isinstance(id, (str, int)) and not isinstance(id, bool)` | Chấp nhận khác kiểu ID giữa PROD/BUGGY nhưng vẫn loại dữ liệu sai |
| `Decimal(str(product['price']))` | Đổi từ biểu diễn số API sang Decimal để kiểm rõ giá trị |
| `price.is_finite() and price >= 0` | Không chấp nhận NaN/vô cực/giá âm |
| `len(ids) == len(set(ids))` | Phát hiện lặp ID trong **trang đang trả về** |
| `len(products) <= per_page`, `total >= len(products)` | Kiểm quan hệ metadata thay vì hard-code total |

**Giới hạn:** Không kiểm tất cả trang, không đảm bảo duy nhất toàn catalogue và chưa đối chiếu mọi ràng buộc OpenAPI. “Có kiểm schema” ở đây là mức cấu trúc/kiểu đề yêu cầu, không nói tuân thủ toàn bộ Swagger.

### Câu 33. Vì sao đăng ký payload rỗng phải trả 422? Khác 401 thế nào?

Source: [test_users_api.py](../tests/api/test_users_api.py), [auth tests](../tests/api/test_auth_fixtures.py).

**Trả lời mẫu:** “Theo hợp đồng Toolshop đã khảo sát, register nhận {} phải báo 422 cùng required errors cho first_name/last_name/email/password, không tạo id/token. 401 dùng cho truy cập cần xác thực mà không có hoặc không hợp lệ credential. 4xx là nhóm lỗi phía yêu cầu khách, nhưng mỗi endpoint có status cụ thể.”

Test kiểm mỗi errors[field] là list không rỗng, phần tử là chuỗi có nội dung và có thông báo required. Status đúng mà body không giải thích lỗi vẫn không đạt hợp đồng test.

**Nếu hỏi:** Không khẳng định mọi API trên thế giới đều phải dùng 422 cho validation; có hệ thống dùng 400 theo hợp đồng của họ. GET/POST thể hiện hai method bắt buộc; PUT/PATCH/DELETE là kiến thức thêm, không nhận đã test đầy đủ khi chưa có.

### Câu 34. Test hai Bearer token chứng minh điều gì, và không chứng minh điều gì?

**Trả lời mẫu:** “Em tạo hai user riêng, đăng nhập lấy hai token rồi GET /users/me bằng từng token. Test đối chiếu ID/email đúng user tương ứng và hai profile khác nhau, tránh backend trả nhầm danh tính.”

`zip(profiles, (mutable_user, other_user), strict=True)` ghép từng profile với expected user; strict phát hiện nếu số phần tử hai phía lệch. `str(id)` chỉ chuẩn hóa kiểu ID để so; còn assert kiểu vẫn loại bool.

**Giới hạn:** Đây là kiểm danh tính của endpoint me, không phải kiểm đầy đủ phân quyền truy cập tài nguyên của người khác, token hết hạn, chữ ký JWT hoặc mọi lỗ hổng xác thực. Không giải mã JWT để tự kết luận tính an toàn backend.


### Câu 35. Mock catalogue rỗng được chuẩn bị thế nào, và positive control là gì?

Source: [test_network_mock.py](../tests/ui/test_network_mock.py).

**Trả lời mẫu:** “Trước khi mock, test gọi API thật và yêu cầu catalogue có dữ liệu. Sau đó sao chép response, thay data=[] và metadata pagination của trạng thái rỗng. Nhờ positive control, em biết UI rỗng là do tình huống giả lập, không chỉ vì dữ liệu thật vốn trống.”

`dict(catalogue, data=[], current_page=1, last_page=1, total=0, **{'from': None, 'to': None})` giữ các field còn lại của response thật. Dùng `**{'from': ...}` vì `from` là từ khóa Python, không thể viết trực tiếp `from=None` trong lời gọi hàm.

**Kiến thức:** Mock giúp chủ động dựng tình huống khó tạo ổn định, kiểm frontend phản ứng với response. Nó không chứng minh backend thật luôn trả đúng empty schema, cũng không thay thế API test.

### Câu 36. Route match thế nào để không mock nhầm request khác?

**Trả lời mẫu:** “page.route đăng ký pattern catalogue trước navigation, callback kiểm thêm scheme/netloc/path đúng API cấu hình và method GET hoặc QUERY. Chỉ request đúng mới fulfill; còn lại continue_.”

Pattern `api_url.rstrip('/') + '/products*'` có thể match rộng, nên callback phải kiểm endpoint chính xác. `intercepted` ghi nhận có request thật bị can thiệp; assertion kiểm danh sách này không rỗng. `route.fulfill(status=200, content_type='application/json', json=empty)` trả response giả; `route.abort` hủy request; `route.continue_` cho request đi tiếp.

Trong test mock này, APIRequestContext gọi catalogue thật trước đó không bị page.route can thiệp: route thuộc Page, không phải mọi request trong cả chương trình. Nguồn tham khảo cơ chế: [Playwright network](https://playwright.dev/python/docs/network).

### Câu 37. Làm sao chứng minh mock tác động UI và được tháo đúng?

**Trả lời mẫu:** “Test kiểm có interception, last_products rỗng, zero card, đúng empty message và ô search vẫn visible. finally unroute đúng pattern/callback. Trên nhánh thành công, home.open lại và yêu cầu catalogue thật phục hồi, empty message biến mất.”

**Điểm quan trọng khi đọc Python:** `finally` luôn chạy khi thoát try, nhưng các câu lệnh **sau finally không tự chạy tiếp nếu exception vẫn đang được ném**. Trên BUGGY, assert empty message fail thì unroute có chạy; phần home.open phục hồi phía sau không được thực thi trong lần đó. Không ghi nhánh phục hồi đã pass trên BUGGY.

**Nếu bị hỏi Service Worker:** Request do service worker xử lý có thể làm route không được thấy như mong muốn; phải khảo sát trace/network và cấu hình phù hợp. Source hiện kiểm intercepted để phát hiện route không hoạt động; không tự khẳng định đã cấu hình chặn service worker toàn suite.

### Câu 38. Test block ảnh của Vũ liên quan phần Phan thế nào?

Source: [test_network_block.py](../tests/ui/test_network_block.py).

**Trả lời mẫu:** “Đây là phần Vũ viết, dùng lại HomePage/ProductPage của em. Route abort tài nguyên image, ghi danh sách blocked và sự kiện requestfailed, rồi kiểm catalogue/search/detail vẫn dùng được và ID/tên/giá đúng.”

Test kiểm giao của blocked và failed_images khác rỗng, tránh chỉ đăng ký callback nhưng chưa chặn được ảnh thật. finally tháo route và listener. Kết hợp block + mock empty đáp ứng hai tình huống route của đề; không nhầm block ảnh là mock một API response.

### Câu 39. BDD là gì, và .feature trong repo mô tả luồng nào?

Source: [catalogue_checkout.feature](../tests/bdd/features/catalogue_checkout.feature).

**Trả lời mẫu:** “BDD mô tả hành vi bằng ngôn ngữ nghiệp vụ. Feature của em là khách hàng riêng tìm sản phẩm, mở đúng sản phẩm, thêm quantity và kiểm giỏ giữ đúng danh tính/giá. Given là bối cảnh, When/And là thao tác, Then là kết quả.”

Scenario Outline dùng `<keyword>` và `<quantity>`; Examples có `pliers/1` và `hammer/2`, tạo **hai node**. BDD của Vũ có hai Examples quantity nữa, cả nhóm có bốn node BDD.

**Giới hạn tên luồng:** File tên catalogue_checkout nhưng test dừng ở giỏ/trang checkout; chưa đặt hàng hay thanh toán thành công. Không nhận đã kiểm luồng payment end-to-end.

### Câu 40. pytest-bdd ánh xạ step vào Python thế nào?

Source: [test_catalogue_checkout.py](../tests/bdd/step_defs/test_catalogue_checkout.py).

```python
@scenario('catalogue_checkout.feature',
          'Search product and retain quantity and prices in cart')
def test_catalogue_search_to_private_cart_preserves_quantity_and_prices():
    """Goal: preserve search/cart identity and totals. Precondition: private user. Expected: exact quantity and prices."""
```

**Trả lời mẫu:** “@scenario gắn test function với tên Scenario Outline trong feature. Decorator given/when/then đăng ký step matching. parsers.parse bắt keyword và quantity; định dạng {quantity:d} chuyển quantity thành int. Các step gọi POM thay vì viết lại locator.”

Tên feature được tìm theo `bdd_features_base_dir = tests/bdd/features` trong pytest.ini. Test function chỉ có docstring vì plugin tạo thực thi scenario; không phải test rỗng vô nghĩa. Ví dụ đoạn decorator ở trên xuống dòng cho dễ đọc nhưng giữ cùng ngữ nghĩa source.

### Câu 41. catalogue_journey chứa gì? Vì sao không dùng biến global cho BDD?

**Trả lời mẫu:** “Given dùng target_fixture='catalogue_journey' trả dict page/home của khách riêng. Step sau lấy dict này, bổ sung selected/product để Then biết snapshot đúng của chính Example đó. Dữ liệu thuộc fixture của scenario, không dùng biến global chia sẻ giữa worker.”

`mutable_logged_in_page` tạo user mới qua API, context mới và gắn token đúng môi trường. Hai Examples không dùng chung giỏ. `dict.update(selected=..., product=...)` chỉ cập nhật dữ liệu của hành trình này.

**Nếu hỏi:** Việc đặt fixture tên mới không tự đảm bảo độc lập nếu bên trong dùng session user để sửa giỏ. Tính độc lập đến từ toàn bộ chuỗi fixture tạo private user/context, không chỉ từ dict.

### Câu 42. Assertion cuối BDD bảo vệ điều gì? Vì sao không assert toast thành công ở đây?

**Trả lời mẫu:** “Then kiểm giỏ chỉ có một dòng, tên đúng snapshot, quantity đúng Example, unit price đúng giá đã chọn, subtotal và tổng bằng giá nhân quantity. Đây là hợp đồng giữ danh tính/giá qua luồng search→detail→cart.”

Không assert toast text thành công trong luồng này để tách trách nhiệm kiểm giỏ khỏi ca toast riêng. Vẫn có assertion badge và các giá trị giỏ, nên không phải nới expected để làm BUGGY xanh. BUGGY vẫn fail ở subtotal bằng 0.

**Nếu hỏi:** Một dòng đúng tên chưa đủ vì có thể quantity hoặc giá sai. Tại subtotal fail, assertion grand total phía sau chưa được chạy; không dùng cùng lần chạy đó để kết luận grand total đã kiểm.

### Câu 43. Vì sao 92 test không có nghĩa 92 tính năng? Đếm node thế nào?

**Trả lời mẫu:** “Một function có parametrize/Examples tạo nhiều node. Repo có 33 node UI, 9 API, 4 BDD, 46 kiểm tra nền tảng, tổng 92. Kiểm tra nền tảng bảo vệ helper/config/security, không phải 46 tính năng thương mại điện tử.”

`pytest -m ui` có 37 vì BDD cũng gắn ui; không cộng 37+4+9+46. Marker là nhãn có thể chồng nhau; thư mục/phân nhóm node mới được dùng để cộng không trùng. Data-driven tối thiểu hai testcase đã có search JSON và login JSON, không chỉ dựa vào parametrize kỹ thuật.

## 3. Fixture, cách ly, xác thực và dữ liệu dùng chung

### Câu 44. Fixture là gì? Function/session scope khác nhau ra sao?

**Trả lời mẫu:** “Fixture chuẩn bị và dọn dữ liệu/tài nguyên cho test, pytest inject theo tên tham số. Function scope tạo cho từng test; session scope dùng lại trong phiên pytest. Repo dùng session settings/API/read-only user/auth state; function cho context, mutable user và dữ liệu ghi.”

**Kiến thức:** Thứ tự setup được quyết định bằng quan hệ phụ thuộc và scope, không phải thứ tự viết hàm trong conftest. Khi chạy xdist, mỗi worker là process pytest riêng nên session fixture có thể được khởi tạo **mỗi worker**, không phải đúng một lần cho toàn bộ CI.

Nguồn đối chiếu: [pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html). Nói “session login một lần” cần thêm “trong mỗi worker/browser tương ứng của lượt chạy”.

### Câu 45. autouse và yield/finally làm gì?

**Trả lời mẫu:** “autouse khiến fixture được áp dụng mà test không cần khai báo tên trực tiếp; ở đây dùng để thống nhất data-test. yield chia setup và teardown. finally đảm bảo dispose context hoặc cleanup state khi test kết thúc lỗi.”

Ví dụ fixture `api_context` tạo request context → yield cho test → finally dispose. Dùng `return` thay yield mà không có cơ chế teardown khác sẽ không chạy phần dọn sau đó.

**Nếu hỏi sâu:** Session fixture không nên phụ thuộc trực tiếp fixture function vì tuổi thọ ngắn hơn, dễ ScopeMismatch. Cleanup tài nguyên local không đồng nghĩa backend đã xóa mọi tài khoản test; repo tạo tài khoản riêng và dọn context/state, không nhận đã triển khai API xóa user nếu source chưa có.

### Câu 46. Vì sao test sửa giỏ/hồ sơ phải dùng user mới? Context mới có đủ không?

**Trả lời mẫu:** “Context mới cách ly cookie/storage của browser, nhưng nếu cùng đăng nhập một user thì dữ liệu giỏ/hồ sơ lưu ở server vẫn có thể bị dùng chung. Vì vậy ca ghi tạo private user qua API, rồi context riêng để thao tác.”

`user_factory` mỗi lần gọi đăng ký một user; `mutable_user` dành cho một test; `mutable_context_factory` mỗi lần tạo cả user/token/context mới. Session user chỉ dùng đọc theo quy ước. Không dùng tài khoản mẫu của cả lớp để ghi dữ liệu hoặc thử password sai.

**Tình huống:** Hai worker cùng đổi profile trên một user vẫn race dù hai browser khác nhau. Cách ly phải xét **server identity + browser state + output file**, không chỉ tab.

### Câu 47. Vì sao mật khẩu ngẫu nhiên, email duy nhất và secrets thay vì random đơn giản?

Source: [api_support.py](../api_support.py).

**Trả lời mẫu:** “Toolshop có kiểm mật khẩu yếu/từng bị lộ; mật khẩu ví dụ cố định có thể bị từ chối. register_user tạo email bằng token_hex và mật khẩu có tiền tố đủ nhóm ký tự cộng token_urlsafe. secrets phù hợp tạo giá trị khó đoán.”

`User.password = field(repr=False)` tránh lộ mật khẩu khi repr dataclass; `remember_secret` hỗ trợ redaction. Không in payload/token để demo. Không nói xác suất trùng bằng 0 tuyệt đối; giá trị ngẫu nhiên dài làm xác suất rất nhỏ và tránh đụng dữ liệu lớp.

**Nếu hỏi:** Tên `QA Vu` hay tiền tố email `qa-vu-` là fixture do Vũ triển khai và được Phan tái sử dụng; nó không xác định ai thực hiện mỗi test.

### Câu 48. Storage state lưu gì? Vì sao BUGGY cần sessionStorage riêng?

**Trả lời mẫu:** “Repo lưu state từ context đã xác thực để các test đọc tái sử dụng đăng nhập. PROD dùng localStorage; BUGGY dùng sessionStorage nên helper lưu thêm session-state.json và add_init_script khôi phục đúng origin trước app chạy.”

`context.storage_state(...)` không tự lưu sessionStorage. `AuthState` giữ Settings và đường dẫn hai file tạm; `validate` từ chối state thuộc môi trường khác; `cleanup` xóa hai file. Không commit state vì có thể chứa thông tin cho phép đăng nhập.

Nguồn đối chiếu: [Playwright authentication](https://playwright.dev/python/docs/auth). Khi nói về version mới có tùy chọn state khác, vẫn giải thích đúng những gì source repo đang bật, không khẳng định đã bật tính năng không có trong code.

### Câu 49. Nhóm đăng nhập một lần bằng UI hay bằng API? Có kiểm UI login không?

**Trả lời mẫu:** “Auth reuse hiện lấy token qua API, đưa vào storage đúng môi trường, mở /account để xác nhận My account rồi chụp state từ context đã khởi tạo. Các test LoginPage riêng vẫn kiểm đăng nhập bằng giao diện; ca product→cart của em cũng login UI với user riêng.”

`capture_auth_state` không click form login cho mỗi lần reuse; không nói tất cả fixture đều đăng nhập UI một lần. `authenticate_context` dùng init script; origin guard ngăn ghi token vào trang ngoài. Cơ chế token đã được đối chiếu với hành vi login thật của ứng dụng.

### Câu 50. Browser, BrowserContext và Page khác nhau ra sao?

**Trả lời mẫu:** “Browser là instance trình duyệt; context là phiên cách ly cookie/storage; page là tab trong context. Mở hai Page cùng context không tương đương hai người dùng độc lập. Muốn hai user tách biệt thì tạo context riêng và credential riêng.”

Test `test_auth_new_context_restores_session_without_shared_storage` tạo hai context từ cùng state gốc, xóa storage/đóng một context rồi reload context còn lại. Đây là chứng minh cách ly browser storage; riêng test giỏ cần hai user vì dữ liệu giỏ có thể nằm server.

### Câu 51. localStorage, sessionStorage, cookie, token và origin khác nhau thế nào?

**Trả lời mẫu:** “localStorage là kho key/value theo origin tồn tại qua phiên tab; sessionStorage có phạm vi phiên tab. Cookie có cơ chế được browser gửi theo domain/path và thuộc tính bảo mật. Token là credential dạng chuỗi, không phải một loại storage.”

Origin là `scheme + host + port`; HTTP/HTTPS hoặc port khác là origin khác. Bearer nghĩa ai giữ token có thể dùng theo quyền của token, nên không public. Token lưu localStorage/sessionStorage trong Toolshop được frontend đọc rồi dùng cho API; không phải cứ set storage là browser tự gắn Authorization cho mọi request.

**Liên hệ:** `storage_script` chỉ set dữ liệu nếu `window.location.origin` đúng UI cấu hình, tránh token theo popup GitHub.

### Câu 52. Fixture page và new_context có liên quan trace như thế nào?

**Trả lời mẫu:** “Repo ưu tiên tạo context qua fixture plugin new_context để plugin quản lý vòng đời và artifact. Context được tạo thủ công bằng browser.new_context ngoài đường đi plugin có thể cần tracing/cleanup riêng; không mặc nhiên nhận cùng bộ CLI artifact.”

`authenticated_context_factory` và `mutable_context_factory` gọi `new_context`; `capture_auth_state` tự tạo context ngắn hạn rồi finally close vì nó là bước chuẩn bị state, không phải context test nghiệp vụ.

**Nếu hỏi:** Nhiều context trong một test có thể tạo nhiều trace. Đó là lý do có 31 trace ZIP nhưng chỉ 19 node BUGGY fail, không phải validator đếm sai chỉ vì trace nhiều hơn số test.

### Câu 53. Marker dùng để làm gì? Strict markers/config có lợi gì?

**Trả lời mẫu:** “Marker giúp chọn nhóm chạy như smoke, regression, api, ui, route, bdd. Strict markers báo lỗi khi viết sai nhãn; strict config báo lỗi tùy chọn không hợp lệ, tránh tưởng đã cấu hình nhưng thực ra bị bỏ qua.”

`pytestmark = [pytest.mark.ui, pytest.mark.regression]` áp dụng cả module. `@pytest.mark.smoke` áp dụng test cụ thể. Smoke là kiểm nhanh đại diện, regression kiểm lại toàn bộ phạm vi được chọn.

Lệnh ví dụ: `python -m pytest -m smoke --browser chromium -q`, `python -m pytest -m "api or bdd" -q`. Biểu thức chọn marker không đổi nội dung assertion.

### Câu 54. Vì sao test phải độc lập, và làm sao chứng minh?

**Trả lời mẫu:** “Test không nên phụ thuộc thứ tự hoặc state do test khác tạo. Repo dùng context/page riêng, private user cho ca ghi, auth state có ràng buộc môi trường, output riêng và fixture teardown. Các ca kiểm tra probe storage, hai user/token và hai giỏ là bằng chứng độc lập cụ thể.”

Nếu một test chỉ pass sau khi chạy test login trước, đó là phụ thuộc ẩn. Chạy riêng node, đổi thứ tự hoặc chạy xdist có thể bộc lộ; tuy nhiên một lần pass xdist không chứng minh tuyệt đối mọi race đã bị loại bỏ.

**Kiến thức:** Isolation giảm cascading failure — lỗi một test kéo theo test khác. Không dùng test order để “sửa” cách ly.

### Câu 55. Phan cần hiểu gì về Cart/Login/Contact/Account của Vũ?

**Trả lời mẫu:** “Em không nhận là tác giả các trang đó, nhưng hiểu hợp đồng để tích hợp. LoginPage mở form/login và trả locator trạng thái; CartPage đọc quantity/tiền và thao tác từng dòng; ContactPage điền form/file; AccountPage sửa rồi lưu/reload profile.”

| Phần Vũ phụ trách | Điểm Phan phải giải thích được | Yêu cầu đề liên quan |
|---|---|---|
| Login và JSON invalid | User riêng; không dùng tài khoản mẫu để thử sai; xác nhận validation và identity | Auth, data-driven |
| CartPage | `open_cart` đi /checkout; `get_cart_items` trả CartItem; Decimal và chờ node total thay đổi | Giỏ và tích hợp BDD |
| Contact | Chọn subject, upload file **0 byte**, kiểm phản hồi thực; file rỗng không phải thiếu file | Upload bắt buộc |
| Account | Context/user riêng; Save rồi reload và GET me để kiểm lưu bền vững | Ghi dữ liệu/cách ly |
| Route block | Hủy image nhưng catalogue/search/detail vẫn hoạt động | Route bắt buộc |
| BDD quantity | Outline Examples 2/3 và giá trị giỏ đúng | BDD nhóm |

Nếu giảng viên chọn source Vũ để hỏi hiểu biết chung, giải thích giao diện và luồng dữ liệu. Nếu hỏi tác giả, chỉ Git thực tế, không trả lời thay Vũ về quyết định chưa biết.


## 4. Git, CI/CD, Docker, parallel, retry và artifact

### Câu 56. Git khác GitHub? Commit, branch, merge và PR là gì?

**Trả lời mẫu:** “Git quản lý phiên bản bằng commit; GitHub lưu repo từ xa, hỗ trợ PR, review, issue và Actions. Branch là tên tham chiếu đến một nhánh phát triển; commit là mốc thay đổi; merge tích hợp lịch sử; PR là đề nghị review trước khi đưa code vào nhánh đích.”

Trong nhóm, mỗi người làm nhánh riêng, commit/push rồi PR có mô tả, CI và ảnh thật; người còn lại review. Hai người có vai trò ngang nhau. Không coi mở PR hoặc đóng issue là bằng chứng code đã chạy.

**Nếu hỏi:** GitHub issue dùng theo dõi công việc, không phải branch. Đóng PR chưa chắc đã merge; phải xem merged state/merge commit. Đây là lý do nhóm từng cần đối chiếu lại issue sau merge.

### Câu 57. Branch protection bảo vệ gì? Nhóm xác minh được tới đâu?

**Trả lời mẫu:** “main được bảo vệ để thay đổi đi qua PR và review, với các required checks PROD. API tài khoản Write xác minh main protected và ba check; Phan đã xác nhận Vũ bật yêu cầu PR và ít nhất một approval. Em không nói đã tự đọc toàn bộ cấu hình admin khi API không trả quyền đó.”

Bằng chứng: [issue #42](https://github.com/lethanhvu005/automation_testing/issues/42), [PR workflow](PR_WORKFLOW.md). Required status check và approval là hai điều kiện khác nhau. BUGGY non-blocking không được dùng để thay ba PROD checks bắt buộc.

### Câu 58. CI có trigger nào và job nào? fail-fast: false nghĩa gì?

Source: [ci.yml](../.github/workflows/ci.yml).

**Trả lời mẫu:** “Workflow chạy khi push main, pull_request và workflow_dispatch. PROD là matrix ba browser trên ubuntu-latest, mỗi job dựng stack riêng rồi chạy full suite. BUGGY là job Chromium riêng, cùng bộ test, chỉ đổi env/fixture.”

`fail-fast: false` giữ các job browser còn lại chạy dù một browser thất bại, để thu đủ chẩn đoán; không biến job lỗi thành pass. `concurrency.cancel-in-progress` hủy lượt cũ cùng group khi có lượt mới; không phải retry test. `timeout-minutes: 25` giới hạn job, khác timeout một assertion.

### Câu 59. Vì sao CI chạy Docker, còn máy cá nhân có thể chạy site công khai?

**Trả lời mẫu:** “Theo đề, site công khai có thể chặn browser từ runner GitHub bằng Cloudflare. CI dựng Toolshop private trong runner bằng Docker, seed dữ liệu rồi test localhost. Máy cá nhân có thể dùng PROD/BUGGY public để khảo sát.”

Cổng UI `4200` và API `8091` được đặt trong env của workflow; test vẫn nhận BASE_URL/API_URL từ cấu hình, không hard-code host trong POM. `SPRINT=sprint5` hoặc `sprint5-with-bugs` chọn biến thể ứng dụng; project name có browser/run id/attempt để cách ly.

**Giới hạn:** Cấu hình container giống nhau giúp tái lập, không đồng nghĩa mọi điều kiện dữ liệu/phiên bản site public đều y hệt. Nếu báo kết quả Docker, phải nói đúng môi trường Docker.

### Câu 60. Vì sao pin dependencies, playwright install --with-deps và setup Python?

**Trả lời mẫu:** “requirements pin phiên bản thư viện để giảm khác biệt giữa máy. setup-python chọn Python 3.12; pip cài dependency; playwright install --with-deps cài browser và thư viện hệ điều hành cần trên Ubuntu.”

`pytest-playwright` cung cấp fixture/CLI cho pytest; `playwright` là thư viện automation. `pytest-html` tạo report; `pytest-bdd` cho Gherkin steps; `xdist` chạy song song; `rerunfailures` được cài nhưng policy repo tắt rerun trực tiếp trong pytest.

**Nếu hỏi:** Pin package không khóa toàn bộ thế giới: base image/OS/network vẫn có thể thay đổi. Caching pip giúp nhanh cài đặt, không phải tái sử dụng kết quả test.

### Câu 61. xdist chạy thế nào? Vì sao chỉ 1–2 worker trong CI?

**Trả lời mẫu:** “Runner gọi pytest -n 2 --dist=load để chia node cho hai worker process. Giới hạn 1–2 worker tránh gây quá tải CPU/RAM/API và race dữ liệu; ba browser đã là ba job matrix chạy riêng.”

`--max-worker-restart=0` không tự khởi động lại worker chết để che sự cố. Session fixture của mỗi worker riêng; user ngẫu nhiên/output quản lý theo attempt giảm đụng nhau. Đây là chạy nhiều test song song, khác ba browser matrix và khác việc đặt nhiều tab cùng một test.

**Nếu hỏi -n auto:** Có thể dùng để khảo sát tài nguyên local nhưng không phải mặc định CI của repo; tăng worker không luôn giảm thời gian khi server hoặc CPU đã bão hòa.

### Câu 62. Retry/rerun hiện tại có thật sự bật không? Tại sao lần retry pass vẫn exit 7?

Source: [run_regression.py](../tools/run_regression.py), [ci_report.py](../tools/ci_report.py), [policy](ISSUES_55_56.md).

**Trả lời mẫu:** “pytest-rerunfailures có cài trong CI nhưng runner truyền --reruns=0 --force-reruns=0. Repo không rerun assertion trong cùng process. PROD chỉ thử thêm tối đa một lần các node lỗi transport đủ điều kiện ở pha call, bằng process pytest mới và output attempt riêng. Phục hồi vẫn trả exit 7 để không che flaky. BUGGY không retry.”

| Điều kiện trong code | Hệ quả |
|---|---|
| Environment không phải prod hoặc exit code lần đầu khác 1 | Không chọn retry node |
| Failure ở call, không có AssertionError, có chuỗi transport đã biết | Được phân loại transport để xem xét retry |
| Timeout/assertion nghiệp vụ không thuộc bộ điều kiện trên | Không tự retry |
| Lần hai pass và lần đầu không có lỗi ổn định khác | Runner trả **7** |
| Vẫn có lỗi ổn định hoặc retry thất bại | Giữ trạng thái lỗi theo logic runner |
| BUGGY fail assertion đúng mục tiêu | Một attempt; không rerun để làm xanh |

**Điểm phải nói chính xác:** 7 là exit code **quy ước của runner nhóm**, không phải mô tả một exit code chuẩn của pytest. Bộ nhận diện dựa trên chuỗi lỗi có giới hạn, không phát hiện được mọi lỗi mạng và không retry setup/teardown. Giải thích trung thực policy khi giảng viên hỏi Mục 3.11.

### Câu 63. Runner gọi pytest bằng gì và giữ bằng chứng từng attempt ra sao?

**Trả lời mẫu:** “Runner dùng sys.executable để chạy đúng Python môi trường hiện tại, subprocess.run gọi pytest với full suite hoặc node retry. Mỗi attempt có report.html, junit.xml, outcomes.json và artifacts; summary.json ghi exit code và retry nodes.”

```text
test-results/<output-moi>/
  summary.json
  artifact-index.json
  attempt-1/
    report.html
    junit.xml
    outcomes.json
    artifacts/
  attempt-2/              # chỉ có nếu thật sự retry
```

`pytest_command` bật `--tracing=retain-on-failure`, `--screenshot=only-on-failure`, `--self-contained-html` và `-p tools.ci_report`. `PYTEST_ADDOPTS=''` hạn chế tùy chọn ngoài môi trường làm đổi policy; pytest.ini vẫn được đọc.

Runner từ chối output đã tồn tại và output ngoài `test-results`; không ghi đè bằng chứng cũ. `pytest.ini` dùng output mặc định `test-results/playwright-default` để lệnh pytest trực tiếp chỉ dọn thư mục con của nó. CI truyền output riêng nên override mặc định này.

### Câu 64. HTML, screenshot, trace, JUnit và artifact khác nhau thế nào?

**Trả lời mẫu:** “HTML là báo cáo người đọc; screenshot là một ảnh trạng thái; trace là bản ghi action/DOM/network để điều tra theo thời điểm; JUnit XML dùng cho máy đọc kết quả; artifact là gói lưu các đầu ra của job.”

`--self-contained-html` giúp nhúng tài nguyên báo cáo; trace ZIP vẫn là file riêng có liên kết tương đối, phải giữ nguyên cây khi giải nén. Full-page screenshot giúp thấy control và card giá ở dưới viewport. Trace retain-on-failure có thể được ghi trong lúc chạy rồi chỉ giữ khi lỗi; không hiểu là chỉ bắt đầu thu sau khi lỗi.

Workflow upload `if: always()`, tên khác từng browser/run và retention **5 ngày**. Upload always là bước vẫn được lên lịch sau lỗi trước đó trong điều kiện runner còn hoạt động; không đảm bảo có file nếu startup chưa tạo report. Có artifact không đồng nghĩa test pass.

### Câu 65. verify_artifacts.py của Phan kiểm gì? Từng phần làm gì?

Source: [verify_artifacts.py](../tools/verify_artifacts.py).

**Trả lời mẫu:** “Validator kiểm bundle có thể mang sang máy khác để xem. Nó đọc summary, parse dữ liệu pytest-html và JUnit, đối chiếu exit code, kiểm trace link tương đối trong output, ảnh PNG nhúng và ZIP trace không hỏng. Sau đó ghi artifact-index.json có environment/browser/source/run.”

| Thành phần | Giải thích code |
|---|---|
| `require(condition, message)` | Ném ValueError nếu điều kiện cấu trúc bundle không đạt; là tool validation, không nằm trong POM |
| `ReportData(HTMLParser)` | Đọc `data-jsonblob` thành JSON, phát hiện CSS/JS tham chiếu ngoài |
| `summary['environment']/['browser']` | Tránh gắn nhầm report với môi trường/browser cần nghiệm thu |
| JUnit `testsuite` | Tổng hợp tests/failures/errors/skipped để ghi index |
| `outcomes['exit_code']` đối chiếu summary | Bảo đảm status attempt được ghi nhất quán |
| `urlsplit`/`unquote`/`resolve`/`is_relative_to` | Từ chối trace link tuyệt đối hoặc thoát cây thư mục, kiểm file tồn tại |
| `base64.b64decode(..., validate=True)` và PNG signature | Ảnh nhúng có dữ liệu PNG hợp lệ ở mức kiểm tra hiện tại |
| `archive.testzip()` | Kiểm CRC/cấu trúc ZIP không hỏng |
| File `.trace` đọc từng dòng JSON | Có event stream có thể parse |
| `glob('artifacts/**/trace*.zip')` | Không bỏ sót trace nhiều context như trace-1/trace-2 |
| `artifact-index.json` | Ghi kết quả kiểm bundle để review, không thay pytest report |

**Giới hạn:** Tool không chứng minh mọi assertion đúng, không tự mở Trace Viewer, không hiểu mọi nội dung ảnh, không bảo đảm không còn secret trong mọi byte. JUnit được tổng hợp ghi index; không nhận tool đã so từng testcase HTML với từng testcase JUnit nếu code chưa làm vậy.

### Câu 66. Vì sao cần redaction? Nhóm bảo vệ token và state thế nào?

Source: [report_security.py](../report_security.py), hook trong [conftest.py](../conftest.py).

**Trả lời mẫu:** “Test tạo credential thật nên traceback/trace có thể lộ password, Authorization hoặc cookie. Repo không commit .env/state/report, ẩn repr password, ghi nhớ secret trong process và redaction text/JSON/header/cookie trước công bố trace.”

Hook `pytest_runtest_makereport` dạng wrapper chạy quanh quá trình tạo report để xử lý sau khi plugin gắn artifact. `redact_trace` đọc ZIP, xử lý JSON/JSONL/base64 payload theo quy tắc, giữ cấu trúc trace; dữ liệu binary không bị sửa như text. Nếu sanitization lỗi, hook xóa trace chưa sạch và đánh failed thay vì đưa trace đó lên.

**Giới hạn:** Không có kiểm tra nào cho phép khẳng định mọi secret trong mọi định dạng đã được phát hiện. Screenshot vẫn cần người xem trước chia sẻ; token ngẫu nhiên riêng không có nghĩa an toàn để công khai. Phần này là hiểu biết tích hợp; không nhận toàn bộ redaction là Phan tự thiết kế.

## 5. BUGGY, tư duy kiểm thử và câu hỏi tình huống

### Câu 67. Test case, suite, assertion và regression khác nhau thế nào?

**Trả lời mẫu:** “Test case là một tình huống có input/bước/expected; suite là tập các ca; assertion kiểm expected so với actual; regression là chạy lại để phát hiện chức năng bị hỏng sau thay đổi.”

Trong repo, case search missing là một biến thể kiểm trạng thái rỗng; full suite 92 node là phạm vi regression. Smoke 7 node chỉ kiểm nhanh đại diện, không thay full regression. Test pass chứng minh các điều kiện đã assert trong lượt đó, không chứng minh ứng dụng không còn bug.

**Kiến thức:** Positive test kiểm input/hành vi hợp lệ; negative test kiểm xử lý lỗi như register {} hoặc login thiếu dữ liệu. End-to-end đi qua nhiều thành phần thực; API contract và kiểm helper ở mức khác, không nên đánh đồng.

### Câu 68. Một lỗi được tính trên BUGGY cần những bằng chứng gì?

**Trả lời mẫu:** “Cùng test/expected phải pass trên PROD, fail trên BUGGY; trace hoặc screenshot chứng minh hành vi sai. Báo cáo có mã lỗi, chức năng, bước tái hiện, expected/actual và test phát hiện. Lỗi test hoặc khác cấu hình không được tính.”

Không nhân số bug theo số Examples fail. Nhóm đang ghi **11 nhóm hành vi / 19 node fail**; việc gộp dựa trên hành vi quan sát, chưa kết luận cùng root cause trong code ứng dụng khi chưa điều tra source ứng dụng.

**Nếu hỏi điểm nhóm:** Đề quy định từ năm lỗi thật trở lên đạt mức tối đa của tiêu chí regression BUGGY; 11 nhóm là bằng chứng vượt ngưỡng số lượng, nhưng **giảng viên vẫn đánh giá tính hợp lệ**, không tự hứa điểm.

### Câu 69. Trình bày năm lỗi catalogue/product mà Phan giải thích được ngay.

Source đầy đủ: [BUG_REPORT](BUG_REPORT.md).

| Mã | Bước tái hiện chính | Expected | Actual BUGGY | Assertion/bằng chứng |
|---|---|---|---|---|
| CAT-BUG-01 | Search keyword lạ hoặc mock catalogue rỗng | Zero card và empty message | Zero card nhưng thiếu message | `expect(home.no_results).to_have_text(...)`; [ảnh](screenshots/issue47/01-search-empty.png) |
| CAT-BUG-02 | Chọn nhãn Price (Low - High) | Giá tăng dần | Dãy giá không tăng | `prices == sorted(prices)`; [ảnh](screenshots/issue47/02-sort-price.png) |
| CAT-BUG-03 | Di chuyển slider đến 10/20 | ARIA đúng và mọi giá trong khoảng | ARIA đúng nhưng có giá ngoài khoảng | `all(10 <= price <= 20)` bằng Decimal; [ảnh](screenshots/issue47/03-slider-price.png) |
| PRODUCT-BUG-01 | Set quantity 2 rồi increase | Input thành 3 | Vẫn 2 | `expect(...).to_have_value('3')`; [ảnh](screenshots/issue47/04-product-quantity.png) |
| PRODUCT-BUG-02 | Private user Add 2 | Toast success, badge 2 | Toast lỗi dù badge tăng | `expect(notification).to_have_text(...)`; [ảnh](screenshots/issue47/05-product-toast.png) |

**Cách nói khi được chọn một bug:** “Em sẽ mở đúng test, chỉ assertion fail, đối chiếu ảnh/trace, chỉ kết quả PROD cùng source, rồi nói phần nào chưa thực thi sau điểm fail.” Không cần học thuộc giá cụ thể tại một lần seed.

### Câu 70. Vì sao 19 fail chỉ là 11 nhóm? Các nhóm còn lại là gì?

**Trả lời mẫu:** “Ba case login thiếu field cùng nhóm validation. Sáu node gồm Cart/BDD cùng thấy subtotal bằng 0. Search empty và mock empty cùng nhóm thiếu thông báo. Em gộp theo hành vi thay vì đếm mỗi node là một bug.”

Ngoài năm nhóm catalogue/product: LOGIN-BUG-01 sai danh tính menu (1 node), LOGIN-BUG-02 thiếu required validation (3), CART-BUG-01 subtotal 0 (6), CART-BUG-02 xóa không mất dòng (1), CONTACT-BUG-01 đã chọn subject vẫn báo required (1), ACCOUNT-BUG-01 Save trả 404 (1). Cùng năm nhóm của Phan (6 node vì empty có 2) tạo **19 node/11 nhóm**.

API hiện có 9 node pass ở cả hai môi trường; không khai thêm bug API chỉ để tăng số lượng.

### Câu 71. BUGGY khác PROD ở đâu là cấu hình, đâu mới là lỗi?

**Trả lời mẫu:** “/# route, token sessionStorage, schema address cũ, ID số/chuỗi, dữ liệu/brand khác nhau và cách request GET/QUERY là khác môi trường đã biết. Chúng được xử lý bằng config/helper/fixture. Expected tìm kiếm đúng, giá sort tăng, subtotal đúng vẫn giữ nguyên.”

BUGGY không có API carts như PROD; test thao tác giỏ qua UI/POM, không yêu cầu endpoint không tồn tại. Không viết `if buggy: expect(subtotal).to_be(0)` hoặc đổi expected để chấp nhận lỗi. Helper có thể thích nghi cách kết nối, không thay định nghĩa hành vi đúng.

### Câu 72. Workflow xanh trong khi BUGGY đỏ có mâu thuẫn không?

**Trả lời mẫu:** “Không. BUGGY dùng continue-on-error: true để lưu lỗi đúng mục tiêu mà không chặn workflow; job outcome có thể failure trong workflow success. Ba job PROD phải thật sự success và chạy đủ suite.”

Khi trình bày, mở từng job và report: PROD 92 passed từng browser; BUGGY 73 passed/19 failed. Không chỉ trỏ badge xanh rồi nói mọi test pass. CI upload/validator success chứng minh đầu ra được đóng gói, không biến lỗi sản phẩm thành success.

### Câu 73. Phân biệt product bug, lỗi test, lỗi môi trường và flaky bằng cách nào?

**Trả lời mẫu:** “Em đọc step fail, actual response/DOM và trace, kiểm cấu hình đúng môi trường, tái hiện cùng điều kiện và đối chiếu PROD. Kết luận theo bằng chứng, không chỉ tên exception.”

| Tình huống | Phân loại ban đầu và bước tiếp |
|---|---|
| Slider đã 10/20, DOM có giá ngoài khoảng, PROD đúng | Bằng chứng bug lọc giá |
| Wrong BASE_URL/ROUTE_PREFIX nên chưa vào đúng trang | Lỗi cấu hình; sửa setup, không tính bug sản phẩm |
| Locator không còn match vì test chọn nhầm element | Lỗi test/locator; khảo sát DOM và sửa test đúng ý định |
| Cloudflare/connection reset/site down có log | Lỗi hạ tầng/môi trường; lưu bằng chứng, không tính như assertion bug |
| Cùng code/input nhưng lúc pass lúc fail | Dấu hiệu flaky; tìm race, shared data hoặc thời điểm render |
| API trả 200 nhưng sort sai | Status thành công không đủ; kiểm expected nghiệp vụ |

Flaky không tự đồng nghĩa lỗi của nhóm: có thể do site công khai gián đoạn, phải có log/trace để phân biệt. Retry không thay điều tra nguyên nhân.

### Câu 74. Nếu tất cả test cũng xanh trên BUGGY thì phải làm gì?

**Trả lời mẫu:** “Em kiểm suite có thật sự chạy đúng BUGGY và đủ node, rồi xem assertion có quá lỏng hoặc bỏ sót hành vi lỗi. Siết oracle theo yêu cầu, như đúng thứ tự giá, đúng khoảng slider, đúng subtotal; không viết assert fail cố ý hay thêm ca chỉ cho đủ số.”

Mutation ở mức ý tưởng: nếu sort trả giảm dần mà test vẫn pass, oracle quá lỏng. Đối chiếu test lành trên PROD để không biến thay đổi thành test sai. Không dùng `xfail`/`skip` hàng loạt để làm báo cáo xanh khi đề cần chứng minh lỗi thật.


## 6. Đọc Python, debug và trách nhiệm cá nhân

### Câu 75. Những cú pháp Python nào trong code Phan cần giải thích ngay?

**Trả lời mẫu:** “Em phải đọc được cú pháp trước khi giải thích thư viện. Ví dụ callable truyền vào _update, context manager bắt response, dataclass giữ snapshot và comprehension lấy giá.”

| Cú pháp có trong repo | Giải thích đúng và ví dụ liên quan |
|---|---|
| `self` | Instance hiện tại; `self.page` thuộc object POM đang dùng |
| `super().__init__(...)` | Khởi tạo phần BasePage để trang con có page/base_url/prefix |
| Type hint `str \| int`, `list[ProductSummary]`, `Self` | Mô tả kiểu, giúp đọc và tooling; không tự kiểm kiểu lúc chạy |
| `isinstance` so với `type(x) is int` | isinstance cho kế thừa; bool là subtype int nên cần loại nếu field là số nguyên thật |
| `@dataclass(frozen=True)` | Tự sinh init/repr/equality và hạn chế gán lại field |
| `@pytest.mark.parametrize` | Decorator mở rộng dữ liệu thành nhiều node |
| `lambda: ...` | Hàm ngắn không tham số, trì hoãn action đến bên trong expect_response |
| `Callable[[], object]` | Kiểu hàm không nhận tham số; _update không dùng giá trị action trả về |
| `with ... as event` | Context manager; thiết lập chờ trước action, lấy kết quả qua event |
| `try/finally` | Cleanup luôn khi rời try; không nuốt exception và không bảo đảm code sau finally được chạy |
| `yield` trong fixture | Trả tài nguyên cho test rồi tiếp tục teardown sau khi test kết thúc |
| List/set comprehension | Tạo danh sách giá hoặc tập available_ids từ dữ liệu hiện tại |
| `all(...)` | Mọi phần tử phải đúng; rỗng trả True nên cần kiểm nonempty |
| `next(generator, None)` | Lấy phần tử đầu phù hợp, không có thì None |
| `zip(..., strict=True)` | Ghép theo vị trí và báo lệch độ dài |
| `dict(..., **mapping)` | Gộp field; dùng mapping với key như 'from' là từ khóa Python |
| `.get(key, default)` | Đọc field tùy chọn với fallback; không phải xác nhận backend có field |
| `re.escape`, `^...$` | Escape dữ liệu làm regex và ràng buộc match toàn tên |
| `Decimal(str(number))` | Tạo số thập phân từ biểu diễn chuỗi của số |
| `Path(__file__).parents[2]` | Tính root từ vị trí module, không phụ thuộc cwd người gọi |
| `raise ValueError/RuntimeError` | Báo input sai hoặc thao tác/hợp đồng helper lỗi; không thay assertion nghiệp vụ |
| `assert ... , message` | Điều kiện test phải đúng; pytest hiển thị thông tin khi fail |
| `if __name__ == '__main__'` | Cho tool có thể chạy trực tiếp mà không tự chạy main khi import |
| `subprocess.run([...])` | Gọi chương trình bằng danh sách đối số; không cần ghép một chuỗi shell |
| `__tracebackhide__` | Gợi ý pytest ẩn frame; không phải cơ chế bảo mật toàn diện |

**Tự luyện:** Lấy một function bất kỳ, nói rõ kiểu từng biến, thời điểm hàm được gọi, state thay đổi ở đâu và exception nào có thể xảy ra. Nếu chưa giải thích được cú pháp thì quay lại source trước khi học thuộc câu trả lời nghiệp vụ.

### Câu 76. Oracle, mock và dữ liệu động có thể làm test “tự xác nhận” sai không?

**Trả lời mẫu:** “Có. Nếu expected lấy từ cùng nguồn sai như actual thì test có thể vẫn pass. Repo dùng API snapshot để kiểm nhất quán UI/detail, nhưng có thêm oracle độc lập cho hành vi: tên chứa keyword, dãy giá tăng, giá trong khoảng và subtotal = đơn giá × quantity.”

Mock response rỗng là input chủ động; expected message là hợp đồng UI, không lấy từ mock để so với chính nó. Dữ liệu động giảm phụ thuộc seed, nhưng vẫn cần điều kiện phù hợp và assertion đủ chặt. So ID/tên/giá card với detail chỉ chứng minh nhất quán giữa hai bước, chưa chứng minh giá thương mại “đúng ngoài đời”.

### Câu 77. Khi demo lỗi, em có sửa assertion theo BUGGY hoặc xóa test không?

**Trả lời mẫu:** “Không. Em giữ expected nghiệp vụ, chỉ đổi env/fixture để kết nối đúng hệ thống. Nếu test viết sai, sửa có bằng chứng, review và chạy lại PROD/BUGGY. Nếu chỉ muốn minh họa một ca thì chọn node bằng CLI, không sửa nội dung test.”

Không đổi password tài khoản chung, không in token, không commit state để “tiện demo”, không dùng sleep để che race. Tải tệp xuống là điểm cộng theo đề, không phải phần nhóm bắt buộc còn thiếu; không nhận nhóm đã có test download khi source không có.

### Câu 78. Nếu giảng viên chọn ngẫu nhiên một đoạn trong commit của em, trả lời theo khung nào?

**Trả lời mẫu:** “Em xác định đây là POM/test/fixture/tool; nêu mục tiêu và caller; giải thích input, từng bước quan trọng và output; chỉ điều kiện fail; giải thích lựa chọn thiết kế; chỉ test hoặc bằng chứng bảo vệ lựa chọn.”

Dùng Git để mở chính xác:

```powershell
git log --author=PhanHoang12 --oneline
git log --oneline -- pages/home_page.py
git blame -- pages/home_page.py
git show 2d9e4ec -- tests/ui/test_network_mock.py
git show 436ba57 -- tools/verify_artifacts.py
```

`git log --author` không thay `blame` khi file có nhiều tác giả; dòng bị sửa sau có thể mang tác giả khác. Dùng `git show <commit>:<path>` để đọc trạng thái file tại commit cũ nếu cần.

**Khung 60–90 giây:** “Đoạn này làm X. Nó được Y gọi với input Z. Đầu tiên…, sau đó…, kết quả trả về…. Nó chờ điều kiện A để tránh race, nhưng business expected B nằm trong test. Em chọn cách này vì…. Giới hạn của nó là…. Bằng chứng em mở được là….”

### Câu 79. Có AI hỗ trợ thì trả lời thế nào?

**Trả lời mẫu:** “Em có dùng Codex hỗ trợ phân tích đề, khảo sát và triển khai phần được phân công, rà soát test/artifact, viết tài liệu và chuẩn bị vấn đáp. Nhóm ghi rõ trong README, tự review chéo và kiểm chứng kết quả thật. Em chịu trách nhiệm hiểu code đứng tên mình và giải thích lý do chọn từng bước.”

Không trả lời “AI viết nên em không biết”. Cũng không nhận tự tay viết toàn bộ source nếu thực tế có hỗ trợ. Khi không nhớ một chi tiết, mở code kiểm tra và giải thích điều biết chắc, không đoán phiên bản/timeout hoặc bịa kết quả.

**Ví dụ hỏi sâu:** “Tại sao AI chọn locator này?” Trả lời bằng DOM và lựa chọn thật: data-test ổn định; role/name có nghĩa; CSS fallback cần scope legacy đã có contract test. Nhãn “AI đề xuất” không phải lý do kỹ thuật.

### Câu 80. Nếu test bỗng fail ngay trước bảo vệ, em điều tra theo quy trình nào?

**Trả lời mẫu:** “Em xác nhận commit/env/browser/lệnh chạy và node fail, đọc setup–call–teardown cùng assertion, mở HTML/trace rồi đối chiếu network/DOM. Em kiểm private user và dữ liệu tiền điều kiện, tái hiện đúng node trong output mới. Chỉ sửa khi xác định nguyên nhân và vẫn giữ expected nghiệp vụ.”

Thứ tự thực hành:

1. `git status`, `git rev-parse --short HEAD`; kiểm ba env không chứa credential.
2. Xác định collection/setup lỗi hay assertion UI/API lỗi; không gọi tất cả là flaky.
3. Mở report, trace Source/Call/Network/DOM ở đúng action.
4. Kiểm host/prefix/token storage/response và dữ liệu stock.
5. Chạy riêng node theo cùng điều kiện nếu cần, output mới; lưu lần lỗi cũ.
6. Nếu hạ tầng lỗi, trình bày log/trace. Nếu test lỗi, sửa trên branch và review; nếu product bug, cập nhật báo cáo.
7. Không tăng retry, timeout hoặc bỏ assert như phản xạ đầu tiên.

## 7. Từ điển thuật ngữ theo Mục 7 của đề

Bảng này để ôn nhanh định nghĩa; các câu phía trên mới là phần giải thích sâu và liên hệ code.

| Thuật ngữ | Nghĩa ngắn gọn | Ví dụ/liên hệ repo |
|---|---|---|
| Test case (TC) | Một kịch bản có hành vi và expected cụ thể | Search keyword không tồn tại phải có empty message |
| Test suite | Tập hợp testcase | Full suite 92 node |
| Assertion | Kiểm expected so actual | `assert prices == sorted(prices)` |
| Regression testing | Kiểm lại để phát hiện thay đổi làm hỏng hành vi | Full suite PROD/BUGGY |
| Flaky test | Cùng điều kiện/code nhưng kết quả chập chờn | Race render/shared data; cần điều tra |
| Bug report | Báo cáo có steps/expected/actual/bằng chứng | CAT-BUG-03 trong BUG_REPORT |
| Hard-code | Viết cố định dữ liệu cấu hình/giá trị phụ thuộc môi trường | Host Toolshop phải lấy env |
| Environment variable | Cấu hình ngoài code | BASE_URL/API_URL/ROUTE_PREFIX |
| Locator | Cách định vị element | `get_by_test_id('quantity')` |
| Auto-wait | Đợi điều kiện thao tác phù hợp | Click control tương tác được |
| Browser | Instance trình duyệt | Chromium |
| Context | Phiên browser cách ly state | Private customer context |
| Page | Tab trong context | Page Toolshop và popup GitHub |
| Headless | Browser chạy không hiển thị cửa sổ | CI |
| Headed | Browser có cửa sổ | Demo local với `--headed` |
| Fixture | Setup/teardown dependency của test | mutable_user/api_context |
| Scope | Tuổi thọ fixture | function/session |
| Marker | Nhãn chọn test | smoke/api/route/bdd |
| Data-driven testing | Cùng logic chạy nhiều bộ input | search_cases.json |
| Storage state | Snapshot state đăng nhập hỗ trợ tái sử dụng | auth_state lưu file tạm |
| Page Object Model | Tách locator/action theo page/component | HomePage/ProductPage/Footer |
| Trace | Bản ghi hành động, DOM/network | trace-1.zip |
| Trace Viewer | Công cụ đọc trace theo timeline | `playwright show-trace` |
| API | Giao diện lập trình giữa thành phần/hệ thống | UI gọi Toolshop backend |
| Endpoint | Địa chỉ/chức năng của API | GET /products |
| Status code | Mã kết quả HTTP | 200/201/401/422 |
| Token | Credential dạng chuỗi cho xác thực | Bearer access_token |
| Route / Mocking | Can thiệp request hoặc giả response | Abort ảnh / fulfill empty catalogue |
| BDD | Mô tả hành vi bằng ngôn ngữ nghiệp vụ, có automation ánh xạ | Search→cart |
| Gherkin / Feature file | Cú pháp Feature/Given/When/Then | catalogue_checkout.feature |
| Scenario Outline / Examples | Kịch bản mẫu và các bộ dữ liệu | pliers/1, hammer/2 |
| Step definition | Hàm Python ánh xạ từng bước Gherkin | `@then(parsers.parse(...))` |
| Repository | Kho source và lịch sử phiên bản | automation_testing |
| Branch | Nhánh phát triển/tham chiếu commit | feat/46-catalogue-api-bdd-phan |
| Commit | Mốc lưu thay đổi trong Git | 2d9e4ec |
| Merge | Tích hợp các nhánh/lịch sử | #78 merge vào main |
| Pull Request | Đề nghị thay đổi để review trước merge | PR #76 |
| Branch protection | Quy tắc hạn chế thay đổi trực tiếp vào nhánh | main require PR/check/review |
| CI/CD | Tích hợp tự động; CD thường chỉ delivery/deployment | Repo có CI test, **không nhận đã triển khai production liên tục** |
| Workflow | File/quy trình automation | .github/workflows/ci.yml |
| Job | Nhóm bước chạy trong runner | PROD / firefox |
| Step | Từng thao tác trong job | Install, seed, run, validate, upload |
| Trigger | Sự kiện khởi chạy workflow | push/pull_request/workflow_dispatch |
| Runner | Máy thực thi job | ubuntu-latest |
| Matrix | Nhân job theo các cấu hình | Ba browser PROD |
| Artifact | Gói file đầu ra được lưu sau job | Report HTML/trace/JUnit |
| Retry / Rerun | Thử/chạy lại sau lỗi | Policy transport PROD tối đa một attempt thêm |
| Parallel execution | Chạy đồng thời nhiều tác vụ/test | pytest -n 2 bằng xdist |

Kiến thức bổ trợ dễ hỏi: **DOM** là cấu trúc tài liệu giao diện; **ARIA** mô tả vai trò/trạng thái truy cập; **race condition** là kết quả phụ thuộc thời điểm/thứ tự thực thi; **oracle** là quy tắc xác định đúng sai; **schema** là cấu trúc và kiểu dữ liệu; **idempotent** là thực hiện lặp vẫn đạt cùng trạng thái đích theo hợp đồng (ví dụ đặt checkbox checked), không phải mọi request POST đều idempotent.

## 8. Kịch bản trình bày 10 phút của nhóm, chia ngang nhau

Đây là gợi ý luyện tập; nhóm có thể đổi thứ tự nhưng mỗi người khoảng **5 phút**, sau đó **10 phút hỏi đáp chung** theo đề.

| Thời gian | Người trình bày | Nội dung và thao tác |
|---|---|---|
| 00:00–01:00 | Phan | Mục tiêu, POM, tổng phạm vi 92 node; mở sơ đồ README, nêu hai người ngang vai trò |
| 01:00–02:30 | Phan | Mở BasePage → HomePage._update; giải thích env/hash route/response→DOM |
| 02:30–03:30 | Phan | Mở một test sort/slider, chỉ oracle và dữ liệu động |
| 03:30–04:30 | Phan | Mở mock hoặc BDD; giải thích private user, Examples và assertion tiền |
| 04:30–05:00 | Phan | Chỉ một bug giá/quantity có đối chứng PROD và ảnh/trace |
| 05:00–06:30 | Vũ | Login/Cart/Contact/Account và private API/auth/state |
| 06:30–07:30 | Vũ | BDD quantity, block route và cách ly context/user |
| 07:30–09:00 | Vũ | CI ba browser, BUGGY non-blocking, xdist/retry/artifact; nêu trách nhiệm tích hợp hai người |
| 09:00–10:00 | Vũ | Mở CI/report, tổng hợp nhóm bug và chỉ nơi phân công/AI trong README |

Phan vẫn phải trả lời CI/retry vì có code tích hợp đứng tên; Vũ vẫn cần hiểu Home/Product được dùng trong test mình. Bảng chỉ phân chia **thời gian trình bày**, không chuyển toàn bộ trách nhiệm kỹ thuật cho người nói.

### Lời mở đầu 45–60 giây của Phan

> Em là Phan, nhóm em có Phan và Vũ, phân công ngang nhau và review chéo. Nhóm xây bộ kiểm thử Toolshop bằng Playwright, pytest và POM. Em phụ trách BasePage, catalogue, product, Footer, các test tìm kiếm/lọc/giá, cùng API, mock và BDD tìm sản phẩm đến giỏ; em cũng tham gia phần CI PROD và artifact. Ở mốc nghiệm thu, bộ test có 92 node; cả ba browser PROD đều pass, BUGGY có 19 ca fail thuộc 11 nhóm hành vi đã ghi nhận. Em sẽ đi từ cách cấu hình URL, đồng bộ response với DOM, tới assertion giá và một lỗi thật có minh chứng.

Sau lời mở đầu, mở source và chỉ code. Không dành toàn bộ 5 phút đọc số liệu/định nghĩa.

### Bộ demo nên mở sẵn, tránh thao tác lan man

1. [README](../README.md): phân công, kiến trúc, bảng testcase.
2. [HomePage](../pages/home_page.py): `_update` và `set_price_range`.
3. [Sort test](../tests/ui/test_sort.py) hoặc [slider test](../tests/ui/test_filter.py).
4. [Mock](../tests/ui/test_network_mock.py) và [BDD feature](../tests/bdd/features/catalogue_checkout.feature).
5. [CI main nghiệm thu](https://github.com/lethanhvu005/automation_testing/actions/runs/48488066472).
6. HTML artifact, một trace đang mở trong Trace Viewer localhost.
7. [BUG_REPORT](BUG_REPORT.md): CAT-BUG-02/03 và CART-BUG-01.

Artifact chỉ lưu 5 ngày. Trước ngày bảo vệ, tải artifact còn hiệu lực và kiểm xem mở được; nếu hết hạn thì chạy CI mới, dùng **run/source mới đúng thực tế**. Ảnh đã commit vẫn còn nhưng không thay toàn bộ trace ZIP.

## 9. Lệnh ôn và demo an toàn, đúng source hiện tại

Các lệnh sau là **hướng dẫn**, không phải log một lượt chạy của tài liệu. Đứng ở root repo; dùng Python của venv đã cài requirements/browser theo README. Nếu không dùng `python` của venv, thay bằng đường dẫn interpreter đúng máy.

### 9.1. Chỉ đọc source và collection

```powershell
git status --short --branch
git rev-parse --short HEAD
python -m pytest --collect-only -q
python -m pytest -m api --collect-only -q
python -m pytest -m bdd --collect-only -q
git show 2d9e4ec -- tests/api/test_products_api.py
```

Collection không thực hiện thao tác business của test. Nếu env hiện chưa đủ, nạp cấu hình đúng như README trước.

### 9.2. Chạy một ca sort trên PROD public, output mới

```powershell
$env:BASE_URL='https://practicesoftwaretesting.com'
$env:API_URL='https://api.practicesoftwaretesting.com'
$env:ROUTE_PREFIX=''
$env:PYTHONUTF8='1'
$vivaRun='viva-sort-'+[guid]::NewGuid().ToString('N')
python -m pytest tests/ui/test_sort.py --browser chromium -q --output="test-results/$vivaRun/artifacts" --tracing=retain-on-failure --screenshot=only-on-failure --html="test-results/$vivaRun/report.html" --self-contained-html
```

Dùng `--headed` nếu cần trình duyệt hiện ra trên máy cá nhân. Output mới tránh xóa bằng chứng cũ; report nằm ngoài thư mục artifacts mà plugin dọn. Chạy test API/user/BDD có thể tạo tài khoản test; không dùng credential chung để thay fixture.

### 9.3. Chạy full suite bằng runner, lần lượt từng môi trường

Giữ ba env PROD ở trên:

```powershell
$prodRun='viva-prod-'+[guid]::NewGuid().ToString('N')
python tools/run_regression.py --environment prod --workers 2 --browser chromium --output "test-results/$prodRun"
python tools/verify_artifacts.py --environment prod --browser chromium --output "test-results/$prodRun"
```

Sau đó đổi đủ ba env nếu cần đối chứng BUGGY:

```powershell
$env:BASE_URL='https://with-bugs.practicesoftwaretesting.com'
$env:API_URL='https://api-with-bugs.practicesoftwaretesting.com'
$env:ROUTE_PREFIX='/#'
$buggyRun='viva-buggy-'+[guid]::NewGuid().ToString('N')
python tools/run_regression.py --environment buggy --workers 2 --browser chromium --output "test-results/$buggyRun"
python tools/verify_artifacts.py --environment buggy --browser chromium --output "test-results/$buggyRun"
```

BUGGY trả nonzero khi có assertion fail là điều dự kiến; đọc report để xác định nguyên nhân. Số liệu public mới có thể khác mốc Docker đã nghiệm thu; luôn ghi đúng nguồn.

### 9.4. Mở HTML/trace trên máy cá nhân

Sau giải nén artifact, giữ toàn bộ cây. Thay `<thu-muc-attempt>` và `<duong-dan-trace-thuc-te>` bằng đường dẫn thật:

```powershell
python -m http.server 8876 --bind 127.0.0.1 --directory "<thu-muc-attempt>"
```

Giữ terminal server mở; vào `http://127.0.0.1:8876/report.html`. Terminal thứ hai:

```powershell
python -m playwright show-trace "<duong-dan-trace-thuc-te>"
```

Trace có thể chứa dữ liệu xác thực dù đã có redaction; dùng viewer local và không tự tải lên dịch vụ ngoài. Không dùng một file trace không cùng node/run để giải thích lỗi đang trình bày.

## 10. Bài tập luyện đọc code có đáp án

### Bài A — Đổi path thành URL tuyệt đối trong BasePage

**Hỏi:** Nếu truyền `https://example.org/auth/login` vào `BasePage.open` thì điều gì xảy ra?

**Đáp án:** `urlsplit` thấy scheme/netloc, `url_for` ném ValueError trước `page.goto`. Helper yêu cầu path tương đối để destination lấy từ cấu hình. Test `test_navigation_external_or_prefixed_path_is_rejected` kiểm không có goto. Đây không phải Playwright tự chặn toàn bộ điều hướng ngoài.

### Bài B — Bỏ assert products khỏi test search

**Hỏi:** Danh sách products rỗng thì `all(keyword in name for ...)` có fail không?

**Đáp án:** Không; `all([])` là True. Test có thể pass giả khi search không ra gì. Cần nonempty và điều kiện tên đúng. Với expected empty, phải kiểm zero card **và** message.

### Bài C — Chỉ so slider aria-valuenow

**Hỏi:** Hai tay nắm đúng 10/20 đã đủ kết luận lọc giá đúng chưa?

**Đáp án:** Chưa. Control có thể hiển thị đúng nhưng query/binding/backend vẫn sai; test phải đọc giá UI và kiểm mọi giá trong khoảng, có sản phẩm. CAT-BUG-03 chính là tình huống này.

### Bài D — Chỉ dùng browser context mới cho hai test giỏ

**Hỏi:** Hai context cùng user có cách ly giỏ hoàn toàn không?

**Đáp án:** Chưa chắc vì giỏ có thể gắn tài khoản trên server. Phải dùng private user khác cho ca ghi. Context riêng chỉ giải quyết state browser, không tự tách identity backend.

### Bài E — Bỏ unroute trong mock

**Hỏi:** Vì sao cùng page không có catalogue thật sau reload?

**Đáp án:** Route vẫn active nên request lại bị fulfill rỗng. Unroute đúng pattern/callback trong finally là cleanup; sau nhánh thành công test reload để kiểm phục hồi. Context teardown vẫn cần, nhưng không thay mục tiêu kiểm restore trong chính test.

### Bài F — Retry transport lần hai xanh

**Hỏi:** Tại sao CI vẫn đỏ khi node transport đã pass ở attempt 2?

**Đáp án:** Runner giữ exit 7 cho phục hồi transport để báo flaky, không âm thầm xanh. Nếu lần đầu còn assertion ổn định khác thì vẫn giữ lỗi. Mở summary/outcomes của cả hai attempt để giải thích, không chỉ mở report attempt 2.

### Bài G — Bỏ assert toast khỏi BDD có phải che bug không?

**Đáp án:** Không trong thiết kế hiện tại: có test riêng kiểm success toast; BDD chịu trách nhiệm danh tính/quantity/giá giỏ và vẫn fail subtotal trên BUGGY. Phải nói rõ phân tách phạm vi, không sửa expected để chấp nhận subtotal sai.

### Bài H — Dữ liệu ID đổi kiểu và số lượng product thay đổi

**Đáp án:** Test lấy ID từ dữ liệu đang chạy, chấp nhận str/int theo hợp đồng và so dạng chuỗi khi đi qua URL; kiểm hành vi và quan hệ pagination, không khóa total 50/26. Nếu field vi phạm schema thật thì vẫn fail, không bỏ mọi kiểm tra để “linh hoạt”.

### Bài I — Trace ZIP hợp lệ và validator xanh

**Hỏi:** Có đủ nói lỗi đúng và không còn secret không?

**Đáp án:** Chưa. ZIP/JSON/PNG hợp lệ chỉ là cấu trúc artifact. Cần xem trace/ảnh, đối chiếu expected/actual và kiểm nội dung nhạy cảm. Validator không thay review của người còn lại.

### Bài J — Giảng viên hỏi “em sẽ sửa hạn chế _update thế nào?”

**Đáp án:** Nêu đúng hạn chế predicate path-only, chưa lọc origin/query/status. Đề xuất khảo sát request thật và bổ sung matcher có đủ đặc hiệu theo từng action, giữ hỗ trợ GET/QUERY; tách lỗi HTTP/schema với lỗi business. Không sửa ngay trước buổi bảo vệ rồi nhận đã kiểm chứng khi chưa chạy PROD/BUGGY/review.

## 11. Những câu trả lời cần tránh và cách nói đúng

| Tránh nói | Nói đúng theo repo |
|---|---|
| “Tất cả 92 test đều là tính năng UI” | 33 UI, 9 API, 4 BDD, 46 nền tảng |
| “Session fixture chỉ tạo đúng một user cho cả CI” | Có thể một lần mỗi worker/browser session; ca ghi dùng user riêng |
| “Có context riêng là dữ liệu server cũng riêng” | Phải xét credential và private user |
| “storage_state tự giữ sessionStorage” | Repo lưu/restore sessionStorage riêng cho BUGGY |
| “Auto-wait đã chờ mọi dữ liệu API” | Auto-wait thao tác và chờ render nghiệp vụ là các điều kiện khác nhau |
| “_update kiểm toàn bộ schema và status” | Hiện match path rồi đồng bộ DOM với data; có giới hạn đã nêu |
| “POM không có assert nên không thể làm test fail” | Wait/parse/input validation có thể lỗi; business expected ở test |
| “API schema test dùng JSON Schema library” | Assertion thủ công kiểm cấu trúc/kiểu |
| “19 failed là 19 bug” | 19 node thuộc 11 nhóm hành vi đã ghi nhận |
| “BDD đã thanh toán và tạo đơn thành công” | Luồng hiện dừng ở giỏ/trang checkout |
| “CI xanh nghĩa BUGGY pass” | BUGGY job failure non-blocking, PROD phải xanh thực |
| “pytest-rerunfailures đang rerun mọi test fail” | Rerun trực tiếp tắt; runner có retry transport PROD giới hạn |
| “Exit 7 là mã chuẩn pytest cho flaky” | Đó là quy ước runner nhóm |
| “Artifact xanh bảo đảm không có secret” | Validator kiểm cấu trúc; redaction/ảnh còn giới hạn |
| “Em là leader, Vũ chỉ làm phần phụ” | Hai người ngang vai trò, phân công và review chéo |
| “AI làm nên em không giải thích được” | Được dùng AI nhưng cá nhân phải hiểu và chịu trách nhiệm code |
| “Nhóm chắc chắn được đủ điểm” | Nhóm có bằng chứng đáp ứng; giảng viên chấm và cá nhân phải bảo vệ được |

## 12. Tự kiểm trước bảo vệ

- [ ] Phan có thể nói 5 phút đúng phần mình, Vũ có 5 phút ngang nhau.
- [ ] Tự giải thích BasePage và `HomePage._update` mà không đọc thuộc văn bản.
- [ ] Hiểu slider, ProductPage/toast và Footer popup, kể cả các giới hạn đã nêu.
- [ ] Tự chỉ ra input/steps/expected của search/sort/filter/product/cart.
- [ ] Đọc được từng assertion ba API test Phan; phân biệt schema/token/4xx.
- [ ] Diễn giải route mock, positive control, finally và nhánh recovery.
- [ ] Theo được một Example BDD từ feature đến từng step/fixture/POM.
- [ ] Giải thích session/function/xdist worker và tại sao private user cần cho ca ghi.
- [ ] Hiểu storage_state/sessionStorage, origin guard và redaction.
- [ ] Giải thích được matrix, Docker, artifact, continue-on-error và policy retry thật.
- [ ] Chọn được ít nhất năm bug thật, nói steps/expected/actual và mở đúng ảnh/trace.
- [ ] Dùng git show/blame để tìm đoạn code mình đứng tên; phân biệt code Vũ.
- [ ] Artifact/HTML/trace còn mở được, đúng run/source; không để lộ credential.
- [ ] Trả lời được toàn bộ thuật ngữ Mục 7 và liên hệ một ví dụ trong repo.
- [ ] Ghi nhận AI đúng thực tế; thử mười bài đọc code ở phần 10.

Các ô trên là **việc tự luyện của sinh viên**, chưa được đánh dấu hoàn thành chỉ vì tài liệu đã viết xong.

## 13. Nguồn đối chiếu

- **PDF “Yêu cầu project cuối kỳ”**, 7 trang: Mục 3.1–3.13, sản phẩm nộp Mục 4, rubric cá nhân Mục 5, AI Mục 6, thuật ngữ Mục 7. Bản gốc ở thư mục Slides đã được dùng để phân tích đề; không sao chép PDF vào repo.
- [README hiện tại](../README.md), [BUG_REPORT](BUG_REPORT.md), [ISSUE_46](ISSUE_46.md), [policy #55/#56](ISSUES_55_56.md), [Git workflow](PR_WORKFLOW.md).
- [Source tại commit nghiệm thu 045ce4d](https://github.com/lethanhvu005/automation_testing/tree/045ce4d086bcfb5bc958d306752a59bb89968b93).
- [CI main 48488066472](https://github.com/lethanhvu005/automation_testing/actions/runs/48488066472), [PR #78](https://github.com/lethanhvu005/automation_testing/pull/78).
- Tài liệu kỹ thuật dùng để đối chiếu khái niệm: [Playwright auto-waiting](https://playwright.dev/python/docs/actionability), [authentication](https://playwright.dev/python/docs/auth), [network](https://playwright.dev/python/docs/network), [pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html). Khi tài liệu thư viện mới khác behavior phiên bản pin trong requirements, ưu tiên kiểm lại đúng phiên bản/source đang dùng.
- Codex hỗ trợ biên soạn hướng dẫn này từ đề/source/bằng chứng đã có. Câu hỏi là dự kiến để luyện, lời trả lời cần được Phan tự hiểu và trình bày.
