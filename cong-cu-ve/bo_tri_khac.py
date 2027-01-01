"""Hình học báo cháy, hút khói, đèn sự cố, chỉ dẫn, bình chữa cháy, thoát nạn, cáp điện PCCC. CHỈ DỮ LIỆU, không vẽ.

Hệ toạ độ (khoá "he" của từng mục), đơn vị m, x Đông, y Bắc:
    "NX" gốc trục 1-A nhà xưởng; "NK" gốc trục A-1 nhà kho; "TB", "ND", "NS", "BV" gốc góc Tây - Nam từng nhà; "TMB" gốc góc Tây - Nam khu đất.
    tmb(he, x, y) đổi sang toạ độ tổng mặt bằng. z: cao độ thiết bị so với nền ±0,000 của nhà.
Tên khoá "kh" là ký hiệu trong ve.py (KHOI, NHIET, TIA-P, TIA-G, NUT, CHUONG, DEN-CHOP, MD-GS, MD-DK, MD-CL, TU-BC, QUAT, TU-QUAT, CAP-GIO, EXIT, HUONG, SC, BINH-BOT, BINH-CO2, BINH-XE, TU-PD).
Kiểm: python3 kiem_bo_tri_khac.py. Số tính: 03_BANG_TINH/BT-02, 00_QUY_TRINH/kq-khac.json.
"""
from ve import DA
HM = DA["hang_muc"]; KE = HM["NK"]["ke"]
GOC_NHA = {k: (HM[k]["x"], HM[k]["y"]) for k in HM} | {"TMB": (0, 0)}
def tmb(he, x, y): a, b = GOC_NHA[he]; return (round(a + x, 3), round(b + y, 3))
def cao_mai(he, x, y):
    """Cao độ mặt mái tại điểm trong nhà NX, NK."""
    h = HM[he]; d = y if he == "NX" else x; return round(h["H_ranh_thu"] + h["doc_mai"] * min(d, 48 - d), 3)
def _tb(he, kh, x, y, z, **k): return dict(he=he, kh=kh, x=round(x, 3), y=round(y, 3), z=round(z, 3), **k)

# ---------------------------------------------------------------- 1. THIẾT BỊ BÁO CHÁY
# Mỗi thiết bị có "vong" (1..4), "ma" = địa chỉ "L<vòng>-<số>", "vung" phát hiện cháy. Thứ tự trong VONG[n] là thứ tự đi cáp.
def _k(he, x, y, vung, z=None): return _tb(he, "KHOI", x, y, cao_mai(he, x, y) - .45 if z is None else z, vung=vung)
def _h(he, x, y, vung, z): return _tb(he, "NHIET", x, y, z, vung=vung)
def _n(he, x, y, mat, vung): return _tb(he, "NUT", x, y, 1.4, mat=mat, vung=vung)      # mat: mặt tường gắn (S, N, W, E) hoặc "COT", "KE"
def _m(he, kh, x, y, viec, hop): return _tb(he, {"MI": "MD-GS", "MO": "MD-DK", "CL": "MD-CL"}[kh], x, y, 1.5, viec=viec, hop=hop)
_Y5 = [4.8, 14.4, 24.0, 33.6, 43.2]
def _cot(x, vung, len_): return [_k("NX", x, y, vung) for y in (_Y5 if len_ else _Y5[::-1])]
VUNG_BAO_CHAY = {  # vùng phát hiện: (tên, diện tích m2)
    "NX-1": ("Nhà xưởng, trục 1-4", 27 * 48 - 216), "NX-2": ("Nhà xưởng, trục 4-6", 18 * 48), "NX-3": ("Nhà xưởng, trục 6-8", 18 * 48), "NX-4": ("Nhà xưởng, trục 8-11", 27 * 48), "NX-5": ("Khối phòng phụ nhà xưởng", 216), "NX-6": ("Chữa cháy tự động nhà xưởng", 4320),
    "NK-1": ("Nhà kho, nửa phía Tây, trục A-B", 1728), "NK-2": ("Nhà kho, nửa phía Đông, trục B-C", 1728), "NK-3": ("Cụm van VA, trong giá dãy K1-K4", 0), "NK-4": ("Cụm van VB, trong giá dãy K5-K9", 0), "NK-5": ("Cụm van VC, dưới mái nhà kho", 3456),
    "TB": ("Trạm bơm", 96), "ND": ("Trạm điện, máy phát", 96), "NS": ("Nhà sạc xe nâng", 84), "BV": ("Nhà bảo vệ", 30)}
