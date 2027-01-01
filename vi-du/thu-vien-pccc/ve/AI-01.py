# AI-01: báo cháy tự động địa chỉ. Vẽ mặt bằng tầng 1 và sơ đồ nguyên lý; khối lượng, điện tính cho ba tầng.
import math
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

TC, QC = "TCVN 7568-14:2025", "QCVN 10:2025/BCA"
D, W, TX, Z, KT, TB = "F-DETC", "F-WIRE", "F-TEXT", "F-ZONE", "F-DIMS", "F-TABL"
TANG = list(k.tang)
X, Y = dict(k.truc_x), dict(k.truc_y)
MO = ("101", "102", "103", "104", "105")            # không gian mở, không tường ngăn
RK, GK, TK, TKMIN = 7.2, 10.2, 5.1, .5              # khói: 5.9.1.1.2, 5.9.1.1.4.1
RN, GN, TN, TNMIN = 3.6, 7.2, 3.6, .3               # nhiệt: 5.9.2.1.2, 5.9.2.1.4.1
NUT_MAX, VUNG_MAX, R_MAX = 45, 2000, 100            # 5.10.3, 5.7.2.1, 5.14.5
BDAM = 300                                          # bề rộng dầm trục, theo mặt cắt MC-1 của bản kiến trúc (300x700)

# ================= thiết bị một tầng (mặt bằng ba tầng giống nhau)
giua = lambda ds: [(a + b) / 2 for a, b in zip(ds, ds[1:])]
GX, GY = giua(list(X.values())), giua([Y["A"], Y["B"], Y["C"]])
yb = 20400                                          # hàng phía Bắc, dời khỏi nhãn phòng
khoi = {"mo": [(x, y) for y in GY for x in GX] + [(14000, yb), (GX[2], yb), (GX[3], yb)],
        "106": [(31000, yb), (35000, yb)], "107": [(39000, 18250), (41270, 18250)],
        "111": [(2000, 17400)], "108": [(44000, 17350)]}
nhiet = {}
for m, x in (("109", 5200), ("110", 10800)):
    a, b_ = p.phong("T1", m).bounds[1::2]
    nhiet[m] = [(x, a + (b_ - a) * t) for t in (.25, .75)]
NUT = {"A": (24000, 500), "T": (360, 14900), "D": (42140, 17350)}   # cạnh D1, cạnh D2 thang 1, cạnh D2 thang 2
CHUONG = {"A": (24000, 1050), "106": (35300, 16400), "107": (42140, 16850), "108": (43050, 16360),
          "110": (9000, 16400), "109": (7000, 16400), "111": (3400, 16400), "T": (360, 14350)}
DEN = {"A": (24000, 1600), "107": (42140, 16360), "108": (43600, 16360), "111": (2800, 16400), "T": (360, 13800)}
MODUN = {"bom": (43500, 26400), "be": (44300, 26400), "tg": (38400, 16700), "tm": (39000, 16700)}
TU, TRUC = (20250, 5500), (X["3"], 15400)           # tủ trên quầy thủ thư Tây; trục đứng ốp cột 3-C
k_T1, n_T1 = sum(khoi.values(), []), sum(nhiet.values(), [])
THEM = {"vòm kính": 1, "giếng thang máy": 2}        # đầu khói chỉ có ở tầng 3
so = {t: {"khoi": len(k_T1) + (sum(THEM.values()) if t == TANG[-1] else 0), "nhiet": len(n_T1),
          "nut": 3 if t == "T1" else 2, "modun": {"T1": len(MODUN), "T2": 1}.get(t, 3),
          "chuong": len(CHUONG), "den": len(DEN)} for t in TANG}
tong = {c: sum(s[c] for s in so.values()) for c in so["T1"]}
dia_chi = {t: sum(s[c] for c in ("khoi", "nhiet", "nut", "modun")) for t, s in so.items()}

# ================= kiểm mọi vùng, mọi tầng
xk, xn, gk, gn, tkx, tkn, tnx, tnn, o_hut, xau, xau_n = 0, 0, 0, 0, 0, 9, 0, 9, [], None, None


def o_dam(v):
    """Chia vùng theo dầm trục thành từng ô trần."""
    dam = [box(x - BDAM / 2, -1e4, x + BDAM / 2, 9e4) for x in X.values()] + [box(-1e4, y - BDAM / 2, 9e4, y + BDAM / 2) for y in Y.values()]
    g = v.difference(unary_union(dam))
    return [q for q in getattr(g, "geoms", [g]) if q.area > 1e6]


for t in TANG:
    trong = unary_union(k.o_trong(t)) if k.o_trong(t) else Point(0, 0).buffer(0)
    st = unary_union([Polygon(c["bien"]) for c in k.tang[t]["co_dinh"] if c["loai"] == "thang-bo"])
    for m, ds in khoi.items():
        v = p.khu(t, *MO) if m == "mo" else p.phong(t, m)
        # buồng thang: xét phần chiếu nghỉ có trần; phần bản thang thông lên tầng trên
        v = v.difference(trong).difference(st)
        f = p.phu(v, ds, RK)
        q = p.khoang_cach(v, ds)
        if f["xa_nhat_m"] > xk:
            xk, xau = f["xa_nhat_m"], (f["diem_xa"], ds)
        gk, tkn = max(gk, q["giua_max_m"]), min(tkn, q["tuong_min_m"])
        for o in o_dam(v):
            co = [d for d in ds if o.contains(Point(d))]
            if not co:
                o_hut.append((t, m, round(o.area / 1e6, 1)))
            x0, y0, x1, y1 = o.bounds
            for d in co if len(co) == 1 else []:
                tkx = max(tkx, *(s / 1000 for s in (d[0] - x0, x1 - d[0], d[1] - y0, y1 - d[1])))
    for m, ds in nhiet.items():
        v = p.phong(t, m)
        f, q = p.phu(v, ds, RN), p.khoang_cach(v, ds)
        if f["xa_nhat_m"] > xn:
            xn, xau_n = f["xa_nhat_m"], (f["diem_xa"], ds)
        gn, tnn = max(gn, q["giua_max_m"]), min(tnn, q["tuong_min_m"])
        x0, y0, x1, y1 = v.bounds
        tnx = max(tnx, max(max(d[0] - x0, x1 - d[0]) for d in ds) / 1000, (min(d[1] for d in ds) - y0) / 1000, (y1 - max(d[1] for d in ds)) / 1000)
