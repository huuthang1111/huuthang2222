"""AI-01 (phương án B): sprinkler toàn nhà. Mặt bằng tầng 1 (SP-T1); sơ đồ, thủy lực ba tầng (SP-SD)."""
import math
from shapely.geometry import LineString, MultiPoint, Point, box
from shapely.ops import unary_union, voronoi_diagram

so = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
ct = k.d["pccc"]["cong_trinh"]
ST = ct["phuong_an_B"]["so_lieu_sprinkler_tam"]
I_YC, S_YC, Q_MIN, T_PH = ST["cuong_do_Lsm2"], ST["dien_tich_tinh_m2"], ST["Q_toi_thieu_Ls"], ST["thoi_gian_ph"]
A_MAX, B_MAX = ST["dt_mot_dau_max_m2"], ST["cach_dau_max_m"]
TANG = list(k.tang)
COT = {t: k.tang[t]["cot_san"] / 1000 for t in TANG}
MPA, BAR = 101.97, 10.197
X, Y = dict(k.truc_x), dict(k.truc_y)

# ---- 1. Giả định cấu tạo (khung chưa có số)
K_DAU, H_DAU_MIN = 80, .05 * MPA          # K đầu phun; áp nhỏ nhất tại đầu 0,05 MPa
Z_ONG, Z_TAM = 3.40, 3.90                 # tim ống treo: dưới dầm (+3,500), trên ống khói (đỉnh +3,250); tấm hắt nước
Z_DUOI = 2.55                             # tấm hắt nước của đầu dưới ống khói (đáy ống +2,650)
Z_BOM, Z_NGAM = ct["nha_bom"]["cot_san"] / 1000, -1.1
Z_VOM = 14.0                              # đầu dưới vòm kính
TRONG = {25: 27.3, 32: 36.0, 40: 41.9, 50: 53.1, 65: 68.9, 80: 80.9, 100: 105.3}  # đường kính trong, mm
CB, C_HW = 1.3, 120                       # cục bộ 30%
H_BAO, H_TANG = 3.0, 1.0                  # cụm van báo động; van khu vực + công tắc dòng chảy
DAM = 300

# ---- 2. Ô giữa các dầm trục: mỗi ô tự có đầu phun, dầm sâu 550 dưới sàn che nước ô bên
KHU = {t: ["101", "102", "103", "104", "105", "106", "107"] for t in TANG}
KHU["T1"].remove("106")                   # kho lưu trữ: khí, AI-02
dam = unary_union([box(x - DAM / 2, -500, x + DAM / 2, 25000) for x in X.values()] + [box(-500, y - DAM / 2, 49000, y + DAM / 2) for y in Y.values()])
tam_o = (24000, 12000)
LO = Point(tam_o).buffer(k.mai["trong"][0]["r"], 64)
O_VUNG = {}
for t in TANG:
    sach = unary_union([p.phong(t, m).buffer(1) for m in KHU[t]]).difference(dam).difference(LO)
    O_VUNG[t] = [g for g in sach.geoms if g.area > 3e5]

# ---- 3. Đầu phun: lưới 4,0 x (2,67 đến 2,9) m; vòng quanh ô thông tầng; đầu dưới vòm
XN = [2000 + 4000 * i for i in range(12)]
YS, YN, YB = [7050, 4150, 1350], [9333, 12000, 14667], [17333, 20000, 22667]
# 8 đầu quanh ô trống: ngoài màn ngăn khói (bán kính 3,7 m, HK-T1 phương án chính) tối thiểu 0,3 m
N1, N2, S1, S2 = [(tam_o[0] + a * 2140, tam_o[1] + b_ * 3400) for b_ in (1, -1) for a in (-1, 1)]
W1, W2, E1, E2 = [(tam_o[0] + a * 4100, tam_o[1] + b_ * 1330) for a in (-1, 1) for b_ in (-1, 1)]
R_MAN = 3700
VOM = [(tam_o[0] + a * 1350, tam_o[1] + b_ * 1350) for a in (-1, 1) for b_ in (-1, 1)]
YT, YB0 = 7500, 16600                     # ống chính; ống phân phối dãy phòng phía Bắc
ONG_DUNG = (47600, YT)
X105, X106, Y107 = [14000, 18000, 22000, 26000, 28300], [31000, 34000, 37000], (17300, 19700)
VOM_GOC, VOM_LEN = (18000, 12000), (21000, 12000)   # nhánh lên vòm rẽ ở đầu (18, 12) tầng 3


class Mang:
    """Cây ống của một tầng: nút là tọa độ, con[a] là các nút nhận nước từ a."""
    def __init__(s, t):
        s.t, s.cha, s.con, s.dau, s.duoi_ong = t, {}, {}, [], []

    def noi(s, *ds, dau=()):
        for a, c in zip(ds, ds[1:]):
            s.cha[c] = a
            s.con.setdefault(a, []).append(c)
        s.dau += list(dau)

    def duoi(s, n):
        """n và mọi nút phía sau nó."""
        return {n}.union(*(s.duoi(c) for c in s.con.get(n, [])))


def lap(t):
    m = Mang(t)
    khoi = t != "T3"                       # tầng 3 không có ống khói dưới trần
    m.noi(ONG_DUNG, *[(x, YT) for x in sorted({*XN, S1[0], S2[0], *([12000, 16000, 32000, 36000] if khoi else [])}, reverse=True)])
    for x in XN:
        m.noi((x, YT), *[(x, y) for y in YS], dau=[(x, y) for y in YS])
        if x in (22000, 26000):           # phía Bắc là ô thông tầng
            continue
        them = {18000: [W1[1], W2[1], YB0], 30000: [E1[1], E2[1]], 34000: [YB0] if t != "T1" else [], 42000: [Y107[0], 18500, Y107[1]]}.get(x, [])
        m.noi((x, YT), *[(x, y) for y in sorted(YN + them)], dau=[(x, y) for y in YN])
    for q, goc in ((W1, (18000, W1[1])), (W2, (18000, W2[1])), (E1, (30000, E1[1])), (E2, (30000, E2[1])), (S1, (S1[0], YT)), (S2, (S2[0], YT))):
        m.noi(goc, q, dau=[q])
    m.noi((18000, YB0), (14000, YB0))
    m.noi((18000, YB0), *[(x, YB0) for x in sorted([*X105[2:], N1[0], N2[0]])])
    for q in (N1, N2):
        m.noi((q[0], YB0), q, dau=[q])
    if t != "T1":
        m.noi((34000, YB0), (31000, YB0))
        m.noi((34000, YB0), (37000, YB0))
    for x in X105 + (X106 if t != "T1" else []):
        m.noi((x, YB0), *[(x, y) for y in sorted(YB + ([21333] if khoi and x in (18000, 28300) else []))], dau=[(x, y) for y in YB])
    if khoi:                              # đầu thêm dưới ống khói rộng từ 800 trở lên
        for goc, q in [((x, YT), (x, 6400)) for x in (12000, 16000, 32000, 36000)] + [((18000, y), (17150, y)) for y in (9333, 13330, 17333, 21333)] \
                + [((30000, y), (29250, y)) for y in (9333, 13330)] + [((28300, y), (29250, y)) for y in (17333, 21333)]:
            m.noi(goc, q)
            m.duoi_ong.append(q)
    m.noi((42000, 18500), (39000, 18500))
    m.dau += [(42000, y) for y in Y107]
    for y in Y107:
        m.noi((39000, 18500), (39000, y), dau=[(39000, y)])
    return m


