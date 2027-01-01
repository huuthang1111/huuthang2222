---
name: ve-he-thong-pccc
description: Điều phối nhiều sub agent cùng vẽ mới các hệ thống PCCC lên bản vẽ đang mở trong AutoCAD qua AutoGAD, mỗi agent một con trỏ màu. Dùng khi người dùng muốn vẽ mới, bố trí sprinkler, họng nước, trụ, trạm bơm, báo cháy, đèn thoát nạn, hút khói, khí, bọt, bình, sơ đồ nguyên lý trên mặt bằng, hoặc nói "cho nhiều agent vẽ CAD". Sửa chữ, sửa theo góp ý, sửa hàng loạt DWG thì dùng agent pccc-ban-ve.
---

# Vẽ hệ thống PCCC bằng nhiều agent

Người điều phối là **phiên chính** nạp skill này. Không giao việc điều phối cho sub agent, vì sub agent không gọi được agent khác. Agent vẽ không thấy hội thoại và không hỏi được người dùng, nên mọi thứ cần biết phải nằm trong file hoặc lời giao việc. Ghi trạng thái vào `VE/trang-thai.md` sau mỗi bước: đợt xong, file mốc, lỗi còn mở, quyết định của người dùng (nguyên văn); bắt đầu lại thì đọc file này trước.

`QV` = thư mục chứa file này. `VE` = `HOSO/00_QUY_TRINH/ve`. `CC` = `cong-cu/` của plugin `ho-so-tham-dinh-pccc`. Windows đặt `PYTHONUTF8=1`; đường dẫn luôn trong ngoặc kép.

Các agent lập kế hoạch song song, còn AutoCAD chạy từng lệnh một. Nhiều agent giúp chia việc rõ và không bỏ sót hệ, không làm AutoCAD vẽ nhanh gấp nhiều lần.

## Agent
| Đợt | Việc | Agent | Lớp |
|---|---|---|---|
| 0 | Đọc nền, phòng, cột | `pccc-ve-khao-sat` | `PC-PHONG` |
| 1 | Ngăn cháy, giao thông | `pccc-ve-ngan-chay` | `PC-NC-*` |
| 1 | Hút khói, tăng áp | `pccc-ve-hut-khoi` | `PC-HK-*` |
| 1 | Nước ngoài nhà | `pccc-ve-ngoai-nha` | `PC-NN-*` |
| 1 | Trạm bơm, bể | `pccc-ve-tram-bom` | `PC-TB-*` |
| 2 | Sprinkler, màn nước | `pccc-ve-sprinkler` | `PC-SPK-*` |
| 2 | Khí, bọt, sol-khí | `pccc-ve-khi-bot` | `PC-KB-*` |
| 2 | Họng nước trong nhà | `pccc-ve-hong-nuoc` | `PC-HN-*` |
| 3 | Báo cháy, loa | `pccc-ve-bao-chay` | `PC-BC-*` |
| 3 | Thoát nạn, đèn | `pccc-ve-thoat-nan` | `PC-TN-*` |
| 3 | Bình, dụng cụ | `pccc-ve-binh-chua-chay` | `PC-BI-*` |
| 4 | Sơ đồ nguyên lý | `pccc-ve-so-do` | `PC-SD-*` |
| 4 | Chú thích, khối lượng | `pccc-ve-ghi-chu` | `PC-GC-*` |
| sau mỗi đợt | Kiểm độc lập | `pccc-ve-kiem` | chỉ đọc |

Thứ tự theo vật khó dời trước: tường ngăn cháy, ống gió, trạm bơm → ống nước → đầu báo, đèn né các vật trên → sơ đồ và khối lượng lấy từ mặt bằng đã chốt. Chỉ chạy việc hồ sơ cần.

Muốn nhiều agent hơn ở nhà nhiều tầng: chia một hệ theo khu, ví dụ `SPRINKLER-T1`, `SPRINKLER-T2`, cùng lớp, khác `khu`. **Tối đa 5 agent vẽ cùng lúc**: hàng đợi AutoGAD chứa 8 lệnh và lệnh chờ quá 10 giây bị hủy.

## Bước 0. Điều kiện
- Windows, AutoCAD 2025 hoặc 2026, AutoGAD đã bật Local MCP server, Claude Code chạy trên chính máy đó và `/mcp` thấy `autogad`. Thiếu thì dừng và chỉ cách cài (README của repo).
- Có `bang-giai-phap.md` (agent `pccc-thiet-ke`) và bảng tính (`pccc-tinh-toan`). Chưa có thì làm trước, hoặc hỏi người dùng số thiết kế. Không vẽ theo số đoán.
- Người dùng bật **Auto-approve** trong AutoGAD thì các agent mới chạy song song được; hộp thoại xác nhận chặn cả hàng đợi. Nói rõ: bật là cho phép vẽ không hỏi, vì thế chỉ làm trên bản sao. Họ không muốn thì chạy một agent một lúc.

