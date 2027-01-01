# khung.json

Phần hình học dùng chung. Phiên chính lập, người dùng duyệt `khung.png`, sau đó **khóa**: sửa khung thì mọi AI liên quan chạy lại. Mẫu đầy đủ: `vi-du/thu-vien/khung.json` trong repo. Đơn vị mm; +x sang Đông, +y lên Bắc.

```json
{
 "du_an": "Tên công trình", "ky_hieu": "KT-01", "ty_le": 100,
 "truc": {"x": [["1", 0], ["2", 8000]], "y": [["A", 0], ["B", 6000]]},
 "cot": {"rong": 300, "cao": 300, "bo": ["2-B"]},
 "tang": [{
   "ma": "T1", "ten": "Tầng 1", "cot_san": 0, "cao": 3600, "san_day": 120,
   "tuong": [{"ma": "W1", "tu": [0, 0], "den": [8000, 0], "day": 220}],
   "cua": [{"ma": "D1", "loai": "di", "tuong": "W1", "cach": 1500, "rong": 900, "cao": 2200, "be": 0,
            "canh": 1, "ban_le": "dau", "phia": "trai"}],
   "phong": [{"ma": "101", "ten": "PHÒNG KHÁCH", "bien": [[0,0],[8000,0],[8000,6000],[0,6000]], "nhan": [4000, 3000]}],
   "trong": [{"tam": [4000, 3000], "r": 1000}],
   "co_dinh": [{"ma": "ST-1", "loai": "thang-bo", "bien": [[0,3000],[3000,3000],[3000,6000],[0,6000]]}]
 }, {"ma": "T2", "nhu": "T1", "cot_san": 3600}],
 "mai": {"day": 150, "tuong_chan": 900},
 "chung": {"mai_sanh": {"x": [2000, 5000], "vuon": 1500, "day": 3000, "so_nhip": 3}},
 "ghi_chu": ["Cốt nền ngoài nhà -0.450."],
 "hinh": {"MB-T1": {"loai": "mat-bang", "tang": "T1", "ten": "MẶT BẰNG TẦNG 1", "goc": [0, 0], "khung_nhin": [-8000, -11000, 16000, 14000]}},
 "doi": [{"ma": "AI-01", "vai": "cad-khung-nha", "viec": "Trục, cột", "dot": 1, "giao": [{"hinh": "MB-T1", "lop": ["A-AXIS", "A-COLS"]}]}]
}
```

- `tuong`: theo tim. Nhìn từ `tu` đến `den`, "trai" là bên tay trái. Tường ngoài đi ngược chiều kim đồng hồ thì "trai" là phía trong nhà.
- `cua.cach`: từ đầu `tu` đến mép cửa. `loai`: `di`, `so`, `vach` (vách kính), `trong` (lỗ không cánh). `ma` là mã loại cửa, nhiều cửa dùng chung được. `ban_le`: `dau` hoặc `cuoi`; `phia`: cánh mở về bên nào.
- `phong.bien`: theo tim tường, diện tích lọt lòng được tính lại. `nhan`: chỗ giữ cho tên phòng, nội thất phải tránh; đặt lệch khỏi đường trục để nét trục không cắt chữ.
- `mai`: mái bằng khai `day`, `tuong_chan`. Mái dốc: `{"dang": "doc", "song_song": "x", "noc": 20000, "doc_pt": 10}`; `song_song` là trục mà đường nóc chạy dọc theo, `noc` là tọa độ nóc theo trục kia (bỏ thì dốc một phía), `doc_pt` là phần trăm. Cao tầng trên cùng là cao đỉnh cột. Lấy cao độ bằng `k.z_mai(x, y)`, `k.cao_noc()`. Mẫu: `vi-du/nha-xuong/khung.json`.
- `nhu`: lấy mọi khóa chưa khai từ tầng trước.
- `chung`: số liệu của mọi bộ phận xuất hiện ở **từ hai hình trở lên** mà không phải tường, cửa, cột, sàn: mái sảnh, lam, bậc cấp, vòm, lan can, dầm. Ghi thành số (vị trí, kích thước, số nhịp), tên khóa tự đặt. Thiếu mục này thì mỗi AI tự đoán một kiểu và các hình lệch nhau. `ghi_chu` chỉ để lời.
- `hinh`: `goc` là nơi điểm (0,0) của hình nằm trên bản vẽ; `khung_nhin` theo tọa độ riêng của hình, đủ chỗ cho kích thước và tên hình. `phong_to`: 5 là vẽ 1:20 trên bản 1:100. `loai`: `mat-bang`, `mat-dung` (`huong`: NAM, BAC, DONG, TAY), `mat-cat` (`truc`, `tai`, `nhin`), `ket-cau`, `so-do`, `chi-tiet`, `bang`, `3d`, `khung-ten`. Hình không được chồng nhau, trừ `khung-ten`.
- Hình `3d` nhìn từ Tây Nam. Ngang: từ `-(rộng y)·0.866` đến `(rộng x)·0.866`; đứng: từ 0 đến `(rộng x + rộng y)·0.5 + chiều cao`.
- `doi.giao`: `hinh`, `lop`, `vung` tùy chọn `[x0, y0, x1, y1]`. Hai AI không giữ chung lớp ở vùng chồng nhau. `dot`: thứ tự khi phát lại, không phải thứ tự chạy.
- `ho_so`, `to`: khung tên và danh sách tờ, xem `to-ban-ve.md`. Khai được sau khi vẽ xong.
