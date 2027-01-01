# Căn cứ kỹ thuật cho hồ sơ mẫu (tra ngày 01/01/2027)

## A. Đã mở bản gốc (trích dẫn được, ghi đúng điều, bảng)
Văn bản dạng chữ nằm ở `VB=/tmp/claude-0/s/125435297528/scratchpad/vb`:
| Văn bản | File chữ | Nguồn |
|---|---|---|
| QCVN 06:2022/BXD + SĐ1:2023, hợp nhất 92/2026/VBHN-TT-BXD ngày 28/9/2026 | `VB/q06.txt` | datafiles.chinhphu.vn/cpp/files/vbpq/2026/10/92-vbhn-bxd.signed.pdf |
| QCVN 10:2025/BCA (TT 103/2025/TT-BCA, hiệu lực 30/12/2025) | `VB/q10.txt` | congbao.chinhphu.vn, Công báo 1595-1598 ngày 20/11/2025 |
| NĐ 347/2026/NĐ-CP (thân, PL III, IV, VIII) | `VB/nd347_*.txt` | datafiles.chinhphu.vn |
Bảng hay dùng: q06.txt Bảng 4 (dòng ~1176), A.1 (~4076), PL C (~5079), PL D (~5236), E.2 (~5845), G.1.3 (~6617), G.7 (~6786), H.9 (~7435), H.11 (~7601), Bảng 16 và 6.2 (~3624). q10.txt Bảng A.1 (~836), A.3 (~1362), B.1 (~1729), C.1, D.1, E.1, F.1, G.1, H.1-H.7 (từ ~2199), H.3 trạm bơm (~2965).

## B. TCVN chưa mở được bản gốc (trang chứa bị chặn mạng). Số lấy qua công cụ tìm kiếm, phải ghi "chưa đối chiếu bản gốc" trong báo cáo nội bộ
### TCVN 14496:2025 (kho hàng trên giá đỡ cao trên 5,5 m đến 25 m; biên soạn theo SP 241.1311500.2015; QĐ 2982/QĐ-BKHCN ngày 01/10/2025)
- Mục 5, hệ MỘT tầng đầu phun dưới mái: phòng cao ≤ 14 m, hàng cao ≤ 12,5 m; diện tích tính ≥ 90 m2; tán cách đỉnh hàng ≥ 0,9 m; RTI ≤ 45; q5,5 = 5,3 l/s (nhóm 5), 6,5 l/s (nhóm 6), hệ số Ψ = 0,06 khi phòng cao trên 6,4 đến 14 m.
- Mục 6, hệ NHIỀU tầng đầu phun (trong giá đỡ + dưới mái), hàng cao đến 25 m:
  - Tấm chắn ngang đặc, không cháy, thép dày ≥ 0,6 mm hoặc tấm xi măng ≥ 10 mm, bước theo cao ≤ 4,5 m, che kín toàn bộ mặt cắt ngang giá đỡ kể cả khe giữa hai giá ghép đôi.
  - Đầu phun trong giá đặt dưới tấm chắn: tán cách đỉnh hàng ≥ 0,05 m; phần tử nhạy nhiệt cách tấm chắn 0,08-0,3 m; diện tích bảo vệ 3,0 m2/đầu (Bảng 4); cường độ ở 0,1 MPa: 0,3 (lỗ 12 mm), 0,4 l/s.m2 (lỗ 15 mm).
  - Bảng 6, cường độ tối thiểu dưới tấm chắn, l/s.m2, theo bước tấm chắn đến 2,0 / trên 2,0-3,0 / trên 3,0-4,5 m: hàng không cháy trong bao bì cháy 0,20 / 0,30 / 0,40; **vật liệu rắn cháy 0,24 / 0,36 / 0,50**; sản phẩm cao su 0,40 / 0,60 / 0,80.
  - Mục 6.10: Q_giá = A × B × n × i; A chiều dài đoạn tính (pallet phẳng 15 m, có trụ 12 m, thùng kim loại 8 m), B bề rộng lớn nhất của giá ghép đôi, n số tầng tấm chắn theo chiều cao, i theo Bảng 6.
  - Dưới mái: i ≥ 0,12 khi hàng cao ≤ 16 m, ≥ 0,18 khi trên 16 m; khi tầng hàng trên cùng do đầu phun dưới mái bảo vệ thì i ≥ 0,16 và đỉnh hàng cách mái ≤ 10 m; diện tích tính ≥ 90 m2. Tổng Q = Q_giá + Q_mái (6.13).
  - Mục 4.8: thời gian cấp nước ≥ 1 giờ.
### TCVN 7336:2021
- Bảng 1 nhóm 2: i = 0,12 l/s.m2; Q ≥ 30 l/s; diện tích tính 120 m2; 60 min; khoảng cách đầu phun ≤ 4 m; S ≤ 12 m2/đầu. Nhóm 2 tải trọng cháy trên 1 400 MJ/m2 nhân 1,5; trên 2 200 nhân 2,5. Bảng 1 áp dụng phòng cao đến 10 m; cao hơn thì tăng.
### TCVN 7568-14:2025 (thay TCVN 5738)
- Khói kiểu điểm trần phẳng: mọi điểm cách đầu ≤ 7,2 m; hai đầu ≤ 10,2 m; cách tường 0,5-5,1 m; cách trần ≤ 0,6 m khi trần 4-15 m; mái dốc: cách đỉnh 0,5-1,5 m. Khói tia chiếu: dùng đến 40 m, tia cách mái 0,025-0,6 m. Kiểu hút: loại A 30 m, B 18 m, C 12 m, bán kính lỗ hút 6,5 m. Khói không lên tới mái thì thêm đầu ở cao độ trung gian.
