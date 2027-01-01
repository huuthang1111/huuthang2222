# Bảng giải pháp PCCC, hồ sơ mẫu NX + NK

Lập 01/01/2027. Tài liệu nội bộ cho bước tính toán và bước bản vẽ; không đưa nguyên văn vào hồ sơ nộp.

**Ký hiệu nguồn**
- `[G]` đã mở bản gốc tại đúng điều: QCVN 06:2022/BXD và Sửa đổi 1:2023 (bản hợp nhất 92/2026/VBHN-TT-BXD), QCVN 10:2025/BCA, NĐ 347/2026/NĐ-CP Phụ lục III. Viết tắt Q06, Q10.
- `[T]` số TCVN lấy qua công cụ tìm kiếm, **chưa đối chiếu bản gốc**. Danh sách ở mục 11.
- "Phương án chọn" nghĩa là phương án chọn cho hồ sơ mẫu. Phương án khác ở mục 10.

Toạ độ: "nội bộ" gốc tại góc Tây - Nam của nhà (NX trục 1-A; NK trục A-1); "TMB" gốc góc Tây - Nam khu đất. x hướng Đông, y hướng Bắc, đơn vị m.

## 0. Dữ liệu gốc
Nguồn: `du-an.json` (bản đã đổi chiều cao NX). Cột cuối là kết quả kiểm với quy chuẩn.

| Nhà | Nhóm / hạng / bậc / cấp | S m2 | V m3 | Cao rãnh thu - đỉnh m | Người | Kiểm |
|---|---|---|---|---|---|---|
| NX | F5.1 / C (gian chính C3, 900 MJ/m2) / IV / S0 | 4 320 | 47 952 | 10,5 - 11,7 | 150 | V tính theo mặt ngoài bao che (A.1.2.2 Q06) khoảng 48 700, vẫn trong bậc > 20 đến ≤ 50 nghìn m3 `[G]` |
| NK | F5.2 / C (gian C1) / IV / S0 | 3 456 | 45 619 | 12,0 - 14,4 | 15 | V theo mặt ngoài khoảng 46 400, cùng bậc |
| TB | F5.1 / D / II / S0 | 96 | 432 | 4,5 | không thường xuyên | |
| BN | bể ngầm 2 ngăn 24 x 10 | 240 | | | | thiếu chiều sâu |
| ND | F5.1 / C / II / S0 | 96 | 432 | 4,5 | không thường xuyên | |
| NS | F5.1 / C / IV / S0, mái che hở 4 phía | 84 | 336 | 4,0 | không thường xuyên | |
| BV | F4.3 / - / II / S0 | 30 | 99 | 3,3 | 2 đến 3 | số người chưa có trong dữ liệu |

- **Chiều cao PCCC** (1.4.9 Q06): nhà không có cửa sổ trên cao thì bằng nửa tổng khoảng cách từ mặt đường đến sàn và đến trần. NX khoảng 5,9 m, NK khoảng 7,2 m, cộng chênh cốt sân - nền. Cả hai dưới 12 m. Thiếu cốt sân và cốt nền, xem mục 10.
- **Hạng gian phòng** (Bảng C.1 Q06): C3 từ 181 đến 1 400 MJ/m2; C1 trên 2 200 MJ/m2. NK chứa 3 584 pallet x 350 kg = 363 kg hàng/m2 sàn, nên C1. Phải có tính tải trọng cháy kèm khối lượng từng vật liệu. Hạng nhà theo C.2.3.
- **Nhóm nguy cơ**: NX nhóm 2 (tải trọng cháy 900 ≤ 1 400 MJ/m2, không nhân hệ số) `[T]` TCVN 7336:2021 Bảng 1, 3. NK tính theo TCVN 14496:2025 mục 6, loại hàng "vật liệu rắn cháy" `[T]`.
- **Diện thẩm định**: NX hạng C, V ≥ 15 000 m3, S ≥ 2 000 m2 (mục 9 điểm d); NK hạng C, V ≥ 15 000 m3, S ≥ 2 000 m2 (mục 10) Phụ lục III NĐ 347/2026 `[G]`.

### 0.1 Ba điểm đổi so với định hướng ban đầu
1. **Cao độ tấm chắn trong kho.** Mục 6.14 TCVN 14496 `[T]` chỉ cho đầu phun dưới mái bảo vệ hàng đặt trên tấm chắn trên cùng khi lớp hàng đó **cao đến 1 m**. Tấm chắn ở +6,0 với 3 m hàng phía trên (đến +9,0) không thoả. Phương án chọn: tấm chắn ở **+3,0 và +7,5**; mỗi kiện kể cả pallet cao ≤ 1,00 m; đỉnh hàng cao nhất +8,50.
2. **Vùng khói trong kho không dùng màn.** Màn treo tại y = 36 cắt ngang kệ và hàng, không hạ được đến chiều dày lớp khói (D.7 Q06). Phương án chọn cho NK: chia 2 vùng bằng tính toán theo D.7 đoạn 2, bật đồng thời toàn bộ quạt. NX vẫn dùng màn cố định.
3. **NX cao 11,7 m** nên: bắt buộc đầu báo cháy (1.5.6 Q10 chỉ miễn khi ≤ 10 m); thông số sprinkler lấy bảng phòng cao trên 10 m; phải có lối lên mái (A.1.3.1 Q06); tia nước đặc ≥ 11,7 m.

## 1. Nhóm 1: giao thông, khoảng cách, ngăn cháy lan

