# Luật chung của tổ đội PCCC

Bút vẽ, khung, vòng làm việc: theo `to-doi-ve-cad/references/but-ve.md`. File này thêm phần riêng của PCCC. Trong script có thêm `p` (công cụ tính). Lớp, khối PCCC ở cuối file.

`DV` = `python "QV/scripts/doi_ve.py"` (`QV` = thư mục skill `to-doi-ve-cad`). `TRA` = `python "QT/scripts/tra.py"`.

## Căn cứ trước, số sau
1. Mỗi trị số quy định phải **mở văn bản mà lấy**: `TRA "họng nước" "thời gian" --vb 10`, `TRA --dieu H.2.9 --vb 10`, `TRA --bang G.2 --vb 06` (in cả G.2a, G.2b). Chạy không tham số để biết kho có gì.
   Số điều trong bảng phụ lục có thể trùng nhau (`--dieu 2.1` in cả mục lục, hàng bảng): chọn đúng đoạn. QCVN 10 bản Công báo không có 1.5.11 và có hai điều 1.5.12; trích kèm vài chữ đầu để phân biệt.
2. Đọc cả chú thích, đoạn ngay sau bảng và điều kiện áp dụng. Câu trích phải đúng đối tượng: ví dụ 2.6.5 QCVN 10 chỉ nói về công trình **đang thi công**.
3. Kho chưa có văn bản (thường là TCVN 7336, 13456, 7435-1): vẫn thiết kế theo trị số thông dụng nếu chắc, ghi `can_cu` đúng số hiệu, `trich` là "chưa có bản gốc", `dat=None`, và đưa vào `can_quyet` tên văn bản cần bổ sung. Không đoán số điều, số bảng.
4. Hai văn bản quy định khác nhau: nêu cả hai, áp mức an toàn hơn để vẽ tiếp, đưa vào `can_quyet`.

## Khai: `b.khai(hệ, yêu_cầu, thông_số, giao, cần_quyết)`
Bản vẽ không có bản khai thì coi như chưa thiết kế. Máy đối chiếu bản khai với văn bản, với hình vẽ, và giữa các hệ.

```python
b.khai("hong-nuoc", [
    {"muc": "Thời gian chữa cháy", "can_cu": "QCVN 10:2025/BCA H.2.9", "trich": "thời gian làm việc của họng nước là 1 h",
     "yeu_cau": "≥ 1 h", "thiet_ke": "1 h", "dat": True},
  ],
  thong_so={"dem": {"hong-nuoc": 3}, "so_tia": 1},
  giao={"bom-be": {"Q_Ls": 2.6, "H_m": 38.5, "t_ph": 60, "dong_thoi": True},
        "dien": {"P_kW": 0}, "lien_dong": [["nút ấn", "bơm chữa cháy"]]},
  can_quyet=["..."])
```
- `trich`: chép nguyên văn một đoạn ngắn liền mạch (8 đến 25 từ). Máy so từng chữ; sai là `LOI`. Số trong bảng thì trích đúng hàng như `TRA` in ra.
- `dat`: `True`, `False` hoặc `None` (chưa kết luận được). Tính ra bằng biểu thức, đừng gõ tay `True`. Không đạt vì **kiến trúc có sẵn** (cửa hẹp, thiếu lối ra) thì thêm `"sua_kt": True`: máy xếp mức `KT`, không trả lại cho bạn mà trình người dùng. Đừng dùng để né lỗi của chính hệ mình.
- `dem`: số khối đã vẽ trên các hình loại `pccc`, không kể ký hiệu chú thích vẽ bằng `chu_thich=True`; lấy từ danh sách tọa độ bằng `len()`.
- Tên hệ: `bao-chay, sprinkler, drencher, phun-suong, bot, khi, hong-nuoc, nuoc-ngoai, bom-be, khoi, tang-ap, cap-bu, thoat-nan, loa, ngan-chay, dien, binh`; công nghiệp thêm `kich-ban, mang-nuoc, do-khi-lua, bon-be, boc-chiu-lua, phong-no`.
- Công trình có nhiều kịch bản cháy: thêm `"kich_ban": ["KB1", "KB3"]` vào `giao["bom-be"]`. Máy cộng nhu cầu theo từng kịch bản rồi lấy kịch bản nặng nhất; hệ không ghi `kich_ban` bị tính vào mọi kịch bản.
- `giao`: thứ hệ bạn cần từ hệ khác. Nước: Q, H **tại đầu đẩy bơm**, thời gian. Liên động dùng đúng từ vựng, vào: `báo cháy, công tắc dòng chảy, nút ấn, tụt áp đường ống, mất điện lưới, báo nồng độ khí, báo lửa, "nhiệt độ, áp suất cao"`; ra: `bơm chữa cháy, quạt hút khói, quạt tăng áp, quạt cấp bù, van ngăn cháy, "thông gió, điều hòa", thang máy, "cửa từ, khóa điện", cửa cuốn ngăn cháy, màn ngăn khói, cửa cấp bù tự nhiên, "loa, chuông, đèn", xả khí, máy phát, truyền tin báo cháy, van tràn, hệ thống bọt, van khẩn cấp ESD, "dừng bơm, máy nén công nghệ", xả áp ra đuốc`.
- `bom-be` khai `Q_Ls, H_m, V_m3, bu_m3`, với `H_m` là cột áp **còn lại tại đầu đẩy** ở mực nước thấp nhất (đã trừ nâng nước và tổn thất hút), cùng gốc với H các hệ giao; cột áp toàn phần của bơm ghi khóa khác; `dien` khai `P_kW, lien_dong`.
- `can_quyet`: nhóm nguy cơ, hệ số, phương án thay thế, chỗ chủ đầu tư phải chọn. Mỗi dòng có phương án và hệ quả.

