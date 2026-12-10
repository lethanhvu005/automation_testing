# Quy trình Git và review — issue #42

## Bằng chứng hiện hành — 10/12/2026

- #42 đã được nghiệm thu: [issue #42](https://github.com/lethanhvu005/automation_testing/issues/42).
  Main protected=true; API branches/main công bố required checks **PROD / chromium**,
  **PROD / firefox**, **PROD / webkit**, áp dụng non-admin.
- Phan xác nhận Vũ đã bật **Require a pull request before merging** và **Require approvals=1**.
  Đây là xác nhận của Phan; tài khoản Phan chỉ có quyền WRITE, API chi tiết protection trả 404.
  Không khẳng định đã đọc được dismiss stale/bypass admin/strict từ API.
- Ít nhất ba PR có review đúng HEAD, CI ba browser PROD và đã merge:
  [#73 — Phan](https://github.com/lethanhvu005/automation_testing/pull/73),
  [#74 — Vũ](https://github.com/lethanhvu005/automation_testing/pull/74),
  [#75 — Phan](https://github.com/lethanhvu005/automation_testing/pull/75).
  Repo public, main có commit của cả hai người; không có tracked file khớp ignore khi kiểm tra.
- PR #65 đã được Vũ APPROVED đúng HEAD và merge. Các ghi chú “chưa CI/chưa protected”
  theo ngày 08/12 bên dưới là lịch sử, không phải trạng thái hiện hành.

## Chốt issue sau review và CI

1. Trong lúc triển khai dùng Refs #issue nếu còn thiếu nghiệm thu hoặc PR chỉ làm một phần.
2. Trước merge, người merge đối chiếu đủ phạm vi, CI và Approve của người còn lại trên HEAD cuối.
3. Nếu PR hoàn tất issue, đổi liên kết trong mô tả thành Closes #issue hoặc thiết lập Development link.
   Approve/merge một PR chỉ ghi Refs không tự đóng issue.
4. Nếu PR đã merge mà issue còn mở, cập nhật checklist và biên bản (PR, người review, source SHA,
   run CI, kết quả và ảnh) rồi Close as completed sau khi đủ tiêu chí. Không đóng nhầm phần phụ thuộc.
5. Với PR phụ thuộc, hoàn tất PR gốc trước, retarget PR sau về main, cập nhật nhánh và kiểm chứng
   trên HEAD cuối trước review/merge. Không tự merge PR của mình thay peer review.

Thư mục output mặc định của lệnh pytest trực tiếp là test-results/playwright-default.
Playwright chỉ dọn thư mục con này; runner luôn dùng output riêng cho mỗi lần/attempt.
Chọn --output=test-results/<ten-moi> nếu cần giữ nhiều lượt trực tiếp.

---

Phan và Vũ có trách nhiệm ngang nhau: tự triển khai, kiểm chứng, sửa góp ý cho phần
được phân công; review chéo phần của người còn lại. Quyền quản trị repository của
Vũ chỉ dùng để cấu hình GitHub, không tạo vai trò leader.

## Mỗi issue đi qua một nhánh và một PR

1. Kiểm tra `git status --short --branch`. Commit hoặc lưu riêng công việc đang làm
   trước khi chuyển nhánh; không reset hay ghi đè phần chưa bàn giao.
2. Cập nhật main sạch rồi tạo nhánh riêng:

   ```powershell
   git switch main
   git pull --ff-only origin main
   git switch -c feat/<issue>-<mo-ta>
   ```

3. Đọc issue, phụ thuộc và POM/fixture hiện có; triển khai đúng phần được giao.
   Locator trong POM, assertion nghiệp vụ trong test; dùng cấu hình BASE_URL,
   API_URL và ROUTE_PREFIX. Không đổi assertion để làm BUGGY xanh.
4. Chạy kiểm tra phù hợp với thay đổi. Khi đổi POM/test/fixture, kiểm chứng PROD
   và BUGGY với cùng source; ghi browser, lệnh, số pass/fail/error/skip, phân loại
   lỗi và bằng chứng. Thay đổi ignore/template/docs chỉ cần kiểm tra Git và nội dung.
5. Kiểm tra diff, stage đường dẫn cụ thể, kiểm tra lại phần đã stage:

   ```powershell
   git diff --check
   git diff
   git add -- <file-1> <file-2>
   git diff --cached --check
   git diff --cached --stat
   git diff --cached
   git commit -m "chore: <noi-dung> (#<issue>)"
   git push -u origin feat/<issue>-<mo-ta>
   ```

   Kiểm tra ignore khi cần bằng `git check-ignore -v --no-index -- <path>`.
   Không dùng `git add -f` cho file đã bị ignore. Ignore không tự bỏ file đã tracked;
   phát hiện secret đã tracked phải báo cho cả hai để xử lý, không xóa lịch sử tùy tiện.
6. Mở PR vào main theo template. PR của Phan request `lethanhvu005`; PR của Vũ
   request `PhanHoang12`. Điền liên kết issue, lệnh và kết quả thật, CI run, giới hạn
   còn lại. Chỉ dùng `Closes` khi đã đủ nghiệm thu; còn phụ thuộc dùng `Refs`.
7. Reviewer đọc diff, kiểm tra POM/fixture và evidence, chạy lại phần cần thiết,
   chọn **Approve** hoặc **Request changes**. `Comment` chưa phải approval.
   Tác giả xử lý góp ý, chạy lại phần bị ảnh hưởng và request review lại.
8. Trước merge: cập nhật theo main nếu cần, CI của commit mới nhất đạt, mọi thảo
   luận đã xử lý và có approval của người còn lại. Nếu nhánh đã chia sẻ, ưu tiên
   `git merge origin/main` để cập nhật, không force-push làm mất lịch sử review.
   Merge qua GitHub để giữ liên kết PR và commit tác giả.
9. Sau merge, cả hai cập nhật main bằng `git pull --ff-only origin main`; đối chiếu
   tiêu chí nghiệm thu trước khi đóng issue. Lưu bằng chứng ít nhất ba PR có CI và
   lịch sử commit của cả hai người cho báo cáo đồ án.

Repo hiện chưa có CI: phần workflow thực thi thuộc #43. Chưa có CI thì ghi rõ
“chưa chạy”; không xem báo cáo local là CI và không nghiệm thu yêu cầu PR có CI.

## Những file được đưa lên Git

- Mã nguồn, requirements, pytest.ini, dữ liệu test không chứa secret và .env.example.
- Tài liệu, test case và ảnh bằng chứng chọn lọc trong docs/screenshots.
- Không track .env thật, venv/cache, state.json, storage/session state, token,
  credentials, secrets, private key, test-results, report HTML/XML và trace sinh ra.
- .gitignore chỉ là lớp lọc đường dẫn, không phải bộ quét nội dung secret. Cần đọc
  staged diff; trace/report phải qua cơ chế làm sạch credential trước khi chia sẻ.
- Lưu report/trace local trong test-results; khi #43 có CI, dùng artifact theo yêu cầu
  đồ án. Không đưa nguyên output vào Git để làm bằng chứng.

## Cấu hình bảo vệ main — người có quyền quản trị thực hiện

Ngày kiểm tra 08/12/2026: main chưa được bảo vệ. Tài khoản PhanHoang12 có quyền
push nhưng không có admin/maintain; chưa thay đổi cấu hình từ phiên này.
Người có quyền admin hoặc quyền sửa repository rules mới cấu hình được bảo vệ nhánh.
Tham chiếu [hướng dẫn GitHub](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule).

Vũ mở **Settings → Branches → Add classic branch protection rule**, pattern `main`:

| Cài đặt | Giá trị |
|---|---|
| Require a pull request before merging | Bật |
| Require approvals | 1, người còn lại trong nhóm |
| Dismiss stale pull request approvals when new commits are pushed | Bật |
| Require conversation resolution before merging | Bật |
| Do not allow bypassing the above settings | Bật, áp dụng cho cả admin |
| Allow force pushes / Allow deletions | Tắt |
| Require status checks to pass before merging | Bật sau khi #43 tạo được các check thực tế |
| Require branches to be up to date before merging | Bật cùng required status checks |

Không tự đặt tên check chưa tồn tại. Sau khi #43 chạy, chọn đúng tên các check PROD
bắt buộc cho Chromium, Firefox và WebKit. BUGGY phải có report/artifact và cho phép
lỗi dự kiến theo cấu hình CI của đồ án; không yêu cầu các assertion BUGGY đều pass.
Không yêu cầu hai approvals vì nhóm chỉ có hai người; không đặt CODEOWNERS để tạo
thêm cấp duyệt. Bảo vệ review có thể bật ngay, sau đó bổ sung required checks khi CI sẵn sàng.

Sau khi lưu, kiểm tra lại qua Settings/API: main được bảo vệ, một approval bắt buộc,
required checks đúng các job thực tế; mở PR và đối chiếu trạng thái kiểm tra.
Cấu hình này cần được áp dụng thực tế, không thể thay thế bằng checklist trong tài liệu.

## Hiện trạng và phần còn lại để nghiệm thu

Kiểm tra GitHub ngày 08/12/2026, main `7a407af`:

| Yêu cầu | Bằng chứng / trạng thái |
|---|---|
| Ít nhất 3 PR đã merge chung | Đã có 6: [#59](https://github.com/lethanhvu005/automation_testing/pull/59), [#60](https://github.com/lethanhvu005/automation_testing/pull/60), [#61](https://github.com/lethanhvu005/automation_testing/pull/61), [#62](https://github.com/lethanhvu005/automation_testing/pull/62), [#63](https://github.com/lethanhvu005/automation_testing/pull/63), [#64](https://github.com/lethanhvu005/automation_testing/pull/64) |
| Commit của cả hai thành viên | Có trên main; đối chiếu git log |
| Review chéo | PR #59/#62/#64 được Phan Approve; PR #60/#61/#63 có review của Vũ ở trạng thái COMMENTED |
| CI trên PR | Chưa có lượt chạy GitHub Actions; phụ thuộc #43, chưa đạt yêu cầu PR có CI |
| Bảo vệ main | Chưa bật; cần người có quyền quản trị áp dụng cấu hình trên |
| Commit/PR của #42 và review | Chỉ ghi hoàn tất sau khi đã commit, push, mở PR và được Vũ Approve |

Không đóng #42 chỉ vì có template. Chỉ nghiệm thu sau khi đủ bằng chứng thực tế.
Codex hỗ trợ Phan rà soát GitHub, bổ sung ignore/template và tài liệu quy trình;
Phan và Vũ chịu trách nhiệm kiểm tra, review theo phần việc của mình.

## Kiểm chứng local của #42 — 08/12/2026

Đã kiểm tra 37 đường dẫn bằng `git check-ignore --no-index`: **26 đường dẫn
phải ignore và 11 đường dẫn phải giữ đều đúng**. Nhóm giữ gồm .env.example,
dữ liệu JSON, mã nguồn, ảnh docs/screenshots, template và đường dẫn workflow CI.
`git ls-files -ci --exclude-standard` không trả về file nào: không có file đang
tracked khớp các quy tắc ignore hiện tại. Đây là kiểm tra đường dẫn, không chứng
minh mọi nội dung đều không chứa secret.

Có thể kiểm tra lại các ví dụ chính trong repo:

```powershell
git diff --check
git check-ignore -v --no-index -- .env .venv/pyvenv.cfg auth/session-state.json state.json report.html test-results/example/trace.zip debug.log
git check-ignore -v --no-index -- .env.example data/search_cases.json docs/screenshots/bug-cart-remove.png .github/PULL_REQUEST_TEMPLATE.md
git ls-files -ci --exclude-standard
```

Lệnh check-ignore thứ nhất phải chỉ ra quy tắc .gitignore cho mọi đường dẫn,
exit 0; lệnh thứ hai không xuất đường dẫn nào, exit 1 vì các file được phép track.
Lệnh ls-files không có output. Diff không có lỗi whitespace; tệp mới đọc được
UTF-8 và không còn conflict marker. Không sửa mã Python hay thêm test chức năng
trong #42, nên không chạy lặp lại UI/API chỉ cho thay đổi ignore/template/docs.
Các kết quả tích hợp #38/#64 được lưu riêng trên nhánh #38, không phải thay đổi
chức năng của nhánh #42.
