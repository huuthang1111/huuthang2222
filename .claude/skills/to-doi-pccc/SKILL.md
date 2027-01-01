---
name: to-doi-pccc
description: Điều phối tổ đội 22 sub agent pccc-ht-* thiết kế song song toàn bộ hệ thống PCCC của nhà dân dụng, nhà xưởng, kho và công trình công nghiệp nặng (lọc hóa dầu, kho xăng dầu, LPG, LNG, nhiệt điện): ngăn cháy, thoát nạn, loa, báo cháy, sprinkler, drencher, phun sương (water spray), bọt (foam), khí, họng nước, mạng vòng, bơm bể, hút khói, tăng áp, cấp bù, điện và liên động, bình, kịch bản cháy, báo khí báo lửa, khu bồn bể, bọc chịu lửa, phòng nổ; rồi 4 agent pccc-td-* thẩm định theo chuyên ngành; sau cùng dựng 3D, bảng khối lượng, thuyết minh Word và PDF tờ A1 có khung tên. Mọi trị số phải trích từ văn bản gốc và được máy đối chiếu. Dùng khi người dùng muốn thiết kế PCCC mới, lập bản vẽ các hệ PCCC, hoặc thẩm định thiết kế PCCC từng hệ. Sửa DWG có sẵn và lập bộ hồ sơ nộp thì dùng quy-trinh-tham-dinh-pccc.
---

# Tổ đội thiết kế và thẩm định PCCC

Mỗi hệ một kỹ sư, làm cùng lúc trên cùng một nền kiến trúc. Ba thứ giữ họ khớp nhau: khung đã chốt, kho văn bản gốc, và bản khai để máy kiểm chéo nhu cầu giữa các hệ.

`QT` = thư mục chứa file này. `QV` = skill `to-doi-ve-cad` (cạnh nó). `DIR` = thư mục bản vẽ PCCC. `DV` = `python "QV/scripts/doi_ve.py"`. `TRA` = `python "QT/scripts/tra.py"`.

**Nhà, xưởng, kho (17 hệ)**

| Đợt | Agent | Hệ khai |
|---|---|---|
| A, song song | `pccc-ht-ngan-chay` · `pccc-ht-thoat-nan` · `pccc-ht-loa` · `pccc-ht-bao-chay` · `pccc-ht-binh` | `ngan-chay` · `thoat-nan` · `loa` · `bao-chay` · `binh` |
| A | `pccc-ht-sprinkler` · `pccc-ht-drencher` · `pccc-ht-phun-suong` · `pccc-ht-bot` · `pccc-ht-khi` | `sprinkler` · `drencher` · `phun-suong` · `bot` · `khi` |
| A | `pccc-ht-hong-nuoc` · `pccc-ht-khoi` · `pccc-ht-tang-ap` | `hong-nuoc`, `nuoc-ngoai` · `khoi` · `tang-ap` |
| B, sau A | `pccc-ht-cap-bu` · `pccc-ht-bom-be` | `cap-bu` · `bom-be` |
| C, sau B | `pccc-ht-dien` | `dien` |

`drencher` cần vị trí ngăn cháy; nếu `ngan-chay` chưa có bản cũ thì chạy nó ở đợt B.

**Công nghiệp nặng: thêm 6 hệ, `pccc.cong_nghiep: true`**

| Đợt | Agent | Hệ khai |
|---|---|---|
| 0, trước hết | `pccc-ht-kich-ban` | `kich-ban`: đám cháy thiết kế, vòng nhiệt, nhu cầu nước từng kịch bản |
| A, cùng đợt A ở trên | `pccc-ht-bon-be` · `pccc-ht-phong-no` · `pccc-ht-do-khi-lua` · `pccc-ht-boc-chiu-lua` | `bon-be` · `phong-no` · `do-khi-lua` · `boc-chiu-lua` |
| B, trước bơm | `pccc-ht-mang-nuoc` | `mang-nuoc`: mạng vòng, trụ, lăng giá, thử hỏng một đoạn |

**Hoàn thiện hồ sơ, sau khi thẩm định xong**

| Agent | Việc |
|---|---|
| `pccc-mo-hinh-3d` | Mô hình 3D ống, đầu phun, ống gió, bơm trên nền công trình; chỉ ra chỗ va chạm |
| `pccc-khoi-luong` | `DV khoi-luong`: bảng thiết bị, chiều dài ống đếm từ bản vẽ |
| `pccc-thuyet-minh` | Thuyết minh Word, mọi con số lấy từ bản khai |
| `cad-dong-to` | Tờ A1, khung tên, danh mục, PDF cả bộ kèm kiến trúc |

**Thẩm định, song song sau khi ghép**