_vp, _nam, _nu, _dien = 3.5, 3.5, 3.5, 3.5
VONG = {1: [
    _m("NX", "CL", 82.6, .25, "đầu vòng 1", "HM-X4"),
    _m("NX", "MO", 64.9 + .9, .25, "mở cửa cuốn S63", "HM-S63"), _m("NX", "MI", 64.9 + 1.2, .25, "trạng thái mở cửa S63", "HM-S63"),
    _n("NX", 41.7, .25, "S", "NX-2"), _m("NX", "MO", 30.9, .25, "mở cửa cuốn S27", "HM-S27"), _m("NX", "MI", 31.2, .25, "trạng thái mở cửa S27", "HM-S27"), _n("NX", 14.7, .25, "S", "NX-1"), _n("NX", .25, 7.2, "W", "NX-1"),
    _k("NX", 4.5, 4.8, "NX-1"), _m("NX", "CL", 4.5, 12.6, "ranh vùng NX-1 / NX-5", "HM-X1") | {"z": 3.3}, _k("NX", 2.5, 14.5, "NX-5", _dien), _k("NX", 6.5, 14.5, "NX-5", _dien),
    _m("NX", "MO", .5, 15.2, "cắt thông gió chung nhà xưởng", "HM-X1"), _m("NX", "MO", .5, 15.5, "cắt điện công nghệ nhà xưởng", "HM-X1"), _m("NX", "MI", .5, 15.8, "nguồn chiếu sáng sự cố nhà xưởng", "HM-X1"),
    _k("NX", 2.3, 21, "NX-5", _vp), _k("NX", 6.7, 21, "NX-5", _vp), _n("NX", 8.65, 22.1, "E", "NX-5"), _h("NX", 6.7, 27.75, "NX-5", _nam), _h("NX", 2.3, 27.75, "NX-5", _nam), _h("NX", 2.3, 33.25, "NX-5", _nu), _h("NX", 6.7, 33.25, "NX-5", _nu), _m("NX", "CL", 6.7, 35.5, "ranh vùng NX-5 / NX-1", "HM-X2") | {"z": 3.3},
    _k("NX", 4.5, 33.6, "NX-1"), _k("NX", 4.5, 24.0, "NX-1"), _k("NX", 4.5, 14.4, "NX-1"), _k("NX", 4.5, 43.2, "NX-1"), _n("NX", .25, 43.2, "W", "NX-1"),
    *[_m("NX", "MI", round(7.3 + .25 * i, 2), 47.75, v, "HM-X2") | ({"vung": "NX-6"} if i < 3 else {}) for i, v in enumerate(("công tắc dòng chảy cụm van nhà xưởng", "công tắc áp lực cụm van nhà xưởng", "công tắc dòng chảy nhánh phòng phụ", "trạng thái van khóa cụm van nhà xưởng", "trạng thái van chia đoạn mạng họng nước nhà xưởng"))],
    _n("NX", 14.7, 47.75, "N", "NX-1"), *_cot(13.5, "NX-1", False), *_cot(22.5, "NX-1", True), _m("NX", "CL", 27.25, 42.0, "ranh vùng NX-1 / NX-2", "HM-X3") | {"z": 9.5},
    *_cot(31.5, "NX-2", False), _n("NX", 36.0, 23.65, "COT", "NX-2"), *_cot(40.5, "NX-2", True),
    _m("NX", "MO", 30.9, 47.75, "mở cửa cuốn N27", "HM-N27"), _m("NX", "MI", 31.2, 47.75, "trạng thái mở cửa N27", "HM-N27"),
    _m("NX", "MO", 37.1, 47.75, "chạy quạt khói vùng 1", "HM-QK1"), _m("NX", "MI", 37.35, 47.75, "quạt khói vùng 1 đang chạy", "HM-QK1"), _m("NX", "MI", 37.6, 47.75, "lỗi, mất nguồn tủ quạt vùng 1", "HM-QK1"),
    _n("NX", 41.7, 47.75, "N", "NX-2"), _m("NX", "CL", 86.8, .25, "cuối vòng 1", "HM-X5")],
  2: [
    _m("NX", "CL", 83.0, .6, "đầu vòng 2", "HM-X4"), _n("NX", 89.75, 7.2, "E", "NX-4"), *_cot(85.5, "NX-4", True), _n("NX", 89.75, 43.2, "E", "NX-4"),
    _n("NX", 77.7, 47.75, "N", "NX-4"), *_cot(76.5, "NX-4", False), _n("NX", 77.7, .25, "S", "NX-4"), *_cot(67.5, "NX-4", True), _m("NX", "CL", 63.25, 42.0, "ranh vùng NX-4 / NX-3", "HM-X6") | {"z": 9.5},
    _n("NX", 58.5, 47.75, "N", "NX-3"), *_cot(58.5, "NX-3", False), _n("NX", 58.5, .25, "S", "NX-3"), *_cot(49.5, "NX-3", True), _n("NX", 54.0, 23.65, "COT", "NX-3"),
    _m("NX", "MO", 66.6, 47.75, "mở cửa cuốn N63", "HM-N63"), _m("NX", "MI", 66.9, 47.75, "trạng thái mở cửa N63", "HM-N63"),
    _m("NX", "MO", 73.1, 47.75, "chạy quạt khói vùng 2", "HM-QK2"), _m("NX", "MI", 73.4, 47.75, "quạt khói vùng 2 đang chạy", "HM-QK2"), _m("NX", "MI", 73.7, 47.75, "lỗi, mất nguồn tủ quạt vùng 2", "HM-QK2"),
    _m("NX", "CL", 87.2, .6, "cuối vòng 2", "HM-X5")],
  3: []}
# Tia chiếu nhà kho: bộ thu phát ở tường biên, tấm phản xạ ở đỉnh mái; tia đi dọc dốc mái, cách mái 0,5 m
TIA_Y = [6, 19, 32, 41, 53, 66]; _DT = .5
TIA = [dict(he="NK", y=y, x1=.3, z1=cao_mai("NK", .3, y) - _DT, x2=23.7, z2=cao_mai("NK", 23.7, y) - _DT, phia="W", vung="NK-1") for y in TIA_Y] + [dict(he="NK", y=y, x1=47.7, z1=cao_mai("NK", 47.7, y) - _DT, x2=24.3, z2=cao_mai("NK", 24.3, y) - _DT, phia="E", vung="NK-2") for y in TIA_Y]
def _t(y, e): t = TIA[TIA_Y.index(y) + (6 if e else 0)]; return _tb("NK", "TIA-P", t["x1"], y, t["z1"], vung=t["vung"], tia=TIA.index(t))
VONG[3] = [
    _m("NK", "CL", 26.0, .25, "đầu vòng 3", "HM-K1"), _m("NK", "MO", 32.3, .25, "mở cửa cuốn S30", "HM-S30"), _m("NK", "MI", 32.6, .25, "trạng thái mở cửa S30", "HM-S30"), _n("NK", 33.7, .25, "S", "NK-2"), _n("NK", 43.9, .25, "S", "NK-2"),
    _t(6, 1), _n("NK", 47.75, 12.4, "E", "NK-2"), _t(19, 1), _t(32, 1), _t(41, 1), _n("NK", 47.75, 42.9, "E", "NK-2"), _n("NK", 31.1, 43.3, "KE", "NK-2"), _t(53, 1), _t(66, 1), _n("NK", 47.75, 70.95, "E", "NK-2"),
    _n("NK", 37.2, 71.75, "N", "NK-2"), _n("NK", 24.8, 71.75, "N", "NK-1"), _m("NK", "CL", 23.6, 71.75, "ranh vùng NK-2 / NK-1", "HM-QK3"), _m("NK", "MO", 23.0, 71.75, "cắt thông gió, điện công nghệ nhà kho", "HM-QK3"), _m("NK", "MI", 22.7, 71.75, "nguồn chiếu sáng sự cố nhà kho", "HM-QK3"), _m("NK", "MO", 19.4, 71.75, "chạy 4 quạt khói nhà kho, trễ 4 min", "HM-QK3"), _m("NK", "MI", 19.1, 71.75, "quạt khói nhà kho đang chạy", "HM-QK3"), _m("NK", "MI", 18.8, 71.75, "lỗi, mất nguồn tủ quạt nhà kho", "HM-QK3"),
    _n("NK", 13.2, 71.75, "N", "NK-1"), *[_m("NK", "MI", round(10.05 - .15 * i, 2), 71.75, v, "HM-K2") | {"vung": z} for i, (v, z) in enumerate([(f"{a} cụm van {c}", n) for c, n in (("VA", "NK-3"), ("VB", "NK-4"), ("VC", "NK-5")) for a in ("công tắc dòng chảy", "công tắc áp lực", "trạng thái van khóa")] + [("trạng thái van ống góp, van chia đoạn mạng họng nước nhà kho", "")])], _m("NK", "CL", 1.3, 71.75, "ranh cụm van / NK-1", "HM-K2"),
    _n("NK", .25, 70.95, "W", "NK-1"), _t(66, 0), _t(53, 0), _n("NK", .25, 42.9, "W", "NK-1"), _n("NK", 16.9, 43.3, "KE", "NK-1"), _t(41, 0), _t(32, 0), _t(19, 0), _n("NK", .25, 12.4, "W", "NK-1"), _m("NK", "MO", .25, 9.6, "mở cửa cuốn W7", "HM-W7"), _m("NK", "MI", .25, 9.3, "trạng thái mở cửa W7", "HM-W7"), _t(6, 0),
    _n("NK", 4.1, .25, "S", "NK-1"), _n("NK", 14.3, .25, "S", "NK-1"), _m("NK", "MO", 20.1, .25, "mở cửa cuốn S18", "HM-S18"), _m("NK", "MI", 20.4, .25, "trạng thái mở cửa S18", "HM-S18"), _m("NK", "CL", 20.9, .25, "cuối vòng 3", "HM-K1")]
