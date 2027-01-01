"""AI-01 (phương án B): sprinkler toàn nhà, hai đường cấp có van báo động, mỗi tầng một mạch vòng. SP-T1, SP-SD."""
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
Z_ONG, Z_TAM = 3.40, 3.90                 # tim ống: dưới dầm (+3,500), trên ống khói (đỉnh +3,250); tấm hắt nước
Z_DUOI, Z_VOM = 2.55, 14.0                # đầu dưới ống khói (đáy ống +2,650); đầu dưới vòm kính
Z_BOM, Z_NGAM, Z_BD = ct["nha_bom"]["cot_san"] / 1000, -1.1, 1.2
TRONG = {25: 27.3, 32: 36.0, 40: 41.9, 50: 53.1, 65: 68.9, 80: 80.9, 100: 105.3}  # đường kính trong, mm
CB, C_HW = 1.3, 120                       # cục bộ 30%
DN_VONG, DN_CAP, DN_NOI = 80, 100, 80
Q_CHUAN = 15                              # L/s: lưu lượng ứng với tổn thất giả định của cụm van
H_BAO, H_TANG = 3.0, 1.5                  # m ở Q_CHUAN: cụm van báo động; van tầng + van một chiều + công tắc dòng chảy
LTD_BAO = H_BAO / p.ton_that(Q_CHUAN, TRONG[DN_CAP], 1, C_HW)      # đổi ra chiều dài tương đương
LTD_TANG = H_TANG / p.ton_that(Q_CHUAN, TRONG[DN_NOI], 1, C_HW)
DAM = 300

# ---- 2. Ô giữa các dầm trục: mỗi ô tự có đầu phun, dầm sâu 550 dưới sàn che nước ô bên
KHU = {t: ["101", "102", "103", "104", "105", "106", "107"] for t in TANG}
KHU["T1"].remove("106")                   # kho lưu trữ: khí, AI-02
dam = unary_union([box(x - DAM / 2, -500, x + DAM / 2, 25000) for x in X.values()] + [box(-500, y - DAM / 2, 49000, y + DAM / 2) for y in Y.values()])
tam_o = (24000, 12000)
LO = Point(tam_o).buffer(k.mai["trong"][0]["r"], 64)
O_VUNG = {}
for t in TANG:
    sach = unary_union([p.phong(t, q).buffer(1) for q in KHU[t]]).difference(dam).difference(LO)
    O_VUNG[t] = [g for g in sach.geoms if g.area > 3e5]

# ---- 3. Vòng ống chính và đầu phun
XN = [2000 + 4000 * i for i in range(12)]
YS, YN, YB = [7050, 4150, 1350], [9333, 12000, 14667], [17333, 20000, 22667]
N1, N2, S1, S2 = [(x, y) for y in (15440, 8560) for x in (22000, 26000)]   # quanh ô trống, ngoài màn ngăn khói R 3,7 m
W1, W2, E1, E2 = [(x, y) for x in (19900, 28100) for y in (10670, 13330)]
VOM = [(tam_o[0] + a * 1350, tam_o[1] + c * 1350) for a in (-1, 1) for c in (-1, 1)]
VOM_GOC, VOM_LEN, R_MAN = (18000, 12000), (21000, 12000), 3700
X106, Y107 = [31000, 34000, 37000], (17300, 19700)
yS, yN, yB, xT, xD, xB1, xB2 = 2750, 13330, 16600, 2000, 46000, 18000, 28300
GOC_VONG = [(xD, yS), (xT, yS), (xT, yN), (xB1, yN), (xB1, yB), (xB2, yB), (xB2, yN), (xD, yN)]
VONG_L = LineString(GOC_VONG + GOC_VONG[:1])
Y_CAP = 7500
SP = {"SP1": (47600, Y_CAP), "SP2": (400, Y_CAP)}
NOI = {"SP1": (xD, Y_CAP), "SP2": (xT, Y_CAP)}
VAN_V = [(xD, 5600), (24000, yS), (xT, 5600), (xT, 8650), (15400, yN), (24000, yB), (32000, yN), (xD, 8650)]   # V1..V8
DOAN_TEN = [f"V{i + 1}-V{(i + 1) % 8 + 1}" for i in range(8)]


class Mang:
    """Một tầng: vòng (danh sách nút theo chu vi) và các nhánh cây treo vào vòng."""
    def __init__(s, t):
        s.t, s.cha, s.con, s.dau, s.duoi_ong, s.goc = t, {}, {}, [], [], set()

    def nhanh(s, *ds, dau=()):
        """Nhánh đi từ ds[0]; điểm đầu nằm trên vòng hoặc trên nhánh đã có."""
        if ds[0] not in s.cha:
            s.goc.add(ds[0])
        for a, c in zip(ds, ds[1:]):
            if s.cha.get(c, a) != a:
                raise ValueError(f"{c} có hai đường cấp")
            if c not in s.cha:
                s.cha[c] = a
                s.con.setdefault(a, []).append(c)
        s.dau += list(dau)

    def sau(s, n):
        return {n}.union(*(s.sau(c) for c in s.con.get(n, [])))

    def dong(s):
        """Xếp mọi nút nằm trên vòng theo chu vi, bắt đầu ở V1."""
        tren = set(GOC_VONG) | set(VAN_V) | set(NOI.values()) | s.goc | {q for q in s.dau if VONG_L.distance(Point(q)) < 1}
        assert all(VONG_L.distance(Point(q)) < 1 for q in tren)
        d0 = VONG_L.project(Point(VAN_V[0]))
        s.vong = sorted(tren, key=lambda q: (VONG_L.project(Point(q)) - d0) % VONG_L.length)
        s.canh, doan = [], -1              # (a, b, số đoạn giữa hai van)
        for a, c in zip(s.vong, s.vong[1:] + s.vong[:1]):
            doan += a in VAN_V
            s.canh.append((a, c, doan))


def lap(t):
    m, khoi, c3 = Mang(t), t != "T3", lambda x, ys: [(x, y) for y in ys]
    for x in XN:
        m.nhanh((x, yS), (x, 1350), dau=[(x, 1350)])
        if x in (xT, xD):                  # cột đầu nằm ngay trên vòng
            m.dau += c3(x, YS[:2] + YN[:2])
            m.nhanh((x, yN), (x, 14667), dau=[(x, 14667)])
            continue
        len_ = [4150] + ([5600] if khoi and x in (14000, 34000) else []) + [7050] + ([8560] if x in (22000, 26000) else [])
        m.nhanh((x, yS), *c3(x, len_), dau=c3(x, [y for y in len_ if y != 5600]))
        if x in (22000, 26000):
            m.nhanh((x, yB), (x, 15440), dau=[(x, 15440)])
            m.nhanh((x, yB), *c3(x, YB), dau=c3(x, YB))
            continue
        canh_o = x in (xB1, 30000)
        m.nhanh((x, yN), *c3(x, [12000] + ([10670] if canh_o else []) + ([9900] if khoi and canh_o else []) + [9333]), dau=c3(x, [12000, 9333]))
        if x == xB1:
            m.dau.append((x, 14667))
        else:
            m.nhanh((x, yN), *c3(x, ([13900] if khoi and x == 30000 else []) + [14667]), dau=[(x, 14667)])
    for g, q in (((xB1, 10670), W1), ((xB1, yN), W2), ((30000, 10670), E1), ((xB2, yN), E2)):
        m.nhanh(g, q, dau=[q])
    for x in (xB1, xB2):
        m.nhanh((x, yB), *c3(x, sorted(YB + ([17900, 21900] if khoi else []))), dau=c3(x, YB))
    m.nhanh((xB1, yB), (14000, yB), *c3(14000, YB), dau=c3(14000, YB))
    if t != "T1":
        m.nhanh((34000, 14667), (34000, yB), *c3(34000, YB), dau=c3(34000, YB))
        for x in (31000, 37000):
            m.nhanh((34000, yB), (x, yB), *c3(x, YB), dau=c3(x, YB))
    m.nhanh((42000, 14667), (42000, 17300), (42000, 18500), (42000, 19700), dau=c3(42000, Y107))
    for y in Y107:
        m.nhanh((42000, 18500), (39000, 18500), (39000, y), dau=[(39000, y)])
    if khoi:                               # đầu thêm dưới ống khói rộng từ 800 trở lên
        for g, *ds in [((x, 5600), (x + d, 5600), (x + d, 6400)) for x in (14000, 34000) for d in (-2000, 2000)] \
                + [((xB1, y), (17150, y)) for y in (9900, 13900, 17900, 21900)] \
                + [((30000, y), (29250, y)) for y in (9900, 13900)] + [((xB2, y), (29250, y)) for y in (17900, 21900)]:
            m.nhanh(g, *ds)
            m.duoi_ong.append(ds[-1])
    m.dong()
    assert len(set(m.dau)) == len(m.dau)
    return m


MANG = {t: lap(t) for t in TANG}


def dn_ong(t, n):
    """DN đoạn nhánh cấp cho nút n, theo số đầu phía sau."""
    s = MANG[t].sau(n)
    c = len(s & {*MANG[t].dau, *MANG[t].duoi_ong}) + (len(VOM) if t == "T3" and VOM_GOC in s else 0)
    return next(D for a, D in ((1, 25), (3, 32), (5, 40), (10, 50), (99, 65)) if c <= a)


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

