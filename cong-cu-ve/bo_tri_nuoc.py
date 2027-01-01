"""NGUỒN HÌNH HỌC DUY NHẤT của hệ nước chữa cháy (tính toán và bản vẽ cùng đọc). Chỉ dữ liệu và hàm trả dữ liệu, không vẽ.

HỆ TOẠ ĐỘ (m), ghi ở khoá "ht" của từng phần tử:
  "NX"  nội bộ nhà xưởng, gốc trục 1-A          "NK"  nội bộ nhà kho, gốc trục A-1
  "TB"  nội bộ nhà trạm bơm, gốc góc Tây - Nam   "TMB" tổng mặt bằng, gốc góc Tây - Nam khu đất
  z: cao độ so với ±0,000. Đổi sang tổng mặt bằng: tmb(ht, (x, y, z)).

DỮ LIỆU
  DAU    list đầu phun   {ma, he, ht, x, y, z, K, nhanh, treo:(x,y,z)}   he: NX-MAI, NX-PHONG, NK-GIA-D (tán +2,75), NK-GIA-T (tán +7,25), NK-MAI
         NK trong giá có thêm day (K1..K9), cum (VA, VB), hang (A, B)
  DOAN   list đoạn ống   {he, ten, ht, a:(x,y,z), b:(x,y,z), DN, ngam}   he: xem HE_ONG
  VAN    list van        {ma, loai, DN, ht, d:(x,y,z), he, ten, thuong}   loai: xem LOAI_VAN
  TU     list tủ họng    {ma, ht, x, y, z, mat, he}            TRU  list trụ ngoài nhà {ma, x, y, duong:(x,y)}
  H2C, TIEP_NUOC, XA_KHI, XA_CUOI, BICH, BOM, BINH_TICH_AP, GIA_CHE
  KHU    khu tính toán bất lợi {ten: {ht, da_giac, S, dau:[mã đầu phun], ghi}}
HÀM
  dau(he), doan(he), van(loai), gop(ds) (gộp đoạn thẳng hàng cùng DN để vẽ), dem() (đếm thiết bị, chiều dài ống), tmb(ht, p), mang() (đồ thị liên thông), kiem()
Chạy trực tiếp: python3 bo_tri_nuoc.py  in kết quả kiểm liên thông và số lượng.
"""
import json, math, os
from collections import defaultdict, deque
_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "HO_SO_MAU_NX_NK", "du-an.json"), encoding="utf-8"))
HM = _D["hang_muc"]; KE = HM["NK"]["ke"]
GOC = {"NX": (HM["NX"]["x"], HM["NX"]["y"]), "NK": (HM["NK"]["x"], HM["NK"]["y"]), "TB": (HM["TB"]["x"], HM["TB"]["y"]), "TMB": (0, 0)}
HE_ONG = {"NX-SP": "Sprinkler nhà xưởng", "NX-PHONG": "Sprinkler phòng phụ nhà xưởng", "NX-HN": "Họng nước trong nhà, nhà xưởng", "NX-CUM": "Ống góp cụm van nhà xưởng",
          "NK-GIA": "Sprinkler trong giá, nhà kho", "NK-MAI": "Sprinkler dưới mái, nhà kho", "NK-HN": "Họng nước trong nhà, nhà kho", "NK-CUM": "Ống góp cụm van nhà kho",
          "CAP": "Tuyến cấp từ trạm bơm đến cụm van", "NGOAI": "Mạng cấp nước ngoài nhà", "TB-HUT": "Ống hút trạm bơm", "TB-A": "Ống đẩy cụm bơm A", "TB-B": "Ống đẩy cụm bơm B",
          "TB-THU": "Ống thử bơm, ống xả áp về bể", "BE-CAP": "Ống cấp bù bể", "HUT-XE": "Ống chờ hút cho xe chữa cháy", "XA": "Ống xả, thử cuối tuyến"}
LOAI_VAN = {"chan": "Van chặn có tín hiệu giám sát", "buom": "Van bướm tay quay", "mot_chieu": "Van một chiều", "bao_dong": "Van báo động kiểu ướt", "xa_ap": "Van xả áp an toàn",
            "xa": "Van xả, van thử", "phao": "Van phao", "ro_hut": "Rọ hút có van một chiều", "dong_chay": "Công tắc dòng chảy", "ngam": "Van chặn ngầm trong hố van"}
K80, K115 = 0.4216, 0.6061          # l/s ứng với q = 10.K.căn(P), P tính MPa  (80 và 115 l/min.bar^0,5)
def _r(p): return tuple(round(float(c), 3) for c in p)
def tmb(ht, p):
    g = GOC[ht]; return _r((p[0] + g[0], p[1] + g[1]) + tuple(p[2:]))
def mai(nha, d):
    """Cao độ mặt dưới mái, d = khoảng cách tới trục biên theo phương nhịp."""
    return HM[nha]["H_ranh_thu"] + HM[nha]["doc_mai"] * min(d, 48 - d)
DAU, DOAN, VAN, TU, TRU, H2C, TIEP_NUOC, XA_KHI, XA_CUOI, BICH, BOM = [], [], [], [], [], [], [], [], [], [], []
def _o(he, ten, ht, pts, DN, ngam=False):
    pts = [_r(p) for p in pts]; DNs = DN if isinstance(DN, (list, tuple)) else [DN] * (len(pts) - 1)
    for a, b, d in zip(pts, pts[1:], DNs):
        if a != b: DOAN.append(dict(he=he, ten=ten, ht=ht, a=a, b=b, DN=d, ngam=ngam))
def _v(ma, loai, DN, ht, d, he, ten="", thuong="mở"): VAN.append(dict(ma=ma, loai=loai, DN=DN, ht=ht, d=_r(d), he=he, ten=ten or LOAI_VAN[loai], thuong=thuong))

def _nhanh(he, ten, ht, goc, dau, bang, z_ong):
    """Ống nhánh một phía: goc = điểm nối, dau = danh sách (x, y) từ gần ra xa; bang = hàm số đầu phun phía sau -> DN; z_ong(x, y)."""
    p = [goc] + [(x, y, z_ong(x, y)) for x, y in dau]; n = len(dau)
    for i in range(n): _o(he, ten, ht, [p[i], p[i + 1]], bang(n - i))