VONG[4] = [
    _m("BV", "CL", 2.0, 4.6, "đầu vòng 4", "HM-BV"), _n("NS", 6.0, .35, "COT", "NS"), _m("NS", "MO", 6.0, .15, "cắt điện bộ sạc xe nâng", "HM-NS"), _m("NS", "MI", 6.3, .15, "xác nhận đã cắt điện sạc", "HM-NS"),
    _m("TB", "CL", .4, 1.0, "vào trạm bơm", "HM-TB"), *[_m("TB", "MI", .4, round(1.4 + .25 * i, 2), v, "HM-TB") for i, v in enumerate([f"{b} {t}" for b in ("bơm điện cụm A", "bơm diesel cụm A", "bơm điện cụm B", "bơm diesel cụm B") for t in ("đang chạy", "lỗi, mất nguồn")] + ["lỗi bơm bù áp", "mức nước thấp ngăn bể 1", "mức nước thấp ngăn bể 2", "trạng thái van khóa trạm bơm"])], _m("TB", "MO", .4, 4.6, "khởi động cụm bơm B", "HM-TB"),
    _k("TB", 1.5, 5.5, "TB", 4.0), _h("TB", 5.3, 4.0, "TB", 4.0), _h("TB", 9.7, 4.0, "TB", 4.0), _n("TB", 3.1, .4, "S", "TB"), _m("TB", "CL", 11.5, 7.6, "ra trạm bơm", "HM-TB"),
    _m("ND", "CL", 4.3, 7.6, "vào trạm điện", "HM-ND"), _m("ND", "MI", 4.6, 7.6, "máy phát đang chạy", "HM-ND"), _m("ND", "MI", 4.9, 7.6, "lỗi máy phát", "HM-ND"), _m("ND", "MI", 5.2, 7.6, "vị trí bộ chuyển nguồn", "HM-ND"), _k("ND", 4.0, 4.0, "ND", 4.0), _k("ND", 1.5, 4.0, "ND", 4.0), _n("ND", 3.7, .4, "S", "ND"), _n("ND", 7.8, .4, "S", "ND"), _h("ND", 7.3, 4.0, "ND", 4.0), _h("ND", 10.3, 4.0, "ND", 4.0), _m("ND", "CL", 11.2, 7.6, "ra trạm điện", "HM-ND"),
    _k("BV", 3.0, 2.5, "BV", 3.0), _n("BV", 5.7, 3.4, "E", "BV"), _m("BV", "CL", 3.9, 4.6, "cuối vòng 4", "HM-BV")]
for _v, _ds in VONG.items():
    for _i, _d in enumerate(_ds): _d["vong"] = _v; _d["ma"] = f"L{_v}-{_i + 1:03d}"
    for _d in _ds:
        if _d["kh"] in ("KHOI", "NHIET", "TIA-P"):
            if "tia" in _d: TIA[_d["tia"]]["ma"] = _d["ma"]
THIET_BI_VONG = [d for v in VONG.values() for d in v]
DAU_BAO = [d for d in THIET_BI_VONG if d["kh"] in ("KHOI", "NHIET", "TIA-P")]
NUT_AN = [d for d in THIET_BI_VONG if d["kh"] == "NUT"]
MO_DUN = [d for d in THIET_BI_VONG if d["kh"].startswith("MD-")]
TAM_PHAN_XA = [_tb("NK", "TIA-G", t["x2"], t["y"], t["z2"], ma=t["ma"]) for t in TIA]
TRUNG_TAM = _tb("BV", "TU-BC", 3.0, 4.6, 1.5, ten="Trung tâm báo cháy địa chỉ 4 vòng")
TU_HIEN_THI = _tb("BV", "TU-HT", 1.0, 4.6, 1.5, ten="Bảng theo dõi, điều khiển bơm, quạt khói, cửa cấp bù")
MUC_AM_COI = 105   # dB(A) tại 1 m
# Chuông (còi) và đèn chớp: mỗi vị trí nút ấn một bộ, thêm hai phòng thay đồ. "nac": mạch tín hiệu
def _mach(d): return {"NK": "K2" if d["x"] >= 24.5 else "K1"}.get(d["he"], "P") if d["he"] != "NX" else ("X1" if d["x"] < 45 else "X2")
CHUONG_DEN = [_tb(d["he"], "CHUONG", d["x"], d["y"], 2.5, mat=d.get("mat", ""), nac=_mach(d), voi=d["ma"]) for d in NUT_AN] + [_tb("NX", "CHUONG", 8.7, y, 2.5, mat="E", nac="X1", voi=t) for y, t in ((29.0, "thay đồ nam"), (34.5, "thay đồ nữ"))]

# ---------------------------------------------------------------- 2. TUYẾN CÁP
def noi(*p, doc=True):
    """Nối các điểm bằng đoạn vuông góc; doc=True: đi y trước rồi x."""
    o = [tuple(p[0])]
    for q in p[1:]:
        a = o[-1]
        if abs(a[0] - q[0]) > 1e-6 and abs(a[1] - q[1]) > 1e-6: o.append((a[0], q[1]) if doc else (q[0], a[1]))
        if (round(q[0], 3), round(q[1], 3)) != (round(o[-1][0], 3), round(o[-1][1], 3)): o.append((q[0], q[1]))
    return [(round(x, 3), round(y, 3)) for x, y in o]
def _p(v, a, b): return [(d["x"], d["y"]) for d in VONG[v][a:b]]
def _tim(v, he, x, y): return next(i for i, d in enumerate(VONG[v]) if d["he"] == he and abs(d["x"] - x) < .01 and abs(d["y"] - y) < .01)
def _di(v, he, a, b, xen={}):
    """Điểm các thiết bị từ số a đến b (kể cả b), chèn điểm trung gian trước thiết bị i nếu i trong xen."""
    o = []
    for i in range(a, b + 1): o += xen.get(i, []); o.append((VONG[v][i]["x"], VONG[v][i]["y"]))
    return o
_T = lambda v, x, y, he="NX": _tim(v, he, x, y)
_n1, _n2, _n3, _n4 = (len(VONG[i]) - 1 for i in (1, 2, 3, 4))
_X1 = noi(*_di(1, "NX", 0, _n1, {_T(1, .25, 7.2): [(.25, .25)], _T(1, 4.5, 12.6): [(4.5, 11.0)], _T(1, .5, 15.2): [(6.5, 13.2), (.5, 13.2)], _T(1, 2.3, 21): [(.5, 19.5), (2.3, 19.5)], _T(1, 4.5, 33.6): [(6.7, 36.6), (4.5, 36.6)], _T(1, 4.5, 43.2): [(3.9, 14.4), (3.9, 42.6), (4.5, 42.6)], _T(1, 7.3, 47.75): [(.25, 47.75)],
    _T(1, 13.5, 43.2): [(14.7, 46.5), (13.5, 46.5)], _T(1, 22.5, 4.8): [(13.5, 3.0), (22.5, 3.0)], _T(1, 27.25, 42.0): [(22.5, 45.0), (27.25, 45.0)], _T(1, 31.5, 43.2): [(27.25, 41.4), (28.6, 41.4), (28.6, 45.0), (31.5, 45.0)], _T(1, 36.0, 23.65): [(31.5, 3.0), (36.0, 3.0)], _T(1, 40.5, 4.8): [(37.0, 23.65), (37.0, 3.0), (40.5, 3.0)],
    _T(1, 30.9, 47.75): [(40.5, 45.6), (30.9, 45.6)], _n1: [(89.4, 47.75), (89.4, 1.6), (86.8, 1.6)]}))
