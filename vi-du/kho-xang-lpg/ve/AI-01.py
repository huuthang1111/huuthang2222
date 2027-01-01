"""AI-01: kịch bản cháy thiết kế, vòng bức xạ, nhu cầu nước từng kịch bản. Hình KB-MB, KB-SD."""
import math
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

so = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
T = k.thiet_bi
H = {m: t["hinh"] for m, t in T.items()}
dt = lambda m: H[m].area / 1e6
tam = lambda m: T[m].get("tam") or list(H[m].centroid.coords[0])
gan = lambda m, c: H[m].distance(Point(c)) / 1000  # m từ tâm đám cháy tới mép gần nhất
ho = lambda a, c: H[a].distance(H[c]) / 1000

# ================= 1. SỐ LIỆU
# chất: m kg/m².s, dHc kJ/kg. Xăng: khung. Còn lại: trị số phổ biến trong tài liệu kỹ thuật cháy, dùng để tính, không phải căn cứ pháp lý
CH = {"xăng": (.055, 43700), "DO": (.039, 43200), "LPG": (.099, 46000), "dầu MBA": (.039, 46400)}
CHI = .3
I_CAU, I_VAN, I_LPG, I_THANH, I_BOT, I_BOT_SAN = 10.2, 20.4, 20.4, 4.1, 4.1, 6.5  # L/ph.m²
A_VAN = 15          # m² đầu ống, cụm van mỗi bồn cầu: giả định, AI-03 tính lại
LANG, TRU_MIN = 2 * 20, 50   # QCVN 01 2.3.5.4 b), c)
VOI_BOT = 2 * 189 / 60       # khung, số tạm
T_LPG = 180

# ô đê đề nghị: mỗi bồn một ô, hai góc trống là hai ô riêng
d0, d1, d2, d3 = H["DE-1"].bounds
xg, yg = (T["TK-101"]["tam"][0] + T["TK-102"]["tam"][0]) / 2, (T["TK-101"]["tam"][1] + T["TK-103"]["tam"][1]) / 2
nua = (d2 - xg) / 2
O = {"TK-101": box(d0, d1, xg, yg), "TK-102": box(xg, d1, d2, yg), "TK-103": box(xg - nua, yg, xg + nua, d3)}
S_O = {m: (g.area - H[m].area) / 1e6 for m, g in O.items()}
S_DE = (H["DE-1"].area - sum(H[m].area for m in O)) / 1e6


def dac(D, L, r):
    """Mô hình ngọn lửa đặc (trụ đứng, không gió), chất lỏng nhiều khói: kW/m² tại r, đã nhân 2. Chỉ cho xăng, dầu."""
    h, S = 2 * L / D, 2 * r / D
    if S <= 1.001:
        return 2 * 58 * 10 ** (-.00823 * D)
    A, B = (h * h + S * S + 1) / 2 / S, (1 + S * S) / 2 / S
    c = math.sqrt((S - 1) / (S + 1))
    fa, fb = math.atan(math.sqrt((A + 1) / (A - 1)) * c), math.atan(math.sqrt((B + 1) / (B - 1)) * c)
    ngang = (B - 1 / S) / math.pi / math.sqrt(B * B - 1) * fb - (A - 1 / S) / math.pi / math.sqrt(A * A - 1) * fa
    dung = (math.atan(h / math.sqrt(S * S - 1)) - h * math.atan(c) + A * h / math.sqrt(A * A - 1) * fa) / math.pi / S
    return 2 * 58 * 10 ** (-.00823 * D) * math.hypot(ngang, dung)


class Chay:
    def __init__(s, chat, c, S, dac=False):
        s.c, s.S, s.D, s.dac = c, S, math.sqrt(4 * S / math.pi), dac
        s.m, s.h = CH[chat]
        u = p.chay_ho(s.D, s.m, s.h)
        s.Q, s.L = u["Q_MW"], u["L_lua_m"]

    def q(s, r):
        """D > 25 m: nguồn điểm với chi = 0,3 không còn đúng (khói che), dùng ngọn lửa đặc nhân 2."""
        return dac(s.D, s.L, r) if s.dac else p.buc_xa(s.D, s.m, s.h, r, CHI)

    def r(s, q):
        if not s.dac:
            return p.tam_buc_xa(s.D, s.m, s.h, q, CHI)
        a, b_ = s.D / 2, 500
        for _ in range(60):
            g = (a + b_) / 2
            a, b_ = (g, b_) if s.q(g) > q else (a, g)
        return a


mat = lambda m: math.pi * T[m]["D"] ** 2 / 4e6
tam_o = lambda m: list(O[m].difference(H[m]).centroid.coords[0])
F = {"KB1": Chay("xăng", tam("TK-102"), mat("TK-102")), "KB2": Chay("DO", tam("TK-103"), mat("TK-103")),
     "KB3": Chay("xăng", list(O["TK-102"].centroid.coords[0]), S_O["TK-102"], True),
     "KB5": Chay("LPG", tam("HT-2"), dt("HT-2")), "KB6": Chay("LPG", tam("P-302"), dt("P-302")),
     "KB7": Chay("LPG", tam("TX-2"), dt("TX-2")), "KB8": Chay("xăng", tam("TX-1"), dt("TX-1")),
     "KB9": Chay("xăng", tam("P-301"), dt("P-301")), "KB10": Chay("dầu MBA", tam("MBA-1"), 36)}  # MBA: hố dầu 6 x 6 m, giả định