# ---------------------------------------------------------------- NHÀ XƯỞNG
NX_X = [round(1.5 + 3 * k, 3) for k in range(30)]
NX_Y = [1.8, 5.2, 8.6, 12.0, 15.4, 18.8, 22.2, 25.8, 29.2, 32.6, 36.0, 39.4, 42.8, 46.2]
NX_Y_CHINH, NX_Z_CHINH = 23.4, 10.5
TAN, ONG = .20, .32                # tán đầu phun, tim ống nhánh cách mặt dưới mái
DN_NX = lambda n: 32 if n == 1 else 40 if n == 2 else 50 if n == 3 else 65
_zx = lambda x, y: mai("NX", y) - ONG
for i, x in enumerate(NX_X):
    t = f"NX-N{i + 1:02d}"; g = (x, NX_Y_CHINH, _zx(0, NX_Y_CHINH)); _o("NX-SP", t, "NX", [(x, NX_Y_CHINH, NX_Z_CHINH), g], 65)
    _nhanh("NX-SP", t + "N", "NX", g, [(x, y) for y in NX_Y[6::-1]], DN_NX, _zx)
    d = (x, 24, _zx(0, 24)); _o("NX-SP", t + "B", "NX", [g, d], 65); _nhanh("NX-SP", t + "B", "NX", d, [(x, y) for y in NX_Y[7:]], DN_NX, _zx)
    for j, y in enumerate(NX_Y): DAU.append(dict(ma=f"X{i + 1:02d}.{j + 1:02d}", he="NX-MAI", ht="NX", x=x, y=y, z=round(mai("NX", y) - TAN, 3), K=K115, nhanh=t, treo=_r((x, y, _zx(0, y)))))
_o("NX-SP", "NX-ĐỨNG", "NX", [(11, 47.5, .8), (11, 47.5, 10.0)], 150); _o("NX-SP", "NX-CHÍNH", "NX", [(11, 47.5, 10.0), (11, 23.4, 10.0), (11, 23.4, NX_Z_CHINH)], 150)
_o("NX-SP", "NX-CHÍNH", "NX", [(NX_X[0], 23.4, NX_Z_CHINH), (11, 23.4, NX_Z_CHINH), (NX_X[-1], 23.4, NX_Z_CHINH)], 150)
# phòng trong khối phụ: ống đi trên mặt trần bê tông, đầu phun quay xuống xuyên trần
_ZP = 3.9; _o("NX-PHONG", "NX-P", "NX", [(11, 47.5, _ZP), (11, 46.85, _ZP), (6, 46.85, _ZP), (6, 34.6, _ZP)], 50)
_P = [(34.6, [4.5, 7.5]), (31.9, [4.5, 7.5]), (29.1, [4.5, 7.5]), (26.4, [4.5, 7.5]), (23.67, [1.5, 4.5, 7.5]), (21.0, [1.5, 4.5, 7.5]), (18.33, [1.5, 4.5, 7.5])]
for a, b in zip(_P, _P[1:]): _o("NX-PHONG", "NX-P", "NX", [(6, a[0], _ZP), (6, b[0], _ZP)], 50)
for j, (y, xs) in enumerate(_P):
    _o("NX-PHONG", f"NX-P{j + 1}", "NX", [(6, y, _ZP), (7.5, y, _ZP)], 32); _o("NX-PHONG", f"NX-P{j + 1}", "NX", [(6, y, _ZP), (4.5, y, _ZP)], 32)
    if 1.5 in xs: _o("NX-PHONG", f"NX-P{j + 1}", "NX", [(4.5, y, _ZP), (1.5, y, _ZP)], 32)
    for k, x in enumerate(xs): DAU.append(dict(ma=f"P{j + 1}.{k + 1}", he="NX-PHONG", ht="NX", x=x, y=y, z=3.40, K=K80, nhanh=f"NX-P{j + 1}", treo=_r((x, y, _ZP))))
# ống góp cụm van, họng nước
_o("NX-CUM", "GÓP NX", "NX", [(9.7, 47.5, .8), (12.2, 47.5, .8)], 150)
_o("NX-CUM", "TIẾP NƯỚC NX", "NX", [(10.05, 47.5, .8), (10.05, 48.15, .8)], 150); TIEP_NUOC.append(dict(ma="TN-NX", ht="NX", x=10.05, y=48.15, z=.8, cua="4 x DN65", DN=150, van="MC-TN1"))
NX_ZH = 6.0; _xw, _xe, _ys, _yn, _ym = .6, 89.4, 1.05, 46.95, 24.6
for k, x in ((1, 10.45), (2, 11.6)): _o("NX-HN", f"NX-H-ĐỨNG {k}", "NX", [(x, 47.5, .8), (x, 47.5, NX_ZH), (x, _yn, NX_ZH)], 100)
_o("NX-HN", "NX-H-VÒNG", "NX", [(10.45, _yn, NX_ZH), (_xw, _yn, NX_ZH), (_xw, _ym, NX_ZH), (_xw, _ys, NX_ZH), (_xe, _ys, NX_ZH), (_xe, _ym, NX_ZH), (_xe, _yn, NX_ZH), (11.6, _yn, NX_ZH), (10.45, _yn, NX_ZH)], 100)
_o("NX-HN", "NX-H-GIỮA", "NX", [(_xw, _ym, NX_ZH), (_xe, _ym, NX_ZH)], 80)
def _tu(nha, zv, ds):
    for i, (x, y, ng, mat) in enumerate(ds):
        ma = f"{nha}-T{i + 1:02d}"; TU.append(dict(ma=ma, ht=nha, x=x, y=y, z=1.2, mat=mat, he=nha + "-HN")); _o(nha + "-HN", ma, nha, [ng + (zv,), (x, y, zv), (x, y, 1.2)], 50)
_tu("NX", NX_ZH, [(x, .3, (x, _ys), "B") for x in (16.5, 36.6, 57.0, 79.5)] + [(x, 47.7, (x, _yn), "N") for x in (16.5, 36.6, 57.0, 79.5)] +
    [(.3, 9.6, (_xw, 9.6), "Đ"), (.3, 38.4, (_xw, 38.4), "Đ"), (89.7, 20.4, (_xe, 20.4), "T"), (89.7, 28.2, (_xe, 28.2), "T")] +
    [(9.35, 24.0, (9.35, _ym), "Đ")] + [(x, 24.35, (x, _ym), "B") for x in (27.0, 45.0, 63.0)])
