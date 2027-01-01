# Sub agent hồ sơ thẩm định PCCC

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

## Hồ sơ mẫu
`HO_SO_MAU_NX_NK/`: nhà xưởng và nhà kho kệ cao trên 5,5 m, đủ kiến trúc, kết cấu, PCCC. Bản vẽ sinh từ `cong-cu-ve/` (Python, chạy được trên Linux), mọi số đọc từ `du-an.json`.

## Tài liệu pháp lý
`references/thanh-phan-ho-so.md` đã đối chiếu bản gốc Công báo ngày 01/01/2027. Kiểm lại trước mỗi lần nộp, nhất là từ 01/3/2027 khi Luật 42/2026/QH16 có hiệu lực.

Kiểm công cụ: `python -m unittest discover -s .claude/skills/quy-trinh-tham-dinh-pccc/scripts`
