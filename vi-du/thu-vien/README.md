# Ví dụ: thư viện 3 tầng, 12 AI vẽ song song

Dựng lại: xem README ở gốc repo. Kết quả ở `ra/` (không đưa lên git).

`cad-soat-ve` đã soát độc lập: 170 kích thước khớp, số cửa khớp giữa mặt bằng, bảng và khung. Còn các điểm sau, giữ nguyên để thấy agent soát bắt được gì:

- Lam mặt Đông chắn cửa thoát D3; khung chưa có khoảng trừ.
- Mặt bằng thiếu bậc sảnh và chiếu nghỉ ngoài hai cửa D3; thiếu nét chiếu ô thông tầng, mái sảnh.
- Nội thất tầng 2, 3 ở mặt cắt và khối tách tầng khác nhau vì khung không chốt.
- Chiếu nghỉ thang cắt ngang cửa sổ S2; chưa có đường dốc và buồng vệ sinh cho xe lăn.
- Tờ vẽ không theo khổ giấy chuẩn; một số nét trục cắt qua chữ số.

Công trình tự đặt ra để thử công cụ, không phải thiết kế để xây.