| Hạng mục | Yêu cầu, căn cứ | Giải pháp, số thiết kế | Cần tính | Tờ |
|---|---|---|---|---|
| Đường xe chữa cháy, chung | Rộng thông thuỷ ≥ 3,5 m (6.2.1.1); tĩnh không ≥ 4,5 m (6.2.1.3); dốc ≤ 1:8,3 (6.2.4); chịu tải xe chữa cháy (6.2.9) `[G]` | Đường 7 / 10 / 7 / 14 / 7 / 7 m, bao quanh NX và NK; cổng chính 12 m, cổng phụ 7 m. Không có kết cấu chặn phía trên | | PC-02 |
| Đường cụt | Cụt > 46 m phải có bãi quay (6.2.5) `[G]` | Đoạn cụt dài nhất: đường Tây, y = 95 đến 119, dài 24 m | | PC-02 |
| Mép đường đến tường NX, NK | ≤ 5 m khi chiều cao PCCC < 12 m (6.2.2.3 c) `[G]` | 4,0 m ở cả 4 mặt của NX và NK | | PC-02 |
| Mép đường đến TB, ND, NS, BV | Nhà F5 hạng C, D quy mô không vượt giới hạn bậc V: chỉ cần đường tiếp cận như 6.2.2.1, mọi điểm ≤ 60 m; BV F4 ≤ 15 m cũng vậy `[G]` | TB, ND, NS cách mép đường 6,0 m; BV cách đường trục giữa 9,0 m. Đề nghị dời TB, ND, NS về y = 100 để còn 5,0 m | | PC-02 |
| Bãi đỗ xe chữa cháy NX | Bảng 16, V > 28 400 đến ≤ 56 800 m3, có sprinkler: ≥ 1/6 chu vi và ≥ 15 m `[G]` | 276 / 6 = 46,0 m. Bãi mặt Nam, nội bộ x = 0 đến 46, TMB x = 20 đến 66, y = 26 đến 32, cách tường 4 m (6.2.3: 2 đến 10 m). Lối tiếp cận: cửa x = 13,5; 27; 40,5, bước 13,5 ≤ 20 m (6.3.5) | | PC-02 |
| Bãi đỗ xe chữa cháy NK | Như trên `[G]` | 240 / 6 = 40,0 m. Hai bãi mặt Tây trên đường 14 m, TMB x = 122 đến 128: bãi 1 nội bộ y = 0 đến 20 (cửa y = 7 và 13,5); bãi 2 y = 52 đến 72 (cửa y = 70). Không đặt ở mặt Nam vì xe hàng đỗ tại 4 cửa xuất nhập (6.2.7) | | PC-02 |
| Lối vào từ trên cao | 6.3.2 không cho bố trí ở phòng kho; chú thích 6.3.5 cho phép phương án tiếp cận khác `[G]` | Nhà 1 tầng: lực lượng chữa cháy vào qua cửa đi, cửa cuốn ngang mặt đất đối diện bãi đỗ. Ghi rõ phương án trên tờ | | PC-02 |
| Dấu hiệu bãi, đường | 6.2.8: vạch phản quang bước ≤ 5 m, biển nền trắng chữ đỏ ≥ 50 mm, cao 1,0 đến 1,5 m, cách nhau ≤ 15 m `[G]` | Kẻ vạch và biển cho 3 bãi | | PC-02 |
| Lối lên mái NX, NK | A.1.3.1: cao ≥ 10 m đến diềm mái, mỗi 40 000 m2 mái 1 lối; nhà 1 tầng dùng thang thép hở ngoài nhà; 6.11: thang P1 rộng 0,7 m, lồng bảo hiểm từ cao độ 10 m, chiếu tới có lan can ≥ 0,6 m, cách cửa sổ ≥ 1,0 m; 6.14 lan can mái `[G]` | NX 01 thang P1 tại tường Bắc, nội bộ x = 86. NK 01 thang P1 tại tường Tây, nội bộ y = 60. Lan can mái tại đầu thang và lối ra quạt | | PC-06, PC-08 |
| Thang máy chữa cháy, họng khô | 6.13 và 2.4.4 Q10: nhà > 28 m `[G]` | Không áp dụng, nhà 1 tầng | | |
| NX - NK | Bảng E.2, bậc IV S0 - IV S0 hạng C: 9 m; 6 m khi cả hai có chữa cháy tự động (chú thích 3) `[G]` | 22,0 m | | PC-02 |
| NX - TB, ND, NS | Bảng E.2: 9 m `[G]` | 17,0 m (16,0 m nếu dời về y = 100) | | PC-02 |
| ND - NS; TB - ND | 9 m `[G]` | 10,0 m; 32,0 m | | PC-02 |
| NS - NK | 9 m `[G]` | 30,0 m | | PC-02 |
| BV - NX; BV - NK | Bảng E.1, nhà sản xuất IV S0 - F4.3 bậc II S0: 12 m `[G]` | 23,0 m; khoảng 35 m theo đường chéo | | PC-02 |
| Ranh giới đất, NX, NK | Bảng E.3, F5 hạng C: > 9 m thì không yêu cầu giới hạn chịu lửa tường ngoài và lỗ mở `[G]` | NX: Tây 20, Nam 36 m. NK: Đông 15, Bắc 16, Nam 36 m. Đường quy ước giữa NX và NK: 11 m mỗi bên | | PC-02 |
| Ranh giới đất, nhà phụ | F5 hạng C: > 3 đến ≤ 9 m: yêu cầu 0; nhóm còn lại > 3 m: 0 `[G]` | TB 15, ND 15, NS 16 m; BV mặt Nam 8 m. ND - NS: đường quy ước 5 m mỗi bên | | PC-02 |
| Khoang cháy NX | Bảng H.9, hạng C bậc IV S0 1 tầng: 10 400 m2; nếu xếp chế biến gỗ: 5 200 m2. Bậc IV không được tăng khi có chữa cháy tự động (H.4.1) `[G]` | 1 khoang 4 320 m2, thoả cả hai trị số, không phụ thuộc sprinkler | | PC-05 |
| Khoang cháy NK | Bảng H.11, bậc IV S0 1 tầng: 7 800 m2; nếu xếp kho gỗ thành phẩm, Bảng H.12: 4 800 m2. Chiều cao tại gối đỡ mái ≤ 25 m `[G]` | 1 khoang 3 456 m2, thoả cả hai trị số | | PC-07 |
| Kho kệ cao | A.1.3.10: nhà 1 tầng, bậc I đến IV, cấp S0 `[G]` | NK đứng riêng, 1 tầng, IV, S0 | | PC-07 |
| Phòng trong NX | 4.5: khác nhóm công năng, bậc IV: ≥ EI 15; 1.5.10 Q10: vách ≥ EI 15 mới tính là gian phòng riêng `[G]` | Phòng kỹ thuật điện (C3, 45 m2): vách EI 45, cửa EI 30 tự đóng. Văn phòng, thay đồ: vách EI 15, cửa EI 15 tự đóng. Trần khối phụ EI 15, vật liệu không cháy | | PC-05 |
| Lỗ xuyên | 4.12: chèn bịt không giảm khả năng chịu lửa `[G]` | Chi tiết chèn bịt ống, cáp qua vách EI 45 và EI 15 | | PC-29 |
| Chống lan mặt ngoài | 4.32, 4.33 `[G]` | Không áp dụng: 1 tầng, mỗi nhà 1 khoang cháy | | |

## 2. Nhóm 2: bậc chịu lửa, công năng

| Hạng mục | Yêu cầu, căn cứ | Giải pháp | Cần tính | Tờ |
|---|---|---|---|---|
| Khung NX, NK bậc IV | Bảng 4: cột, bộ phận chịu lực R 15; giàn, dầm mái R 15. Mức R 15 cho phép thép không bọc nếu thử hoặc tính ≥ R 8, hoặc Am/V ≤ 250 m-1 `[G]` | Cột, kèo, giằng ổn định không bọc, mọi tiết diện Am/V ≤ 250 m-1. Chú ý giằng thép góc mảnh và thép hộp mỏng hay vượt 250 | Bảng Am/V từng tiết diện | PC-05, PC-07 |
| Xà gồ NX, NK | Chú thích 2 Bảng 4: không quy định khi mặt dưới cách sàn ≥ 10 m, vật liệu không cháy, có chữa cháy tự động, tải phụ treo ≤ 10 kg/m2 `[G]` | Đáy xà gồ NX +10,15 m; NK trên +11,6 m. Ống nhánh, máng cáp treo xà gồ: cộng tải đủ nước ≤ 10 kg/m2. Ống chính, quạt, màn ngăn khói treo vào kèo | Tải treo kg/m2 | PC-05, PC-07 |
| Tấm lợp, tường bao | Chú thích 2, 6 Bảng 4; cấp S0 yêu cầu K0 (Bảng 5) `[G]` | Tôn; cách nhiệt không cháy. Không dùng lõi xốp cháy | | PC-05, PC-07 |
| Tấm lợp lấy sáng | Chú thích Bảng H.4 Q10: lỗ mở mái từ 2,5 % diện tích `[G]` | Hai nhà rộng 48 m ≤ 60 m nên vẫn dùng Bảng H.3, có hay không có lỗ mở | | |
| Nhà bậc II: TB, ND, BV | Bảng 4: cột R 90, mái R 15, tường ngoài E 15 `[G]` | Khung bê tông cốt thép, tường xây | | kiến trúc |
| Gian hạng A, B | `[G]` A.1.2.7 | Không có | | |
| TB | Hạng D; 5.8.6 TCVN 7336 `[T]`: REI 45 khi kề khu vực khác | Nhà riêng. Khu bồn dầu bơm diesel có gờ chặn. Cửa mở trực tiếp ra ngoài; biển có đèn "TRẠM BƠM CHỮA CHÁY"; điện thoại về phòng trực | | PC-19 |
| ND | 2.3.3, Bảng 1, 2 `[G]` | Chia phòng: phân phối điện, máy phát; vách EI 45, cửa EI 30; mỗi phòng ra thẳng ngoài; gờ chặn dầu | | PC-27 |
| BV, phòng trực | 6.17.1: bắt buộc khi nhà sản xuất, kho > 18 000 m2. Tổng ở đây 7 776 m2, không thuộc diện. Trang bị theo 6.17.2 (≥ 6 m2, lối ra trực tiếp) để trực báo cháy `[G]` | Cả nhà 30 m2 dùng làm phòng trực, 1 cửa ra thẳng ngoài. Đặt trung tâm báo cháy, bảng theo dõi bơm, quạt, sơ đồ mặt bằng | | PC-20 |
| NS | Không có quy định riêng cho chỗ sạc xe nâng trong Q06, Q10 `[G]` (đã dò toàn văn) | Mái che không cháy, hở 4 phía, cách nhà gần nhất 10 m; cắt điện sạc khi có báo cháy; khoảng trống quanh trụ sạc | | PC-27 |