print("khói", xk, gk, tkx, tkn, "ô dầm trống", o_hut, "| nhiệt", xn, gn, round(tnx, 2), tnn)

# thang trên cùng: đầu đặt giữa buồng, dưới sàn mái
for m in ("108", "111"):
    v = p.phong(TANG[-1], m)
    c = v.centroid.coords[0]
    f = p.phu(v, [c], RK)["xa_nhat_m"]
    print("thang", m, "tầng trên cùng", f)
    xk = max(xk, f)
# vòm: đầu cách đỉnh 1,0 m theo phương ngang, xa nhất tới mép vòm đối diện
V = k.mai["vom"]
lech, cam = 1.0, .3                                 # m: cách đỉnh, cách kính
xvom, cao_vom = V["r"] / 1000 + lech, (k.cao_mai() + V["cao"]) / 1000
print("vòm", xvom, cao_vom)

# nút ấn: đường đi bộ thật
n_xa, n_cach = 0, 0
for t in TANG:
    ds = list(NUT.values()) if t == "T1" else [NUT["T"], NUT["D"]]
    r = p.duong_di(t, ds)
    xa = max((r.xa_nhat(q["long"]), q["ma"]) for q in k.phong(t))
    cach = max(min(p.duong_di(t, [a]).dai(c) for c in ds if c is not a) for a in ds)
    print("nút", t, xa, cach)
    if t == "T1":
        nut_xa, nut_diem, nut_duong = xa[0][0], xa[0][1], r.duong(xa[0][1])
    n_xa, n_cach = max(n_xa, xa[0][0]), max(n_cach, cach)

# âm thanh: nguồn 100 dBA ở 1 m (giả định), chỉ tính chuông nằm trong cùng phòng
LA0, NEN = 100, 50
am = {}
for m in ("mo", "106", "107", "108", "109", "110", "111"):
    v = p.khu("T1", *MO) if m == "mo" else p.phong("T1", m)
    xa = p.phu(v.buffer(150), list(CHUONG.values()), 99)["xa_nhat_m"]
    am[m] = round(LA0 - 20 * math.log10(max(xa, 1)), 1)
la_min = min(am.values())
print("âm", am)

# vùng phát hiện mỗi tầng: 1 không gian mở, 2 khối Tây, 3 khối Đông
VUNG = {"1": MO, "2": ("109", "110", "111"), "3": ("106", "107", "108")}
dt = {n: round(p.khu("T1", *ms).area / 1e6) for n, ms in VUNG.items()}
dai_vung = (k.bien()[2] - k.bien()[0]) / 1000

# ================= tuyến dây tầng 1, tim tuyến đi dưới trần
M3 = khoi["mo"]
A_, B_, C_ = M3[:6], M3[6:12], M3[12:]
n9, n10, k6, k7 = nhiet["109"], nhiet["110"], khoi["106"], khoi["107"]
L1 = [(TU[0], TU[1] + 200), (B_[2][0], TU[1] + 200), B_[2], B_[1], A_[1], A_[0], B_[0], (1200, B_[0][1]), (1200, NUT["T"][1]), NUT["T"], (360, 15500),
      (2000, 15500), khoi["111"][0], (n9[0][0], 17400), n9[0], n9[1], n10[1], n10[0], (C_[0][0], n10[0][1]), C_[0], C_[1], C_[2],
      k6[0], k6[1], (37000, yb), (37000, MODUN["bom"][1]), MODUN["bom"], MODUN["be"], (45000, 26400), (45000, 25600), (37400, 25600),
      (37400, 16700), MODUN["tg"], MODUN["tm"], k7[0], k7[1], (k7[1][0], NUT["D"][1]), NUT["D"], khoi["108"][0], B_[5], A_[5], A_[4],
      B_[4], B_[3], A_[3], (25000, 4000), (25000, 500), NUT["A"], (23000, 500), (23000, 4000), A_[2], (A_[2][0], TU[1] - 200), (TU[0], TU[1] - 200)]
CH1 = [TU, (17200, TU[1]), (17200, 15000), (9000, 15000), CHUONG["110"], CHUONG["109"], CHUONG["111"], DEN["111"],
       (2800, 14350), CHUONG["T"], DEN["T"]]
CH2 = [TU, (24000, TU[1]), DEN["A"], CHUONG["A"]]
CH2b = [CHUONG["A"], (24600, 1050), (24600, 7600), (32400, 7600), (32400, 15400), (35300, 15400), CHUONG["106"], (36200, 16400),
        (36200, 15400), (41500, 15400), (41500, 16850), CHUONG["107"], DEN["107"], CHUONG["108"], DEN["108"]]
LEN = [TU, (20250, 6500), (16700, 6500), (16700, TRUC[1]), TRUC]
dai = lambda *ds: sum(LineString(d).length for d in ds) / 1000
for ten, ds in (("L1", L1), ("CH1", CH1), ("CH2", CH2 + CH2b), ("LEN", LEN)):   # tuyến phải vuông góc, không cắt thang máy, ô thông tầng
    xien = [(a, c) for a, c in zip(ds, ds[1:]) if abs(a[0] - c[0]) > 1 and abs(a[1] - c[1]) > 1]
    cat = [c["ma"] for c in k.tang["T1"]["co_dinh"] if c["loai"] == "thang-may" and LineString(ds).intersects(Polygon(c["bien"]))]
    cat += ["ô thông tầng"] if any(LineString(ds).intersects(v) for v in k.o_trong("T2")) else []
    print(ten, round(dai(ds), 1), "xiên", xien, "cắt", cat)
