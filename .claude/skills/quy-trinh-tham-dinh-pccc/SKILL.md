---
name: quy-trinh-tham-dinh-pccc
description: Điều phối quy trình khép kín lập, soát và nộp hồ sơ thẩm định (thẩm duyệt) thiết kế PCCC bằng 8 sub agent pccc-*. Dùng khi người dùng muốn lập hồ sơ thẩm định PCCC mới, chạy trọn quy trình, rà soát toàn bộ hồ sơ trước khi nộp PC07 hoặc cơ quan xây dựng, xử lý một đợt góp ý từ đầu đến cuối, hoặc hỏi "hồ sơ nộp được chưa". Việc lẻ như sửa một tờ DWG hay quét từ cấm thì gọi thẳng agent hoặc skill tương ứng.
---

# Quy trình khép kín hồ sơ thẩm định PCCC

Phiên chính điều phối: giao việc cho sub agent, hỏi người dùng, giữ sổ. Sub agent không hỏi được người dùng và không thấy hội thoại này, nên mọi quyết định và đường dẫn phải ghi trong lời giao việc.

`QT` = thư mục chứa file này. `SO` = `python QT/scripts/so_cong.py` (chạy không tham số để xem lệnh; Windows đặt `PYTHONUTF8=1`). `HOSO` = thư mục hồ sơ.

## Agent
| Agent | Việc | Ghi vào hồ sơ |
|---|---|---|
| `pccc-thiet-ke` | Giải pháp thiết kế, bảng yêu cầu theo 5 nhóm | có |
| `pccc-tinh-toan` | Bảng tính, bảng nhúng, thuyết minh | có |
| `pccc-ban-ve` | DWG, xref | có |
| `pccc-gop-y` | Bóc tách góp ý, bảng giải trình, bảng đối chiếu | có |
| `pccc-xuat-ho-so` | In, ghép, bộ gửi cán bộ, đóng gói | có |
| `pccc-phap-ly` | Diện, thẩm quyền, thành phần hồ sơ, hiệu lực văn bản | không |
| `pccc-soat-loi` | Đồng bộ số liệu, trình bày, từ cấm | không |
| `pccc-tham-dinh-vien` | Đọc hồ sơ như cán bộ thụ lý, tìm lý do trả hồ sơ | không |

## Các bước
| Bước | Agent | Xong khi |
|---|---|---|
| 0. Đầu vào | phiên chính | Có thư mục hồ sơ, `ho-so.json`, quy mô công trình, giai đoạn thiết kế. Thiếu gì hỏi một lần |
| 1. Pháp lý | `pccc-phap-ly` | Rõ thuộc diện nào, nộp cho ai, nộp gì, căn cứ còn hiệu lực |
| 1b. Góp ý (nếu có công văn) | `pccc-gop-y` | Mỗi ý một mã `GY-xxx`, biết các tờ bị ảnh hưởng |
| 2. Thiết kế | `pccc-thiet-ke` | Bảng yêu cầu - giải pháp - căn cứ; người dùng đã chọn ở chỗ có nhiều phương án |
| 3. Tính toán | `pccc-tinh-toan` | Bảng tính gốc xong, không còn số thiếu căn cứ |
| 4. Bản vẽ | `pccc-ban-ve`, rồi `pccc-tinh-toan` cho bảng nhúng và thuyết minh | DWG lưu, tự kiểm tờ đã đổi, giao về `HOSO` |
| 5. Xuất | `pccc-gop-y` (giải trình), `pccc-xuat-ho-so` | PDF mới hơn DWG, bộ gửi cán bộ so không mất nội dung |
| 6. Soát độc lập | 3 agent soát, **song song** | Cả ba chạy `SO xong` |
| 7. Khép vòng | theo bảng dưới | `SO cong` thoát mã 0 |
| 8. Giao | phiên chính | Báo cáo bàn giao; người dùng ký, nộp |

Thiết kế mới, chưa có bản vẽ PCCC: bước 2 đến 5 dùng skill `to-doi-pccc` (mỗi hệ một agent, chạy song song; ra DXF, PDF tờ A1, thuyết minh, khối lượng, chạy được trên Linux), chép `ra/` vào `HOSO`, rồi quay lại đây từ bước 6 để lập hồ sơ nộp. Công trình nhiều hệ hoặc hệ phức tạp: ở bước 6 gọi thêm `pccc-td-kien-truc`, `pccc-td-nuoc`, `pccc-td-dien-khoi`, công trình công nghiệp nặng thêm `pccc-td-cong-nghiep`; agent nào đã `bat-dau` thì cổng đòi phải xong.