## 3. Nhóm 3: thoát nạn, chiếu sáng sự cố

| Hạng mục | Yêu cầu, căn cứ | Số thiết kế | Tờ |
|---|---|---|---|
| NX, số lối ra | ≥ 2 (3.2.5 c, f: > 25 người hoặc > 1 000 m2) `[G]` | 10 cửa 1,4 x 2,2 m | PC-05 |
| NX, phân tán | ≥ 1/2 đường chéo; 1/3 khi có sprinkler toàn nhà (3.2.8) `[G]` | Đường chéo 102,0 m; hai cửa Nam x = 13,5 và Bắc x = 76,5 cách 79 m | PC-05 |
| NX, chiều rộng | Bảng G.7, nội suy V = 47 952: 190,9 người/m. Không tăng theo G.2.2.1 vì chiều cao PCCC < 12 m. 3.2.9: ≥ 1,2 m khi > 50 người `[G]` | 150 / 190,9 = 0,79 m cần thiết. Loại 1 cửa: còn 9 x 1,4 = 12,6 m. Cửa 2 cánh: **cả hai cánh mở tự do bằng thanh đẩy**, không chốt, vì 3.2.9 chỉ tính cánh mở | PC-05 |
| NX, khoảng cách | Bảng G.3, C3, S0, mật độ ≤ 1 người/m2, nội suy 175,9 m; G.1.3.3 phòng cao đến 12 m tăng 20 %: 211,1 m `[G]` | Điểm xa nhất nội bộ (58,5; 24): 30,4 m khi chưa có bố trí máy. Vẽ lại theo đường đi thật giữa dây chuyền | PC-05 |
| NK, số lối ra | ≥ 2 (3.2.5 f: > 1 000 m2) `[G]` | 10 cửa 1,2 x 2,2 m | PC-07 |
| NK, phân tán | Như trên | Đường chéo 86,5 m; cửa Nam x = 3 và Bắc x = 36 cách 79 m | PC-07 |
| NK, chiều rộng | Bảng G.7 nội suy 186,2 người/m; ≥ 0,9 m (G.2.2.1) `[G]` | 15 người: cần 0,08 m, lấy tối thiểu 0,9 m; có 1,2 m mỗi cửa | PC-07 |
| NK, khoảng cách | Bảng G.3 nội suy 171,2 m; phòng cao đến 18 m tăng 30 %: 222,6 m `[G]` | Đo theo lối đi giữa kệ, điểm xa nhất (25,5; 28,2): 32,8 m | PC-07 |
| NK, lối đi | 3.3.6: cao ≥ 2,0 m, rộng ≥ 1,0 m `[G]` | Lối đi 3,3 m; lối ngang khoang 10: y = 40,7 đến 43,4, rộng 2,7 m, cao thông thuỷ sau khi trừ tấm chắn, ống, đầu phun ≥ 2,5 m; lối sát tường 1,1 m | PC-07 |
| Phòng trong NX | 3.2.1 c: cho phép ra qua gian phòng liền kề không phải hạng A, B `[G]` | Cửa từng phòng mở vào xưởng, rộng ≥ 0,9 m | PC-05 |
| TB, ND, NS, BV | 3.2.5, 3.2.6.2: cho phép 1 lối ra `[G]` | ≥ 1 cửa ra ngoài ≥ 0,9 m mỗi phòng; gian bơm chìm có thang rộng ≥ 0,9 m | PC-19, PC-27 |
| Cửa thoát nạn | 3.2.10 mở ra ngoài; 3.2.11: khu vực có hút khói cưỡng bức dùng cửa đặc, tự đóng, khe chèn kín `[G]` | Áp dụng 20 cửa NX, NK | PC-05, PC-07 |
| Vật liệu hoàn thiện | Bảng B.8: hành lang tường trần CV3, sàn CV4; Bảng B.9 F5.1 `[G]` | Văn phòng xưởng: trần, tường không cháy | PC-05 |
| Chiếu sáng sự cố | Q10 2.2.1; TCVN 13456:2022 `[T]`: đường thoát nạn rộng đến 2 m ≥ 1 lx trên tim; khoảng trống ≥ 0,5 lx trừ viền 0,5 m; tỷ số lớn nhất/nhỏ nhất ≤ 40:1; nguồn dự phòng ≥ 120 min | NX: lối đi chính, khoảng trống xưởng. NK: 8 lối đi kệ, 2 đầu, lối ngang. Thêm TB, ND, BV, phòng điện | PC-21, PC-22 |
| Chỉ dẫn thoát nạn | TCVN 13456 `[T]`: nhìn rõ từ ≥ 30 m | "LỐI RA" trên 20 cửa; biển hướng hai mặt tại giao lối đi chính NX (18; 24), (45; 24), (72; 24) và tại hai đầu, giữa mỗi lối đi kệ NK | PC-21, PC-22 |
| Loa hướng dẫn thoát nạn | Bảng G.1 mục 4: ≥ 18 000 m2 và ≥ 300 người/tầng `[G]` | Không thuộc diện. Dùng chuông, đèn chớp của hệ báo cháy | |

## 4. Nhóm 4: phải trang bị gì

| Nhà | Báo cháy tự động | Chữa cháy tự động | Họng trong nhà | Nước ngoài nhà | Hút khói |
|---|---|---|---|---|---|
| NX | Có. Bảng A.3 mục 2.3.2: C3 ≥ 300 m2. Không được miễn theo 1.5.6 (cao 11,7 > 10 m) `[G]` | Có. Bảng A.3 mục 2.3.2: ≥ 1 000 m2 `[G]` | Có. Bảng B.1 mục 2: ≥ 500 m2 `[G]` | Có. Bảng C.1 mục 10 `[G]` | Có. D.2 f: C3, có người thường xuyên `[G]` |
| NK | Có. Bảng A.1 mục 30: mọi diện tích `[G]` | Có. Bảng A.1 mục 30; TCVN 14496 được viện dẫn tại 2.5.2 Q10 `[G]` | Có `[G]` | Có `[G]` | Có. D.2 f: lưu trữ dạng kệ không phụ thuộc có người `[G]` |
| TB | Không bắt buộc. Trang bị tự nguyện | Không bắt buộc (hạng D) | Không (< 500 m2) | trong mạng chung | Không |
| ND | Có. Bảng A.3 mục 6: phòng phân phối điện của trạm biến áp không người trực, mọi quy mô `[G]` | Không bắt buộc: C2, C3 < 1 000 m2; < 300 m2 nếu là C1 | Không | trong mạng chung | Không: không có người thường xuyên |
| NS | Không bắt buộc. Có nút ấn, chuông | Không bắt buộc | Không | trong mạng chung | Không: hở 4 phía |
| BV | Không bắt buộc. Trang bị tự nguyện | Không | Không | trong mạng chung | Không |
| Phòng trong NX | Điện C3 45 m2: trang bị. Văn phòng: trang bị | Văn phòng 72 m2 (C4, bậc IV thuộc D.2 f): có sprinkler để được miễn hút khói theo D.3 a. Phòng điện 45 m2: miễn hút khói theo D.3 d | | | |

### 4.1 Báo cháy
Căn cứ: Q10 2.1.2; TCVN 7568-14:2025 `[T]`. Hệ địa chỉ, trung tâm đặt tại BV.