thieu = [d for d in k_T1 + n_T1 + list(NUT.values()) + list(MODUN.values()) if LineString(L1).distance(Point(d)) > 1]
thieu += [d for d in [*CHUONG.values(), *DEN.values()] if min(LineString(c).distance(Point(d)) for c in (CH1, CH2 + CH2b)) > 1]
print("thiết bị chưa nối", thieu)

# ================= điện: dòng thiết bị là giả định
S, U, UMIN = 1.5, 24, 16                            # mm², V, V làm việc nhỏ nhất của chuông (giả định)
ZT3 = k.tang["T3"]["cot_san"] / 1000
GIA = {"tủ 2 mạch": (1, .25, .5), "truyền tin": (1, .02, .2), "đầu báo, nút": (tong["khoi"] + tong["nhiet"] + tong["nut"], .00035, .00035),
       "đèn LED đầu báo khi cháy": (10, 0, .005), "mô-đun": (tong["modun"], .0005, .01),
       "chuông": (tong["chuong"], 0, .04), "đèn": (tong["den"], 0, .08)}
IQ, IA = (sum(v[0] * v[i] for v in GIA.values()) for i in (1, 2))
C20 = p.ac_quy(IQ, IA)
ACQUY = next(c for c in (7, 12, 17, 26, 40) if c >= 1.1 * C20)
IC = (1.25 * IQ * 5 + IA * .5) / 24                 # công thức C.2
PKW = math.ceil((IA + IC) * 27.6 / .8 / 50) * .05   # bộ nguồn chịu toàn tải và nạp, hiệu suất 0,8
L_ch = dai(LEN) + ZT3 + 3 + (abs(TRUC[0] - 24000) + TRUC[1] - 1600) / 1000 + dai(CH2b)
I_ch = 4 * .04 + 3 * .08
dU, pU = p.sut_ap(I_ch, L_ch, S)
L_L1 = dai(L1)
L_L2 = 2 * (dai(LEN) + ZT3) + 2 * L_L1
R_L2 = 2 * L_L2 * .0225 / S
print(f"IQ {IQ:.3f} IA {IA:.2f} C20 {C20:.1f} -> {ACQUY} Ah, IC {IC:.2f}, P {PKW:.2f} kW; chuông T3 L {L_ch:.0f} I {I_ch:.2f} dU {dU} {pU}%; "
      f"L1 {L_L1:.0f} L2 {L_L2:.0f} R {R_L2:.1f}", tong, dia_chi)
CHUA = 100                                          # địa chỉ mỗi mạch dùng để chia (giả định, tủ thật thường từ 125)
mach = {"L1": dia_chi["T1"], "L2": dia_chi["T2"] + dia_chi["T3"]}

s_ = lambda v, n=2: f"{v:.{n}f}".replace(".", ",")

# ================= MẶT BẰNG
h = b.hinh("BC-T1")
ve_khoi = lambda ten, ds, **o: [h.khoi(D, ten, d, **o) for d in ds]
h.khoi(D, "bc-tu", TU, 90, .7)
ve_khoi("bc-khoi", k_T1)
ve_khoi("bc-nhiet", n_T1)
ve_khoi("bc-nut", NUT.values())
ve_khoi("bc-chuong", CHUONG.values())
ve_khoi("bc-den", DEN.values())
ve_khoi("bc-modun", MODUN.values())
h.hcn(D, TRUC[0] - 200, TRUC[1] - 200, TRUC[0] + 200, TRUC[1] + 200)
h.tron(D, TRUC, 90)
# dây dừng ở mép ký hiệu
che = [Point(d).buffer(240, cap_style="square") for d in k_T1 + n_T1 + [*NUT.values()]] + \
      [Point(d).buffer(250) for d in [*CHUONG.values(), *DEN.values()]] + [box(x - 250, y - 150, x + 250, y + 150) for x, y in MODUN.values()] + \
      [box(TU[0] - 175, TU[1] - 350, TU[0] + 175, TU[1] + 350), Point(TRUC).buffer(200, cap_style="square")]
for ds in (L1, LEN, CH1, CH2, CH2b):
    h.net(W, ds, che=che)

# vùng phát hiện
for n, ms in VUNG.items():
    h.da_giac(Z, p.khu("T1", *ms).buffer(-90, join_style="mitre"))
NV = {"1": (22200, 7200), "2": (9700, 22900), "3": (35000, 23300)}
for n, q in NV.items():
    h.chu(TX, q, f"VÙNG 1.{n}: {dt[n]} m²", 2.2)
# chỗ bất lợi nhất
for (diem, ds), r, xa in ((xau, RK, p.phu(p.khu("T1", *MO), khoi["mo"], RK)["xa_nhat_m"]), (xau_n, RN, xn)):
    d = min(ds, key=lambda q: math.dist(q, diem))
    h.tron(Z, d, r * 1000)
    h.net(Z, d, diem)
    h.tron(TX, diem, 100)
    m = ((d[0] + diem[0]) / 2, (d[1] + diem[1]) / 2)
    h.chu(TX, (m[0] + 150, m[1] + 250), f"{s_(math.dist(d, diem) / 1000)} m", 2, "trai")
h.net(Z, nut_duong)
h.tron(TX, nut_diem, 100)
h.chu(TX, (nut_diem[0] - 200, nut_diem[1] - 350), f"Xa nút ấn nhất: đi bộ {s_(nut_xa, 1)} m", 2, "phai")