# KB4: phun tia LPG lỏng từ lỗ 25 mm
LO, RHO = .025, 530
m_tia = .61 * math.pi * LO ** 2 / 4 * math.sqrt(2 * RHO * T["V-201"]["ap_bar"] * 1e5)
L_tia = 9.1 * math.sqrt(m_tia)
A1_Q, A1_M = 12.6, 15  # QCVN 01 Bảng A.1, hàng 10 kg/s: 12,6 kW/m² cách lửa 15 m
DO_Q = {n: {m: (gan(m, f.c), f.q(max(gan(m, f.c), .1))) for m in T if T[m]["loai"] in ("bon-dung", "bon-cau", "bom", "tram-xuat", "nha", "may-bien-ap", "be-nuoc")} for n, f in F.items()}
for n, f in F.items():
    print(n, f"D={f.D:.1f} S={f.S:.0f} Q={f.Q} L={f.L} r37={f.r(37.5):.1f} r12={f.r(12.5):.1f} r7={f.r(7):.1f} r4.2={f.r(4.2):.1f} 2,5D={2.5*f.D:.1f}",
          {m: (round(r, 1), round(q, 1)) for m, (r, q) in DO_Q[n].items() if q > 4.2 and r > 0})
f1 = F["KB1"]
print("KB1 lửa đặc x2 tại TK-101", round(dac(f1.D, f1.L, gan("TK-101", f1.c)), 1), "V-201", round(dac(f1.D, f1.L, gan("V-201", f1.c)), 1),
      "| gió nghiêng 45° về V-201:", round(f1.q(gan("V-201", f1.c) - f1.L / 2 * math.sin(math.radians(45))), 1))
print("tia", round(m_tia, 2), "kg/s", round(L_tia, 1), "m; cách vỏ bồn cầu:", {m: round(min(ho("V-201", m), ho("V-202", m)), 1) for m in ("P-302", "NB-1", "BN-1", "TK-102", "HT-2", "P-301")})
toan_de = Chay("xăng", tam("DE-1"), S_DE, True)
print("ô đê", {m: round(v) for m, v in S_O.items()}, "cả đê", round(S_DE), toan_de.Q, "MW r12,5", round(toan_de.r(12.5)), "bọt", round(S_DE * I_BOT / 60, 1))

# ================= 2. NHU CẦU NƯỚC: (tên phần, L/s, phút)
cau = lambda m: p.mat_bon("cau", T[m]["D"] / 1000, 0)
thanh = lambda m: math.pi * T[m]["D"] * T[m]["H"] / 2e6  # nửa chu vi hướng lửa
q_cau = {m: cau(m) * I_CAU / 60 + A_VAN * I_VAN / 60 for m in ("V-201", "V-202")}
q_thanh = {m: thanh(m) * I_THANH / 60 for m in O}
nuoc = lambda S, i: S * i / 60 * .97  # nước trong dung dịch 3%
VOI = ("2 lăng vòi bọt", VOI_BOT * .97, 20)
ho_cau = ho("V-201", "V-202")
LAM = {
 "KB1": [("làm mát TK-101, TK-103", q_thanh["TK-101"] + q_thanh["TK-103"], T_LPG), ("bọt mặt bồn", nuoc(mat("TK-102"), I_BOT), 55), VOI],
 "KB2": [("làm mát TK-101, TK-102", q_thanh["TK-101"] + q_thanh["TK-102"], T_LPG), ("bọt mặt bồn", nuoc(mat("TK-103"), I_BOT), 30), VOI],
 "KB3": [("làm mát TK-101, TK-103", q_thanh["TK-101"] + q_thanh["TK-103"], T_LPG), ("bọt ô đê", nuoc(S_O["TK-102"], I_BOT), 30), VOI],
 "KB4": [("phun V-201, V-202", sum(q_cau.values()), T_LPG)],
 "KB5": [("phun V-201, V-202", sum(q_cau.values()), T_LPG), ("phun P-302", dt("P-302") * I_LPG / 60, T_LPG)],
 "KB6": [("phun P-302", dt("P-302") * I_LPG / 60, T_LPG)],
 "KB7": [("phun TX-2", dt("TX-2") * I_LPG / 60, T_LPG)],
 "KB8": [("bọt TX-1", nuoc(dt("TX-1"), I_BOT_SAN), 15)],
 "KB9": [("bọt P-301", nuoc(dt("P-301"), I_BOT_SAN), 15)],
}
mba = T["MBA-1"]
a_, b_ = [(H["MBA-1"].bounds[i + 2] - H["MBA-1"].bounds[i]) / 1000 for i in (0, 1)]
S_MBA, S_NEN = 2 * (a_ + b_) * mba["cao"] / 1000 + a_ * b_, 36 - a_ * b_
MO_TA = {"KB1": "Cháy mặt bồn TK-102 (xăng)", "KB2": "Cháy mặt bồn TK-103 (DO)", "KB3": "Cháy tràn xăng trong ô đê TK-102",
         "KB4": "Cháy phun tia LPG tại V-201", "KB5": "LPG rò, chảy về và cháy ở hố thu HT-2", "KB6": "Cháy bơm, máy nén LPG P-302",
         "KB7": "Cháy trạm xuất xe bồn LPG TX-2", "KB8": "Cháy trạm xuất xe bồn xăng dầu TX-1", "KB9": "Cháy bơm xăng dầu P-301", "KB10": "Cháy máy biến áp MBA-1"}
BAO_VE = {"KB1": ["TK-102", "TK-101", "TK-103"], "KB2": ["TK-103", "TK-101", "TK-102"], "KB3": ["TK-102", "TK-101", "TK-103"], "KB4": ["V-201", "V-202"],
          "KB5": ["V-201", "V-202", "P-302"], "KB6": ["P-302"], "KB7": ["TX-2"], "KB8": ["TX-1"], "KB9": ["P-301"], "KB10": ["MBA-1"]}
KQ = {}
for n, ds in LAM.items():
    a = sum(q for _, q, _ in ds)
    tru = max(.25 * (a + LANG), TRU_MIN)
    KQ[n] = {"a": a, "lang": LANG, "tru": tru, "Q": a + LANG + tru, "t": T_LPG,
             "V": sum(q * t for _, q, t in ds) * .06 + (LANG + tru) * T_LPG * .06, "ds": ds}