| Khu vực | Thiết bị, vị trí | Điều kiện dùng để kiểm |
|---|---|---|
| NX gian chính | Khói điểm địa chỉ, 50 đầu: x = 4,5 + 9k (k = 0 đến 9); y = 4,8; 14,4; 24,0; 33,6; 43,2. Cách mái ≤ 0,6 m | Nửa đường chéo ô 9,0 x 9,6 = 6,58 ≤ 7,2 m; bước 9,6 ≤ 10,2 m; cách tường 4,8 ≤ 5,1 m. Không trùng kèo (bội số của 9) và màn khói x = 45 |
| NX phòng | Phòng điện 2 khói; văn phòng 2 khói; thay đồ nam, nữ mỗi phòng 1 nhiệt | |
| NK dưới mái | Khói tia chiếu, 12 bộ. Tia đi **dọc dốc mái**, từ tường biên lên đỉnh (x = 0 đến 24 và x = 24 đến 48, dài 24,1 m), cách mái ≤ 0,6 m; y = 6; 19; 32; 41; 53; 66 | Bước 13; 13; 9; 12; 13 ≤ 14,4 m; cách tường 6 và 6 ≤ 7,2 m. Không đặt tia dọc y vì kèo bước 9 m cắt tia |
| NK phát hiện trong kệ | Công tắc dòng chảy, công tắc áp lực của 2 cụm van trong giá, mỗi cụm một vùng phát hiện riêng (chú thích 1.5.6 Q10) | Cao độ trung gian: xem mục 10 |
| NX nút ấn | 12: tại 10 cửa thoát nạn, thêm (58,5; 0) và (58,5; 48); mỗi vị trí kèm chuông, đèn | Xa nhất 27,7 ≤ 30 m; cao 1,4 ± 0,2 m |
| NK nút ấn | 16: tại 10 cửa; (13,5; 0), (24; 0), (34,5; 0), (24; 72); hai trụ đầu kệ ở lối ngang x = 16,9 và 31,1, y = 42 | Xa nhất 23,2 ≤ 30 m theo lối đi |
| TB, ND, NS, BV | TB 2 đầu (1 khói, 1 nhiệt cạnh bơm diesel); ND phòng điện 2 khói, phòng máy phát 2 nhiệt; NS 1 nút ấn, chuông, đèn; BV 1 khói. Mỗi nhà 1 nút ấn | |
| Chuông, đèn | Mọi vị trí nút ấn NX, NK | Tính mức âm theo tiếng ồn từng khu |
| Nguồn | Lưới, máy phát, ắc quy: thường trực ≥ 24 h `[T]`, thời gian báo động tra bản gốc | |

### 4.2 Chữa cháy tự động NX
| Đại lượng | Trị số | Nguồn |
|---|---|---|
| Cường độ i, phòng trên 10 đến 12 m, nhóm 2 | 0,13 l/s.m2 | TCVN 7336:2021 Bảng 3 `[T]`, hai nguồn khớp |
| Diện tích tính | 132 m2 | `[T]` dãy 66 / 132 / 132 / 198 / 238 cho nhóm 1 / 2 / 3 / 4.1 / 4.2 |
| Lưu lượng tối thiểu | **35 l/s** | `[T]` chưa thấy nguồn ghi trực tiếp. Hàng dưới 10 m là 30 l/s, hàng 12 đến 14 m là 40 l/s và 144 m2. Phải mở bản gốc Bảng 3 |
| Thời gian | 60 min | `[T]` |
| Bước ≤ 4 m, S ≤ 12 m2, cách tường ≤ 1/2 bước, phần tử nhiệt cách mái 0,08 đến 0,30 m | | `[T]` Bảng 1; 5.2.22; 5.3.1.2 |

Bố trí: 30 x 14 = 420 đầu dưới mái. x = 1,5 + 3,0k (k = 0 đến 29). y = 1,8; 5,2; 8,6; 12,0; 15,4; 18,8; 22,2 và đối xứng 25,8; 29,2; 32,6; 36,0; 39,4; 42,8; 46,2. S lớn nhất 3,0 x 3,6 = 10,8 m2. Số đầu trong diện tích tính ≥ 132 / 10,2 = 13 đầu. Nhiệt độ danh định 93 °C dưới mái tôn khi không khí dưới mái từ 50 đến dưới 70 °C; 68 °C trong phòng có trần `[T]` mục 5.2.17.
Phòng trong khối phụ: văn phòng 9 đầu lưới 3,0 x 2,67; mỗi phòng thay đồ 2 đầu, trừ khu vệ sinh (1.5.12 Q10). Phòng điện không đặt đầu phun nước.
Khu bất lợi: góc Đông - Nam, x = 78 đến 90, y = 0 đến 12. 1 cụm van tại tường Bắc, nội bộ (11,0; 47,5), ≤ 800 đầu `[T]` 5.2.3.

### 4.3 Chữa cháy tự động NK
TCVN 14496:2025 mục 6, hệ nhiều tầng đầu phun `[T]`. Điều kiện: giá đỡ không phải kết cấu chịu lực của nhà; hàng không phải cao su.

| Bộ phận | Giải pháp và số | Nguồn |
|---|---|---|
| Tấm chắn | 2 tầng, mặt dưới tại **+3,0 và +7,5**. Bước 3,0 và 4,5 ≤ 4,5 m. Thép tấm dày ≥ 0,6 mm, kín toàn bộ mặt cắt ngang kể cả khe 0,2 m và khe 0,6 m tại trục B; khe quanh cột, trụ chèn kín. Liên tục qua khoang 10 | 6.15 đến 6.17 |
| Hàng | Kiện kể cả pallet ≤ 1,00 m. Đỉnh hàng dưới tấm chắn: +2,50 và +7,00; đỉnh cao nhất +8,50 | 6.7, 6.14 |
| Đầu phun trong giá | Dưới mỗi tấm chắn. Tán tại +2,75 và +7,25: cách đỉnh hàng 0,25 ≥ 0,05 m; phần tử nhiệt cách tấm chắn trong 0,08 đến 0,30 m. Lỗ 15 mm, 68 °C | 6.7, 6.8, Bảng 4 |
| Bước đầu phun, kệ đôi | Mỗi kệ thành phần 1 hàng, hai hàng **so le**. Hàng ở x = mép trái + 0,55: y = 17,41 + 2,025k (k = 0 đến 24), 25 đầu. Hàng ở x = mép phải - 0,55: y = 16,90 và 18,42 + 2,025k, 26 đầu. S mỗi đầu: 2,43 m2 (kệ 2,4) và 2,84 m2 (kệ trục B 2,8), ≤ 3,0 m2 | Bảng 4 |
| Bước đầu phun, kệ đơn | 1 hàng giữa kệ, bước 1,35 m, 38 đầu, S = 1,49 m2 | Bảng 4 |
| Số đầu trong giá | (7 x 51 + 2 x 38) x 2 tầng = 866 | |
| Cường độ trong giá | Vật liệu rắn cháy: bước 3,0 m: 0,36; bước 4,5 m: 0,50 l/s.m2 | Bảng 6 |
| Lưu lượng trong giá | Q = A x B x n x i = 15 x 2,8 x 2 x 0,50 = **42,0 l/s**, dùng i của bước lớn nhất cho cả 2 tầng. Nếu lấy riêng từng tầng: 15 x 2,8 x (0,36 + 0,50) = 36,1 l/s | 6.10 |
| Đầu phun dưới mái | i = 0,16 l/s.m2; diện tích tính ≥ 90 m2; Q ≥ 14,4 l/s. Lưới 3,0 x 3,0: x = 1,5 + 3k (16), y = 1,5 + 3k (24), 384 đầu, 93 °C. Mái cách đỉnh hàng 5,9 ≤ 10 m | 6.14 |
| Tổng tự động | ≥ 42,0 + 14,4 = **56,4 l/s** | 6.13 |
| Thời gian | 1 h | 4.8 |
| Cụm van | 3: VA trong giá dãy 1 đến 4 (382 đầu); VB trong giá dãy 5 đến 9 (484 đầu); VC dưới mái (384 đầu). Đặt tường Bắc, nội bộ x = 3 đến 8, y = 71,4, sau kệ | ≤ 800 đầu `[T]` |