for k, d in enumerate([(11.0, _yn), (46.8, _yn), (_xe, 25.8), (_xe, 23.4), (46.8, _ys), (_xw, 23.4), (_xw, 25.8)]): _v(f"V-HX{k + 1}", "chan", 100, "NX", d + (NX_ZH,), "NX-HN", "Van chia đoạn mạng họng nước")
for k, d in enumerate([(1.6, _ym), (88.4, _ym)]): _v(f"V-HX{k + 8}", "chan", 80, "NX", d + (NX_ZH,), "NX-HN", "Van chia đoạn mạng họng nước")
for k, x in ((1, 10.45), (2, 11.6)): _v(f"V-HXC{k}", "chan", 100, "NX", (x, 47.5, 1.4), "NX-HN", "Van cấp mạng họng nước")
_v("V-GX1", "chan", 150, "NX", (9.7, 47.5, .5), "CAP", "Van tuyến cấp 1"); _v("V-GX2", "chan", 150, "NX", (12.2, 47.5, .5), "CAP", "Van tuyến cấp 2"); _v("V-GX3", "chan", 150, "NX", (11.3, 47.5, .8), "NX-CUM", "Van ngăn đoạn ống góp")
_v("V-NX", "chan", 150, "NX", (11, 47.5, 1.0), "NX-SP", "Van chặn trước cụm van báo động"); _v("VX", "bao_dong", 150, "NX", (11, 47.5, 1.4), "NX-SP", "Cụm van báo động kiểu ướt nhà xưởng"); _v("V-XX", "xa", 50, "NX", (11, 47.3, 1.0), "NX-SP", "Van xả chính", "đóng")
_v("V-P", "chan", 50, "NX", (8.5, 46.85, _ZP), "NX-PHONG", "Van chặn nhánh phòng phụ"); _v("DC-P", "dong_chay", 50, "NX", (7.5, 46.85, _ZP), "NX-PHONG"); _v("MC-TN1", "mot_chieu", 150, "NX", (10.05, 47.85, .8), "NX-CUM", "Van một chiều họng tiếp nước")
_o("XA", "THỬ NX", "NX", [(88.5, 1.8, _zx(0, 1.8)), (89.6, 1.8, _zx(0, 1.8)), (89.6, 1.8, 1.5), (90.2, 1.8, 1.5)], 25); XA_CUOI.append(dict(ma="XC-NX", ht="NX", x=89.6, y=1.8, z=1.5, he="NX-SP")); _v("V-XC1", "xa", 25, "NX", (89.6, 1.8, 1.6), "XA", "Van thử cuối tuyến", "đóng")
BICH += [dict(ma="BX1", ht="NX", x=NX_X[0], y=23.4, z=NX_Z_CHINH, DN=150), dict(ma="BX2", ht="NX", x=NX_X[-1], y=23.4, z=NX_Z_CHINH, DN=150)]
XA_KHI += [dict(ma="XK-NX1", ht="NX", x=NX_X[-1], y=24, z=_r((0, 0, _zx(0, 24)))[2], DN=25, he="NX-SP"), dict(ma="XK-NX2", ht="NX", x=_xw, y=_ys, z=NX_ZH, DN=25, he="NX-HN"), dict(ma="XK-NX3", ht="NX", x=_xe, y=_ym, z=NX_ZH, DN=25, he="NX-HN")]

# ---------------------------------------------------------------- NHÀ KHO
# a) dưới mái: lưới 3,0 x 3,0
NK_X = [round(1.5 + 3 * k, 3) for k in range(16)]; NK_Y = [round(1.5 + 3 * k, 3) for k in range(24)]
NK_X_CHINH, NK_Z_CHINH = 23.4, 13.1
DN_NKM = lambda n: 32 if n <= 4 else 40
_zk = lambda x, y=0: mai("NK", x) - ONG
for j, y in enumerate(NK_Y):
    t = f"NK-M{j + 1:02d}"; g = (NK_X_CHINH, y, _zk(NK_X_CHINH)); _o("NK-MAI", t, "NK", [(NK_X_CHINH, y, NK_Z_CHINH), g], 40)
    _nhanh("NK-MAI", t + "T", "NK", g, [(x, y) for x in NK_X[7::-1]], DN_NKM, _zk)
    d = (24, y, _zk(24)); _o("NK-MAI", t + "Đ", "NK", [g, d], 40); _nhanh("NK-MAI", t + "Đ", "NK", d, [(x, y) for x in NK_X[8:]], DN_NKM, _zk)
    for i, x in enumerate(NK_X): DAU.append(dict(ma=f"M{j + 1:02d}.{i + 1:02d}", he="NK-MAI", ht="NK", x=x, y=y, z=round(mai("NK", x) - TAN, 3), K=K80, nhanh=t, treo=_r((x, y, _zk(x))), cum="VC"))
_o("NK-MAI", "VC-ĐỨNG", "NK", [(6.5, 71.5, .8), (6.5, 71.5, 11.0)], 100); _o("NK-MAI", "VC-CHÍNH", "NK", [(6.5, 71.5, 11.0), (NK_X_CHINH, 71.5, 11.0), (NK_X_CHINH, 71.5, NK_Z_CHINH), (NK_X_CHINH, NK_Y[0], NK_Z_CHINH)], [80, 80, 100])
# b) trong giá: hai tầng dưới tấm chắn +3,0 và +7,5; ống dọc kệ cấp từ giữa, tại mép Nam khoang 10
Y0, L_KE = KE["y_dau"], KE["y_cuoi"] - KE["y_dau"]; Y_DUNG = 40.6; Z_TRUC = 9.9
TANG = {"D": dict(he="NK-GIA-D", tam_chan=3.0, ong=2.90, tan=2.75), "T": dict(he="NK-GIA-T", tam_chan=7.5, ong=7.40, tan=7.25)}
HANG_A = [round(Y0 + .844 + 2.025 * k, 3) for k in range(25)] + [round(Y0 + L_KE - .170, 3)]
HANG_B = sorted(round(2 * Y0 + L_KE - y, 3) for y in HANG_A)          # gương của hàng A, so le nửa bước
HANG_D = [round(Y0 + .675 + 1.35 * k, 3) for k in range(38)]           # kệ đơn
DN_T = lambda n: 32 if n == 1 else 40 if n == 2 else 50 if n <= 4 else 65 if n <= 8 else 80   # cả hai tầng, đoạn xa dùng ống lớn để áp các đầu phun gần đều nhau
DN_NOI = {"T": 80, "D": 50}                                                                    # ống nối ống đứng - ống dọc kệ; tầng dưới nhỏ hơn để tiêu phần áp do chênh cao 4,5 m
_cum = lambda k: "VA" if k <= 4 else "VB"
DUNG = {}
for k, (a, b) in enumerate(KE["day_x"], 1):
    don = b - a < 2; hs = [("D", round((a + b) / 2, 3), HANG_D)] if don else [("A", round(a + .55, 3), HANG_A), ("B", round(b - .55, 3), HANG_B)]
    xd = (1.05 if k == 1 else 46.95) if don else round((a + b) / 2, 3); DUNG[f"K{k}"] = xd
    _o("NK-GIA", f"K{k}-ĐỨNG", "NK", [(xd, Y_DUNG, Z_TRUC), (xd, Y_DUNG, 7.40), (xd, Y_DUNG, 2.90)], [100 if don else 125, 65 if don else 80])
    for tg, T in TANG.items():
        z = T["ong"]; bang = DN_T
        for h, x, ys in hs:
            g = (x, Y_DUNG, z); _o("NK-GIA", f"K{k}{tg}{h}", "NK", [(xd, Y_DUNG, z), g], DN_NOI[tg])
            _nhanh("NK-GIA", f"K{k}{tg}{h}-N", "NK", g, [(x, y) for y in ys if y < Y_DUNG][::-1], bang, lambda *_: z); _nhanh("NK-GIA", f"K{k}{tg}{h}-B", "NK", g, [(x, y) for y in ys if y > Y_DUNG], bang, lambda *_: z)
            for i, y in enumerate(ys): DAU.append(dict(ma=f"K{k}{tg}{h}{i + 1:02d}", he=T["he"], ht="NK", x=x, y=y, z=T["tan"], K=K80, nhanh=f"K{k}{tg}{h}", treo=_r((x, y, z)), day=f"K{k}", hang=h, cum=_cum(k)))
