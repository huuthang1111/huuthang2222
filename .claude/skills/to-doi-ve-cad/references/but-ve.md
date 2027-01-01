# Bút vẽ và luật chung của tổ đội

Script của bạn là `DIR/ve/<MÃ AI>.py`. Trong script có sẵn `b` (bút) và `k` (khung). Chỉ được import `math` và `shapely`, không mở file.

```python
h = b.hinh("MB-T1")                       # mở hình được giao
for ten, x in k.truc_x:
    h.net("A-AXIS", (x, -3000), (x, 25000))
h.chu("A-TEXT", (x, y), "PHÒNG KHÁCH", cao=2.5)
```

## Luật
1. Hình học chung chỉ lấy từ `k` hoặc `khung.json`. Không tự gõ lại số có trong khung, không tự đổi khung.
2. Chỉ vẽ hình, lớp, vùng được giao. Bút báo lỗi nếu ra ngoài. Không sửa file của AI khác, không sửa `khung.json`.
3. Tọa độ là mm thật, theo hệ của từng hình: mặt bằng (x, y) nhà; mặt đứng, mặt cắt (u, z); chi tiết theo gốc tự chọn trong `khung_nhin`; hình 3d (x, y) nhà cộng cao độ z.
4. Cỡ chữ tính theo mm trên giấy. Đổi mm giấy ra đơn vị của hình: `h.mm(5)`.
5. Trình tự gọi lệnh là trình tự con trỏ chạy khi phát lại: vẽ theo cách họa viên vẽ, từ bao đến chi tiết, lần lượt theo vị trí.
6. Dùng vòng lặp và hàm. Script dài quá 200 dòng thường là đang liệt kê tay.
7. AI khác vẽ cùng lúc. Thấy hình còn trống phần của họ là bình thường, đừng vẽ hộ.

## `k`: khung
| Gọi | Trả về |
|---|---|
| `k.truc_x`, `k.truc_y` | `[(tên, tọa độ)]` |
| `k.cot()` | `[(tên, Polygon)]` |
| `k.tuong_lien("T1")` | tường đã nối góc, trừ cột và lỗ cửa (shapely) |
| `k.cua("T1")` | cửa: `ma, loai (di/so/vach/trong), rong, cao, be, canh, a, b` (hai má trên tim tường), `u` (dọc tường), `n` (pháp tuyến trái), `day` |
| `k.phong("T1")` | phòng: `ma, ten, dt` (m² lọt lòng), `nhan` (tâm nhãn), `long` (Polygon lọt lòng) |
| `k.vung_cam("T1")` | `[(tên, Polygon)]` chỗ không được đặt vật: tường, cột, lối cửa, ô trống, thang, nhãn phòng |
| `k.o_trong("T2")` · `k.tang["T1"]["co_dinh"]` | ô thông tầng · thang bộ, thang máy (`ma, loai, bien`) |
| `k.tang["T1"]` · `k.mai` · `k.cao_mai()` · `k.bien()` | cốt sàn, cao, dày sàn · mái · cao độ mặt mái · (x0, y0, x1, y1) tim tường ngoài |
| `k.z_mai(x, y)` · `k.cao_noc()` | mái dốc: cao độ mặt dưới tấm lợp tại điểm đó · đỉnh mái. Mái bằng thì là mặt mái |
| `k.mat_dung("NAM")` | cửa trên mặt đứng: `ma, loai, tang, u0, u1, z0, z1` |
| `k.mat_cat("y", 12000, 1)` | `{'tuong','cua','cot','san'}` bị cắt: `u0, u1, z0, z1` |
| `k.d.get("chung", {})` · `k.d.get("ghi_chu")` | số liệu của bộ phận có ở nhiều hình (mái sảnh, lam, vòm) · yêu cầu bằng lời; đều phải theo |

