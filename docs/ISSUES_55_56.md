# Bàn giao CI BUGGY và chính sách chạy song song — #55, #56

Ngày kiểm chứng: 09/12/2026. Nhánh `feat/55-56-buggy-ci-parallel` xuất phát từ
main `c664441`; các vòng kiểm chứng ban đầu chưa gồm PR #68.
Sau đó Phan merge PR #68 vào main `be4252d`; nhánh task đã cập nhật main để
kiểm chứng lại toàn suite có phần Account/khách hàng. PR #70 Docker PROD đang
review riêng. Không merge PR #69 vào main trong đợt bàn giao này.

## Phạm vi bàn giao

Workflow `.github/workflows/ci.yml` chạy toàn bộ `tests/` trên Chromium, 2 worker,
với Docker BUGGY riêng. Job dùng `SPRINT=sprint5-with-bugs`, `ROUTE_PREFIX=/#`
và `continue-on-error: true`. Kết quả đỏ vẫn hiện trong log, HTML và JUnit;
không thêm skip/xfail, không đổi assertion nghiệp vụ và không đặt required check.

`toolshop/buggy.py` tạo project Compose riêng theo run ID, sinh mật khẩu DB vào
`.auth/` đã ignore, migrate/seed rồi kiểm tra UI và catalogue API trước khi chạy.
Các image được ghim digest trong `toolshop/docker-compose.buggy.yml`.
DB không mở cổng ra host; UI/API chỉ bind loopback. Bước cuối luôn thu log,
upload `report-buggy-<run_id>-<attempt>` (giữ 5 ngày), rồi xóa stack và volume
đúng project đó. Khi runner bị hủy cưỡng bức, vòng đời máy GitHub-hosted runner
vẫn giới hạn tài nguyên tạm của lần chạy.

