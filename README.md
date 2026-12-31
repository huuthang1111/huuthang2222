# Sub agent vẽ hồ sơ thẩm định PCCC

Bộ agent cho Claude Code, vẽ bản vẽ PCCC ra DXF. AutoCAD mở trực tiếp; lưu sang DWG bằng SAVEAS hoặc ODA File Converter.

## Dùng
1. `pip install -r requirements.txt`, mở Claude Code tại thư mục này (agent chỉ nạp khi mở phiên mới).
2. Đặt mặt bằng kiến trúc (DXF tốt nhất) vào `ho-so/<tên>/dau-vao/`.
3. Gõ `/ve-ho-so-pccc` hoặc nói "vẽ hồ sơ PCCC cho công trình này". Gọi riêng một hệ: "dùng agent pccc-bao-chay vẽ lại tầng 2".

| Agent | Việc | Mã tờ |
|---|---|---|
| `pccc-khao-sat-mat-bang` | Mặt bằng kiến trúc → `du-an.json` | |
| `pccc-tra-chuan` | Tra điều khoản, trích nguyên văn | |
| `pccc-tong-mat-bang` | Đường xe chữa cháy, khoảng cách, trụ ngoài nhà, ký hiệu, danh mục | TM |
| `pccc-bao-chay` | Báo cháy, âm thanh, liên động | BC |
| `pccc-chua-chay-nuoc` | Sprinkler, họng nước, trạm bơm | CC |
| `pccc-chua-chay-khi-bot` | Khí, bọt | CK |
| `pccc-thoat-nan` | Tuyến thoát nạn, đèn, bình chữa cháy | TN |
| `pccc-hut-khoi` | Hút khói, cấp bù, tăng áp | HK |
| `pccc-kiem-tra-ban-ve` | Soát độc lập, không sửa | |

## Thử nhanh
```
python mau/tao_mau.py
python mau/ve_bao_chay.py mau/du-an.json ho-so/thu
python mau/ve_chua_chay.py mau/du-an.json ho-so/thu
python -m pccc_ve.kiem_tra mau/du-an.json ho-so/thu/BC.dxf ho-so/thu/CC.dxf
python -m pccc_ve.xuat pdf ho-so/thu/BC.dxf ho-so/thu
```

## Trị số tiêu chuẩn
`pccc_ve/tieu-chuan.json` ghi trạng thái từng số. Hiện **chưa số nào đối chiếu bản gốc**: một phần lấy từ nguồn thứ cấp, phần còn lại để trống. Bản vẽ dùng số chưa đối chiếu tự mang nhãn "BẢN NHÁP". Đưa văn bản gốc cho `pccc-tra-chuan` để đối chiếu; số riêng của dự án đặt ở mục `tieu_chuan` trong `du-an.json`.

## Giới hạn
- Đã thử bằng ezdxf, chưa mở thử trong AutoCAD thật; chưa chuyển DWG vì máy phát triển không có ODA File Converter.
- Không tính thủy lực, lượng khí, lưu lượng hút khói, độ rọi. Các số này là đầu vào.
- Kiểm tra máy bắt được: vùng hở, thiết bị chồng, đứt tuyến, quãng đường tới bình và nút ấn, cột chắn cửa, thiết bị trần trùng chỗ giữa các hệ, từ cấm, thiếu chú thích, sai tỷ lệ. Không thay cho người soát.
- Người có chứng chỉ hành nghề phải kiểm và ký trước khi nộp.
