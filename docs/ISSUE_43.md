# Kiểm chứng CI ba trình duyệt — #43

Workflow ci.yml chạy full suite PROD trên Chromium, Firefox, WebKit, fail-fast=false. Mỗi job có stack Docker riêng, 2 worker và artifact riêng giữ 5 ngày. Runner #56 được giữ nguyên, không bỏ qua exit code. BUGGY vẫn chạy độc lập và không retry. Workflow docker-prod.yml cũ được hợp nhất để tránh lặp Chromium.

## Bằng chứng ngày 10/12/2026

Run PR [48459364425](https://github.com/lethanhvu005/automation_testing/actions/runs/48459364425), source 9709503:

| Môi trường | Kết quả | Thời gian | Attempt |
|---|---|---|---|
| PROD Chromium | 80 passed | 41.75 giây | 1 |
| PROD Firefox | 80 passed | 70.23 giây | 1 |
| PROD WebKit | 80 passed | 57.17 giây | 1 |
| BUGGY Chromium | 64 passed, 16 failed | 94.11 giây | 1 |

PROD không cần retry, exit 0. BUGGY exit 1; 16 ca đỏ thuộc các nhóm đã ghi trong BUG_REPORT, không phải 16 bug độc lập. Dấu đỏ của BUGGY được giữ làm bằng chứng, không thay assertion/skip/xfail để làm xanh.

Artifact report-prod-<browser>-<run>-<attempt> có regression/summary.json, attempt-1/report.html, junit.xml và log container; trace/screenshot giữ khi lỗi. Artifact report-buggy giữ báo cáo và trace lỗi. Tải và giải nén nguyên cây thư mục; có thể mở HTML qua HTTP loopback. Ảnh bên dưới chụp từ HTML thực tế.

![Chromium](screenshots/issue43/chromium.png)
![Firefox](screenshots/issue43/firefox.png)
![WebKit](screenshots/issue43/webkit.png)

## Nghiệm thu và phối hợp

PR #71 bổ sung phần còn thiếu của #43; chưa tự merge hoặc đóng issue. #44 đã cung cấp Docker; #55 có job BUGGY/log/artifact; #56 có parallel/retry và nay được dùng trên cả ba browser. Reviewer đối chiếu từng tiêu chí trước khi cập nhật trạng thái, không đánh đồng issue đang mở với chưa có code.

Badge README trỏ main nên chỉ phản ánh matrix sau khi PR được merge. Kết quả CI của commit bàn giao cuối được cập nhật trong PR. Nhánh revert/69-buggy-parallel không được tích hợp. Codex hỗ trợ triển khai và kiểm chứng, không thay review chéo.
