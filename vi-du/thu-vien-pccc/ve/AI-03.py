"""AI-03: họng nước chữa cháy trong nhà. Mặt bằng tầng 1 (HN-T1), sơ đồ đứng (HN-SD), tính cho cả ba tầng."""
import math
from shapely.geometry import LineString, Point
from shapely.ops import substring, unary_union

so = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
ct = k.d["pccc"]["cong_trinh"]
TANG = list(k.tang)
COT = {t: k.tang[t]["cot_san"] / 1000 for t in TANG}

# ---- 1. Chọn lăng theo Bảng H.7: DN50, đầu lăng 13, vòi 20 m: chiều cao tia đặc m -> (L/s, MPa)
H7 = {12: (2.6, .210), 14: (2.8, .245), 16: (3.2, .328), 18: (3.6, .406)}
MPA = 101.97  # m cột nước / MPa
VOI, Z_HONG, Z_LANG = 20, 1.2, 1.35
dinh = k.cao_mai() / 1000 + k.mai["vom"]["cao"] / 1000  # đỉnh vòm trên ô thông tầng
cao_khu = {t: dinh - COT[t] for t in TANG}
tia = {t: min(c for c in H7 if c >= max(6, cao_khu[t])) for t in TANG}
# tầm với: vòi trải hết + hình chiếu bằng của tia đặc nhỏ nhất 6 m khi phun lên trần tầng thường
tran = (k.tang["T1"]["cao"] - k.tang["T1"]["san_day"]) / 1000
TIA_BANG = math.sqrt(6 ** 2 - (tran - Z_LANG) ** 2)
VOI_TOI = VOI + TIA_BANG

# ---- 2. Vị trí tủ (giống nhau ở ba tầng), kiểm tầm với theo đường đi thật
yC = dict(k.truc_y)["C"]
mat = yC - 110  # mặt Nam tường trục C
TU = [(5125, mat - 125), (39175, mat - 125)]
ONG_DUNG = [(5125, yC + 220), (39640, mat - 190)]
for t in TANG:
    p.vat.setdefault(t, p.vat["T1"])  # tầng 2, 3 khung chưa có đồ đạc: giả định như tầng 1
chan = {t: unary_union([k.tuong_lien(t), *[c for _, c in k.cot()]]) for t in TANG}
xa, tia_vuong = {}, 0
for t in TANG:
    r = p.duong_di(t, [(x, y - 125) for x, y in TU])
    for q in k.phong(t):
        xa[t, q["ma"]] = r.xa_nhat(q["long"])
        x0, y0, x1, y1 = q["long"].bounds
        for x in range(int(x0) + 250, int(x1), 500):
            for y in range(int(y0) + 250, int(y1), 500):
                if q["long"].contains(Point(x, y)) and not any(v.contains(Point(x, y)) for v in p.vat[t] + k.o_trong(t)) and r._gan((x, y), 2):
                    d = LineString(r.duong((x, y)))  # đoạn vượt quá vòi phải phun thẳng được, không xuyên tường
                    if d.length > VOI * 1000 and substring(d, 0, d.length - VOI * 1000).intersects(chan[t]):
                        tia_vuong += 1
    if t == "T1":
        rT1 = r
XA = max(v[0] for v in xa.values())
print("xa nhất:", sorted(((v[0], *a) for a, v in xa.items()), reverse=True)[:6], "| tầm với", round(VOI_TOI, 2), "| điểm tia bị tường chắn:", tia_vuong)

