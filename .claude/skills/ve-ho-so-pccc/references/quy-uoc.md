# Quy ước chung cho mọi agent vẽ PCCC

Đọc hết file này trước khi vẽ. Quyết định của người dùng đứng trên mọi quy tắc ở đây.

## Thư mục một hồ sơ
```
ho-so/<tên>/du-an.json        nguồn số liệu duy nhất; chỉ agent khảo sát và phiên chính được ghi
ho-so/<tên>/dau-vao/          mặt bằng kiến trúc, công văn, văn bản tiêu chuẩn người dùng gửi
ho-so/<tên>/ve/ve_<HE>.py     script của từng agent
ho-so/<tên>/ban-ve/<HE>.dxf   bản vẽ + <HE>.json (thống kê); xem trước ở xem/
```
Mỗi agent chỉ ghi file mang mã hệ của mình: `TM` tổng mặt bằng, `BC` báo cháy, `CC` chữa cháy nước, `CK` khí và bọt, `TN` thoát nạn, `HK` hút khói. Không sửa `pccc_ve/`, `du-an.json` hay file của hệ khác; cần đổi thì ghi vào báo cáo.

## Vòng làm việc
Mọi lệnh chạy ở gốc repo; `H=ho-so/<tên>`.
1. Đọc `$H/du-an.json` (dạng dữ liệu: `mau/du-an.json`), `mau/ve_bao_chay.py`, `mau/ve_chua_chay.py`, docstring trong `pccc_ve/ban_ve.py`, `bo_tri.py` và bảng `KY_HIEU` trong `ky_hieu.py`.
2. Viết `ve/ve_<HE>.py`, chạy, sinh DXF.
3. `python -m pccc_ve.kiem_tra $H/du-an.json $H/ban-ve/<HE>.dxf`: phải còn 0 LOI. Từng dòng XEM phải được sửa hoặc giải thích. Kèm DXF của hệ đã có để soát thiết bị trùng chỗ giữa các hệ.
4. `python -m pccc_ve.xuat anh $H/ban-ve/<HE>.dxf $H/xem 70` rồi dùng Read xem **từng tờ**. Phóng chi tiết: thêm `130 <TỜ> x0,y0,x1,y1` (mm giấy). Máy không thấy tuyến đi vô lý, thiết bị sai chỗ, tờ bố cục xấu.
5. Sửa script và chạy lại từ đầu. Không sửa tay file DXF.

## API hay dùng
```python
from pccc_ve import bo_tri
from pccc_ve.ban_ve import BanVe
bv = BanVe("ho-so/x/du-an.json", "BC", kho="A1")        # chạy ở gốc repo
mb = bv.mat_bang("T1")                                   # tỷ lệ tự chọn; tọa độ theo du-an.json
mb.thiet_bi(ten, x, y, nhan=, goc=)   mb.vong_bao_ve(x, y, r, he)
mb.ong([(x,y)..], dn, loai, ngam=)    mb.cap(...)  mb.cap_chuoi(...)
mb.tuyen_thoat_nan([...], "104")           mb.net_ve([...], lop)  mb.chu(...)
sd = bv.ve_tu_do("SO_DO", 560, 470)                      # sơ đồ: mm giấy; ti_le>1 cho tổng mặt bằng (mm thật)
bv.to_giay(so, ten, mb, can_cu=[bv.tc.can_cu(ma, thiet_ke)], ghi_chu=[...], bang=[(tiêu đề, cột, hàng, bề rộng)])
bv.luu("ho-so/x/ban-ve/BC.dxf")
```
Vẽ xong một vùng rồi mới gọi `to_giay`; sau đó vùng bị khóa. Tuyến tự cắt tại thân thiết bị, nhãn tự né. Mạng nhánh sprinkler: `bo_tri.mang_nhanh(..., nguon=)`; ống cấp phải chạm đúng điểm `nguon`.

`cap(..., loai, lop=)`: `TIN_HIEU`, `NGUON`, `AM_THANH`, `LIEN_DONG` trên `BC_CAP`; `DEN_SU_CO` trên `TN_CAP`. Chú thích tuyến tự thêm vào bảng ký hiệu. Phòng cần bình CO2 ghi `"binh": "CO2"` trong `du-an.json`. Ảnh xem trước dùng phông thay thế khi máy không có Arial.

## Trị số tiêu chuẩn
- Chỉ lấy qua `bv.tc.lay(mã)`. Không gõ trị số tiêu chuẩn vào script, không điền theo trí nhớ.
- `ThieuTriSo` nghĩa là chưa tra được: dừng phần đó, ghi vào báo cáo mục "cần số liệu". Không lách bằng cách tự chọn số.
- Trị số **thiết kế** (khoảng cách chọn, DN, Q, H, dung tích, công suất) lấy từ `du-an.json` mục `thiet_ke`. Không có thì hỏi qua báo cáo, không tự nghĩ ra.
- Số chưa đối chiếu bản gốc làm tờ mang nhãn "BẢN NHÁP". Không gỡ nhãn bằng tay.

## Nội dung không được ghi trên tờ
| Không ghi | Thay bằng |
|---|---|
| ĐẠT, KHÔNG ĐẠT, OK, KẾT LUẬN | Số so sánh, ví dụ `7,0 m <= 7,2 m` |
| giả thiết, giả định, tạm tính | Điều khoản căn cứ, hoặc đưa vào danh sách cần xác minh |
| tên hãng, model, catalogue | Thông số kỹ thuật |
| Luật 2001, NĐ 136/2020, TCVN 3890, TCVN 5738, TCVN 4513 | Văn bản hiện hành |

Văn bản ghi nhận đến 12/2026: Luật 55/2024/QH15 (sửa bởi 118/2025/QH15); NĐ 105/2025/NĐ-CP (sửa bởi 347/2026/NĐ-CP); TT 36/2025/TT-BCA; QCVN 06:2022/BXD và SĐ1:2023; QCVN 10:2025/BCA; TCVN 7568-14:2025; TCVN 7336:2021; TCVN 13456:2022; QCVN 02:2020/BCA; QCVN 03:2023/BCA. Vẫn phải kiểm hiệu lực trước khi phát hành.

## Trình bày
- Mỗi tờ tự chứng minh: căn cứ (điều, bảng) → yêu cầu → số thiết kế. Miễn, giảm thì ghi căn cứ ngay tại phòng đó.
- Số tờ: `-0xx` ghi chú, ký hiệu chung · `-1xx` nguyên lý · `-2xx` mặt bằng · `-3xx` chi tiết. Ví dụ `BC-201`.
- Màu: báo cháy đỏ, chữa cháy xanh dương, tuyến thoát nạn xanh lá, hút khói cam, nền kiến trúc xám. Lớp có sẵn trong `LOP`; không tạo lớp mới.
- Thiếu ký hiệu thì báo cáo để thêm vào `ky_hieu.py`, không vẽ tay riêng một tờ.

## Báo cáo trả về phiên chính
Ngắn, tiếng Việt: file đã tạo · các tờ · số lượng thiết bị chính · kết quả kiểm tra máy và số tờ đã xem mắt · **cần người dùng quyết** · **cần số liệu** · số liệu hệ khác phải dùng (liên động, tải điện, lưu lượng). Chưa làm hay chưa kiểm phần nào thì nói rõ.
