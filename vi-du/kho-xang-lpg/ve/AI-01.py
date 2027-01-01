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