Khu bất lợi: trong giá, kệ đôi trục B, y = 16,4 đến 31,4, cả hai tầng; dưới mái, ô ≥ 90 m2 trùm lên đoạn đó, cộng 2 họng nước. Kiểm thêm dãy 8 (x = 40,1 đến 42,5) vì xa cụm van hơn.

### 4.4 Họng nước trong nhà
Căn cứ: Q10 H.2, Bảng H.6, H.7 `[G]`.

| Đại lượng | NX | NK |
|---|---|---|
| Số tia, Bảng H.6 (IV, C, S0, V ≤ 150 nghìn m3) | 2 x 2,5 l/s | 2 x 2,5 l/s |
| Tia nước đặc yêu cầu, H.2.7 | ≥ 11,7 m | ≥ 14,4 m |
| Chọn: DN50, cuộn vòi 20 m, lăng 13 mm | tia 12 m: 2,6 l/s, 0,210 MPa | tia 16 m: 3,2 l/s, 0,328 MPa |
| Lưu lượng tính | 5,2 l/s | 6,4 l/s |
| Thời gian, H.2.9 | 60 min, bằng hệ tự động | 60 min |
| Phần ngang của tia tại cao nhất | (12² - 10,35²)^0,5 = 6,1 m | (16² - 13,05²)^0,5 = 9,3 m |
| Tầm với mỗi họng, vòi lấy 0,9 | 24,1 m | 27,3 m |
| Số tủ | 16 | 12 |

- Không cộng 5 l/s theo H.2.3: điều này áp dụng cấp S2, S3.
- Tủ NX: (16,5), (36,6), (57,0), (79,5) ở y = 0,3 và y = 47,7; (0,3; 9,6), (0,3; 38,4), (89,7; 20,4), (89,7; 28,2); trục B: (9,6; 24), (27; 24), (45; 24), (63; 24). Mọi điểm có 2 họng trong 22,8 m.
- Tủ NK: (0,3) và (47,7) ở y = 15; 40,5; 68,4; (13,5; 0,3), (34,5; 0,3), (16,8; 71,7), (31,2; 71,7); trong lối ngang (18; 43,2), (30; 43,2), mặt tủ quay ra lối. Mọi điểm có 2 họng trong 26,3 m theo lối đi.
- Hai toạ độ trên kiểm bằng lưới 0,3 m, chưa có máy móc trong xưởng. Hai tia lấy từ hai tủ trên hai ống khác nhau (H.2.11).
- Tâm họng 1,20 ± 0,15 m (H.2.12). Mỗi nhà 1 họng tiếp nước ngoài tường ≥ DN65 có van một chiều (H.2.13) và 1 họng lấy nước 2 cửa DN65 phía đường (H.2.19): NX tường Bắc x = 9; NK tường Tây y = 64.
- Van chia đoạn: mỗi đoạn khoá ≤ 5 họng (H.2.17). Áp suất giữa van và đầu nối > 0,45 MPa thì giảm áp (H.2.6).
- Mạng họng nước lấy nước trước cụm van sprinkler.

### 4.5 Cấp nước ngoài nhà
Căn cứ: Q10 H.1 `[G]`.

| Đại lượng | Trị số |
|---|---|
| Số đám cháy, H.1.3.1 (khu đất 2,418 ha ≤ 150 ha) | 1 |
| Lưu lượng, Bảng H.3: IV, S0, C, V > 20 đến ≤ 50 nghìn m3 | **40 l/s**, NX và NK như nhau |
| Thời gian, H.1.3.3 | 3 h |
| Lượng nước | 40 x 3,6 x 3 = 432 m3 |
| Áp suất thấp, H.1.1.2 | áp tự do tại mặt đất ≥ 10 m cột nước ở trụ bất lợi |
| Mạng | vòng kín, ≥ DN100 (H.1.4.2, H.1.4.5); không nối vòng qua mạng trong nhà; van chia đoạn ≤ 5 trụ (H.1.4.3) |
| Trụ | cách mép đường ≤ 2,5 m, cách tường ≥ 1 m (H.1.4.6); ≥ 2 trụ phục vụ mỗi nhà (H.1.4.7); bước ≤ 150 m |

Trụ DN100 nổi, 7 trụ, TMB: T1 (24; 33,5), T2 (72; 33,5), T3 (130; 33,5), T4 (182,5; 64), T5 (156; 110,5), T6 (129,5; 72), T7 (84; 96,5). Trụ tính đồng thời: 3 trụ xa trạm bơm nhất, tổng 40 l/s.
Vòng DN200: (18; 97,5) - (18; 33,2) - (182,8; 33,2) - (182,8; 110,5) - (129,8; 110,5) - (129,8; 97,5) - (18; 97,5), nhánh giữa x = 129,8 từ y = 97,5 đến 33,2. Kiểm DN bằng tính mạng khi ngắt một đoạn.

### 4.6 Bể và trạm bơm
| Nội dung | Yêu cầu | Giải pháp |
|---|---|---|
| Tổ hợp bất lợi | 1 đám cháy tại NK | Trong nhà: 42,0 + 14,4 + 6,4 = 62,8 l/s x 1 h; ngoài nhà 40 l/s x 3 h |
| Đối chiếu NX | | 35 + 5,2 = 40,2 l/s x 1 h; nhỏ hơn |
| Dung tích tối thiểu | H.1.5.3, H.1.5.7 `[G]` | 226,1 + 432 = **658,1 m3**. Tính lại bằng Q thuỷ lực thật |
| Hai ngăn | ≥ 2 bể, ngắt 1 còn ≥ 50 % (H.1.5.6) `[G]` | 2 ngăn bằng nhau, van liên thông. Chiều sâu nước hữu ích đề nghị 3,3 m (lòng bể khoảng 217 m2, khoảng 716 m3) |
| Phục hồi | ≤ 24 h (H.1.3.4) `[G]` | ≥ 658,1 / 24 = 27,4 m3/h. Một đường cấp ≤ 500 m được phép vì ngoài nhà ≤ 40 l/s (H.1.5.5) |
| Cụm A, trong nhà và tự động | ≥ 1 bơm dự phòng thông số không nhỏ hơn (H.3.1) `[G]` | 1 điện + 1 diesel, Q ≥ 62,8 l/s, H do tính; 1 bơm bù áp, bình tích áp |
| Cụm B, ngoài nhà | như trên | 1 điện + 1 diesel, Q ≥ 40 l/s |
| Ống hút | ≥ 2 ống, mỗi ống đủ Q lớn nhất (H.3.1) `[G]` | 2 ống từ 2 ngăn vào ống góp hút chung có van ngăn đoạn |
| Khởi động | tự động và bằng tay tại phòng bơm (2.4.2 chú thích); ≤ 3 min; từ xa khi ngoài nhà ≥ 25 l/s (H.3.3) `[G]` | Cụm A theo áp suất; cụm B bằng nút ở BV, tín hiệu báo cháy và tại chỗ |
| Vị trí bơm | | **Sàn gian bơm -2,50**, trục bơm khoảng -1,90, thấp hơn mực nước đầy. Hố thu và bơm thoát nước. Tủ điện ở ±0,00 |
| Ống cấp trong nhà | 4 cụm van | 2 tuyến DN200 song song từ trạm bơm, nối vòng hai đầu, van giữa các cụm; y = 97,9 và 98,5 đến NX rồi NK |
| Xe chữa cháy lấy nước | H.1.5.4 `[G]` | Bến lấy nước và cửa hút tại mặt Nam BN, cạnh đường y = 95; chiều sâu hút ≤ 7 m |
| Thử bơm | H.3.1 | Đường thử, đồng hồ lưu lượng trả về bể |

### 4.7 Hút khói, cấp không khí
Căn cứ: Q06 Phụ lục D `[G]`; công thức TCVN 5687:2024 Phụ lục H `[T]`: G = 678,8 x Pf x y^1,5 x Ks, kg/h; dùng được khi Pf ≤ 12 m và y ≤ 4 m.

