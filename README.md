# Sub agent thiết kế hồ sơ thẩm định PCCC

46 sub agent cho Claude Code, chia ba bộ nối tiếp nhau:

| Bộ | Gọi bằng | Dùng khi |
|---|---|---|
| [Vẽ CAD](#tổ-đội-vẽ-cad), 9 agent | `/to-doi-ve-cad` | vẽ mới kiến trúc, nhà thép, 3D, đóng tờ A1 |
| [Thiết kế và thẩm định PCCC](#tổ-đội-thiết-kế-và-thẩm-định-pccc), 29 agent | `/to-doi-pccc` | thiết kế mới các hệ PCCC, 3D, khối lượng, thuyết minh |
| [Quy trình hồ sơ](#quy-trình-hồ-sơ-thẩm-định), 8 agent | `/quy-trinh-tham-dinh-pccc` | sửa DWG có sẵn, xử lý góp ý, soát, đóng gói hồ sơ nộp |

```
Kiến trúc, nhà thép → từng hệ PCCC song song → thẩm định chéo → 3D + khối lượng + thuyết minh → tờ A1, PDF → soát, cổng nộp → bạn ký, nộp
```

**Bắt đầu:** `/to-doi-pccc thiết kế PCCC nhà xưởng 40×48 m, hạng C, lưu ở D:\du-an\NX`. Thiếu số liệu nào Claude sẽ hỏi một lần.

**Kết quả trong `ra/`:** `ho-so.pdf` (tờ A1, khung tên, danh mục) · `ho-so.dxf` (mỗi tờ một layout, AutoCAD mở rồi lưu DWG) · `thuyet-minh.docx` · `khoi-luong.xlsx` · `bang-giai-phap.md` · `mo-hinh-3d.dxf` · `xem.html` (phát lại từng AI đang vẽ).

Cần Python và `pip install ezdxf shapely matplotlib pymupdf openpyxl python-docx`. Không cần AutoCAD để vẽ mới.

---

# Quy trình hồ sơ thẩm định

Tám sub agent cho Claude Code và một quy trình khép kín: thiết kế → tính → vẽ → xuất → ba agent soát độc lập → sửa → soát lại, đến khi cổng nộp mở.

```
0 Đầu vào → 1 Pháp lý → 1b Góp ý → 2 Thiết kế → 3 Tính toán → 4 Bản vẽ → 5 Xuất
                                        ↑                                    ↓
                                        └── còn lỗi ── 7 Cổng ← 6 Soát độc lập (3 agent)
                                                        ↓ mở
                                                  8 Người dùng ký, nộp
```

| Agent | Việc | Sửa hồ sơ |
|---|---|---|
| `pccc-thiet-ke` | Giải pháp theo 5 nhóm nội dung thẩm định | có |
| `pccc-tinh-toan` | Bảng tính, bảng nhúng, thuyết minh | có |
| `pccc-ban-ve` | DWG, xref | có |
| `pccc-gop-y` | Góp ý, giải trình, bảng đối chiếu | có |
| `pccc-xuat-ho-so` | In, ghép, bộ gửi cán bộ | có |
| `pccc-phap-ly` | Diện, cơ quan, giấy tờ, hiệu lực văn bản | không |
| `pccc-soat-loi` | Số lệch, từ cấm, lỗi trình bày | không |
| `pccc-tham-dinh-vien` | Đóng vai cán bộ thụ lý, tìm lý do trả hồ sơ | không |

## Cài
Agent chỉ có hiệu lực trong thư mục chứa `.claude/`. Để dùng ở mọi thư mục hồ sơ, chép vào thư mục cá nhân (PowerShell, đứng ở repo này):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\agents","$HOME\.claude\skills" | Out-Null
Copy-Item .claude\agents\*.md "$HOME\.claude\agents\" -Force
Copy-Item .claude\skills\* "$HOME\.claude\skills\" -Recurse -Force
```

Rồi mở phiên Claude Code mới; lệnh trên cài cả ba bộ. Bộ quy trình này cần có plugin `ho-so-tham-dinh-pccc`. Sửa DWG, bảng nhúng và in cần Windows có AutoCAD, Excel, Word.

## Dùng
- Trọn quy trình: `/quy-trinh-tham-dinh-pccc` kèm đường dẫn hồ sơ và việc cần làm.
- Việc lẻ: "dùng pccc-soat-loi kiểm tra hồ sơ ở D:\..."

## Cổng nộp
`so_cong.py` giữ sổ lỗi ở `<hồ sơ>/00_QUY_TRINH/so.json`. Cổng chỉ mở khi không còn lỗi chặn, lỗi phải sửa, câu chờ quyết; cả ba agent đã soát xong; và không file nào đổi sau lượt soát đó. Agent sửa lỗi không tự đóng lỗi được.

Cổng mở không có nghĩa là hồ sơ chắc chắn được duyệt. Người có chứng chỉ hành nghề vẫn phải kiểm và ký.

## Tài liệu pháp lý
`references/thanh-phan-ho-so.md` đã đối chiếu bản gốc Công báo ngày 01/01/2027. Kiểm lại trước mỗi lần nộp, nhất là từ 01/3/2027 khi Luật 42/2026/QH16 có hiệu lực.

Kiểm công cụ: `python -m unittest discover -s .claude/skills/quy-trinh-tham-dinh-pccc/scripts`

---

# Tổ đội vẽ CAD

Chín sub agent `cad-*` cùng vẽ một bộ bản vẽ kiến trúc, kết cấu thép, mỗi AI một phần, chạy song song rồi ghép thành DXF. Kèm trang phát lại có con trỏ từng AI đang vẽ.

```
Yêu cầu → khung.json (trục, tường, cửa, phòng, phân công) → bạn duyệt khung.png
        → mọi AI vẽ cùng lúc → ghép + kiểm máy → cad-soat-ve → sửa → DXF, 3D, xem.html
```

| Agent | Vẽ |
|---|---|
| `cad-khung-nha` | Trục, cột, tường, cửa, thang, vệ sinh |
| `cad-noi-that` | Nội thất, cây; mỗi khu một AI |
| `cad-ghi-chu` | Kích thước, tên phòng, mã cửa, cao độ |
| `cad-mat-dung-cat` | Mặt đứng, mặt cắt |
| `cad-chi-tiet` | Chi tiết, bảng cửa, khung tên |
| `cad-mo-hinh-3d` | Khối 3D, phối cảnh trục đo |
| `cad-nha-thep` | Nhà thép: kết cấu mái, khung, xà gồ, giằng, 3D khung |
| `cad-dong-to` | Tờ A0 đến A3, khung tên, danh mục, PDF cả bộ |
| `cad-soat-ve` | Soát độc lập, không vẽ |

Dùng: `/to-doi-ve-cad vẽ nhà 2 tầng 5×20 m, 3 phòng ngủ, lưu ở D:\ban-ve\nha-A`.

Ví dụ nhà xưởng thép 40×48 m, 7 tờ A1, ở `vi-du/nha-xuong`. Dựng lại không cần gọi AI:

```
python .claude/skills/to-doi-ve-cad/scripts/doi_ve.py ve --goc vi-du/nha-xuong AI-01 AI-02 AI-03 AI-04 AI-05 AI-06
python .claude/skills/to-doi-ve-cad/scripts/doi_ve.py ghep --goc vi-du/nha-xuong
python .claude/skills/to-doi-ve-cad/scripts/doi_ve.py to --goc vi-du/nha-xuong
```

Ví dụ thư viện 3 tầng do 12 AI vẽ ở `vi-du/thu-vien`. Dựng lại không cần gọi AI:

```
python .claude/skills/to-doi-ve-cad/scripts/doi_ve.py ve --goc vi-du/thu-vien AI-01 AI-02 AI-03 AI-04 AI-05 AI-06 AI-07 AI-08 AI-09 AI-10 AI-11 AI-12
python .claude/skills/to-doi-ve-cad/scripts/doi_ve.py ghep --goc vi-du/thu-vien
```

Giới hạn: bản vẽ phương án, chưa tính kết cấu, thoát nạn, PCCC; người có chứng chỉ hành nghề phải kiểm và ký. `xem.html` là phát lại, không phải tốc độ vẽ thật. Chưa hỗ trợ tường cong.

Kiểm công cụ: `python -m unittest discover -s .claude/skills/to-doi-ve-cad/scripts`

---

# Tổ đội thiết kế và thẩm định PCCC

Mỗi hệ một kỹ sư AI (22 hệ), làm song song trên cùng nền kiến trúc hoặc thiết bị; bốn AI khác thẩm định lại từ đầu.

```
Nền kiến trúc, thiết bị → xác định hệ phải có → (kịch bản cháy) → các hệ cùng lúc → mạng nước, cấp bù, bơm bể
             → điện, liên động → ghép + máy kiểm chéo → agent thẩm định → sửa → DXF + bảng giải pháp
```

**Nhà, xưởng, kho**

| Nhóm | Agent thiết kế |
|---|---|
| Kiến trúc, con người | `pccc-ht-ngan-chay` ngăn cháy, khoang cháy, xe chữa cháy · `pccc-ht-thoat-nan` thoát nạn, đèn · `pccc-ht-loa` loa thông báo · `pccc-ht-binh` bình, dụng cụ |
| Phát hiện | `pccc-ht-bao-chay` báo cháy tự động |
| Nước, bọt, khí | `pccc-ht-sprinkler` · `pccc-ht-drencher` màn nước · `pccc-ht-phun-suong` water spray, làm mát · `pccc-ht-bot` foam · `pccc-ht-khi` khí, sol-khí, bột · `pccc-ht-hong-nuoc` họng nước, nước ngoài nhà · `pccc-ht-bom-be` bơm, bể |
| Chống khói | `pccc-ht-khoi` hút, thoát khói · `pccc-ht-tang-ap` tăng áp · `pccc-ht-cap-bu` cấp không khí bù |
| Điện | `pccc-ht-dien` hai nguồn, ma trận liên động |

**Công nghiệp nặng: lọc hóa dầu, kho xăng dầu, LPG, LNG, nhiệt điện**

| Agent thiết kế | Việc |
|---|---|
| `pccc-ht-kich-ban` | Kịch bản cháy, vòng bức xạ nhiệt, tổng nhu cầu nước; chạy đầu tiên |
| `pccc-ht-bon-be` | Khoảng cách bồn, đê, thoát chất lỏng |
| `pccc-ht-mang-nuoc` | Mạng vòng, trụ, lăng giá, thử hỏng một đoạn ống |
| `pccc-ht-do-khi-lua` | Báo nồng độ khí, báo lửa, dừng khẩn cấp ESD |
| `pccc-ht-boc-chiu-lua` | Bọc chịu lửa kết cấu thép, chân bồn, giá ống |
| `pccc-ht-phong-no` | Vùng nguy hiểm nổ, thiết bị phòng nổ, thoát nổ |

**Thẩm định:** `pccc-td-kien-truc` · `pccc-td-nuoc` · `pccc-td-dien-khoi` · `pccc-td-cong-nghiep`

**Hoàn thiện:** `pccc-mo-hinh-3d` 3D phối hợp, va chạm · `pccc-khoi-luong` thiết bị, chiều dài ống · `pccc-thuyet-minh` thuyết minh Word, số lấy từ bản khai

**Máy kiểm gì.** Mỗi yêu cầu phải kèm câu trích nguyên văn; máy so với văn bản gốc trong `to-doi-pccc/van-ban`, trích sai là lỗi. Số thiết bị khai phải bằng số trên bản vẽ. Bơm, bể, tải điện, ma trận liên động phải đủ cho mọi hệ. Khoảng cách đi bộ đo vòng qua tường và đồ đạc.

**Văn bản.** Có sẵn QCVN 10:2025/BCA, QCVN 01:2019/BCA (kho, cảng, trạm khí đốt), QCVN 02:2020/BCT (bồn LPG), QCVN 01:2020/BCT (cửa hàng xăng dầu) từ Công báo và QCVN 06:2022 hợp nhất Sửa đổi 1:2023. TCVN có bản quyền: bỏ file `.pdf` hoặc `.txt` của bạn vào `.claude/skills/to-doi-pccc/van-ban/rieng/` (không lên git). Thiếu TCVN 7336 thì agent sprinkler không tự khẳng định cường độ phun. Công nghiệp nặng mặc định dùng thêm TCVN 5307:2009, NFPA 13, NFPA 15, NFPA 850: bạn cũng phải tự bỏ vào.

**Tra nhanh:** `python .claude/skills/to-doi-pccc/scripts/tra.py --dieu H.2.9 --vb 10`

Ví dụ: `vi-du/thu-vien-pccc`, chín hệ trên nền thư viện mẫu, 18 tờ A1, có thuyết minh. Xuất `khoi-luong`, `thuyet-minh`, `to` bằng `doi_ve.py` như ví dụ nhà xưởng.