## `p`: công cụ tính
| Gọi | Trả về |
|---|---|
| `p.phong("T1", "102")` · `p.khu("T1", "101", "102")` | Polygon lọt lòng (mm) · gộp các khu không có tường ngăn |
| `p.luoi(vùng, buoc, mep_max, mep_min)` | lưới điểm thưa nhất, tham số mét; phải kiểm lại bằng `phu` |
| `p.phu(vùng, điểm, r)` | `xa_nhat_m, diem_xa, ho_m2, ho_pt`; chỉ tính thiết bị trong vùng |
| `p.khoang_cach(vùng, điểm)` | `giua_max_m, giua_min_m, tuong_max_m, tuong_min_m` |
| `r = p.duong_di("T1", [đích...])` | trường đường đi bộ, vòng qua tường, cột, **đồ đạc**, không lách khe hẹp hơn 0,6 m (`than=300`). `r.xa_nhat(vùng)` → (mét, điểm); `r.dai(điểm)`; `r.duong(điểm)` → đường để vẽ. `inf`: không tới được. Vế thang bộ coi như sàn phẳng. Tầng không có mặt bằng kiến trúc thì chưa có đồ đạc, máy in "CHÚ Ý": kết quả ngắn hơn thực tế |
| `p.ton_that(Q, D, L, C)` · `p.van_toc(Q, D)` | m · m/s (Q L/s, D trong mm) |
| `p.mang_cay(gốc, ống, nút, C)` | mạng nhánh: `H_m, Q_Ls`, từng nút, từng ống; xem chú thích trong `tinh.py` |
| `p.mang_vong(ống, nút, {nguồn: H}, cat=[...])` | mạng vòng, nhiều nguồn: áp từng nút, `thieu`; `cat` để thử hỏng một đoạn |
| `p.ap_can_vong(ống, nút, [nguồn...], cat=[...])` | vòng có đầu phun (`K`, `Hmin`), một hoặc nhiều đường cấp: `H_m` nhỏ nhất, `q` từng đầu; chạy lại với `cat` để thử hỏng từng đoạn |
| `p.bot(S, cường_độ, phút, tỷ_lệ_trộn)` · `p.mat_bon(loại, D, L)` | nhu cầu dung dịch, chất bọt, nước · m² mặt bồn `cau`, `nam`, `dung`, `thanh` |
| `p.khi_sach(V, C, k1, k2, T)` · `p.khi_tro(V, C, T)` | kg khí hóa lỏng · m³ khí trơ |
| `p.ro_ap(A, dP)` · `p.luc_mo_cua(dP, rộng, cao)` | rò m³/s · lực mở cửa N |
| `p.chay_ho(D, m, dHc)` · `p.buc_xa(D, m, dHc, r)` · `p.tam_buc_xa(D, m, dHc, q)` | MW, chiều cao lửa · kW/m² tại r · r ứng với q; nguồn điểm, chỉ tin khi r ≥ 2,5·D |
| `p.am(L1, r)` · `p.cong_am(...)` | dBA tại r · cộng nhiều nguồn |
| `p.ac_quy(I_tinh, I_bao)` · `p.sut_ap(I, L, S, U)` | Ah theo TCVN 7568-14 · (V, %) |