| Agent | Phần |
|---|---|
| `pccc-td-kien-truc` | ngăn cháy, thoát nạn, loa, bình |
| `pccc-td-nuoc` | sprinkler, drencher, phun sương, bọt, khí, họng nước, ngoài nhà, bơm bể |
| `pccc-td-dien-khoi` | báo cháy, hút khói, tăng áp, cấp bù, điện, liên động |
| `pccc-td-cong-nghiep` | 6 hệ công nghiệp, và phun sương, bọt của công trình công nghiệp |

## Các bước
1. **Nền.** Có bản vẽ của tổ đội vẽ CAD thì dùng ngay. Chỉ có DWG, PDF: lập `khung.json` kiến trúc theo `QV/references/khung-json.md` rồi cho `cad-khung-nha` vẽ nền. Chưa có `phan/` thì chạy `DV ve` cho bản kiến trúc.
2. **Dữ liệu gốc.** Nhóm F, chiều cao PCCC, số tầng, diện tích sàn, khối tích, bậc chịu lửa, số người, hạng (F5), hàng chứa, loại trần và cao trần, kích thước dầm, phòng trực 24/24 h, vị trí trạm bơm, nguồn nước và trụ ngoài nhà, tổng mặt bằng. Thiếu thì hỏi người dùng một lần; không tự cho bậc chịu lửa, hạng, nhóm nguy cơ.
3. **Xác định hệ phải có.** Cả 17 hệ, thêm 6 hệ nếu là công trình công nghiệp, từng hệ tra bằng `TRA`: QCVN 10 Phụ lục A (báo cháy, tự động), B (họng nước), C (ngoài nhà), E, F, G; QCVN 06 Phụ lục D (D.2 hút khói, D.10 tăng áp, D.14.5 cấp bù). Kho, cảng, trạm khí đốt: QCVN 01:2019. Công nghiệp nặng: bộ mặc định người dùng đã chọn là QCVN 01:2019/BCA, QCVN 02:2020/BCT, TCVN 5307:2009, NFPA 13, NFPA 15, NFPA 850; ghi vào `pccc.tieu_chuan_chon`. Lọc hóa dầu chưa có QCVN PCCC riêng, phải nói với người dùng. Ghi vào `pccc.he` với câu trích. Hệ không bắt buộc mà chủ đầu tư muốn: `"van_lam": true`.
4. **Khung.** Lập `DIR/khung.json` theo mẫu dưới, `DV kiem-khung`. Đưa người dùng duyệt bảng hệ phải có trước khi vẽ.
5. **Đợt 0, A, B, C.** Trong một đợt gọi mọi agent cùng lượt. Mỗi agent dùng khoảng 200 đến 350 nghìn token: công trình nhiều hệ thì báo trước cho người dùng, và commit hoặc sao lưu sau mỗi đợt. Chỉ gọi hệ phải có hoặc `van_lam`.
6. **Ghép.** `DV ghep --goc "DIR"`: DXF, trang phát lại, `ra/bang-giai-phap.md`. `LOI` giao lại đúng agent, nguyên văn. `KT` là chỗ kiến trúc không đạt: gom lại trình người dùng, sửa ở bản kiến trúc rồi chạy lại các hệ bị ảnh hưởng.
7. **Thẩm định.** Các agent `pccc-td-*` liên quan, cùng lượt. Không nói cho họ biết chỗ nào vừa sửa. Lỗi giao agent thiết kế, rồi ghép, thẩm định lại. Sau 3 vòng còn lỗi thì trình người dùng.
8. **Cần quyết.** Gom `can_quyet` và các mục "chưa đối chiếu bản gốc", hỏi người dùng một lần.
9. **Hoàn thiện.** `pccc-mo-hinh-3d`, `pccc-khoi-luong`, `pccc-thuyet-minh` cùng lượt; xong hết mới gọi `cad-dong-to`. `DV to --goc "DIR" --truoc "<bản kiến trúc>"`. Bản vẽ hay bản khai đổi sau bước này thì chạy lại cả bước: ba lệnh `khoi-luong`, `thuyet-minh`, `to` chạy lại nhanh, không cần gọi agent nếu không đổi lời văn hay danh sách tờ.
10. **Giao:** `ra/ho-so.pdf`, `ra/ho-so.dxf`, `ra/thuyet-minh.docx`, `ra/khoi-luong.xlsx`, `ra/bang-giai-phap.md`. Muốn nộp thì chuyển sang `quy-trinh-tham-dinh-pccc` để soát và qua cổng nộp.