# ---- 5. Thủy lực mạch vòng: gốc B là ống góp đẩy của trạm bơm, hai đường cấp SP1, SP2
NB = ct["nha_bom"]["bien"]
Y_VAO = 6900                               # ống ngầm vào hộp van báo động, rồi sang ống đứng
NGAM = {"SP1": [(NB[1][0], 31800), (51000, 31800), (51000, Y_VAO), (47600, Y_VAO)],
        "SP2": [(NB[0][0], 31800), (41500, 31800), (41500, 28500), (-2500, 28500), (-2500, Y_VAO), (400, Y_VAO)]}
dai = lambda ds: LineString(ds).length / 1000


def h_can(dt):
    """Cột áp tại đầu để đạt cường độ trên diện tích thật của đầu đó, không dưới 0,05 MPa."""
    return max(H_DAU_MIN, (I_YC * dt * 60 / K_DAU) ** 2 * BAR)


def mang_tinh(mo, vom=(), mat=(), vong=DN_VONG):
    """mo: {tầng: [đầu mở]}. mat: 'SP1', 'SP2' hoặc (tầng, số đoạn vòng) bị cô lập; đầu thuộc đoạn đó mất nước, bỏ ra.
    Van một chiều ở mỗi điểm nối tầng: tầng không có đầu mở thì không có dòng chảy. Trả (ống, nút, số đầu mất nước)."""
    ong, nut, mat_dau = [], {"B": {"z": Z_BOM}}, 0
    tg = [t for t in TANG if mo.get(t) or (vom and t == "T3")]
    for s in (q for q in SP if q not in mat):
        ong.append(("B", (s, "T1"), TRONG[DN_CAP], (5 + dai(NGAM[s]) + .6 + 2 * (Z_BOM - Z_NGAM) + Z_ONG - Z_BOM) * CB + LTD_BAO, s))
        nut[s, "T1"] = {"z": Z_ONG}
        for a, c in zip(TANG[:TANG.index(tg[-1])], TANG[1:]):
            ong.append(((s, a), (s, c), TRONG[DN_CAP], (COT[c] - COT[a]) * CB, f"{s} {a}-{c}"))
            nut[s, c] = {"z": COT[c] + Z_ONG}
    for t in tg:
        m, z0, co = MANG[t], COT[t] + Z_ONG, []
        canh = [c for c in m.canh if (t, c[2]) not in mat]
        song = {n for a, c, _ in canh for n in (a, c)}
        for a, c, _ in canh:
            ong.append(((t, a), (t, c), TRONG[vong], math.dist(a, c) / 1000 * CB, f"{t} vòng {a}-{c}"))
            nut[t, a] = nut[t, c] = {"z": z0}
        for s in (q for q in SP if q not in mat and NOI[q] in song):
            ong.append(((s, t), (t, NOI[s]), TRONG[DN_NOI], math.dist(SP[s], NOI[s]) / 1000 * CB + LTD_TANG, f"{s}/{t}"))

        def duong(n):
            ds = []
            while n in m.cha:
                ds.append(n)
                n = m.cha[n]
            return ds if n in song else None
        co_vom = vom and t == "T3" and duong(VOM_GOC) is not None
        mat_dau += len(VOM) if vom and t == "T3" and not co_vom else 0
        for n in [*mo.get(t, []), *([VOM_GOC] if co_vom else [])]:
            if (ds := duong(n)) is None:
                mat_dau += 1
                continue
            co += [q for q in ds if q not in co]
            if n in mo.get(t, []):
                zd = Z_DUOI if n in m.duoi_ong else Z_TAM
                ong.append(((t, n), ("dau", t, n), TRONG[25], abs(zd - Z_ONG) * CB, f"dau {t}{n}"))
                nut["dau", t, n] = {"z": COT[t] + zd, "K": K_DAU, "Hmin": h_can(DT.get((t, n), 0))}
        for n in co:
            ong.append(((t, m.cha[n]), (t, n), TRONG[dn_ong(t, n)], math.dist(m.cha[n], n) / 1000 * CB, f"{t} {m.cha[n]}-{n}"))
            nut[t, n] = {"z": z0}
        if co_vom:
            ong += [(("T3", VOM_GOC), "V0", TRONG[40], (math.dist(VOM_GOC, VOM_LEN) / 1000 + Z_VOM - z0) * CB, "lên vòm"),
                    ("V0", "V1", TRONG[32], 1.65 * CB, "vòm 1"), ("V1", "V2", TRONG[32], 2.7 * CB, "vòm 2")]
            nut.update({n: {"z": Z_VOM} for n in ("V0", "V1", "V2")})
            for i, q in enumerate(VOM):
                ong.append((f"V{1 + i // 2}", ("dau", "VOM", q), TRONG[25], 1.35 * CB, f"dau vom{q}"))
                nut["dau", "VOM", q] = {"z": Z_VOM, "K": K_DAU, "Hmin": h_can(DT["VOM", q])}
    return ong, nut, mat_dau


chuoi = lambda ong, nut: ([(str(a), str(c), *r) for a, c, *r in ong], {str(n): v for n, v in nut.items()})   # p.mang_vong cần tên chuỗi


def giai(mo, vom=(), mat=(), vong=DN_VONG):
    ong, nut, md = mang_tinh(mo, vom, mat, vong)
    r = p.ap_can_vong(*chuoi(ong, nut), ["B"], C_HW)
    r["mat_dau"] = md
    return r


luoi = lambda xs, ys: [(x, y) for x in xs for y in ys]
QUANH = [W1, W2, N1, N2, S1, S2, E1, E2]
VUNG = {
    "A. Góc trục 1-A, tầng 3": ({"T3": luoi((2000, 6000), YS + YN[:2]) + [(2000, 14667)]}, ()),
    "B. Góc trục 7-A, tầng 3": ({"T3": luoi((46000, 42000), YS + YN[:2]) + [(46000, 14667)]}, ()),
    "C. Khu tra cứu 105, tầng 3": ({"T3": luoi((14000, 18000, 22000), YB) + [N1]}, ()),
    "D. Phòng 106, tầng 3": ({"T3": luoi(X106, YB) + [(34000, 14667)]}, ()),
    "E. Dưới vòm, quanh ô trống tầng 3": ({"T3": QUANH}, VOM),
    "F. Ô thông tầng, cháy ở sàn tầng 1": ({"T1": QUANH}, VOM),
    "G. Khu tra cứu tầng 2, cả đầu dưới ống khói": ({"T2": luoi((14000, 18000, 22000), YB) + [N1, (17150, 17900), (17150, 21900)]}, ()),
    "H. Gần ống đứng SP1, tầng 1": ({"T1": luoi((46000, 42000), YS + YN[:2]) + [(46000, 14667)]}, ())}
TT = ["Đủ ống", "Mất SP1", "Mất SP2", "Hỏng đoạn vòng xấu nhất"]
KQ = {}
for n, (mo, vom) in VUNG.items():
    kq = KQ[n] = {"Đủ ống": giai(mo, vom), "Mất SP1": giai(mo, vom, ["SP1"]), "Mất SP2": giai(mo, vom, ["SP2"])}
    hong = {(t, d): giai(mo, vom, [(t, d)]) for t in TANG if t in mo or (vom and t == "T3") for d in range(8)}
    xau = max(hong, key=lambda a: hong[a]["H_m"])
    kq["Hỏng đoạn vòng xấu nhất"], kq["xau"], kq["hong"] = hong[xau], xau, hong
    kq["S"] = sum(DT.get((t, q), 0) for t, ds in mo.items() for q in ds) + sum(DT["VOM", q] for q in vom)
    kq["n"] = sum(map(len, mo.values())) + len(vom)
    print(n, kq["n"], round(kq["S"], 1), {a: (kq[a]["H_m"], kq[a]["Q_Ls"]) for a in TT}, "xấu:", xau[0], DOAN_TEN[xau[1]], "mất đầu", hong[xau]["mat_dau"],
          "| chia", [o["Q"] for o in kq["Đủ ống"]["ong"] if o["ten"] in SP], "| v", max(o["v"] for a in TT for o in kq[a]["ong"]))
BL = max(KQ, key=lambda n: max(KQ[n][a]["H_m"] for a in TT))      # vùng bất lợi
MO_BL, VOM_BL = VUNG[BL]
R_DU, R_XAU, XAU = KQ[BL]["Đủ ống"], KQ[BL][TT[3]], KQ[BL]["xau"]
TT_XAU = max(TT, key=lambda a: KQ[BL][a]["H_m"])
H_XAU = KQ[BL][TT_XAU]["H_m"]
H_BOM = float(math.ceil(H_XAU + .5))
for n, (mo, vom) in VUNG.items():          # đủ ống, bơm giữ H_BOM: lưu lượng thật
    ong, nut, _ = mang_tinh(mo, vom)
    KQ[n]["thuc"] = r = p.mang_vong_K(*chuoi(ong, nut), {"B": H_BOM}, C_HW)
    KQ[n]["P_max"] = max(r["ap_tho"][a] for a in r["q"]) / MPA
    KQ[n]["v"] = max(o["v"] for a in ("thuc", *TT) for o in (r if a == "thuc" else KQ[n][a])["ong"])
    assert all(o["Q"] > 0 for o in r["ong"] if "/" in o["ten"]), n  # không dòng ngược qua van một chiều tầng