# nhãn
for q, t, c in [((20700, 6150), "TỦ TRUNG TÂM BÁO CHÁY", "trai"), ((15700, 14650), "TRỤC ĐỨNG: L2 đi, về; 4 mạch chuông lên T2, T3", "phai"),
                ((24450, 760), "N1", "trai"), ((1300, 15250), "N2", "trai"), ((41650, 17650), "N3", "giua"),
                ((45400, 26700), "Mô-đun trong nhà bơm: giám sát bơm, mức nước bể", "trai"),
                ((45400, 26250), "Vị trí nhà bơm theo AI-04; đoạn ngoài nhà luồn ống chôn", "trai"),
                ((38150, 17150), "TG", "trai"), ((39350, 16700), "TM", "trai"), ((13100, 12300), "L1", "giua"), ((40000, 4300), "L1", "giua"),
                ((13000, 15250), "CH1.1", "giua"), ((29800, 7850), "CH1.2", "giua"), ((39000, 15100), "CH1.2", "giua")]:
    h.chu(TX, q, t, 2, c)
h.kt_ngang([110, *GX, X["7"] - 110], -1300, 110, KT)
h.kt_dung([110, *GY, 16000, yb, 23890], -1300, 110, KT)

# chú thích
y0 = -7500
h.chu(TX, (-8500, y0 + 500), "KÝ HIỆU (số lượng tầng 1 / toàn nhà)", 2.8, "trai")
CT = [("bc-tu", "Tủ trung tâm báo cháy địa chỉ, 2 mạch vòng", 1, 1), ("bc-khoi", "Đầu báo khói quang địa chỉ", so["T1"]["khoi"], tong["khoi"]),
      ("bc-nhiet", "Đầu báo nhiệt địa chỉ", so["T1"]["nhiet"], tong["nhiet"]), ("bc-nut", "Nút ấn địa chỉ, cao 1,4 m", so["T1"]["nut"], tong["nut"]),
      ("bc-chuong", "Chuông (còi) 100 dBA ở 1 m, cao 2,3 m", so["T1"]["chuong"], tong["chuong"]),
      ("bc-den", "Đèn chớp báo cháy, cao 2,3 m", so["T1"]["den"], tong["den"]), ("bc-modun", "Mô-đun giám sát, điều khiển", so["T1"]["modun"], tong["modun"])]
for i, (ten, t, n1, n) in enumerate(CT):
    yy = y0 - 250 - i * 620
    # khối riêng cho chú thích, để máy đếm đúng số thiết bị trên mặt bằng
    b.tao_khoi("ct-" + ten, h._khoi(ten)[1])
    h.khoi(TB, "ct-" + ten, (-8000, yy), 0, .7 if ten == "bc-tu" else 1)
    h.chu(TX, (-7300, yy), f"{t}: {n1} / {n}", 2.2, "trai")
yy = y0 - 250 - len(CT) * 620
for i, (lop, t) in enumerate([(W, f"Dây báo cháy, lõi đồng 2×{s_(S, 1)} mm² chống nhiễu, chịu lửa, luồn ống"), (Z, "Ranh vùng; bán kính; đường đi tới nút ấn")]):
    h.net(lop, (-8300, yy - i * 520), (-7500, yy - i * 520))
    h.chu(TX, (-7300, yy - i * 520), t, 2.2, "trai")
h.chu(TX, (-8300, yy - 1040), "L1: mạch vòng. CH1.1, CH1.2: mạch chuông, đèn. TG: thông gió. TM: thang máy.", 2.2, "trai")

ds_phong = [["Phòng", "Đầu báo", "Lý do"],
            ["101 đến 105", f"{len(M3)} khói", "Không gian mở; mỗi ô dầm 8×8 m một đầu"],
            ["106 Thảo luận", f"{len(k6)} khói", "Dầm trục 5 chia hai ô trần"],
            ["107 Sảnh thang máy", f"{len(k7)} khói", "Dầm trục 6 chia hai ô trần"],
            ["108, 111 Thang", "1 khói mỗi buồng", "QCVN 10 miễn, TCVN 5.8.2.1.1b cần: đặt"],
            ["109, 110 WC", "2 nhiệt mỗi phòng", "QCVN 10 miễn, TCVN chỉ miễn < 3,5 m²: đặt"],
            ["Vòm, giếng TM (T3)", f"{THEM['vòm kính']} + {THEM['giếng thang máy']} khói", "Đỉnh không gian thông tầng; đỉnh giếng"]]
h.bang(TB, (7300, y0 + 900), [36, 34, 80], ds_phong, 7, 2.2, TX)
DONG = lambda a, c, d, e, f: [a, c, d, "Đạt" if e else "KHÔNG", f]
bk = [["Mục", "Cần", "Thiết kế", "Kết luận", "TCVN 7568-14"],
      DONG("Khói: điểm xa nhất", "≤ 7,2 m", f"{s_(xk)} m", xk <= RK, "5.9.1.1.2"),
      DONG("Khói: giữa các đầu", "≤ 10,2 m", f"{s_(gk)} m", gk <= GK, "5.9.1.1.2"),
      DONG("Khói: tới tường, dầm", "0,5 đến 5,1 m", f"{s_(tkn)} đến {s_(tkx)} m", tkn >= TKMIN and tkx <= TK, "5.9.1.1.4.1"),
      DONG("Nhiệt: điểm xa nhất", "≤ 3,6 m", f"{s_(xn)} m", xn <= RN, "5.9.2.1.2"),
      DONG("Nhiệt: tới tường", "0,3 đến 3,6 m", f"{s_(tnn)} đến {s_(tnx)} m", tnn >= TNMIN and tnx <= TN, "5.9.2.1.4.1"),
      DONG("Nút ấn cách nhau", "≤ 45 m", f"{s_(n_cach, 1)} m (T2, T3)", n_cach <= NUT_MAX, "5.10.3"),
      DONG("Âm nhỏ nhất", "≥ 65 dBA", f"{s_(la_min, 1)} dBA", la_min >= max(65, NEN + 10), "5.11.2.1"),
      DONG("Vùng lớn nhất", "≤ 2000 m²", f"{max(dt.values())} m²", max(dt.values()) <= VUNG_MAX, "5.7.2.1")]