ds = [("phun MBA và nền", (S_MBA * 10.2 + S_NEN * 6.1) / 60, 60)]
KQ["KB10"] = {"a": ds[0][1], "lang": 0, "tru": 31.5, "Q": ds[0][1] + 31.5, "t": 120, "V": ds[0][1] * 3.6 + 31.5 * 7.2, "ds": ds}
for n, v in KQ.items():
    print(n, {c: round(x, 1) for c, x in v.items() if c != "ds"}, [(t, round(q, 1), ph) for t, q, ph in v["ds"]])
NANG = max(KQ, key=lambda n: KQ[n]["Q"])
NANG_V = max(KQ, key=lambda n: KQ[n]["V"])
Qn, Vn = KQ[NANG]["Q"], KQ[NANG_V]["V"]
V_LPG = sum(T[m]["V_m3"] for m in ("V-201", "V-202"))
HA = H["RG"].area / 1e10
H_BE = Vn / (H["BN-1"].area / 1e6)
CAP_24 = 60 * 24
Q_bon_chay = math.pi * 21 * 16 * I_THANH / 60
KB3_lam_bon = (KQ["KB3"]["a"] + Q_bon_chay + LANG) * 1.25
Q_ca_de = S_DE * I_BOT / 60 * .97 + VOI_BOT * .97
Q_TX1_15 = (dt("TX-1") * 20.4 / 60 + LANG) * 1.25
KHOI_LPG = .9 * T["V-201"]["V_m3"] * RHO  # kg, nạp tối đa 90 %
print("nặng nhất", NANG, round(Qn, 1), NANG_V, round(Vn), "| kho LPG", V_LPG, "m3 |", round(HA, 2), "ha | bể cần cao", round(H_BE, 1), "| 24 h bù", CAP_24,
      "| KB3 nếu làm mát cả bồn cháy", round(KB3_lam_bon), "| cả đê", round(Q_ca_de), "| TX-1 NFPA 15", round(Q_TX1_15), "| quả cầu lửa D", round(5.8 * KHOI_LPG ** (1 / 3)), KHOI_LPG)
q_nghieng = F["KB3"].q(gan("V-201", F["KB3"].c) - F["KB3"].L / 2 * math.sin(math.radians(45)))
Q_KB3_cau = (KQ["KB3"]["a"] + q_cau["V-201"] + LANG) * 1.25
print("KB3 lửa nghiêng 45° về V-201:", round(q_nghieng, 1), "gồm hệ số 2 | phun thêm V-201:", round(Q_KB3_cau))
R4 = {37.5: None, 12.5: L_tia + A1_M, 7.0: L_tia + 30, 4.2: L_tia + 40 + 10 * (5.5 - 4.2) / (5.5 - 2.4)}  # từ vỏ bồn cầu, Bảng A.1

# ================= 3. MẶT BẰNG
h = b.hinh("KB-MB")
M, HZ, TX = h.mm, "F-HAZA", "F-TEXT"
BANG = box(157500, -25500, 208500, 65500)
TEN = box(20000, -58000, 130000, -50500)
che = [BANG, TEN]
for m, v in T.items():  # chừa chữ của nền
    if v.get("ten"):
        q = v.get("nhan") or list(v["hinh"].representative_point().coords[0])
        w = M(.68 * 1.8 * len(v["ten"])) / 2
        che.append(box(q[0] - w, q[1] - M(1.3), q[0] + w, q[1] + M(1.3)))
NHIN = box(-63000, -63000, 213000, 125000)


def nhan(c, t, cao=1.9, lop=TX):
    w = M(.72 * cao * len(t)) / 2
    che.append(box(c[0] - w, c[1] - M(cao * .8), c[0] + w, c[1] + M(cao * .8)))
    h.chu(lop, c, t, cao)


def vong(hinh):
    g = (hinh.exterior if hinh.geom_type == "Polygon" else hinh).difference(unary_union(che)).intersection(NHIN)
    for x in getattr(g, "geoms", [g]):
        if x.length > 500:
            h.net(HZ, list(x.coords))


# ranh khu cháy
KHU = [("KHU 1: BỒN XĂNG DẦU, TRONG ĐÊ 1", H["DE-1"], (8000, 60700)), ("KHU 2: BỒN CẦU LPG, HỐ THU", unary_union([H["NEN-2"], H["HT-2"]]).convex_hull, (117000, -19700)),
       ("KHU 3: BƠM XĂNG DẦU", H["P-301"], (75000, 33000)), ("KHU 4: BƠM, NÉN LPG", H["P-302"], (102000, 51000)),
       ("KHU 5: XUẤT XĂNG DẦU", H["TX-1"], (32000, 83000)), ("KHU 6: XUẤT LPG", H["TX-2"], (119000, 83000)), ("KHU 7: MBA", H["MBA-1"], (166000, 75300))]
for t, g, c in KHU:
    h.da_giac("F-ZONE", g.buffer(1300, join_style="mitre"))
    nhan(c, t, 2)
# đê phụ đề nghị
for a, c in (((d0, yg), (d2, yg)), ((xg, d1), (xg, yg)), ((xg - nua, yg), (xg - nua, d3)), ((xg + nua, yg), (xg + nua, d3))):
    h.net("F-ZONE", a, c)
nhan((49500, 20000), "đê phụ đề nghị, chia ô", 1.8)
nhan((-11500, 29000), "ô trống", 1.8)
nhan((49500, 29000), "ô trống", 1.8)