MANG = {t: lap(t) for t in TANG}


def dn_ong(t, n):
    """DN đoạn cấp cho nút n, theo số đầu phía sau."""
    sau = MANG[t].duoi(n)
    so_dau = len(sau & {*MANG[t].dau, *MANG[t].duoi_ong}) + (len(VOM) if t == "T3" and VOM_GOC in sau else 0)
    return next(D for c, D in ((1, 25), (3, 32), (5, 40), (9, 50), (30, 65), (999, 80)) if so_dau <= c)


SO_DAU = {t: len(MANG[t].dau) + len(MANG[t].duoi_ong) + (len(VOM) if t == "T3" else 0) for t in TANG}
TONG = sum(SO_DAU.values())

# ---- 4. Kiểm bố trí: từng ô dầm, diện tích thật mỗi đầu (Voronoi cắt theo ô)
DT, O_DAU, XA, TUONG, GAN = {}, {}, 0, 0, 9
for t in TANG:
    for o in O_VUNG[t]:
        ds = [q for q in MANG[t].dau if o.contains(Point(q))]
        XA = max(XA, p.phu(o, ds, B_MAX)["xa_nhat_m"])
        x0, y0, x1, y1 = o.bounds
        TUONG = max(TUONG, max(min(q[0] for q in ds) - x0, x1 - max(q[0] for q in ds), min(q[1] for q in ds) - y0, y1 - max(q[1] for q in ds)) / 1000)
        vs = voronoi_diagram(MultiPoint(ds), envelope=o).geoms if len(ds) > 1 else [o]
        for q in ds:
            O_DAU[t, q] = unary_union([v.intersection(o) for v in vs if v.buffer(1).contains(Point(q))])
            DT[t, q] = O_DAU[t, q].area / 1e6
    GAN = min([GAN] + [math.dist(q, r) / 1000 for i, q in enumerate(MANG[t].dau) for r in MANG[t].dau[i + 1:]])
    assert all((t, q) in DT for q in MANG[t].dau)
DT.update({("VOM", q): LO.area / 4e6 for q in VOM})
XA_VOM = p.phu(LO, VOM, B_MAX)["xa_nhat_m"]
COT_GAN = min(c.distance(Point(q)) for _, c in k.cot() for q in MANG["T2"].dau) / 1000
DT_MAX = max(DT.values())
print("số đầu", SO_DAU, TONG, "| DT max", round(DT_MAX, 2), "| xa nhất", XA, XA_VOM, "| mép ô", round(TUONG, 2), "| hai đầu gần nhất", round(GAN, 2), "| cột", round(COT_GAN, 2))

# ---- 5. Thủy lực
NB = ct["nha_bom"]["bien"]
NGAM = [(NB[1][0], 31800), (51000, 31800), (51000, YT), ONG_DUNG]
dai = lambda ds: LineString(ds).length / 1000


def h_can(dt):
    """Cột áp tại đầu để đạt cường độ trên diện tích thật của đầu đó, không dưới 0,05 MPa."""
    return max(H_DAU_MIN, (I_YC * dt * 60 / K_DAU) ** 2 * BAR)


def mang_tinh(mo, vom=()):
    """Mạng chỉ gồm đường tới các đầu mở. mo: {tầng: [đầu]}; gốc B là đầu đẩy bơm. Trả (ống, nút)."""
    ong = [("B", ("R", "T1"), TRONG[100], (5 + dai(NGAM) + 2 * (Z_BOM - Z_NGAM) + (Z_ONG - Z_BOM)) * CB)]
    nut = {"B": {"z": Z_BOM}, ("R", "T1"): {"z": Z_ONG}}
    cao = max(TANG.index(t) for t in [*mo, *(["T3"] if vom else [])])
    for a, c in zip(TANG[:cao], TANG[1:]):
        ong.append((("R", a), ("R", c), TRONG[100], (COT[c] - COT[a]) * CB))
        nut["R", c] = {"z": COT[c] + Z_ONG}
    for t in TANG:
        m, z0, co = MANG[t], COT[t] + Z_ONG, []
        for n in [*mo.get(t, []), *([VOM_GOC] if vom and t == "T3" else [])]:
            while n != ONG_DUNG and n not in co:
                co.append(n)
                n = m.cha[n]
        for n in co:
            a = m.cha[n]
            ong.append((("R", t) if a == ONG_DUNG else (t, a), (t, n), TRONG[dn_ong(t, n)], math.dist(a, n) / 1000 * CB))
            nut[t, n] = {"z": z0}
        for q in mo.get(t, []):
            zd = Z_DUOI if q in m.duoi_ong else Z_TAM
            ong.append(((t, q), ("dau", t, q), TRONG[25], abs(zd - Z_ONG) * CB))
            nut["dau", t, q] = {"z": COT[t] + zd, "K": K_DAU, "Hmin": h_can(DT.get((t, q), 0))}
    if vom:
        ong += [(("T3", VOM_GOC), "V0", TRONG[40], (math.dist(VOM_GOC, VOM_LEN) / 1000 + Z_VOM - COT["T3"] - Z_ONG) * CB),
                ("V0", "V1", TRONG[32], 1.65 * CB), ("V1", "V2", TRONG[32], 2.7 * CB)]
        nut.update({n: {"z": Z_VOM} for n in ("V0", "V1", "V2")})
        for i, q in enumerate(VOM):
            ong.append((f"V{1 + i // 2}", ("dau", "VOM", q), TRONG[25], 1.35 * CB))
            nut["dau", "VOM", q] = {"z": Z_VOM, "K": K_DAU, "Hmin": h_can(DT["VOM", q])}
    return ong, nut


def giai(mo, vom=(), them=0):
    """them: cộng thêm vào áp yêu cầu của mọi đầu, để dò trạng thái bơm giữ cột áp cao hơn mức cần."""
    ong, nut = mang_tinh(mo, vom)
    r = p.mang_cay("B", ong, {n: {**v, "Hmin": v["Hmin"] + them} if "Hmin" in v else v for n, v in nut.items()}, C_HW)
    r["H_bom"] = r["H_m"] + H_BAO + H_TANG
    return r


