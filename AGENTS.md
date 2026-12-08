# Quy ước bàn giao task của Phan

Theo yêu cầu của Phan, áp dụng cho các task triển khai trong repository này:

- Sau khi hoàn tất thay đổi và kiểm chứng phù hợp, tự commit, push nhánh task và mở hoặc cập nhật Pull Request vào main; request `lethanhvu005` (Vũ) review. Phan đã cho phép quy trình này cho các task tiếp theo, không cần hỏi lại từng lần.
- Mỗi PR kèm ảnh thật minh chứng các bước chính và kết quả kiểm chứng. Ghi rõ môi trường, thao tác và kết quả quan sát; nhúng ảnh trong nội dung PR để Vũ xem trực tiếp.
- Lưu ảnh chọn lọc tại `docs/screenshots/issue<number>/`. Với task giao diện, ưu tiên ảnh trước thao tác, kết quả thao tác và trạng thái sau khi hoàn tất. Với task khác, chụp kết quả kiểm chứng thực tế phù hợp.
- Chỉ dùng ảnh chụp thực tế; không dựng hoặc chỉnh sửa ảnh để tạo bằng chứng kết quả chưa xảy ra. Kiểm tra ảnh trước khi chia sẻ để tránh thông tin xác thực hoặc dữ liệu nhạy cảm.
- Report, trace, auth state và output sinh ra giữ theo quy tắc ignore/artifact hiện có. PR ghi lệnh chạy, kết quả thật và sự cố môi trường; phân biệt lỗi sản phẩm, test/setup và hạ tầng.
- Làm trên nhánh riêng, bảo toàn thay đổi hiện có. Phan và Vũ có vai trò ngang nhau, review chéo trước khi merge.
- Việc mở PR chưa đồng nghĩa được phép tự merge hoặc tự xác nhận thay review của Vũ; chỉ đóng issue khi đủ tiêu chí nghiệm thu.
