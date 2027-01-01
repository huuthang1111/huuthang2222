---
name: to-doi-pccc
description: Điều phối tổ đội 10 sub agent pccc-ht-* thiết kế song song toàn bộ hệ thống PCCC của một công trình (ngăn cháy, thoát nạn, báo cháy, sprinkler, họng nước, bơm bể, khí bọt, hút khói, điện và liên động, bình chữa cháy) trên nền bản vẽ kiến trúc, rồi 3 agent pccc-td-* thẩm định theo chuyên ngành. Mọi trị số phải trích từ văn bản gốc và được máy đối chiếu. Dùng khi người dùng muốn thiết kế PCCC mới, lập bản vẽ các hệ PCCC, hoặc thẩm định thiết kế PCCC từng hệ. Sửa DWG có sẵn và lập bộ hồ sơ nộp thì dùng quy-trinh-tham-dinh-pccc.
---

# Tổ đội thiết kế và thẩm định PCCC

Mỗi hệ một kỹ sư, làm cùng lúc trên cùng một nền kiến trúc. Ba thứ giữ họ khớp nhau: khung đã chốt, kho văn bản gốc, và bản khai để máy kiểm chéo nhu cầu giữa các hệ.

`QT` = thư mục chứa file này. `QV` = skill `to-doi-ve-cad` (cạnh nó). `DIR` = thư mục bản vẽ PCCC. `DV` = `python "QV/scripts/doi_ve.py"`. `TRA` = `python "QT/scripts/tra.py"`.

| Đợt | Agent | Hệ khai |
|---|---|---|
| A, song song | `pccc-ht-ngan-chay` | `ngan-chay` |
| A | `pccc-ht-thoat-nan` | `thoat-nan` |
| A | `pccc-ht-bao-chay` | `bao-chay` |
| A | `pccc-ht-sprinkler` | `sprinkler` |
| A | `pccc-ht-hong-nuoc` | `hong-nuoc`, `nuoc-ngoai` |
| A | `pccc-ht-khi-bot` | `khi-bot` |
| A | `pccc-ht-khoi` | `khoi` |
| A | `pccc-ht-binh` | `binh` |
| B, sau A | `pccc-ht-bom-be` | `bom-be` |
| C, sau B | `pccc-ht-dien` | `dien` |
| Thẩm định, song song | `pccc-td-kien-truc` | ngăn cháy, thoát nạn, bình |
| | `pccc-td-nuoc` | sprinkler, họng nước, ngoài nhà, bơm bể, khí bọt |
| | `pccc-td-dien-khoi` | báo cháy, hút khói, điện, liên động |

## Các bước
1. **Nền.** Có bản vẽ của tổ đội vẽ CAD thì dùng ngay. Chỉ có DWG, PDF: lập `khung.json` kiến trúc theo `QV/references/khung-json.md` rồi cho `cad-khung-nha` vẽ nền. Chưa có `phan/` thì chạy `DV ve` cho bản kiến trúc.
2. **Dữ liệu gốc.** Nhóm F, chiều cao PCCC, số tầng, diện tích sàn, khối tích, bậc chịu lửa, số người, hạng (F5), hàng chứa, loại trần và cao trần, kích thước dầm, phòng trực 24/24 h, vị trí trạm bơm, nguồn nước và trụ ngoài nhà, tổng mặt bằng. Thiếu thì hỏi người dùng một lần; không tự cho bậc chịu lửa, hạng, nhóm nguy cơ.
3. **Xác định hệ phải có.** Cả 11 hệ, từng hệ tra bằng `TRA`: QCVN 10 Phụ lục A (báo cháy, tự động), B (họng nước), C (ngoài nhà), E, F, G; QCVN 06 Phụ lục D (khói). Ghi vào `pccc.he` với câu trích. Hệ không bắt buộc mà chủ đầu tư muốn: `"van_lam": true`.
4. **Khung.** Lập `DIR/khung.json` theo mẫu dưới, `DV kiem-khung`. Đưa người dùng duyệt bảng hệ phải có trước khi vẽ.
5. **Đợt A, B, C.** Trong một đợt gọi mọi agent cùng lượt. Chỉ gọi hệ phải có hoặc `van_lam`.
6. **Ghép.** `DV ghep --goc "DIR"`: DXF, trang phát lại, `ra/bang-giai-phap.md`. `LOI` giao lại đúng agent, nguyên văn. `KT` là chỗ kiến trúc không đạt: gom lại trình người dùng, sửa ở bản kiến trúc rồi chạy lại các hệ bị ảnh hưởng.
7. **Thẩm định.** Ba agent `pccc-td-*` cùng lượt. Không nói cho họ biết chỗ nào vừa sửa. Lỗi giao agent thiết kế, rồi ghép, thẩm định lại. Sau 3 vòng còn lỗi thì trình người dùng.
8. **Cần quyết.** Gom `can_quyet` và các mục "chưa đối chiếu bản gốc", hỏi người dùng một lần.
9. **Giao, hoặc chuyển thành hồ sơ nộp** bằng `quy-trinh-tham-dinh-pccc`.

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
`ke_thua` lấy trục, tầng, tường, cửa, phòng từ bản kiến trúc; không khai lại. Mỗi hệ một mặt bằng riêng. Công trình nhiều tầng: mỗi tầng một hình, chia nhiều AI cùng `vai`; một AI khai hệ cho cả nhà, các AI còn lại chỉ vẽ.

## Lời giao việc
```
Bạn là AI-03. QT = <tuyệt đối>. QV = <tuyệt đối>. DIR = <tuyệt đối>. Đọc QT/references/khai.md và QV/references/but-ve.md rồi làm theo mục của AI-03 trong DIR/khung.json.
<yêu cầu, quyết định của người dùng cho hệ này, nguyên văn>
```

## Nói rõ với người dùng
- Kho có sẵn QCVN 10:2025 và QCVN 06 hợp nhất. TCVN có bản quyền nên người dùng tự bỏ vào `QT/van-ban/rieng/`; chưa có thì mục liên quan chỉ ở mức "chưa đối chiếu bản gốc".
- "0 LOI" nghĩa là các hệ không mâu thuẫn nhau và câu trích có thật. Không có nghĩa là được duyệt. Người có chứng chỉ hành nghề phải kiểm, ký.