Q_CAN = max(KQ[n][a]["Q_Ls"] for n in KQ for a in TT)               # lớn nhất mà một vùng cần, mọi trạng thái
Q_BOM = math.ceil(max(r["thuc"]["Q_Ls"] for r in KQ.values()) * 2) / 2
V_CAN, V_BOM = Q_CAN * T_PH * .06, Q_BOM * T_PH * .06
V_MAX, P_DAU = max(r["v"] for r in KQ.values()), max(r["P_max"] for r in KQ.values())
CO_VONG = {d: [giai(MO_BL, VOM_BL, m_, d)["H_m"] for m_ in ((), ["SP1"], ["SP2"], [XAU])] for d in (65, 100)} | {DN_VONG: [KQ[BL][a]["H_m"] for a in TT]}

# kiểm chéo: (1) trạng thái xấu nhất thành mạng cây, giải lại bằng p.mang_cay; (2) đủ ống: đi vòng hai phía về cùng một nút
ong, nut, _ = mang_tinh(MO_BL, VOM_BL, [XAU])
ke, cay, hang = {}, [], ["B"]
for o in ong:
    ke.setdefault(o[0], []).append((o[1], o))
    ke.setdefault(o[1], []).append((o[0], o))
qua, xong = {"B"}, set()
while hang:
    a = hang.pop()
    for c, o in ke.get(a, []):
        if o[4] not in xong:
            assert c not in qua, "trạng thái xấu nhất vẫn còn vòng"
            xong.add(o[4])
            qua.add(c)
            cay.append((a, c, o[2], o[3]))
            hang.append(c)
H_CAY = p.mang_cay("B", cay, nut, C_HW)["H_m"]


def cong_duong(r, ten_sp, t, dich):
    """Cộng tổn thất từ B qua một đường cấp, đi trên vòng tới nút đích, phía không qua đường kia."""
    m, h = MANG[t], {frozenset((o["tu"], o["den"])): (o["h"], o["tu"]) for o in r["ong"]}
    v = m.vong
    i, j, kia = v.index(NOI[ten_sp]), v.index(dich), v.index(NOI["SP2" if ten_sp == "SP1" else "SP1"])
    for buoc in (1, -1):
        ds, n = [i], i
        while n != j:
            n = (n + buoc) % len(v)
            ds.append(n)
        if kia not in ds:
            break
    nut_ = ["B"] + [str((ten_sp, a)) for a in TANG[:TANG.index(t) + 1]] + [str((t, v[n])) for n in ds]
    return sum(h[frozenset(c)][0] * (1 if h[frozenset(c)][1] == c[0] else -1) for c in zip(nut_, nut_[1:]))


KHEP = [cong_duong(R_DU, s, "T3", (22000, yB)) for s in SP]
I_MIN = min(kq[a]["q"][str(("dau", *k_))] / DT[k_] for kq in KQ.values() for a in TT for k_ in DT if str(("dau", *k_)) in kq[a]["q"])
# một đầu mở: đường cấp nhận phần lớn hơn có đủ để báo không
MOT = []
for t in TANG:
    for q in MANG[t].dau + MANG[t].duoi_ong:
        ong, nut, _ = mang_tinh({t: [q]})
        r = p.mang_vong_K(*chuoi(ong, nut), {"B": H_BOM}, C_HW)
        d = [o["Q"] for o in r["ong"] if o["ten"] in SP]
        MOT.append((max(d) * 60, r["Q_Ls"] * 60, t, q))
MOT_MIN = min(MOT)
print("bất lợi", BL, TT_XAU, XAU, H_XAU, "→", H_BOM, "| mang_cay", H_CAY, "| khép vòng", [round(x, 2) for x in KHEP], "| q/F min", round(I_MIN, 4), "| Q cần", Q_CAN, "giao", Q_BOM, V_BOM, "| v", V_MAX, "P", round(P_DAU, 3))
print("Q ở H bơm", {n[:1]: r["thuc"]["Q_Ls"] for n, r in KQ.items()}, "| cỡ vòng", CO_VONG, "| một đầu mở, L/ph", MOT_MIN)
assert abs(H_CAY - KQ[BL][TT[3]]["H_m"]) < .1 and abs(KHEP[0] - KHEP[1]) < .03 and I_MIN >= I_YC

# ================= MẶT BẰNG TẦNG 1
h = b.hinh("SP-T1")
F, O, S_, Z, D, P_ = "F-TEXT", "F-PIPE", "F-SPRK", "F-ZONE", "F-DIMS", "F-PUMP"
m = MANG["T1"]
b.tao_khoi("dau-duoi", [("c", (0, 0), 150), ("n", [(-130, 75), (130, 75), (0, -150)], True)])
b.tao_khoi("van-bao-dong", [("n", [(-220, -160), (220, -160), (220, 160), (-220, 160)], True), ("n", [(-220, -160), (220, 160)], False), ("c", (0, 0), 90)])
MAU_ONG = "#1e7be0"