_X2 = noi(*_di(2, "NX", 0, _n2, {1: [(89.75, .6)], _T(2, 85.5, 4.8): [(88.9, 7.2), (88.9, 3.6), (85.5, 3.6)], _T(2, 77.7, 47.75): [(89.75, 47.3), (77.7, 47.3)], _T(2, 76.5, 43.2): [(76.5, 47.75)], _T(2, 77.7, .25): [(76.5, .25)], _T(2, 67.5, 4.8): [(77.7, 3.0), (67.5, 3.0)], _T(2, 63.25, 42.0): [(67.5, 45.0), (63.25, 45.0)], _T(2, 58.5, 47.75): [(62.0, 42.0), (62.0, 47.75)], _T(2, 49.5, 4.8): [(58.5, 2.0), (49.5, 2.0)],
    _T(2, 54.0, 23.65): [(49.5, 45.0), (54.0, 45.0)], _T(2, 66.6, 47.75): [(55.0, 23.65), (55.0, 46.4), (66.6, 46.4)], _n2: [(74.6, 47.75), (74.6, 47.0), (88.3, 47.0), (88.3, 2.4), (87.2, 2.4)]}))
_K = noi(*_di(3, "NK", 0, _n3, {_T(3, 47.7, 6, "NK"): [(47.7, .25)], _T(3, 31.1, 43.3, "NK"): [(47.2, 42.9), (47.2, 43.3)], _T(3, 47.7, 53, "NK"): [(31.1, 43.6), (47.7, 43.6)], _T(3, 37.2, 71.75, "NK"): [(47.75, 71.75)], _T(3, .25, 70.95, "NK"): [(.25, 71.75)], _T(3, 16.9, 43.3, "NK"): [(.8, 42.9), (.8, 43.6), (16.9, 43.6)], _T(3, .3, 41, "NK"): [(.3, 43.3)], _T(3, 4.1, .25, "NK"): [(.3, .25)]}))
_i = lambda he, kh=None: [i for i, d in enumerate(VONG[4]) if d["he"] == he]
def _doan4(he, xen={}): ids = _i(he); return _di(4, he, ids[0], ids[-1], xen)
_TBo = noi((.4, 0), *_doan4("TB", {_tim(4, "TB", 1.5, 5.5): [(.4, 5.5)], _tim(4, "TB", 3.1, .4): [(9.7, 2.0), (3.1, 2.0)], _tim(4, "TB", 11.5, 7.6): [(11.5, .4)]}), (11.5, 8))
_NDo = noi((4.3, 8), *_doan4("ND", {_tim(4, "ND", 4.0, 4.0): [(5.2, 7.0), (4.0, 7.0)], _tim(4, "ND", 3.7, .4): [(1.5, .4)], _tim(4, "ND", 7.3, 4.0): [(7.3, .4)], _tim(4, "ND", 11.2, 7.6): [(11.2, 4.0)]}), (11.2, 8))
_BVo = [(d["x"], d["y"]) for d in VONG[4] if d["he"] == "BV"]
def _d(he, ds, ngam=False, z=None): return dict(he=he, ds=[(round(x, 3), round(y, 3)) for x, y in ds], ngam=ngam, z=z)
# Các tuyến ngầm trên tổng mặt bằng: hào A (x = 102,6-103,4), hào B (x = 106,8-107,6) tới nhà xưởng; hào C (y = 12,2), D (y = 11,4) tới nhà kho; đường đi và đường về ở hai hào riêng
_bv = tmb("BV", 3.0, 4.6)
CAP_VONG = {  # mỗi vòng: các đoạn nối tiếp nhau, đầu và cuối tại trung tâm báo cháy
    1: [_d("TMB", [_bv, (102.0, 14.0), (102.6, 14.0), (102.6, 36.25)], True), _d("NX", _X1, z=5.4), _d("TMB", [(106.8, 36.25), (106.8, 15.3), (101.7, 15.3), (101.7, 12.6), _bv], True)],
    2: [_d("TMB", [_bv, (102.0, 13.7), (103.0, 13.7), (103.0, 36.6)], True), _d("NX", _X2, z=5.4), _d("TMB", [(107.2, 36.6), (107.2, 14.9), (102.4, 14.9), (102.4, 12.6), _bv], True)],
    3: [_d("TMB", [_bv, (104.6, 12.6), (104.6, 12.2), (158.0, 12.2), (158.0, 36.25)], True), _d("NK", _K, z=6.0), _d("TMB", [(152.9, 36.25), (152.9, 11.4), (104.4, 11.4), (104.4, 12.5), (102.0, 12.5), _bv], True)],
    4: [_d("BV", noi((3.0, 4.6), (2.0, 4.6))), _d("TMB", noi(tmb("BV", 2.0, 4.6), (101.0, 13.3), (111.5, 13.3), (111.5, 95.35), (96.0, 95.35), tmb("NS", 6.0, .35), doc=False), True), _d("NS", noi((6.0, .35), (6.0, .15), (6.3, .15))), _d("TMB", noi(tmb("NS", 6.3, .15), (96.3, 95.35), (24.4, 95.35), (24.4, 101.0)), True), _d("TB", _TBo), _d("TMB", noi((35.5, 109.0), (35.5, 111.7), (72.3, 111.7), (72.3, 109.0)), True), _d("ND", _NDo), _d("TMB", noi((79.2, 109.0), (79.2, 111.7), (112.5, 111.7), (112.5, 12.9), (105.6, 12.9), (105.6, 11.9), tmb("BV", 5.7, 3.9), doc=False), True), _d("BV", noi((5.7, 3.9), (3.0, 3.9), (3.0, 2.5), (5.3, 2.5), (5.3, 3.4), (5.7, 3.4), (5.7, 4.3), (3.9, 4.3), (3.9, 4.6), (3.0, 4.6)))]}