NH = lambda n, q, r: f"{n}: {so(q)} kW/m², r {so(r)} m"
ve = []
for n, q, goc in (("KB1", 37.5, 297), ("KB1", 12.5, 232), ("KB1", 4.2, 214), ("KB3", 12.5, 318), ("KB5", 12.5, 180), ("KB5", 4.2, 62), ("KB6", 12.5, 140),
                  ("KB7", 12.5, 150), ("KB8", 12.5, 180), ("KB9", 12.5, 270), ("KB10", 12.5, 0)):
    f = F[n]
    r = f.r(q) * 1000
    c = (f.c[0] + r * math.cos(math.radians(goc)), f.c[1] + r * math.sin(math.radians(goc)))
    nhan(c if n != "KB10" else (c[0] + 3500, c[1]), NH(n, q, r / 1000))
    ve.append(Point(f.c).buffer(r, 64))
tia = unary_union([H["V-201"].buffer(L_tia * 1000, 48), H["V-202"].buffer(L_tia * 1000, 48)])
nhan((117000, -32600), f"KB4: tầm lửa phun {so(L_tia)} m từ vỏ bồn")
ve.append(tia)
for c, n in (((36000, 6000), "KB1"), ((18000, 40200), "KB2"), ((21800, -18200), "KB3"), ((104000, 3800), "KB4"), ((125800, 29000), "KB5"),
             ((112000, 45000), "KB6"), ((132000, 91000), "KB7"), ((48000, 92000), "KB8"), ((75000, 45500), "KB9")):
    h.tron(HZ, c, 2000)
    che.append(Point(c).buffer(2000))
    h.chu(TX, c, n, 1.7)
for v in ve:
    vong(v)
h.kt_ngang([H["TK-101"].bounds[2], H["TK-102"].bounds[0]], -12500, 0, lop="F-DIMS")
h.kt_ngang([H["V-201"].bounds[2], H["V-202"].bounds[0]], -9500, 0, lop="F-DIMS")
h.kt_dung([H["HT-2"].bounds[3], H["P-302"].bounds[1]], 110000, 110000, lop="F-DIMS")
h.kt_dung([H["MBA-1"].bounds[3], H["NH-1"].bounds[1]], 171500, 168000, lop="F-DIMS")
# gió: từ Đông Nam thổi tới Tây Bắc
g0 = (-47000, 103000)
h.tron(TX, g0, 6000)
h.net(TX, (g0[0] + 5500, g0[1] - 5500), (g0[0] - 5500, g0[1] + 5500))
h.net(TX, (g0[0] - 5500, g0[1] + 2500), (g0[0] - 5500, g0[1] + 5500), (g0[0] - 2500, g0[1] + 5500))
h.chu(TX, (g0[0], 94500), "GIÓ CHỦ ĐẠO ĐÔNG NAM 3 m/s", 1.9)
h.chu(TX, (g0[0], 92300), "Bắc: +y (giả định)", 1.8)
h.ten_hinh((75000, -52700), lop=TX)
# bảng chỗ hứng nhiệt
x0, y0 = 158500, 63500
h.chu(TX, (x0 + M(49), y0), "THIẾT BỊ, CHỖ NGƯỜI TRONG VÒNG NHIỆT", 2.3)
o = lambda n, m: (n, f"{so(DO_Q[n][m][0])}", so(DO_Q[n][m][1]))
HANG = [("TK-101", *o("KB1", "TK-101"), "phun 1/2 thành"), ("TK-103", *o("KB1", "TK-103"), "phun 1/2 thành"), ("V-201", *o("KB1", "V-201"), "dự phòng lăng giá"),
        ("V-201", *o("KB3", "V-201"), "lăng giá ướt vỏ"), ("P-301", *o("KB3", "P-301"), "lăng giá"), ("V-202", "KB4", "13,0", "trong lửa", "phun cả mặt"), ("V-201, V-202", *o("KB5", "V-201"), "phun cả mặt"),
        ("P-302", *o("KB5", "P-302"), "phun 20,4"), ("P-301", *o("KB6", "P-301"), "lăng giá"), ("Nhà điều khiển", *o("KB7", "NH-1"), "tường, kính *"),
        ("Nhà điều khiển", *o("KB10", "NH-1"), "tường đặc *"), ("Nhà bơm chữa cháy", "KB4", so(min(ho("V-201", "NB-1"), ho("V-202", "NB-1"))), "> 12,6", "tường chắn *")]
h.bang("F-TABL", (x0, y0 - M(4)), [30, 11, 13, 17, 27], [["Đối tượng", "KB", "cách, m", "kW/m²", "Xử lý"], *map(list, HANG)], cao=5.5, cao_chu=1.8, lop_chu=TX)
y = y0 - M(4 + 5.5 * (len(HANG) + 1) + 5)
for t in ("Cách: từ tâm đám cháy; KB4 từ vỏ bồn.", "* xem mục cần quyết, bảng KB-SD.", "KB1, 5 đến 10: nguồn điểm, chỉ tin khi r ≥ 2,5·D;",
          "trong khoảng đó là ước lượng, cần phần mềm", "chuyên dụng. KB3: ngọn lửa đặc, nhân 2."):
    h.chu(TX, (x0, y), t, 1.8, "trai")
    y -= M(3.6)
y -= M(3)
h.chu(TX, (x0 + M(49), y), "CHÚ THÍCH", 2.3)
for lop, kieu, t in ((HZ, 0, "vòng bức xạ, tầm lửa (kW/m², bán kính)"), ("F-ZONE", 0, "ranh khu cháy, đê phụ đề nghị"), (HZ, 1, "vị trí đám cháy của kịch bản (9 chỗ)")):
    y -= M(6)
    if kieu:
        h.tron(lop, (x0 + M(6), y), M(2.2))
    else:
        h.net(lop, (x0, y), (x0 + M(12), y))
    h.chu(TX, (x0 + M(15), y), t, 1.9, "trai")