# ---- 3. Mạng ống: tuyến trên mặt bằng, chiều dài đo từ tuyến
Z_BOM, Z_NGAM, Z_TREO = -.45, -.9, 3.4
NHA_BOM = (42600, 25700, 47600, 29000)
VAO = (47700, 13900)
NGAM = [(NHA_BOM[2], 27300), (50200, 27300), (50200, VAO[1]), VAO]
yT = mat - 320  # ống treo, tránh mép ô thông tầng phía trên
TREO2 = [VAO, (46700, VAO[1]), (46700, yT), (ONG_DUNG[1][0], yT)]
TREO1 = [(ONG_DUNG[1][0], yT), (ONG_DUNG[0][0], yT), ONG_DUNG[0]]
dai = lambda ds: LineString(ds).length / 1000
CB = 1.3  # tổn thất cục bộ 30%
ong = [("B", "V", 80, 5 + dai(NGAM) + (Z_BOM - Z_NGAM) + (Z_TREO - Z_NGAM)), ("V", "Đ2", 80, dai(TREO2)), ("Đ2", "Đ1", 80, dai(TREO1))]
nut = {"V": {"z": Z_TREO}, "Đ1": {"z": Z_TREO}, "Đ2": {"z": Z_TREO}}
HONG = []
for d in ("1", "2"):
    for i, t in enumerate(TANG):
        n, z = f"HN{i + 1}.{d}", COT[t] + Z_HONG
        tu, zt = (f"Đ{d}", Z_TREO) if i < 2 else (f"n{d}", COT[TANG[1]] + Z_HONG)
        if i == 1:
            ong.append((tu, f"n{d}", 65, z - zt))
            nut[f"n{d}"] = {"z": z}
            tu, zt = f"n{d}", z
        giua = f"m{i}{d}"
        ong += [(tu, giua, 65, max(abs(z - zt), .1)), (giua, n, 50, .6)]
        nut[giua], nut[n] = {"z": z}, {"z": z}
        HONG.append((n, t, z))
ong_tt = [(a, b_, D, L * CB) for a, b_, D, L in ong]
bom0 = {"B": {"z": Z_BOM}}


def chay(n, t):
    """Chỉ họng n làm việc ở trạng thái tính toán; trả về kết quả mạng."""
    Q, P = H7[tia[t]]
    return p.mang_cay("B", ong_tt, {**bom0, **nut, n: {**nut[n], "Q": Q, "Hmin": P * MPA}}, C=120)


kq = {n: chay(n, t) for n, t, z in HONG}
bat_loi = max(kq, key=lambda n: kq[n]["H_m"])
H_BOM = math.ceil(kq[bat_loi]["H_m"] * 2) / 2
thuc = {}
for n, t, z in HONG:  # bơm giữ H_BOM: lưu lượng, áp thật tại từng họng
    Q, P = H7[tia[t]]
    K, q = Q / math.sqrt(P * MPA), Q
    for _ in range(40):
        h_ong = sum(o["h"] * (q / Q) ** 1.852 for o in kq[n]["ong"])
        q = (q + K * math.sqrt(H_BOM - h_ong - (z - Z_BOM))) / 2
    thuc[n] = (H_BOM - h_ong - (z - Z_BOM), q)
Q_BOM = math.ceil(max(q for _, q in thuc.values()) * 20) / 20
P_MAX = max(a for a, _ in thuc.values()) / MPA
H_GIAM = .45 * MPA + Z_HONG - Z_BOM  # cột áp đẩy bơm mà họng thấp nhất chạm 0,45 MPa
V = Q_BOM * 60 * .06
print("họng bất lợi", bat_loi, "H", kq[bat_loi]["H_m"], "→", H_BOM, "| Q", Q_BOM, "| V", round(V, 1), "| P max", round(P_MAX, 3), "| H giảm áp", round(H_GIAM, 1))
print({n: (kq[n]["H_m"], round(a, 1), round(q, 2)) for n, (a, q) in thuc.items()})