h.bang(TB, (24200, y0 + 900), [42, 30, 40, 22, 30], bk, 7, 2.2, TX)
h.chu(TX, (42500, y0 + 500), "GHI CHÚ", 2.8, "trai")
for i, t in enumerate(["1. Trần bê tông lộ, dầm trục 300×700 theo mặt cắt MC-1; có trần treo", "    hoặc dầm phụ thì phải chia lại đầu báo.",
                       "2. Đầu báo cách mép miệng gió cấp ≥ 0,4 m (khói), ≥ 0,6 m (nhiệt).",
                       "3. Trước nút ấn để trống nửa vòng tròn bán kính 0,6 m.", "4. Trước tủ để trống 1,5 m; tủ cao 0,75 đến 1,85 m.",
                       "5. Lỗ xuyên sàn, tường chèn bịt chống cháy.", "6. Nhiệt: bán kính 3,6 m; khói: bán kính 7,2 m (hai vòng tròn).",
                       "7. Mỗi vùng có bộ cách ly ngắn mạch ở hai đầu."]):
    h.chu(TX, (42500, y0 - 150 - i * 520), t, 2.2, "trai")
h.ten_hinh((24000, -14900), lop=TX)

# ================= SƠ ĐỒ NGUYÊN LÝ
g = b.hinh("BC-SD")
b.tao_khoi("cach-ly", [("n", [(-150, -150), (150, -150), (150, 150), (-150, 150)], True), ("n", [(0, -90), (0, 90)], False)])
CAO = {"T1": 4000, "T2": 11000, "T3": 18000}        # mức sàn trên sơ đồ
xt, x_cuoi = 11500, 43500
for t in TANG:
    y = CAO[t]
    g.net(KT, (1500, y), (x_cuoi + 800, y))
    g.cao_do((2200, y), k.tang[t]["cot_san"], KT)
    g.chu(TX, (4200, y + 250), k.tang[t]["ten"].upper(), 2.5, "trai")
g.net(KT, (1500, 25000), (x_cuoi + 800, 25000))
g.cao_do((2200, 25000), k.cao_mai(), KT)
g.chu(TX, (4200, 25250), "MÁI", 2.5, "trai")
ytu = CAO["T1"] + 2600
g.khoi(D, "bc-tu", (6500, ytu), 0, 2.4)
g.chu(TX, (6500, ytu + 1050), "TỦ TRUNG TÂM", 2.5)
g.hcn(D, 4700, ytu - 2100, 8300, ytu - 1300)
g.chu(TX, (6500, ytu - 1700), f"ẮC QUY 2×12 V {ACQUY} Ah", 1.9)
g.net(W, (6500, ytu - 600), (6500, ytu - 1300))
g.net(W, (2200, ytu + 250), (5300, ytu + 250))
g.chu(TX, (2200, ytu + 480), "220 V, mạch riêng", 1.9, "trai")
g.net(W, (2200, ytu - 250), (5300, ytu - 250))
g.chu(TX, (2200, ytu - 20), "Truyền tin CS PCCC", 1.9, "trai")


def cap(ten, x, y, n, ty=1.4):
    g.khoi(D, ten, (x, y), 0, ty)
    g.chu(TX, (x, y - 620), f"×{n}", 2.2)


def hang(t):
    """Một tầng: mạch địa chỉ (đi trên, về dưới) và hai mạch chuông đèn."""
    y = CAO[t]
    ya, ye = y + 5300, y + 3700
    nhom = [("1", [("bc-khoi", len(M3))] + ([("bc-nut", 1)] if t == "T1" else [])),
            ("2", [("bc-khoi", 1), ("bc-nhiet", len(n_T1)), ("bc-nut", 1)]),
            ("3", [("bc-khoi", 5), ("bc-nut", 1), ("bc-modun", so[t]["modun"])])] + ([("4", [("bc-khoi", 3)])] if t == "T3" else [])
    x, diem = xt + 2900, []
    for n, ds in nhom:
        xd = x
        g.khoi(D, "cach-ly", (x, ya))
        x += 1500
        for ten, sl in ds:
            cap(ten, x, ya, sl)
            diem.append((x, ten))
            x += 1900
        g.hcn(Z, xd - 450, ye + 350, x - 1000, ya + 1250)
        g.chu(TX, ((xd + x) / 2 - 700, ya + 950), {"4": "V3.4 vòm, giếng TM"}.get(n, f"VÙNG {t[1]}.{n}"), 2)
        x += 250
    xc = x - 300
    lo = [box(q - (210 if c == "-" else 350), ya - 210, q + (210 if c == "-" else 350), ya + 210) for q, c in diem]
    lo += [box(q - 150, ya - 150, q + 150, ya + 150) for q in [o["p"][0] - g.gx for o in b.net if o["h"] == "BC-SD" and o.get("ten", "").endswith("cach-ly")]]
    if t == "T1":
        g.net(W, [(xt, ya), (xc, ya), (xc, ye), (xt + 500, ye)], che=lo)
    else:                                           # L2 vào tầng 2 từ trái, lên tầng 3 ở đầu phải, về theo trục đứng
        xa, xs = xt + (1000 if t == "T2" else 1500), 36800
        g.net(W, [(xa, ya), (xs, ya), (xs, ya + 7000)] if t == "T2" else [(xs, ya), (xa, ya)], che=lo)
    g.chu(TX, (xt + 1650, ya + 250), "L1" if t == "T1" else "L2", 2.2, "trai")
    for i, (sc, sd, noi) in enumerate(((4, 2, "khối Tây, WC"), (4, 3, "giữa, khối Đông"))):
        yc, x1 = y + 1500, xt + 4700 + i * 11500
        cap("bc-chuong", x1, yc, sc)
        cap("bc-den", x1 + 1900, yc, sd)
        xe = x1 + 3600
        g.hcn(D, xe, yc - 110, xe + 400, yc + 110)
        g.chu(TX, (xe + 600, yc), f"CH{t[1]}.{i + 1}: {noi}", 2, "trai")
        yv = y + 2250 + i * 450
        g.net(W, [(xt + 2000, yv), (x1 - 900, yv), (x1 - 900, yc), (xe, yc)],
              che=[Point(x1, yc).buffer(350), Point(x1 + 1900, yc).buffer(350)])