for q, t in (("37,5", "thiết bị hỏng nhanh, cháy lan"), ("12,5", "phải làm mát thiết bị; không có người"), ("7,0", "người có đồ chữa cháy: 5 phút (B.1)"), ("4,2", "người có đồ chữa cháy: không giới hạn (B.1)")):
    y -= M(5)
    h.chu(TX, (x0 + M(12), y), q, 1.9, "phai")
    h.chu(TX, (x0 + M(15), y), t, 1.9, "trai")

# ================= 4. BẢNG
s = b.hinh("KB-SD")
m1 = s.mm
s.ten_hinh((m1(278), m1(331)), lop=TX)
xa, ya = m1(6), m1(312)
s.chu(TX, (xa, ya), "1. ĐÁM CHÁY VÀ BỨC XẠ (bán kính m, từ tâm đám cháy; KB4 tính từ vỏ bồn)", 2.8, "trai")
NGUOI = {"KB1": ("TK-101", "TK-103"), "KB2": ("TK-101", "TK-102"), "KB3": ("TK-101", "V-201"), "KB5": ("P-302", "V-201"), "KB6": ("P-301", "V-201"), "KB7": ("NH-1", "P-302"),
         "KB8": ("TK-103",), "KB9": ("P-302",), "KB10": ("NH-1",)}
bg = [["KB", "Đám cháy", "S, m²", "D, m", "MW", "lửa cao, m", "r 37,5", "r 12,5", "r 7,0", "r 4,2", "2,5·D", "Chỗ hứng nhiệt: kW/m²"]]
for n in KQ:
    if n == "KB4":
        bg.append([n, MO_TA[n], "-", "lỗ 25 mm", f"{so(m_tia, 2)} kg/s", f"dài {so(L_tia)}", "-", *[so(R4[q]) for q in (12.5, 7.0, 4.2)], "-", "V-202 trong lửa; nhà bơm > 12,6"])
        continue
    f = F[n]
    bg.append([n, MO_TA[n], so(f.S, 0), so(f.D), so(f.Q, 0), so(f.L), *[so(f.r(q)) for q in (37.5, 12.5, 7, 4.2)], so(2.5 * f.D), "; ".join(f"{m} {so(DO_Q[n][m][1])}" for m in NGUOI[n])])
s.bang("F-TABL", (xa, ya - m1(5)), [12, 74, 14, 20, 20, 20, 15, 15, 15, 15, 15, 62], bg, cao=6.5, cao_chu=2.1, lop_chu=TX)
yb = ya - m1(5 + 6.5 * 11 + 9)
s.chu(TX, (xa, yb), "2. NHU CẦU NƯỚC: a) hệ cố định + b) hai lăng giá 20 L/s + c) trụ 25 %·(a+b), không nhỏ hơn 50 L/s (QCVN 01:2019/BCA, 2.3.5.4)", 2.8, "trai")
bn = [["KB", "a) Hệ cố định: L/s x phút", "a", "b", "c", "Tổng L/s", "phút", "m³"]]
for n, v in KQ.items():
    bn.append([n, "; ".join(f"{t} {so(q)} x {ph}" for t, q, ph in v["ds"]), so(v["a"]), so(v["lang"], 0), so(v["tru"]), so(v["Q"]), str(v["t"]), so(v["V"], 0)])
s.bang("F-TABL", (xa, yb - m1(5)), [12, 145, 17, 14, 17, 20, 14, 18], bn, cao=6.5, cao_chu=2.1, lop_chu=TX)
# biểu đồ tổng nhu cầu
xc, yc = m1(300), yb - m1(5 + 6.5)
TL = m1(.56)
s.chu(TX, (m1(282), yb - m1(7)), "TỔNG NHU CẦU, L/s", 2.5, "trai")
for i, (n, v) in enumerate(KQ.items()):
    y = yc - m1(6.5 * (i + .5))
    s.hcn(HZ, xc, y - m1(2), xc + v["Q"] * TL, y + m1(2))
    if n == NANG:
        s.to(HZ, [(xc, y - m1(2)), (xc + v["Q"] * TL, y - m1(2)), (xc + v["Q"] * TL, y + m1(2)), (xc, y + m1(2))])
    s.chu(TX, (xc - m1(2), y), n, 2.2, "phai")
    s.chu(TX, (xc + v["Q"] * TL + m1(2), y), so(v["Q"], 0) + (" NẶNG NHẤT" if n == NANG else ""), 2.2, "trai")
s.net("F-ZONE", (xc + 200 * TL, yc - m1(13.5)), (xc + 200 * TL, yc - m1(67)))
s.chu(TX, (xc + 200 * TL, yc - m1(70)), "200 L/s: mức tối thiểu kho cấp I, II (kho này cấp III, không bắt buộc)", 2)
# không xét
xk = m1(312)
s.chu(TX, (xk, ya), "3. KHÔNG LẤY LÀM KỊCH BẢN THIẾT KẾ, VÀ VÌ SAO", 2.8, "trai")
D_cau = 5.8 * KHOI_LPG ** (1 / 3)
KX = ["Hai đám cháy cùng lúc: kho " + so(HA, 2) + " ha < 150 ha, tính 1 đám cháy (2.3.5.3).",
      f"BLEVE bồn cầu: {so(KHOI_LPG / 1000, 0)} t LPG, quả cầu lửa đường kính khoảng {so(D_cau, 0)} m, vượt ranh kho.",
      "   Không chữa được bằng nước; phải ngăn: phun mát ngay, bọc chân bồn, van an toàn, ESD.",
      "Nổ hơi, mây khí cháy: cần phần mềm và phân tích rủi ro; không đổi nhu cầu nước.",
      f"Cháy cả đê 1 ({so(S_DE, 0)} m²): chỉ khi vỡ bồn hoặc tràn đê phụ. Nếu xét: bọt {so(Q_ca_de, 0)} L/s nước,",
      f"   chưa kể làm mát, lớn hơn {NANG}. Ngăn bằng đê phụ, báo mức cao, khóa van nhập.",
      "Sôi trào: xăng, DO không có lớp nóng lan xuống đáy như dầu thô.",
      "TK-101 cháy: giống KB1 (cùng cỡ, cùng hai bồn kề; khoảng cách như nhau).",
      "V-202 cháy: giống KB4. KB5 đã gồm mọi thứ KB4 phải phun."]
