# Ví dụ: PCCC thư viện 3 tầng

Nền lấy từ `../thu-vien` (chạy `doi_ve.py ve` cho bản đó trước). Chín hệ đã thiết kế: báo cháy, thoát nạn, họng nước, trạm bơm, ngăn cháy, thoát khói, cấp bù, điện, bình chữa cháy. Mỗi hệ mới vẽ mặt bằng tầng 1. `kiem` còn 0 `LOI`, 2 `KT`.

Theo QCVN 10 Bảng A.1, thư viện này phải có báo cháy tự động nhưng không bắt buộc chữa cháy tự động (cao dưới 25 m, tổng sàn dưới 5 000 m²). Theo QCVN 06 D.2 e), g) thì phải thoát khói cho sảnh thông tầng và phòng đọc.

Các mục `KT` là chỗ kiến trúc mẫu không đạt, do agent thoát nạn phát hiện: bậc ngoài cửa D3, lam mặt Nam và Đông. Kiến trúc mẫu đã sửa hai chỗ này, nhưng bản khai của AI-02, AI-05 chưa cập nhật theo.

Công trình và số liệu tự đặt để thử công cụ.

Xuất hồ sơ: `doi_ve.py to`, `khoi-luong`, `thuyet-minh` với `--goc vi-du/thu-vien-pccc`.