def day(hh, lop, ds, w=90):
    """Ống chính nét đậm: tô dải rộng w dọc đường gấp khúc."""
    for (x0, y0), (x1, y1) in zip(ds, ds[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        u, v = (x1 - x0) / L * w / 2, (y1 - y0) / L * w / 2
        hh.to(lop, [(x0 - u - v, y0 - v + u), (x1 + u - v, y1 + v + u), (x1 + u + v, y1 + v - u), (x0 - u + v, y0 - v - u)], "SOLID", MAU_ONG)
    hh.net(lop, ds)


t_bl = XAU[0]
VT = unary_union([O_DAU[t_bl, q].buffer(2) for q in MO_BL[t_bl]] + ([LO.buffer(2)] if VOM_BL else []))
h.da_giac(Z, VT.simplify(20))
h.tron(Z, tam_o, k.mai["trong"][0]["r"])
h.tron(Z, tam_o, R_MAN)
for i, (c, cao) in enumerate((("Ô TRỐNG SÀN", 2.2), ("TẦNG 2, 3", 2.2), (f"{len(VOM)} đầu dưới vòm +{so(Z_VOM, 3)}", 2))):
    h.chu(F, (tam_o[0], 12650 - 500 * i), c, cao)
kho = p.phong("T1", "106")
h.da_giac(Z, kho.buffer(-60))
h.chu(F, (34000, 20000), "KHO LƯU TRỮ", 2.5)
h.chu(F, (34000, 19450), "chữa cháy bằng khí, xem KH-T1", 2)
for x, y, c in ((2000, 20600, "buồng thang"), (6000, 20600, "WC"), (10000, 20600, "WC"), (45200, 19600, "buồng thang")):
    h.chu(F, (x, y), "không đặt đầu phun", 2)
    h.chu(F, (x, y - 420), f"({c}, 1.5.12)", 2)
# hai đường cấp ngầm, tách nhau
for s_ in SP:
    ds = NGAM[s_]
    h.net(O, ds if s_ == "SP2" and max(y for _, y in ds) < 29900 else [(ds[1][0], 29500), *ds[2:]])
    x = ds[1][0]
    h.net(O, (x - 130, 29350), (x, 29000), (x + 130, 29350))
    h.chu(F, (x - 300, 29400), f"{s_}: TỪ ỐNG GÓP TRẠM BƠM, {'PHÍA TÂY' if s_ == 'SP2' else 'PHÍA ĐÔNG'}", 2.2, "phai")
h.chu(F, (50850, 21000), f"SP1 - DN100 chôn ngầm {so(Z_NGAM, 2)}, L = {so(dai(NGAM['SP1']))} m", 2.2, goc=90)
h.chu(F, (20000, 28700), f"SP2 - DN100 chôn ngầm {so(Z_NGAM, 2)}, L = {so(dai(NGAM['SP2']))} m, tách hẳn tuyến SP1", 2.2)
h.chu(F, (-2650, 15000), "SP2 - DN100", 2.2, goc=90)
# hộp van báo động, ống đứng, điểm nối vào vòng
VT_VAN = {"van-chan": 2 + 2 + len(VAN_V) + 2, "van-1-chieu": 4, "cong-tac-dong": 2, "van-bao-dong": 2, "hong-tiep": 2}
for s_, d in (("SP1", -1), ("SP2", 1)):
    (xr, yr), (xv, yv) = SP[s_], NOI[s_]
    x0, x1 = (47130, 47780) if d < 0 else (120, 870)
    h.hcn(Z, x0, 6250, x1, 7700)
    h.net(O, (xr, Y_VAO), (xr, yr))
    h.khoi(O, "van-bao-dong", (xr, 6900), ty_le=.8)
    h.tron(O, (xr, yr), 110)
    day(h, O, [(xr, yr), (xv, yv)], 60)
    for ten, dx, g in (("van-chan", 480, 0), ("van-1-chieu", 830, 180 if d < 0 else 0), ("cong-tac-dong", 1200, 0)):
        h.khoi(O, ten, (xr + d * dx, yr), goc=g, ty_le=.7)
h.khoi(O, "van-chan", (48700, Y_VAO), ty_le=.8)
h.khoi(O, "van-chan", (-900, Y_VAO), ty_le=.8)
# họng tiếp nước, nối sau van báo động
h.net(O, (49500 - 150, Y_CAP), SP["SP1"])
h.khoi(O, "van-1-chieu", (48700, Y_CAP), goc=180, ty_le=.8)
h.khoi(O, "hong-tiep", (49500, Y_CAP), goc=90)
h.net(O, (-1500, Y_CAP), SP["SP2"])
h.khoi(O, "van-1-chieu", (-900, Y_CAP), ty_le=.8)
h.khoi(O, "hong-tiep", (-1650, Y_CAP), goc=90)
# vòng và nhánh
day(h, O, GOC_VONG + GOC_VONG[:1])
huong = lambda a, c: (round((c[0] - a[0]) / math.dist(a, c), 2), round((c[1] - a[1]) / math.dist(a, c), 2))


def doan_ve(m):
    """[(DN, [điểm])]: đoạn nhánh thẳng liền cùng cỡ, từ vòng ra."""
    ra, hang = [], [(g, c) for g in sorted(m.goc) for c in m.con[g]]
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


DAI_DN = {DN_CAP: sum(dai(v) for v in NGAM.values()) + 2 * (COT["T3"] + Z_ONG - Z_NGAM), DN_VONG: len(TANG) * (VONG_L.length / 1000 + 3.2)}
for t in TANG:
    for D_, ds in doan_ve(MANG[t]):
        L_ = math.dist(ds[0], ds[-1])
        DAI_DN[D_] = DAI_DN.get(D_, 0) + L_ / 1000
        if t != "T1":
            continue
        h.net(O, ds[0], ds[-1])
        i = max(range(len(ds) - 1), key=lambda i: math.dist(ds[i], ds[i + 1]) - .01 * i)
        (x0, y0), (x1, y1) = ds[i], ds[i + 1]
        if L_ < 1000 and D_ == 25:
            continue
        if x0 == x1:
            h.chu(F, ((x0 - (190 if abs(y1 - y0) > 1250 else 360)), (y0 + y1) / 2), f"DN{D_}", 2, goc=90)
        else:
            h.chu(F, ((x0 + x1) / 2, y0 + 210), f"DN{D_}", 2)
for x, y, g in ((12000, yS - 260, 0), (36000, yS - 260, 0), (8000, yN + 260, 0), (36000, yN + 260, 0), (20200, yB + 260, 0), (xT - 260, 11000, 90), (xD + 260, 11000, 90)):
    h.chu(F, (x, y), f"VÒNG DN{DN_VONG}", 2.2, goc=g)
for i, (x, y) in enumerate(VAN_V, 1):
    dung = x in (xT, xD)
    h.khoi(O, "van-chan", (x, y), goc=90 if dung else 0)
    h.chu(F, (x - 420 if x == xT else x + 420 if dung else x, y if dung else y + 330), f"V{i}", 2.2)
for q in m.dau:
    h.khoi(S_, "dau-phun", q)
for q in m.duoi_ong:
    h.khoi(S_, "dau-duoi", q)
# xả súc rửa DN50 và xả thử ở điểm xa hai đường cấp nhất
XAX = 23300
h.net(O, (XAX, yB), (XAX, 24700))
h.khoi(O, "van-chan", (XAX, 22300), goc=90)
h.net(O, (XAX, 21300), (XAX + 700, 21300), (XAX + 700, 23000), (XAX, 23000))
h.khoi(O, "van-chan", (XAX + 700, 22300), goc=90, ty_le=.8)
h.net(O, (XAX - 120, 24450), (XAX, 24700), (XAX + 120, 24450))
h.chu(F, (XAX, 25500), "XẢ SÚC RỬA VÒNG DN50, kèm VAN XẢ THỬ DN25 (K80)", 2.2)
h.chu(F, (XAX, 25000), "ở điểm vòng xa cả hai đường cấp, xả ra ngoài nhà", 2)
# chú dẫn
for ds, c in (([(47450, 7720), (48300, 10150), (52700, 10150)], ("HỘP VAN SP1", "van chặn giám sát, van báo", "động DN100, áp kế, xả thử,", "xả cạn; ống đứng DN100")),
              ([(49650, 7400), (50000, 5300), (52700, 5300)], ("HỌNG TIẾP NƯỚC 1", "trụ đứng riêng, 2 x DN65,", "sau van báo động")),
              ([(46420, 7350), (47000, 2200), (52700, 2200)], ("NỐI VÒNG, mỗi tầng 2 chỗ", "van tầng giám sát, van một", "chiều, công tắc dòng chảy"))):
    h.net(F, ds)
    for i, c_ in enumerate(c):
        h.chu(F, (52850, ds[-1][1] + 120 - 470 * i), c_, 2.2 if i == 0 else 2, "trai")
for ds, c in (([(200, 6240), (-3000, 4700)], ("HỘP VAN SP2", "như hộp van SP1,", "gần quầy thủ thư")),
              ([(-1800, 7650), (-3000, 9700)], ("HỌNG TIẾP", "NƯỚC 2", "2 x DN65"))):
    h.net(F, ds)
    for i, c_ in enumerate(c):
        h.chu(F, (-3100, ds[-1][1] + 120 - 470 * i), c_, 2.2 if "x" not in c_ and i < 2 and c_.isupper() or i == 0 else 2, "phai")
h.kt_ngang([0, *XN, 48000], -2300, -500, D)
h.kt_dung([0, *YS[::-1], *YN, 16000, *YB, 24000], -7700, -7100, D)
h.ten_hinh((24000, -7400), lop=F)
y = -9300
h.chu(F, (-8000, y + 600), "KÝ HIỆU", 2.8, "trai")
KH = [(lambda q: h.khoi(S_, "dau-phun", q, chu_thich=True), f"Đầu phun hướng lên K{K_DAU}, DN15, 68 °C: {len(m.dau)}"),
      (lambda q: h.khoi(S_, "dau-duoi", q, chu_thich=True), f"Đầu hướng xuống dưới ống khói, +{so(Z_DUOI, 2)}: {len(m.duoi_ong)}"),
      (lambda q: day(h, O, [(q[0] - 400, q[1]), (q[0] + 400, q[1])]), f"Vòng ống chính DN{DN_VONG}, +{so(Z_ONG, 3)}"),
      (lambda q: h.net(O, (q[0] - 400, q[1]), (q[0] + 400, q[1])), "Nhánh treo vào vòng; đường cấp ngầm"),
      (lambda q: h.khoi(O, "van-bao-dong", q, chu_thich=True), f"Van báo động DN100: {VT_VAN['van-bao-dong']}"),
      (lambda q: h.khoi(O, "van-chan", q, chu_thich=True), f"Van chặn (V1 đến V8: chia đoạn vòng): {VT_VAN['van-chan']}"),
      (lambda q: h.khoi(O, "van-1-chieu", q, chu_thich=True), f"Van một chiều: {VT_VAN['van-1-chieu']}"),
      (lambda q: h.khoi(O, "cong-tac-dong", q, chu_thich=True), f"Công tắc dòng chảy: {VT_VAN['cong-tac-dong']}"),
      (lambda q: h.khoi(O, "hong-tiep", q, chu_thich=True), f"Họng tiếp nước 2 x DN65: {VT_VAN['hong-tiep']}"),
      (lambda q: h.hcn(Z, q[0] - 350, q[1] - 150, q[0] + 350, q[1] + 150), "Vùng tính toán (tầng 3); hộp van; kho")]
for ve, chu in KH:
    ve((-7500, y))
    h.chu(F, (-6800, y), chu, 2.2, "trai")
    y -= 640
GOC_TC = "TCVN 7336 (chưa có bản gốc)"
h.bang("F-TABL", (7000, -8900), [66, 84, 92, 60], [
    ["NỘI DUNG", "PHẢI ĐẠT", "THIẾT KẾ", "CĂN CỨ"],
    ["Đường cấp", "2 đường, mất 1 vẫn đủ 100%", "SP1, SP2; mỗi đường 1 van báo động", "QCVN 10 H.1.4.1; người dùng"],
    ["Ống chính", "mạch vòng, chia đoạn bằng van", f"3 vòng DN{DN_VONG}, mỗi vòng {len(VAN_V)} van", "yêu cầu của người dùng"],
    ["Nhóm nguy cơ, cường độ", f"nhóm 1; ≥ {so(I_YC, 2)} L/s.m² (số tạm)", f"nhỏ nhất {so(I_MIN, 3)} L/s.m²", GOC_TC],
    ["Diện tích tính toán", f"≥ {S_YC} m² (số tạm)", f"{so(KQ[BL]['S'])} m², {KQ[BL]['n']} đầu cùng mở", GOC_TC],
    ["Khoảng cách đầu phun", f"≤ {B_MAX} m; mép ô ≤ {so(B_MAX / 2)} m (số tạm)", f"4,0 x (2,67 đến 2,9) m; mép ô {so(TUONG, 2)} m", GOC_TC],
    ["Diện tích một đầu", f"≤ {A_MAX} m² (số tạm)", f"lớn nhất {so(DT_MAX, 2)} m²", GOC_TC],
    ["Lưu lượng, thời gian", f"≥ {Q_MIN} L/s; {T_PH} min (số tạm)", f"{so(Q_BOM)} L/s; {so(V_BOM)} m³", GOC_TC],
    ["Cột áp đầu đẩy bơm", f"trạng thái xấu nhất: {so(H_XAU, 2)} m", f"{so(H_BOM)} m", "tính, xem SP-SD"]], cao=6.2, lop_chu=F)
h.bang("F-TABL", (38200, -8900), [26, 32, 38, 30, 54], [
    ["TẦNG", "SỐ ĐẦU", "NỐI VÀO VÒNG", "VAN VÒNG", "GHI CHÚ"],
    ["Tầng 1", str(SO_DAU["T1"]), "SP1, SP2", "8", f"có {len(m.duoi_ong)} đầu dưới ống khói"],
    ["Tầng 2", str(SO_DAU["T2"]), "SP1, SP2", "8", "thêm 9 đầu phòng 106"],
    ["Tầng 3", str(SO_DAU["T3"]), "SP1, SP2", "8", f"không ống khói; {len(VOM)} đầu vòm"],
    ["Cả nhà", str(TONG), "6", "24", "2 cụm van báo động"]], cao=6.2, lop_chu=F)
for i, c in enumerate(("Ống treo +3,400: dưới dầm (+3,500), trên ống khói của HK-T1 (đỉnh +3,250). Tấm hắt nước +3,900, cách trần 150.",
                       "Ống họng nước HN-T1 cũng treo +3,400 (y = 15 570): ống sprinkler hạ xuống +3,250 ở 5 chỗ cắt qua.",
                       "8 đầu quanh ô trống đặt ngoài màn ngăn khói R 3,7 m. Trụ cho xe lấy nước (H.2.19): dùng trụ của HN-T1.",
                       "Mỗi đoạn vòng giữa hai van có nút xả DN25. Chiều cao kệ chưa có trong khung: phải soát kệ không che đầu phun.")):
    h.chu(F, (38200, -12450 - 450 * i), c, 2, "trai")

# ================= SƠ ĐỒ ĐỨNG (cao độ đúng tỷ lệ, chiều ngang ước lệ; vòng vẽ dạng xiên: trên là phía Bắc)
s = b.hinh("SP-SD")
Yz = lambda z: 18700 + z * 1000
XR, HO, NAM = {"SP2": 3900, "SP1": 21000}, (9600, 14200), 1300
TAY, DONG, BAC = (5600, 6400), (19300, 18500), 0      # (x phía Nam, x phía Bắc) của hai cạnh bên
mai = k.cao_mai() / 1000
s.chu(F, (300, 33300), "SƠ ĐỒ ĐỨNG: 2 ĐƯỜNG CẤP, 3 MẠCH VÒNG", 2.8, "trai")
s.net(Z, (2600, Yz(0)), (22600, Yz(0)))
for z in [COT[t] for t in TANG[1:]] + [mai]:
    s.net(Z, (2600, Yz(z)), (HO[0], Yz(z)))
    s.net(Z, (HO[1], Yz(z)), (22600, Yz(z)))
g, r_ = sum(HO) / 2, (HO[1] - HO[0]) / 2
s.net(Z, [(g - r_ * math.cos(math.pi * i / 24), Yz(mai + k.mai["vom"]["cao"] / 1000 * math.sin(math.pi * i / 24))) for i in range(25)])
for z in [0] + [COT[t] for t in TANG[1:]] + [mai]:
    s.cao_do((2300, Yz(z)), z * 1000, D, -1)
for t in TANG:
    yo = Yz(COT[t] + Z_ONG)
    yn, yg = yo - NAM, yo - NAM / 2
    day(s, O, [(TAY[0], yn), (TAY[1], yo), (DONG[1], yo), (DONG[0], yn), (TAY[0], yn)])
    for x in (7200, 8100, 9000, 13700, 14400):
        s.net(O, (x, yo), (x, yo + 260))
        s.khoi(S_, "dau-phun", (x, yo + 380), ty_le=.6)
    for x in (7000, 8600, 10200, 14000, 15600, 17200):
        s.net(O, (x, yn), (x, yn + 260))
        s.khoi(S_, "dau-phun", (x, yn + 380), ty_le=.6)
    for s_, d, canh in (("SP2", 1, TAY), ("SP1", -1, DONG)):
        xc = sum(canh) / 2
        s.net(O, (XR[s_], yg), (xc, yg))
        for ten, dx, g_ in (("van-chan", 420, 0), ("van-1-chieu", 860, 180 if d < 0 else 0), ("cong-tac-dong", 1330, 0)):
            s.khoi(P_, ten, (XR[s_] + d * dx, yg), goc=g_, ty_le=.7)
        for i, tl in zip((3, 4) if d > 0 else (1, 8), (.2, .8)):
            q = (canh[0] + (canh[1] - canh[0]) * tl, yn + NAM * tl)
            s.khoi(P_, "van-chan", q, goc=math.degrees(math.atan2(NAM, canh[1] - canh[0])), ty_le=.6)
            s.chu(F, (q[0] + d * 480, q[1]), f"V{i}", 2)
    for i, x, y in ((5, 9800, yo), (6, 12600, yo), (7, 15800, yo), (2, 12100, yn)):
        s.khoi(P_, "van-chan", (x, y), ty_le=.7)
        s.chu(F, (x, y + 290), f"V{i}", 2)
    s.net(O, (12000, yo), (12000, yo - 420))
    s.khoi(P_, "van-chan", (12000, yo - 560), goc=90, ty_le=.7)
    s.chu(F, (11800, yo - 560), "xả DN50, thử K80", 2, "phai")
    s.chu(F, (8900, yn - 420), f"{k.tang[t]['ten'].upper()}: {SO_DAU[t]} ĐẦU, VÒNG DN{DN_VONG} +{so(COT[t] + Z_ONG, 3)}", 2.2, "trai")
    for x, c in ((7000, "Nam"), (17900, "Bắc")):
        s.chu(F, (x, yn - 300 if c == "Nam" else yo + 250), c, 2)
yo = Yz(COT["T3"] + Z_ONG)
s.net(O, (10300, yo), (10300, Yz(Z_VOM) - 350), (13300, Yz(Z_VOM) - 350))
for x in (10700, 11500, 12300, 13100):
    s.net(O, (x, Yz(Z_VOM) - 350), (x, Yz(Z_VOM) - 110))
    s.khoi(S_, "dau-phun", (x, Yz(Z_VOM)), ty_le=.6)
s.chu(F, (11900, Yz(Z_VOM) - 700), f"DN40, {len(VOM)} đầu +{so(Z_VOM, 3)}", 2)
# hai ống đứng, hai cụm van báo động
Y1, Y2 = Yz(Z_NGAM), Yz(-1.75)
for s_, d in (("SP2", -1), ("SP1", 1)):
    x, yd = XR[s_], Y2 if s_ == "SP2" else Y1
    dinh = Yz(COT["T3"] + Z_ONG) - NAM / 2
    s.net(O, (x, yd), (x, dinh + 250))
    s.khoi(P_, "ap-ke", (x, dinh + 370), ty_le=.8)
    s.khoi(P_, "van-chan", (x, Yz(-.45)), goc=90, ty_le=.8)
    s.khoi(P_, "van-bao-dong", (x, Yz(.55)))
    s.hcn(Z, x - 420, Yz(.2), x + 420, Yz(1.05))
    s.chu(F, (x - 250, Yz(6.0)), f"{s_} - DN{DN_CAP}", 2.2, goc=90)
    s.net(O, (x, Yz(1.5)), (x + d * 1150, Yz(1.5)))
    s.khoi(P_, "van-1-chieu", (x + d * 600, Yz(1.5)), goc=180 if d > 0 else 0, ty_le=.7)
    s.khoi(P_, "hong-tiep", (x + d * 1300, Yz(1.5)), goc=90)
    s.chu(F, (x + d * 1400, Yz(2.15)), f"họng tiếp nước {1 if d > 0 else 2}", 2)
    s.chu(F, (x - d * 560, Yz(.75)), f"VAN BÁO ĐỘNG {1 if d > 0 else 2}", 2.2, "phai" if d > 0 else "trai")
    s.chu(F, (x - d * 560, Yz(.35)), "xem chi tiết", 2, "phai" if d > 0 else "trai")
    s.chu(F, (x - d * 350, Yz(-.45)), "van tay, giám sát", 2, "phai" if d > 0 else "trai")
# trạm bơm, ống góp, van ngăn cách
NX = (23900, 30300)
s.hcn(Z, NX[0], Yz(-.75), NX[1], Yz(3.9))
s.chu(F, (sum(NX) / 2, Yz(3.55)), "TRẠM BƠM (sàn -0,450)", 2.2)
yg, xa_, xb_ = Yz(2.3), 24700, 29600
day(s, O, [(xa_, yg), (xb_, yg)], 70)
s.khoi(P_, "van-chan", (27150, yg))
s.chu(F, (27150, yg + 720), "VAN NGĂN CÁCH", 2.2)
s.chu(F, (27150, yg + 360), "giữa hai đường cấp, thường mở", 2)
for x, n in ((25900, "BC1"), (28400, "BC2")):
    s.net(O, (x, yg), (x, Yz(.3)))
    s.khoi(P_, "van-chan", (x, Yz(1.75)), goc=90, ty_le=.7)
    s.khoi(P_, "van-1-chieu", (x, Yz(1.15)), goc=90, ty_le=.7)
    s.khoi(P_, "bom", (x, Yz(.05)), goc=90, ty_le=.8)
    s.chu(F, (x + 330, Yz(.05)), n, 2.2, "trai")
s.chu(F, (27150, Yz(1.45)), f"{so(Q_BOM)} L/s", 2)
s.chu(F, (27150, Yz(1.05)), f"{so(H_BOM)} m", 2)
for s_, x, yd in (("SP1", xa_, Y1), ("SP2", xb_, Y2)):
    s.net(O, (x, yg), (x, yd), (XR[s_], yd))
    s.khoi(P_, "van-chan", (x, Yz(.9)), goc=90, ty_le=.8)
s.chu(F, (22800, Y1 + 200), "SP1, DN100", 2)
s.chu(F, (12600, Y2 + 200), f"SP2, DN100, tuyến riêng phía Bắc và Tây nhà, L = {so(dai(NGAM['SP2']))} m", 2)
s.chu(F, (XR["SP1"] + 200, Yz(6.6)), "Van một chiều ở mỗi chỗ nối vòng:", 2, "trai")
for i, c in enumerate(("nước không chạy vòng qua tầng khác,", "công tắc dòng chảy chỉ báo tầng có", "đầu phun mở.")):
    s.chu(F, (XR["SP1"] + 200, Yz(6.15 - .45 * i)), c, 2, "trai")
s.ten_hinh((15500, 15700), lop=F)

# ================= MẶT BẰNG VÒNG TẦNG 3 và số nút, 1:200
TL, ox, oy = .5, 1700, 700
T_ = lambda q: (ox + q[0] * TL, oy + q[1] * TL)
s.chu(F, (300, 13700), f"VÒNG TẦNG 3 VÀ VÙNG TÍNH TOÁN (TL 1:200): {KQ[BL]['n']} ĐẦU, {so(KQ[BL]['S'])} m²", 2.5, "trai")
bien = k.bien("T3")
s.hcn(Z, *T_(bien[:2]), *T_(bien[2:]))
s.net(Z, [T_(q) for q in VT.simplify(60).exterior.coords])
s.tron(Z, T_(tam_o), k.mai["trong"][0]["r"] * TL)
day(s, O, [T_(q) for q in GOC_VONG + GOC_VONG[:1]])
ong, nut, _ = mang_tinh(MO_BL, VOM_BL)
for o in ong:
    if o[0][0] == "T3" and o[1][0] == "T3" and "vòng" not in o[4]:
        s.net(O, T_(o[0][1]), T_(o[1][1]))
VI = {"V0": VOM_LEN, "V1": (tam_o[0] - 1350, tam_o[1]), "V2": (tam_o[0] + 1350, tam_o[1])}
s.net(O, T_(VOM_GOC), T_(VI["V2"]))
for n in ("V1", "V2"):
    s.net(O, T_((VI[n][0], tam_o[1] - 1350)), T_((VI[n][0], tam_o[1] + 1350)))
for s_ in SP:
    q = T_(SP[s_])
    s.net(O, q, T_(NOI[s_]))
    s.tron(O, q, 110)
for i, (x, y) in enumerate(VAN_V, 1):
    dung, q = x in (xT, xD), T_((x, y))
    s.khoi(P_, "van-chan", q, goc=90 if dung else 0, ty_le=.6)
    s.chu(F, (q[0] - 350 if x == xT else q[0] + 350 if dung else q[0], q[1] if dung else q[1] + 260), f"V{i}", 2)
d_xau = [(a, c) for a, c, d in MANG["T3"].canh if d == XAU[1]]
for a, c in d_xau:                         # đoạn bị cô lập ở trạng thái xấu nhất: gạch chéo
    (x0, y0), (x1, y1) = T_(a), T_(c)
    for i in range(1, max(2, int(math.dist((x0, y0), (x1, y1)) / 250))):
        y_ = y0 + (y1 - y0) * i / max(2, int(math.dist((x0, y0), (x1, y1)) / 250))
        s.net(F, (x0 - 130, y_ - 100), (x0 + 130, y_ + 100))
# gộp đoạn, đặt số nút theo mạng đủ ống
ke = {}
for o in ong:
    for a, c in ((o[0], o[1]), (o[1], o[0])):
        ke.setdefault(a, []).append((c, o))
TEN_DAU = {n: f"Đ{i}" for i, n in enumerate((n for n in nut if n[0] == "dau"), 1)}
khoa = {n for n in ke if n in TEN_DAU or n == "B" or len(ke[n]) != 2 or len({o[2] for _, o in ke[n]}) > 1}
TEN, DOAN, xong = {"B": "B"}, [], set()
hang = ["B"]
while hang:
    a = hang.pop(0)
    for c, o in ke[a]:
        if o[4] in xong:
            continue
        ds, L, n = [o[4]], o[3], c
        while n not in khoa:
            c2, o2 = next((x, y) for x, y in ke[n] if y[4] not in ds)
            ds.append(o2[4])
            L, n = L + o2[3], c2
        xong |= set(ds)
        if n not in TEN:
            TEN[n] = TEN_DAU.get(n) or str(sum(v.isdigit() for v in TEN.values()) + 1)
            hang.append(n)
        DOAN.append((TEN[a], TEN[n], next(k_ for k_, v in TRONG.items() if v == o[2]), L, ds))
DA_GHI = []


def nhan(q, c, r=190):
    u = next(u for d in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1.7), (0, 1.7), (-1.7, 0), (1.7, 0), (-2, -2), (2, 2)) for u in [(q[0] + d[0] * 260, q[1] + d[1] * 260)] if all(math.dist(u, v) > 430 for v in DA_GHI))
    DA_GHI.append(u)
    s.tron(F, u, r)
    s.chu(F, u, c, 1.8)