for i, t in enumerate(KX):
    s.chu(TX, (xk, ya - m1(8 + 5.6 * i)), ("" if t[0] == " " else "- ") + t, 2.1, "trai")
# ghi chú
yg2 = yb - m1(5 + 6.5 * 11 + 12)
s.chu(TX, (xa, yg2), "4. CÁCH TÍNH, GIẢ ĐỊNH", 2.8, "trai")
GC = [f"Bồn cầu: π·13² = {so(cau('V-201'))} m² x 10,2 + đầu ống, cụm van {A_VAN} m² (giả định) x 20,4 = {so(q_cau['V-201'])} L/s một bồn. Hai bồn cách nhau {so(ho_cau)} m, không lớn hơn đường kính 13 m: phun cùng lúc.",
      f"Thành bồn xăng dầu kề: nửa chu vi x 16 m = {so(thanh('TK-101'))} m² x 4,1 = {so(q_thanh['TK-101'])} L/s. Bọt mặt bồn {so(mat('TK-101'))} m² x 4,1. Bọt ô đê {so(S_O['TK-102'], 0)} m² x 4,1. Số tạm trong khung, TCVN 5307:2009 chưa có bản gốc.",
      f"P-302: {so(dt('P-302'), 0)} m², TX-2: {so(dt('TX-2'), 0)} m² x 20,4. TX-1: {so(dt('TX-1'), 0)} m², P-301: {so(dt('P-301'), 0)} m² x 6,5 bọt (bộ tiêu chuẩn đã chọn không có số này).",
      f"MBA: {so(S_MBA, 0)} m² mặt máy x 10,2 + {so(S_NEN, 0)} m² nền (hố dầu 6 x 6 m, giả định) x 6,1; cộng vòi 31,5 L/s x 120 phút (NFPA 850, chưa có bản gốc).",
      "m (kg/m².s), dHc (kJ/kg): xăng 0,055, 43 700 (khung); DO 0,039, 43 200; LPG 0,099, 46 000; dầu máy biến áp 0,039, 46 400. Phần bức xạ 0,3.",
      f"KB4: lỗ rò 25 mm, 10 bar, lỏng 530 kg/m³, Cd 0,61 → {so(m_tia, 2)} kg/s; dài lửa 9,1·√m; kW/m² cách lửa theo QCVN 01:2019/BCA Bảng A.1 hàng 10 kg/s.",
      f"Bể cho {NANG_V}: {so(Vn, 0)} m³, lớn hơn 2 000 m³ nên phải chia từ hai bể (2.3.5.7). Nguồn bù 60 m³/h x 24 h = {so(CAP_24, 0)} m³, không đủ phục hồi trong 24 giờ (2.3.5.8)."]
for i, t in enumerate(GC):
    s.chu(TX, (xa, yg2 - m1(8 + 5.8 * i)), "- " + t, 2.1, "trai")
yq = yg2 - m1(8 + 5.8 * len(GC) + 6)
s.chu(TX, (xa, yq), "5. CẦN QUYẾT TRƯỚC KHI CHỐT", 2.8, "trai")
CQ = [f"* Nhà bơm chữa cháy cách vỏ V-202 {so(ho('V-202', 'NB-1'))} m, đầu lửa phun KB4 còn cách {so(ho('V-202', 'NB-1') - L_tia)} m: tường phía Tây, Bắc ngăn cháy, không lỗ mở, hoặc dời nhà bơm ra ngoài {so(R4[12.5])} m.",
      f"* Nhà điều khiển: {so(DO_Q['KB10']['NH-1'][1])} kW/m² từ MBA (cách 8 m), {so(DO_Q['KB7']['NH-1'][1])} kW/m² từ trạm xuất LPG: mặt Nam, Tây không cửa sổ thường, lối thoát mở về Đông hoặc Bắc; hoặc dời MBA.",
      f"* KB3: nếu TCVN 5307 buộc phun cả bồn đang cháy, tổng lên {so(KB3_lam_bon, 0)} L/s; nếu phun thêm V-201, {so(Q_KB3_cau, 0)} L/s. Cả hai vượt {NANG}; phải chốt trước khi chọn bơm.",
      f"* Dời P-302 ra xa hố thu quá {so(F['KB5'].r(12.5))} m từ tâm hố thì KB5 bỏ phần phun P-302: nhu cầu lớn nhất còn {so(KQ['KB4']['Q'], 0)} L/s, {so(KQ['KB4']['V'], 0)} m³."]
for i, t in enumerate(CQ):
    s.chu(TX, (xa, yq - m1(8 + 5.8 * i)), t, 2.1, "trai")