luoi = lambda xs, ys: [(x, y) for x in xs for y in ys]
QUANH = [W1, W2, N1, N2, S1, S2, E1, E2]
VUNG = {
    "A. Góc trục 1-A, tầng 3": ({"T3": luoi((2000, 6000), YS + YN[:2])}, ()),
    "B. Khu tra cứu 105, tầng 3": ({"T3": luoi((14000, 18000, 22000), YB) + [N1]}, ()),
    "C. Phòng 106, tầng 3": ({"T3": luoi(X106, YB) + [(34000, 14667)]}, ()),
    "D. Dưới vòm, quanh ô trống tầng 3": ({"T3": QUANH}, VOM),
    "E. Ô thông tầng, cháy ở sàn tầng 1": ({"T1": QUANH}, VOM),
    "F. Khu tra cứu tầng 2, kể cả đầu dưới ống khói": ({"T2": luoi((14000, 18000, 22000), YB) + [N1, (17150, 17333), (17150, 21333)]}, ()),
    "G. Gần ống đứng, tầng 1": ({"T1": luoi((46000, 42000), YS + YN[:2])}, ())}
KQ = {}
for n, (mo, vom) in VUNG.items():
    r = KQ[n] = giai(mo, vom)
    r["S"] = sum(DT.get((t, q), 0) for t, ds in mo.items() for q in ds) + sum(DT["VOM", q] for q in vom)
    r["n"] = sum(map(len, mo.values())) + len(vom)
BAT_LOI = max(KQ, key=lambda n: KQ[n]["H_bom"])
H_BOM = float(math.ceil(KQ[BAT_LOI]["H_bom"] + .5))
for n, (mo, vom) in VUNG.items():         # bơm giữ H_BOM: lưu lượng thật của từng vùng
    a, c = 0, 25
    for _ in range(12):
        g = (a + c) / 2
        rr = giai(mo, vom, g)
        a, c = (g, c) if rr["H_bom"] < H_BOM else (a, g)
    r = KQ[n]
    r["thuc"], r["P_max"] = rr, max(v["H"] for a_, v in rr["nut"].items() if a_[0] == "dau") / MPA
    print(n, "| H", round(r["H_bom"], 2), "| Q", r["Q_Ls"], "| đầu", r["n"], "| S", round(r["S"], 1), "| v", max(o["v"] for o in r["ong"]), "| ở H bơm: Q", rr["Q_Ls"], "v", max(o["v"] for o in rr["ong"]), "P đầu", round(r["P_max"], 3))
print("H bơm", H_BOM, BAT_LOI)

# ---- 6. Gộp đoạn nối tiếp cùng cỡ ở vùng bất lợi, đặt số nút; kiểm lại cường độ và cộng tay theo đường tới đầu xa
R0 = KQ[BAT_LOI]
DN_TRONG = {v: a for a, v in TRONG.items()}
con = {}
for o in R0["ong"]:
    con.setdefault(o["tu"], []).append(o)
TEN, DOAN = {"B": "B"}, []
TEN_DAU = {("dau", "T3", q): f"Đ{i}" for i, q in enumerate(QUANH, 1)} | {("dau", "VOM", q): f"Đ{i}" for i, q in enumerate(VOM, len(QUANH) + 1)}


def gop(a):
    for o in con.get(a, []):
        L, hh, n = o["L"], o["h"], o["den"]
        while len(con.get(n, [])) == 1 and con[n][0]["D"] == o["D"] and n not in TEN_DAU:
            L, hh, n = L + con[n][0]["L"], hh + con[n][0]["h"], con[n][0]["den"]
        TEN[n] = TEN_DAU.get(n) or str(sum(v.isdigit() for v in TEN.values()) + 1)
        DOAN.append((a, n, DN_TRONG[o["D"]], L / CB, o["Q"], o["v"], hh))
        gop(n)


gop("B")
DAU_TT = {TEN_DAU[n]: (R0["nut"][n]["H"], R0["nut"][n]["q"], DT[n[1], n[2]]) for n in TEN_DAU}
I_MIN = min(v["q"] / DT[n[1], n[2]] for r in KQ.values() for n, v in r["nut"].items() if n[0] == "dau" and n[1:] in DT)
XA_TL = min(TEN_DAU, key=lambda n: R0["nut"][n]["H"] - h_can(DT[n[1], n[2]]))
cha = {c: d for d in DOAN for c in [d[1]]}
n, H_ONG = XA_TL, 0
while n != "B":
    H_ONG, n = H_ONG + cha[n][6], cha[n][0]
Z_XA = {"T3": COT["T3"] + Z_TAM, "VOM": Z_VOM}[XA_TL[1]]
H_TAY = R0["nut"][XA_TL]["H"] + H_ONG + Z_XA - Z_BOM + H_BAO + H_TANG
Q_TK, Q_BOM = R0["Q_Ls"], math.ceil(max(r["thuc"]["Q_Ls"] for r in KQ.values()) * 2) / 2
V_TK, V_BOM = Q_TK * T_PH * .06, Q_BOM * T_PH * .06
V_MAX = max(o["v"] for r in KQ.values() for o in r["thuc"]["ong"])
P_DAU = max(r["P_max"] for r in KQ.values())
print("cường độ nhỏ nhất", round(I_MIN, 4), "| cộng tay", round(H_TAY, 2), "so với", round(R0["H_bom"], 2), "| đầu", TEN_DAU[XA_TL], "| Q, V", Q_BOM, V_BOM, round(V_TK, 1), "| v", V_MAX, "| đoạn", len(DOAN))
assert abs(H_TAY - R0["H_bom"]) < .1

# ================= MẶT BẰNG TẦNG 1
h = b.hinh("SP-T1")
F, O, S_, Z, D = "F-TEXT", "F-PIPE", "F-SPRK", "F-ZONE", "F-DIMS"
m = MANG["T1"]
# vùng tính toán, vùng không đặt đầu phun
VT = unary_union([O_DAU["T3", q].buffer(2) for q in QUANH] + [LO.buffer(2)])
h.da_giac(Z, VT.simplify(20))
h.tron(Z, tam_o, k.mai["trong"][0]["r"])
for i, (c, cao) in enumerate((("Ô TRỐNG SÀN", 2.2), ("TẦNG 2, 3", 2.2), (f"{len(VOM)} đầu dưới vòm +{so(Z_VOM, 3)}", 2))):
    h.chu(F, (tam_o[0], 12650 - 500 * i), c, cao)