| Đại lượng | NX | NK |
|---|---|---|
| Vùng khói ≤ 3 000 m2 (D.4, D.7) | 2 vùng x 2 160 m2, màn cố định tại trục 6, x = 45, không cháy, mép dưới +4,0 m | 2 vùng x 1 728 m2, ranh y = 36, không màn, tính theo D.7 đoạn 2 |
| Pf | 12 m (có sprinkler) | 12 m |
| y | 4,0 m | 2,5 m |
| Ks | 1,0 (quạt); 1,2 chỉ khi thoát tự nhiên | 1,0 |
| G mỗi vùng | 65 165 kg/h | 32 198 kg/h |
| Lưu lượng thể tích, khói 5 N/m3 (450 °C), 0,51 kg/m3 `[T]` | 127 800 m3/h | 63 100 m3/h |
| Chạy đồng thời | chỉ vùng cháy | cả 2 vùng: 126 300 m3/h |
| Số quạt, mỗi miệng ≤ 1 000 m2 (D.7) | 3 + 3; ≥ 42 600 m3/h mỗi quạt, 720 m2/quạt | 2 + 2; ≥ 31 600 m3/h mỗi quạt, 864 m2/quạt |
| Vị trí quạt mái, xả đứng (D.9 d) | y = 22,5; x = 7,5; 22,5; 37,5 và 52,5; 67,5; 82,5 | x = 22,5; y = 10,5; 28,5; 43,5; 61,5 |
| Chịu nhiệt (D.9 a) | 600 °C trong 1 h, khớp khói 450 °C | như NX |
| Cấp bù tự nhiên (D.14.5 a): v ≤ 6 m/s, dưới lớp khói | cần 65 165 / (1,2 x 3 600 x 6) = 2,51 m2. Vùng 1 mở cửa cuốn S27, N27; vùng 2 mở S63, N63. Mỗi cửa 5 x 4 = 20 m2 dưới +4,0 | 2 vùng: 64 397 kg/h, cần 2,48 m2. Mở cửa cuốn W7, S18, S30; tính phần dưới +2,5: 10 + 8,75 + 8,75 m2 |
| Khoảng đứng giữa miệng hút và cửa cấp | ≥ 1,5 m (D.13 f) | như NX |
| Kích hoạt | 2 đầu báo cùng vùng, hoặc công tắc dòng chảy, hoặc tay | **Tín hiệu hệ chữa cháy tự động, trễ 4 ± 1 min, và tay** (TCVN 14496 mục 8.7 `[T]`, một nguồn). Đầu báo khói chỉ báo động, không chạy quạt |
| Khi chạy | Tắt thông gió chung (D.1.4) | như NX |
| Lực mở cửa | Chênh áp trên cửa thoát nạn ≤ 50 Pa (D.12 d) | như NX |

Quan hệ với đầu phun: màn NX tại x = 45 nằm giữa hai hàng đầu x = 43,5 và 46,5, cách 1,5 m. Đầu phun cách mép miệng hút đủ để tia không bị hút lệch và đầu nhiệt không bị gió làm mát; dịch đầu, không bỏ đầu. NX quạt chỉ ở vùng cháy. NK trễ quạt để đầu phun mở trước.

### 4.8 Điện cho PCCC và liên động
- 3.1.10 Q06: hai nguồn độc lập, lưới và máy phát; 3.1.10 chú thích: bơm diesel có nguồn riêng. H.3.2 Q10 `[G]`.
- Máy phát tự chuyển cấp: bơm điện cụm A, bơm điện cụm B, bơm bù áp, quạt khói của nhà có tải lớn hơn (NX 3 quạt hoặc NK 4 quạt), cửa cuốn cấp bù, báo cháy, tủ diesel, chiếu sáng trạm bơm. Không cộng NX và NK vì 1 đám cháy. Xét dòng khởi động lần lượt.
- Cáp nguồn và điều khiển PCCC: chống cháy, đi tuyến riêng; tuyến vào TB và quạt không qua vùng cháy chung.

| Tín hiệu vào | Chuông, đèn | Cắt thông gió | Màn, quạt khói | Cửa cấp bù | Bơm A | Bơm B | Cắt điện sạc NS, công nghệ |
|---|---|---|---|---|---|---|---|
| 1 đầu khói NX | tiền báo tại BV | | | | | | |
| 2 đầu NX cùng vùng, hoặc nút ấn | x | x | quạt vùng cháy, chỉ khi 2 đầu | cùng vùng | | sẵn sàng, chạy từ BV | x |
| Công tắc dòng chảy NX | x | x | quạt vùng cháy | cùng vùng | chạy theo áp suất | x | x |
| Tia chiếu hoặc nút ấn NK | x | x | | | | sẵn sàng, chạy từ BV | x |
| Dòng chảy VA, VB, VC của NK | x | x | 4 quạt, trễ 4 ± 1 min | W7, S18, S30, cùng lúc quạt | chạy theo áp suất | x | x |
| Tụt áp mạng trong nhà | | | | | bù áp, rồi bơm điện, rồi diesel | | |
| Báo cháy NS, ND | x | | | | | | x |
| Lỗi nguồn, mức bể, van giám sát | tín hiệu lỗi tại BV | | | | | | |

## 5. Nhóm 5: phương tiện ban đầu, truyền tin

| Nội dung | Căn cứ | Giải pháp |
|---|---|---|
| Bình NX | Q10 2.6.1; TCVN 7435-1 `[T]`: nguy hiểm trung bình, ≥ 3-A, 150 m2/bình, di chuyển ≤ 20 m (nguồn khác ghi 15 m). Không cộng dự trữ | 4 320 / 150 = 29 bình. Bố trí 19 cụm x 2 = 38 bình bột ABC ≥ 4-A. Cụm: y = 0,3 và 47,7 tại x = 12; 30; 48; 57; 79,5; y = 24 tại x = 18; 36; 54; 72; (0,3; 8,4), (0,3; 39,6), (89,7; 8,4), (89,7; 20,4), (89,7; 39,6). Xa nhất 14,8 m, thoả cả 15 m |
| Bình NK | như trên, nguy hiểm cao: ≥ 4-A, 100 m2/bình, ≤ 15 m | 3 456 / 100 = 35 bình bột ABC ≥ 4-A, 35 vị trí: đầu kệ x = 6,6; 12,3; 18,0; 24,0; 30,0; 35,7; 41,4 tại y = 16,2; 42,0; 67,8; tường (0,3) và (47,7) tại y = 15; 40,5; 68,4; tường Nam x = 6,3; 13,5; 24; 34,5; 41,7; tường Bắc x = 9; 24; 39. Xa nhất 14,4 m |
| Phòng điện NX, ND, TB, NS, BV | đám cháy E, B (Bảng 2 Q10) `[G]` | Phòng điện NX 2 CO2 5 kg; ND 2 CO2 5 kg, 2 bột 8 kg, 1 bột xe đẩy 35 kg; TB 2 bột 8 kg; NS 2 bột 8 kg, 1 xe đẩy bột 35 kg; BV 1 CO2, 1 bột |
| Dụng cụ phá dỡ | Bảng E.1 mục 1, 2: nhà sản xuất, nhà kho độc lập, mỗi nhà 1 bộ; đặt nơi có người trực (2.7.1) `[G]` | 2 bộ tại BV: rìu ≥ 2 kg, xà beng ≥ 100 cm, búa ≥ 5 kg, kìm cộng lực ≥ 60 kg |
| Mặt nạ | Bảng F.1 `[G]` | Không thuộc diện (không có nhà sản xuất, nhà kho thông thường trong bảng) |
| Phương tiện cơ giới | Bảng D.1 `[G]` | Không thuộc diện ở cấp cơ sở; khu công nghiệp trang bị theo mục 4 |
| Truyền tin báo cháy | NĐ 105/2025 và sửa đổi: chưa tra điều khoản | Chừa ngõ truyền tin tại trung tâm |
| Điện thoại | 5.8 TCVN 7336 `[T]` | TB - BV |

