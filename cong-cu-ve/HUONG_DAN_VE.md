# Hướng dẫn vẽ bộ PC (cho agent bản vẽ)

Chạy trên Linux, không có AutoCAD: vẽ bằng Python qua `ve.py` (một lệnh ghi cả DXF lẫn PDF). Bước "kiểm accoreconsole" của agent không áp dụng ở đây.

## Nguồn số, không tự nghĩ số
- `../HO_SO_MAU_NX_NK/du-an.json` (biến `DA` trong ve.py), `00_QUY_TRINH/bang-giai-phap.md` (phương án chọn), `00_QUY_TRINH/phap-ly.md` (tên văn bản được viện dẫn, ai thẩm định).
- Hình học và số tính hệ nước: `bo_tri_nuoc.py`, `00_QUY_TRINH/kq-nuoc.json`. Báo cháy, khói, điện, đèn, bình, thoát nạn: `bo_tri_khac.py`, `00_QUY_TRINH/kq-khac.json`.
- Thiết bị trên bản vẽ PHẢI vẽ từ toạ độ trong hai module bo_tri, bằng `v.kh(tên, x, y)` để đếm được (`t.dem`). Số trong bảng khối lượng lấy từ `len()` của dữ liệu hoặc `t.dem`, không gõ tay. Thấy số ở hai nguồn lệch nhau thì báo, không tự chọn.

## Cách viết
Mỗi nhóm tờ một file `pc_<nhóm>.py`, mỗi tờ một hàm, cuối file `if __name__ == "__main__":`. Xem mẫu cách dùng trong `kt.py`, `kc.py`. Không sửa `ve.py`, `nen.py`, `kt.py`, `kc.py`, `bo_tri_*.py`; cần ký hiệu mới thì gọi `dn_kh(...)` trong file của mình và báo lại.
- `t = To("PCCC", "PC-09", "TÊN", "HẠNG MỤC", "1:150")`; vùng vẽ x 24 đến 752, y 14 đến 580 mm giấy.
- `v = t.nhin(x, y, w, h, tl, gx, gy)`; NX 1:150: `t.nhin(30,130,715,430,150,-11.5,-9.5)`; NK 1:150: `t.nhin(28,24,420,552,150,-10.5,-9)`, phần phải x 470 đến 750 dành cho bảng, chú thích; tổng mặt bằng 1:300: `t.nhin(28,88,716,452,300,-12,-9)`.
- Nền mờ: `nen.nx(v, mo=True)`, `nen.nk(v, mo=True)`, `nen.tong_mat_bang(v, mo=True)`; `_cat_ngang` trong kt.py vẽ mặt cắt.
- `v.duong, v.chu, v.dan (đường dẫn ghi chú), v.mui, v.ktn/ktd (kích thước), v.cao_do, v.tron, v.to_mau, v.gach`; `t.bang, t.ghi_chu, t.chu_thich(x, y, them=[("lớp","mô tả")])` gọi sau khi vẽ xong; `t.luu()`. Lớp đường có sẵn: biến `LOP` trong ve.py.
- Xem ảnh: `from ve import anh; anh("PC-09", "/tmp/claude-0/s/125435297528/scratchpad/<nhóm>/a.png", 60)`; phóng vùng: `anh(so, ra, 130, (x1,y1,x2,y2))` mm giấy.

## Yêu cầu mỗi tờ
- Tự chứng minh: căn cứ (điều, bảng) → yêu cầu → số thiết kế, ngay trên tờ. Có chú thích ký hiệu, tên hình, tỷ lệ, kích thước định vị thiết bị (bước, cách tường), DN trên ống, cao độ ống và thiết bị.
- Chữ cao ≥ 1,8 mm giấy; không chồng chữ, không đè ký hiệu, không vượt khung. Xem ảnh MỌI tờ bằng mắt (cả tờ và ít nhất một vùng phóng to), sửa đến khi sạch. Chữ nằm trên nét dày đặc thì dùng `nen=True`.
- Font Liberation Sans không có một số ký tự (vd mũ âm "⁻¹"): tránh. Có: ² ³ ≥ ≤ ± ° Ø ·.
- Không dùng: ĐẠT, KHÔNG ĐẠT, KẾT LUẬN, OK, giả thiết, giả định, tạm tính, catalogue, tên hãng, model, "nhà cung cấp", văn bản hết hiệu lực (xem phap-ly.md), "thẩm duyệt". So sánh bằng số: "30,4 m ≤ 211,1 m".
- Không ghi chú kiểu làm việc nội bộ ("chưa đối chiếu", "[T]", "Q6", "D5") lên bản vẽ.
- Số kiểu Việt: dấu phẩy thập phân, khoảng trắng hàng nghìn. Dùng hàm `f0, f1, cd` trong kt.py.
- Cuối cùng chạy `python3 kiem_dxf.py` (không in lỗi nào ngoài chữ "xong").