## `h`: hình
| Gọi | Vẽ |
|---|---|
| `h.net(lop, p1, p2, ..., kin=False)` hoặc `h.net(lop, [điểm])` | đường gấp khúc; thêm `che=[polygon...]` để bỏ đoạn khuất sau vật phía trước |
| `h.thanh((x, y, z), (x, y, z), rong, cao, "#rrggbb")` | thanh 3D nghiêng bất kỳ: giằng, xà gồ, ống nước, máng, ống gió |
| `h.ong(lop, [điểm], "DN100")` | tuyến ống, cáp 2D có cỡ, được cộng vào bảng khối lượng; không tự ghi chữ |
| `h.hcn(lop, x0, y0, x1, y1)` · `h.tron(lop, tâm, r)` · `h.cung(lop, tâm, r, góc0, góc1)` | chữ nhật · tròn · cung ngược kim đồng hồ |
| `h.da_giac(lop, polygon)` | đường bao hình shapely, cả lỗ |
| `h.to(lop, [điểm], mau="ANSI31")` | tô kín: `SOLID` (kèm `rgb="#rrggbb"`), `ANSI31`, `ANSI37`, `AR-CONC`, `EARTH`, `DOTS` |
| `h.chu(lop, p, "chữ", cao=2.5, can="giua", goc=0)` | chữ; `can`: trai, giua, phai |
| `h.khoi(lop, "ban-doc-6", p, goc=0, ty_le=1, chu_thich=False)` | khối có sẵn, tâm tại p; `chu_thich=True` cho ký hiệu trong bảng chú thích |
| `h.vuong("ban-doc-6", p, goc=0, ho=0)` | không vẽ; trả tên những thứ khối sẽ đè lên, rỗng là đặt được. `ho`: khoảng hở phải chừa (mm) |
| `b.tao_khoi("ten", [("n", [điểm], kín), ("c", tâm, r)])` | khối riêng, tâm nên ở (0, 0) |
| `h.kt_ngang([x...], y, moc)` · `h.kt_dung([y...], x, moc)` | chuỗi kích thước; `moc`: nơi chân gióng bắt đầu |
| `h.cao_do(p, z, phia=1)` · `h.ten_hinh(p)` | ký hiệu cao độ · tên hình kèm tỷ lệ |
| `h.bang(lop, góc_trên_trái, [bề rộng cột mm giấy], [[ô...]...], cao=7)` | bảng, hàng đầu là tiêu đề |
| `h.ve_cua(c)` | ký hiệu cửa cho một phần tử của `k.cua()` |
| `h.dun([(x, y)...], z0, z1, "#rrggbb")` · `h.hop(x0, y0, x1, y1, z0, z1, rgb)` | khối đùn 3D, đáy phải lồi; chỉ trong hình loại `3d`. `z0`, `z1` nhận cả hàm phẳng `lambda x, y: ...` cho mặt dốc, ví dụ `h.dun(d, k.z_mai, lambda x, y: k.z_mai(x, y) + 60)`; chia khối tại nóc. `h.chieu(x, y, z)`: tọa độ đặt chữ |

Khối có sẵn (rộng × sâu, mặt trước quay -y): `ban-doc-6` 2400×1950 · `ban-tron-6` d2200 · `ban-tron-4` d1900 · `ban-hop-10` 4950×2150 · `ban-may` 1200×1075 · `quay` 3600×1225 · `ke-doi` 5400×600 · `ke-tuong` 1800×350 · `sofa-3` 2100×850 · `sofa-1` 850×850 · `ban-tra` 1200×600 · `giuong-doi` 1800×2000 · `tu-ao` 1800×600 · `cay` d700 · `cay-lon` d2200 · `xi` 400×690 · `tieu` 380×360 · `chau` 600×500.

Lớp: `A-AXIS` trục · `A-COLS` cột · `A-WALL` tường · `A-DOOR` cửa đi · `A-GLAZ` kính, cửa sổ · `A-STRS` thang · `A-SANR` vệ sinh · `A-FURN` nội thất · `A-PLNT` cây · `A-VOID` ô trống · `A-FLOR` sàn · `A-TEXT` chữ · `A-DIMS` kích thước · `A-ELEV` mặt đứng · `A-LOUV` lam · `A-SECT` nét cắt · `A-BEYD` nét thấy · `A-HATC` tô · `A-DETL` chi tiết · `A-INSU` cách nhiệt, chống thấm · `A-TABL` bảng · `A-MODL` 3D · `A-SHET` khung tên · `S-FRAM` cột, kèo thép · `S-PURL` xà gồ, dầm tường · `S-BRAC` giằng · `S-FNDN` móng.

## Vòng làm việc của mỗi AI
`DV` = `python "<skill to-doi-ve-cad>/scripts/doi_ve.py"`: lời giao gọi skill này là `QT`, hoặc `QV` trong tổ đội PCCC. Ảnh tạm để ngoài `DIR`, trong thư mục tạm.

1. Đọc mục của mình trong `DIR/khung.json` (`doi`), hình được giao, `ghi_chu`.
2. Viết `DIR/ve/<MÃ>.py`, chạy `DV ve --goc "DIR" <MÃ>`. Script lỗi thì phần cũ giữ nguyên.
3. `DV kiem --goc "DIR" --ai <MÃ>`: hết `LOI` thuộc phần mình. "Thiếu trục, tên phòng, mã cửa, tên hình" là của AI giữ lớp chữ hoặc trục ở hình đó.
4. `DV anh --goc "DIR" --ai <MÃ> --hinh <HÌNH> --ra <tạm>.png`, rồi **mở ảnh xem**. Phóng vào một khu bằng `--vung X0 Y0 X1 Y1`. Bỏ `--ai` để xem cùng phần của AI khác đã xong. Sửa, chạy lại từ 2 đến khi đúng.
5. Bộ phận có ở nhiều hình mà khung thiếu số: đọc script `ve/` của AI khác vẽ cùng bộ phận, theo số của AI mã nhỏ nhất, ghi vào "Giả định".
6. Va với AI khác: phần đặt sau tránh phần đặt trước; ngang nhau thì mã lớn tránh mã nhỏ. Lỗi không phải của mình thì báo, không sửa hộ.

## Trả về
Mã AI · hình đã vẽ · số nét · còn `LOI`/`XEM` nào và vì sao · đã xem ảnh mấy lần · chỗ khung thiếu số liệu và giả định đã dùng. Không dán lại script.