# ================= MẶT BẰNG
h = b.hinh("HN-T1")
b.tao_khoi("kh-tu", [("n", [(-350, -125), (350, -125), (350, 125), (-350, 125)], True), ("n", [(-350, -125), (350, 125)], False), ("n", [(-350, 125), (350, -125)], False)])
b.tao_khoi("kh-tiep", [("n", [(-350, -150), (350, -150), (350, 150), (-350, 150)], True), ("c", (-170, 0), 110), ("c", (170, 0), 110)])
T, TC = "F-TEXT", 2.2
h.hcn("F-ZONE", *NHA_BOM)
h.chu(T, (45100, 27900), "NHÀ BƠM, BỂ NGẦM", 2.5)
h.chu(T, (45100, 27100), "cốt sàn -0,450 (xem TB-SD)", 2)
h.net("F-PIPE", NGAM)
h.chu(T, (50550, 20600), f"DN80 chôn ngầm {so(Z_NGAM, 2)}, L = {so(dai(NGAM))} m", TC, goc=90)
h.tron("F-PIPE", VAO, 110)
h.net("F-PIPE", TREO2 + TREO1[1:])
h.khoi("F-PIPE", "van-chan", (43300, yT), ty_le=.8)
# họng chờ tiếp nước ở tường Đông, giữa cửa sổ S1 và cửa D3
TIEP = (48110 + 150, 15200)
h.khoi("F-HYDR", "hong-tiep", TIEP, goc=90)
h.net("F-PIPE", [(48110, TIEP[1]), (VAO[0], TIEP[1]), VAO])
h.khoi("F-PIPE", "van-1-chieu", (VAO[0], 14550), goc=-90, ty_le=.8)
h.net(T, [(48450, 15200), (51000, 11900), (51300, 11900)])
h.chu(T, (51400, 12250), "HỌNG CHỜ TIẾP NƯỚC", TC, "trai")
h.chu(T, (51400, 11700), "2 cửa DN65 + van 1 chiều", 2, "trai")
h.net(T, [VAO, (48900, 9700), (51300, 9700)])
h.chu(T, (51400, 10050), "ỐNG CẤP VÀO NHÀ DN80", TC, "trai")
h.chu(T, (51400, 9500), f"lên +{so(Z_TREO, 3)} treo trần", 2, "trai")
for x, n in ((14900, dai(TREO1)), (43700, dai(TREO2))):
    h.chu(T, (x, yT - 320), f"DN80 treo +{so(Z_TREO, 3)}, L = {so(n)} m", TC)
# tủ, ống đứng
for i, (c, o) in enumerate(zip(TU, ONG_DUNG), 1):
    if i == 2:
        h.net("F-PIPE", [(o[0], yT), o])
        h.net("F-PIPE", [(o[0], c[1]), (c[0] + 350, c[1])])
    h.tron("F-PIPE", o, 90)
    h.khoi("F-HYDR", "hong-nuoc", c)
for (px, py), (qx, qy), can, n in (((5125, 15640), (6700, 14350), "trai", 1), ((39175, 15640), (37900, 14350), "phai", 2)):
    d = 1 if can == "trai" else -1
    h.net(T, [(px, py), (qx - d * 150, qy)])
    h.chu(T, (qx, qy + 130), f"TỦ HN1.{n} - DN50, VÒI 20 m, LĂNG 13", TC, can)
    h.chu(T, (qx, qy - 420), f"ống đứng Đ{n} DN65, van chặn DN65", 2, can)
# đường kéo vòi tới các điểm xa nhất
for ma, nhan, dx, dy, can in (("101", "ĐIỂM XA NHẤT", 400, 1300, "trai"), ("105", "", -350, -100, "phai"), ("108", "", -250, 950, "phai"), ("104", "", -300, -1300, "phai"), ("102", "", 250, -1300, "trai")):
    L, q = xa["T1", ma]
    d = LineString(rT1.duong(q))
    h.net("F-ZONE", list(d.coords))
    h.tron("F-ZONE", q, 180)
    if d.length > VOI * 1000:
        h.tron("F-ZONE", d.interpolate(d.length - VOI * 1000).coords[0], 110)
    nd = (nhan + " " if nhan else "") + f"{so(L)} m"
    yy = max(q[1] + dy, -900) if q[1] < 12000 else q[1] + dy
    h.chu("F-ZONE", (q[0] + dx, yy), nd, 2.5 if nhan else TC, can)
ytu = mat - 250
h.kt_ngang([0, TU[0][0]], 13300, 13900, "F-DIMS")
h.kt_ngang([TU[1][0], dict(k.truc_x)["6"]], 13300, 13900, "F-DIMS")
h.ten_hinh((24000, -7400), lop=T)
# chú thích ký hiệu
y = -9300
h.chu(T, (-8000, y + 600), "KÝ HIỆU", 2.8, "trai")
for ve, chu in ((lambda q: h.khoi("F-HYDR", "kh-tu", q), f"Tủ họng nước DN50, vòi 20 m, lăng 13: {len(TU)} tủ/tầng, cả nhà {len(HONG)}"),
                (lambda q: h.khoi("F-HYDR", "kh-tiep", q), "Họng chờ tiếp nước 2 x DN65: 1"),
                (lambda q: h.net("F-PIPE", (q[0] - 400, q[1]), (q[0] + 400, q[1])), "Ống cấp nước chữa cháy"),
                (lambda q: h.tron("F-PIPE", q, 90), f"Ống đứng DN65: {len(ONG_DUNG)}"),
                (lambda q: h.khoi("F-PIPE", "van-chan", q, ty_le=.8), "Van chặn"),
                (lambda q: h.khoi("F-PIPE", "van-1-chieu", q, ty_le=.8), "Van một chiều"),
                (lambda q: (h.net("F-ZONE", (q[0] - 400, q[1]), (q[0] + 400, q[1])), h.tron("F-ZONE", q, 110)), "Đường kéo vòi; chấm tròn: hết 20 m vòi")):
    ve((-7500, y))
    h.chu(T, (-6800, y), chu, TC, "trai")
    y -= 750