## Mẫu khung PCCC
```json
{
 "ke_thua": "../ban-ve-kien-truc", "du_an": "Tên công trình - PCCC", "ky_hieu": "PCCC",
 "pccc": {
  "cong_trinh": {"nhom_F": "F2.1", "chieu_cao_pccc_m": 9.3, "so_tang": 3, "dt_san_m2": 3500, "khoi_tich_m3": 15000, "bac_chiu_lua": "II"},
  "he": {"bao-chay": {"phai_co": true, "can_cu": "QCVN 10:2025/BCA Bảng A.1", "trich": "..."},
         "sprinkler": {"phai_co": false, "can_cu": "...", "trich": "..."}}},
 "hinh": {"BC-T1": {"loai": "pccc", "tang": "T1", "nen": "MB-T1", "ten": "MẶT BẰNG BÁO CHÁY TẦNG 1", "goc": [0, 0], "khung_nhin": [-9000, -16000, 57000, 30000]},
          "BC-SD": {"loai": "so-do", "ten": "SƠ ĐỒ NGUYÊN LÝ BÁO CHÁY", "goc": [70000, 0], "khung_nhin": [0, 0, 40000, 30000]}},
 "doi": [{"ma": "AI-01", "vai": "pccc-ht-bao-chay", "he": ["bao-chay"], "viec": "Báo cháy tầng 1", "dot": 1,
          "giao": [{"hinh": "BC-T1", "lop": ["F-DETC", "F-WIRE", "F-ZONE", "F-TEXT", "F-DIMS", "F-TABL"]}]}]
}
```
`ke_thua` lấy trục, tầng, tường, cửa, phòng từ bản kiến trúc; không khai lại. Mỗi hệ một mặt bằng riêng. Một AI được khai nhiều hệ nhỏ cùng vai. Công trình nhiều tầng: mỗi tầng một hình, chia nhiều AI cùng `vai`; một AI khai hệ cho cả nhà, các AI còn lại chỉ vẽ.

### Công trình công nghiệp
Không cần `ke_thua`, `truc`, `tang`. Khai thiết bị, hình có `"nen_thiet_bi": true` sẽ hiện chúng mờ làm nền:
```json
{"pccc": {"cong_nghiep": true, "tieu_chuan_chon": ["QCVN 01:2019/BCA", "QCVN 02:2020/BCT", "TCVN 5307:2009", "NFPA 13", "NFPA 15", "NFPA 850"], "gio_chu_dao": "Đông Nam", "he": {"...": {}}},
 "thiet_bi": [
  {"ma": "TK-101", "ten": "TK-101 XĂNG 5000 m³", "loai": "bon-dung", "tam": [0, 0], "D": 21000, "H": 16000, "chat": "xăng", "mai": "phao trong"},
  {"ma": "V-201", "loai": "bon-cau", "tam": [60000, 0], "D": 14000, "chat": "LPG", "ap_bar": 12},
  {"ma": "DE-1", "loai": "de", "bien": [[-25000, -20000], [30000, -20000], [30000, 20000], [-25000, 20000]], "cao": 1200, "nhan": [0, 18000]},
  {"ma": "P-301", "loai": "bom", "bien": [[40000, -30000], [46000, -30000], [46000, -26000], [40000, -26000]]}],
 "hinh": {"PS-TMB": {"loai": "pccc", "nen_thiet_bi": true, "ten": "MẶT BẰNG LÀM MÁT BỒN", "goc": [0, 0], "khung_nhin": [-60000, -60000, 120000, 60000], "phong_to": 0.2}}}
```
`phong_to` 0.2 là vẽ 1:500 trên bản 1:100; ký hiệu giữ cỡ giấy bằng `ty_le=1/phong_to`. Trong script: `k.thiet_bi["TK-101"]["hinh"]` là Polygon. Nhà trong nhà máy (phòng điều khiển, xưởng) làm bản riêng theo mẫu dân dụng.

## Lời giao việc
```
Bạn là AI-03. QT = <tuyệt đối>. QV = <tuyệt đối>. DIR = <tuyệt đối>. Đọc QT/references/khai.md và QV/references/but-ve.md rồi làm theo mục của AI-03 trong DIR/khung.json.
<yêu cầu, quyết định của người dùng cho hệ này, nguyên văn>
```

## Nói rõ với người dùng
- Kho có sẵn QCVN 10:2025, QCVN 06 hợp nhất, QCVN 01:2019/BCA (kho, cảng, trạm khí đốt), QCVN 02:2020/BCT (bồn LPG), QCVN 01:2020/BCT (cửa hàng xăng dầu). TCVN 5307 và NFPA 13, 15, 850 người dùng phải tự bỏ vào. TCVN có bản quyền nên người dùng tự bỏ vào `QT/van-ban/rieng/`; chưa có thì mục liên quan chỉ ở mức "chưa đối chiếu bản gốc".
- "0 LOI" nghĩa là các hệ không mâu thuẫn nhau và câu trích có thật. Không có nghĩa là được duyệt. Người có chứng chỉ hành nghề phải kiểm, ký.