DA_GHI += [T_(n[2]) for n in TEN_DAU]
for n, c in TEN_DAU.items():
    q = T_(n[2])
    s.khoi(S_, "dau-phun", q, ty_le=.6)
    dx, dy = (0, 290) if n[2][1] > tam_o[1] else (0, -290)
    s.chu(F, (q[0] + dx, q[1] + dy), c, 1.8)
    DA_GHI.append((q[0] + dx, q[1] + dy))
for n, c in TEN.items():
    if c.isdigit():
        q = T_(VI.get(n) or (SP[n[0]] if n[0] in SP else n[1]))
        s.tron(O, q, 50)
        nhan(q, c)
s.chu(F, T_((24000, -400)), f"Gạch chéo: đoạn {DOAN_TEN[XAU[1]]} bị cô lập ở trạng thái xấu nhất (mất luôn chỗ nối SP1 của tầng)", 2)

# ================= BẢNG
bx, CAO = 31200, 5.6
s.chu(F, (bx, 33400), f"SO SÁNH VÙNG VÀ TRẠNG THÁI: cột áp cần tại đầu đẩy bơm (m), p.ap_can_vong", 2.8, "trai")
s.bang("F-TABL", (bx, 33050), [78, 16, 20, 27, 24, 26, 26, 50, 36, 34], [
    ["VÙNG", "ĐẦU", "S (m²)", "Q CẦN (L/s)", "ĐỦ ỐNG", "MẤT SP1", "MẤT SP2", "HỎNG ĐOẠN XẤU NHẤT", f"Q KHI H = {so(H_BOM, 0)} m", "P MAX (MPa)"],
    *[[n, str(r["n"]), so(r["S"]), so(max(r[a]["Q_Ls"] for a in TT), 2), *[so(r[a]["H_m"], 2) for a in TT[:3]],
       f"{so(r[TT[3]]['H_m'], 2)} ({r['xau'][0]} {DOAN_TEN[r['xau'][1]]})", so(r["thuc"]["Q_Ls"], 2), so(r["P_max"], 3)] for n, r in KQ.items()]], cao=CAO, lop_chu=F)