Bỏ bước không liên quan, trừ 6 và 7. Chỉ rà soát hồ sơ có sẵn thì làm 0, 1, 6, 7. Bước 2 đến 5 chạy nối tiếp: hai agent không cùng sửa một file.

## Khép vòng (bước 7)
Trước vòng đầu: đọc mục "Chuyển agent khác" trong ba báo cáo. Ý nào chưa có trong sổ thì giao agent phụ trách kiểm và ghi. Mục trùng còn sót thì bảo agent soát gộp bằng `SO trung`.

1. `SO xem --mo`. Gom lỗi, giao đúng agent:

| Lỗi | Agent sửa |
|---|---|
| Chọn sai giải pháp, thiếu hệ thống | `pccc-thiet-ke`, rồi tính toán và bản vẽ |
| Sai số, lệch bảng tính, thuyết minh | `pccc-tinh-toan` |
| Sai hình, ký hiệu, khung tên, chữ trong DWG | `pccc-ban-ve` |
| Giải trình lệch bản vẽ | `pccc-gop-y` |
| Thiếu tờ, PDF cũ, thiếu giấy tờ trong bộ | `pccc-xuat-ho-so` |
| Mức `HOI` | hỏi người dùng; có câu trả lời thì giao agent sửa hồ sơ theo đó. Không phải sửa file nào thì phiên chính ghi `SO sua --ai phien-chinh --cach "<nguyên văn trả lời>"` để agent soát kiểm và đóng |

2. Agent sửa ghi `SO sua`. Xuất lại PDF bị ảnh hưởng.
3. Ba agent soát chạy lại, song song. `SO bat-dau` liệt kê file đã đổi, nên lượt sau chỉ soát phần đổi và nơi dùng chung số đó. Agent soát đóng lỗi; agent sửa không tự đóng được.
4. `SO cong`. Còn đóng thì quay lại 1. Sau 3 vòng mà cùng một lỗi còn mở: dừng, trình người dùng.

Mọi file đổi sau lượt soát cuối làm cổng đóng lại. Không sửa `so.json` bằng tay. `SO chap-nhan` chỉ dùng khi chính người dùng đã quyết trong hội thoại, chép nguyên văn lời họ. Phần agent soát không kiểm được (không có AutoCAD, không mở được bản gốc) tự thành một mục `HOI`: trình người dùng, họ đồng ý thì `chap-nhan`.

## Lời giao việc cho sub agent
Luôn có: `HOSO`; `QT` (đường dẫn tuyệt đối); việc và phạm vi tờ; mã `GY`/`L` liên quan; quyết định của người dùng (nguyên văn); số cũ → số mới nếu có; bản làm việc nếu đã tạo.
**Không** nói cho agent soát biết mình nghĩ hồ sơ đã ổn hay chỗ nào vừa sửa xong; đưa đường dẫn và để họ tự tìm.

## Hỏi người dùng
Gom câu hỏi, mỗi câu có phương án, điều khoản, hệ quả. Phải hỏi: nhóm nguy cơ, hệ số, bơm, bể, size ống, giải pháp thay thế, diện hoặc cơ quan thẩm định chưa rõ, dòng sửa đổi khung tên và chữ ký. Trình bày thì tự làm.

## Quy tắc chung
- Bộ skill `ho-so-tham-dinh-pccc:*` là chuẩn cách làm. Skill lẻ `dieu-chinh-ban-ve-tham-dinh-pccc` cũ hơn và trái ở vài chỗ (ghi "ĐẠT", đổi hết sang Unicode, sửa qua AutoCAD đang mở): không theo.
- Sửa DWG, bảng nhúng, in ấn cần Windows có AutoCAD, Excel, Word. Phiên chạy trên Linux thì chỉ làm được bước 1, 2, một phần 3 và 6; nói rõ ngay ở bước 0.
- Không ai được viết "chắc chắn được duyệt". Cổng mở nghĩa là hồ sơ không còn lỗi mà quy trình phát hiện được; kết quả do cơ quan thẩm định quyết định, và người có chứng chỉ hành nghề phải kiểm, ký.

## Báo cáo bàn giao
Kết quả `SO cong` · bảng cũ → mới · đã sửa ở đâu · người dùng đã chấp nhận gì · phần chưa kiểm · điều khoản chưa đối chiếu bản gốc · bản sao lưu ở đâu.