## Bước 1. Chuẩn bị (một mình, chưa giao ai)
1. `CC/hoso.py sao-luu`, rồi `CC/hoso.py lam-viec` ra thư mục **ngoài** `HOSO`, kèm xref. Không vẽ lên file gốc.
2. `open_drawing` bản làm việc. `get_context`: đơn vị, lớp, khối. Mặt bằng ở Model Space; AutoGAD chỉ vẽ được ở đó, khung tên trên layout giao `pccc-ban-ve`.
3. Chép `QV/references/phan-cong.mau.json` vào `VE/phan-cong.json` và điền: khu (hai góc), lớp, khối, kiểu chữ, luật. Lớp, khối đã có trong hồ sơ thì dùng tên đó. `min`, `sai_so` lấy theo bảng giải pháp kèm `can_cu`; chưa có thì để `null` và giao `pccc-tra-chuan`.
4. Tạo lớp, nạp kiểu nét, đặt kiểu chữ và kiểu kích thước hiện hành. Khối thiếu: lấy từ tờ ký hiệu chung của hồ sơ; hồ sơ không có thì hỏi người dùng rồi mới `define_block`.
5. Giao `pccc-ve-khao-sat`, có `VE/nen.json`. Đưa người dùng xem danh sách phòng và phân công, sửa nếu sai.
6. Khóa lớp kiến trúc bằng `set_layer_state` (`lock`), ghi lại trạng thái cũ để trả lại.
7. Xuất mốc: `run_command` `_.GADEXPORT`. Lệnh ghi `<tên DWG>_dump.json` cạnh DWG và **ghi đè lần trước**, nên chép ngay thành `VE/xuat-0.json`.

## Bước 2. Mỗi đợt
1. Giao mọi agent của đợt trong **một** lượt để chạy song song. Lời giao: `HOSO`, `QV`, tên việc, khu, đường dẫn DWG đang mở, file xuất mới nhất, quyết định của người dùng (nguyên văn), Visual editing bật hay tắt.
2. Trong lúc agent chạy, người điều phối không gọi AutoGAD và không đổi bản vẽ đang mở; nhắc người dùng cũng vậy.
3. Xong hết: `_.GADEXPORT`, chép thành `VE/xuat-<đợt>.json`, `save_drawing`.
4. Giao `pccc-ve-kiem` với file đợt này, file đợt trước, và tên các việc của đợt. Không nói bạn nghĩ chỗ nào đã ổn.
5. Có lỗi: gửi đúng agent phụ trách qua `SendMessage`, hoặc giao lại kèm danh sách lỗi và handle. Sửa xong thì xuất và kiểm lại. Quá 3 vòng cùng một lỗi: dừng, hỏi người dùng.
6. Vẽ hỏng hẳn: `ve.py moi --truoc <đợt trước> --lop ...` cho danh sách handle, xóa bằng `modify` `erase`, giao lại.

Đợt sau chỉ bắt đầu khi đợt trước hết lỗi. Không giao hai việc trùng cả lớp lẫn khu trong một đợt.

**Sau đợt 1 và đợt 2**, giao `pccc-tinh-toan` tính lại theo ống gió, mạng ống đã vẽ. DN, Q, H đổi thì agent vẽ sửa, `pccc-ve-kiem` kiểm lại, rồi mới sang đợt sau. "Cần quyết" gom lại hỏi người dùng một lần giữa hai đợt.

## Bước 3. Chốt
1. `pccc-ve-kiem` chạy toàn bộ: so `xuat-0.json`, không lọc việc.
2. Xóa hình trên `PC-PHONG`, trả trạng thái khóa lớp, `save_drawing`. Người dùng đóng bản vẽ.
3. `pccc-ban-ve`: khung tên, layout, in thử và **xem ảnh** từng tờ. `pccc-tinh-toan`: khớp số lượng, bảng nhúng, thuyết minh.
4. `CC/hoso.py giao` về `HOSO`, rồi ba agent soát theo skill `quy-trinh-tham-dinh-pccc`.

## Hỏi người dùng
Nhóm nguy cơ, nhịp, DN, vị trí trục và trạm bơm, giải pháp thay thế, khối ký hiệu mới, hệ nào bắt buộc mà bảng giải pháp chưa nói. Cách trình bày thì tự làm theo quy tắc hồ sơ.

## Báo cáo
Hệ | số thiết bị thiết kế | đã vẽ | lỗi còn | chưa kiểm. Kèm: file ở đâu, bản sao lưu ở đâu, Cần quyết. Mục `CHƯA KIỂM` của `ve.py` phải nêu ra, không coi là đã qua. Người có chứng chỉ hành nghề vẫn phải kiểm và ký.
