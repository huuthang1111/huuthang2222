---
name: to-doi-ve-cad
description: Điều phối một tổ đội nhiều sub agent cad-* cùng vẽ song song một bộ bản vẽ kiến trúc, kết cấu thép CAD (mặt bằng, mặt đứng, mặt cắt, chi tiết, bảng cửa, khối 3D, nhà xưởng khung thép mái dốc), ghép thành file DXF mở được bằng AutoCAD, đóng tờ A1 có khung tên và PDF, kèm trang phát lại có con trỏ từng AI đang vẽ. Dùng khi người dùng muốn vẽ mới mặt bằng, bộ bản vẽ từ mô tả hoặc ảnh phác, muốn nhiều AI cùng vẽ, hoặc nhắc "tổ đội vẽ", "vẽ như video". Không dùng để sửa file DWG có sẵn (pccc-ban-ve).
---

# Tổ đội vẽ CAD

Nhiều chương trình không thể cùng ghi một file DWG. Vì vậy: hình học chung chốt trong `khung.json`, mỗi AI giữ riêng lớp và vùng, ghi phần riêng, rồi ghép. Nhờ khung đã chốt, mọi AI chạy **cùng lúc**, không phải chờ nhau.

`QT` = thư mục chứa file này. `DIR` = thư mục bản vẽ. `DV` = `python "QT/scripts/doi_ve.py"`. Cần `pip install ezdxf shapely matplotlib pymupdf`; Windows đặt `PYTHONUTF8=1`. Không cần AutoCAD để vẽ.

| Agent | Vẽ |
|---|---|
| `cad-khung-nha` | Trục, cột, tường, cửa, thang, thiết bị vệ sinh |
| `cad-noi-that` | Nội thất, cây; mỗi khu một AI |
| `cad-ghi-chu` | Kích thước, tên phòng, mã cửa, cao độ |
| `cad-mat-dung-cat` | Mặt đứng, mặt cắt; mỗi hình một AI |
| `cad-chi-tiet` | Chi tiết phóng to, bảng cửa, khung tên |
| `cad-mo-hinh-3d` | Khối 3D, phối cảnh trục đo; mỗi hình một AI |
| `cad-nha-thep` | Nhà thép tiền chế: mặt bằng kết cấu mái, khung, xà gồ, giằng, nút, 3D khung |
| `cad-dong-to` | Đóng tờ A0 đến A3, khung tên, danh mục, PDF cả bộ; chạy sau khi soát |
| `cad-soat-ve` | Soát độc lập, không vẽ |

## Các bước
1. **Khung.** Lập `DIR/khung.json` theo `references/khung-json.md`. Thiếu kích thước quyết định (khổ đất, số tầng, bước cột, cao tầng, phòng) thì hỏi một lần, kèm đề xuất. Bộ phận có ở từ hai hình trở lên (mái sảnh, lam, vòm, bậc cấp) phải có số trong `chung`. Chia việc trong `doi`: khoảng 6 đến 12 AI, việc nặng thì chia vùng, không giao hai AI chung lớp và vùng.
2. **Duyệt.** `DV kiem-khung --goc "DIR"` đến khi hết `LOI`. Mở `DIR/khung.png` xem, đưa người dùng duyệt nếu họ có mặt. Người dùng bảo cứ làm thì đi tiếp.
3. **Xem trực tiếp** (máy có trình duyệt): chạy nền `DV xem --goc "DIR"`, đưa địa chỉ cho người dùng.
4. **Vẽ.** Gọi mọi AI trong `doi` **trong cùng một lượt**, mỗi mã một agent đúng `vai`. Nhiều hơn số agent chạy cùng lúc được thì chia lượt, khung nhà đi trước. AI đã chạy rồi thì gửi tiếp cho chính nó, đừng gọi mới.
5. **Ghép.** `DV ghep --goc "DIR"`. Còn `LOI` thì giao lại đúng AI đó, kèm nguyên văn dòng lỗi. Đọc mục lệch nhau trong các báo cáo: số nào hai AI hiểu khác nhau thì chốt vào `chung` của khung rồi giao lại AI bị lệch. Mặt cắt và 3D vẽ nội thất theo `ve/` của `cad-noi-that`, nên thường cần một lượt khớp lại sau khi nội thất xong.
6. **Soát.** `cad-soat-ve` xem DXF đã ghép. Lỗi giao lại cho AI giữ hình và lớp đó, rồi ghép, soát lại. Sau 3 vòng còn lỗi thì trình người dùng.
7. **Đóng tờ.** `cad-dong-to` khai `to`, `ho_so` rồi chạy `DV to`. Hỏi người dùng tên chủ đầu tư, địa điểm, đơn vị tư vấn; chưa có thì để trống, không đặt tên giả.
8. **Giao.** `ra/ho-so.pdf`, `ra/ho-so.dxf`, `ra/ban-ve.dxf`, `ra/mo-hinh-3d.dxf`, `ra/xem.html`. AutoCAD mở DXF rồi `SAVEAS` thành DWG.

## Lời giao việc
```
Bạn là AI-04. QT = <tuyệt đối>. DIR = <tuyệt đối>. Đọc QT/references/but-ve.md rồi làm theo mục của AI-04 trong DIR/khung.json.
<yêu cầu riêng của người dùng cho phần này, nguyên văn>
```
Agent không thấy hội thoại và không hỏi được người dùng.

## Giới hạn, phải nói với người dùng
- Đây là bản vẽ phương án. Kết cấu, thoát nạn, PCCC chưa được tính; người có chứng chỉ hành nghề phải kiểm và ký. Cần kiểm PCCC thì chuyển `pccc-thiet-ke`.
- `xem.html` là phát lại theo thứ tự nét, không phải tốc độ vẽ thật.
- Mặt đứng tự tính chỉ đúng với nhà có mặt ngoài thẳng, song song trục. Tường cong chưa hỗ trợ.
