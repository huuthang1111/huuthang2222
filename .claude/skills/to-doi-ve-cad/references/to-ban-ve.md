# Đóng tờ: khung tên, danh mục, PDF cả bộ

`DV to --goc "DIR" [--truoc "DIR-KT" --truoc "DIR-KC"] [--ra <thư mục ảnh tạm>]` tạo `ra/ho-so.dxf` (mỗi tờ một layout, hình nằm trong khung nhìn) và `ra/ho-so.pdf` (đúng khổ, nét vector, chữ tìm được, có dấu trang). Tờ `00` là danh mục, máy tự lập. `--truoc` xếp bộ kiến trúc, kết cấu lên trước trong cùng một PDF; mỗi bộ vẫn có DXF riêng.

Thêm vào `khung.json`:
```json
"ho_so": {"chu_dau_tu": "", "cong_trinh": "", "dia_diem": "", "hang_muc": "", "tu_van": "", "giai_doan": "THIẾT KẾ BẢN VẼ THI CÔNG", "ngay": "01/2027",
          "dong_chu": "dòng đỏ đầu mỗi tờ, chỉ dùng cho bản nháp, bản mẫu"},
"to": [{"so": "BC-01", "ten": "Mặt bằng báo cháy tầng 1", "kho": "A1", "hinh": ["BC-T1"]},
       {"so": "BC-02", "ten": "Sơ đồ nguyên lý báo cháy", "hinh": ["BC-SD"]}]
```
- Không ghi `kho` là A1. Vùng vẽ: A0 1004×821, A1 686×574, A2 464×400, A3 315×277 mm. Kích thước hình trên giấy = bề rộng `khung_nhin` × `phong_to` / `ty_le`.
- Nhiều hình một tờ: xếp trái sang phải theo thứ tự khai rồi xuống hàng, tự căn giữa. Hình không bị thu nhỏ để nhét vừa, vì tỷ lệ ghi trên bản vẽ sẽ sai: không vừa là `LOI`, phải đổi khổ, tách tờ, hoặc đổi `ty_le` của khung rồi vẽ lại.
- Hình `khung-ten` cũ không cần vào tờ.
- Ô trống trong `ho_so` để trống trên khung tên và báo `XEM`. Ô người ký luôn trống.
- Ký hiệu tờ theo bộ: `KT` kiến trúc, `KC` kết cấu, `NC` ngăn cháy, `TN` thoát nạn, `BC` báo cháy, `SP` sprinkler, `HN` họng nước, `TB` trạm bơm, `HK` hút khói, `DI` điện, `BI` bình, `3D`. Hồ sơ đã có cách đánh số thì theo hồ sơ.
