# Chính sách retry, artifact và nghiệm thu

## Hiện hành sau thay đổi

- PROD: pytest-rerunfailures chạy lại tối đa một lần khi exception phù hợp regex transport; loại trừ AssertionError. Không retry timeout chung. Hai worker, không restart worker. Nếu lần sau pass, vẫn exit 7 (flaky); controller ghi báo cáo rerun kể cả khi dùng xdist.
- BUGGY: không retry, kể cả khi marker flaky xuất hiện. Không thay đổi assertion hoặc test nghiệp vụ.
- pytest-playwright 0.10.0 tạo thư mục artifact riêng cho lần retry (-retryN). Report HTML/JUnit, trace/ảnh gốc, outcomes.json và summary.json giữ trong một thư mục attempt-1. Trường attempts đếm số process, rerun_count đếm số report rerun. Validator kiểm tra file PNG, ZIP, link, số rerun và trạng thái nonzero của flaky.
- Chromium CI chạy tools/verify_retry_policy.py trước khi dựng Docker: ba lượt probe offline, không gọi Toolshop, không tính bug: PROD transport (exit 7, một rerun), BUGGY transport (exit 1, không rerun), PROD assertion (exit 1, không rerun). Kiểm tra trace/PNG được giữ lại.
- Artifact giữ 14 ngày; tải trước khi hết hạn. Không commit report.html, trace hoặc auth state.
- BASE_URL/API_URL/ROUTE_PREFIX lấy từ môi trường, cả trong script kiểm tra readiness; stack Docker chỉ chấp nhận địa chỉ loopback. Các cổng bên trong container là cấu hình triển khai cố định, không phải URL test nghiệp vụ.

## Nghiệm thu

Baseline main 045ce4d: [CI 48488066472](https://github.com/lethanhvu005/automation_testing/actions/runs/48488066472), 92 pass mỗi trình duyệt PROD, BUGGY 73 pass/19 fail. Đây không phải kết quả của thay đổi mới. Sau khi PR chạy, kiểm tra probe Chromium, ba job PROD, BUGGY, artifact-index và đối chiếu lại BUG_REPORT. Không tự xác nhận CI mới pass nếu chưa đọc log.

Để kiểm tra public trên máy cá nhân, dùng ba biến môi trường và lệnh runner trong README; lưu riêng artifact và phân loại lỗi site/hạ tầng. Không chạy test public từ GitHub-hosted runner do Cloudflare. Không thêm test download giả vì đề chỉ coi download là điểm cộng.

AI hỗ trợ cập nhật policy và tài liệu; thành viên nhóm review và giải thích thiết kế trước khi merge.