Nguồn cấu hình image: [Toolshop chính thức](https://github.com/testsmith-io/practice-software-testing)
và [Compose upstream](https://github.com/testsmith-io/practice-software-testing/blob/main/docker-compose.prod.yml).
Docker CLI local có sẵn nhưng Linux engine chưa chạy; bằng chứng khởi tạo Docker
trong bàn giao này lấy từ GitHub Actions, không phải máy Windows local.

## Worker, retry và lưu bằng chứng

`tools/run_regression.py` giới hạn 1–2 worker, mặc định 2 để chia tải browser/API
trên runner đồng thời còn tài nguyên cho DB và ứng dụng Docker. Không dùng `-n auto`.
Giữ `pytest.ini` cho cách chạy tương tác hiện có; policy CI được truyền tường minh
trong runner để không áp retry chung cho BUGGY.

| Trường hợp | Cách xử lý |
|---|---|
| BUGGY | Một lần chạy; không retry |
| PROD, lỗi call có CONNECTION_RESET/CLOSED hoặc ECONNRESET và không có AssertionError | Chạy lại đúng node lỗi một lần |
| Assertion, timeout thông thường, setup/teardown, lỗi collection | Giữ nguyên lỗi, không tự retry |
| Worker crash | Không khởi động lại worker (`--max-worker-restart=0`) |
| PROD hồi phục sau retry | Exit 7, đánh dấu flaky; không coi là build xanh |

`--reruns=0 --force-reruns=0` tắt retry của plugin kể cả marker. Lần retry được
chạy bằng process riêng để giữ `attempt-1/` và `attempt-2/` độc lập. Mỗi lần có
HTML, JUnit, outcomes và artifact riêng; trace/screenshot giữ khi lỗi. Runner
từ chối thư mục output đã tồn tại. `summary.json` ghi số lần chạy và exit code.

Fixtures hiện có tách danh tính người dùng và auth state theo worker; các ca
mutable dùng tài khoản riêng. Lần PROD đạt không ghi nhận xung đột dữ liệu.
Không thêm `sleep`, tăng timeout hoặc retry để che lỗi nghiệp vụ.

## Kết quả đã kiểm chứng

| Lần chạy | Kết quả thực tế |
|---|---|
| Policy test riêng | 5 passed |
| PROD public, Chromium, 2 worker, lần đầu | 65 passed, 4 failed, 3 errors / 72 test; 199.02 giây |
| PROD public, kiểm tra độc lập sau đó, cùng assertion | 72 passed; 91.55 giây; 1 attempt, không retry |
| Policy + 2 contract footer + navigation PROD sau sửa locator | 8 passed; 6.40 giây |
| PROD sau tích hợp PR #68, Chromium, 2 worker | 80 passed; 114.66 giây; 1 attempt, không retry |
| Account PROD sau bổ sung heading cho Docker | 1 passed; 13.55 giây |
| Probe giả lập transport lỗi trên PROD | Lần 1 fail, lần 2 pass; final exit 7, trace lần 1 còn nguyên |
| Cùng probe trên BUGGY | 1 fail, 1 attempt, exit 1; không retry |
| CI Docker đầu tiên, run 48267599953, SHA d6a3088 | 58 passed, 14 failed / 72; 64.12 giây; seed/upload/cleanup thành công |
| CI sau tích hợp main, run 48269339775, SHA 3eeb344 | 64 passed, 16 failed / 80; 88.02 giây; footer đạt; Account dừng tại locator tiêu đề |

Lần PROD đầu gặp timeout điều hướng/API ở nhiều endpoint; trace đăng ký ghi
status -1, không có HTTP response. Đây là sự cố truy cập chưa xác định được
nguyên nhân ở phía dịch vụ; không kết luận thành lỗi sản phẩm hoặc khẳng định
đã sửa hạ tầng. Lần kiểm tra độc lập sau đó được giữ riêng, không ghi đè lần lỗi.

CI đầu có 13 test đỏ thuộc các nhóm BUGGY đã ghi trong `BUG_REPORT.md`, cộng
một lỗi locator footer do image Docker cũ dùng `app-footer > div` và link
“GitHub repo”, thiếu role `contentinfo`/test ID mới. Footer đã bổ sung nhánh
locator đúng component; giữ nguyên kiểm tra URL, popup, opener và trang gốc.
Hai contract test có link trùng ngoài footer kiểm tra phạm vi locator.
Sau bổ sung, baseline cũ có 74 ca; sau cập nhật PR #68 có thêm 6 ca.
Kết quả CI sau sửa và cập nhật main được liên kết trong PR #69;
ảnh Docker bên dưới là vòng đầu, không đại diện cho kết quả sau sửa.

Vòng CI sau tích hợp main cho thấy trang Profile của image Docker cũng thiếu
test ID `page-title`, nhưng có heading “Profile”. AccountPage đã bổ sung locator
heading chính xác; không thay assertion hồ sơ. Lỗi này của vòng 48269339775
được phân loại là khác biệt môi trường, chưa dùng làm bằng chứng lỗi lưu hồ sơ.
Kết quả chạy lại tại commit mới nhất được ghi trong PR để đối chiếu bước save.

Probe tạo lỗi có chủ đích chỉ kiểm tra runner, không thuộc suite nghiệp vụ và
không được tính vào danh sách bug. Hai báo cáo probe riêng cùng trace lần đầu
chứng minh retry không xóa bằng chứng; mỗi HTML ghi reruns=0 vì retry nằm ở
process kế tiếp, tổng số attempt nằm trong `summary.json`.

## Lệnh chạy và đọc kết quả

```powershell
$env:BASE_URL='https://practicesoftwaretesting.com'
$env:API_URL='https://api.practicesoftwaretesting.com'
$env:ROUTE_PREFIX=''
.\.venv\Scripts\python.exe tools/run_regression.py --environment prod --workers 2 --browser chromium --output test-results/prod-review-new
```

Trên máy có Docker Linux, dùng project mới cho mỗi lượt:

```powershell
$env:SPRINT='sprint5-with-bugs'
$env:BASE_URL='http://localhost:4200'
$env:API_URL='http://localhost:8091'
$env:ROUTE_PREFIX='/#'
try {
    python toolshop/buggy.py start --project toolshop-buggy-review
    if ($LASTEXITCODE -ne 0) { throw 'BUGGY startup failed' }
    python tools/run_regression.py --environment buggy --workers 2 --browser chromium --output test-results/buggy-review-new
} finally {
    python toolshop/buggy.py logs --project toolshop-buggy-review
    python toolshop/buggy.py stop --project toolshop-buggy-review
}
```

Tải artifact từ tab Actions, giải nén nguyên cây thư mục để liên kết trace trong
HTML hoạt động. Mở `ci-buggy/attempt-1/report.html`; nếu browser chặn script file
local, phục vụ thư mục giải nén bằng `python -m http.server 8876 --bind 127.0.0.1`.
Xem trace bằng `python -m playwright show-trace <đường-dẫn-trace.zip>`.

Bằng chứng local (ignored): `test-results/55-56-parallel-prod`,
`55-56-prod-recheck`, `55-56-retry-probe-prod`, `55-56-retry-probe-buggy`,
`55-56-footer-prod` và `55-56-ci-first`. Không commit report, trace hoặc auth state.

## Ảnh kiểm chứng

Ảnh chụp trực tiếp báo cáo HTML qua Chromium, đã xem kiểm tra trước khi commit.
Giờ trong HTML theo host chạy test (CI UTC, local Asia/Saigon).

![Docker BUGGY, vòng đầu trước sửa footer](screenshots/issue55/docker-first-run.png)
![PROD song song, lần kiểm tra độc lập đạt 72 test](screenshots/issue56/prod-parallel.png)
![Docker sau tích hợp: 80 test, trước sửa locator Account](screenshots/issue55/docker-integrated.png)
![PROD sau tích hợp: 80 passed](screenshots/issue56/prod-integrated.png)
![Probe PROD: lần đầu thất bại có trace](screenshots/issue56/probe-first-attempt.png)
![Probe PROD: lần retry đạt, runner vẫn exit 7](screenshots/issue56/probe-retry.png)

## Điểm chờ nghiệm thu

CI PROD/Docker PROD thuộc #43/#44 của Phan chưa có trên main tại thời điểm triển
khai. Runner đã sẵn sàng cho job PROD; Phan cần gọi cùng runner với
`--environment prod --browser <browser>` và giữ exit code khi tích hợp matrix.
Bằng chứng hiện tại chưa chứng minh CI PROD ba browser. Chưa đóng #55/#56,
chưa merge PR; chờ Phan review và đối chiếu phần tích hợp còn thiếu.

Codex hỗ trợ triển khai, chạy kiểm chứng và soạn báo cáo. Kết quả tự động ở trên
không thay cho review chéo của Phan.

## Cập nhật đối chiếu sau khi merge PR #69 và PR #70 — 10/12/2026

PR #69 (CI BUGGY và runner/policy) đã hoàn tất review chéo (approved) và merge vào `main` (`57b37a6`),
tiếp theo là PR #70 (Docker PROD #44) tại `main` `f22489d`. Đối chiếu trực tiếp các lượt CI thật
trên cùng commit `f22489d` và các lượt tái kiểm chứng BUGGY trên PR #72:

| Workflow / Môi trường | Run ID | Commit | Kết quả (JUnit) | Attempts / Retry | Artifact & Cleanup |
|---|---|---|---|---|---|
| `PROD Docker verification` (Chromium, 2 worker) | [48454095464](https://github.com/lethanhvu005/automation_testing/actions/runs/48454095464) | `f22489d` | **80 passed**, 0 failed/error/skip (45,15 s) | 1 / `[]` | `docker-prod-48454095464-1`; stack/volume đã xóa |
| `Toolshop regression` BUGGY (Chromium, 2 worker) | [48454095485](https://github.com/lethanhvu005/automation_testing/actions/runs/48454095485) | `f22489d` | **64 passed, 16 failed**, 0 error/skip (86,87 s) | 1 / `[]` | `report-buggy-48454095485-1` (44,1 MB); 4 container, network, 2 volume đã xóa |
| `Toolshop regression` BUGGY trên PR #72 | [48460523160](https://github.com/lethanhvu005/automation_testing/actions/runs/48460523160) | `3da7464` | **64 passed, 16 failed**, 0 error/skip (89,05 s) | 1 / `[]` | `report-buggy-48460523160-1` (40,1 MB); 4 container, network, 2 volume đã xóa |
| `Toolshop regression` BUGGY trên PR #72 | [48463719829](https://github.com/lethanhvu005/automation_testing/actions/runs/48463719829) | `8e13932` | **64 passed, 16 failed**, 0 error/skip (97,64 s) | 1 / `[]` | `report-buggy-48463719829-1` (44,6 MB); 4 container, network, 2 volume đã xóa |

- **Phân loại failures:** Toàn bộ 16 ca đỏ BUGGY đều là **expected non-blocking regression failure**
  thuộc 11 nhóm lỗi sản phẩm đã đối chứng pass trên PROD `48454095464` (không có lỗi Docker startup,
  seed, locator, fixture, xung đột worker hay hạ tầng).
- **Tính toàn vẹn artifact và bảo mật:** Đã tải và kiểm tra trực tiếp `report-buggy-48454095485-1`
  và `report-buggy-48460523160-1`: đủ `summary.json`, `attempt-1/report.html`, `junit.xml`,
  `outcomes.json`, `ci-diagnostics/containers.log`, 16 ảnh lỗi và 23 `trace*.zip` (cả 23 ZIP đều
  vượt kiểm tra toàn vẹn và parse JSON hợp lệ). Quét log CI, HTML, JUnit, diagnostics và toàn bộ
  trace không phát hiện plaintext password, JWT, Bearer token, cookie, storage state hay DB password
  (ghi chú: API BUGGY tự trả trường `"password"` dạng hash SHA-256 64 ký tự hex trong response
  `/users/register` và `/users/me` của tài khoản tạm trong container đã hủy sau job).
- **Hạng mục phối hợp còn lại trước khi đóng #55:**
  1. Cấu hình CI PROD đa trình duyệt (#43) chưa tích hợp vào `main` (PR #71 đã đóng chưa merge).
  2. Quy tắc bảo vệ nhánh `main` chưa được bật trên GitHub Settings (`404 Branch not protected`);
     khi kích hoạt cần chỉ chọn các check PROD làm required và giữ `BUGGY regression (non-blocking)`
     ngoài danh sách required check.