## 6. Số đầu vào cho bước tính
| Mã | Phép tính | Đầu vào, điều khoản |
|---|---|---|
| T1 | Tải trọng cháy, hạng gian NX, NK, phòng điện, văn phòng | Bảng C.1, C.2, C.3.1 Q06. NX 900 MJ/m2. NK: 3 584 x 350 kg; thiếu tỷ lệ vật liệu |
| T2 | Thoát nạn | G.3, G.7, G.1.3.3, 3.2.8, 3.2.9; số ở mục 3 |
| T3 | Sprinkler NX | i 0,13; 132 m2; Q ≥ 35 l/s; 60 min; lưới 3,0 x 3,4 |
| T4 | Đầu phun trong giá NK | A 15; B 2,8; n 2; i 0,50 và 0,36; S ≤ 3,0 m2; áp đầu phun ≥ 0,1 MPa; lỗ 15 mm cho 0,4 l/s.m2 ở 0,1 MPa nên tầng i = 0,50 cần ≥ 0,1 x (0,50/0,40)² = 0,156 MPa. Lấy lớn hơn giữa A x B x n x i và tổng các đầu thực trong 15 m (8 đầu/hàng x 2 hàng x 2 tầng) |
| T5 | Đầu phun mái NK | i 0,16; ≥ 90 m2; 10 đầu x 0,16 x 9 = 1,44 l/s mỗi đầu |
| T6 | Họng nước | NX 2 x 2,6 l/s, 0,210 MPa; NK 2 x 3,2 l/s, 0,328 MPa; Bảng H.7 |
| T7 | Mạng ngoài nhà | 40 l/s; 3 trụ; áp tự do 10 m; trường hợp ngắt 1 đoạn |
| T8 | Bơm A | Q, H cho NK (62,8 l/s trở lên) và kiểm NX (40,2 l/s); cân bằng áp tại điểm nhập 3 nhánh; cao đầu phun NX +11,3, NK +14,0; trục bơm -1,90 |
| T9 | Bơm B | 40 l/s, áp 10 m tại trụ xa nhất; kiểm NPSH cả hai cụm ở mực nước thấp |
| T10 | Bể | 3 h ngoài nhà, 1 h trong nhà và tự động; phục hồi 24 h; mỗi ngăn ≥ 50 % |
| T11 | Hút khói, cấp bù | mục 4.7; kiểm chênh áp ≤ 50 Pa, lực mở cửa |
| T12 | Máy phát, cáp | mục 4.8; kiểm khởi động động cơ lớn nhất, sụt áp |
| T13 | Báo cháy: vòng, ắc quy, sụt áp, mức âm | mục 4.1 |
| T14 | Chiếu sáng sự cố | 1 lx, 0,5 lx, 40:1, 120 min |
| T15 | Bình chữa cháy | mục 5 |
| T16 | Kết cấu | Am/V ≤ 250 m-1 từng tiết diện; tải treo xà gồ ≤ 10 kg/m2; tải quạt mái, màn khói |

## 7. Danh sách tờ bản vẽ
| Số | Nội dung bắt buộc |
|---|---|
| PC-01 | Ký hiệu chung, ghi chú, căn cứ, bảng quy mô mục 0, danh mục tờ |
| PC-02 | TMB: đường, 3 bãi đỗ, khoảng cách, cổng, lối tiếp cận |
| PC-03 | TMB cấp nước: vòng DN200, 7 trụ, van chia đoạn, bán kính, trạm bơm, bể, bến lấy nước, khu tính bất lợi |
| PC-04 | Sơ đồ nguyên lý cấp nước toàn cơ sở |
| PC-05 | NX: khoang cháy, giới hạn chịu lửa, vách phòng, thoát nạn |
| PC-06 | NX: mái, mặt cắt, thang P1, màn khói +4,0, quạt, đáy xà gồ +10,15 |
| PC-07 | NK: khoang cháy, kệ, lối đi, thoát nạn |
| PC-08 | NK: mái, mặt cắt, thang P1, tấm chắn +3,0 và +7,5, đỉnh hàng +8,50 |
| PC-09 | NX: mặt bằng sprinkler, khu tính 132 m2, cụm van |
| PC-10 | NX: mặt bằng họng nước 16 tủ, bình chữa cháy |
| PC-11 | NK: đầu phun trong giá tầng dưới, tán +2,75 |
| PC-12 | NK: đầu phun trong giá tầng trên, tán +7,25 |
| PC-13 | NK: đầu phun dưới mái, khu tính ≥ 90 m2 |
| PC-14 | NK: mặt đứng, mặt cắt kệ đôi, kệ trục B, kệ đơn; chi tiết tấm chắn, đầu phun, chèn khe |
| PC-15 | NK: mặt bằng họng nước 12 tủ, bình chữa cháy |
| PC-16 | Sơ đồ không gian, thuỷ lực NX |
| PC-17 | Sơ đồ không gian, thuỷ lực NK |
| PC-18 | Nguyên lý trạm bơm, bảng thông số bơm, đặc tính Q - H |
| PC-19 | Mặt bằng, mặt cắt trạm bơm sàn -2,50, bể 2 ngăn, mực nước |
| PC-20 | Báo cháy: nguyên lý, bảng vòng địa chỉ, bố trí phòng trực BV |
| PC-21 | NX: báo cháy, đèn sự cố, chỉ dẫn |
| PC-22 | NK: báo cháy tia chiếu (mặt bằng, mặt cắt), đèn sự cố, chỉ dẫn |
| PC-23 | NX: hút khói, cấp bù, mặt cắt |
| PC-24 | NK: hút khói, cấp bù, mặt cắt |
| PC-25 | Nguyên lý hút khói, bảng quạt |
| PC-26 | Nguyên lý cấp điện PCCC, tải máy phát |
| PC-27 | ND, NS, TB, BV: báo cháy, đèn, bình, ngăn cháy |
| PC-28 | Ma trận liên động |
| PC-29 | Chi tiết: tủ họng, trụ, cụm van, giá treo, chèn bịt lỗ xuyên |

## 8. Kiểm chéo giữa các hệ
| Câu hỏi | Trả lời |
|---|---|
| Diện tích khoang cháy có dựa vào sprinkler không | Không, NX và NK đều dưới trị số gốc của bậc IV |
| Cái gì mất căn cứ nếu bỏ sprinkler | Xà gồ không bọc (chú thích 2 Bảng 4); bãi đỗ 1/6 chu vi; phân tán 1/3 đường chéo; văn phòng miễn hút khói |
| Hút khói có đủ cấp bù không | Có, diện tích cửa cuốn dưới lớp khói lớn hơn 2,5 m2 nhiều lần. Cửa phải có nguồn hai phía và tự mở |
| Cửa cuốn NK mặt Nam có bị xe chắn không | Có thể. Cửa W7 một mình có 10 m2 dưới +2,5, đủ cho 2,48 m2 |
| Tấm chắn có che đầu phun mái không | Có chủ ý: mái chỉ bảo vệ tầng hàng trên +7,5; dưới đó do đầu trong giá |
| Màn NX có che đầu phun, đầu báo, cửa không | Không: hàng đầu cách 1,5 m, đầu báo cách 4,5 m, cửa gần nhất x = 40,5 |
| Tia chiếu NK có bị kèo, quạt cắt không | Không: tia nằm giữa bước khung, cách kèo ≥ 1,0 m, cách tim quạt ≥ 2,5 m |
| Xe chữa cháy có vướng trụ nước không | T1 ở trước bãi NX, cách các cửa ≥ 8 m; T6 nằm giữa hai bãi NK |
| Máy phát đủ tải không | Chưa kết luận, chờ T8, T9, T11, T12 |

