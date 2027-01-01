# Sub agent hồ sơ thẩm định PCCC

Repo có hai bộ: hồ sơ thẩm định PCCC (dưới đây) và [tổ đội vẽ CAD](#tổ-đội-vẽ-cad).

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
Copy-Item .claude\agents\pccc-*.md "$HOME\.claude\agents\" -Force
Copy-Item .claude\skills\quy-trinh-tham-dinh-pccc "$HOME\.claude\skills\" -Recurse -Force
```

Rồi mở phiên Claude Code mới. Cần có plugin `ho-so-tham-dinh-pccc`. Sửa DWG, bảng nhúng và in cần Windows có AutoCAD, Excel, Word.

## Dùng
- Trọn quy trình: `/quy-trinh-tham-dinh-pccc` kèm đường dẫn hồ sơ và việc cần làm.
- Việc lẻ: "dùng pccc-soat-loi kiểm tra hồ sơ ở D:\..."

## Cổng nộp
`so_cong.py` giữ sổ lỗi ở `<hồ sơ>/00_QUY_TRINH/so.json`. Cổng chỉ mở khi không còn lỗi chặn, lỗi phải sửa, câu chờ quyết; cả ba agent đã soát xong; và không file nào đổi sau lượt soát đó. Agent sửa lỗi không tự đóng lỗi được.

Cổng mở không có nghĩa là hồ sơ chắc chắn được duyệt. Người có chứng chỉ hành nghề vẫn phải kiểm và ký.

## Cần làm trước lần dùng đầu
`references/thanh-phan-ho-so.md` lập từ nguồn thứ cấp vì chưa mở được bản gốc NĐ 105/2025 và NĐ 347/2026. Mục "Chưa rõ" trong file đó phải đối chiếu bản gốc.

Kiểm công cụ: `python -m unittest discover -s .claude/skills/quy-trinh-tham-dinh-pccc/scripts`

---

# Tổ đội vẽ CAD

Bảy sub agent `cad-*` cùng vẽ một bộ bản vẽ kiến trúc, mỗi AI một phần, chạy song song rồi ghép thành DXF. Kèm trang phát lại có con trỏ từng AI đang vẽ.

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
| `cad-soat-ve` | Soát độc lập, không vẽ |

Dùng: `/to-doi-ve-cad vẽ nhà 2 tầng 5×20 m, 3 phòng ngủ, lưu ở D:\ban-ve\nha-A`. Cần `pip install ezdxf shapely matplotlib`; không cần AutoCAD. AutoCAD mở `ra/ban-ve.dxf` rồi lưu thành DWG.

Cài cho mọi thư mục (PowerShell, đứng ở repo này), rồi mở phiên mới:

```powershell
Copy-Item .claude\agents\cad-*.md "$HOME\.claude\agents\" -Force
Copy-Item .claude\skills\to-doi-ve-cad "$HOME\.claude\skills\" -Recurse -Force
```

Ví dụ thư viện 3 tầng do 12 AI vẽ ở `vi-du/thu-vien`. Dựng lại không cần gọi AI:

```
python .claude/skills/to-doi-ve-cad/scripts/doi_ve.py ve --goc vi-du/thu-vien AI-01 AI-02 AI-03 AI-04 AI-05 AI-06 AI-07 AI-08 AI-09 AI-10 AI-11 AI-12
python .claude/skills/to-doi-ve-cad/scripts/doi_ve.py ghep --goc vi-du/thu-vien
```

Giới hạn: bản vẽ phương án, chưa tính kết cấu, thoát nạn, PCCC; người có chứng chỉ hành nghề phải kiểm và ký. `xem.html` là phát lại, không phải tốc độ vẽ thật. Chưa hỗ trợ tường cong.

Kiểm công cụ: `python -m unittest discover -s .claude/skills/to-doi-ve-cad/scripts`
