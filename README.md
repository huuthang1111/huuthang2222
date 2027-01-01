# Sub agent hồ sơ thẩm định PCCC

23 sub agent cho Claude Code và một quy trình khép kín: 8 agent hồ sơ, 1 agent tra chuẩn, 14 agent vẽ thẳng trong AutoCAD. Thiết kế → tính → vẽ → xuất → ba agent soát độc lập → sửa → soát lại, đến khi cổng nộp mở.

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
| `pccc-tra-chuan` | Trị số, điều khoản kèm trích nguyên văn | không |
| `pccc-soat-loi` | Số lệch, từ cấm, lỗi trình bày | không |
| `pccc-tham-dinh-vien` | Đóng vai cán bộ thụ lý, tìm lý do trả hồ sơ | không |

## Cài
Agent chỉ có hiệu lực trong thư mục chứa `.claude/`. Để dùng ở mọi thư mục hồ sơ, chép vào thư mục cá nhân (PowerShell, đứng ở repo này):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\agents","$HOME\.claude\skills" | Out-Null
Copy-Item .claude\agents\pccc-*.md "$HOME\.claude\agents\" -Force
Copy-Item .claude\skills\quy-trinh-tham-dinh-pccc "$HOME\.claude\skills\" -Recurse -Force
Copy-Item .claude\skills\ve-he-thong-pccc "$HOME\.claude\skills\" -Recurse -Force
```

Đã cài bản cũ thì xóa `pccc-ve-dieu-phoi.md` trong `$HOME\.claude\agents`: phiên chính điều phối thay agent này.

Rồi mở phiên Claude Code mới. Cần có plugin `ho-so-tham-dinh-pccc`. Sửa DWG, bảng nhúng và in cần Windows có AutoCAD, Excel, Word.

## Dùng
- Trọn quy trình: `/quy-trinh-tham-dinh-pccc` kèm đường dẫn hồ sơ và việc cần làm.
- Việc lẻ: "dùng pccc-soat-loi kiểm tra hồ sơ ở D:\..."

## Nhiều agent cùng vẽ trong AutoCAD
Skill `ve-he-thong-pccc` và 14 agent `pccc-ve-*` vẽ mới các hệ thống lên bản vẽ đang mở, mỗi agent một con trỏ màu có tên. Kết nối với AutoCAD bằng [AutoGAD](https://github.com/dvdobrovolskiy/AutoGAD) (mã nguồn mở, bên thứ ba).

```
0 khảo sát nền → 1 ngăn cháy · hút khói · ngoài nhà · trạm bơm
              → 2 sprinkler · khí, bọt · họng nước
              → 3 báo cháy · thoát nạn · bình
              → 4 sơ đồ · chú thích, khối lượng → chốt
   sau đợt 1, 2: pccc-tinh-toan tính lại theo mạng đã vẽ
   sau mỗi đợt: pccc-ve-kiem soát, có lỗi thì trả về đúng agent
```

**Cài một lần** (Windows, AutoCAD 2025 hoặc 2026):
1. Tải `AutoGADSetup.exe` ở trang Releases của AutoGAD, đóng AutoCAD rồi cài. Khi hỏi khóa API có thể bỏ qua: ở đây Claude Code điều khiển.
2. Mở AutoCAD, gõ `AUTOGADSET`, bật **Local MCP server**. Nên tắt mục gửi thống kê.
3. Gõ `AUTOGADMCP`, chép lệnh `claude mcp add ... autogad ...` dán vào terminal. Giữ nguyên tên `autogad`.
4. Mở Claude Code trên chính máy đó, gõ `/mcp`, thấy `autogad` đã kết nối.

**Chạy:** `/ve-he-thong-pccc` kèm đường dẫn hồ sơ và các hệ cần vẽ. Phiên chính điều phối.

**Cần biết**
- AutoCAD chạy từng lệnh một; các agent chỉ nghĩ song song. Tối đa 5 agent một đợt.
- Chạy song song cần bật Auto-approve trong AutoGAD, tức là cho vẽ không hỏi. Vì thế luôn vẽ trên bản làm việc, không vẽ lên file gốc.
- Visual editing bật thì thấy con trỏ chạy từng nét nhưng chậm; tắt thì nhanh hơn nhiều.
- Claude Code hỏi quyền cho từng công cụ `mcp__autogad__*`; chọn "luôn cho phép" ở lần đầu để các agent không bị dừng.
- Lần đầu hãy thử một phòng, một hệ. Bộ này đối chiếu với mã nguồn AutoGAD 1.0.32 và đã thử một phần (agent sprinkler, agent kiểm) với máy chủ AutoGAD giả lập; chưa chạy trên AutoCAD thật.

`ve.py` tính lưới thiết bị và kiểm máy: thiết bị thiếu ống, mạng không liền, hai hệ quá gần, vẽ trùng, sai lớp, sai khu, chữ đè, nền bị sửa. Khoảng cách phải nhập từ bảng giải pháp; số nào chưa nhập thì báo `CHƯA KIỂM`.

## Cổng nộp
`so_cong.py` giữ sổ lỗi ở `<hồ sơ>/00_QUY_TRINH/so.json`. Cổng chỉ mở khi không còn lỗi chặn, lỗi phải sửa, câu chờ quyết; cả ba agent đã soát xong; và không file nào đổi sau lượt soát đó. Agent sửa lỗi không tự đóng lỗi được.

Cổng mở không có nghĩa là hồ sơ chắc chắn được duyệt. Người có chứng chỉ hành nghề vẫn phải kiểm và ký.

## Cần làm trước lần dùng đầu
`references/thanh-phan-ho-so.md` lập từ nguồn thứ cấp vì chưa mở được bản gốc NĐ 105/2025 và NĐ 347/2026. Mục "Chưa rõ" trong file đó phải đối chiếu bản gốc.

`references/tri-so-tieu-chuan.json` có 31 trị số: 19 số từ nguồn thứ cấp, 12 số còn trống, **chưa số nào đối chiếu bản gốc**. Đưa QCVN, TCVN bản gốc cho `pccc-tra-chuan`; kết quả ghi vào `<hồ sơ>/00_QUY_TRINH/tri-so.json`.

Kiểm công cụ:
```
python -m unittest discover -s .claude/skills/quy-trinh-tham-dinh-pccc/scripts
python -m unittest discover -s .claude/skills/ve-he-thong-pccc/scripts
```