# ================= 5. KHAI
CHUA = "chưa có bản gốc"
ghep = lambda ds: "; ".join(f"{n} {so(KQ[n]['Q'])}" for n in ds)
xa_V = {n: DO_Q[n]["V-201"] for n in ("KB1", "KB3")}
b.khai("kich-ban", [
    {"muc": "Số đám cháy đồng thời", "can_cu": "QCVN 01:2019/BCA 2.3.5.3", "trich": "có diện tích dưới 150 ha được tính có 1 đám cháy xảy ra",
     "yeu_cau": "1 đám cháy khi dưới 150 ha", "thiet_ke": f"{so(HA, 2)} ha: 1 đám cháy, 10 kịch bản tính riêng", "dat": HA < 150},
    {"muc": "Cấp kho LPG", "can_cu": "QCVN 01:2019/BCA 1.5.5", "trich": "Kho cấp III: Nhỏ hơn 5.000 m3", "yeu_cau": "cấp III khi < 5 000 m³",
     "thiet_ke": f"{so(V_LPG, 0)} m³: cấp III", "dat": V_LPG < 5000},
    {"muc": "Bồn cầu phải phun cùng lúc", "can_cu": "QCVN 01:2019/BCA 2.3.1.6 a)", "trich": "được bố trí ở khoảng cách bằng và nhỏ hơn đường kính bồn bị cháy",
     "yeu_cau": "bồn kề cách ≤ 13,0 m phải phun cùng", "thiet_ke": f"cách {so(ho_cau)} m: phun cả V-201, V-202 (KB4, KB5)", "dat": ho_cau > 13.05 or {"V-201", "V-202"} <= set(BAO_VE["KB4"])},
    {"muc": "Cường độ bồn cầu, trạm bơm nén, trạm xuất LPG", "can_cu": "QCVN 01:2019/BCA 2.3.1.3 d), e)", "trich": "Đối với hạng mục xuất, nhập cho xe bồn chở khí đốt: Cường độ phun tối thiểu là 20,4 lít/phút.m2",
     "yeu_cau": "mặt bồn 10,2; đầu ống, van 20,4; bơm nén, xuất xe bồn 20,4 L/ph.m²", "thiet_ke": "10,2; 20,4; 20,4 (Bảng 6 và mục e)", "dat": I_CAU >= 10.2 and min(I_VAN, I_LPG) >= 20.4},
    {"muc": "Lăng giá cộng vào mỗi đám cháy", "can_cu": "QCVN 01:2019/BCA 2.3.5.4 b)", "trich": "hai lăng giá chữa cháy cố định với lưu lượng của mỗi lăng phun tối thiểu là 20 lít/giây",
     "yeu_cau": "2 x 20 = 40 L/s", "thiet_ke": f"{LANG} L/s cho KB1 đến KB9", "dat": LANG >= 40},
    {"muc": "Trụ nước cộng vào mỗi đám cháy", "can_cu": "QCVN 01:2019/BCA 2.3.5.4 c)", "trich": "và không được nhỏ hơn 50 lít/giây", "yeu_cau": "25 %·(a + b), ≥ 50 L/s",
     "thiet_ke": f"KB4 {so(KQ['KB4']['tru'])}; KB5 {so(KQ['KB5']['tru'])}; còn lại {TRU_MIN} đến {so(KQ['KB3']['tru'])} L/s", "dat": all(v["tru"] >= max(50, .25 * (v["a"] + v["lang"])) - .01 for n, v in KQ.items() if n != "KB10")},
    {"muc": "Tổng lưu lượng kịch bản nặng nhất", "can_cu": "QCVN 01:2019/BCA 2.3.5.5", "trich": "tổng lưu lượng tối thiểu không được nhỏ hơn 200 lít/giây",
     "yeu_cau": "theo tính toán; ≥ 200 L/s chỉ bắt buộc với cấp I, II", "thiet_ke": f"{NANG}: {so(Qn)} L/s", "dat": Qn >= 200},
    {"muc": "Thời gian dự trữ nước", "can_cu": "QCVN 01:2019/BCA 2.3.5.6 b)", "trich": "Đối với kho khí đốt hóa lỏng có áp suất, cảng xuất, nhập và trạm phân phối khí đốt: Tối thiểu là 3 giờ",
     "yeu_cau": "≥ 180 phút", "thiet_ke": f"{T_LPG} phút; {NANG_V}: {so(Vn, 0)} m³", "dat": T_LPG >= 180},
    {"muc": "LPG rò phải chảy khỏi chân bồn (lập KB5)", "can_cu": "QCVN 02:2020/BCT II.5.3.2", "trich": "Hệ thống xả đọng phải được thiết kế để tránh chất lỏng tràn từ bồn đến dưới các bồn khác",
     "yeu_cau": "gom về chỗ xa bồn", "thiet_ke": f"hố HT-2, tâm cách vỏ bồn {so(DO_Q['KB5']['V-201'][0])} m, bồn hứng {so(DO_Q['KB5']['V-201'][1])} kW/m² < 12,5", "dat": DO_Q["KB5"]["V-201"][1] < 12.5},
    {"muc": "Chỗ người chữa cháy đứng", "can_cu": "QCVN 01:2019/BCA Bảng B.1", "trich": "4,2 chữa cháy và mũ chữa cháy di chuyển được sau 20",
     "yeu_cau": "≤ 4,2 kW/m² không giới hạn thời gian; 7,0 tối đa 5 phút", "thiet_ke": f"vòng 4,2: KB1 {so(F['KB1'].r(4.2))} m, KB5 {so(F['KB5'].r(4.2))} m; trụ, lăng tay, van tràn đặt ngoài, trong đó phải điều khiển từ xa", "dat": None},
    {"muc": "Nhà bơm chữa cháy so với bồn LPG", "can_cu": "QCVN 01:2019/BCA 2.3.5.9", "trich": "đảm bảo khoảng cách an toàn giữa hạng mục trạm bơm chữa cháy với khu vực bồn chứa",
     "yeu_cau": "khoảng cách theo tiêu chuẩn hiện hành (không cho số)", "thiet_ke": f"cách vỏ V-202 {so(ho('V-202', 'NB-1'))} m; đầu lửa phun KB4 cách nhà bơm {so(ho('V-202', 'NB-1') - L_tia)} m, trên 12,6 kW/m²", "dat": None},
    {"muc": "Lưu lượng ngoài nhà kho dầu, kho khí", "can_cu": "QCVN 10:2025/BCA H.1.2 chú thích 9", "trich": "được lấy theo tiêu chuẩn, quy chuẩn lựa chọn áp dụng",
     "yeu_cau": "theo bộ tiêu chuẩn chủ đầu tư chọn", "thiet_ke": "QCVN 01:2019/BCA 2.3.5.4 áp cho cả phần xăng dầu", "dat": True},
    {"muc": "Xăng dầu: làm mát bồn kề, bọt mặt bồn, bọt ô đê", "can_cu": "TCVN 5307:2009", "trich": CHUA, "yeu_cau": "cường độ, thời gian theo TCVN 5307 (chưa đọc được)",
     "thiet_ke": "số tạm trong khung: 4,1 L/ph.m² nửa thành; bọt 4,1 L/ph.m², 55 phút xăng, 30 phút DO, 30 phút ô đê", "dat": None},
    {"muc": "Nước phun máy biến áp và vòi", "can_cu": "NFPA 850", "trich": CHUA, "yeu_cau": "theo NFPA 850, NFPA 15 (chưa đọc được)", "thiet_ke": f"{so(KQ['KB10']['a'])} L/s x 60 phút + vòi 31,5 L/s x 120 phút", "dat": None},
  ],
  thong_so={"kich_ban": [{"ten": n, "mo_ta": MO_TA[n], "bao_ve": BAO_VE[n], "Q_Ls": round(v["Q"], 1), "t_ph": v["t"], "V_m3": round(v["V"]),
                          "co_dinh": [[t, round(q, 1), ph] for t, q, ph in v["ds"]], "lang_gia_Ls": v["lang"], "tru_Ls": round(v["tru"], 1)} for n, v in KQ.items()],
            "nang_nhat": NANG, "Q_max_Ls": round(Qn, 1), "V_max_m3": round(Vn),
            "r_12_5_m": {n: round(f.r(12.5), 1) for n, f in F.items()}, "r_4_2_m": {n: round(f.r(4.2), 1) for n, f in F.items()},
            "KB4_tu_vo_bon_m": {"lua": round(L_tia, 1), "12,6": round(R4[12.5], 1), "4,2": round(R4[4.2], 1)},
            "o_de_m2": {m: round(v) for m, v in S_O.items()}, "gia_dinh": f"đầu ống, van {A_VAN} m²/bồn cầu; lỗ rò 25 mm; hố dầu MBA 6 x 6 m"},
  can_quyet=[
    f"Bơm chọn theo {NANG} {so(Qn, 0)} L/s hay lớn hơn. KB3 lên {so(KB3_lam_bon, 0)} L/s nếu TCVN 5307 buộc phun cả bồn đang cháy; {so(Q_KB3_cau, 0)} L/s nếu phun thêm V-201 (gió thổi lửa về phía bồn cầu: {so(q_nghieng)} kW/m², đã nhân 2). Không quyết trước thì có thể phải thay bơm, ống.",
    f"Nhà bơm chữa cháy nằm gần đầu lửa phun KB4: (1) dời ra ngoài {so(R4[12.5])} m từ vỏ bồn; (2) giữ chỗ, tường Tây và Bắc ngăn cháy không lỗ mở, lấy gió phía Đông. Không làm thì KB4 có thể làm mất bơm đúng lúc cần.",
    f"Nhà điều khiển: {so(DO_Q['KB10']['NH-1'][1])} kW/m² khi MBA cháy, {so(DO_Q['KB7']['NH-1'][1])} khi TX-2 cháy: (1) tường Nam, Tây ngăn cháy, không cửa sổ thường, lối thoát về Đông hoặc Bắc; (2) dời MBA xa hơn {so(F['KB10'].r(12.5))} m từ tâm máy, TX-2 vẫn phải xử lý kính.",
    f"Ba ô đê bằng đê phụ quanh TK-101, 102, 103 là giả định của KB3. Không làm đê phụ thì phải xét cháy cả đê {so(S_DE, 0)} m²: riêng bọt {so(Q_ca_de, 0)} L/s nước, lớn hơn {NANG}.",
    f"Bể: {so(Vn, 0)} m³ > 2 000 m³ nên không được dự trữ trong một bể (2.3.5.7); BN-1 một mình phải sâu {so(H_BE)} m nước. Thêm bể thứ hai. Nguồn 60 m³/h bù {so(CAP_24, 0)} m³ trong 24 giờ: cần ít nhất {so(Vn / 24, 0)} m³/h (2.3.5.8).",
    f"P-302 cách hố thu {so(ho('P-302', 'HT-2'))} m, hứng {so(DO_Q['KB5']['P-302'][1])} kW/m²: dời ra quá {so(F['KB5'].r(12.5))} m từ tâm hố thì nhu cầu lớn nhất còn {so(KQ['KB4']['Q'], 0)} L/s, {so(KQ['KB4']['V'], 0)} m³; giữ nguyên thì {so(Qn, 0)} L/s, {so(Vn, 0)} m³.",
    f"Bộ tiêu chuẩn đã chọn không cho số chắc chắn về bọt ở trạm xuất xăng dầu và bơm P-301 (đang dùng 6,5 L/ph.m², 15 phút): bổ sung một tiêu chuẩn bọt, hoặc phun nước 20,4 L/ph.m² theo NFPA 15 (TX-1 lên {so(Q_TX1_15, 0)} L/s, vẫn dưới {NANG}).",
    "Phần xăng dầu đang cộng lăng giá 40 L/s và trụ 50 L/s theo QCVN 01:2019/BCA dù quy chuẩn này viết cho khí đốt, vì chung mạng vòng. TCVN 5307 có thể cho số khác.",
    "Lỗ rò 25 mm của KB4 là giả định. Lỗ lớn hơn thì lửa dài hơn, chạm P-302, nhà bơm; cần phân tích rủi ro định lượng (gồm BLEVE, nổ hơi) bằng phần mềm chuyên dụng.",
    "Cần nạp vào kho: TCVN 5307:2009, NFPA 15, NFPA 850. QCVN 01:2020/BCT chỉ áp cho cửa hàng xăng dầu, không dùng cho kho này.",
  ])