for t in TANG:
    hang(t)
# trục đứng
y1, y3 = CAO["T1"], CAO["T3"]
g.net(W, [(7700, ytu + 400), (9500, ytu + 400), (9500, y1 + 5300), (xt, y1 + 5300)])
g.net(W, [(7700, ytu + 200), (9800, ytu + 200), (9800, y1 + 3700), (xt + 500, y1 + 3700)])
g.net(W, [(7700, ytu), (10100, ytu), (10100, y1 + 6300), (xt + 1000, y1 + 6300), (xt + 1000, CAO["T2"] + 5300)])
g.net(W, [(7700, ytu - 200), (10400, ytu - 200), (10400, y1 + 6000), (xt + 1500, y1 + 6000), (xt + 1500, y3 + 5300)])
g.net(W, [(7700, ytu - 400), (xt + 2000, ytu - 400)])
g.net(W, [(xt + 2000, y1 + 2250), (xt + 2000, y3 + 2700)])
for i, t in enumerate(["TRỤC ĐỨNG cạnh cột 3-C:", "L2 đi, về; CH2.1, CH2.2,", "CH3.1, CH3.2 (mỗi mạch", "một dây riêng từ tủ)"]):
    g.chu(TX, (xt + 800, CAO["T2"] + 3000 - i * 400), t, 1.9, "phai")
g.ten_hinh((22000, 1900), lop=TX)

xb, yb_ = 45800, 28800
g.chu(TX, (xb, yb_ + 500), "TÍNH ẮC QUY (dòng thiết bị là giả định)", 2.8, "trai")
bd = [["Tải", "Số lượng", "Tĩnh, mA", "Báo cháy, mA"]]
for ten, (n, a, c) in GIA.items():
    bd.append([ten.capitalize() if ten[0] != "đ" else "Đ" + ten[1:], str(n), s_(n * a * 1000, 1), s_(n * c * 1000, 1)])
bd.append(["Tổng", "", s_(IQ * 1000, 0), s_(IA * 1000, 0)])
g.bang(TB, (xb, yb_), [62, 28, 34, 40], bd, 7, 2.2, TX)
yk = yb_ - 7 * 100 * len(bd) - 500
for i, t in enumerate([f"C20 = 1,25 × [IQ × 24 h + 2 × IA × 0,5 h] = {s_(C20, 1)} Ah", f"Chọn 2 ắc quy 12 V {ACQUY} Ah mắc nối tiếp; dòng nạp ≥ {s_(IC)} A",
                       f"Công suất nguồn 220 V cho tủ: {s_(PKW)} kW"]):
    g.chu(TX, (xb, yk - i * 480), t, 2.4, "trai")
yk -= 2300
g.chu(TX, (xb, yk + 500), "MẠCH VÀ SỤT ÁP", 2.8, "trai")
bm = [["Mạch", "Địa chỉ", "Dài, m", "Kết quả"],
      ["L1: tầng 1, nhà bơm", str(mach["L1"]), f"{L_L1:.0f}", f"dùng {mach['L1']}% của {CHUA} địa chỉ"],
      ["L2: tầng 2, tầng 3", str(mach["L2"]), f"{L_L2:.0f}", f"dùng {mach['L2']}%; R = {s_(R_L2, 1)} Ω ≤ 100 Ω"],
      ["CH3.2, xa nhất", "4 chuông, 3 đèn", f"{L_ch:.0f}", f"{s_(I_ch)} A; sụt {s_(dU)} V ({s_(pU, 1)}%)"]]
g.bang(TB, (xb, yk), [44, 32, 20, 68], bm, 7, 2.2, TX)
yk -= 7 * 100 * len(bm) + 1000
g.chu(TX, (xb, yk + 400), "LIÊN ĐỘNG KHI BÁO CHÁY", 2.8, "trai")
bl = [["Tín hiệu vào", "Thiết bị điều khiển", "Qua"],
      ["Đầu báo hoặc nút ấn", "Chuông, đèn toàn nhà", "Tủ, 6 mạch CH"],
      ["Đầu báo hoặc nút ấn", "Truyền tin CS PCCC và nơi trực 24 h", "Tủ"],
      ["Đầu báo hoặc nút ấn", "Tắt thông gió, điều hòa", "3 mô-đun"],
      ["Đầu báo hoặc nút ấn", "Thang máy về tầng 1, mở cửa", "1 mô-đun"],
      ["Đầu báo", "Hút khói: chạy và giám sát", "2 mô-đun ở T3"],
      ["Bơm, mức nước bể", "Chỉ giám sát, hiện tại tủ", "2 mô-đun"]]
g.bang(TB, (xb, yk), [46, 72, 46], bl, 7, 2.2, TX)
for i, t in enumerate(["Mạch vòng L1, L2: cáp chống nhiễu. Mạch chuông, điều khiển: cáp chịu lửa ≥ 30 min.",
                       "Ký hiệu: như mặt bằng tầng 1. Ô vuông có gạch đứng: bộ cách ly ngắn mạch.", "Cuối mạch CH: điện trở cuối đường dây."]):
    g.chu(TX, (xb, yk - 7 * 100 * len(bl) - 450 - i * 450), t, 2.1, "trai")