_o("NK-GIA", "VA-ĐỨNG", "NK", [(3.85, 71.5, .8), (3.85, 71.5, Z_TRUC)], 150); _o("NK-GIA", "VA-CHÍNH", "NK", [(3.85, 71.5, Z_TRUC), (3.85, Y_DUNG, Z_TRUC)], 150); _o("NK-GIA", "VA-NGANG", "NK", [(DUNG["K1"], Y_DUNG, Z_TRUC), (3.85, Y_DUNG, Z_TRUC), (DUNG["K4"], Y_DUNG, Z_TRUC)], 150)
_o("NK-GIA", "VB-ĐỨNG", "NK", [(5.2, 71.5, .8), (5.2, 71.5, Z_TRUC)], 150); _o("NK-GIA", "VB-CHÍNH", "NK", [(5.2, 71.5, Z_TRUC), (5.2, 69.8, Z_TRUC), (20.95, 69.8, Z_TRUC), (20.95, Y_DUNG, Z_TRUC)], 150); _o("NK-GIA", "VB-NGANG", "NK", [(20.95, Y_DUNG, Z_TRUC), (DUNG["K9"], Y_DUNG, Z_TRUC)], 150)
# c) ống góp cụm van, họng nước
_o("NK-CUM", "GÓP NK", "NK", [(2.4, 71.5, .8), (8.4, 71.5, .8)], 200)
_o("NK-CUM", "TIẾP NƯỚC NK", "NK", [(4.5, 71.5, .8), (4.5, 72.15, .8)], 150); TIEP_NUOC.append(dict(ma="TN-NK", ht="NK", x=4.5, y=72.15, z=.8, cua="4 x DN65", DN=150, van="MC-TN2"))
NK_ZH = 9.3; _xw, _xe, _ys, _yn, _ym = 1.6, 46.4, .8, 70.9, 43.1
for k, x in ((1, 3.0), (2, 7.7)): _o("NK-HN", f"NK-H-ĐỨNG {k}", "NK", [(x, 71.5, .8), (x, 71.5, NK_ZH), (x, _yn, NK_ZH)], 100)
_o("NK-HN", "NK-H-VÒNG", "NK", [(3.0, _yn, NK_ZH), (_xw, _yn, NK_ZH), (_xw, _ym, NK_ZH), (_xw, _ys, NK_ZH), (_xe, _ys, NK_ZH), (_xe, _ym, NK_ZH), (_xe, _yn, NK_ZH), (7.7, _yn, NK_ZH), (3.0, _yn, NK_ZH)], 100)
_o("NK-HN", "NK-H-GIỮA", "NK", [(_xw, _ym, NK_ZH), (_xe, _ym, NK_ZH)], 80)
_tu("NK", NK_ZH, [(.3, y, (_xw, y), "Đ") for y in (15.0, 40.5, 68.4)] + [(47.7, y, (_xe, y), "T") for y in (15.0, 40.5, 68.4)] + [(13.5, .3, (13.5, _ys), "B"), (34.5, .3, (34.5, _ys), "B"), (16.8, 71.7, (16.8, _yn), "N"), (31.2, 71.7, (31.2, _yn), "N"), (18.1, 43.2, (18.1, _ym), "N"), (29.9, 43.2, (29.9, _ym), "N")])
for k, d in enumerate([(5.35, _yn), (_xw, 44.3), (_xw, 41.9), (24.0, _ys), (_xe, 41.9), (_xe, 44.3)]): _v(f"V-HK{k + 1}", "chan", 100, "NK", d + (NK_ZH,), "NK-HN", "Van chia đoạn mạng họng nước")
for k, d in enumerate([(2.8, _ym), (45.2, _ym)]): _v(f"V-HK{k + 7}", "chan", 80, "NK", d + (NK_ZH,), "NK-HN", "Van chia đoạn mạng họng nước")
for k, x in ((1, 3.0), (2, 7.7)): _v(f"V-HKC{k}", "chan", 100, "NK", (x, 71.5, 1.4), "NK-HN", "Van cấp mạng họng nước")
for ma, x, t in (("VA", 3.85, "Cụm van báo động kiểu ướt, trong giá dãy K1 - K4"), ("VB", 5.2, "Cụm van báo động kiểu ướt, trong giá dãy K5 - K9"), ("VC", 6.5, "Cụm van báo động kiểu ướt, dưới mái")):
    he, dv = ("NK-MAI", 100) if ma == "VC" else ("NK-GIA", 150); _v("V-" + ma, "chan", dv, "NK", (x, 71.5, 1.0), he, "Van chặn trước cụm van báo động"); _v(ma, "bao_dong", dv, "NK", (x, 71.5, 1.4), he, t); _v("V-X" + ma[1], "xa", 50, "NK", (x, 71.3, 1.0), he, "Van xả chính", "đóng")
_v("V-GK1", "chan", 200, "NK", (2.4, 71.5, .5), "CAP", "Van tuyến cấp 1"); _v("V-GK2", "chan", 200, "NK", (8.4, 71.5, .5), "CAP", "Van tuyến cấp 2")
for i, x in enumerate((3.45, 5.85)): _v(f"V-GK{i + 3}", "chan", 200, "NK", (x, 71.5, .8), "NK-CUM", "Van ngăn đoạn ống góp")
_v("MC-TN2", "mot_chieu", 150, "NK", (4.5, 71.85, .8), "NK-CUM", "Van một chiều họng tiếp nước")
for k, (x, ng, he) in enumerate(((1.65, .4, "K1TD-N"), (46.35, 47.6, "K9TD-N"))):
    ye = HANG_D[0]; _o("XA", "THỬ " + he[:2], "NK", [(x, ye, 7.4), (x, 16.2, 7.4), (ng, 16.2, 7.4), (ng, 16.2, 1.5), (ng + (-.6 if ng < 9 else .6), 16.2, 1.5)], 25); XA_CUOI.append(dict(ma=f"XC-NK{k + 1}", ht="NK", x=ng, y=16.2, z=1.5, he="NK-GIA")); _v(f"V-XC{k + 2}", "xa", 25, "NK", (ng, 16.2, 1.6), "XA", "Van thử cuối tuyến", "đóng")