h.chu(T, (-8000, y), "Nút ấn khởi động bơm gắn trên mặt từng tủ. Ống xuyên tường", 2, "trai")
h.chu(T, (-8000, y - 450), "chèn bịt kín, không giảm giới hạn chịu lửa của tường.", 2, "trai")
h.bang("F-TABL", (9500, -8900), [62, 88, 98, 42], [
    ["NỘI DUNG", "YÊU CẦU", "THIẾT KẾ", "QCVN 10:2025"],
    ["Số tia, lưu lượng", "1 tia x 2,5 L/s (≤10 tầng, ≤25 000 m³)", f"1 tia x {so(H7[tia['T1']][0])} L/s", "Bảng H.5"],
    ["Tia đặc, tầng 1", f"≥ {so(cao_khu['T1'])} m (sàn tới đỉnh vòm thông tầng)", f"{tia['T1']} m: {so(H7[tia['T1']][0])} L/s, {so(H7[tia['T1']][1], 3)} MPa", "H.2.7, Bảng H.7"],
    ["Tầm với (xa nhất)", f"≤ 20 m vòi + {so(TIA_BANG)} m tia = {so(VOI_TOI)} m", f"{so(XA)} m theo đường đi, vòng kệ, bàn", "H.2.7"],
    ["Cột áp đầu đẩy bơm", f"họng bất lợi {bat_loi}: {so(kq[bat_loi]['H_m'])} m", f"Q = {so(Q_BOM, 2)} L/s; H = {so(H_BOM)} m", "H.2.1, H.2.7"],
    ["Thời gian, nước dự trữ", "1 h", f"60 min; {so(V)} m³", "H.2.9"],
    ["Áp giữa van và đầu nối", "≤ 0,45 MPa, quá thì giảm áp", f"{so(P_MAX, 2)} MPa khi bơm ở H tính toán", "H.2.6"],
    ["Cao miệng họng", "1,20 ± 0,15 m", f"{so(Z_HONG, 2)} m", "H.2.12"]], cao=6.5, lop_chu=T)

# ================= SƠ ĐỒ ĐỨNG: cao độ đúng tỷ lệ, chiều ngang ước lệ
s = b.hinh("HN-SD")
Y = lambda z: 7000 + z * 1000
X0, X1, HO = 4200, 36800, (13000, 19800)  # HO: ô thông tầng
mai = k.cao_mai() / 1000
s.net("F-ZONE", (X0, Y(0)), (X1 - 7200, Y(0)))
for z in [COT[t] for t in TANG[1:]] + [mai]:
    s.net("F-ZONE", (X0, Y(z)), (HO[0], Y(z)))
    s.net("F-ZONE", (HO[1], Y(z)), (X1 - 7200, Y(z)))
g = (HO[0] + HO[1]) / 2
s.net("F-ZONE", [(g - 3400 * math.cos(math.pi * i / 24), Y(mai + (dinh - mai) * math.sin(math.pi * i / 24))) for i in range(25)])
s.chu(T, (g, Y(mai - .9)), "Ô THÔNG TẦNG, VÒM KÍNH", TC)
for z in [0] + [COT[t] for t in TANG[1:]] + [mai, dinh]:
    if z == dinh:
        s.net("F-ZONE", (X0, Y(z)), (HO[1], Y(z)))
    s.cao_do((X0 - 400, Y(z)), z * 1000, "F-DIMS", -1)
for t in TANG:
    s.chu(T, (X0 + 200, Y(COT[t] + 2.9)), k.tang[t]["ten"].upper(), 2.5, "trai")
    s.chu(T, (X0 + 200, Y(COT[t] + 2.35)), f"tia đặc {tia[t]} m", 2, "trai")