## 9. Cần đổi trong dữ liệu gốc hoặc kiến trúc
| Mã | Chỗ | Đổi | Lý do |
|---|---|---|---|
| D1 | `NK.ke.cao_xep_hang` | 9,0 thành 8,5; thêm cao kiện ≤ 1,00 m; cao độ tấm chắn 3,0 và 7,5 | mục 0.1 |
| D2 | `TB` | thêm sàn gian bơm -2,50, thang, hố thu | hút ổn định, NPSH |
| D3 | `BN` | thêm chiều sâu nước hữu ích 3,3 m | dung tích ≥ 658,1 m3 |
| D4 | `TB`, `ND`, `NS` | y = 101 thành 100 | mép đường ≤ 5 m; không bắt buộc vì có miễn |
| D5 | Cửa thoát nạn NX | ghi "2 cánh, cả hai mở tự do bằng thanh đẩy" | 3.2.9 |
| D6 | Cửa cuốn NX S27, N27, S63, N63; NK W7, S18, S30 | động cơ tự mở, hai nguồn điện | cấp bù |
| D7 | Khối phụ NX | thêm cửa phòng, vách EI, trần | 4.5 Q06, 1.5.10 Q10 |
| D8 | Cốt | thêm cốt sân, nền từng nhà | chiều cao PCCC, cột áp, bến lấy nước |
| D9 | NK | thêm khối lượng từng loại vật liệu trên pallet | T1 |
| D10 | `bơm`, `quạt` | thêm công suất sau khi tính | máy phát |

## 10. Cần quyết
Mục nào chưa có ý kiến khác thì bước sau dùng phương án chọn.

| Mã | Vấn đề | Phương án chọn cho hồ sơ mẫu | Phương án khác, ảnh hưởng |
|---|---|---|---|
| Q1 | Tấm chắn NK | 2 tầng +3,0 và +7,5, hàng trên cùng ≤ 1 m. Q tự động 56,4 l/s | (a) 3 tầng +3,0; +6,0; +9,0, hàng ≤ +8,75, i mái 0,12: 45,4 + 10,8 = 56,2 l/s; thêm khoảng 430 đầu và 1 tầng ống, mọi tầng hàng đều có đầu trong giá. (b) 2 tầng +4,5 và +9,0: 42,0 + 10,8 = 52,8 l/s. (c) Một tầng đầu phun dưới mái theo mục 5: không dùng được vì phòng cao 14,4 > 14 m |
| Q2 | i trong giá khi hai bước khác nhau | 0,50 cho cả 2 tầng | Lấy riêng từng tầng: giảm 5,9 l/s, 21 m3 |
| Q3 | Đầu phun trong giá ở kệ đôi | 2 hàng so le, bước 2,025 m | 1 hàng giữa khe, bước 1,0 m: ít đầu hơn nhưng tia khó tới mặt kệ |
| Q4 | Nhóm nguy cơ NX | Nhóm 2, 900 MJ/m2 | Nếu trên 1 400 MJ/m2 nhân 1,5: i 0,195, Q 52,5 l/s. Bố trí khu để hàng cao trong xưởng thì phải tính riêng |
| Q5 | Chiều cao NX | 10,5 - 11,7 m, xà gồ không bọc | 7,5 - 9,9 m: Q 30 l/s, miễn đầu báo, không cần thang mái, nhưng xà gồ phải bảo vệ R 15 có thử nghiệm và chu kỳ sơn lại (4.13) |
| Q6 | Hút khói NK | Cơ khí, 2 vùng tính toán, 4 quạt cùng chạy, trễ theo hệ chữa cháy | Thoát tự nhiên: ô mở trên cao ≥ 2,5 % sàn = 86,4 m2 (chú thích 4 D.2, D.8), ít điện hơn, cần tính có gió. NX tương ứng 108 m2 |
| Q7 | Màn NX +4,0 | Cố định | Màn cuốn tự động hạ +2,5: G giảm còn 32 198 kg/h, quạt nhỏ hơn một nửa; thêm thiết bị phải bảo trì |
| Q8 | Chịu nhiệt quạt | 600 °C, 1 h | 400 °C, 1 h nếu tính được nhiệt độ khói hoà trộn thấp hơn |
| Q9 | Phát hiện khói NK ở cao độ trung gian | Chỉ tia dưới mái, cộng tín hiệu dòng chảy trong giá | Thêm kiểu hút, ống dọc kệ tại +3,0 và +7,5; phát hiện sớm, chi phí cao. Tia ở cao độ trung gian cần bước bằng 25 % chiều cao đặt `[T]`, khoảng 2,1 m, không hợp lối đi kệ |
| Q10 | Vị trí bơm | Sàn -2,50, bơm trục ngang | Bơm tua bin trục đứng trên bể (miễn số ống hút, H.3.1); hoặc bơm ở ±0,00 có bể mồi, chiều cao hút khoảng 4,8 m, NPSH sát giới hạn |
| Q11 | Mạng ngoài nhà | Áp suất thấp 10 m | Áp suất cao: tia đặc 10 m tại điểm cao nhất (H.1.1.2), bơm B lớn hơn |
| Q12 | Bơm dự phòng | 1 điện + 1 diesel mỗi cụm | 2 điện, hai nguồn: bỏ diesel, máy phát lớn hơn |
| Q13 | Bãi đỗ NK | 2 bãi mặt Tây, 20 + 20 m | 1 bãi 40 m mặt Bắc, thêm cửa tại x = 24 |
| Q14 | Phân loại kho | Vật liệu rắn cháy, Bảng H.11 | Kho gỗ thành phẩm, Bảng H.12: 4 800 m2, vẫn thoả |
| Q15 | NS | Bình, trụ nước T7, cắt điện sạc | Thêm đầu báo nhiệt hoặc camera nhiệt. Chưa có chuẩn Việt Nam riêng trong tài liệu đã mở |
| Q16 | Diễn giải H.2.3 Q10 | Không cộng 5 l/s, nhà cấp S0 | Cơ quan thẩm định hiểu "thép không bảo vệ bậc IV" áp dụng mọi cấp: thêm 5 l/s, 18 m3. Dung tích 716 m3 đủ |
| Q17 | Cốt sân, số người BV, vật liệu trên pallet | chờ số liệu (D8, D9) | |

## 11. Chưa đối chiếu bản gốc
| Văn bản | Số đang dùng | Mức chắc |
|---|---|---|
| TCVN 7336:2021 Bảng 3, nhóm 2, trên 10 đến 12 m | 0,13; 132 m2 | nhiều nguồn |
| như trên | **35 l/s** | suy từ hàng kề, chưa có nguồn trực tiếp |
| TCVN 7336:2021 | 5.2.3 (800 đầu), 5.2.17, 5.2.22, 5.3.1.2, 5.8.6, 5.8 | nguồn thứ cấp, số điều có lệch giữa các bản |
| TCVN 14496:2025 | 4.8, 6.7, 6.8, 6.10, 6.13 đến 6.17, Bảng 4, Bảng 6 | nguồn thứ cấp, khớp SP 241.1311500.2015 |
| như trên | 6.14 giới hạn 1 m | 2 nguồn khớp |
| như trên | 8.7 trễ 4 ± 1 min | 1 nguồn |
| TCVN 5687:2024 Phụ lục H | 678,8; Pf 12 m; giới hạn y 4 m; Ks | nguồn thứ cấp; số hiệu công thức lệch giữa các bản |
| như trên | khói 5 N/m3, 450 °C | chưa có nguồn trực tiếp cho bản 2024 |
| TCVN 7568-14:2025 | 7,2; 10,2; 14,4; 30; 45 m; 24 h | nguồn thứ cấp; 30 m có nguồn diễn đạt khác |
| TCVN 7435-1 | 3-A 150 m2; 4-A 100 m2; 15 và 20 m | nguồn thứ cấp, lệch 15 / 20 m |
| TCVN 13456:2022 | 1 lx; 0,5 lx; 40:1; 120 min; 30 m | nguồn thứ cấp |
| NĐ 105/2025, TT 36/2025 | truyền tin báo cháy | chưa tra |

Cách ghi trong hồ sơ nộp: không dùng chữ về kết luận, không dùng chữ chỉ số liệu chưa chắc; chỗ nào bảng này ghi `[T]` thì phải mở bản gốc trước khi in điều khoản.