# ================= KHAI
yc = lambda muc, cc, tr, can, tk, dat: {"muc": muc, "can_cu": cc, "trich": tr, "yeu_cau": can, "thiet_ke": tk, "dat": dat}
b.khai("bao-chay", [
    yc("Phạm vi trang bị", QC + " 1.5.12", "phải trang bị hệ thống chữa cháy tự động và/hoặc hệ thống báo cháy tự động cho toàn bộ nhà",
       "toàn nhà, trừ khu được miễn", f"11/11 phòng mỗi tầng, vòm, 2 giếng thang máy: {tong['khoi']} khói, {tong['nhiet']} nhiệt", not o_hut),
    yc("WC lớn hơn 3,5 m²", TC + " 5.8.3.7", "Các khu vực vệ sinh, phòng tắm - có diện tích sàn nhỏ hơn 3,5 m2",
       "chỉ miễn khi dưới 3,5 m²; QCVN 10 1.5.12 miễn mọi WC", "WC 29,4 m²: đặt 2 đầu nhiệt mỗi phòng (mức an toàn hơn)", len(nhiet["109"]) == len(nhiet["110"]) == 2),
    yc("Lối đi, lối ra thoát nạn", TC + " 5.8.2.1.1 b", "Các khu vực như hành lang, đường, lối đi, lối ra thoát nạn hoặc các khu vực tương tự khác phải lắp đặt đầu báo cháy khói",
       "đầu khói", "buồng thang, sảnh thang máy đặt đầu khói mỗi tầng", all(khoi[m] for m in ("107", "108", "111"))),
    yc("Khói: điểm xa nhất", TC + " 5.9.1.1.2", "khoảng cách từ điểm bất kỳ trên trần phẳng đến đầu báo cháy gần nhất không vượt quá 7,2 m", "≤ 7,2 m", f"{s_(xk)} m", xk <= RK),
    yc("Khói: giữa các đầu", TC + " 5.9.1.1.2", "khoảng cách các đầu báo cháy không được vượt quá 10,2 m", "≤ 10,2 m", f"{s_(gk)} m", gk <= GK),
    yc("Khói: tới tường, vách", TC + " 5.9.1.1.4.1", "tới tường hoặc vách ngăn không được vượt quá 5,1 m hoặc nhỏ hơn 0,5 m", "0,5 đến 5,1 m", f"{s_(tkn)} đến {s_(tkx)} m", tkn >= TKMIN and tkx <= TK),
    yc("Khói: ô trần giữa các dầm", TC + " 5.9.1.1.6 f", "diện tích của khu vực giữa các dầm nhà ≥ 9 m2, các đầu báo cháy phải được lắp đặt trong các khu vực giữa các dầm nhà",
       "trần ≥ 4 m, dầm ≥ 300: ô ≥ 9 m² phải có đầu riêng", f"trần 4,05 m, dầm 300×700; số ô không có đầu: {len(o_hut)}", not o_hut),
    yc("Khói: đỉnh vòm kính", TC + " 5.9.1.1.3", "Các đầu báo cháy phải được lắp đặt cách đỉnh mái một khoảng giữa 0,5 m và 1,5 m", "0,5 đến 1,5 m",
       f"cách đỉnh {s_(lech, 1)} m; xa nhất tới mép vòm {s_(xvom, 1)} m", .5 <= lech <= 1.5 and xvom <= RK),
    yc("Khói: chiều cao thông tầng", TC + " 5.9.1.1.1", "Đối với khu vực có chiều cao trần từ 4 m đến 15 m thì khoảng cách từ bộ phận cảm biến đến trần không quá 600 mm",
       "cao ≤ 15 m, cách trần ≤ 0,6 m", f"cao {s_(cao_vom, 1)} m, cách kính {s_(cam, 1)} m", cao_vom <= 15 and cam <= .6),
    yc("Nhiệt: điểm xa nhất, khoảng cách", TC + " 5.9.2.1.2", "đến đầu báo cháy gần nhất cũng không được vượt quá 3,6 m và khoảng cách giữa các đầu báo cháy không được vượt quá 7,2 m",
       "≤ 3,6 m; ≤ 7,2 m", f"{s_(xn)} m; {s_(gn)} m", xn <= RN and gn <= GN),
    yc("Nhiệt: tới tường", TC + " 5.9.2.1.4.1", "tới tường hoặc vách ngăn không được vượt quá 3,6 m hoặc nhỏ hơn 300 mm", "0,3 đến 3,6 m", f"{s_(tnn)} đến {s_(tnx)} m", tnn >= TNMIN and tnx <= TN),
    yc("Nút ấn: vị trí", TC + " 5.10.1", "có thể nhìn thấy rõ và tiếp cận được dễ dàng gần với khu vực lối ra của tầng", "cạnh lối ra", "cạnh D1 và cạnh cửa vào hai buồng thang", True),
    yc("Nút ấn: khoảng cách", TC + " 5.10.3", "Khoảng cách giữa các hộp nút ấn báo cháy không được vượt quá 45 m", "≤ 45 m", f"{s_(n_cach, 1)} m; đi bộ xa nhất tới nút {s_(n_xa, 1)} m", max(n_cach, n_xa) <= NUT_MAX),
    yc("Nút ấn: độ cao", TC + " 5.10.4", "phải được lắp đặt ở chiều cao (1,4 ± 0,2) m tính từ mặt đường đi lại", "1,2 đến 1,6 m", "1,4 m", True),
    yc("Mức âm", TC + " 5.11.2.1", "mức cường độ âm không nhỏ hơn 65 dBA và không lớn hơn 105 dBA", f"65 đến 105 dBA, hơn nền {NEN} dBA (giả định) ít nhất 10",
       f"nhỏ nhất {s_(la_min, 1)}, lớn nhất {LA0} dBA (nguồn 100 dBA ở 1 m, giả định)", la_min >= max(65, NEN + 10) and LA0 <= 105),
    yc("Đèn báo cháy", TC + " 5.11.3.1.1", "Được lắp đặt trên hành lang, lối ra thoát nạn", "ở lối ra, hành lang", f"{len(DEN)} đèn mỗi tầng: cửa chính, cửa vào thang, trong hai buồng thang", len(DEN) >= 5),
    yc("Vùng phát hiện", TC + " 5.7.2.1", "giới hạn diện tích sàn liền kề trong nhà và công trình không lớn hơn 2000 m2", "≤ 2000 m², trong một tầng, dài ≤ 100 m",
       f"3 vùng mỗi tầng, lớn nhất {max(dt.values())} m², dài {s_(dai_vung, 0)} m; T3 thêm vùng vòm, giếng", max(dt.values()) <= VUNG_MAX and dai_vung <= 100),
    yc("Nơi đặt tủ", TC + " 5.12.2", "Trung tâm báo cháy phải đặt ở những nơi thường xuyên có người trực suốt ngày đêm", "có người trực 24/24 h",
       "quầy thủ thư Tây tầng 1, chưa rõ có trực đêm", None),
    yc("Truyền tin", TC + " 5.12.2", "Trung tâm báo cháy phải có chức năng tự động truyền tin báo cháy đến đơn vị Cảnh sát Phòng cháy", "tự động truyền tin", "tủ có bộ truyền tin", True),
    yc("Khoảng trống trước tủ", TC + " 5.12.3", "có một không gian trống xung quanh mặt trước của tủ trung tâm báo cháy tối thiểu là 1,5 m", "≥ 1,5 m",
       "1,5 m phía thủ thư, ngoài ghế của quầy không có đồ", not any(box(TU[0] - 1850, TU[1] - 350, TU[0] - 360, TU[1] + 350).intersection(v).area > 1e3 for v in p.vat["T1"] if not v.contains(Point(TU)))),
    yc("Nguồn dự phòng", TC + " 5.13", "Dung lượng của ắc quy dự phòng phải bảo đảm ít nhất 24 h cho thiết bị hoạt động ở chế độ thường trực và 30 phút khi có cháy",
       f"≥ {s_(C20, 1)} Ah (Phụ lục C, dòng giả định)", f"2×12 V {ACQUY} Ah nối tiếp", ACQUY >= C20),
    yc("Tiết diện dây", TC + " 5.14.5", "không nhỏ hơn 0,75 mm2", "≥ 0,75 mm²", f"{s_(S, 1)} mm²; chuông xa nhất {L_ch:.0f} m, sụt {s_(dU)} V ({s_(pU, 1)}%), còn đủ {UMIN} V (giả định) khi ắc quy còn 21 V", S >= .75 and 21 - dU >= UMIN),
    yc("Điện trở mạch", TC + " 5.14.5", "Tổng điện trở của đường dây tín hiệu trên mỗi kênh báo cháy không được lớn 100 Ω", "≤ 100 Ω", f"{s_(R_L2, 1)} Ω (L2, {L_L2:.0f} m)", R_L2 <= R_MAX),
    yc("Cáp điều khiển", TC + " 5.14.6", "cáp, dây tín hiệu chống cháy có thời gian chịu lửa 30 min", "chịu lửa 30 min", "mạch chuông, đèn, liên động dùng cáp chịu lửa ≥ 30 min", True),
  ],
  thong_so={"dem": {"bc-khoi": len(k_T1), "bc-nhiet": len(n_T1), "bc-nut": len(NUT), "bc-chuong": len(CHUONG), "bc-den": len(DEN), "bc-modun": len(MODUN)},
            "toan_nha": tong, "dia_chi_moi_mach": mach, "I_tinh_A": round(IQ, 3), "I_bao_A": round(IA, 2), "ac_quy_Ah": ACQUY, "P_kW": round(PKW, 2)},
  giao={"dien": {"P_kW": round(PKW, 2)},
        "lien_dong": [["báo cháy", "loa, chuông, đèn"], ["nút ấn", "loa, chuông, đèn"], ["báo cháy", "truyền tin báo cháy"], ["báo cháy", "thang máy"],
                      ["báo cháy", "thông gió, điều hòa"], ["báo cháy", "quạt hút khói"]]},
  can_quyet=[
      "Phòng trực 24/24 h: (a) lập phòng trực tầng 1, chuyển tủ vào đó, đạt 5.12.2; (b) giữ tủ ở quầy thủ thư thì phải truyền tín hiệu cháy và sự cố tới nơi trực suốt ngày đêm (bảo vệ khu), có khóa chống người không nhiệm vụ. Đang vẽ theo (b).",
      f"WC và buồng thang: QCVN 10 1.5.12 miễn, TCVN 7568-14 (5.8.3.7, 5.8.2.1.1 b) không miễn. Đang đặt đủ. Chọn theo QCVN 10 thì bớt {tong['nhiet']} đầu nhiệt và {2 * len(TANG)} đầu khói; cần cơ quan thẩm định đồng ý.",
      "Trần: khung không có số liệu trần, dầm; đang lấy trần lộ, dầm trục 300×700 (giả định của MC-1). Có dầm phụ sâu từ 300 thì mỗi ô từ 9 m² phải thêm đầu; có trần treo thì phải xét đầu báo trong khoảng trên trần (5.8.2.4).",
      "Vòm kính cao 14,6 m: (a) 1 đầu khói điểm gần đỉnh, rẻ nhưng khó bảo trì, khói có thể phân tầng dưới kính nóng; (b) đầu khói kiểu hút, bảo trì từ tầng 3, đắt hơn; (c) thêm tia chiếu ở cao độ giữa. Đang tính theo (a).",
      "Hút khói tự nhiên hay cơ khí chưa chốt: đang để 2 mô-đun ở tầng 3 cho quạt hoặc cửa hút khói; chọn nhiều khu hút thì tăng mô-đun.",
      f"Khoảng cách nút ấn tầng 2, 3 ({s_(n_cach, 1)} m) tính khi chưa có đồ đạc, chỉ còn dư {s_(NUT_MAX - n_cach, 1)} m: có bản bố trí đồ mà vượt 45 m thì thêm một nút giữa nhà mỗi tầng.",
      "Bơm dự phòng bằng động cơ đốt trong thì nhà bơm có nhiên liệu: cần thêm đầu báo nhiệt và nút ấn tại nhà bơm vào mạch L1 (còn dư địa chỉ).",
      "Dòng điện, mức âm, số địa chỉ mỗi mạch là giả định: khi chọn thiết bị phải tính lại ắc quy, sụt áp, mức âm."])
