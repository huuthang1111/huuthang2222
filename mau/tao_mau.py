"""Sinh mau/du-an.json: công trình hư cấu để thử công cụ, không dùng số liệu này cho hồ sơ thật."""
import json
import pathlib


def cn(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


W, H = 36000, 18000
phong = [
    {"ma": "101", "ten": "XƯỞNG LẮP RÁP", "da_giac": cn(0, 8000, 24000, 18000), "cao_tran": 4200, "dau_bao": "khoi", "chua_chay": "sprinkler"},
    {"ma": "102", "ten": "KHO", "da_giac": cn(24000, 8000, 36000, 18000), "cao_tran": 4200, "dau_bao": "khoi", "chua_chay": "sprinkler"},
    {"ma": "103", "ten": "HÀNH LANG", "da_giac": cn(0, 5600, 36000, 8000), "cao_tran": 3000, "dau_bao": "khoi", "chua_chay": "sprinkler"},
    {"ma": "104", "ten": "VĂN PHÒNG", "da_giac": cn(0, 0, 12000, 5600), "cao_tran": 3000, "dau_bao": "khoi", "chua_chay": "sprinkler"},
    {"ma": "105", "ten": "PHÒNG TRỰC", "da_giac": cn(12000, 0, 18000, 5600), "cao_tran": 3000, "dau_bao": "khoi", "chua_chay": "sprinkler"},
    {"ma": "106", "ten": "BẾP", "da_giac": cn(18000, 0, 26000, 5600), "cao_tran": 3000, "dau_bao": "nhiet", "chua_chay": "sprinkler"},
    {"ma": "107", "ten": "WC", "da_giac": cn(26000, 0, 31000, 5600), "cao_tran": 3000,
     "mien": {"bao_chay": "Khu vệ sinh, khu ẩm ướt: tra điều khoản miễn khi lập hồ sơ", "chua_chay": "Khu vệ sinh, khu ẩm ướt: tra điều khoản miễn khi lập hồ sơ"}},
    {"ma": "108", "ten": "PHÒNG KỸ THUẬT", "da_giac": cn(31000, 0, 36000, 5600), "cao_tran": 3000, "dau_bao": "khoi", "binh": "CO2",
     "mien": {"chua_chay": "Phòng điện: dùng phương tiện khác, tra điều khoản khi lập hồ sơ"}},
]
tuong = [{"tu": a, "den": b, "day": d, **k} for a, b, d, k in [
    ([0, 0], [W, 0], 200, {}), ([W, 0], [W, H], 200, {}), ([W, H], [0, H], 200, {}), ([0, H], [0, 0], 200, {}),
    ([0, 8000], [W, 8000], 200, {}), ([0, 5600], [W, 5600], 100, {}),
    ([24000, 8000], [24000, 18000], 200, {"ngan_chay": "EI60"}),
    ([12000, 0], [12000, 5600], 100, {}), ([18000, 0], [18000, 5600], 100, {}),
    ([26000, 0], [26000, 5600], 100, {}), ([31000, 0], [31000, 5600], 100, {})]]
cua = [{"tam": t, "rong": r, "goc": g, "mo": m, **k} for t, r, g, m, k in [
    ([0, 6800], 1600, 90, 1, {"ra_ngoai": True}), ([36000, 6800], 1600, 90, -1, {"ra_ngoai": True}),
    ([0, 13000], 1800, 90, 1, {"ra_ngoai": True}), ([36000, 13000], 1800, 90, -1, {"ra_ngoai": True}),
    ([9000, 8000], 1600, 0, -1, {}), ([27400, 8000], 1600, 0, -1, {}),
    ([6000, 5600], 900, 0, 1, {}), ([15000, 5600], 900, 0, 1, {}), ([22000, 5600], 900, 0, 1, {}),
    ([28500, 5600], 900, 0, 1, {}), ([33500, 5600], 900, 0, 1, {})]]
da = {
    "du_an": {"ten": "CÔNG TRÌNH MẪU THỬ CÔNG CỤ", "dia_diem": "KHÔNG PHẢI CÔNG TRÌNH THẬT", "chu_dau_tu": "(MẪU)",
              "don_vi_tu_van": "(MẪU)", "ngay": "12/2026"},
    "cong_trinh": {"cong_nang": "Nhà sản xuất kết hợp văn phòng", "so_tang": 1, "nhom_nguy_co": None, "bac_chiu_lua": None},
    "thiet_ke": {"sprinkler": {"khoang_cach": 3200, "tuong_max": 1600, "can_cu": "Số chọn để thử công cụ",
                               "dn_theo_so_dau": [[2, 25], [3, 32], [5, 40], [10, 50], [30, 80], [100, 100]]},
                 "hong_nuoc": {"ban_kinh": 26000}},
    "tieu_chuan": {},
    "tang": [{"ma": "T1", "ten": "TẦNG 1", "cao_do": 0, "chieu_cao": 4500, "phong": phong, "tuong": tuong, "cua": cua,
              "cot": [[x, y, 400, 400] for x in range(0, 36001, 6000) for y in (0, 8000, 18000)],
              "truc_x": [[str(i + 1), x] for i, x in enumerate(range(0, 36001, 6000))],
              "truc_y": [["A", 0], ["B", 8000], ["C", 18000]]}],
}
if __name__ == "__main__":
    pathlib.Path(__file__).with_name("du-an.json").write_text(json.dumps(da, ensure_ascii=False, indent=1), "utf-8")
