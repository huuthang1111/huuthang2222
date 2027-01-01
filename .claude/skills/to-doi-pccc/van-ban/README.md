# Kho văn bản gốc

| Tệp | Văn bản | Nguồn |
|---|---|---|
| `QCVN-10-2025-BCA.txt` | QCVN 10:2025/BCA, kèm TT 103/2025/TT-BCA | Công báo 1595+1596 và 1597+1598, ngày 20/11/2025 |
| `QCVN-01-2019-BCA.txt` | QCVN 01:2019/BCA hệ thống PCCC cho kho chứa, cảng xuất nhập, trạm phân phối khí đốt, kèm TT 52/2019/TT-BCA | Công báo 931+932 năm 2019 |
| `QCVN-02-2020-BCT.txt` | QCVN 02:2020/BCT an toàn bồn chứa LPG, kèm TT 32/2020/TT-BCT | Công báo 1153+1154 năm 2020 |
| `QCVN-01-2020-BCT.txt` | QCVN 01:2020/BCT yêu cầu thiết kế cửa hàng xăng dầu, kèm TT 15/2020/TT-BCT | Công báo 675+676 năm 2020 |
| `QCVN-06-2022-BXD-SD1-2023.txt` | QCVN 06:2022/BXD đã hợp nhất Sửa đổi 1:2023 | VBHN 92/2026/VBHN-TT-BXD, ngày 28/9/2026 |

Chữ rút từ PDF đã ký số; bảng nhiều cột có thể lệch hàng, công thức có thể mất ký hiệu. Gặp bảng lệch thì mở PDF gốc.

`rieng/`: để tiêu chuẩn bạn có quyền dùng (TCVN 7336, 7568-14, 13456, 7435-1, 5687...), dạng `.txt` hoặc `.pdf`. Công trình dầu khí, nhiệt điện: bộ mặc định là QCVN 01:2019/BCA, QCVN 02:2020/BCT, TCVN 5307:2009, NFPA 13, NFPA 15, NFPA 850; ba quyển NFPA và TCVN 5307 bạn phải tự bỏ vào đây. Thư mục này không đưa lên git vì TCVN, NFPA, API có bản quyền. Tên tệp nên chứa số hiệu: `TCVN-7336-2021.pdf`. Có tệp nào thì `tra.py` và phép kiểm trích dẫn dùng được ngay tệp đó; chưa có thì mọi yêu cầu dựa trên tiêu chuẩn đó bị đánh dấu "chưa đối chiếu bản gốc".