_o("XA", "THỬ MÁI", "NK", [(46.5, 1.5, _zk(46.5)), (47.6, 1.5, _zk(46.5)), (47.6, 1.5, 1.5), (48.2, 1.5, 1.5)], 25); XA_CUOI.append(dict(ma="XC-NK3", ht="NK", x=47.6, y=1.5, z=1.5, he="NK-MAI")); _v("V-XC4", "xa", 25, "NK", (47.6, 1.5, 1.6), "XA", "Van thử cuối tuyến", "đóng")
BICH += [dict(ma="BK1", ht="NK", x=NK_X_CHINH, y=NK_Y[0], z=NK_Z_CHINH, DN=100), dict(ma="BK2", ht="NK", x=DUNG["K1"], y=Y_DUNG, z=Z_TRUC, DN=150), dict(ma="BK3", ht="NK", x=DUNG["K9"], y=Y_DUNG, z=Z_TRUC, DN=150)]
XA_KHI += [dict(ma="XK-NK1", ht="NK", x=24, y=NK_Y[0], z=_r((0, 0, _zk(24)))[2], DN=25, he="NK-MAI"), dict(ma="XK-NK2", ht="NK", x=DUNG["K4"], y=Y_DUNG, z=Z_TRUC, DN=25, he="NK-GIA"), dict(ma="XK-NK3", ht="NK", x=DUNG["K8"], y=Y_DUNG, z=Z_TRUC, DN=25, he="NK-GIA"), dict(ma="XK-NK4", ht="NK", x=_xw, y=_ys, z=NK_ZH, DN=25, he="NK-HN"), dict(ma="XK-NK5", ht="NK", x=_xe, y=_ym, z=NK_ZH, DN=25, he="NK-HN")]

# ---------------------------------------------------------------- TUYẾN CẤP TRẠM BƠM - CỤM VAN (TMB, ngầm)
ZC = -1.65
_o("CAP", "CẤP 1", "TMB", [(29.7, 101.7, .4), (29.7, 101.7, ZC), (29.7, 97.8, ZC), (112.0, 97.8, ZC), (112.0, 109.6, ZC), (134.4, 109.6, ZC), (134.4, 107.5, ZC), (134.4, 107.5, .8)], 200, True)
_o("CAP", "CẤP 2", "TMB", [(30.5, 101.7, .4), (30.5, 101.7, ZC), (30.5, 98.6, ZC), (111.2, 98.6, ZC), (111.2, 110.2, ZC), (140.4, 110.2, ZC), (140.4, 107.5, ZC), (140.4, 107.5, .8)], 200, True)
_o("CAP", "CẤP 1 - NX", "TMB", [(29.7, 97.8, ZC), (29.7, 83.5, ZC), (29.7, 83.5, .8)], 150, True); _o("CAP", "CẤP 2 - NX", "TMB", [(32.2, 98.6, ZC), (32.2, 98.6, -2.05), (32.2, 83.5, -2.05), (32.2, 83.5, .8)], 150, True)
for k, d in enumerate([(31.0, 97.8), (33.0, 98.6), (29.7, 96.0), (32.2, 96.2), (110.6, 97.8), (110.2, 98.6)]): _v(f"V-C{k + 1}", "ngam", 200 if k not in (2, 3) else 150, "TMB", d + (ZC if k != 3 else -2.05,), "CAP", "Van ngầm tuyến cấp")
_o("CAP", "HỌNG 2 CỬA NX", "TMB", [(29.7, 85.2, ZC), (28.2, 85.2, ZC), (28.2, 85.2, .9), (28.2, 84.2, .9)], 100, True); H2C.append(dict(ma="H2C-NX", ht="TMB", x=28.2, y=84.2, z=.9, cua="2 x DN65"))
_o("CAP", "HỌNG 2 CỬA NK", "TMB", [(131.2, 109.6, ZC), (131.2, 100.0, ZC), (131.2, 100.0, .9), (131.8, 100.0, .9)], 100, True); H2C.append(dict(ma="H2C-NK", ht="TMB", x=131.8, y=100.0, z=.9, cua="2 x DN65"))

# ---------------------------------------------------------------- MẠNG NGOÀI NHÀ (TMB, ngầm)
ZN = -1.15; DN_VONG = 200
VONG = {"A1": (33.2, 96.8), "A2": (33.9, 96.8), "B": (18, 96.8), "C": (18, 33.2), "D": (129.8, 33.2), "E": (182.8, 33.2), "F": (182.8, 111.2), "G": (129.8, 111.2), "H": (129.8, 96.8)}
CANH = [("A1", "B"), ("B", "C"), ("C", "D"), ("D", "E"), ("E", "F"), ("F", "G"), ("G", "H"), ("H", "D"), ("H", "A2"), ("A1", "A2")]
for p, q in CANH: _o("NGOAI", f"VÒNG {p}-{q}", "TMB", [VONG[p] + (ZN,), VONG[q] + (ZN,)], DN_VONG, True)
for ma, x, y, g in [("T1", 24, 33.5, (24, 33.2)), ("T2", 72, 33.5, (72, 33.2)), ("T3", 130.4, 33.5, (130.4, 33.2)), ("T4", 182.5, 64, (182.8, 64)), ("T5", 156, 111.5, (156, 111.2)), ("T6", 129.5, 72, (129.8, 72)), ("T7", 84, 96.5, (84, 96.8))]:
    TRU.append(dict(ma=ma, ht="TMB", x=x, y=y, z=0.0, duong=g, cua="1 x DN100, 2 x DN65")); _o("NGOAI", "NHÁNH " + ma, "TMB", [g + (ZN,), (x, y, ZN), (x, y, -.15)], 100, True)
for k, d in enumerate([(33.55, 96.8), (26, 96.8), (18, 64), (48, 33.2), (100, 33.2), (127.6, 33.2), (132.4, 33.2), (129.8, 35.4), (182.8, 90), (143, 111.2), (129.8, 99.0), (129.8, 94.6), (127.6, 96.8), (60, 96.8)]): _v(f"V-N{k + 1}", "ngam", DN_VONG, "TMB", d + (ZN,), "NGOAI", "Van chia đoạn mạng ngoài nhà")

# ---------------------------------------------------------------- TRẠM BƠM (nội bộ TB, sàn -2,500; trục bơm -1,900)
ZT = HM["TB"]["truc_bom"]; ZG = .4; Y_HUT, Y_GOP = 7.1, 2.4
_o("TB-HUT", "HÚT 1", "TB", [(15.0, Y_HUT, -4.65), (15.0, Y_HUT, ZT), (12.0, Y_HUT, ZT), (10.7, Y_HUT, ZT)], 300); _o("TB-HUT", "GÓP HÚT", "TB", [(10.7, Y_HUT, ZT), (6.4, Y_HUT, ZT)], 300)
_o("TB-HUT", "HÚT 2", "TB", [(27.0, 8.0, -4.65), (27.0, 8.0, ZT), (27.0, 9.7, ZT), (8.55, 9.7, ZT), (8.55, Y_HUT, ZT)], 300); _o("TB-HUT", "HÚT BÙ ÁP", "TB", [(6.4, Y_HUT, ZT), (4.6, Y_HUT, ZT), (4.6, 6.6, ZT)], 65)
for ma, ten, loai, x, dh, dd, w, l, he in (("A1", "Bơm A1, động cơ điện", "điện", 6.4, 250, 200, .8, 2.0, "TB-A"), ("A2", "Bơm A2, động cơ diesel, dự phòng", "diesel", 7.8, 250, 200, 1.0, 2.6, "TB-A"), ("B1", "Bơm B1, động cơ điện", "điện", 9.3, 200, 150, .7, 1.7, "TB-B"), ("B2", "Bơm B2, động cơ diesel, dự phòng", "diesel", 10.7, 200, 150, .9, 2.3, "TB-B")):
    _o("TB-HUT", "HÚT " + ma, "TB", [(x, Y_HUT, ZT), (x, 6.0, ZT)], dh); _o(he, "ĐẨY " + ma, "TB", [(x, 5.7, -1.6), (x, 5.7, ZG), (x, Y_GOP, ZG)], dd)
    BOM.append(dict(ma=ma, ten=ten, loai=loai, ht="TB", x=x, y=6.0, z=ZT, be=(x - w / 2, 6.0 - l, x + w / 2, 6.0), hut=(x, 6.0, ZT), day=(x, 5.7, -1.6), he=he))
    _v("V-H" + ma, "chan", dh, "TB", (x, 6.75, ZT), "TB-HUT", "Van chặn ống hút bơm"); _v("MC-" + ma, "mot_chieu", dd, "TB", (x, 5.7, -1.1), he, "Van một chiều ống đẩy"); _v("V-Đ" + ma, "chan", dd, "TB", (x, 5.7, -.6), he, "Van chặn ống đẩy")
