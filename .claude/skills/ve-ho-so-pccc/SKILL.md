---
name: ve-ho-so-pccc
description: Điều phối các sub agent vẽ mới bộ bản vẽ AutoCAD (DXF/DWG) hệ thống PCCC cho hồ sơ thẩm định - khảo sát mặt bằng, tra chuẩn, tổng mặt bằng, báo cháy, chữa cháy nước, khí bọt, thoát nạn, hút khói, soát lỗi. Dùng khi người dùng bảo "vẽ hồ sơ PCCC", "lập bản vẽ thẩm định", "vẽ báo cháy/sprinkler/thoát nạn cho công trình này". Sửa DWG có sẵn thì dùng ho-so-tham-dinh-pccc:dieu-chinh-ban-ve-tham-dinh-pccc.
---

# Vẽ hồ sơ PCCC bằng sub agent

Phiên chính điều phối, giữ `du-an.json` và nói chuyện với người dùng. Agent vẽ không hỏi được người dùng, nên câu hỏi của chúng đi qua báo cáo. Quy ước chung: [references/quy-uoc.md](references/quy-uoc.md).

## Trình tự
1. **Đầu vào.** Tạo `ho-so/<tên>/{dau-vao,ve,ban-ve}`; `pip install -r requirements.txt` nếu thiếu. Cần tối thiểu: mặt bằng kiến trúc, công năng, số tầng, chiều cao. Chưa có mặt bằng thật thì hỏi, không dựng công trình tưởng tượng làm hồ sơ.
2. **Khảo sát:** gọi `pccc-khao-sat-mat-bang`. Xem ảnh nền cạnh bản gốc trước khi đi tiếp.
3. **Chốt thiết kế với người dùng**, một lượt hỏi gộp: nhóm công năng, bậc chịu lửa, nhóm nguy cơ; phòng nào có đầu báo, chữa cháy, căn cứ miễn; khoảng cách đầu phun; bảng DN; Q, H, bể; hệ nào phải có. Mỗi câu nêu phương án, điều khoản, hệ quả. Ghi vào `du-an.json`.
4. **Tra chuẩn:** gọi `pccc-tra-chuan` với danh sách mã `chua_co` và `thu_cap` cần cho dự án; dán kết quả vào mục `tieu_chuan`.
5. **Vẽ song song** trong một lượt gọi: `pccc-bao-chay`, `pccc-chua-chay-nuoc`, `pccc-thoat-nan`, thêm `pccc-hut-khoi`, `pccc-chua-chay-khi-bot`, `pccc-tong-mat-bang` khi công trình có. Mỗi hệ một file nên không giẫm nhau. Lời giao việc gồm: thư mục hồ sơ, tầng, quyết định đã chốt, việc không làm.
6. **Khớp liên động và vị trí.** Chạy `kiem_tra` với mọi DXF trong một lệnh: thiết bị trần trùng chỗ giữa các hệ là LOI; giữ đầu phun, dời đầu báo trong bán kính cho phép. Gộp tín hiệu, tải, lưu lượng từ các báo cáo; gửi phần liên quan cho agent cần sửa. Danh mục bản vẽ lập sau cùng.
7. **Soát:** gọi `pccc-kiem-tra-ban-ve`, giao lỗi về đúng agent, soát lại phần đã sửa. Lỗi nặng còn thì chưa giao.
8. **Xuất:** `python -m pccc_ve.xuat pdf …` và `dwg …`. Không có ODA File Converter thì giao DXF; AutoCAD mở trực tiếp và SAVEAS sang DWG.

Chỉ cần một hệ thì bỏ các bước không liên quan, nhưng giữ bước 7.

## Báo cáo cho người dùng
File và số tờ · số lượng chính · còn phải quyết gì · trị số chưa đối chiếu bản gốc · mức đã kiểm (máy bao nhiêu tờ, mắt bao nhiêu tờ). Còn nhãn "BẢN NHÁP" thì nói rõ chưa nộp được. Bản vẽ là bản thiết kế hỗ trợ: người có chứng chỉ hành nghề phải kiểm và ký.