s.kt_dung([Y(0), Y(dinh)], HO[1] - 500, HO[1] - 1100, "F-DIMS")
# trạm bơm
bx = X1 - 6300
s.hcn("F-ZONE", bx, Y(Z_BOM), X1, Y(3))
s.chu(T, ((bx + X1) / 2, Y(2.5)), "NHÀ BƠM (TB-SD, AI-04)", TC)
s.cao_do((X1 - 900, Y(Z_BOM)), Z_BOM * 1000, "F-DIMS", 1)
yb = Y(.5)
s.khoi("F-PUMP", "bom", (bx + 4200, yb), goc=180)
s.net("F-PIPE", (bx + 4500, yb), (X1 - 200, yb))
s.net("F-PIPE", (bx + 3900, yb), (bx + 700, yb), (bx + 700, Y(Z_NGAM)), (bx - 2300, Y(Z_NGAM)), (bx - 2300, Y(Z_TREO)))
s.khoi("F-PUMP", "van-1-chieu", (bx + 2900, yb), goc=180)
s.khoi("F-PUMP", "van-chan", (bx + 1700, yb))
s.chu(T, (bx + 3200, Y(1.45)), f"Q = {so(Q_BOM, 2)} L/s; H = {so(H_BOM)} m", TC)
s.chu(T, (bx - 1000, Y(Z_NGAM) - 350), "DN80 chôn ngầm", TC)
# họng tiếp nước
xn = bx - 2300
s.net("F-PIPE", (xn, Y(1)), (xn + 1150, Y(1)))
s.khoi("F-PUMP", "van-1-chieu", (xn + 550, Y(1)), goc=180)
s.khoi("F-HYDR", "hong-tiep", (xn + 1300, Y(1)), goc=90)
s.chu(T, (xn + 250, Y(2.25)), "HỌNG CHỜ", 2, "trai")
s.chu(T, (xn + 250, Y(1.8)), "2 x DN65", 2, "trai")
# ống ngang, ống đứng
XD = {"2": 22600, "1": 8200}
yn = Y(Z_TREO)
s.net("F-PIPE", (xn, yn), (XD["2"] + 200, yn))
s.cung("F-PIPE", (XD["2"], yn), 200, 0, 180)
s.net("F-PIPE", (XD["2"] - 200, yn), (XD["1"] + 1500, yn), (XD["1"] + 1500, Y(2.7)), (XD["1"], Y(2.7)))
s.net("F-PIPE", (XD["2"] + 1500, yn), (XD["2"] + 1500, Y(2.7)), (XD["2"], Y(2.7)))
s.khoi("F-PUMP", "van-chan", (XD["2"] + 2700, yn))
s.chu(T, (g, yn + 330), f"DN80, +{so(Z_TREO, 3)}, L = {so(dai(TREO1))} m", TC)
for d, x in XD.items():
    s.net("F-PIPE", (x, Y(.45)), (x, Y(COT["T3"] + 2.4)))
    s.khoi("F-PUMP", "van-chan", (x + 750, Y(2.7)))
    s.khoi("F-PUMP", "van-chan", (x, Y(.65)), goc=90, ty_le=.8)
    s.chu(T, (x + 300, Y(.35)), "xả cặn DN25", 2, "trai")
    s.khoi("F-PUMP", "ap-ke", (x, Y(COT["T3"] + 2.6)))
    s.chu(T, (x + 350, Y(COT["T3"] + 2.75)), "áp kế, van xả khí", 2, "trai")
    s.chu(T, (x - 300, Y(COT["T2"] + 2.4)), f"Đ{d} - DN65", TC, goc=90)
    for n, t, z in [q for q in HONG if q[0].endswith("." + d)]:
        s.net("F-PIPE", (x, Y(z)), (x + 1100, Y(z)))
        s.khoi("F-HYDR", "hong-nuoc", (x + 1450, Y(z)))
        s.chu(T, (x + 1950, Y(z) + 200), f"{n} - DN50", TC, "trai")
        s.chu(T, (x + 1950, Y(z) - 250), f"{so(thuc[n][0] / MPA, 3)} MPa; {so(thuc[n][1], 2)} L/s", 2, "trai")