def _cd(m): return [(d["x"], d["y"]) for d in CHUONG_DEN if d["nac"] == m]
CAP_TIN_HIEU = {  # mạch chuông, đèn: từ trung tâm tới thiết bị cuối mạch
    "X1": [_d("TMB", [_bv, (102.0, 13.4), (103.4, 13.4), (103.4, 36.25)], True), _d("NX", noi((83.4, .25), (.25, .25), (.25, 7.2), (.25, 11.5), (9.4, 11.5), (9.4, 22.1), (8.65, 22.1), (9.4, 22.1), (9.4, 29.0), (8.7, 29.0), (9.4, 29.0), (9.4, 34.5), (8.7, 34.5), (9.4, 34.5), (9.4, 36.6), (.25, 36.6), (.25, 43.2), (.25, 47.75), (41.7, 47.75), (36.0, 47.75), (36.0, 23.65)), z=6.0)],
    "X2": [_d("TMB", [_bv, (102.9, 12.6), (102.9, 14.5), (107.6, 14.5), (107.6, 36.25)], True), _d("NX", noi((87.6, .25), (58.5, .25), (89.75, .25), (89.75, 47.75), (58.5, 47.75), (54.0, 47.75), (54.0, 23.65)), z=6.0)],
    "K1": [_d("TMB", [_bv, (102.0, 11.0), (152.5, 11.0), (152.5, 36.25)], True), _d("NK", noi((20.5, .25), (.25, .25), (.25, 42.9), (.25, 43.3), (16.9, 43.3), (.25, 43.3), (.25, 71.75), (13.2, 71.75)), z=6.0)],
    "K2": [_d("TMB", [_bv, (105.3, 12.6), (105.3, 11.8), (158.4, 11.8), (158.4, 36.25)], True), _d("NK", noi((26.4, .25), (47.75, .25), (47.75, 42.9), (47.75, 43.3), (31.1, 43.3), (47.75, 43.3), (47.75, 71.75), (24.8, 71.75)), z=6.0)],
    "P": [_d("BV", noi((3.0, 4.6), (5.7, 4.6), (5.7, 3.4))), _d("TMB", noi(tmb("BV", 5.7, 3.4), (111.1, 11.4), (111.1, 95.15), (96.0, 95.15), tmb("NS", 6.0, .35), (96.0, 95.15), (71.7, 95.15), (71.7, 101.4), doc=False), True), _d("ND", noi((3.7, .4), (7.8, .4))), _d("TMB", noi(tmb("ND", 7.8, .4), (75.8, 95.15), (27.1, 95.15), tmb("TB", 3.1, .4)), True)]}

# ---------------------------------------------------------------- 3. HÚT KHÓI, CẤP KHÔNG KHÍ BÙ
VUNG_KHOI = [dict(he="NX", ma="NX-V1", x1=0, y1=0, x2=45, y2=48, S=2160), dict(he="NX", ma="NX-V2", x1=45, y1=0, x2=90, y2=48, S=2160), dict(he="NK", ma="NK-V1", x1=0, y1=0, x2=48, y2=36, S=1728), dict(he="NK", ma="NK-V2", x1=0, y1=36, x2=48, y2=72, S=1728)]
MAN_KHOI = dict(he="NX", ds=[(45, .2), (45, 47.8)], z_duoi=4.0, ten="Màn ngăn khói cố định, vật liệu không cháy, từ mái xuống +4,000, gắn vào khung trục 6")
LO_QUAT = 1.4   # cạnh lỗ mở mái, m
QUAT = [dict(he="NX", kh="QUAT", ma=f"QK-X{i + 1}", x=x, y=20.5, vung="NX-V1" if x < 45 else "NX-V2", tu="TQ-X1" if x < 45 else "TQ-X2", Q=45000, P20=350, kW=11, D=1000) for i, x in enumerate((6, 21, 39, 51, 69, 84))] + \
       [dict(he="NK", kh="QUAT", ma=f"QK-K{i + 1}", x=27, y=y, vung="NK-V1" if y < 36 else "NK-V2", tu="TQ-K", Q=34000, P20=300, kW=7.5, D=900) for i, y in enumerate((12, 24, 48, 60))]   # Q m3/h mỗi quạt; P20: áp suất toàn phần Pa ở không khí 20 độ C; D mm đường kính cánh
TU_QUAT = [_tb("NX", "TU-QUAT", 38.4, 47.65, 1.5, ma="TQ-X1"), _tb("NX", "TU-QUAT", 75.0, 47.65, 1.5, ma="TQ-X2"), _tb("NK", "TU-QUAT", 21.0, 71.65, 1.5, ma="TQ-K")]
def _cc(he, ma): m, t = ma[0], float(ma[1:]); r = next(c for c in DA["cua"][he]["CC"] if c[0] == m and c[1] == t); W, H = HM[he]["dai_x"], HM[he]["dai_y"]; x, y = {"S": (t, 0), "N": (t, H), "W": (0, t), "E": (W, t)}[m]; return dict(he=he, kh="CAP-GIO", ma=f"{he}-{ma}", mat=m, x=x, y=y, rong=r[2], cao=r[3])
CUA_CAP_BU = [_cc("NX", m) | {"vung": "NX-V1" if m in ("S27", "N27") else "NX-V2", "cao_duoi_khoi": 4.0, "kW": .75} for m in HM["NX"]["cua_tu_mo_cap_bu"]] + [_cc("NK", m) | {"vung": "NK-V1, NK-V2", "cao_duoi_khoi": 2.5, "kW": .55} for m in HM["NK"]["cua_tu_mo_cap_bu"]]

# ---------------------------------------------------------------- 4. ĐÈN SỰ CỐ, ĐÈN CHỈ DẪN (ắc quy riêng trong đèn, từ 120 min)
def _mep(he, m, t, d=.25): W, H = HM[he]["dai_x"], HM[he]["dai_y"]; return {"S": (t, d), "N": (t, H - d), "W": (d, t), "E": (W - d, t)}[m]
EXIT = [_tb(he, "EXIT", *_mep(he, m, t), 2.4, mat=m, cua=f"{m}{t:g}") for he in ("NX", "NK") for m, t, *_ in DA["cua"][he]["TN"]] + [_tb("TB", "EXIT", 2, .4, 2.4, mat="S", cua="S2"), _tb("ND", "EXIT", 2.5, .4, 2.4, mat="S", cua="S2,5"), _tb("ND", "EXIT", 9, .4, 2.4, mat="S", cua="S9"), _tb("BV", "EXIT", 5.6, 2.5, 2.4, mat="E", cua="E2,5")]
LOI_DI_KE = [(a[1], b[0]) for a, b in zip(KE["day_x"], KE["day_x"][1:])]     # mép trái, mép phải 8 lối đi kệ
Y_NGANG = (KE["y_dau"] + 2.7 * 9, KE["y_dau"] + 2.7 * 10)                   # lối ngang khoang 10
HUONG = [_tb("NX", "HUONG", x, 24.4, 3.0, hai_mat=True, truc="y") for x in (18, 45, 72)] + [_tb("NK", "HUONG", b - .25, y, 2.3, hai_mat=True, truc="y") for a, b in LOI_DI_KE for y in (KE["y_dau"] + .05, Y_NGANG[0] - .05, KE["y_cuoi"] - .05)]
_kw = dict(cd=160, lm=1000, kh_den="SC-A"); _kk = dict(cd=100, lm=630, kh_den="SC-B")     # cd: cường độ sáng ở chế độ sự cố, đều trong góc 0-80 độ so với phương thẳng đứng; lm: quang thông
SC = [_tb("NX", "SC", x, y, 3.9, **_kw) for y, xs in ((12, (18, 36, 54, 72)), (23.65, (9.4, 27, 45, 63, 81)), (36, (18, 36, 54, 72))) for x in xs] + \
     [_tb("NX", "SC", *_mep("NX", m, t + (1.3 if m in "SN" else -1.3)), 3.5, mat=m, **_kw) for m, t, *_ in DA["cua"]["NX"]["TN"]] + [_tb("NX", "SC", *p, 3.5, mat=m, **_kw) for p, m in (((89.75, 1.2), "E"), ((89.75, 46.8), "E"), ((58.5, .25), "S"), ((58.5, 47.75), "N"), ((.25, 1.2), "W"), ((.25, 46.8), "W"), ((89.75, 30.0), "E"), ((89.75, 18.0), "E"))] + \
     [_tb("NX", "SC", 4.5, y, 3.2, phong=t, **_kk) for y, t in ((14.5, "Phòng kỹ thuật điện"), (21, "Văn phòng xưởng"), (27.75, "Thay đồ nam"), (33.25, "Thay đồ nữ"))] + \
     [_tb("NK", "SC", a + .05, y, 2.4, **_kk) for a, b in LOI_DI_KE for y in [KE["y_dau"] + 2.7 * i for i in (1, 4, 7)] + [Y_NGANG[1] - .05] + [KE["y_dau"] + 2.7 * i for i in (12, 15, 18)]] + \
     [_tb("NK", "SC", *_mep("NK", m, t), 2.4, mat=m, **_kk) for m, t in (("S", 1.0), ("S", 13.5), ("S", 24.9), ("S", 35.6), ("S", 47.0), ("W", 11.4), ("E", 11.4), ("E", 4.0), ("W", 3.5), ("N", 1.5), ("N", 10.8), ("N", 18.1), ("N", 25.0), ("N", 30.0), ("N", 34.8), ("N", 46.5))] + [_tb("NK", "SC", x, 16.35, 2.4, mat="KE", **_kk) for x in (6.7, 12.4, 18.1, 24.0, 29.9, 35.6, 41.3)] + \
     [_tb("TB", "SC", 1.5, 3.0, 3.5, phong="Sàn tủ điện", **_kk), _tb("TB", "SC", 7.5, 2.5, 3.0, phong="Gian máy bơm", **_kk), _tb("TB", "SC", 7.5, 7.0, 3.0, phong="Gian máy bơm", **_kk), _tb("ND", "SC", 2.8, 4.0, 3.5, phong="Phòng tủ điện", **_kk), _tb("ND", "SC", 8.8, 4.0, 3.5, phong="Phòng máy phát", **_kk), _tb("NS", "SC", 6.0, 3.5, 3.5, phong="Nhà sạc", **_kk), _tb("BV", "SC", 3.0, 3.4, 3.0, phong="Phòng trực", **_kk)]
