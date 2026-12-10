## Thay đổi

Mô tả vấn đề cụ thể và hành vi sau thay đổi. Nêu phạm vi bàn giao, giới hạn còn lại.

## Issue liên quan

Refs #<issue>. Chỉ dùng `Closes #<issue>` khi đủ tiêu chí nghiệm thu, gồm review và CI.

Trước merge, nếu PR hoàn tất issue: người merge đổi Refs thành Closes hoặc liên kết Development.
Nếu PR chỉ bàn giao một phần, giữ Refs. PR đã merge nhưng issue còn mở: chốt checklist và
biên bản PR/review/CI rồi đóng completed; không để trạng thái “chưa triển khai” sau nghiệm thu.

## Kiểm chứng

Điền lệnh thực tế, môi trường/browser, kết quả và đường dẫn bằng chứng.
Nếu không áp dụng, ghi lý do; không đánh dấu đạt khi chưa chạy.

| Kiểm tra | Lệnh / môi trường / browser | Kết quả | Báo cáo / bằng chứng |
|---|---|---|---|
| Kiểm tra phù hợp với thay đổi | | | |
| PROD khi thay đổi test/POM/fixture | | | |
| BUGGY, cùng source và assertion khi thay đổi test/POM/fixture | | | |
| GitHub Actions trên commit mới nhất của PR | Link run + commit SHA | | |

BUGGY: phân biệt lỗi sản phẩm, lỗi test/setup và lỗi hạ tầng; liên kết BUG_REPORT.
Local pass chưa thay thế CI. CI chưa có thì ghi issue phụ thuộc, không ghi đã đạt.

## Review chéo

Tác giả: <!-- Phan / Vũ -->
Reviewer được request trên GitHub: <!-- PR Phan → lethanhvu005; PR Vũ → PhanHoang12 -->

Hai thành viên có vai trò ngang nhau. Người còn lại kiểm tra thay đổi và kết quả,
chọn **Approve** khi đạt hoặc **Request changes** khi cần sửa. Comment chưa phải approval.

## Checklist tác giả

- [ ] Diff đúng phạm vi issue; đã cập nhật theo main và giải quyết xung đột.
- [ ] Không stage .env, credential, auth state, venv, report hay output sinh ra.
- [ ] Nếu đổi test/POM: locator trong POM, assertion trong test, không sleep; test độc lập.
- [ ] Nếu đổi test/POM: chạy PROD/BUGGY và phân loại kết quả, không che lỗi bằng skip/xfail.
- [ ] Tài liệu/test case và khai báo hỗ trợ AI được cập nhật khi cần.
- [ ] Bằng chứng chia sẻ đã kiểm tra thông tin xác thực; report/trace lưu artifact, ảnh chọn lọc ở docs/screenshots.

## Điều kiện trước khi merge — reviewer kiểm tra

- [ ] Thành viên còn lại đã Approve phiên bản mới nhất; các góp ý đã xử lý.
- [ ] CI bắt buộc đạt trên commit mới nhất và có link run; nếu CI chưa được triển khai, chờ #43.
- [ ] Chỉ đóng issue khi hoàn tất mọi tiêu chí; ghi rõ phần phụ thuộc chưa xong.

- [ ] Khi PR hoàn tất issue: đã đặt liên kết tự đóng hoặc ghi cách chốt issue sau merge.
