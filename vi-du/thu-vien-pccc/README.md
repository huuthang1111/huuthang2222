# Ví dụ: PCCC thư viện 3 tầng

Nền lấy từ `../thu-vien` (chạy `doi_ve.py ve` cho bản đó trước). Bốn hệ đã thiết kế: báo cháy, thoát nạn, họng nước, trạm bơm. Ngăn cháy, hút khói, điện, bình chữa cháy **chưa làm**, nên `kiem` còn `LOI` ở các hệ đó.

Theo QCVN 10 Bảng A.1, thư viện này phải có báo cháy tự động nhưng không bắt buộc chữa cháy tự động (cao dưới 25 m, tổng sàn dưới 5 000 m²). Theo QCVN 06 D.2 e), g) thì phải thoát khói cho sảnh thông tầng và phòng đọc.

Các mục `KT` là chỗ kiến trúc mẫu không đạt, do agent thoát nạn phát hiện: cửa vào buồng thang hẹp, cửa phòng thảo luận mở ngược chiều, sức thoát thiếu khi một lối bị chặn.

Công trình và số liệu tự đặt để thử công cụ.

## `pccc-td-nuoc` đã thẩm định phần nước
Tính lại độc lập: lưu lượng, cột áp bơm, dung tích bể, tầm với đều khớp. Bốn lỗi phải sửa, giữ nguyên để làm ví dụ:

1. Van trên ống góp đẩy đặt sai chỗ: thay van của bơm dự phòng thì phải ngắt cả bơm chính (QCVN 10 H.3.1).
2. Ống xả van an toàn có thể bị khóa bởi van của ống thử.
3. Họng chờ tiếp nước đặt trúng thanh lam gỗ mặt Đông.
4. QCVN 06 điều 5.1.4.8 và QCVN 10 điều H.2.19 viết khác nhau về họng cho xe lấy nước; chưa nêu trong "cần quyết".