s.kt_dung([Y(COT["T3"]), Y(COT["T3"] + Z_HONG)], XD["2"] - 900, XD["2"] - 300, "F-DIMS")
s.ten_hinh((18500, 3300), lop=T)
s.chu(T, (18500, 1900), "Cao độ đúng tỷ lệ 1:100, chiều ngang ước lệ. Áp, lưu lượng ghi cạnh họng: khi chỉ họng đó mở, bơm giữ H tính toán.", 2)
# bảng tính tuyến bất lợi
bx0 = 38600
s.chu(T, (bx0, 28900), f"TÍNH THỦY LỰC, HỌNG BẤT LỢI {bat_loi} (Hazen-Williams, C = 120)", 2.8, "trai")
ten = {"B-V": "Bơm - ống đứng vào nhà", "V-Đ2": "Treo trần tới Đ2", "Đ2-Đ1": "Treo trần tới Đ1"}
L0 = {(a, c): L for a, c, D, L in ong}
di = [o for o in kq[bat_loi]["ong"] if o["Q"] > 0]
hang = [[ten.get(f"{o['tu']}-{o['den']}", f"Ống đứng {o['tu']}" if o["D"] == 65 else "Nhánh vào họng"), str(o["D"]), so(L0[o["tu"], o["den"]]), so(o["L"]), so(o["Q"]), so(o["v"], 2), so(o["h"], 2)] for o in di]
h_ong, (Qt, Pt) = sum(o["h"] for o in di), H7[tia[dict((n, t) for n, t, _ in HONG)[bat_loi]]]
zb = dict((n, z) for n, _, z in HONG)[bat_loi]
s.bang("F-TABL", (bx0, 28300), [66, 24, 32, 36, 30, 32, 32], [["ĐOẠN", "DN", "L (m)", "L x 1,3 (m)", "Q (L/s)", "v (m/s)", "h (m)"], *hang], cao=6.5, lop_chu=T)
y = 28300 - 650 * (len(hang) + 1) - 700
s.bang("F-TABL", (bx0, y), [150, 102], [
    ["CỘT ÁP TẠI ĐẦU ĐẨY BƠM", "m CỘT NƯỚC"],
    [f"Áp tại họng: tia {tia['T1']} m, lăng 13, vòi 20 m ({so(Pt, 3)} MPa, Bảng H.7)", so(Pt * MPA, 2)],
    [f"Chênh cao: họng +{so(zb, 2)}, sàn nhà bơm {so(Z_BOM, 2)}", so(zb - Z_BOM, 2)],
    ["Tổn thất đường ống, kể cả cục bộ 30%", so(h_ong, 2)],
    ["Cộng", f"{so(kq[bat_loi]['H_m'], 2)}, lấy {so(H_BOM)}"],
    ["Lưu lượng lớn nhất khi họng gần bơm mở", f"{so(Q_BOM, 2)} L/s"],
    [f"Nước dự trữ: {so(Q_BOM, 2)} L/s x 60 min", f"{so(V)} m³"]], cao=6.5, lop_chu=T)
y -= 650 * 7 + 700
s.bang("F-TABL", (bx0, y), [30, 32, 52, 46, 46, 46], [
    ["HỌNG", "z (m)", "TRẦN CAO NHẤT (m)", "TIA ĐẶC (m)", "CẦN (MPa)", "CÓ (MPa)"],
    *[[n, f"+{so(z, 2)}", so(cao_khu[t]), str(tia[t]), so(H7[tia[t]][1], 3), so(thuc[n][0] / MPA, 3)] for n, t, z in HONG]], cao=6.5, lop_chu=T)
y -= 650 * 7 + 600
for i, c in enumerate(("GHI CHÚ",
                       "1. Bơm khởi động từ xa bằng nút ấn tại từng tủ và tự động khi tụt áp đường ống; không đặt bể áp lực (H.2.8).",
                       f"2. Cột áp bơm khi khóa van ≤ {so(H_GIAM)} m thì không cần giảm áp ở họng; cao hơn phải giảm áp tại tủ (H.2.6).",
                       "3. Tầng 2, 3 đặt tủ, ống đứng đúng vị trí tầng 1. Đồ đạc tầng 2, 3 giả định như tầng 1.",
                       "4. Ống đứng Đ1 nằm trong WC nam, sau lưng tủ; ống ngang chạy dưới trần tầng 1, sát trục C.",
                       "5. Giả định: cục bộ 30%, ống trong trạm bơm 5 m, cao treo ống phải soát với dầm.")):
    s.chu(T, (bx0, y - 480 * i), c, 2.5 if i == 0 else 2, "trai")