kho = p.phong("T1", "106")
h.da_giac(Z, kho.buffer(-60))
h.chu(F, (34000, 20000), "KHO LƯU TRỮ", 2.5)
h.chu(F, (34000, 19450), "chữa cháy bằng khí, xem KH-T1", 2)
for x, y, c in ((2000, 20600, "buồng thang"), (6000, 20600, "WC"), (10000, 20600, "WC"), (45200, 19600, "buồng thang")):
    h.chu(F, (x, y), "không đặt đầu phun", 2)
    h.chu(F, (x, y - 420), f"({c}, 1.5.12)", 2)
# ống ngoài nhà
yB, TIEP = 29300, (52300, YT)
h.net(O, [(NGAM[1][0], yB), *NGAM[2:]])
h.net(O, (51000 - 130, yB - 350), (51000, yB - 700), (51000 + 130, yB - 350))
h.chu(F, (50700, yB - 150), "TỪ NHÀ BƠM", 2.5, "phai")
h.chu(F, (50700, yB - 650), f"sau cụm van báo động, chôn {so(Z_NGAM, 2)}", 2, "phai")
h.chu(F, (50850, 21000), f"DN100 chôn ngầm, L = {so(dai(NGAM))} m", 2.2, goc=90)
h.net(O, (51000, YT), (TIEP[0] - 150, YT))
h.khoi(O, "van-1-chieu", (51600, YT), goc=180, ty_le=.8)
h.khoi(O, "hong-tiep", TIEP, goc=90)
h.net(F, (52500, 7400), (52950, 6300))
h.chu(F, (53100, 6200), "HỌNG TIẾP NƯỚC", 2.2, "trai")
h.chu(F, (53100, 5650), "trụ đứng riêng, 2 x DN65", 2, "trai")
h.chu(F, (53100, 5200), "van một chiều trong hố", 2, "trai")
h.tron(Z, tam_o, R_MAN)
# ống trong nhà: gộp đoạn thẳng cùng cỡ, ghi DN mỗi đoạn
h.tron(O, ONG_DUNG, 110)
h.net(F, (47650, 7650), (48900, 9300), (52700, 9300))
h.chu(F, (53100, 9450), "ỐNG ĐỨNG SP1", 2.2, "trai")
h.chu(F, (53100, 8900), "DN100, lên tầng 3", 2, "trai")
huong = lambda a, c: (round((c[0] - a[0]) / math.dist(a, c), 2), round((c[1] - a[1]) / math.dist(a, c), 2))


def doan_ve(m):
    """[(DN, [điểm])] đoạn thẳng liền cùng cỡ, từ gốc ra."""
    ra, hang = [], [(ONG_DUNG, c) for c in m.con[ONG_DUNG]]
    while hang:
        a, n = hang.pop(0)
        ds, D_, g = [a, n], dn_ong(m.t, n), huong(a, n)
        while True:
            tiep = [c for c in m.con.get(n, []) if huong(n, c) == g and dn_ong(m.t, c) == D_]
            hang += [(n, c) for c in m.con.get(n, []) if c not in tiep]
            if not tiep:
                break
            n = tiep[0]
            ds.append(n)
        ra.append((D_, ds))
    return ra


DAI_DN = {}
for t in TANG:
    for D_, ds in doan_ve(MANG[t]):
        DAI_DN[D_] = DAI_DN.get(D_, 0) + dai([ds[0], ds[-1]])
        if t != "T1":
            continue
        h.net(O, ds[0], ds[-1])
        i = max(range(len(ds) - 1), key=lambda i: math.dist(ds[i], ds[i + 1]) - .01 * i)
        (x0, y0), (x1, y1) = ds[i], ds[i + 1]
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        if math.dist(ds[0], ds[-1]) < 1000 and D_ == 25:
            continue
        if x0 == x1:
            h.chu(F, (x - (190 if y1 - y0 > 1300 or y0 - y1 > 1300 else 360), y), f"DN{D_}", 2, goc=90)
        else:
            h.chu(F, (x, y - 240 if y == YT else y + 210), f"DN{D_}", 2)
b.tao_khoi("dau-duoi", [("c", (0, 0), 150), ("n", [(-130, 75), (130, 75), (0, -150)], True)])
for q in m.dau:
    h.khoi(S_, "dau-phun", q)
for q in m.duoi_ong:
    h.khoi(S_, "dau-duoi", q)
h.khoi(O, "van-chan", (47080, YT))
h.khoi(O, "cong-tac-dong", (46500, YT))
h.net(F, (46780, 7330), (47350, 2800), (52700, 2800))
h.chu(F, (53100, 2950), "VAN TẦNG DN80", 2.2, "trai")
h.chu(F, (53100, 2400), "+ công tắc dòng chảy", 2, "trai")
# van xả thử ở cuối nhánh xa nhất
h.net(O, (2000, 14667), (2000, 15250), (4600, 15250), (4600, 17050))
h.khoi(O, "van-chan", (4600, 17250), goc=90)
h.chu(F, (4400, 18050), "VAN XẢ THỬ", 2, "trai")
h.chu(F, (4400, 17680), "DN25, K80, xả vào WC", 2, "trai")
h.kt_ngang([0, *XN, 48000], -2300, -500, D)
h.kt_dung([0, *YS[::-1], *YN, 16000, *YB, 24000], -1500, -400, D)
h.ten_hinh((24000, -7400), lop=F)
y = -9300
h.chu(F, (-8000, y + 600), "KÝ HIỆU", 2.8, "trai")
for ve, chu in ((lambda q: h.khoi(S_, "dau-phun", q, chu_thich=True), f"Đầu phun hướng lên K{K_DAU}, DN15, 68 °C: {len(m.dau)}"),
                (lambda q: h.khoi(S_, "dau-duoi", q, chu_thich=True), f"Đầu phun hướng xuống dưới ống khói, +{so(Z_DUOI, 2)}: {len(m.duoi_ong)}"),
                (lambda q: h.net(O, (q[0] - 400, q[1]), (q[0] + 400, q[1])), f"Ống chữa cháy, treo +{so(Z_ONG, 3)}"),
                (lambda q: h.tron(O, q, 110), "Ống đứng DN100: 1"),
                (lambda q: h.khoi(O, "van-chan", q, chu_thich=True), "Van chặn: 2"),
                (lambda q: h.khoi(O, "van-1-chieu", q, chu_thich=True), "Van một chiều: 1"),
                (lambda q: h.khoi(O, "cong-tac-dong", q, chu_thich=True), "Công tắc dòng chảy: 1"),
                (lambda q: h.khoi(O, "hong-tiep", q, chu_thich=True), "Họng tiếp nước 2 x DN65: 1"),
                (lambda q: h.hcn(Z, q[0] - 350, q[1] - 150, q[0] + 350, q[1] + 150), "Vùng tính toán (tầng 3); kho không phun nước")):
    ve((-7500, y))
    h.chu(F, (-6800, y), chu, 2.2, "trai")
    y -= 680