BOM.append(dict(ma="A3", ten="Bơm bù áp, trục đứng", loai="điện", ht="TB", x=4.6, y=6.5, z=ZT, be=(4.35, 6.2, 4.85, 6.7), hut=(4.6, 6.6, ZT), day=(4.6, 6.4, -1.7), he="TB-A"))
_o("TB-A", "ĐẨY BÙ ÁP", "TB", [(4.6, 6.4, -1.7), (4.6, 6.4, ZG), (5.7, 6.4, ZG), (5.7, Y_GOP, ZG)], 50); _v("V-HA3", "chan", 65, "TB", (4.6, 6.9, ZT), "TB-HUT", "Van chặn ống hút bơm"); _v("MC-A3", "mot_chieu", 50, "TB", (4.6, 6.4, -1.1), "TB-A", "Van một chiều ống đẩy"); _v("V-ĐA3", "chan", 50, "TB", (4.6, 6.4, -.6), "TB-A", "Van chặn ống đẩy")
BINH_TICH_AP = dict(ma="BTA", ht="TB", x=3.7, y=7.0, z=-2.5, V=0.2, ghi="Bình tích áp 200 lít, nối ống đẩy bơm bù áp"); _o("TB-A", "NỐI BÌNH TÍCH ÁP", "TB", [(3.7, 7.0, -1.0), (3.7, 6.4, -1.0), (4.6, 6.4, -1.0)], 50)
_o("TB-A", "GÓP ĐẨY A", "TB", [(5.7, Y_GOP, ZG), (6.5, Y_GOP, ZG), (7.8, Y_GOP, ZG)], 200)
for k, x in ((1, 5.7), (2, 6.5)): _o("TB-A", f"RA A{k}", "TB", [(x, Y_GOP, ZG), (x, .7, ZG)], 200); _v(f"V-RA{k}", "chan", 200, "TB", (x, 1.5, ZG), "TB-A", "Van tuyến cấp ra nhà")
_v("V-GA", "chan", 200, "TB", (6.1, Y_GOP, ZG), "TB-A", "Van ngăn đoạn ống góp đẩy"); _v("V-GH1", "chan", 300, "TB", (8.2, Y_HUT, ZT), "TB-HUT", "Van ngăn đoạn ống góp hút"); _v("V-GH2", "chan", 300, "TB", (8.95, Y_HUT, ZT), "TB-HUT", "Van ngăn đoạn ống góp hút")
_v("V-S1", "chan", 300, "TB", (11.5, Y_HUT, ZT), "TB-HUT", "Van chặn ống hút từ ngăn 1"); _v("V-S2", "chan", 300, "TB", (8.55, 7.55, ZT), "TB-HUT", "Van chặn ống hút từ ngăn 2"); _v("RH1", "ro_hut", 300, "TB", (15.0, Y_HUT, -4.6), "TB-HUT"); _v("RH2", "ro_hut", 300, "TB", (27.0, 8.0, -4.6), "TB-HUT")
_o("TB-B", "GÓP ĐẨY B", "TB", [(9.2, Y_GOP, ZG), (10.7, Y_GOP, ZG)], 200)
for k, x in ((1, 9.2), (2, 9.9)): _o("TB-B", f"RA B{k}", "TB", [(x, Y_GOP, ZG), (x, .7, ZG), (x, .7, ZN), (x, -4.2, ZN)], 200); _v(f"V-RB{k}", "chan", 200, "TB", (x, 1.3, ZG), "TB-B", "Van tuyến ra mạng ngoài nhà")
_v("V-GB", "chan", 200, "TB", (9.6, Y_GOP, ZG), "TB-B", "Van ngăn đoạn ống góp đẩy")
_o("TB-THU", "THỬ BƠM A", "TB", [(7.8, Y_GOP, ZG), (7.8, Y_GOP, .8), (7.8, 1.9, .8), (11.4, 1.9, .8), (11.4, 1.9, -.7), (15.0, 1.9, -.7)], 150); _o("TB-THU", "THỬ BƠM B", "TB", [(10.7, Y_GOP, ZG), (10.7, Y_GOP, .8), (10.7, 1.9, .8)], 150)
_o("TB-THU", "XẢ ÁP", "TB", [(7.2, Y_GOP, ZG), (7.2, Y_GOP, .8), (7.2, 1.9, .8), (7.8, 1.9, .8)], 100)
_v("V-TA", "xa", 150, "TB", (7.8, 2.1, .8), "TB-THU", "Van thử bơm A", "đóng"); _v("V-TB", "xa", 150, "TB", (10.7, 2.1, .8), "TB-THU", "Van thử bơm B", "đóng"); _v("XA-A", "xa_ap", 100, "TB", (7.2, 2.1, .8), "TB-THU", "Van xả áp an toàn", "đóng")
LUU_LUONG_KE = dict(ma="FM", ht="TB", x=11.1, y=1.9, z=.8, DN=150, ghi="Đồng hồ lưu lượng thử bơm")
HO_THU = dict(ht="TB", x1=10.6, y1=.4, x2=11.4, y2=1.2, sau=.8)

# ---------------------------------------------------------------- BỂ
_b = HM["BN"]; BE = dict(ngan=[dict(ma="NGĂN 1", ht="TMB", x1=_b["x"] + .3, y1=_b["y"] + .3, x2=_b["x"] + 11.85, y2=_b["y"] + 9.7), dict(ma="NGĂN 2", ht="TMB", x1=_b["x"] + 12.15, y1=_b["y"] + .3, x2=_b["x"] + 23.7, y2=_b["y"] + 9.7)],
          muc_cao=_b["muc_cao_nhat"], muc_thap=_b["muc_thap_nhat"], day=_b["day"], V=_b["V_huu_ich"], ho_hut=[dict(ht="TMB", x=39.0, y=108.1, canh=1.0, day=-5.1), dict(ht="TMB", x=51.0, y=109.0, canh=1.0, day=-5.1)],
          lien_thong=dict(ht="TMB", x=50.0, y=102.0, z=-4.2, DN=300, ghi="Ống liên thông hai ngăn có van DN300"))