y = 33050 - CAO * 100 * (len(KQ) + 1) - 500
s.chu(F, (bx, y), f"CHỌN CỠ VÒNG, VÙNG {BL[0]} (m)", 2.8, "trai")
s.bang("F-TABL", (bx, y - 350), [34, 28, 28, 28, 42], [["VÒNG", "ĐỦ ỐNG", "MẤT SP1", "MẤT SP2", "HỎNG XẤU NHẤT"],
    *[[f"DN{d}" + (" (chọn)" if d == DN_VONG else ""), *[so(v, 2) for v in CO_VONG[d]]] for d in sorted(CO_VONG)]], cao=CAO, lop_chu=F)
bx2, y2 = bx + 17200, y
y -= 350 + CAO * 100 * (len(CO_VONG) + 1) + 500
s.chu(F, (bx, y), f"TÍNH ỐNG, VÙNG {BL[0]}: ĐỦ ỐNG VÀ HỎNG {DOAN_TEN[XAU[1]]} (C = {C_HW})", 2.8, "trai")
Qs = [{o["ten"]: o for o in r["ong"]} for r in (R_DU, R_XAU)]


def hang_ong(d):
    # cột 'xấu' ghi '-' khi đoạn bị cô lập
    a, c, D_, L, ds = d
    o = ["-"] * 6
    for i, q in enumerate(Qs):
        if all(t in q for t in ds):
            o[3 * i:3 * i + 3] = [so(abs(q[ds[0]]["Q"]), 2), so(q[ds[0]]["v"], 2), so(sum(abs(q[t]["h"]) for t in ds), 2)]
    return [f"{a} - {c}", str(D_), so(L), *o]


s.bang("F-TABL", (bx, y - 350), [24, 14, 20, 17, 17, 17, 17, 17, 17], [["ĐOẠN", "DN", "Ltđ (m)", "Q", "v", "h", "Q xấu", "v xấu", "h xấu"], *[hang_ong(d) for d in DOAN]], cao=4.9, lop_chu=F)
s.chu(F, (bx2, y2), "ĐẦU PHUN TRONG VÙNG, TRẠNG THÁI XẤU NHẤT", 2.8, "trai")
DAU_TT = [(c, R_XAU["nut"][str(n)], R_XAU["q"][str(n)], DT[n[1], n[2]]) for n, c in TEN_DAU.items()]
s.bang("F-TABL", (bx2, y2 - 350), [22, 30, 30, 32, 50], [["ĐẦU", "H (m)", "q (L/s)", "F (m²)", "q/F (L/s.m²)"],
    *[[c, so(a, 2), so(q, 3), so(f, 2), so(q / f, 3)] for c, a, q, f in DAU_TT]], cao=4.9, lop_chu=F)