h.bang("F-TABL", (7000, -8900), [66, 76, 92, 60], [
    ["NỘI DUNG", "SỐ TẠM PHẢI ĐẠT", "THIẾT KẾ", "CĂN CỨ"],
    ["Nhóm nguy cơ, cường độ", f"nhóm 1; ≥ {so(I_YC, 2)} L/s.m²", f"nhỏ nhất {so(I_MIN, 3)} L/s.m²", "TCVN 7336 (chưa có bản gốc)"],
    ["Diện tích tính toán", f"≥ {S_YC} m²", f"{so(R0['S'])} m², {R0['n']} đầu cùng mở", "TCVN 7336 (chưa có bản gốc)"],
    ["Khoảng cách đầu phun", f"≤ {B_MAX} m; tới mép ô ≤ {so(B_MAX / 2)} m", f"4,0 x (2,67 đến 2,9) m; mép ô {so(TUONG, 2)} m", "TCVN 7336 (chưa có bản gốc)"],
    ["Diện tích một đầu", f"≤ {A_MAX} m²", f"lớn nhất {so(DT_MAX, 2)} m²", "TCVN 7336 (chưa có bản gốc)"],
    ["Điểm xa đầu phun nhất", "trong cùng ô dầm", f"{so(max(XA, XA_VOM), 2)} m", "kiểm hình học"],
    ["Lưu lượng, thời gian", f"≥ {Q_MIN} L/s; {T_PH} min", f"{so(Q_BOM)} L/s; {so(V_BOM)} m³", "TCVN 7336 (chưa có bản gốc)"],
    ["Cột áp đầu đẩy bơm", f"vùng bất lợi: {so(R0['H_bom'], 2)} m", f"{so(H_BOM)} m", "tính, xem SP-SD"]], cao=6.5, lop_chu=F)
h.bang("F-TABL", (38000, -8900), [28, 36, 36, 62], [
    ["TẦNG", "SỐ ĐẦU", "VAN TẦNG", "GHI CHÚ"],
    ["Tầng 1", str(SO_DAU["T1"]), "1", f"có {len(MANG['T1'].duoi_ong)} đầu dưới ống khói"],
    ["Tầng 2", str(SO_DAU["T2"]), "1", "như tầng 1, thêm 9 đầu phòng 106"],
    ["Tầng 3", str(SO_DAU["T3"]), "1", f"không ống khói; thêm {len(VOM)} đầu vòm"],
    ["Cả nhà", str(TONG), str(len(TANG)), "1 cụm van báo động DN100"]], cao=6.5, lop_chu=F)
for i, c in enumerate(("Ống treo +3,400: dưới dầm (+3,500), trên ống khói của HK-T1 (đỉnh +3,250). Tấm hắt nước +3,900, cách trần 150.",
                       "Ống họng nước HN-T1 cũng treo +3,400 (y = 15 570): ống sprinkler hạ xuống +3,250 ở 5 chỗ cắt qua.",
                       "8 đầu quanh ô trống đặt ngoài màn ngăn khói R 3,7 m. Trụ cho xe lấy nước (H.2.19): dùng trụ của HN-T1.",
                       "Chiều cao kệ chưa có trong khung: phải soát để kệ không che đầu phun. Van xả cạn xem SP-SD.")):
    h.chu(F, (38000, -12650 - 450 * i), c, 2, "trai")

# ================= SƠ ĐỒ ĐỨNG (cao độ đúng tỷ lệ, chiều ngang ước lệ)
s = b.hinh("SP-SD")
P_ = "F-PUMP"
Yz = lambda z: 18600 + z * 1000
XR, XL, HO = 21500, 3200, (9600, 14200)
mai = k.cao_mai() / 1000
s.chu(F, (300, 33300), "SƠ ĐỒ ĐỨNG", 2.8, "trai")
s.net(Z, (XL, Yz(0)), (23200, Yz(0)))
for z in [COT[t] for t in TANG[1:]] + [mai]:
    s.net(Z, (XL, Yz(z)), (HO[0], Yz(z)))
    s.net(Z, (HO[1], Yz(z)), (23200, Yz(z)))
g, r_ = sum(HO) / 2, (HO[1] - HO[0]) / 2
s.net(Z, [(g - r_ * math.cos(math.pi * i / 24), Yz(mai + k.mai["vom"]["cao"] / 1000 * math.sin(math.pi * i / 24))) for i in range(25)])
for z in [0] + [COT[t] for t in TANG[1:]] + [mai]:
    s.cao_do((XL - 300, Yz(z)), z * 1000, D, -1)
# ống đứng, từng tầng
s.net(O, (XR, Yz(Z_NGAM)), (XR, Yz(COT["T3"] + Z_ONG)))
for t in TANG:
    yo, yd = Yz(COT[t] + Z_ONG), Yz(COT[t] + Z_TAM - .1)
    s.net(O, (XR, yo), (4300, yo))
    for x in (4900, 6700, 8500, 9300, 14500, 15400, 17000):
        s.net(O, (x, yo), (x, yd - 120))
        s.khoi(S_, "dau-phun", (x, yd), ty_le=.7)
    s.khoi(P_, "van-chan", (20300, yo))
    s.khoi(P_, "cong-tac-dong", (19000, yo))
    s.chu(F, (20300, yo + 280), "van tầng", 2)
    s.chu(F, (19550, yo - 480), "công tắc dòng chảy", 2, "phai")
    s.chu(F, (11900, yo - 330), f"DN80 đến DN50, +{so(COT[t] + Z_ONG, 3)}", 2)
    s.chu(F, (14700, yo - 1500), f"{k.tang[t]['ten'].upper()}: {SO_DAU[t]} ĐẦU", 2.5, "trai")
    s.net(O, (4300, yo), (4300, yo - 1500))
    s.khoi(P_, "van-chan", (4300, yo - 900), goc=90, ty_le=.8)
    s.khoi(P_, "ap-ke", (4300, yo + 120), ty_le=.8)
    s.chu(F, (4600, yo - 950), "van xả thử DN25, K80", 2, "trai")
    s.net(O, (19700, yo), (19700, yo - 990))
    s.khoi(P_, "van-chan", (19700, yo - 1150), goc=90, ty_le=.8)
    s.chu(F, (19950, yo - 1500), "xả cạn", 2, "trai")
# nhánh lên vòm
yo = Yz(COT["T3"] + Z_ONG)
s.net(O, (9300, yo), (10000, yo), (10000, Yz(Z_VOM) - 350), (13300, Yz(Z_VOM) - 350))
for x in (10500, 11400, 12300, 13200):
    s.net(O, (x, Yz(Z_VOM) - 350), (x, Yz(Z_VOM) - 110))
    s.khoi(S_, "dau-phun", (x, Yz(Z_VOM)), ty_le=.6)
