# Nội dung phải chứng minh trong hồ sơ

Dùng cho `pccc-thiet-ke` (lập) và `pccc-tham-dinh-vien` (kiểm). Mỗi dòng áp dụng phải có đủ: căn cứ (điều, bảng) → yêu cầu → số thiết kế → tờ thể hiện. Dòng không áp dụng phải có lý do.

Số bảng ghi ở đây lấy từ skill sẵn có hoặc để định hướng tra. **Mở bản gốc trước khi trích vào hồ sơ.** QCVN 10:2025 và QCVN 06 hợp nhất có sẵn: `python <skill to-doi-pccc>/scripts/tra.py --bang H.5 --vb 10`.

## 0. Dữ liệu gốc, mọi tờ phải khớp
Công năng và nhóm F · chiều cao PCCC, số tầng nổi và hầm · diện tích, khối tích · bậc chịu lửa · cấp nguy hiểm cháy kết cấu · hạng nguy hiểm cháy nổ gian phòng và nhà (kèm tính tải trọng cháy) · số người và cách tính · nhóm nguy cơ cháy theo TCVN 7336.
Sai một mục ở đây kéo sai mọi mục dưới, nên kiểm trước.

## 1. Giao thông, khoảng cách, ngăn cháy lan
- Đường xe chữa cháy: rộng, tĩnh không, tải trọng, bán kính quay, chỗ quay đầu của đường cụt; bãi đỗ theo chiều cao nhà (QCVN 06 mục 6, Bảng 14 và 16).
- Lối vào từ trên cao, lối lên mái, thang chữa cháy ngoài nhà, thang máy chữa cháy.
- Khoảng cách tới từng nhà, công trình, ranh giới đất; tỷ lệ lỗ hở tường ngoài (Phụ lục E, Bảng E.3). Kho, bồn chất cháy: khoảng cách theo chuẩn riêng.
- Khoang cháy: diện tích, số tầng cho phép (Phụ lục H, vd Bảng H.9); mức tăng khi có chữa cháy tự động.
- Tường, sàn, cửa, van ngăn cháy; bịt lỗ xuyên; chống lan qua mặt ngoài, giếng kỹ thuật, trần treo.

## 2. Bậc chịu lửa, công năng
- Giới hạn chịu lửa từng cấu kiện, cách bảo vệ kết cấu thép và căn cứ thử nghiệm.
- Gian hạng A, B: vị trí, kết cấu thoát nổ, thông gió, thiết bị điện phòng nổ.
- Phòng điều khiển, trạm bơm, máy phát, phòng điện: vị trí, ngăn cháy, lối ra trực tiếp.

## 3. Thoát nạn, chiếu sáng sự cố
- Số lối ra từng phòng, tầng, nhà; phân tán; chiều rộng theo số người (Phụ lục G; điều 3.2.8).
- Khoảng cách thoát nạn đo theo đường đi thật; hành lang cụt; loại buồng thang và số lượng.
- Chiều mở cửa, cửa tự đóng, khóa điện nhả khi có cháy; vật liệu hoàn thiện (Phụ lục B, Bảng B.8).
- Đèn chỉ dẫn, chiếu sáng sự cố: vị trí, độ rọi, thời gian (TCVN 13456).

## 4. Hệ thống PCCC
- **Phải trang bị gì:** đối chiếu từng hạng mục với QCVN 10:2025/BCA. Lỗi nặng nhất là thiếu hẳn một hệ thống.
- **Báo cháy** (TCVN 7568-14:2025): loại đầu theo môi trường, chiều cao; khoảng cách; nút ấn, chuông đèn; loop, mô đun; ắc quy, sụt áp; liên động.
- **Nước ngoài nhà, trong nhà** (QCVN 10:2025 Phụ lục B, C, H; QCVN 06 mục 5 còn bảng tương tự, lệch nhau thì nêu cả hai): lưu lượng, số tia, bán kính trụ và họng, thời gian, áp lực.
- **Tự động** (TCVN 7336:2021): nhóm nguy cơ, cường độ, diện tích tính, chiều cao xếp hàng và chiều cao phòng, đầu bất lợi, van khu vực, vùng phủ quanh vật cản.
- **Bơm, bể:** Q và H cho tổ hợp đám cháy bất lợi nhất; bơm dự phòng; nguồn thứ hai; bù áp; dung tích, thời gian phục hồi; họng tiếp nước từ xe.
- **Khí, bọt, sol-khí:** nồng độ hoặc cường độ, độ kín, xả áp, trễ xả và an toàn người.
- **Hút khói, tăng áp, cấp bù** (QCVN 06 Phụ lục D): khu phải có, lưu lượng, vùng khói, vị trí miệng, quạt chịu nhiệt, van.
- **Điện cho PCCC:** hai nguồn, tự chuyển, cáp chống cháy, đủ tải máy phát.
- **Ma trận liên động:** báo cháy → bơm, quạt, van, thang máy, cửa, thông gió, loa. Khớp sơ đồ từng hệ.

## 5. Phương tiện ban đầu, truyền tin
- Bình chữa cháy theo QCVN 10 điều 2.6, dẫn tới TCVN 7435-1 điểm 6, 7: loại, số lượng, khoảng cách di chuyển; không cộng dự trữ 10%. Mức 25 m ở điều 2.6.5 chỉ dành cho công trình đang thi công.
- Dụng cụ phá dỡ, mặt nạ lọc độc, phương tiện cứu người, truyền tin báo cháy: áp dụng theo loại công trình.

## Lý do hồ sơ hay bị trả
Thiếu hệ thống bắt buộc · một thông số có nhiều giá trị · trích văn bản hết hiệu lực hoặc sai số bảng · có vùng bảo vệ mà thiếu ống, cáp nối · tính toán không chỉ rõ khu bất lợi trên bản vẽ · nội dung chép từ dự án khác · giải trình ghi đã sửa nhưng tờ chưa đổi · thiếu xác nhận, chữ ký.