Kết quả tính in ra bằng `print()` để tự soát, và ghi lên bản vẽ bằng `h.bang()`.

## Vẽ
- Hình loại `pccc` có `nen`: kiến trúc hiện mờ sẵn, kèm tên phòng. Không vẽ lại kiến trúc.
- Mỗi mặt bằng: thiết bị, tuyến nối **đủ đến từng thiết bị**, nhãn, chú thích ký hiệu (chỉ ký hiệu đã dùng, kèm số lượng), một bảng kết quả tính hoặc yêu cầu chính, `h.ten_hinh(p, lop="F-TEXT")`.
- Bong bóng trục của nền chiếm tới khoảng 6200 mm ngoài tường; đặt bảng, chú thích từ y = -7000 trở xuống.
- Ống, cáp, máng vẽ bằng `h.ong(lớp, [điểm], "DN100")` để có bảng khối lượng; đoạn đổi cỡ thì tách lệnh. Chữ DN vẫn ghi riêng.
- Chỉ rõ chỗ bất lợi nhất: điểm xa nhất, đường đi tới đó, số mét.
- Ký hiệu cỡ 1:100. Không ghi hãng, model.

Lớp: `F-DETC` thiết bị báo cháy · `F-WIRE` dây · `F-SPRK` đầu phun · `F-PIPE` ống · `F-HYDR` họng, trụ · `F-PUMP` bơm, bể, van · `F-GASS` khí, bọt · `F-FOAM` bọt · `F-COOL` phun sương, drencher · `F-GDET` báo khí, báo lửa · `F-HAZA` vùng nổ, vòng nhiệt · `F-EXTG` bình · `F-SMOK` khói, tăng áp, cấp bù · `F-EGRS` đèn, loa · `F-PATH` đường thoát · `F-COMP` ngăn cháy · `F-ELEC` điện · `F-ZONE` vùng, bán kính · `F-TEXT` · `F-DIMS` · `F-TABL`.

Khối: `bc-khoi bc-nhiet bc-tia bc-nut bc-chuong bc-den bc-modun bc-tu loa` · `dau-phun dau-phun-tuong hong-nuoc tru-nuoc hong-tiep bom van-chan van-1-chieu van-dien cong-tac-dong ap-ke` · `binh-bot binh-khi binh-xe dung-cu mat-na` · `den-exit den-su-co mui-ten` · `mieng-hut mieng-cap quat van-ngan-chay` · `cum-binh-khi dau-phun-khi van-xa-ap tu-dien may-phat` · `van-tran dau-ho dau-phun-suong lang-gia lang-bot buong-bot bon-bot tron-bot tru-noi` · `bc-khi bc-lua bc-day van-esd coi-gio loa-tran loa-coi`. `h.bang` và `h.ten_hinh` mặc định dùng lớp `A-*`: truyền `lop="F-TABL", lop_chu="F-TEXT"`.