s.chu(F, (11900, Yz(Z_VOM) - 750), f"DN40, {len(VOM)} đầu +{so(Z_VOM, 3)}", 2)
s.khoi(P_, "ap-ke", (XR, yo + 120))
s.chu(F, (XR + 250, yo + 300), "áp kế, van xả khí", 2, "trai")
s.chu(F, (XR - 200, Yz(6.1)), "SP1 - DN100", 2.2, goc=90)
# nhà bơm, cụm van báo động, hai họng ngoài nhà
NX = (24300, 30200)
s.hcn(Z, NX[0], Yz(Z_BOM), NX[1], Yz(3.1))
s.chu(F, (sum(NX) / 2, Yz(2.65)), "NHÀ BƠM, sàn -0,450", 2.2)
yb = Yz(.6)
s.khoi(P_, "bom", (29300, yb), goc=180)
s.net(O, (29000, yb), (25000, yb), (25000, Yz(Z_NGAM)), (XR, Yz(Z_NGAM)))
s.khoi(P_, "van-1-chieu", (28500, yb), goc=180, ty_le=.8)
s.khoi(P_, "van-chan", (27100, yb), ty_le=.8)
s.hcn(P_, 25600, yb - 300, 26500, yb + 300)
s.net(P_, (25600, yb - 300), (26500, yb + 300))
s.chu(F, (26050, yb + 950), "cụm van báo", 2)
s.chu(F, (26050, yb + 560), "động DN100", 2)
s.chu(F, (28700, yb + 950), f"{so(Q_BOM)} L/s", 2)
s.chu(F, (28700, yb + 560), f"{so(H_BOM)} m", 2)
s.chu(F, (24150, Yz(Z_NGAM) + 180), "DN100", 2)
s.net(O, (22900, Yz(Z_NGAM)), (22900, Yz(1.05)))
s.khoi(P_, "van-1-chieu", (22900, Yz(.35)), goc=-90, ty_le=.8)
s.khoi(P_, "hong-tiep", (22900, Yz(1.2)))
s.chu(F, (21800, Yz(2.05)), "họng tiếp nước", 2, "trai")
s.chu(F, (21800, Yz(1.65)), "2 x DN65", 2, "trai")
s.chu(F, (21500, Yz(-1.75)), "Trụ cho xe lấy nước (H.2.19): theo HN-T1, TB-SD phương án chính", 2)
s.net(O, (XR, Yz(.4)), (20300, Yz(.4)))
s.khoi(P_, "van-chan", (20800, Yz(.4)), ty_le=.8)
s.chu(F, (20200, Yz(.4)), "xả cạn DN50 ra ngoài nhà", 2, "phai")
s.ten_hinh((11500, 15900), lop=F)

# ================= VÙNG TÍNH TOÁN, số nút
ox, oy = 1000 - 16600, 2300 - 6300
T_ = lambda q: (q[0] + ox, q[1] + oy)
s.chu(F, (1000, 14250), f"VÙNG TÍNH TOÁN, TẦNG 3: {R0['n']} ĐẦU, {so(R0['S'])} m²", 2.5, "trai")
s.net(Z, [T_(q) for q in VT.simplify(40).exterior.coords])
s.tron(Z, T_(tam_o), k.mai["trong"][0]["r"])
t3 = {n for a in R0["ong"] for n in (a["tu"], a["den"]) if n[0] == "T3"}
for o in R0["ong"]:
    a, c = o["tu"], o["den"]
    if c[0] == "T3":
        xa_ = (31400, YT) if a[0] == "R" or a[1][0] > 31400 else a[1]
        if c[1][0] < 31400:
            s.net(O, T_(xa_), T_(c[1]))
V1_, V2_ = (tam_o[0] - 1350, tam_o[1]), (tam_o[0] + 1350, tam_o[1])
s.net(O, T_(VOM_GOC), T_(V2_))
for x in (V1_[0], V2_[0]):
    s.net(O, T_((x, tam_o[1] - 1350)), T_((x, tam_o[1] + 1350)))
for n in TEN_DAU:
    q = T_(n[2])
    s.khoi(S_, "dau-phun", q, ty_le=.8)
    d = (330, 300) if n[1] == "VOM" else (0, 430) if n[2] not in (S1, S2) else (420, 250)
    s.chu(F, (q[0] + d[0], q[1] + d[1]), TEN_DAU[n], 2)
DA_GHI = []
VI = {"V0": VOM_LEN, "V1": V1_, "V2": V2_}
for n, c in TEN.items():
    if c.isdigit():
        q = VI.get(n) or (n[1] if n[0] == "T3" else (31400, YT))
        q = T_((min(q[0], 31400), q[1]))
        s.tron(O, q, 60)
        u = next(u for d in ((-330, -330), (330, -330), (-330, 330), (330, 330)) for u in [(q[0] + d[0], q[1] + d[1])] if all(math.dist(u, v) > 480 for v in DA_GHI))
        DA_GHI.append(u)
        s.tron(F, u, 210)
        s.chu(F, u, c, 2)
s.chu(F, T_((30900, YT + 250)), "từ SP1", 2)

# ================= BẢNG
bx = 31500
s.chu(F, (bx, 33300), "SO SÁNH VÙNG TÍNH TOÁN", 2.8, "trai")
s.bang("F-TABL", (bx, 32900), [78, 26, 34, 40, 44, 54, 60], [
    ["VÙNG", "SỐ ĐẦU", "S (m²)", "Q CẦN (L/s)", "H CẦN (m)", f"Q KHI H = {so(H_BOM)} m", "ÁP ĐẦU LỚN NHẤT (MPa)"],
    *[[n, str(r["n"]), so(r["S"]), so(r["Q_Ls"], 2), so(r["H_bom"], 2), so(r["thuc"]["Q_Ls"], 2), so(r["P_max"], 3)] for n, r in KQ.items()]], cao=6.2, lop_chu=F)
y = 32900 - 620 * (len(KQ) + 1) - 800
s.chu(F, (bx, y), f"TÍNH ỐNG, VÙNG {BAT_LOI[0]} (Hazen-Williams, C = {C_HW})", 2.8, "trai")
s.chu(F, (bx + 17000, y), "ĐẦU PHUN TRONG VÙNG", 2.8, "trai")
y -= 400
s.bang("F-TABL", (bx, y), [28, 20, 24, 26, 26, 26], [["ĐOẠN", "DN", "L (m)", "Q (L/s)", "v (m/s)", "h (m)"],
    *[[f"{TEN[a]} - {TEN[c]}", str(D_), so(L, 2), so(q, 2), so(v, 2), so(hh, 2)] for a, c, D_, L, q, v, hh in DOAN]], cao=6.2, lop_chu=F)