y2 -= 350 + 490 * (len(DAU_TT) + 1) + 500
n_xa = min(TEN_DAU, key=lambda n: R_XAU["nut"][str(n)] - h_can(DT[n[1], n[2]]))
H_DAU_XA, Z_XA = R_XAU["nut"][str(n_xa)], nut[n_xa]["z"]
H_ONG = H_XAU - H_DAU_XA - (Z_XA - Z_BOM)
s.chu(F, (bx2, y2), "CỘT ÁP, LƯU LƯỢNG GIAO TRẠM BƠM", 2.8, "trai")
s.bang("F-TABL", (bx2, y2 - 350), [118, 46], [["THÀNH PHẦN (trạng thái xấu nhất)", "TRỊ SỐ"],
    [f"Áp tại đầu xa nhất {TEN_DAU[n_xa]}", f"{so(H_DAU_XA, 2)} m"], [f"Chênh cao +{so(Z_XA, 2)} đến {so(Z_BOM, 2)}", f"{so(Z_XA - Z_BOM, 2)} m"],
    ["Tổn thất ống, cục bộ 30%, van báo động, van tầng", f"{so(H_ONG, 2)} m"], ["Cộng", f"{so(H_XAU, 2)} m, lấy {so(H_BOM)} m"],
    ["Kiểm chéo bằng p.mang_cay (trạng thái này thành mạng cây)", f"{so(H_CAY, 2)} m"],
    ["Kiểm khép vòng, đủ ống: tổn thất qua SP1 / SP2 tới V5-V6", f"{so(KHEP[0], 2)} / {so(KHEP[1], 2)} m"],
    [f"Q giao bơm: lớn nhất khi bơm giữ {so(H_BOM, 0)} m, đủ ống", f"{so(Q_BOM)} L/s"], [f"Nước dự trữ {T_PH} min", f"{so(V_BOM)} m³"]], cao=CAO, lop_chu=F)
y2 -= 350 + CAO * 100 * 9 + 600

# ================= CHI TIẾT CỤM VAN BÁO ĐỘNG (không tỷ lệ)
s.chu(F, (bx2, y2), "CHI TIẾT CỤM VAN BÁO ĐỘNG (SP1, SP2 như nhau)", 2.8, "trai")
xv, y0 = bx2 + 5600, y2 - 7300
s.net(O, (xv, y0), (xv, y0 + 6700))
s.net(O, (xv - 130, y0 + 6450), (xv, y0 + 6700), (xv + 130, y0 + 6450))
s.khoi(P_, "van-chan", (xv, y0 + 900), goc=90)
s.khoi(P_, "van-bao-dong", (xv, y0 + 3000), ty_le=1.4)
trai = lambda yy, c: s.chu(F, (xv - 2000, yy), c, 2, "phai")
phai = lambda yy, c: s.chu(F, (xv + 2000, yy), c, 2, "trai")
s.chu(F, (xv + 250, y0 + 100), "từ trạm bơm", 2, "trai")
s.chu(F, (xv + 250, y0 + 6600), "lên các vòng", 2, "trai")
phai(y0 + 900, "van chặn tay, có giám sát đóng mở")
phai(y0 + 3000, "van báo động (giữ nước một chiều)")
for yy, c in ((2000, "áp kế phía cấp nước"), (3900, "áp kế phía hệ thống")):
    s.net(O, (xv, y0 + yy), (xv + 900, y0 + yy))
    s.khoi(P_, "ap-ke", (xv + 900, y0 + yy + 120), ty_le=.9)
    phai(y0 + yy + 150, c)
s.net(O, (xv, y0 + 5300), (xv + 1000, y0 + 5300))
s.khoi(P_, "van-1-chieu", (xv + 600, y0 + 5300), goc=180, ty_le=.8)
s.khoi(P_, "hong-tiep", (xv + 1150, y0 + 5300), goc=90)
phai(y0 + 5300, "họng tiếp nước 2 x DN65")
s.net(O, (xv - 300, y0 + 3000), (xv - 1100, y0 + 3000), (xv - 1100, y0 + 4300))
s.khoi(P_, "van-chan", (xv - 700, y0 + 3000), ty_le=.7)
s.hcn(P_, xv - 1280, y0 + 3350, xv - 920, y0 + 3750)
s.khoi(P_, "cong-tac-dong", (xv - 1100, y0 + 4450), ty_le=.9)
s.chu(F, (xv - 1100, y0 + 3550), "P", 2.2)
s.chu(F, (xv - 1400, y0 + 3550), "công tắc áp lực", 2, "phai")
s.chu(F, (xv - 1400, y0 + 4450), "chuông nước, mặt ngoài tường", 2, "phai")
for yy, c in ((4950, "xả cạn chính DN50"), (5700, "xả thử van báo động DN25")):   # phía hệ thống, trên lá van
    s.net(O, (xv, y0 + yy), (xv - 1300, y0 + yy))
    s.khoi(P_, "van-chan", (xv - 800, y0 + yy), ty_le=.8)
    s.chu(F, (xv - 1400, y0 + yy), c, 2, "phai")
# ký hiệu, ghi chú
kx, y = 26500, 13200
s.chu(F, (kx, y), "KÝ HIỆU", 2.5, "trai")
for i, (lop, kh, c) in enumerate(((S_, "dau-phun", f"đầu phun K{K_DAU}"), (P_, "van-bao-dong", "van báo động"), (P_, "van-chan", "van chặn"), (P_, "van-1-chieu", "van một chiều"),
                                  (P_, "cong-tac-dong", "công tắc dòng"), (P_, "ap-ke", "áp kế"), (P_, "bom", "bơm"), (P_, "hong-tiep", "họng tiếp"))):
    s.khoi(lop, kh, (kx + 300, y - 600 - 560 * i), ty_le=.7, chu_thich=True)
    s.chu(F, (kx + 800, y - 600 - 560 * i), c, 2, "trai")
y -= 600 + 560 * 8 + 200
for i, c in enumerate(("BÁO ĐỘNG", "1 đầu phun mở: nước chia", "hai đường; đường nhận nhiều", f"hơn được ≥ {int(MOT_MIN[0])} L/ph.", "Đặt công tắc dòng chảy báo", "từ ≤ 40 L/ph, trễ ≤ 60 s.",
                       "Báo khi BẤT KỲ công tắc nào", "tác động (6 công tắc dòng,", "2 công tắc áp lực).")):
    s.chu(F, (kx, y - 420 * i), c, 2.5 if i == 0 else 2, "trai")