_o("BE-CAP", "CẤP BÙ BỂ", "TMB", [(113, 0, -.9), (113, 95.9, -.9), (60.5, 95.9, -.9), (60.5, 100.6, -.9), (60.5, 100.6, -.7)], 100, True); _o("BE-CAP", "CẤP BÙ BỂ", "TMB", [(60.5, 99.4, -.9), (48.5, 99.4, -.9), (48.5, 100.6, -.9), (48.5, 100.6, -.7)], 100, True)
for k, x in ((1, 48.5), (2, 60.5)): _v(f"PH{k}", "phao", 100, "TMB", (x, 100.6, -.75), "BE-CAP"); _v(f"V-B{k}", "ngam", 100, "TMB", (x, 99.8, -.9), "BE-CAP", "Van chặn ống cấp bù")
_v("V-B0", "ngam", 100, "TMB", (113, 2, -.9), "BE-CAP", "Van chặn, đồng hồ tại điểm đấu nối")
HUT_XE = []
for k, x in ((1, 44.0), (2, 56.0)): _o("HUT-XE", f"HÚT XE {k}", "TMB", [(x, 100.9, -4.2), (x, 100.9, -.6), (x, 95.8, -.6), (x, 95.8, .5)], 200, True); HUT_XE.append(dict(ma=f"HX{k}", ht="TMB", x=x, y=95.8, z=.5, cua="DN150, đầu nối hút xe chữa cháy"))

# ---------------------------------------------------------------- KHU TÍNH TOÁN BẤT LỢI
L_TINH = 15.0
def _trong_gia(day, n=1): return [d["ma"] for d in DAU if d.get("day") == day and d["y"] <= Y0 + L_TINH + 1e-6]
def _o_dau(he, x1, y1, x2, y2): return [d["ma"] for d in DAU if d["he"] == he and x1 < d["x"] < x2 and y1 < d["y"] < y2]
def _cn(x1, y1, x2, y2): return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
KHU = {
    "NX": dict(ht="NX", da_giac=_cn(78, 0, 90, 13.7), S=164.4, dau=_o_dau("NX-MAI", 78, 0, 90, 13.7), ghi="Khu bất lợi nhà xưởng, góc Đông - Nam"),
    "NK-GIA": dict(ht="NK", da_giac=_cn(KE["day_x"][7][0], Y0, KE["day_x"][7][1], Y0 + L_TINH), S=round(L_TINH * 2.4, 2), dau=_trong_gia("K8"), ghi="Trong giá, kệ đôi K8, đoạn 15 m đầu Nam, hai tầng"),
    "NK-GIA-K5": dict(ht="NK", da_giac=_cn(KE["day_x"][4][0], Y0, KE["day_x"][4][1], Y0 + L_TINH), S=round(L_TINH * 2.8, 2), dau=_trong_gia("K5"), ghi="Trong giá, kệ đôi K5 rộng nhất (2,8 m), đoạn 15 m đầu Nam, hai tầng"),
    "NK-GIA-K9": dict(ht="NK", da_giac=_cn(KE["day_x"][8][0], Y0, KE["day_x"][8][1], Y0 + L_TINH), S=round(L_TINH * 1.1, 2), dau=_trong_gia("K9"), ghi="Trong giá, kệ đơn K9, đoạn 15 m đầu Nam, hai tầng"),
    "NK-MAI": dict(ht="NK", da_giac=_cn(39, 15, 45, 33), S=108.0, dau=_o_dau("NK-MAI", 39, 15, 45, 33), ghi="Dưới mái, trùm đoạn tính toán của kệ K8"),
}
TU_TINH = {"NK": ["NK-T04", "NK-T08"], "NX": ["NX-T04", "NX-T11"]}          # hai họng hoạt động đồng thời, gần khu cháy tính toán, xa cụm van
TRU_TINH = ["T3", "T4", "T5"]                                                 # ba trụ xa trạm bơm nhất

# ---------------------------------------------------------------- HÀM
def dau(he=None): return [d for d in DAU if he is None or d["he"] == he]
def doan(he=None): return [d for d in DOAN if he is None or d["he"] == he]
def van(loai=None): return [v for v in VAN if loai is None or v["loai"] == loai]
def dai(d): return math.dist(d["a"], d["b"])
def gop(ds):
    """Gộp các đoạn liên tiếp, thẳng hàng, cùng hệ, tên, DN (dùng khi vẽ và ghi DN)."""
    ra = []
    for d in ds:
        c = ra[-1] if ra else None
        if c and c["he"] == d["he"] and c["ten"] == d["ten"] and c["DN"] == d["DN"] and c["b"] == d["a"] and abs(math.dist(c["a"], d["b"]) - dai(c) - dai(d)) < 1e-3: c["b"] = d["b"]
        else: ra.append(dict(d))
    return ra
def _nut(ht, p): x, y, z = tmb(ht, p); return (round(x, 2), round(y, 2), round(z, 2))
def mang(dong=()):
    """Đồ thị mạng ống trong toạ độ TMB. Trả về (canh, treo): canh = [{u, v, DN, L, he, ten, van:[...]}], treo[mã đầu phun] = nút. dong = mã các van đang đóng."""
    S = [(d, _nut(d["ht"], d["a"]), _nut(d["ht"], d["b"])) for d in DOAN]; treo = {d["ma"]: _nut(d["ht"], d["treo"]) for d in DAU}
    nut = {p for _, a, b in S for p in (a, b)} | set(treo.values()); theo = defaultdict(list)
    for p in nut: theo[("xy", p[0], p[1])].append(p); theo[("xz", p[0], p[2])].append(p); theo[("yz", p[1], p[2])].append(p)
    vn = [(v, tmb(v["ht"], v["d"])) for v in VAN]; canh = []
    for d, a, b in S:
        if a == b: continue
        L = math.dist(a, b); cung = [i for i in range(3) if a[i] == b[i]]; k = {(0, 1): "xy", (0, 2): "xz", (1, 2): "yz"}.get(tuple(cung)); ung = theo[(k, a[cung[0]], a[cung[1]])] if k else nut if len(cung) < 1 else [p for p in nut if p[cung[0]] == a[cung[0]]]
        g = sorted({p for p in ung if abs(math.dist(a, p) + math.dist(p, b) - L) < 2e-3 * (1 if not k else .01)} | {a, b}, key=lambda p: math.dist(a, p))
        for p, q in zip(g, g[1:]):
            l = math.dist(p, q); vs = [v for v, t in vn if v["he"] == d["he"] and abs(math.dist(p, t) + math.dist(t, q) - l) < 1e-3 and math.dist(q, t) > 1e-6]
            if any(v["ma"] in dong for v in vs): continue
            canh.append(dict(u=p, v=q, DN=d["DN"], L=l, he=d["he"], ten=d["ten"], van=vs))
    for b in BOM: canh.append(dict(u=_nut("TB", b["hut"]), v=_nut("TB", b["day"]), DN=0, L=0, he=b["he"], ten="BƠM " + b["ma"], van=[], bom=b["ma"]))
    return canh, treo
