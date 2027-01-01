# AI-09: cấp không khí bù tự nhiên. Kiểm lại độc lập cửa chớp của AI-06 bằng diện tích thông thủy thật.
import math
from shapely.geometry import box

V06 = "QCVN 06:2022/BXD "
S, Z, TX, KT, TB = "F-SMOK", "F-ZONE", "F-TEXT", "F-DIMS", "F-TABL"
vn = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
ng = lambda v: f"{v:,.0f}".replace(",", " ")
T1, T2, T3 = k.tang["T1"], k.tang["T2"], k.tang["T3"]
khu = p.khu("T1", "101", "102", "103", "104", "105")
O = k.mai["trong"][0]
(ox, oy), r0 = O["tam"], O["r"]
LAM = k.d["chung"]["lam"]

# ================= số của AI-06 (phan/AI-06.json, ve/AI-06.py); AI-06 đổi thì phải tính lại
L12, L3 = 36500, 45500                                      # m3/h mỗi quạt HK-1, 2 và HK-3 đến 6
V12, V3 = 2 * L12 / 3600, 4 * L3 / 3600                     # m3/s
G1, T_KHOI, QC2 = 8.94, 450, 1750                           # kg/s, °C; kW đối lưu của cháy dưới ô thông tầng
YS, Z_MIENG, DAY_MAN, RM = 2.5, 3.75, 2.45, r0 + 300        # biên khói, miệng hút, mép dưới màn, bán kính màn
DAY_CB, CAO_CB, LUI = 150, 1200, 250
CHON = {"T1": range(6), "T2": (1, 4), "T3": (0, 1, 4, 5)}   # vách kính có cửa chớp
Y_QUAT, CAO_XA = 6000, 1500                                 # tim quạt mái gần mặt Nam nhất; miệng xả cao hơn mái
Q1 = G1 * (T_KHOI - 20)                                     # kW, nhiệt theo khói cháy dưới sàn