for i, (kh, chu) in enumerate((("van-chan", "van chặn"), ("van-1-chieu", "van một chiều"), ("ap-ke", "áp kế"), ("bom", "bơm chữa cháy"))):
    s.khoi("F-PUMP", kh, (bx0 + 300 + 6000 * i, 6900), ty_le=.8)
    s.chu(T, (bx0 + 750 + 6000 * i, 6900), chu, TC, "trai")
s.chu(T, (bx0, 7900), "KÝ HIỆU", 2.5, "trai")

# ================= BẢN KHAI
V10 = "QCVN 10:2025/BCA "
R = lambda muc, dieu, trich, can, tk, dat: {"muc": muc, "can_cu": V10 + dieu, "trich": trich, "yeu_cau": can, "thiet_ke": tk, "dat": dat}
b.khai("hong-nuoc", [
    R("Phải trang bị", "Bảng B.1 mục 1.7", "Thư viện; nhà văn hóa, trung tâm hội nghị, nhà", "thư viện, tổng sàn ≥ 1 500 m²", f"có; tổng sàn {ct['dt_san_m2']} m²", ct["dt_san_m2"] >= 1500),
    R("Số tia, lưu lượng mỗi tia", "Bảng H.5 mục 4", "≤ 10 tầng và khối tích ≤ 25 000 m3 1 2,5", "1 tia, ≥ 2,5 L/s", f"1 tia, {so(min(H7[c][0] for c in tia.values()))} đến {so(H7[tia['T1']][0])} L/s", ct["so_tang"] <= 10 and ct["khoi_tich_m3"] <= 25000 and min(H7[c][0] for c in tia.values()) >= 2.5),
    R("Chiều cao tia đặc", "H.2.7", "phải bằng chiều cao của khu vực, tính từ sàn đến điểm cao nhất của xà", "tầng 1/2/3: " + "/".join(so(cao_khu[t]) for t in TANG) + " m (tới đỉnh vòm ô thông tầng), không dưới 6 m", "/".join(str(tia[t]) for t in TANG) + " m", all(tia[t] >= max(6, cao_khu[t]) for t in TANG)),
    R("Áp tại họng bất lợi", "Bảng H.7", "16 3,2 0,316 0,322 0,328", f"{so(H7[16][1], 3)} MPa (DN50, lăng 13, vòi 20 m, tia 16 m)", f"{bat_loi}: {so(thuc[bat_loi][0] / MPA, 3)} MPa", all(thuc[n][0] / MPA >= H7[tia[t]][1] for n, t, _ in HONG)),
    R("Cỡ họng", "H.2.7 chú thích 2", "Để nhận tia nước đặc lưu lượng đến 4 L/s thì sử dụng họng nước chữa cháy DN 50", "DN50 khi ≤ 4 L/s", f"DN50, lớn nhất {so(Q_BOM, 2)} L/s", Q_BOM <= 4),
    R("Tầm với mọi điểm, ba tầng", "H.2.7", "bán kính hoạt động của tia nước đặc", f"đường kéo vòi ≤ 20 + {so(TIA_BANG)} = {so(VOI_TOI)} m, đoạn phun không xuyên tường", f"xa nhất {so(XA)} m", XA <= VOI_TOI and tia_vuong == 0),
    R("Áp dư giữa van và đầu nối", "H.2.6", "lớn hơn 0,45 MPa thì phải có giải pháp giảm áp lực dư", "≤ 0,45 MPa", f"{so(P_MAX, 3)} MPa khi bơm ở {so(H_BOM)} m", P_MAX <= .45),
    R("Áp tĩnh họng thấp nhất", "H.2.6", "đặt ở mức nước thấp nhất không được vượt quá 0,6 MPa", "≤ 0,6 MPa", f"chờ đặc tính bơm; giao AI-04 giới hạn cột áp khi khóa van ≤ {so(H_GIAM)} m (0,45 MPa)", None),
    R("Khởi động bơm", "H.2.8", "Khi lắp đặt hệ thống họng nước chữa cháy trong nhà được điều khiển tự động thì không cần xem xét đến bể nước áp lực", "tự động hoặc từ xa; nếu không phải có bể áp lực", "tự động theo tụt áp và nút ấn tại tủ", True),
    R("Thời gian", "H.2.9", "thời gian làm việc của họng nước là 1 h", "1 h", f"60 min, {so(V)} m³", True),
    R("Cao miệng họng", "H.2.12", "1,20 m ± 0,15 m so với mặt sàn", "1,20 ± 0,15 m", f"{so(Z_HONG, 2)} m", abs(Z_HONG - 1.2) <= .15),
    R("Họng chờ tiếp nước", "H.2.13", "phải có họng chờ tiếp nước lắp đặt ở ngoài nhà", "ngoài nhà, ≥ DN65, van một chiều", "tường Đông, gần góc 7-C, 2 x DN65, van một chiều", True),
    R("Vị trí tủ", "H.2.14", "tại các sảnh, hành lang, lối đi và những chỗ dễ tiếp cận khác", "cạnh lối vào buồng thang, sảnh; không cản thoát nạn", "cạnh lối vào thang 1; cạnh lối vào sảnh thang máy và thang 2; ngoài vùng mở cửa", not any(c.intersects(Point(*q).buffer(125)) for q in TU for c in k.quet_cua("T1"))),
    R("Van cô lập", "H.2.17", "mỗi đoạn ống chỉ khóa nhiều nhất là 5 họng nước chữa cháy trên cùng một tầng", "≤ 5 họng/tầng", "van DN65 từng ống đứng: 1 họng/tầng", True),
    R("Phương án trang bị", "H.2.18", "Phương án 1: sử dụng các họng nước chữa cháy lưu lượng trung bình", "phương án 1 cho mọi công trình", "họng DN50, trên 1,5 L/s", min(H7[c][0] for c in tia.values()) > 1.5)],
    thong_so={"dem": {"hong-nuoc": len(TU), "hong-tiep": 1}, "so_tia": 1, "tong_so_hong": len(HONG), "xa_nhat_m": XA, "hong_bat_loi": bat_loi, "lang_mm": 13, "voi_m": VOI},
    giao={"bom-be": {"Q_Ls": Q_BOM, "H_m": H_BOM, "t_ph": 60, "dong_thoi": True, "H_khoa_van_max_m": round(H_GIAM, 1),
                     "ghi": "H tính từ sàn nhà bơm -0,450, đã gồm 5 m ống DN80 trong trạm; ống ra DN80"},
          "dien": {"P_kW": 0}, "lien_dong": [["nút ấn", "bơm chữa cháy"], ["tụt áp đường ống", "bơm chữa cháy"]]},
    can_quyet=[
        f"Chiều cao tia ở ô thông tầng. Đang lấy tới đỉnh vòm +{so(dinh)} (tia 16 m, {so(H7[16][0])} L/s, H = {so(H_BOM)} m). Nếu cơ quan thẩm duyệt cho tính tới trần tầng (tia 6 m, lăng 16: 2,6 L/s, 0,100 MPa) thì bơm nhỏ đi, nhưng họng tầng 1 không phun tới mái ô thông tầng.",
        "Cấp nước ngoài nhà. Khung ghi không bắt buộc theo Bảng C.1, nhưng 2.3.2 và Bảng C.1 mục 10 còn tùy khu đất: cần chủ đầu tư xác nhận có trụ hoặc bến lấy nước trong 400 m, đủ 15 L/s (Bảng H.2, F2, 3 tầng, 15 000 m³). Không có thì thêm hệ nuoc-ngoai, khoảng 54 m³ cho 1 h theo H.1.3.3.",
        "Khởi động bơm theo tụt áp cần bơm bù áp. Nếu chỉ dùng nút ấn tại tủ (điều khiển từ xa, H.2.8 cho phép) thì bỏ được bơm bù nhưng người dùng phải nhớ ấn nút.",
        "Họng chờ tiếp nước đặt ở tường Đông. Cần mặt bằng tổng thể để xác nhận xe chữa cháy tới được; QCVN 06 Bảng 14 có nêu 18 m từ đường xe tới họng tiếp nước cho trường hợp miễn bãi đỗ.",
        "Cao treo ống +3,400 và tuyến sát trục C phải soát với dầm và trần: khung chưa có kết cấu dầm. Vướng thì đổi cao treo, H thay đổi không đáng kể."])