# ================= BẢN KHAI
V10, V73, CHUA = "QCVN 10:2025/BCA ", "TCVN 7336:2021", "chưa có bản gốc"
R = lambda muc, can_cu, trich, can, tk, dat: {"muc": muc, "can_cu": can_cu, "trich": trich, "yeu_cau": can, "thiet_ke": tk, "dat": dat}
so_tt = lambda n: " / ".join(so(KQ[n][a]["H_m"], 2) for a in TT)
QH, HH = 3.25, 37.5                        # họng nước phương án chính, AI-03
b.khai("sprinkler", [
    R("Yêu cầu của người dùng: cấp nước", "Yêu cầu của chủ đầu tư", "sprinkler 2 đường cấp vào có van báo động, bố trí đi ống mạch vòng", "hai đường cấp, mỗi đường có van báo động, ống chính mạch vòng",
      f"SP1 phía Đông, SP2 phía Tây, mỗi đường 1 cụm van báo động DN100; {len(TANG)} vòng DN{DN_VONG} khép kín, mỗi vòng nối cả hai ống đứng, {len(VAN_V)} van chia đoạn",
      VONG_L.is_ring and len(NGAM) == 2 and all(NOI[a] in MANG[t].vong for a in SP for t in TANG)),
    R("Mất một đường cấp vẫn đủ 100%", V10 + "H.1.4.1", "trong trường hợp ngắt 1 đường cấp hoặc 1 phần của nó thì việc chữa cháy vẫn bảo đảm 100%", "van chuyển đổi giữa hai đường; mất SP1 hoặc SP2 vẫn đủ",
      f"van ngăn cách trên ống góp bơm; vùng {BL[0]} cần {so(KQ[BL]['Mất SP1']['H_m'], 2)} m khi mất SP1, {so(KQ[BL]['Mất SP2']['H_m'], 2)} m khi mất SP2; bơm {so(H_BOM)} m. Điều này nằm ở mục mạng ngoài nhà, dùng tương tự",
      all(KQ[n][a]["H_m"] <= H_BOM and KQ[n][a]["mat_dau"] == 0 for n in KQ for a in TT[1:3])),
    R("Hai đường cấp, van trước và giữa các van báo động", V73 + " 5.2.24", CHUA, "theo bản chép trên mạng: hai đường cấp, van tay trước mỗi van báo động, van ngăn cách ở giữa, ống chính nối vòng",
      "có đủ bốn thứ, xem SP-SD", None),
    R("Xả súc rửa điểm xa của vòng", V73, CHUA, "theo bản chép trên mạng: van xả ≥ DN50", "DN50 cạnh V6, xả ra ngoài tường Bắc", None),
    R("Mức bắt buộc", V10 + "Bảng A.1 mục 10", "báo cháy độc lập khi tổng diện tích sàn từ tổng diện tích sàn nhỏ 5 000 m2 trở lên", "bắt buộc khi cao PCCC ≥ 25 m hoặc tổng sàn ≥ 5 000 m²",
      f"{so(ct['chieu_cao_pccc_m'], 2)} m; {ct['dt_san_m2']} m²: không bắt buộc, làm theo yêu cầu chủ đầu tư", True),
    R("Không đặt đầu phun: vệ sinh", V10 + "1.5.12", "Khu vực có quy trình ướt, hồ bơi, phòng tắm, phòng rửa, phòng vệ sinh", "được miễn", "phòng 109, 110 ba tầng", True),
    R("Không đặt đầu phun: thang bộ", V10 + "1.5.12", "Cầu thang bộ, buồng thang bộ", "được miễn", "phòng 108, 111 ba tầng", True),
    R("Kho lưu trữ 106 tầng 1", V10 + "Bảng A.3 mục 5.1.2", "Từ 250 000 đơn vị trở lên vào diện tích vào diện tích", "chữa cháy tự động không phụ thuộc diện tích", "không phun nước; hệ khí do AI-02",
      not any(kho.contains(Point(q)) for q in MANG["T1"].dau) and not any(kho.intersects(LineString(ds)) for _, ds in doan_ve(MANG["T1"]))),
    R("Tiêu chuẩn thiết kế", V10 + "2.5.2", "Việc thiết kế, lắp đặt hệ thống chữa cháy tự động được quy định tại các", "theo TCVN 7336", "dùng số tạm trong khung, chưa có bản gốc để đối chiếu", None),
    R("Cường độ phun", V73, CHUA, f"số tạm ≥ {so(I_YC, 2)} L/s.m²", f"q/F nhỏ nhất, {len(KQ)} vùng x 4 trạng thái: {so(I_MIN, 3)} L/s.m²", None),
    R("Diện tích tính toán", V73, CHUA, f"số tạm ≥ {S_YC} m²", f"vùng {BL[0]}: {so(KQ[BL]['S'])} m², {KQ[BL]['n']} đầu; các vùng từ {so(min(r['S'] for r in KQ.values()))} m²", None),
    R("Lưu lượng nhỏ nhất", V73, CHUA, f"số tạm ≥ {Q_MIN} L/s", f"các vùng cần từ {so(min(r[a]['Q_Ls'] for r in KQ.values() for a in TT[:3]), 2)} đến {so(Q_CAN, 2)} L/s; giao bơm {so(Q_BOM)} L/s", None),
    R("Khoảng cách đầu phun", V73, CHUA, f"số tạm ≤ {B_MAX} m; tới mép ô ≤ {so(B_MAX / 2)} m", f"4,0 x (2,67 đến 2,9) m; mép ô {so(TUONG, 2)} m; hai đầu gần nhất {so(GAN, 2)} m (có dầm ngăn); cách cột ≥ {so(COT_GAN, 2)} m", None),
    R("Diện tích bảo vệ một đầu", V73, CHUA, f"số tạm ≤ {A_MAX} m²", f"lớn nhất {so(DT_MAX, 2)} m²", None),
    R("Thời gian phun", V73, CHUA, f"số tạm {T_PH} min", f"{T_PH} min, {so(V_BOM)} m³", None),
    R("Tính đồng thời với họng nước", V10 + "H.2.1", "tính toán hoạt động đồng thời của họng nước và các hệ thống chữa cháy khác", "cộng lưu lượng", "giao bom-be dong_thoi = True", True),
    R("Thời gian họng nước", V10 + "H.2.9", "nước lấy bằng thời gian làm việc của hệ thống chữa cháy tự động", f"bằng thời gian sprinkler ({T_PH} min, số tạm)", f"họng nước phương án chính 60 min giảm còn {T_PH} min khi có sprinkler", None),
    R("Họng lấy nước từ trạm bơm", V10 + "H.2.19", "đến tối thiểu 01 họng lấy nước hai cửa loại DN65", "≥ 1 họng 2 cửa DN65, mặt ngoài tường, phía đường giao thông",
      "dùng trụ 2 cửa DN65 ở mặt Nam (31,2; -0,75) của hệ họng nước phương án chính, ống DN80 từ trạm bơm", True)],
    thong_so={"dem": {"dau-phun": len(m.dau), "dau-duoi": len(m.duoi_ong), **VT_VAN},
              "tong_so_dau": TONG, "so_dau_tang": "/".join(str(SO_DAU[t]) for t in TANG), "K": K_DAU, "so_duong_cap": len(NGAM), "so_van_bao_dong": 2, "DN_vong": DN_VONG, "DN_cap": DN_CAP,
              "vung_bat_loi": BL, "H_du_ong_mat_SP1_mat_SP2_hong_vong_m": so_tt(BL), "trang_thai_quyet_dinh": f"hỏng đoạn {DOAN_TEN[XAU[1]]} tầng 3", "Q_can_lon_nhat_Ls": Q_CAN,
              "v_max_ms": V_MAX, "P_dau_max_MPa": round(P_DAU, 3), "ong_m": "; ".join(f"DN{a}: {DAI_DN[a]:.0f}" for a in sorted(DAI_DN)),
              "vi_tri_van_bao_dong": "trong hộp kín cạnh chân ống đứng, tầng 1: SP1 trục 7 sát trục B, SP2 trục 1 sát trục B gần quầy thủ thư"},
    giao={"bom-be": {"Q_Ls": Q_BOM, "H_m": H_BOM, "t_ph": T_PH, "dong_thoi": True,
                     "ghi": "H tại ống góp đẩy, từ sàn nhà bơm -0,450, theo trạng thái xấu nhất (hỏng đoạn vòng), đã gồm 5 m ống trong trạm và van báo động. Ống góp có van ngăn cách giữa hai đầu ra DN100: SP1 phía Đông, SP2 phía Tây, mỗi đầu ra một van chặn"},
          "dien": {"P_kW": 0}, "lien_dong": [["công tắc dòng chảy", "loa, chuông, đèn"], ["tụt áp đường ống", "bơm chữa cháy"]]},
    can_quyet=[
        f"Ngưỡng bắt buộc hai đường cấp, mạch vòng. TCVN 7336:2021 mục 5.2.24 chỉ có bản chép trên mạng; các bản chép khác nhau ở ngưỡng 'trên 12 họng nước'. Đang lấy mức chặt: luôn hai đường cấp. Có bản gốc mà được miễn thì vẫn giữ theo yêu cầu người dùng.",
        f"Nhóm nguy cơ. Đang lấy nhóm 1 (thư viện): Q {so(Q_BOM)} L/s, {T_PH} min, {so(V_BOM)} m³. Nếu khu kệ sách bị xếp nhóm 2, số nhớ theo SP 5.13130 (chưa đối chiếu) là 0,12 L/s.m², 120 m², ≥ 30 L/s, 60 min: bể sprinkler từ 108 m³, vòng và bơm phải tính lại.",
        "Cần bản gốc TCVN 7336:2021 để chốt cường độ, diện tích, thời gian, khoảng cách, tấm hắt nước, áp nhỏ nhất, tổn thất van. Chưa có thì mọi kết luận về sprinkler là tạm.",
        f"Lưu lượng giao bơm. {so(Q_BOM)} L/s là lưu lượng thật lớn nhất khi đủ ống và bơm giữ {so(H_BOM, 0)} m, vì vòng làm áp dư nhiều. Các vùng chỉ cần tới {so(Q_CAN, 2)} L/s; lấy số này thì bể bớt {so(V_BOM - V_CAN)} m³ nhưng có thể cạn trước {T_PH} min.",
        f"Trạm bơm, bể phương án chính chỉ tính cho họng nước ({so(QH, 2)} L/s). Phương án B cần {so(Q_BOM + QH, 2)} L/s ở {so(HH)} m (họng nước cần {so(HH)} m, sprinkler {so(H_BOM)} m) và {so(V_BOM + QH * T_PH * .06)} m³ khi chạy cùng {T_PH} min: phải thiết kế lại bom-be, dien; ống góp phải có hai đầu ra và van ngăn cách.",
        "Chỗ đặt van báo động. Đang đặt ở chân ống đứng trong nhà: ống ngầm vỡ thì van giữ nước, vòng vẫn sống nhờ đường kia; chuông nước gần người trực. Cần hai hộp kín khoảng 0,65 x 1,45 m, có cửa và thoát sàn (kiến trúc phải làm). Đặt cả hai trong nhà bơm thì gọn hơn nhưng một sự cố ở đó mất cả hai, và ống ngầm vỡ làm tụt cả vòng.",
        f"Báo động khi hai đường cùng cấp. Một đầu phun mở thì nước chia hai; đường nhận nhiều hơn được từ {int(MOT_MIN[0])} L/ph (bơm đang chạy). Phải chọn công tắc dòng chảy tác động từ ≤ 40 L/ph, lấy tín hiệu theo HOẶC của mọi công tắc, và thử thật bằng van K80. Van báo động hai bên có thể chưa mở hẳn với lưu lượng này nên không dùng riêng công tắc áp lực.",
        f"Ô thông tầng cao {so(Z_VOM)} m tới đầu dưới vòm: số tạm có thể không dùng được cho chỗ cao như vậy. Đang vẽ {len(VOM)} đầu dưới vòm và 8 đầu quanh ô trống mỗi tầng, ngoài màn ngăn khói. Bỏ đầu dưới vòm thì áp giảm nhưng giữa ô không có nước.",
        "Phối hợp trần với phương án chính: ống khói (đỉnh +3,250) ở dưới, vòng +3,400 ở giữa, dầm +3,500 ở trên; khe hở khoảng 5 đến 10 cm. Không thi công được thì hạ ống khói hoặc chừa lỗ qua dầm. HK-T1, HN-T1 đổi tuyến thì phải soát lại.",
        "Chiều cao kệ sách, ống điều hòa chưa có trong khung. Kệ hoặc ống che tia phun thì phải thêm đầu.",
        "Giếng thang máy chưa đặt đầu phun; 1.5.12 không nêu tên giếng thang, cần cơ quan duyệt xác nhận."])