bx2 = bx + 17000
s.bang("F-TABL", (bx2, y), [24, 30, 32, 34, 46], [["ĐẦU", "H (m)", "q (L/s)", "F (m²)", "q/F (L/s.m²)"],
    *[[n, so(a, 2), so(q, 3), so(f, 2), so(q / f, 3)] for n, (a, q, f) in DAU_TT.items()]], cao=6.2, lop_chu=F)
y -= 620 * (len(DAU_TT) + 1) + 800
s.chu(F, (bx2, y), "CỘT ÁP TẠI ĐẦU ĐẨY BƠM", 2.8, "trai")
s.bang("F-TABL", (bx2, y - 400), [118, 48], [["THÀNH PHẦN", "m CỘT NƯỚC"],
    [f"Áp tại đầu {TEN_DAU[XA_TL]}", so(R0["nut"][XA_TL]["H"], 2)],
    [f"Chênh cao +{so(Z_XA, 2)} đến {so(Z_BOM, 2)}", so(Z_XA - Z_BOM, 2)],
    ["Tổn thất đường ống, kể cả cục bộ 30%", so(H_ONG, 2)],
    ["Cụm van báo động (giả định)", so(H_BAO, 2)],
    ["Van tầng, công tắc dòng chảy (giả định)", so(H_TANG, 2)],
    ["Cộng", f"{so(H_TAY, 2)}, lấy {so(H_BOM)}"],
    [f"Q giao bơm = Q lớn nhất khi bơm giữ {so(H_BOM)} m", f"{so(Q_BOM)} L/s"],
    [f"Nước dự trữ {T_PH} min", f"{so(V_BOM)} m³"]], cao=6.2, lop_chu=F)
y -= 400 + 620 * 9 + 700
for i, c in enumerate(("GHI CHÚ",
                       f"1. Cường độ {so(I_YC, 2)} L/s.m², {S_YC} m², {T_PH} min là số tạm,",
                       "    chưa đối chiếu bản gốc TCVN 7336:2021.",
                       f"2. Mỗi vùng mở đủ đầu để S ≥ {S_YC} m² và Q ≥ {Q_MIN} L/s.",
                       "3. Vùng E: 8 đầu quanh ô trống tầng 1 và 4 đầu dưới vòm.",
                       "4. L chưa gồm cục bộ; h đã nhân 1,3. Đường kính trong của",
                       "    ống thép giả định: " + ", ".join(f"{a}/{so(v)}" for a, v in list(TRONG.items())[:4]) + ",",
                       "    " + ", ".join(f"{a}/{so(v)}" for a, v in list(TRONG.items())[4:]) + " mm.",
                       f"5. Áp nhỏ nhất tại đầu phun {so(H_DAU_MIN / MPA, 2)} MPa (giả định).")):
    s.chu(F, (bx2, y - 430 * i), c, 2.5 if i == 0 else 2, "trai")
# ký hiệu, ghi chú cạnh vùng tính
kx, y = 17500, 13600
s.chu(F, (kx, y), "KÝ HIỆU", 2.5, "trai")
for i, (lop, kh, c) in enumerate(((S_, "dau-phun", f"đầu phun K{K_DAU}"), (P_, "van-chan", "van chặn"), (P_, "van-1-chieu", "van một chiều"), (P_, "cong-tac-dong", "công tắc dòng chảy"),
                                  (P_, "ap-ke", "áp kế"), (P_, "bom", "bơm chữa cháy"), (P_, "hong-tiep", "họng 2 cửa DN65"))):
    s.khoi(lop, kh, (kx + 350, y - 700 - 650 * i), ty_le=.8, chu_thich=True)
    s.chu(F, (kx + 950, y - 700 - 650 * i), c, 2.2, "trai")
y -= 700 + 650 * 7 + 300
for i, c in enumerate(("VẬN HÀNH", "Đầu phun vỡ: tụt áp, bơm chữa cháy chạy;", "công tắc dòng chảy báo đúng tầng có cháy,", "bật loa, chuông, đèn.",
                       "Van tầng luôn mở, có giám sát đóng mở.", "Đầu dưới vòm: chọn nhiệt độ cao hơn đầu", "trong phòng vì nắng nung kính.",
                       "Tầng 1, 2: màn ngăn khói hạ xuống giữ nhiệt", "cho 8 đầu ở ngoài ô trống.")):
    s.chu(F, (kx, y - 450 * i), c, 2.5 if i == 0 else 2.2, "trai")