for _i2, _d2 in enumerate(SC): _d2["ma"] = f"SC-{_i2 + 1:03d}"
TU_CS = [_tb("NX", "TU-CS", 1.0, 12.5, 1.5, ma="TC-X", ten="Tủ chiếu sáng sự cố nhà xưởng, trong phòng kỹ thuật điện"), _tb("NK", "TU-CS", 22.0, 71.65, 1.5, ma="TC-K", ten="Tủ chiếu sáng sự cố nhà kho")]
def _ran(ds, buoc):
    """Xếp các đèn theo dải x rộng buoc, đi lên rồi đi xuống."""
    b = {}
    for d in ds: b.setdefault(int(d["x"] // buoc), []).append((d["x"], d["y"]))
    o = []
    for i, k in enumerate(sorted(b)): o += sorted(b[k], key=lambda p: p[1], reverse=i % 2 == 1)
    return o
def _vien(he, ds):
    W, H = HM[he]["dai_x"], HM[he]["dai_y"]
    def t(p): x, y = p; return H - y if x < .5 else (H + x if y < .5 else (H + W + y if x > W - .5 else 2 * H + W + W - x))
    return sorted({(d["x"], d["y"]) for d in ds}, key=t)
_den = lambda he: [d for d in SC + EXIT + HUONG if d["he"] == he]
_bien = lambda he, d: min(d["x"], d["y"], HM[he]["dai_x"] - d["x"], HM[he]["dai_y"] - d["y"]) < .5
_xv = _vien("NX", [d for d in _den("NX") if _bien("NX", d)]); _kv = _vien("NK", [d for d in _den("NK") if _bien("NK", d)])
CAP_DEN = {"CX-1": [_d("NX", noi((1.0, 12.5), (1.0, 11.4), (.25, 11.4), (.25, 47.75), *[p for p in _xv], doc=True))], "CX-2": [_d("NX", noi((1.0, 12.5), (4.5, 12.5), *[(4.5, y) for y in (14.5, 21, 27.75, 33.25)], (4.5, 36.5), (9.4, 36.5), *_ran([d for d in _den("NX") if not _bien("NX", d) and "phong" not in d], 9.3)))],
           "CK-1": [_d("NK", noi((22.0, 71.65), (22.0, 71.75), *[p for p in _kv[::-1] if True]))], "CK-2": [_d("NK", noi((22.0, 71.65), (22.0, 69.0), *_ran([d for d in _den("NK") if not _bien("NK", d) and d["x"] < 22.6], 5.75)))], "CK-3": [_d("NK", noi((22.0, 71.65), (22.0, 69.4), *_ran([d for d in _den("NK") if not _bien("NK", d) and d["x"] >= 22.6], 5.75)[::-1]))]}

# ---------------------------------------------------------------- 5. BÌNH CHỮA CHÁY, DỤNG CỤ PHÁ DỠ
def _b(he, kh, x, y, sl, mat, noi_dat=""): return dict(he=he, kh=kh, x=x, y=y, sl=sl, mat=mat, noi=noi_dat)
BINH = [_b("NX", "BINH-BOT", x, .25, 2, "S") for x in (11.9, 32.4, 48.0, 55.9, 78.6)] + [_b("NX", "BINH-BOT", x, 47.75, 2, "N") for x in (15.6, 32.4, 48.0, 55.9, 78.6)] + [_b("NX", "BINH-BOT", x, 23.5, 2, "COT") for x in (18.3, 36.3, 54.3, 72.3)] + [_b("NX", "BINH-BOT", x, y, 1, "GIA", "") for x in (19.7, 41.7, 63.7, 82.3) for y in (15, 31.3)] + \
       [_b("NX", "BINH-BOT", .25, 8.4, 2, "W"), _b("NX", "BINH-BOT", .25, 39.6, 2, "W"), _b("NX", "BINH-BOT", 89.75, 8.4, 2, "E"), _b("NX", "BINH-BOT", 89.75, 19.3, 2, "E"), _b("NX", "BINH-BOT", 89.75, 39.6, 2, "E"), _b("NX", "BINH-CO2", 8.6, 13.4, 2, "E", "Phòng kỹ thuật điện"), _b("NX", "BINH-BOT", 8.6, 19.8, 1, "E", "Văn phòng xưởng")] + \
       [_b("NK", "BINH-BOT", x, y, 1, "KE") for y, xs in ((16.2, (7.5, 13.2, 18.9, 25.0, 30.7, 36.4, 42.1)), (43.2, (5.9, 11.6, 17.3, 23.0, 30.7, 34.8, 40.5)), (67.9, (6.7, 12.4, 18.1, 24.0, 29.9, 35.6, 41.3))) for x in xs] + [_b("NK", "BINH-BOT", 1.65, 16.2, 1, "KE"), _b("NK", "BINH-BOT", 46.35, 16.2, 1, "KE"), _b("NK", "BINH-BOT", 19.0, 43.2, 1, "KE"), _b("NK", "BINH-BOT", 29.0, 43.2, 1, "KE"), _b("NK", "BINH-BOT", 1.65, 43.2, 1, "KE"), _b("NK", "BINH-BOT", 46.35, 43.2, 1, "KE"), _b("NK", "BINH-BOT", .25, 67.5, 1, "W"), _b("NK", "BINH-BOT", 47.75, 67.5, 1, "E")] + \
       [_b("NK", "BINH-BOT", x, .25, 1, "S") for x in (6.3, 12.7, 23.3, 35.3, 41.7)] + [_b("NK", "BINH-BOT", x, 71.75, 1, "N") for x in (10.7, 25.5, 39.0)] + \
       [_b("TB", "BINH-BOT", 3.6, .4, 2, "S", "Gian máy bơm"), _b("ND", "BINH-CO2", 1.2, .4, 2, "S", "Phòng tủ điện"), _b("ND", "BINH-BOT", 10.3, .4, 2, "S", "Phòng máy phát"), _b("ND", "BINH-XE", 11.3, 1.0, 1, "E", "Phòng máy phát"), _b("NS", "BINH-BOT", .5, .4, 2, "COT", "Nhà sạc xe nâng"), _b("NS", "BINH-XE", 11.5, .6, 1, "COT", "Nhà sạc xe nâng"), _b("BV", "BINH-BOT", 5.7, 1.5, 1, "E", "Phòng trực"), _b("BV", "BINH-CO2", 5.7, .9, 1, "E", "Phòng trực")]
TU_PHA_DO = [dict(he="BV", kh="TU-PD", x=.4, y=3.2, sl=1, cho="Nhà xưởng"), dict(he="BV", kh="TU-PD", x=.4, y=2.2 - 1.0, sl=1, cho="Nhà kho")]

# ---------------------------------------------------------------- 6. CÁP ĐIỆN PHÒNG CHÁY (nguồn: tủ điện phòng cháy trong phòng tủ điện ND)
TU_DIEN_PC = _tb("ND", "TU-DIEN", 3.2, 7.5, 1.5, ma="TĐ-PC", ten="Tủ điện phòng cháy, có bộ chuyển nguồn tự động")
MAY_PHAT = _tb("ND", "MAY-PHAT", 8.8, 4.0, 0, ma="MF", ten="Máy phát điện diesel dự phòng")
TU_BOM = _tb("TB", "TU-DIEN", 1.5, 7.5, 1.5, ma="TĐ-B", ten="Tủ điều khiển bơm chữa cháy")
_o = tmb("ND", 3.2, 7.5)
CAP_DIEN = {  # ma: tới đâu, các đoạn. Đoạn ngoài nhà đi ngầm trong ống luồn
    "N1": dict(den="TĐ-B trạm bơm", doan=[_d("ND", [(3.2, 7.5), (3.2, 8.0)]), _d("TMB", noi((71.2, 109), (71.2, 112.3), (25.5, 112.3), (25.5, 109)), True), _d("TB", [(1.5, 8.0), (1.5, 7.5)])]),
    "N2": dict(den="TQ-X1 quạt khói nhà xưởng vùng 1", doan=[_d("ND", noi((3.2, 7.5), (.8, 7.5), (.8, 0))), _d("TMB", noi((68.8, 101), (68.8, 86.0), (58.4, 86.0), (58.4, 84.0)), True), _d("NX", [(38.4, 48.0), (38.4, 47.65)])]),
    "N3": dict(den="TQ-X2 quạt khói nhà xưởng vùng 2", doan=[_d("ND", noi((3.2, 7.5), (1.1, 7.5), (1.1, 0))), _d("TMB", noi((69.1, 101), (69.1, 86.4), (95.0, 86.4), (95.0, 84.0)), True), _d("NX", [(75.0, 48.0), (75.0, 47.65)])]),
    "N4": dict(den="TQ-K quạt khói nhà kho", doan=[_d("ND", noi((3.2, 7.5), (1.4, 7.5), (1.4, 0))), _d("TMB", noi((69.4, 101), (69.4, 99.7), (88.0, 99.7), (88.0, 99.4), (130.5, 99.4), (130.5, 108.7), (153.0, 108.7), (153.0, 108.0)), True), _d("NK", [(21.0, 72.0), (21.0, 71.65)])]),
    "N5": dict(den="TC-X chiếu sáng sự cố nhà xưởng", doan=[_d("ND", noi((3.2, 7.5), (.2 + .35, 7.5), (.55, 0))), _d("TMB", noi((68.55, 101), (68.55, 86.8), (18.9, 86.8), (18.9, 48.5), (20.0, 48.5)), True), _d("NX", noi((0, 12.5), (1.0, 12.5)))]),
    "N6": dict(den="Trung tâm báo cháy, phòng trực BV", doan=[_d("ND", noi((3.2, 7.5), (1.7 - .1, 7.5), (1.6, 0))), _d("TMB", noi((69.6, 101), (69.6, 100.1), (88.4, 100.1), (88.4, 99.8), (113.6, 99.8), (113.6, 13.7), (104.5, 13.7), (104.5, 12.6)), True), _d("BV", noi((5.5, 4.6), (3.0, 4.6)))])}
_mn = lambda x, y: (x, y)
CAP_QUAT = {  # từ tủ quạt lên mái, đi ngoài mái tới quạt (ống thép); cửa cấp bù đi ngoài tường
    **{q["ma"]: [_d("NX", noi((t["x"], t["y"]), (t["x"], 46.0 - .6 * (i % 3)), (q["x"], q["y"]), doc=False), z=12.2)] for i, q in enumerate(QUAT) if q["he"] == "NX" for t in TU_QUAT if t["ma"] == q["tu"]},
    **{q["ma"]: [_d("NK", noi((21.0, 71.65), (27.9 + .3 * i, 71.0), (27.9 + .3 * i, q["y"]), (q["x"], q["y"])), z=14.6)] for i, q in enumerate([q for q in QUAT if q["he"] == "NK"])},
    "NX-N27": [_d("NX", noi((38.4, 47.65), (38.4, 48.2), (29.8, 48.2), (29.8, 48.0)))], "NX-S27": [_d("NX", noi((38.4, 47.65), (38.4, 48.4), (-.3, 48.4), (-.3, -.3), (24.2, -.3), (24.2, 0)))],
    "NX-N63": [_d("NX", noi((75.0, 47.65), (75.0, 48.2), (65.8, 48.2), (65.8, 48.0)))], "NX-S63": [_d("NX", noi((75.0, 47.65), (75.0, 48.4), (90.3, 48.4), (90.3, -.3), (65.8, -.3), (65.8, 0)))],
    "NK-W7": [_d("NK", noi((21.0, 71.65), (21.0, 72.2), (-.2, 72.2), (-.2, 9.2), (0, 9.2)))], "NK-S18": [_d("NK", noi((21.0, 71.65), (21.0, 72.35), (-.35, 72.35), (-.35, -.3), (16.1, -.3), (16.1, 0)))], "NK-S30": [_d("NK", noi((21.0, 71.65), (21.0, 72.2), (48.3, 72.2), (48.3, -.3), (31.9, -.3), (31.9, 0)))],
    "TC-K": [_d("NK", [(21.0, 71.65), (22.0, 71.65)])]}
VO_TAI = dict(NX=150, NK=15)

# ---------------------------------------------------------------- 7. ĐƯỜNG THOÁT NẠN (đo theo đường đi vuông góc, tránh dây chuyền, kệ, tường phòng, cột)
# Mỗi cửa: đường dài nhất trong phần diện tích gần cửa đó nhất. Sinh bởi kiem_bo_tri_khac.py --sinh
DUONG_THOAT_NAN = []
#<TN>
DUONG_THOAT_NAN = [
    {'he': 'NX', 'cua': 'S13.5', 'ds': [(26.5, 24.0), (26.5, 22.25), (13.5, 22.25), (13.5, 0.0)], 'dai': 37.0},
    {'he': 'NX', 'cua': 'S40.5', 'ds': [(58.5, 24.0), (58.5, 22.25), (40.5, 22.25), (40.5, 0.0)], 'dai': 42.0},
    {'he': 'NX', 'cua': 'S76.5', 'ds': [(58.75, 24.0), (61.75, 24.0), (61.75, 6.25), (76.5, 6.25), (76.5, 0.0)], 'dai': 41.75},
    {'he': 'NX', 'cua': 'N13.5', 'ds': [(27.0, 24.5), (27.0, 25.75), (13.5, 25.75), (13.5, 48.0)], 'dai': 37.0},
    {'he': 'NX', 'cua': 'N40.5', 'ds': [(58.5, 24.25), (58.5, 25.75), (40.5, 25.75), (40.5, 48.0)], 'dai': 41.75},
    {'he': 'NX', 'cua': 'N76.5', 'ds': [(58.75, 24.25), (61.75, 24.25), (61.75, 43.75), (76.5, 43.75), (76.5, 48.0)], 'dai': 41.5},
    {'he': 'NX', 'cua': 'E6', 'ds': [(67.5, 23.75), (67.5, 21.75), (89.25, 21.75), (89.25, 6.0), (90.0, 6.0)], 'dai': 40.25},
    {'he': 'NX', 'cua': 'E42', 'ds': [(67.25, 24.0), (67.25, 25.75), (82.75, 25.75), (82.75, 42.0), (90.0, 42.0)], 'dai': 40.75},
    {'he': 'NX', 'cua': 'W6', 'ds': [(9.5, 24.0), (9.5, 6.0), (0.0, 6.0)], 'dai': 27.5},
    {'he': 'NX', 'cua': 'W42', 'ds': [(9.5, 24.25), (9.5, 42.0), (0.0, 42.0)], 'dai': 27.25},
    {'he': 'NX', 'cua': 'W6', 'ds': [(0.5, 12.5), (0.5, 14.5), (9.5, 14.5), (9.5, 6.0), (0.0, 6.0)], 'dai': 29.0, 'phong': 'Phòng kỹ thuật điện'},
    {'he': 'NX', 'cua': 'W6', 'ds': [(0.5, 17.5), (1.75, 17.5), (1.75, 21.0), (9.5, 21.0), (9.5, 6.0), (0.0, 6.0)], 'dai': 37.0, 'phong': 'Văn phòng xưởng, kiểm tra chất lượng'},
    {'he': 'NX', 'cua': 'W42', 'ds': [(0.5, 25.5), (0.5, 27.75), (9.5, 27.75), (9.5, 42.0), (0.0, 42.0)], 'dai': 35.0, 'phong': 'Thay đồ nam, vệ sinh nam'},
    {'he': 'NX', 'cua': 'W42', 'ds': [(0.5, 31.0), (1.5, 31.0), (1.5, 33.25), (9.5, 33.25), (9.5, 42.0), (0.0, 42.0)], 'dai': 29.5, 'phong': 'Thay đồ nữ, vệ sinh nữ'},
    {'he': 'NK', 'cua': 'S3', 'ds': [(24.0, 8.25), (3.0, 8.25), (3.0, 0.0)], 'dai': 29.25},
    {'he': 'NK', 'cua': 'S45', 'ds': [(24.25, 8.25), (45.0, 8.25), (45.0, 0.0)], 'dai': 29.0},
    {'he': 'NK', 'cua': 'N12', 'ds': [(22.25, 51.0), (21.0, 51.0), (21.0, 69.25), (12.0, 69.25), (12.0, 72.0)], 'dai': 31.25},
    {'he': 'NK', 'cua': 'N36', 'ds': [(25.75, 51.0), (27.0, 51.0), (27.0, 69.25), (36.0, 69.25), (36.0, 72.0)], 'dai': 31.25},
    {'he': 'NK', 'cua': 'W13.5', 'ds': [(22.25, 27.75), (21.0, 27.75), (21.0, 13.5), (0.0, 13.5)], 'dai': 36.5},
    {'he': 'NK', 'cua': 'W42', 'ds': [(22.25, 28.0), (21.0, 28.0), (21.0, 42.0), (0.0, 42.0)], 'dai': 36.25},
    {'he': 'NK', 'cua': 'W70', 'ds': [(5.0, 56.0), (3.75, 56.0), (3.75, 70.0), (0.0, 70.0)], 'dai': 19.0},
    {'he': 'NK', 'cua': 'E13.5', 'ds': [(25.75, 27.75), (27.0, 27.75), (27.0, 13.5), (48.0, 13.5)], 'dai': 36.5},
    {'he': 'NK', 'cua': 'E42', 'ds': [(25.75, 28.0), (27.0, 28.0), (27.0, 42.0), (48.0, 42.0)], 'dai': 36.25},
    {'he': 'NK', 'cua': 'E70', 'ds': [(43.0, 56.0), (44.25, 56.0), (44.25, 70.0), (48.0, 70.0)], 'dai': 19.0},
]
#</TN>
DUONG_THOAT_NAN += [
    dict(he="TB", cua="S2", ds=[(11.4, 7.4), (11.4, 4.05), (5.2, 4.05), (3.0, 4.05), (2.0, 4.05), (2.0, 0)], dai=round(3.35 + 6.2 + 3 * 2.5 + 1.0 + 4.05, 1), ghi="đoạn thang tính bằng 3 lần chiều cao 2,5 m: điểm 3.3.2 QCVN 06:2022/BXD"),
    dict(he="ND", cua="S2,5", ds=[(.6, 7.4), (2.5, 7.4), (2.5, 0)], dai=9.3), dict(he="ND", cua="S9", ds=[(11.4, 7.4), (11.4, 1.5), (9.0, 1.5), (9.0, 0)], dai=9.8), dict(he="BV", cua="E2,5", ds=[(.6, 4.4), (.6, 2.5), (6.0, 2.5)], dai=7.3)]

def dai(ds): return round(sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) if abs(a[0] - b[0]) < 1e-6 or abs(a[1] - b[1]) < 1e-6 else ((a[0] - b[0])**2 + (a[1] - b[1])**2)**.5 for a, b in zip(ds, ds[1:])), 2)
def dai_cap(doan): return round(sum(dai(d["ds"]) for d in doan), 1)