# ================= diện tích thông thủy
PHI, CD = .6, .6                                            # khung, cánh, lưới che 40 %; hệ số lưu lượng
HO = 500                                                    # khoảng trống phải chừa trước cửa chớp, phía trong
BAN = [(x - 975, x + 975) for x in (34200, 37850, 42150, 45800)]   # bàn khu đọc nhóm, đầu bàn cách mặt kính 90
TIM_LAM = []
for d0, d1 in ((0, LAM["tru_x"][0]), (LAM["tru_x"][1], 48000)):
    d0, d1 = d0 + LAM["tim_dau_cach_truc"], d1 - LAM["tim_dau_cach_truc"]
    TIM_LAM += [d0 + LAM["cach"] * i for i in range(int((d1 - d0) // LAM["cach"]) + 1)]


def cum(t):
    vs = sorted((min(c["a"][0], c["b"][0]), max(c["a"][0], c["b"][0])) for c in k.cua(t) if c["loai"] == "vach")
    kq = []
    for i in CHON[t]:
        a, c = vs[i][0] + LUI, vs[i][1] - LUI
        nl = sum(a <= x <= c for x in TIM_LAM)
        ban = sum(max(0, min(c, v) - max(a, u)) for u, v in BAN)
        kl = 1 - nl * LAM["rong"] / (c - a)
        kq.append({"a": a, "c": c, "lam": nl, "ban": ban, "tho": (c - a) * CAO_CB / 1e6, "k": kl,
                   "mat": (c - a - ban) * CAO_CB / 1e6, "F": (c - a - ban) * CAO_CB / 1e6 * kl * PHI, "F_sach": (c - a) * CAO_CB / 1e6 * kl * PHI})
    return kq


CB = {t: cum(t) for t in CHON}
THO, MAT, F, F_SACH = ({t: sum(c[q] for c in ds) for t, ds in CB.items()} for q in ("tho", "mat", "F", "F_sach"))
F_O = math.pi * r0 ** 2 / 1e6
F_MAN = 2 * math.pi * RM * DAY_MAN / 1000                   # chui dưới màn ngăn khói, m2
F_LO = (1 / F_O ** 2 + 1 / F_MAN ** 2) ** -.5


def chia(duoi, tren, f1, f2):
    """Gió qua ô thông tầng (m3/s ở 20 °C): áp mất ở cửa tầng 1 + ô bằng áp mất ở cửa của tầng đang hút."""
    a, c = 0.0, tren
    for _ in range(60):
        q = (a + c) / 2
        if ((duoi + q) / f1) ** 2 + (q / F_LO) ** 2 < ((tren - q) / f2) ** 2:
            a = q
        else:
            c = q
    return q


def kich_ban(ten, duoi, tren, tang, nhiet, ket=None):
    """duoi, tren: m3/s quạt hút ở tầng 1 và ở tầng trên; nhiet: kW khói mang đi (0: khí lạnh lúc khởi động)."""
    ra, f = duoi + tren, dict(F)
    for t in ket or ():
        f[t] -= max(c["F"] for c in CB[t])
    vao = ra - nhiet / 353                                  # 353 = 1,2 · 1,0 · 293: nhiệt làm khói nở, gió vào ít đi
    d, t_ = (duoi * vao / ra, tren * vao / ra)
    q = chia(d, t_, f["T1"], f[tang]) if tang else 0
    q1, q2 = d + q, t_ - q
    v1, v2 = q1 / f["T1"], q2 / f[tang] if tang else 0
    dp1 = .6 * (v1 / CD) ** 2
    dp = .6 * (v2 / CD) ** 2 if tang else dp1
    return {"ten": ten, "nhiet": nhiet, "ra": ra, "m": vao * 1.2, "q1": q1, "q2": q2, "tang": tang, "v1": v1, "v2": v2, "dp": max(dp, dp1), "vo": q / F_O,
            "vm1": q1 / MAT["T1"], "vm2": q2 / MAT[tang] if tang else 0}


KB = []
for ten, d, t, tang, nh in (("A. Cháy tầng 1", V12, 0, None, Q1), ("B. Cháy tầng 2", 0, V12, "T2", Q1), ("C. Cháy tầng 3", 0, V3, "T3", Q1),
                            ("D. Cháy dưới ô", 0, V3, "T3", QC2), ("E. Cả 6 quạt", V12, V3, "T3", Q1)):
    KB += [kich_ban(ten, d, t, tang, 0), kich_ban(ten, d, t, tang, nh)]
NANG = max(KB, key=lambda x: x["dp"])
KET = kich_ban("E, kẹt một cụm mỗi tầng", V12, V3, "T3", 0, ("T1", "T3"))
v_tt = max(max(x["v1"], x["v2"]) for x in KB)
v_ket = max(KET["v1"], KET["v2"])
v_mat = max(max(x["vm1"], x["vm2"]) for x in KB if x["nhiet"])      # vận tốc trung bình trước mặt cửa khi đã có cột khói
dp_max = NANG["dp"]
V50 = CD * math.sqrt(50 / .6)                                       # vận tốc ứng với 50 Pa
CAN = {"T1": max(x["q1"] for x in KB) / min(6, V50), **{t: max([x["q2"] for x in KB if x["tang"] == t]) / min(6, V50) for t in ("T2", "T3")}}
zs = T3["cot_san"] / 1000
m_cot = .071 * QC2 ** (1 / 3) * zs ** (5 / 3) + .0018 * QC2         # kg/s cột khói cuốn vào trước khi lên tới sàn tầng 3
v_cot = m_cot / 1.2 / F["T1"]
dp_cot = .6 * (v_cot / CD) ** 2 + .6 * (m_cot / 1.2 / F_LO / CD) ** 2
DINH = (DAY_CB + CAO_CB) / 1000
mai_xa = T3["cot_san"] + T3["cao"] + CAO_XA
xa = math.hypot(Y_QUAT + 110, mai_xa - T3["cot_san"] - DAY_CB - CAO_CB) / 1000
D1 = next(c for c in k.cua("T1") if c["ma"] == "D1")
S1 = next(c for c in k.cua("T1") if c["ma"] == "S1")
luc = {"D1": p.luc_mo_cua(dp_max, D1["rong"] / 2000, D1["cao"] / 1000), "D2, D3": p.luc_mo_cua(dp_max, .7, 2.2)}
N_CUM = sum(map(len, CB.values()))
P_CUA = N_CUM * 2 * .04                                             # kW, hai cơ cấu 24 V, 40 W mỗi cụm
P_QUAT = (V12 + V3) * 300 / .6 / 1000                               # kW nếu bù bằng quạt, 300 Pa, hiệu suất 0,6
print("thô", THO, "thông thủy", F, "sạch bàn", F_SACH, "cần", CAN, "ô", F_O, F_MAN)
for x in (*KB, KET):
    print({a: round(v, 2) if isinstance(v, float) else v for a, v in x.items()})
print(f"v {v_tt:.2f} kẹt {v_ket:.2f} {KET['dp']:.1f} Pa; mặt {v_mat:.2f}; dp {dp_max:.1f}; cột khói {m_cot:.1f} kg/s v {v_cot:.2f} dp {dp_cot:.1f}; xả {xa:.2f}; lực {luc}; quạt {P_QUAT:.0f} kW; cơ cấu {P_CUA:.2f}")


def mt(h, lop, *ds, s=130):
    """Đường có mũi tên ở điểm cuối."""
    h.net(lop, *ds)
    (x0, y0), (x, y) = ds[-2], ds[-1]
    g = math.atan2(y - y0, x - x0)
    h.net(lop, *[(x - 2 * s * math.cos(g + e), y - 2 * s * math.sin(g + e)) for e in (.42,)], (x, y), *[(x - 2 * s * math.cos(g - .42), y - 2 * s * math.sin(g - .42))])


# ================= MẶT BẰNG TẦNG 1
h = b.hinh("CB-T1")
h.da_giac(Z, khu.buffer(-120))
h.tron(Z, (ox, oy), r0)
h.tron(Z, (ox, oy), RM)
LX = [x for x in TIM_LAM if any(c["a"] - 300 < x < c["c"] + 300 for c in CB["T1"])]
for x in LX:
    h.hcn(Z, x - LAM["rong"] / 2, -250 - LAM["sau"], x + LAM["rong"] / 2, -250)
VAO = (3650, 12350, 18000, 30000, 36025, 43975)             # chỗ trống giữa bàn, quầy
SAU = (3600, 7600, 2600, 2600, 6600, 3600)
ds_cb = []
for i, c in enumerate(CB["T1"]):
    a, e, m = c["a"], c["c"], (c["a"] + c["c"]) / 2
    h.hcn(S, a, -70, e, 70)
    n = int((e - a) / 500)
    for j in range(n):
        x = a + (j + .5) * (e - a) / n
        h.net(S, (x - 90, -70), (x + 90, 70))
    h.net(Z, (a, 110), (a, 110 + HO), (e, 110 + HO), (e, 110))
    ds_cb.append((m, -900))
    h.khoi(S, "mieng-cap", ds_cb[-1])
    mt(h, S, (m, -1900), (m, -1150))
    mt(h, S, (VAO[i], 250), (VAO[i], SAU[i]), s=160)
    h.chu(TX, (m, -2150), f"CB-{i + 1}: {vn((e - a) / 1000, 2)} × {vn(CAO_CB / 1000)} m", 2)
for u, v in BAN:
    h.to(S, [(u, 200), (v, 200), (v, 110 + HO), (u, 110 + HO)], mau="ANSI31")
for x0, e in ((18000, 1), (30000, -1)):                     # gió tới ô thông tầng, lên tầng trên
    mt(h, S, (x0, 2900), (x0, 7200), (x0 + e * 1500, 8900), (ox - e * 2200, 11000), s=160)
h.chu(TX, (ox, 12500), "GIÓ LÊN TẦNG 2, 3", 2.2)
h.chu(TX, (ox, 12050), f"tới {vn(max(x['vo'] for x in KB), 2)} m/s qua ô", 2)
mt(h, S, (12350, 7900), (15900, 8900), (16350, 9700), (16350, 13500), (16900, 16800), s=160)
mt(h, S, (36025, 6900), (35400, 7900), (33000, 8900), (32300, 9900), (32000, 13200), (29000, 16900), s=160)
h.chu(TX, (ox, 6900), f"VÙNG ĐƯỢC HÚT KHÓI: {vn(khu.area / 1e6)} m²", 2.8)
h.chu(TX, (ox, 6400), f"cửa chớp +{vn(DAY_CB / 1000, 2)} đến +{vn(DINH, 2)}; biên khói +{vn(YS)}", 2)
h.net(TX, (35300, 480), (36000, 2850), (36300, 2850))
h.chu(TX, (36400, 2850), "4 BÀN SÁT KÍNH: dời vào 0,5 m", 2, "trai")
h.net(TX, (LX[1], -450), (LX[1] + 200, -2750), (LX[1] + 400, -2750))
h.chu(TX, (LX[1] + 500, -2750), f"Lam đứng {LAM['rong']}×{LAM['sau']} cách {LAM['cach']}, che 1/6 mặt gió", 2, "trai")
h.chu(TX, (ox, -3350), "D1: cửa thoát nạn, không tính vào diện tích bù", 2)
h.chu(TX, (34000, 19700), "106: thông gió tự nhiên,", 2)
h.chu(TX, (34000, 19300), "không hút, không cần bù", 2)
KX = [0, *[v for c in CB["T1"] for v in (c["a"], c["c"])], 48000]
h.kt_ngang(KX, -4300, -3700, lop=KT)

y0 = -7600
h.chu(TX, (-8600, y0), "KÝ HIỆU (tầng 1 / toàn nhà)", 3, "trai")
h.khoi(S, "mieng-cap", (-8300, y0 - 700), chu_thich=True)
h.chu(TX, (-7700, y0 - 700), f"Cụm cửa chớp cấp bù CB, tự mở khi cháy: {len(ds_cb)} / {N_CUM}", 2.2, "trai")
mt(h, S, (-8600, y0 - 1350), (-8000, y0 - 1350))
h.chu(TX, (-7700, y0 - 1350), "Đường gió bù", 2.2, "trai")
h.to(S, [(-8550, y0 - 2120), (-8050, y0 - 2120), (-8050, y0 - 1880), (-8550, y0 - 1880)], mau="ANSI31")
h.chu(TX, (-7700, y0 - 2000), "Chỗ đồ đạc đang chắn cửa chớp: đã trừ khi tính", 2.2, "trai")
h.net(Z, (-8550, y0 - 2650), (-8050, y0 - 2650))
h.chu(TX, (-7700, y0 - 2650), "Ranh vùng hút khói; dải 0,5 m phải để trống;", 2.2, "trai")
h.chu(TX, (-7700, y0 - 3050), "vòng trong: ô thông tầng, vòng ngoài: màn ngăn khói", 2.2, "trai")
h.chu(TX, (-8600, y0 - 3750), "Tầng 2: 2 cụm sau vách VK1 thứ 2, 5 từ trục 1. Tầng 3: 4 cụm, vách 1, 2, 5, 6.", 2.2, "trai")
q_max = max(KB, key=lambda x: x["q1"])
hang = [["Cụm T1", "Rộng × cao (m)", "Số lam che", "Bàn chắn (m)", "Thông thủy (m²)", "m³/s", "m/s"]]
for i, c in enumerate(CB["T1"]):
    hang.append([f"CB-{i + 1}", f"{vn((c['c'] - c['a']) / 1000, 2)} × {vn(CAO_CB / 1000)}", str(c["lam"]), vn(c["ban"] / 1000, 2) if c["ban"] else "-",
                 vn(c["F"], 2), vn(q_max["v1"] * c["F"]), vn(q_max["v1"], 2)])
hang.append(["Cộng", f"{vn(THO['T1'])} m²", str(sum(c["lam"] for c in CB["T1"])), vn(sum(c["ban"] for c in CB["T1"]) / 1000, 2), vn(F["T1"]), vn(q_max["q1"]), "≤ 6 Đạt"])
h.bang(TB, (11600, y0 + 200), [20, 32, 24, 28, 32, 20, 22], hang, cao=6.4, lop_chu=TX)
h.chu(TX, (11600, y0 + 200 - len(hang) * 640 - 300), "Lưu lượng: cả 6 quạt cùng chạy, khí còn lạnh; cửa tầng 1 và tầng 3 mở.", 2, "trai")
GC = ["1. Báo cháy mở cửa, rồi quạt hút mới chạy (CB-SD mục 7); có nút mở tay ở quầy trực.",
      f"2. Thông thủy = 0,60 diện tích cửa, nhân hệ số lam, trừ chỗ bàn chắn.",
      "3. Dải 0,5 m phía trong cửa chớp để trống. Bàn, kệ, rèm không che.",
      "4. Xe chữa cháy đỗ nổ máy: không quay ống xả vào cửa chớp.",
      f"5. Không dùng D1, S1 để bù: đỉnh cửa cách miệng hút < 1,5 m (D.13 f).",
      "6. Lam gỗ: AI-05 yêu cầu đổi vật liệu không cháy. Giữ khe 500, không thu hẹp.",
      "7. Lưu lượng theo AI-06, chưa đối chiếu TCVN 5687, NFPA 92."]
h.chu(TX, (31000, y0), "GHI CHÚ", 3, "trai")
for i, t in enumerate(GC):
    h.chu(TX, (31000, y0 - 700 - i * 520), t, 2.2, "trai")
h.ten_hinh((24000, -14000), lop=TX)

# ================= MẶT CẮT NGANG NHÀ: kịch bản cháy tầng 3
g = b.hinh("CB-SD")
de = lambda x, y, t: g.chu(TX, (x, y), t, 3, "trai")
X, U = lambda y: 3400 + y, lambda z: 13600 + z
de(600, 29400, "1. MẶT CẮT NGANG NHÀ, TL 1:100: CHÁY TẦNG 3 (KỊCH BẢN C)")
ZM = k.cao_mai()
W0, W1 = -110, 24110
g.net(S, (X(-2600), U(-450)), (X(W0), U(-450)))
g.net(S, (X(W0), U(0)), (X(W1), U(0)))
g.net(S, (X(W1), U(-450)), (X(25000), U(-450)))
a, e = oy - r0, oy + r0
for z1, d in ((T2["cot_san"], T2["san_day"]), (T3["cot_san"], T3["san_day"]), (ZM, k.mai["day"])):
    for u, v in ((W0, a), (e, W1)):
        g.hcn(S, X(u), U(z1 - d), X(v), U(z1))
g.net(S, *[(X(oy - r0 * math.cos(math.pi * i / 16)), U(ZM + k.mai["vom"]["cao"] * math.sin(math.pi * i / 16))) for i in range(17)])
g.hcn(Z, X(-450), U(LAM["z"][0]), X(-250), U(LAM["z"][1]))
g.net(S, (X(W1), U(-450)), (X(W1), U(ZM)))
for t in (T1, T2, T3):
    g.net(S, (X(W1 - 220), U(t["cot_san"])), (X(W1 - 220), U(t["cot_san"] + t["cao"] - (200 if t is T3 else 150))))
for t, mo in ((T1, 1), (T2, 0), (T3, 1)):
    z = t["cot_san"]
    for y_ in (-110, 110):
        g.net(S, (X(y_), U(z + DINH * 1000)), (X(y_), U(z + t["cao"] - 200)))
    g.net(S, (X(-110), U(z + DINH * 1000)), (X(110), U(z + DINH * 1000)))
    g.net(S, (X(-110), U(z + DAY_CB)), (X(110), U(z + DAY_CB)))
    for j in range(6):
        zj = z + DAY_CB + 100 + j * 200
        g.net(S, *([(X(-90), U(zj)), (X(90), U(zj))] if mo else [(X(-12), U(zj - 95)), (X(12), U(zj + 95))]))
    g.net(Z, (X(110), U(z + YS * 1000)), (X(a - 300), U(z + YS * 1000)))
    g.net(Z, (X(e + 300), U(z + YS * 1000)), (X(W1 - 220), U(z + YS * 1000)))
for t in (T1, T2):                                          # màn hạ, miệng hút của tầng
    z = t["cot_san"]
    for y_ in (a - 300, e + 300):
        g.hcn(S, X(y_ - 40), U(z + DAY_MAN * 1000), X(y_ + 40), U(z + t["cao"] - 150))
    for y_ in (6400, 20000):
        g.net(S, (X(y_ - 350), U(z + 3250)), (X(y_ - 350), U(z + Z_MIENG * 1000)), (X(y_ + 350), U(z + Z_MIENG * 1000)), (X(y_ + 350), U(z + 3250)))
z3 = T3["cot_san"]
g.net(Z, (X(a - 300), U(z3 + YS * 1000)), (X(e + 300), U(z3 + YS * 1000)))
g.to(Z, [(X(110), U(z3 + YS * 1000)), (X(W1 - 220), U(z3 + YS * 1000)), (X(W1 - 220), U(ZM - 200)), (X(110), U(ZM - 200))], mau="DOTS")
for y_ in (6000, 14000):                                    # quạt mái; y 14000 thấy sau vòm
    g.hcn(S, X(y_ - 350), U(ZM - 200), X(y_ + 350), U(ZM + 250))
    if y_ == 6000:
        g.hcn(S, X(y_ - 600), U(ZM + 250), X(y_ + 600), U(ZM + 700))
        g.khoi(S, "quat", (X(y_), U(ZM + 1070)), goc=-90)
        mt(g, S, (X(y_), U(ZM + CAO_XA)), (X(y_), U(ZM + 2300)))
    mt(g, S, (X(y_), U(z3 + 3000)), (X(y_), U(ZM - 250)))
g.chu(TX, (X(7000), U(ZM + 1000)), "HK-3 đến 6", 2.2, "trai")
C = KB[4]
for z, x1 in ((0, 4200), (z3, 3600)):                       # gió vào
    for zz in (450, 1050):
        mt(g, S, (X(-1700), U(z + zz)), (X(x1 - (zz - 450)), U(z + zz)), s=150)
mt(g, S, (X(5200), U(900)), (X(7800), U(900)), (X(9600), U(1900)), (X(10400), U(4400)), (X(10400), U(9300)), s=150)
mt(g, S, (X(17200), U(900)), (X(15600), U(900)), (X(14200), U(1900)), (X(13600), U(4400)), (X(13600), U(9300)), s=150)
u, w = X(19500), U(z3)
g.net(S, (u - 350, w), (u - 180, w + 550), (u - 60, w + 280), (u, w + 850), (u + 90, w + 280), (u + 200, w + 520), (u + 350, w), kin=True)
g.net(Z, (u - 300, w + 700), (u - 750, U(z3 + YS * 1000)))
g.net(Z, (u + 300, w + 700), (u + 750, U(z3 + YS * 1000)))
for t, s_ in ((T1, f"Tầng 1 MỞ: {vn(C['q1'])} m³/s, {vn(C['v1'], 2)} m/s"), (T2, "Tầng 2 ĐÓNG (chỉ mở khi cháy tầng 2)"), (T3, f"Tầng 3 MỞ: {vn(C['q2'])} m³/s, {vn(C['v2'], 2)} m/s")):
    g.chu(TX, (X(600), U(t["cot_san"] + 1750)), s_, 2.2, "trai")
g.chu(TX, (X(oy), U(6700)), f"{vn(C['vo'], 2)} m/s", 2.2)
g.chu(TX, (X(oy), U(6300)), "qua ô", 2)
g.chu(TX, (X(10000), U(z3 + 3300)), f"LỚP KHÓI, hút {vn(V3)} m³/s", 2.2)
g.chu(TX, (X(19200), U(5700)), "Tầng 2: màn hạ, van đóng", 2.2)
g.chu(TX, (X(19200), U(1500)), "Gió qua phòng đọc vào ô", 2.2)
g.chu(TX, (X(-950), U(ZM + 350)), "Lam đứng", 2)
# cao độ, khoảng cách
g.kt_dung([U(DINH * 1000), U(Z_MIENG * 1000)], X(5750), X(5900), lop=KT)
g.chu(TX, (X(5300), U(3000)), "≥ 1,5 m", 2, "phai")
pA, pB = (X(W0), U(z3 + DINH * 1000)), (X(Y_QUAT), U(mai_xa))
g.net(KT, pA, pB)
gq = math.degrees(math.atan2(pB[1] - pA[1], pB[0] - pA[0]))
g.chu(TX, (X(2300), U(ZM + 900)), f"cách {vn(xa)} m ≥ 5 m", 2.2)
for t in (T1, T2, T3):
    g.cao_do((X(W1 + 700), U(t["cot_san"])), t["cot_san"], lop=KT)
    g.cao_do((X(W1 + 700), U(t["cot_san"] + 2500)), t["cot_san"] + 2500, lop=KT)
g.cao_do((X(W1 + 700), U(ZM)), ZM, lop=KT)
g.cao_do((X(-1900), U(DINH * 1000)), DINH * 1000, lop=KT, phia=-1)
g.cao_do((X(-1900), U(z3 + DINH * 1000)), z3 + DINH * 1000, lop=KT, phia=-1)

# ================= CHI TIẾT (phóng 4 lần so với mặt cắt, TL 1:25)
K = 4
de(600, 12300, "2. CỬA CHỚP TẦNG 2, 3: CẮT ĐỨNG, TL 1:25")
A = lambda y, z: (5600 + y * K, 4000 + z * K)
g.hcn(S, *A(-110, -150), *A(950, 0))
g.to(S, [A(-110, -150), A(950, -150), A(950, 0), A(-110, 0)], mau="AR-CONC")
g.hcn(S, *A(-110, 0), *A(110, DAY_CB))
g.to(S, [A(-110, 0), A(110, 0), A(110, DAY_CB), A(-110, DAY_CB)], mau="ANSI31")
for y_ in (-110, 80):
    g.hcn(S, *A(y_, DAY_CB), *A(y_ + 30, DAY_CB + CAO_CB))
for j in range(8):
    zj = DAY_CB + 75 + j * 150
    g.hcn(S, *A(-75, zj - 8), *A(65, zj + 8))
g.net(Z, A(75, DAY_CB), A(75, DAY_CB + CAO_CB))
g.hcn(S, *A(-110, DAY_CB + CAO_CB), *A(110, DAY_CB + CAO_CB + 70))
g.hcn(S, *A(-15, DAY_CB + CAO_CB + 70), *A(15, DAY_CB + CAO_CB + 450))
g.hcn(Z, *A(-450, -150), *A(-250, DAY_CB + CAO_CB + 450))
g.net(S, A(300, 0), A(300, 1200))
g.hcn(S, *A(275, 1200), *A(325, 1240))
mt(g, S, A(-700, 450), A(-130, 450), s=160)
mt(g, S, A(130, 450), A(900, 450), s=160)
for (yy, zz), (tx, tz), t, can in (((65, 1275), (480, 1275), "Cánh nhôm lật 90°", "trai"), ((75, 1050), (480, 1050), "Lưới côn trùng, hở ≥ 80 %", "trai"),
                                   ((300, 830), (480, 830), "Lan can, chừa 300", "trai"), ((110, 1385), (480, 1480), "Đố ngang đỡ kính trên", "trai"),
                                   ((-350, 1560), (-350, 1720), "Lam", "giua")):
    g.net(TX, A(yy, zz), A(tx - (15 if can == "trai" else 0), tz - (0 if can == "trai" else 20)))
    g.chu(TX, A(tx, tz + (15 if can != "trai" else 0)), t, 2, can)
for z_, t in ((0, "sàn"), (DAY_CB, "+0,15"), (DAY_CB + CAO_CB, "+1,35")):
    g.net(KT, A(-620, z_), A(-500, z_))
    g.chu(TX, A(-650, z_), t, 2, "phai")
g.chu(TX, A(520, 200), "để trống 0,5 m", 2, "trai")

de(13700, 12300, "3. MẶT BẰNG MỘT ĐOẠN CỬA, TL 1:25: VÌ SAO KHÔNG LẤY CẢ 45 m²")
B = lambda x, y: (14700 + x * K, 8900 + y * K)
g.hcn(S, *B(0, -60), *B(2400, 60))
for j in range(5):
    g.net(S, B(j * 600, -60), B(j * 600, 60))
g.net(Z, B(0, 75), B(2400, 75))
for j in range(4):
    g.hcn(Z, *B(250 + j * 600, -400), *B(350 + j * 600, -200))
    mt(g, S, B(600 * j + 560 if j < 3 else 2250, -420), B(600 * j + 560 if j < 3 else 2250, 260), s=140)
g.chu(TX, B(300, -500), "lam 100", 2)
g.chu(TX, B(1200, -500), "khe 500", 2)
g.chu(TX, B(1500, 330), "trong nhà", 2)
DT = [["Tầng", "Cụm", "Ô cửa (m²)", "Sau lam, bàn", "Thông thủy", "Cần ≥", "Khi dời bàn"]]
for t, n in (("T1", "1"), ("T2", "2"), ("T3", "3")):
    DT.append([n, str(len(CB[t])), vn(THO[t]), vn(F[t] / PHI), vn(F[t]), vn(CAN[t]), vn(F_SACH[t])])
g.bang(TB, (13700, 6100), [14, 14, 24, 26, 24, 18, 26], DT, cao=6.4, lop_chu=TX)
for i, t in enumerate(["Thông thủy = ô cửa × hệ số lam × 0,60 (khung, cánh, lưới che 40 %).", "Cần: lưu lượng lớn nhất chia vận tốc nhỏ hơn trong hai mức: 6 m/s và",
                       f"{vn(V50)} m/s (ứng với 50 Pa trên cửa thoát nạn). Tầng 2, 3 giả định bàn như tầng 1."]):
    g.chu(TX, (13700, 3200 - i * 400), t, 2, "trai")
g.ten_hinh((14500, 1300), lop=TX)

# ================= BẢNG
X2 = 31000
de(X2, 29400, "4. CÂN BẰNG KHÍ TỪNG KỊCH BẢN")
CBG = [["Kịch bản", "Lúc", "Hút (m³/s)", "Ra = vào (kg/s)", "Cửa T1 (m³/s)", "Cửa tầng cháy", "m/s lớn nhất", "Pa"]]
for x in KB:
    CBG.append([x["ten"], "nóng" if x["nhiet"] else "lạnh", vn(x["ra"]), vn(x["m"]), vn(x["q1"]), f"{x['tang']}: {vn(x['q2'])}" if x["tang"] else "-",
                vn(max(x["v1"], x["v2"]), 2), vn(x["dp"])])
CBG.append(["E, kẹt 1 cụm mỗi tầng", "lạnh", vn(KET["ra"]), vn(KET["m"]), vn(KET["q1"]), f"T3: {vn(KET['q2'])}", vn(v_ket, 2), vn(KET["dp"])])
CBG.append(["Giới hạn", "", "", "", "", "", "≤ 6", "≤ 50"])
g.bang(TB, (X2, 29000), [38, 14, 20, 26, 24, 24, 24, 12], CBG, cao=6.4, lop_chu=TX)
yy = 29000 - len(CBG) * 640 - 350
for i, t in enumerate(["Lạnh: quạt vừa chạy, khí 20 °C, khối lượng lớn nhất. Nóng: nhiệt làm khói nở, gió vào ít hơn nhiệt (kW) / 353.",
                       f"A, B, C, E: {ng(Q1)} kW theo khói {vn(G1, 2)} kg/s ở {T_KHOI} °C; D: {ng(QC2)} kW (số của AI-06).",
                       f"D: cột khói cuốn {vn(m_cot)} kg/s trước khi tới sàn tầng 3. Cửa tầng 1 cấp đủ ở {vn(v_cot, 2)} m/s, mất {vn(dp_cot)} Pa.",
                       f"Trung bình trước mặt cửa khi đã có khói: {vn(v_mat, 2)} m/s; NFPA 92 giới hạn khoảng 1,02 m/s ở chỗ chạm cột khói (chưa có bản gốc)."]):
    g.chu(TX, (X2, yy - i * 410), t, 2, "trai")
yy -= 2350
de(X2, yy, "5. CÁCH KHÁC ĐÃ XÉT")
cach = lambda c: Z_MIENG - (c["be"] + c["cao"]) / 1000
LOAI = [["Cách", "Kiểm", "Kết luận"],
        ["Cửa sổ S1 lắp mô tơ", f"Đỉnh +{vn((S1['be'] + S1['cao']) / 1000, 2)}, thấp hơn miệng hút {vn(cach(S1), 2)} m < 1,5 m", "Loại (D.13 f)"],
        ["Cửa chính D1 tự mở", f"Đỉnh +{vn(D1['cao'] / 1000, 2)}, thấp hơn miệng hút {vn(cach(D1), 2)} m < 1,5 m; ở tầng 1", "Loại (D.13 f)"],
        ["Quạt cấp bù", f"{vn(V12 + V3)} m³/s, khoảng {vn(P_QUAT, 0)} kW, thêm ống EI 30 và nguồn dự phòng", "Dự phòng"],
        ["Cửa chớp chân vách Nam", f"Đỉnh +{vn(DINH, 2)}, không cần quạt, mở được bằng pin", "CHỌN"]]
g.bang(TB, (X2, yy - 400), [40, 108, 34], LOAI, cao=6.4, lop_chu=TX)
yy -= 400 + len(LOAI) * 640 + 700
de(X2, yy, "6. YÊU CẦU CHẾ TẠO, LẮP ĐẶT CỬA CHỚP")
for i, t in enumerate([f"Diện tích thông thủy đo thực ≥ 60 % ô cửa, kể cả lưới; hệ số lưu lượng ≥ {vn(CD)} (kết quả thử của nhà sản xuất).",
                       "Mỗi cụm chia hai nửa, mỗi nửa một cơ cấu 24 V và công tắc báo mở hết: kẹt một nửa vẫn còn nửa kia.",
                       f"Mở hết trong 60 s. Pin trong tủ đủ mở {N_CUM} cụm khi mất cả hai nguồn. Tổng khoảng {vn(P_CUA, 2)} kW, nằm trong 1,5 kW AI-06 đã khai.",
                       "Nhôm hoặc thép, không cháy. Đóng kín mưa; cánh nghiêng ra ngoài khi đóng. Đố ngang +1,35 đỡ phần kính trên, kết cấu kiểm.",
                       "Tầng 2, 3: có lan can phía trong; cánh mở không cho lọt người. Tầng 1: chốt chống cạy khi đóng.",
                       "Thử 6 tháng một lần cùng quạt hút: đo vận tốc ở ba cụm, đo lực mở cửa thang."]):
    g.chu(TX, (X2, yy - 550 - i * 430), f"{i + 1}. {t}", 2, "trai")
yy -= 550 + 6 * 430 + 500

X3 = 50400
de(X3, 29400, "7. LIÊN ĐỘNG CỬA CHỚP")
LD = [["Báo cháy", "Cửa T1", "Cửa T2", "Cửa T3", "Rồi mới chạy"],
      ["Tầng 1", "Mở", "-", "-", "HK-1, 2"], ["Tầng 2", "Mở", "Mở", "-", "HK-1, 2"], ["Tầng 3", "Mở", "-", "Mở", "HK-3 đến 6"],
      ["Đầu báo vòm", "Mở", "-", "Mở", "HK-3 đến 6"], ["Mở tay, quầy trực", "Chọn", "Chọn", "Chọn", "Chọn"]]
g.bang(TB, (X3, 29000), [36, 24, 24, 24, 40], LD, cao=6.4, lop_chu=TX)
for i, t in enumerate(["Không mở cửa chớp ở tầng nằm trên tầng cháy: khói theo mặt ngoài không bị hút vào.",
                       "Ngoại lệ: cháy dưới ô thông tầng, quạt mái hút ở tầng 3 nên cửa tầng 3 phải mở.",
                       "Sau 60 s còn thiếu không quá 1 cụm mỗi tầng: vẫn chạy quạt, báo lỗi. Thiếu hơn: chưa chạy, người trực xử lý."]):
    g.chu(TX, (X3, 24800 - i * 410), t, 2, "trai")

yc = lambda muc, dieu, trich, can, tk, dat, **o: {"muc": muc, "can_cu": dieu if dieu[:2] == "NF" else V06 + dieu, "trich": trich, "yeu_cau": can, "thiet_ke": tk, "dat": dat, **o}
Y = [
    yc("Phải cấp bù", "D.14.5", "phải thiết kế cấp không khí vào theo cơ chế tự nhiên hoặc cưỡng bức", "Bù phần khí bị hút", f"Tự nhiên, {N_CUM} cụm cửa chớp", N_CUM > 0),
    yc("Vị trí", "D.10 i)", "nằm dưới lớp khói khi có cháy, được bảo vệ bởi hệ thống hút xả khói và cấp không khí chống khói", f"Dưới +{vn(YS)}",
       f"+{vn(DAY_CB / 1000, 2)} đến +{vn(DINH, 2)}", DINH <= YS),
    yc("Diện tích dưới lớp khói", "D.14.5 a)", "Tổng diện tích thông khí của các lỗ mở (phần ô cửa, cửa sổ, khe hở nằm dưới biên dưới của tầng khói)",
       "T1 {}; T2 {}; T3 {} m²".format(*(vn(CAN[t]) for t in CHON)), "{}; {}; {} m² thông thủy".format(*(vn(F[t]) for t in CHON)), all(F[t] >= CAN[t] for t in CHON)),
    yc("Vận tốc qua cửa", "D.14.5 a)", "yêu cầu vận tốc dòng không khí đi qua các lỗ cửa không vượt quá 6 m/s", "≤ 6 m/s", f"{vn(v_tt, 2)}; kẹt cụm {vn(v_ket, 2)} m/s", max(v_tt, v_ket) <= 6),
    yc("Áp trên cửa thoát nạn", "D.12 d)", "Áp suất dư trên các cửa đóng của lối ra thoát nạn không được vượt quá 50 Pa", "≤ 50 Pa",
       f"{vn(dp_max)}; kẹt cụm {vn(KET['dp'])} Pa", max(dp_max, KET["dp"]) <= 50),
    yc("Cửa gió tới miệng hút", "D.13 f)", "không nhỏ hơn 1,5 m theo phương đứng", "≥ 1,5 m", f"{vn(Z_MIENG - DINH, 2)} m", Z_MIENG - DINH >= 1.5),
    yc("Cửa gió tới chỗ xả khói", "D.13 c)", "Các cửa lấy không khí bên ngoài phải bố trí cách cửa xả khói của hệ thống hút xả khói không nhỏ hơn 5 m", "≥ 5 m", f"{vn(xa)} m (cửa T3, HK-3)", xa >= 5),
    yc("Tự mở khi cháy", "D.14.5 a)", "có thể thông với không khí bên ngoài (mở khi có cháy)", "Mở khi có cháy", "Báo cháy mở, pin dự phòng", True),
    yc("Chắc chắn hoạt động", "D.1.3", "phải luôn bảo đảm hoạt động đúng thiết kế khi có cháy", "Hỏng một phần vẫn đạt", "Kẹt 1 cụm mỗi tầng vẫn đạt", v_ket <= 6 and KET["dp"] <= 50),
    yc("Không thổi vỡ cột khói", "NFPA 92", "chưa có bản gốc", "≤ 1,02 m/s (trí nhớ nghề)", f"{vn(v_mat, 2)} m/s trước mặt cửa", None),
]
de(X3, 23000, "8. YÊU CẦU CHÍNH (QCVN 06:2022/BXD)")
ket = {True: "Đạt", None: "Chờ gốc", False: "KHÔNG"}
g.bang(TB, (X3, 22600), [38, 18, 36, 44, 16], [["Mục", "Căn cứ", "Cần", "Thiết kế", "Kết luận"]]
       + [[y_["muc"], y_["can_cu"].replace(V06, ""), y_["yeu_cau"], y_["thiet_ke"], ket[y_["dat"]]] for y_ in Y], cao=6.4, cao_chu=2, lop_chu=TX)
yy = 22600 - (len(Y) + 1) * 640 - 900
de(X3, yy, "9. KHÁC SỐ CỦA AI-06")
KH = [["Mục", "AI-06", "AI-09", "Vì"],
      ["Diện tích tính T1 / T3 (m²)", "45,0 / 33,6", f"{vn(F['T1'])} / {vn(F['T3'])}", "Khung, cánh, lam, bàn"],
      ["Vận tốc lớn nhất (m/s)", "0,98", vn(v_tt, 2), "Như trên"],
      ["Áp lớn nhất (Pa)", "1,6", vn(dp_max), "Như trên"],
      ["Lực mở cửa D1 (N)", "31 (cánh 0,7)", vn(luc["D1"], 0), "Cánh 0,9 × 2,6"]]
g.bang(TB, (X3, yy - 400), [46, 30, 34, 42], KH, cao=6.4, lop_chu=TX)
g.chu(TX, (X3, yy - 400 - len(KH) * 640 - 350), "Kết luận của AI-06 (đạt) vẫn đúng. Vị trí, kích thước, số cụm giữ nguyên.", 2, "trai")

b.khai("cap-bu", Y,
       thong_so={"dem": {"mieng-cap": len(ds_cb)}, "cum_toan_nha": N_CUM, "F_o_cua_m2": {t: round(v, 1) for t, v in THO.items()},
                 "F_thong_thuy_m2": {t: round(v, 1) for t, v in F.items()}, "L_bu_max_m3s": round(max(x["ra"] for x in KB), 1), "m_max_kgs": round(max(x["m"] for x in KB), 1),
                 "v_max_ms": round(v_tt, 2), "dP_max_Pa": round(dp_max, 1), "luc_mo_D1_N": round(luc["D1"])},
       giao={"dien": {"P_kW": 0, "ghi": f"Cơ cấu mở {N_CUM} cụm khoảng {P_CUA:.2f} kW, 24 V, pin; đã nằm trong 1,5 kW hệ khoi khai, không cộng lần hai. Tín hiệu báo mở hết từng nửa cụm đưa về tủ quạt khói."},
             "lien_dong": [["báo cháy", "cửa cấp bù tự nhiên"]]},
       can_quyet=[
           "Bàn khu đọc nhóm tầng 1: 4 bàn đặt cách kính 90 mm, chắn 7,8 m cửa chớp CB-5, CB-6. (a) Dời vào trong 0,45 m, còn lối khoảng 0,7 m tới hàng bàn tròn, đề nghị làm. "
           "(b) Để nguyên: số liệu đã trừ nên vẫn đạt, nhưng gió thổi thẳng vào người ngồi và giấy tờ, dễ bị chặn thêm.",
           f"Tầng 2, 3 chưa có bản bố trí đồ: đang giả định như tầng 1. Khi có bản bố trí, đồ chắn cửa chớp không được nhiều hơn mức đã trừ (3,9 m ở tầng 2; 7,8 m ở tầng 3).",
           "Lam gỗ mặt Nam: theo AI-05 phải đổi nhôm, thép. Giữ lam rộng 100, cách 600. Dày hơn thì phải tính lại; bỏ lam ở dải +0,15 đến +1,35 trước cửa chớp thì thông thủy tăng 1/5.",
           f"Giữ cấp bù tự nhiên, hay dùng quạt: quạt giữ nguyên vách kính nhưng thêm khoảng {vn(P_QUAT, 0)} kW, ống EI 30, nguồn dự phòng. Đang lấy tự nhiên.",
           "Cửa chớp kẹt: AI-06 ghi đủ cửa mở mới chạy quạt. Đề nghị cho thiếu 1 cụm mỗi tầng vẫn chạy (đã tính đạt), vì một cơ cấu hỏng không nên làm mất cả hệ hút khói. Hệ điện lập trình theo mức này.",
           "Gió ngoài trời chưa tính: gió Nam đẩy thêm khí vào, gió Bắc hút ngược ở mặt Nam. Mọi cửa đều ở một mặt nên phải kiểm bằng mô hình; nếu không đạt thì thêm cụm mặt Đông hoặc Tây.",
           "Cần bản gốc NFPA 92 (hoặc tiêu chuẩn được chấp nhận) để kết luận vận tốc gió chạm cột khói, và TCVN 5687 cho lưu lượng của hệ khoi. Lưu lượng đổi thì tính lại bảng này.",
           "Lan can tầng 2, 3 sau cửa chớp: chiều cao, khe hở theo quy chuẩn an toàn sử dụng nhà, kho chưa có bản gốc; kiến trúc quyết định."])