def kiem():
    """Kiểm liên thông và va chạm. Trả về danh sách lỗi (rỗng nếu không có)."""
    loi = []; canh, treo = mang([v["ma"] for v in VAN if v["thuong"] == "đóng"]); ke = defaultdict(list)
    for c in canh: ke[c["u"]].append(c["v"]); ke[c["v"]].append(c["u"])
    def toi(goc):
        q, t = deque([goc]), {goc}
        while q:
            for m in ke[q.popleft()]:
                if m not in t: t.add(m); q.append(m)
        return t
    def toi_khong_bom(ma):   # từ miệng đẩy của bơm, không qua bơm khác
        b = next(x for x in BOM if x["ma"] == ma); g = _nut("TB", b["day"]); q, t = deque([g]), {g}; hut = {(_nut("TB", x["hut"]), _nut("TB", x["day"])) for x in BOM}
        while q:
            n = q.popleft()
            for m in ke[n]:
                if m not in t and (n, m) not in hut and (m, n) not in hut: t.add(m); q.append(m)
        return t
    for ma in ("A1", "A2", "A3"):
        t = toi_khong_bom(ma)
        for d in DAU:
            if treo[d["ma"]] not in t: loi.append(f"đầu phun {d['ma']} không nối về bơm {ma}")
        for u in TU:
            if _nut(u["ht"], (u["x"], u["y"], u["z"])) not in t: loi.append(f"tủ {u['ma']} không nối về bơm {ma}")
        for u in H2C + TIEP_NUOC:
            if _nut(u["ht"], (u["x"], u["y"], u["z"])) not in t: loi.append(f"{u['ma']} không nối về bơm {ma}")
    for ma in ("B1", "B2"):
        t = toi_khong_bom(ma)
        for u in TRU:
            if _nut("TMB", (u["x"], u["y"], -.15)) not in t: loi.append(f"trụ {u['ma']} không nối về bơm {ma}")
        if any(treo[d["ma"]] in t for d in DAU): loi.append("mạng ngoài nhà thông với mạng trong nhà ở phía đẩy")
    for v in VAN:                                      # van phải nằm trên ống cùng hệ (trừ van xả chính lắp cạnh van báo động)
        if v["ten"] == "Van xả chính": continue
        t = tmb(v["ht"], v["d"])
        if not any(d["he"] == v["he"] and abs(math.dist(tmb(d["ht"], d["a"]), t) + math.dist(t, tmb(d["ht"], d["b"])) - dai(d)) < 2e-3 for d in DOAN): loi.append(f"van {v['ma']} không nằm trên ống {v['he']}")
    # đoạn đứng, đoạn ngang thấp: cửa, cột, lối đi
    C = {"NX": [(x if 0 < x < 90 else (.15 if x == 0 else 89.85), {0: .55, 24: 24, 48: 47.45}[y], .125, .2 if y == 24 else .35) for x in range(0, 91, 9) for y in (0, 24, 48)],
         "NK": [({0: .6, 24: 24, 48: 47.4}[x], min(max(y, .15), 71.85), .25 if x == 24 else .4, .125) for y in range(0, 73, 9) for x in (0, 24, 48)]}
    for d in DOAN:
        if d["ht"] not in C: continue
        (x1, y1, z1), (x2, y2, z2) = sorted((d["a"], d["b"])); z1, z2 = min(d["a"][2], d["b"][2]), max(d["a"][2], d["b"][2]); r = d["DN"] / 2000 + .005; y1, y2 = min(y1, y2), max(y1, y2)
        zd = 9.5 if d["ht"] == "NX" else 10.8                                   # đáy xà tại rãnh thu; cột cao tới đó
        for cx, cy, hx, hy in C[d["ht"]]:
            if x1 - r < cx + hx and x2 + r > cx - hx and y1 - r < cy + hy and y2 + r > cy - hy and z1 < zd: loi.append(f"ống {d['ten']} {d['a']}-{d['b']} chạm cột ({cx}; {cy})")
        W, H = (90, 48) if d["ht"] == "NX" else (48, 72)
        for lo in ("TN", "CC"):
            for m, c, w, h in _D["cua"][d["ht"]][lo]:
                dx, dy = ((c - w / 2, c + w / 2), (-.1, .9) if m == "S" else (H - .9, H + .1)) if m in "SN" else ((-.1, .9) if m == "W" else (W - .9, W + .1), (c - w / 2, c + w / 2))
                if x1 - r < dx[1] and x2 + r > dx[0] and y1 - r < dy[1] and y2 + r > dy[0] and z1 - r < h: loi.append(f"ống {d['ten']} qua cửa {m}{c}")
        if abs(z1 - z2) < .3 and z1 - r < 2.5 and dai(d) > .7 and d["he"] not in ("NX-CUM", "NK-CUM", "XA"): loi.append(f"ống {d['ten']} ngang thấp z = {z1}")
    return loi
def dem():
    n = defaultdict(int); L = defaultdict(float)
    for d in DOAN: L[(d["he"], d["DN"])] += dai(d)
    for v in VAN: n[(v["loai"], v["DN"])] += 1
    return dict(dau={h: len(dau(h)) for h in ("NX-MAI", "NX-PHONG", "NK-GIA-D", "NK-GIA-T", "NK-MAI")}, dau_tong=len(DAU), dau_cum={"VX": len(dau("NX-MAI")) + len(dau("NX-PHONG")), **{c: sum(d.get("cum") == c for d in DAU) for c in ("VA", "VB", "VC")}},
                tu={h: sum(t["ht"] == h for t in TU) for h in ("NX", "NK")}, tru=len(TRU), h2c=len(H2C), tiep_nuoc=len(TIEP_NUOC), xa_khi=len(XA_KHI), xa_cuoi=len(XA_CUOI), bich=len(BICH), bom=len(BOM),
                van={f"{LOAI_VAN[k]} DN{d}": c for (k, d), c in sorted(n.items())}, ong={f"{h} DN{d}": round(l, 1) for (h, d), l in sorted(L.items())}, ong_DN={f"DN{d}": round(sum(l for (h, k), l in L.items() if k == d), 1) for d in sorted({k for _, k in L})})
if __name__ == "__main__":
    e = kiem(); print("Lỗi:", len(e)); [print(" ", x) for x in e[:40]]; print(json.dumps(dem(), ensure_ascii=False, indent=1)); print({k: (len(v["dau"]), v["S"]) for k, v in KHU.items()})