# ================= BẢN KHAI
V10, V73 = "QCVN 10:2025/BCA ", "TCVN 7336:2021"
R = lambda muc, can_cu, trich, can, tk, dat: {"muc": muc, "can_cu": can_cu, "trich": trich, "yeu_cau": can, "thiet_ke": tk, "dat": dat}
CHUA = "chưa có bản gốc"
V_HN = 3.25 * T_PH * .06
b.khai("sprinkler", [
    R("Mức bắt buộc", V10 + "Bảng A.1 mục 10", "báo cháy độc lập khi tổng diện tích sàn từ tổng diện tích sàn nhỏ 5 000 m2 trở lên", "bắt buộc khi cao PCCC ≥ 25 m hoặc tổng sàn ≥ 5 000 m²",
      f"{so(ct['chieu_cao_pccc_m'], 2)} m; {ct['dt_san_m2']} m²: không bắt buộc, làm theo yêu cầu chủ đầu tư", True),
    R("Khu vực không đặt đầu phun: vệ sinh", V10 + "1.5.12", "Khu vực có quy trình ướt, hồ bơi, phòng tắm, phòng rửa, phòng vệ sinh", "được miễn", "phòng 109, 110 ba tầng", True),
    R("Khu vực không đặt đầu phun: thang bộ", V10 + "1.5.12", "Cầu thang bộ, buồng thang bộ", "được miễn", "phòng 108, 111 ba tầng", True),
    R("Kho lưu trữ 106 tầng 1", V10 + "Bảng A.3 mục 5.1.2", "Từ 250 000 đơn vị trở lên vào diện tích vào diện tích", "chữa cháy tự động không phụ thuộc diện tích", "không phun nước; hệ khí do AI-02", not any(kho.contains(Point(q)) for q in MANG["T1"].dau)),
    R("Tiêu chuẩn thiết kế", V10 + "2.5.2", "Việc thiết kế, lắp đặt hệ thống chữa cháy tự động được quy định tại các", "theo TCVN 7336", "dùng số tạm trong khung, chưa có bản gốc để đối chiếu", None),
    R("Cường độ phun", V73, CHUA, f"số tạm ≥ {so(I_YC, 2)} L/s.m²", f"q/F nhỏ nhất trong {len(KQ)} vùng: {so(I_MIN, 3)} L/s.m²", None),
    R("Diện tích tính toán", V73, CHUA, f"số tạm ≥ {S_YC} m²", f"vùng {BAT_LOI[0]}: {so(R0['S'])} m², {R0['n']} đầu; các vùng khác từ {so(min(r['S'] for r in KQ.values()))} m²", None),
    R("Lưu lượng nhỏ nhất", V73, CHUA, f"số tạm ≥ {Q_MIN} L/s", f"từ {so(min(r['Q_Ls'] for r in KQ.values()), 2)} L/s; vùng bất lợi {so(Q_TK, 2)} L/s; giao bơm {so(Q_BOM)} L/s", None),
    R("Khoảng cách đầu phun", V73, CHUA, f"số tạm ≤ {B_MAX} m; tới mép ô ≤ {so(B_MAX / 2)} m", f"4,0 x (2,67 đến 2,9) m; mép ô {so(TUONG, 2)} m; hai đầu gần nhất {so(GAN, 2)} m; cách cột ≥ {so(COT_GAN, 2)} m", None),
    R("Diện tích bảo vệ một đầu", V73, CHUA, f"số tạm ≤ {A_MAX} m²", f"lớn nhất {so(DT_MAX, 2)} m²", None),
    R("Thời gian phun", V73, CHUA, f"số tạm {T_PH} min", f"{T_PH} min, {so(V_BOM)} m³", None),
    R("Tính đồng thời với họng nước", V10 + "H.2.1", "tính toán hoạt động đồng thời của họng nước và các hệ thống chữa cháy khác", "cộng lưu lượng", "giao bom-be dong_thoi = True", True),
    R("Thời gian họng nước", V10 + "H.2.9", "nước lấy bằng thời gian làm việc của hệ thống chữa cháy tự động", f"bằng thời gian sprinkler ({T_PH} min, số tạm)", f"họng nước phương án chính 60 min giảm còn {T_PH} min khi có sprinkler", None),
    R("Họng lấy nước từ trạm bơm", V10 + "H.2.19", "đến tối thiểu 01 họng lấy nước hai cửa loại DN65", "≥ 1 họng 2 cửa DN65, mặt ngoài tường, phía đường giao thông", "dùng trụ 2 cửa DN65 ở mặt Nam (31,2; -0,75) của hệ họng nước phương án chính, ống DN80 từ trạm bơm", True)],
    thong_so={"dem": {"dau-phun": len(m.dau), "dau-duoi": len(m.duoi_ong), "van-chan": 2, "van-1-chieu": 1, "cong-tac-dong": 1, "hong-tiep": 1},
              "tong_so_dau": TONG, "so_dau_tang": "/".join(str(SO_DAU[t]) for t in TANG), "K": K_DAU, "vung_bat_loi": BAT_LOI, "H_tinh_m": round(R0["H_bom"], 2), "Q_tinh_Ls": Q_TK,
              "v_max_ms": V_MAX, "P_dau_max_MPa": round(P_DAU, 3), "ong_nhanh_chinh_m": "; ".join(f"DN{a}: {DAI_DN[a]:.0f}" for a in sorted(DAI_DN))},
    giao={"bom-be": {"Q_Ls": Q_BOM, "H_m": H_BOM, "t_ph": T_PH, "dong_thoi": True, "ghi": "H tại đầu đẩy, từ sàn nhà bơm -0,450, đã gồm 5 m ống trong trạm và cụm van báo động; ống ra DN100"},
          "dien": {"P_kW": 0}, "lien_dong": [["công tắc dòng chảy", "loa, chuông, đèn"], ["tụt áp đường ống", "bơm chữa cháy"]]},
    can_quyet=[
        f"Nhóm nguy cơ. Đang lấy nhóm 1 (thư viện): Q {so(Q_BOM)} L/s, {T_PH} min, {so(V_BOM)} m³. Nếu khu kệ sách bị xếp nhóm 2, số nhớ theo SP 5.13130 (chưa đối chiếu) là 0,12 L/s.m², 120 m², ≥ 30 L/s, 60 min: bể sprinkler từ 108 m³, ống và bơm phải tính lại.",
        "Cần bản gốc TCVN 7336:2021 để chốt cường độ, diện tích, thời gian, khoảng cách, cách đặt tấm hắt nước, áp nhỏ nhất, tổn thất van. Chưa có thì mọi kết luận về sprinkler là tạm.",
        f"Ô thông tầng cao {so(Z_VOM)} m tới đầu dưới vòm: số tạm có thể không dùng được cho chỗ cao như vậy. Phương án đang vẽ: {len(VOM)} đầu dưới vòm, 8 đầu quanh ô trống mỗi tầng, nằm ngoài màn ngăn khói của phương án chính. Phương án khác: bỏ đồ cháy được dưới ô trống và bỏ đầu dưới vòm, H giảm còn khoảng {math.ceil(KQ['B. Khu tra cứu 105, tầng 3']['H_bom'])} m nhưng giữa ô thông tầng không có nước.",
        f"Lưu lượng giao bơm. Đang lấy {so(Q_BOM)} L/s là lưu lượng thật khi bơm giữ {so(H_BOM)} m và cháy ở vùng lợi áp; lấy đúng vùng bất lợi {so(Q_TK, 2)} L/s thì bể bớt {so(V_BOM - V_TK)} m³ nhưng có thể cạn trước {T_PH} min.",
        f"Trạm bơm, bể phương án chính chỉ tính cho họng nước (3,25 L/s). Phương án B cần {so(Q_BOM + 3.25, 2)} L/s ở 37,5 m (họng nước cần 37,5 m, sprinkler {so(H_BOM)} m) và {so(V_BOM + V_HN)} m³ khi họng nước chạy cùng {T_PH} min: phải thiết kế lại bom-be, dien.",
        "Phối hợp với phương án chính ở trần: ống khói (đỉnh +3,250) ở dưới, ống sprinkler +3,400 ở giữa, dầm +3,500 ở trên; khe hở chỉ 5 đến 10 cm. Nếu không thi công được thì hạ ống khói hoặc chừa lỗ qua dầm. HK-T1 còn đổi tuyến thì phải dời đầu dưới ống khói theo.",
        "Chiều cao kệ sách, ống điều hòa chưa có trong khung. Kệ cao gần trần hoặc ống gió khác ngoài ống khói che tia phun thì phải thêm đầu.",
        "Giếng thang máy chưa đặt đầu phun; 1.5.12 không nêu tên giếng thang, cần cơ quan duyệt xác nhận."])
