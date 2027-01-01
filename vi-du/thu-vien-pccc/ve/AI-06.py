# AI-06: thoát khói. Mặt bằng tầng 1, sơ đồ nguyên lý và bảng tính cho ba tầng.
import math
from shapely.geometry import Point, box

V06 = "QCVN 06:2022/BXD "
S, Z, TX, KT, TB, EL = "F-SMOK", "F-ZONE", "F-TEXT", "F-DIMS", "F-TABL", "F-ELEC"
vn = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
ng = lambda v: f"{v:,.0f}".replace(",", " ")
tron = lambda v: ng(round(v, -2))
MO = ("101", "102", "103", "104", "105")
khu, p106 = p.khu("T1", *MO), p.phong("T1", "106")
A_khu = khu.area / 1e6
O = k.mai["trong"][0]
(ox, oy), r0 = O["tam"], O["r"]
RM = r0 + 300                                               # màn ngăn khói quanh mép ô thông tầng
T1, T2, T3 = k.tang["T1"], k.tang["T2"], k.tang["T3"]
TRAN = (T2["cot_san"] - T2["san_day"]) / 1000               # cao trần tầng 1 (tầng 2 như vậy)
TRAN3 = (T3["cot_san"] + T3["cao"] - k.mai["day"]) / 1000

# ================= lưu lượng khói
YS, DAY_MAN = 2.5, 2.45                                     # biên dưới lớp khói (4.35 c); mép dưới màn khi hạ
PF, KS = 12.0, 1.0                                          # chu vi cháy: lấy trần của 0,38·√A ≤ 12 m
RO_KHOI, T_KHOI = .51, 450                                  # khói chất cháy rắn theo cách tính TCVN 5687
CP, T0, G = 1.0, 293.0, 9.81
pf_tinh = .38 * math.sqrt(A_khu)
G1 = 678.8 * PF * YS ** 1.5 * KS / 3600                     # kg/s, cháy dưới sàn, từng tầng
V1 = G1 / RO_KHOI                                           # m3/s ở 450 °C
Q_CHAY = 2500.0                                             # kW, băng ghế và cây dưới ô thông tầng (chọn)
Qc = .7 * Q_CHAY
Z2 = T3["cot_san"] / 1000 + YS                              # từ sàn tầng 1 tới biên khói tầng 3
G2 = .071 * Qc ** (1 / 3) * Z2 ** (5 / 3) + .0018 * Qc      # NFPA 92, cột khói đối xứng trục
dT2 = Qc / (CP * G2)
V2 = G2 * (T0 + dT2) / 353
dT1 = Qc / (CP * G1)
RO_RI = {"duoi": 1.15, "mai": 1.10}                         # rò ống, van đóng của tầng kia (giả định)
NQ, NM = 2, 8                                               # quạt, miệng mỗi tầng 1, 2
NQ3, NM3 = 4, 12
lam_tron = lambda m3s: math.ceil(m3s * 3600 / 500) * 500
L12, L3 = lam_tron(V1 * RO_RI["duoi"] / NQ), lam_tron(V2 * RO_RI["mai"] / NQ3)   # m3/h mỗi quạt
V12, V3 = NQ * L12 / 3600, NQ3 * L3 / 3600                  # m3/s cả cụm
q1, q3 = V1 / NM, V2 / NM3
hut_max = lambda d, dT: 4.16 * d ** 2.5 * math.sqrt(dT / T0)   # lưu lượng tối đa một miệng, không hút thủng lớp khói
Z_MIENG = 3.75
h1, h3 = hut_max(Z_MIENG - YS, dT1), hut_max(TRAN3 - T3["cot_san"] / 1000 - YS, dT2)
D_cot = .5 * T3["cot_san"] / 1000                           # đường kính cột khói khi qua sàn tầng 3

# ================= ống, áp, công suất
CO = {1: (500, 500), 2: (800, 500), 3: (1000, 600), 4: (1000, 600)}
W1, E1 = 17150, 29250                                       # tim trục ống Tây, Đông
YN, YR = 24110, 25010                                       # mặt ngoài tường Bắc, mép giếng ngoài
MIENG = {"W": [(4000, 6400), (10500, 6400), (W1, 12500), (W1, 20000)],
         "E": [(44000, 6400), (37500, 6400), (E1, 12500), (E1, 20000)]}
GOC = {"W": (W1, 6400), "E": (E1, 6400)}
VAN = {"W": (W1, 23400), "E": (E1, 23400)}


def doan(s):
    """[(đường, số miệng đã gom)] từ miệng xa nhất tới giếng."""
    a, b_, c, d = MIENG[s]
    return [([a, b_], 1), ([b_, GOC[s], c], 2), ([c, d], 3), ([d, (d[0], YR - 450)], 4)]


dai = lambda ds: sum(math.dist(a, b_) for a, b_ in zip(ds, ds[1:])) / 1000
v_ong = {n: n * q1 / (CO[n][0] * CO[n][1] / 1e6) for n in CO}
dh = lambda a, b_: 2 * a * b_ / (a + b_) / 1000


def ap(ds, zeta):
    """Pa với không khí lạnh 1,2 kg/m3; ds: [(L, cạnh, cạnh, v)]; zeta: [(hệ số, v)]. Ma sát 0,02, dự trữ 20 %."""
    return 1.2 * .6 * (sum(.02 * L / dh(a, c) * v * v for L, a, c, v in ds) + sum(z * v * v for z, v in zeta))


DUNG, GIENG = (T3["cot_san"] + T3["cao"]) / 1000 + .9 - 2.95, (1000, 900)
v_g = L12 / 3600 / (GIENG[0] * GIENG[1] / 1e6)
P12 = max(ap([(dai(d), *CO[n], v_ong[n]) for d, n in doan(s)] + [(DUNG, *GIENG, v_g)],
             [(1.5, v_ong[1]), (.5, v_ong[2]), (.3, v_ong[2]), (.3, v_ong[3]), (.5, v_ong[4]), (1.2, v_g), (1.5, v_g)]) for s in "WE")
ONG3 = (1200, 900)
v3 = L3 / 3600 / (ONG3[0] * ONG3[1] / 1e6)
v_lo3 = q3 / .49
P3 = ap([(16, *ONG3, v3)], [(1.5, v_lo3), (.8, v3), (1.5, v3)])
tron_tren = lambda v, b_: math.ceil(v / b_) * b_
AP12, AP3 = tron_tren(P12, 50), tron_tren(P3, 50)
DC = (5.5, 7.5, 11, 15, 18.5, 22, 30, 37)
dong_co = lambda L, H: next(x for x in DC if x >= 1.15 * L / 3600 * H / .6 / 1000)   # hiệu suất 0,6; dự trữ 15 %, khởi động lạnh
kW12, kW3, kW_PHU = dong_co(L12, AP12), dong_co(L3, AP3), 1.5
P_kW = NQ * kW12 + NQ3 * kW3 + kW_PHU
T_tron = 20 + G1 * (T_KHOI - 20) / (V3 * 353 / 393)   # °C, cháy tầng 3, 4 quạt mái cùng chạy

# ================= cấp bù: cửa chớp chân vách kính phía Nam, mở tự động
CAO_CB, DAY_CB = 1200, 150
vach = lambda t: sorted([(min(c["a"][0], c["b"][0]), max(c["a"][0], c["b"][0])) for c in k.cua(t) if c["loai"] == "vach"])
LUI = 250                                                   # chừa khung hai đầu mỗi vách
CB = {"T1": [(a + LUI, c - LUI) for a, c in vach("T1")]}
CB["T2"] = [(a + LUI, c - LUI) for a, c in (vach("T2")[i] for i in (1, 4))]
CB["T3"] = [(a + LUI, c - LUI) for a, c in (vach("T3")[i] for i in (0, 1, 4, 5))]
F = {t: sum(c - a for a, c in ds) * CAO_CB / 1e6 for t, ds in CB.items()}
F_lo = math.pi * r0 ** 2 / 1e6
CD = .6


def chia(hut_duoi, hut_tren, F_tren):
    """Chia gió bù giữa cửa tầng 1 (qua ô thông tầng) và cửa của tầng đang hút. m3/s ở 20 °C."""
    a, c = 0.0, hut_tren
    for _ in range(60):
        q = (a + c) / 2
        if ((hut_duoi + q) / F["T1"]) ** 2 + (q / F_lo) ** 2 < ((hut_tren - q) / F_tren) ** 2:
            a = q
        else:
            c = q
    return q


q_lo = chia(V12, V3, F["T3"])                               # mọi quạt cùng chạy, hút khí lạnh: bất lợi nhất
q_lo2 = chia(0, V12, F["T2"])
v_cb = {"T1": (V12 + q_lo) / F["T1"], "T3": (V3 - q_lo) / F["T3"], "ô": q_lo / F_lo, "T2": (V12 - q_lo2) / F["T2"]}
v_max = max(v_cb.values())
dp = .6 * ((v_cb["T3"]) / CD) ** 2
CUA_W, CUA_H = .7, 2.2                                      # một cánh D2, D3
F_cua = 30 + CUA_W * CUA_H * dp * CUA_W / (2 * (CUA_W - .08))   # N, tay co thủy lực lấy 30 N
DINH_CB = (DAY_CB + CAO_CB) / 1000

# ================= thông gió tự nhiên phòng 106; quãng cách khác
s1 = next(c for c in k.cua("T1") if c["ma"] == "S1" and 30000 < c["a"][0] < 38000)
L106 = 8.0                                                  # tường ngoài theo tim trục
can106, co106 = .24 * L106, s1["rong"] / 2000
sau106 = (p106.bounds[3] - p106.bounds[1]) / 1000
QM = [(12000, 6000), (12000, 14000), (36000, 6000), (36000, 14000)]   # quạt mái, tim
M3 = [(x + d, y) for x, y in QM for d in (-8000, 0, 8000)]
xa_xa = min(math.hypot(y + 110, T3["cot_san"] + T3["cao"] + 1500 - T3["cot_san"] - DAY_CB - CAO_CB) for _, y in QM) / 1000
vom_m = min(math.dist((x, y), (ox, oy)) for x, y in M3) - r0
print(f"A {A_khu:.1f} m2, Pf tính {pf_tinh:.2f}; G1 {G1:.2f} kg/s V1 {V1:.2f} m3/s dT {dT1:.0f}; G2 {G2:.1f} kg/s dT {dT2:.0f} V2 {V2:.1f}; cột khói D {D_cot:.1f}")
print(f"L12 {L12} L3 {L3}; V12 {V12:.1f} V3 {V3:.1f}; miệng {q1:.2f}/{h1:.2f} {q3:.2f}/{h3:.2f}; v ống {v_ong} giếng {v_g:.1f} mái {v3:.1f}")
print(f"P12 {P12:.0f} P3 {P3:.0f} Pa; kW {kW12} {kW3} tổng {P_kW}; T quạt mái {T_tron:.0f}")
print("F", F, F_lo, "v", v_cb, f"dp {dp:.1f} Pa F {F_cua:.0f} N; 106 cần {can106:.2f} có {co106:.2f} sâu {sau106:.1f}; xả cách cửa gió {xa_xa:.1f}; vòm {vom_m:.0f}")

# ================= MẶT BẰNG TẦNG 1
h = b.hinh("HK-T1")
h.da_giac(Z, khu.buffer(-120))
h.da_giac(Z, p106.buffer(-120))
man = Point(ox, oy).buffer(RM, quad_segs=4)
h.tron(Z, (ox, oy), r0)
h.da_giac(S, man)
h.da_giac(S, man.buffer(-90))


def ong(s):
    for d, n in doan(s):
        r = CO[n][0] / 2
        for a, c in zip(d, d[1:]):
            if a[1] == c[1]:
                x0, x1 = sorted((a[0], c[0]))
                dx = CO[n][0] / 2 if c == GOC[s] else 0
                h.net(S, (x0 - (dx if c[0] == x0 else 0), a[1] - r), (x1 + (dx if c[0] == x1 else 0), a[1] - r))
                x0, x1 = (x0 + dx, x1) if c[0] == x0 and dx else (x0, x1 - dx)
                h.net(S, (x0, a[1] + r), (x1, a[1] + r))
            else:
                tren = CO[4][0] / 2 if n == 4 else r
                for q in (-tren, tren):
                    day = a[1] - r if a == GOC[s] and (q > 0) == (s == "W") else a[1] + r if a == GOC[s] else a[1]
                    h.net(S, (a[0] + q, day), (a[0] + q, c[1]))


for s in "WE":
    ong(s)
    x, t = GOC[s][0], MIENG[s]
    e = -1 if s == "W" else 1
    r = CO[1][0] / 2
    h.net(S, (t[0][0] + e * r, 6400 - r), (t[0][0] + e * r, 6400 + r))
    for (c, n) in ((t[1], 2), (t[2], 3)):
        R = CO[n][0] / 2
        if n == 2:
            h.net(S, (c[0], c[1] - R), (c[0], c[1] + R))
        else:
            h.net(S, (c[0] - R, c[1]), (c[0] + R, c[1]))
    h.hcn(S, x - 550, YN, x + 550, YR)
    h.net(S, (x - 550, YN), (x + 550, YR))
    h.net(S, (x - 550, YR), (x + 550, YN))
ds_m = MIENG["W"] + MIENG["E"]
for c in ds_m:
    h.khoi(S, "mieng-hut", c)
for c in VAN.values():
    h.khoi(S, "van-ngan-chay", c)
ds_cb = []
for i, (a, c) in enumerate(CB["T1"]):
    h.hcn(S, a, -70, c, 70)
    n = int((c - a) / 500)
    for j in range(n):
        x = a + (j + .5) * (c - a) / n
        h.net(S, (x - 90, -70), (x + 90, 70))
    m = (a + c) / 2
    ds_cb.append((m, -700))
    h.khoi(S, "mieng-cap", ds_cb[-1])
    h.net(S, (m, -1700), (m, -950))
    h.net(S, (m - 90, -1130), (m, -950), (m + 90, -1130))
    h.chu(TX, (m, -2050), f"CB-{i + 1}: {vn((c - a) / 1000)} × {vn(CAO_CB / 1000)} m", 2)
GM = tron(q1 * 3600)
for c, p_, can in ((MIENG["W"][0], (4000, 7050), "giua"), (MIENG["W"][1], (13200, 7150), "giua"), (MIENG["W"][2], (17850, 13000), "trai"),
                   (MIENG["W"][3], (17850, 20650), "trai"), (MIENG["E"][0], (44000, 7100), "giua"), (MIENG["E"][1], (37500, 7150), "giua"),
                   (MIENG["E"][2], (29950, 13300), "trai"), (MIENG["E"][3], (28550, 20650), "phai")):
    i = ds_m.index(c) + 1
    h.chu(TX, p_, f"M{i}: {GM} m³/h", 2, can)
co = lambda n: f"{CO[n][0]}×{CO[n][1]}"
for x, n in ((7250, 1), (13500, 2), (40750, 1), (33500, 2)):
    h.chu(TX, (x, 6400), co(n), 2)
h.chu(TX, (17900, 7600), co(2), 2, "trai")
h.chu(TX, (29950, 7600), co(2), 2, "trai")
h.chu(TX, (17850, 16900), co(3), 2, "trai")
h.chu(TX, (28550, 16900), co(3), 2, "phai")
for s, t, e, can in (("W", "HK-1", -1, "phai"), ("E", "HK-2", 1, "trai")):
    x = GOC[s][0]
    u = x + e * 900
    h.net(TX, (x + e * 550, 24700), (u, 26300), (u + e * 300, 26300))
    for j, d in enumerate([f"GIẾNG {t}: trong {GIENG[0]}×{GIENG[1]}, EI 120, ốp ngoài tường, lên quạt mái",
                           f"{ng(L12)} m³/h, {vn(v_g)} m/s; van EI 45 thường đóng, mở ở tầng cháy"]):
        h.chu(TX, (u + e * 400, 26300 - j * 420), d, 2, can)
h.net(TX, (ox + RM * .7071, oy - RM * .7071), (27600, 8600), (28000, 8100))
h.chu(TX, (25900, 7700), "MÀN NGĂN KHÓI E 45", 2.2)
h.chu(TX, (25900, 7300), f"hạ tới +{vn(DAY_MAN, 2)}, cuốn dưới sàn tầng 2", 2)
h.chu(TX, (ox, 5000), f"VÙNG KHÓI 1: {vn(A_khu)} m²", 2.8)
h.chu(TX, (ox, 4500), f"biên khói ≥ +{vn(YS)}; hút {tron(V1 * 3600)} m³/h ở {T_KHOI} °C", 2)
h.chu(TX, (34000, 19600), "106: THÔNG GIÓ TỰ NHIÊN", 2.2)
h.chu(TX, (34000, 19200), f"cần cửa mở {vn(can106, 2)} m, hiện {vn(co106)} m: ĐỔI CỬA", 2)
sx = (s1["a"][0] + s1["b"][0]) / 2
h.net(TX, (sx, 24150), (sx, 25000), (sx + 700, 25000))
h.chu(TX, (sx + 800, 25000), "S1 phòng 106: đổi cửa trượt sang mở quay, đủ 3,0 m", 2, "trai")
KX = [0, 4000, 10500, W1, E1, 37500, 44000, 48000]
h.kt_ngang(KX, -3100, -2400, lop=KT)
h.kt_dung([0, 6400, 12500, 20000, 24000], -1900, -700, lop=KT)

# --- chú thích, bảng
y0 = -7600
h.chu(TX, (-8600, y0), "KÝ HIỆU (tầng 1 / toàn nhà)", 3, "trai")
CT = [("mieng-hut", f"Miệng hút khói 700×700, cổ hướng lên, miệng +{vn(Z_MIENG, 2)}: {NM} / {2 * NM + NM3}"),
      ("van-ngan-chay", "Van ngăn cháy thường đóng EI 45: 2 / 4"),
      ("mieng-cap", f"Cụm cửa chớp cấp bù, mở tự động: {len(CB['T1'])} / {sum(map(len, CB.values()))}")]
for i, (kh, t) in enumerate(CT):
    h.khoi(S, kh, (-8300, y0 - 700 - i * 650), chu_thich=True)
    h.chu(TX, (-7700, y0 - 700 - i * 650), t, 2.2, "trai")
y = y0 - 700 - 3 * 650
h.hcn(S, -8550, y - 120, -8050, y + 120)
h.chu(TX, (-7700, y), "Ống khói thép bọc EI 30, đỉnh ống +3,25, đáy ≥ +2,65", 2.2, "trai")
h.net(S, (-8550, y - 650), (-8050, y - 650))
h.net(S, (-8550, y - 740), (-8050, y - 740))
h.chu(TX, (-7700, y - 690), "Màn ngăn khói tự động: 1 / 2 vòng", 2.2, "trai")
h.net(Z, (-8550, y - 1340), (-8050, y - 1340))
h.chu(TX, (-7700, y - 1340), "Ranh vùng khói; mép ô thông tầng ở sàn trên", 2.2, "trai")
h.chu(TX, (-8600, y - 2050), "Tầng 2 như tầng 1. Tầng 3 hút bằng 4 quạt mái: xem HK-SD.", 2.2, "trai")

mau = [["Mục", "Cần", "Thiết kế", "Kết luận", "QCVN 06"],
       ["Diện tích vùng khói", "≤ 3 000 m²", f"{vn(A_khu)} m²", "Đạt", "D.4 b"],
       ["Một miệng phục vụ", "≤ 1 000 m²", f"{vn(A_khu / NM)} m²", "Đạt", "D.7"],
       ["Màn: cao làm việc", f"≥ {vn(TRAN - YS, 2)} m (lớp khói)", f"{vn(TRAN - DAY_MAN, 2)} m", "Đạt", "4.35 c"],
       ["Miệng hút cao hơn cửa gió", "≥ 1,5 m", f"{vn(Z_MIENG - DINH_CB, 2)} m", "Đạt", "D.13 f"],
       ["Áp chênh trên cửa thoát", "≤ 50 Pa", f"{vn(dp)} Pa", "Đạt", "D.12 d"],
       ["Cửa mở phòng 106", f"≥ {vn(can106, 2)} m", f"{vn(co106)} m", "KHÔNG: sửa KT", "D.2 CT 3"]]
h.bang(TB, (12200, y0 + 200), [44, 42, 30, 30, 22], mau, cao=6.5, lop_chu=TX)
GC = ["1. Nhà cao 9,75 m, không hầm, không thang N2, N3: không cần tăng áp (D.10).",
      "2. Trình tự: hạ màn, mở van tầng cháy, mở cửa chớp, sau đó mới chạy quạt.",
      "3. Cháy ở tầng nào chỉ mở van tầng đó; tắt thông gió, điều hòa (D.1.4).",
      "4. Ống đi dưới dầm (+3,500) và dưới ống nước DN80 (+3,400) cạnh trục C.",
      "5. Không kê kệ, bàn sát cửa chớp dưới 0,5 m; không che miệng hút.",
      "6. Trong vòng màn: chỉ ghế, cây như kiến trúc; không thêm kệ, quầy.",
      "7. Lưu lượng chưa đối chiếu TCVN 5687, NFPA 92 bản gốc."]
h.chu(TX, (31000, y0), "GHI CHÚ", 3, "trai")
for i, t in enumerate(GC):
    h.chu(TX, (31000, y0 - 700 - i * 520), t, 2.2, "trai")
h.ten_hinh((24000, -14000), lop=TX)

# ================= SƠ ĐỒ VÀ TÍNH TOÁN
g = b.hinh("HK-SD")
de = lambda x, y, t: g.chu(TX, (x, y), t, 3, "trai")
X = lambda x: 2900 + x * .43
U = lambda z: 15600 + z * .78                               # z mm → tung độ sơ đồ
de(700, 29300, "1. SƠ ĐỒ NGUYÊN LÝ (nhìn từ phía Nam)")
xo0, xo1 = ox - r0, ox + r0
g.net(S, (X(-1500), U(0)), (X(49500), U(0)))
for t in (T2, T3):
    for a, c in ((0, xo0), (xo1, 48000)):
        g.hcn(S, X(a), U(t["cot_san"] - t["san_day"]), X(c), U(t["cot_san"]))
ZM = k.cao_mai()
for a, c in ((0, xo0), (xo1, 48000)):
    g.hcn(S, X(a), U(ZM - k.mai["day"]), X(c), U(ZM))
g.net(S, *[(X(ox + r0 * math.cos(math.pi * i / 16)), U(ZM + 2000 * math.sin(math.pi * i / 16))) for i in range(17)])
for a in (0, 48000):
    for t in (T1, T2, T3):
        g.net(S, (X(a), U(t["cot_san"] + DINH_CB * 1000)), (X(a), U(t["cot_san"] + t["cao"])))
for t in (T1, T2):                               # màn, ống, miệng, van
    zs = t["cot_san"]
    tr = zs + 4050
    for x, e in ((xo0 - 300, 1), (xo1 + 300, -1)):
        g.hcn(S, X(x) - 45, U(zs + DAY_MAN * 1000), X(x) + 45, U(tr))
    g.net(Z, (X(0), U(zs + YS * 1000)), (X(xo0 - 300), U(zs + YS * 1000)))
    g.net(Z, (X(xo1 + 300), U(zs + YS * 1000)), (X(48000), U(zs + YS * 1000)))
    for e, x0, x1 in ((-1, -1500, 17500), (1, 49500, 30500)):
        for z in (2900, 3250):
            g.net(S, (X(x0), U(zs + z)), (X(x1), U(zs + z)))
        g.net(S, (X(x1), U(zs + 2900)), (X(x1), U(zs + 3250)))
        for j in range(4):
            xm = X(x1 + (-1 if e < 0 else 1) * (900 + j * 4300))
            g.net(S, (xm - 120, U(zs + 3250)), (xm - 120, U(zs + Z_MIENG * 1000)), (xm + 120, U(zs + Z_MIENG * 1000)), (xm + 120, U(zs + 3250)))
            g.net(S, (xm, U(zs + 3250)), (xm, U(zs + Z_MIENG * 1000)))
        g.khoi(S, "van-ngan-chay", (X(-650 if e < 0 else 48650), U(zs + 3075)), ty_le=.9)
for x in (-1500, 49500):                                    # giếng, quạt mái HK-1, HK-2
    e = -1 if x < 0 else 1
    for d in (0, 900):
        g.net(S, (X(x) + e * d, U(2900 if d else 3250)), (X(x) + e * d, U(ZM + 500)))
    g.net(S, (X(x), U(2900)), (X(x) + e * 900, U(2900)))
    g.net(S, (X(x), U(2900)), (X(x), U(3250)))
    g.khoi(S, "quat", (X(x) + e * 450, U(ZM + 500) + 350), goc=-90)
    g.net(S, (X(x) + e * 450, U(ZM + 500) + 750), (X(x) + e * 450, U(ZM + 500) + 1500))
    g.net(S, (X(x) + e * 450 - 110, U(ZM + 500) + 1280), (X(x) + e * 450, U(ZM + 500) + 1500), (X(x) + e * 450 + 110, U(ZM + 500) + 1280))
for i, x in enumerate((6000, 15000, 33000, 42000)):         # quạt mái tầng 3
    u = X(x)
    for d in (-900, 0, 900):
        g.hcn(S, u + d - 130, U(ZM - 200), u + d + 130, U(ZM) + 250)
    g.hcn(S, u - 1100, U(ZM) + 250, u + 1100, U(ZM) + 600)
    g.khoi(S, "quat", (u, U(ZM) + 950), goc=-90)
    g.net(S, (u, U(ZM) + 1350), (u, U(ZM) + 2000))
    g.net(S, (u - 110, U(ZM) + 1780), (u, U(ZM) + 2000), (u + 110, U(ZM) + 1780))
    g.chu(TX, (u, U(ZM) + 2250), f"HK-{i + 3}", 2.2)
g.net(Z, (X(0), U(T3["cot_san"] + YS * 1000)), (X(48000), U(T3["cot_san"] + YS * 1000)))
g.chu(TX, (X(-1500) - 450, U(ZM) + 2200), "HK-1", 2.2)
g.chu(TX, (X(49500) + 450, U(ZM) + 2200), "HK-2", 2.2)
for t, n in ((T1, "1"), (T2, "2"), (T3, "3")):              # cửa cấp bù, chữ tầng
    zs = t["cot_san"]
    for x, e in ((0, 1), (48000, -1)):
        g.net(S, (X(x) - 60, U(zs + 1350)), (X(x) + 60, U(zs + 1350)))
        for j in range(4):
            z = zs + 250 + j * 300
            g.net(S, (X(x) - 80, U(z)), (X(x) + 80, U(z + 130)))
        g.net(S, (X(x) - e * 700, U(zs + 750)), (X(x) + e * 800, U(zs + 750)))
        g.net(S, (X(x) + e * 580, U(zs + 890)), (X(x) + e * 800, U(zs + 750)), (X(x) + e * 580, U(zs + 610)))
    q = {"1": V12 + q_lo, "2": V12 - q_lo2, "3": V3 - q_lo}[n]
    g.chu(TX, (X(3000), U(zs + 950)), f"Cấp bù T{n}: {len(CB['T' + n])} cụm, {vn(F['T' + n])} m²; đến {vn(q)} m³/s, {vn(v_cb['T' + n], 2)} m/s", 2, "trai")
    g.chu(TX, (X(3000), U(zs + 1900)), f"TẦNG {n}: vùng khói {vn(A_khu - (F_lo if n != '1' else 0), 0)} m²", 2.2, "trai")
    g.chu(TX, (X(45500), U(zs + 1900)), f"biên khói {'+' + vn((zs + 2500) / 1000, 1)}", 2, "phai")
g.chu(TX, (X(45500), U(950)), f"S1: cháy dưới sàn {vn(G1)} kg/s", 2, "phai")
g.chu(TX, (X(45500), U(4200 + 950)), "S1: như tầng 1", 2, "phai")
g.chu(TX, (X(45500), U(8400 + 950)), f"S3: {vn(G1)} kg/s, chạy 4 quạt mái", 2, "phai")
for x, z in ((36500, 0), (ox, 0)):                          # ngọn lửa
    u, w = X(x), U(z)
    g.net(S, (u - 220, w), (u - 120, w + 350), (u - 40, w + 180), (u, w + 520), (u + 60, w + 180), (u + 130, w + 330), (u + 220, w), kin=True)
for e in (-1, 1):                                           # cột khói S2 loe dần
    g.net(Z, (X(ox) + e * 200, U(700)), (X(ox + e * D_cot * 500), U(T3["cot_san"])), (X(ox + e * 2700), U(T3["cot_san"] + 2500)))
g.chu(TX, (X(ox), U(7700)), "S2", 2.5)
g.chu(TX, (X(ox), U(7700) - 420), f"{vn(G2)} kg/s", 2)
g.chu(TX, (X(ox), U(T3["cot_san"] + 3200)), f"hút {tron(V2 * 3600)} m³/h", 2)
g.chu(TX, (X(ox), U(0) - 400), f"Màn ngăn khói E 45 quanh ô thông tầng ở sàn tầng 2 và tầng 3; gió bù lên qua ô {vn(v_cb['ô'], 2)} m/s", 2)

# --- mặt bằng mái
MX, MY, K = 1700, 5300, .28
de(700, 14300, "2. MẶT BẰNG MÁI: QUẠT, LỖ HÚT TẦNG 3")
m_ = lambda x, y: (MX + x * K, MY + y * K)
g.hcn(S, *m_(0, 0), *m_(48000, 24000))
g.tron(S, m_(ox, oy), r0 * K)
g.chu(TX, m_(ox, oy), "VÒM", 2)
g.net(Z, *[m_(*q) for q in list(khu.exterior.coords)])
for i, (x, y) in enumerate(QM):
    a, c = m_(x - 8600, y - 600), m_(x + 8600, y + 600)
    g.hcn(S, *a, *c)
    for d in (-8000, 0, 8000):
        u, w = m_(x + d, y)
        g.hcn(S, u - 100, w - 100, u + 100, w + 100)
    u, w = m_(x + 4000, y)
    g.khoi(S, "quat", (u, w), ty_le=.45)
    g.chu(TX, (m_(x - 4000, 0)[0], w - 420), f"HK-{i + 3}", 2)
for s, n in (("W", "HK-1"), ("E", "HK-2")):
    u, w = m_(GOC[s][0], 24560)
    g.hcn(S, u - 160, w - 130, u + 160, w + 130)
    g.khoi(S, "quat", (u, m_(0, 21800)[1]), goc=-90, ty_le=.7)
    g.chu(TX, (u + 900, m_(0, 21800)[1]), n, 2)
for i, t in enumerate([f"12 lỗ 700×700, mỗi lỗ {tron(q3 * 3600)} m³/h; ống trên mái {ONG3[0]}×{ONG3[1]}, EI 30.",
                       f"Quạt xả đứng, miệng cao hơn mái 1,5 m; cách cửa gió gần nhất {vn(xa_xa)} m (≥ 5 m, D.9 d).",
                       "Rào, khóa khu quạt; mái bê tông không cháy. Lỗ cách vòm " + vn(vom_m / 1000) + " m.",
                       "Cháy tầng 1, 2: chạy HK-1, 2. Cháy tầng 3 hoặc đầu báo vòm: chạy HK-3 đến HK-6."]):
    g.chu(TX, (700, 4500 - i * 480), t, 2.2, "trai")
g.ten_hinh((8500, 2100), lop=TX)

# --- bảng xét diện
X2 = 26600
de(X2, 29300, "3. XÉT TỪNG KHU THEO D.2, D.3")
XD = [["Khu (cả 3 tầng)", "m²", "Thoát khói", "Lý do"],
      ["101 đến 105, sảnh thông tầng", vn(A_khu), "PHẢI, cơ khí", "D.2 e; D.2 g (phòng đọc ≥ 50 m²)"],
      ["106 Thảo luận", vn(p106.area / 1e6), "Tự nhiên", "D.2 g, CT 3: phải đổi cửa S1"],
      ["107 Sảnh thang máy", vn(p.phong("T1", "107").area / 1e6), "Không", "D.2 a: nhà ≤ 28 m; LT mở vào vùng đã hút"],
      ["109, 110 WC", "29,4 × 2", "Không", "Không có trong D.2; < 50 m²"],
      ["111, 108 Buồng thang L1", "29,4; 41,0", "Không", "D.2, D.10 không nêu; cửa S2 2,25 m² (3.4.8)"],
      ["Giếng thang máy", "-", "Không", "D.10 a: nhà không có thang không nhiễm khói"],
      ["Hành lang", "-", "Không có", "Không có hành lang khép kín (D.2 c)"]]
g.bang(TB, (X2, 28900), [50, 22, 26, 84], XD, cao=6.4, lop_chu=TX)

de(X2, 23100, "4. TÍNH LƯU LƯỢNG")
TL = [["Thông số", "S1, S3: cháy dưới sàn", "S2: cháy dưới ô thông tầng"],
      ["Công thức", "G = 678,8 · Pf · y·√y · Ks (kg/h)", "m = 0,071 · Qc mũ 1/3 · z mũ 5/3 + 0,0018 · Qc"],
      ["Nguồn (chưa có bản gốc)", "TCVN 5687", "NFPA 92"],
      ["Đám cháy", f"Pf = {vn(PF, 0)} m (0,38·√A = {vn(pf_tinh)})", f"Q = {ng(Q_CHAY)} kW (chọn), Qc = {ng(Qc)} kW"],
      ["Cao không khói", f"y = {vn(YS)} m; Ks = 1", f"z = {vn(T3['cot_san'] / 1000)} + {vn(YS)} = {vn(Z2)} m"],
      ["Khối lượng khói", f"{tron(G1 * 3600)} kg/h = {vn(G1, 2)} kg/s", f"{vn(G2)} kg/s"],
      ["Nhiệt độ, khối lượng riêng", f"{T_KHOI} °C; {vn(RO_KHOI, 2)} kg/m³", f"{vn(20 + dT2, 0)} °C; {vn(353 / (T0 + dT2), 2)} kg/m³"],
      ["Lưu lượng phải hút", f"{tron(V1 * 3600)} m³/h ({vn(V1)} m³/s)", f"{tron(V2 * 3600)} m³/h ({vn(V2)} m³/s)"],
      ["Rò ống, van (giả định)", f"{vn((RO_RI['duoi'] - 1) * 100, 0)} %", f"{vn((RO_RI['mai'] - 1) * 100, 0)} %"],
      ["Quạt đặt", f"2 × {ng(L12)} = {ng(NQ * L12)} m³/h", f"4 × {ng(L3)} = {ng(NQ3 * L3)} m³/h"],
      ["Một miệng / tối đa", f"{vn(q1, 2)} / {vn(h1, 2)} m³/s", f"{vn(q3, 2)} / {vn(h3, 2)} m³/s"]]
g.bang(TB, (X2, 22700), [44, 62, 76], TL, cao=6.4, lop_chu=TX)

de(X2, 15000, "5. CHỌN QUẠT")
TQ = [["Quạt", "m³/h", "Pa (20 °C)", "kW", "Chịu nhiệt", "Phục vụ"],
      ["HK-1, HK-2 (ly tâm, mái)", f"2 × {ng(L12)}", str(AP12), f"2 × {vn(kW12)}", "600 °C, 1 h", "Tầng 1, tầng 2"],
      ["HK-3 đến HK-6 (mái)", f"4 × {ng(L3)}", str(AP3), f"4 × {vn(kW3, 1)}", "400 °C, 1 h", "Tầng 3, vòm"],
      ["Màn, van, cửa chớp", "-", "-", vn(kW_PHU), "-", "Cơ cấu 24 V, pin"],
      ["CÙNG CHẠY", ng(NQ * L12 + NQ3 * L3), "-", vn(P_kW), "-", "Giao hệ điện"]]
g.bang(TB, (X2, 14600), [46, 32, 22, 24, 26, 32], TQ, cao=6.4, lop_chu=TX)
g.chu(TX, (X2, 11050), f"Áp tính: ma sát λ = 0,02, sức cản cục bộ giả định; HK-1 {vn(P12, 0)} Pa, HK-3 {vn(P3, 0)} Pa.", 2, "trai")
g.chu(TX, (X2, 10630), f"Động cơ theo không khí lạnh lúc khởi động, hiệu suất 0,6, dự trữ 15 %. Cháy tầng 3: khí vào quạt mái khoảng {vn(T_tron, 0)} °C.", 2, "trai")

de(X2, 9800, "6. ỐNG KHÓI TẦNG 1, 2")
TO = [["Đoạn", "Cỡ (mm)", "m³/s", "m/s", "Chịu lửa"]]
TO += [[f"{n} miệng", co(n), vn(n * q1, 2), vn(v_ong[n]), "EI 30"] for n in CO]
TO += [["Giếng ngoài nhà", f"{GIENG[0]}×{GIENG[1]}", vn(L12 / 3600, 2), vn(v_g), "EI 120"]]
g.bang(TB, (X2, 9400), [40, 36, 30, 30, 46], TO, cao=6.4, lop_chu=TX)

X3 = 45800
de(X3, 29300, "7. LIÊN ĐỘNG")
LD = [["Tín hiệu", "Màn", "Van T1", "Van T2", "Cửa chớp mở", "HK-1, 2", "HK-3 đến 6"],
      ["Khói tầng 1", "Hạ", "Mở", "Đóng", "T1", "Chạy", "-"],
      ["Khói tầng 2", "Hạ", "Đóng", "Mở", "T1, T2", "Chạy", "-"],
      ["Khói tầng 3", "Hạ", "Đóng", "Đóng", "T1, T3", "-", "Chạy"],
      ["Đầu báo vòm", "Hạ", "Giữ", "Giữ", "T1, T3", "Giữ", "Chạy"],
      ["Tay, tại quầy trực", "Hạ", "Chọn", "Chọn", "Chọn", "Chọn", "Chọn"]]
g.bang(TB, (X3, 28900), [36, 16, 20, 20, 32, 24, 30], LD, cao=6.4, lop_chu=TX)
for i, t in enumerate(["Hai cụm có thể cùng chạy khi cháy lan; điện, gió bù đã tính cho trường hợp này.",
                       "Đủ màn hạ, van mở, cửa chớp mở mới chạy quạt. Mất điện: van, cửa chớp giữ vị trí an toàn bằng pin.",
                       "Nút ấn không tự chạy quạt: người ấn có thể đứng ở tầng khác tầng cháy.",
                       "Mọi trường hợp: tắt thông gió, điều hòa chung; đóng van ngăn cháy thường mở (D.1.4)."]):
    g.chu(TX, (X3, 24650 - i * 430), t, 2, "trai")

# ================= bản khai
yc = lambda muc, dieu, trich, can, tk, dat, **o: {"muc": muc, "can_cu": dieu if dieu[:2] in ("TC", "NF") else V06 + dieu, "trich": trich,
                                                 "yeu_cau": can, "thiet_ke": tk, "dat": dat, **o}
GOCT = "chưa có bản gốc"
Y = [
    yc("Sảnh thông tầng và khu đọc", "D.2 e)", "Từ các sảnh thông tầng và các hành lang thương mại bao quanh sảnh thông tầng", "Phải thoát khói",
       f"Hút cơ khí từng tầng, {vn(A_khu)} m²", NM >= 1),
    yc("Cơ chế hút", "D.8", "Trong các nhà nhiều tầng cần sử dụng hệ thống hút xả khói theo cơ chế cưỡng bức", "Cưỡng bức", f"{NQ + NQ3} quạt", True),
    yc("Vùng khói", "D.4 b)", "cho mỗi vùng khói có diện tích không lớn hơn 3 000 m2", "≤ 3 000 m²", f"{vn(A_khu)} m²", A_khu <= 3000),
    yc("Miệng hút", "D.7", "Mỗi cửa thu khói chỉ được tính phục vụ cho một diện tích không quá 1 000 m2", "≤ 1 000 m²/miệng",
       f"{vn(A_khu / NM)} m² (T1, T2); {vn(A_khu / NM3)} m² (T3)", A_khu / NM <= 1000),
    yc("Lưu lượng, cháy dưới sàn", "TCVN 5687", GOCT, f"{tron(V1 * 3600)} m³/h ở {T_KHOI} °C",
       f"{ng(NQ * L12)} m³/h (T1, T2); {ng(NQ3 * L3)} m³/h (T3)", None),
    yc("Lưu lượng, cháy dưới ô thông tầng", "NFPA 92", GOCT, f"{tron(V2 * 3600)} m³/h (Q = {ng(Q_CHAY)} kW, z = {vn(Z2)} m)", f"{ng(NQ3 * L3)} m³/h", None),
    yc("Không hút thủng lớp khói", "NFPA 92", GOCT, f"≤ {vn(h1, 2)} (T1, T2); ≤ {vn(h3, 2)} m³/s (T3) mỗi miệng", f"{vn(q1, 2)}; {vn(q3, 2)} m³/s", None),
    yc("Màn ngăn khói: chiều cao", "4.35 c)", "khi hạ xuống không được nhỏ hơn chiều dày của lớp khói được tạo ra khi có cháy",
       f"≥ {vn(TRAN - YS, 2)} m, E 45", f"{vn(TRAN - DAY_MAN, 2)} m, E 45, hai vòng", TRAN - DAY_MAN >= TRAN - YS),
    yc("Biên dưới lớp khói", "4.35 c)", "biên dưới của lớp khói được xác định ở chiều cao không nhỏ hơn 2,5 m tính từ mặt sàn", "≥ 2,5 m",
       f"{vn(YS)} m là số đưa vào tính; phụ thuộc công thức chưa đối chiếu", None),
    yc("Ống ngang trong nhà", "D.9 b)", "EI 30 – đối với các trường hợp khác nằm trong phạm vi khoang cháy được phục vụ", "EI 30", "Thép bọc EI 30", True),
    yc("Giếng đứng", "D.9 b)", "EI 45 – đối với đường ống và kênh dẫn khói theo phương đứng nằm trong phạm vi của khoang cháy", "EI 45; EI 120 nếu coi là ngoài khoang",
       "EI 120, ốp ngoài tường Bắc", 120 >= 45),
    yc("Van thường đóng", "D.9 c)", "EI 45 – dùng cho việc xả khói trực tiếp từ các gian phòng được bảo vệ", "EI 45", "EI 45, 4 van (T1, T2)", True),
    yc("Quạt chịu nhiệt", "D.9 a)", "căn cứ vào nhiệt độ tính toán của dòng khí chuyển dịch và hạng của gian phòng", f"≥ {T_KHOI} °C; ≥ {vn(T_tron, 0)} °C",
       "HK-1, 2: 600 °C 1 h; HK-3 đến 6: 400 °C 1 h", 600 >= T_KHOI and 400 >= T_tron),
    yc("Xả khói cách cửa lấy gió", "D.9 d)", "phải bảo đảm khoảng cách tối thiểu 5 m từ vị trí xả khói đến cửa hút không khí", "≥ 5 m", f"{vn(xa_xa)} m, xả đứng trên mái", xa_xa >= 5),
    yc("Quạt trên mái", "D.9 d)", "Các quạt hút khói có thể đặt trên mái hoặc bên ngoài nhà với kết cấu bao che", "Bao che, ngăn người lạ", "Rào, khóa khu quạt", True),
    yc("Cấp bù", "D.14.5", "phải thiết kế cấp không khí vào theo cơ chế tự nhiên hoặc cưỡng bức", "Bù đủ lượng hút, ở phần dưới",
       f"Cửa chớp chân vách: {vn(F['T1'])}; {vn(F['T2'])}; {vn(F['T3'])} m² (T1, T2, T3), đỉnh {vn(DINH_CB, 2)} m; đủ cho 6 quạt cùng chạy", DINH_CB < YS),
    yc("Vận tốc gió bù", "D.14.5 a)", "yêu cầu vận tốc dòng không khí đi qua các lỗ cửa không vượt quá 6 m/s", "≤ 6 m/s", f"lớn nhất {vn(v_max, 2)} m/s", v_max <= 6),
    yc("Miệng hút cao hơn cửa gió", "D.13 f)", "không nhỏ hơn 1,5 m theo phương đứng", "≥ 1,5 m", f"{vn(Z_MIENG - DINH_CB, 2)} m", Z_MIENG - DINH_CB >= 1.5),
    yc("Áp trên cửa thoát nạn", "D.12 d)", "Áp suất dư trên các cửa đóng của lối ra thoát nạn không được vượt quá 50 Pa", "≤ 50 Pa",
       f"{vn(dp)} Pa; lực mở khoảng {vn(F_cua, 0)} N", dp <= 50),
    yc("Phòng 106: chiều rộng cửa mở", "D.2 CHÚ THÍCH 3", "với chiều rộng tối thiểu 0,24 m cho mỗi m chiều dài tường ngoài", f"≥ {vn(can106, 2)} m",
       f"{vn(co106)} m (S1 trượt, mở nửa); đổi sang mở quay thì 3,0 m", co106 >= can106, sua_kt=True),
    yc("Phòng 106: chiều sâu, cao cửa", "D.2 CHÚ THÍCH 3", "khoảng cách từ tường ngoài này đến tường ngăn bên trong không được lớn hơn 20 m", "≤ 20 m; mép trên ≥ 2,5, dưới ≤ 1,5 m",
       f"{vn(sau106)} m; +{vn((s1['be'] + s1['cao']) / 1000)} và +{vn(s1['be'] / 1000)}", sau106 <= 20 and s1["be"] + s1["cao"] >= 2500 and s1["be"] <= 1500),
    yc("Sảnh thang máy, hành lang", "D.2 a)", "nhà hỗn hợp có chiều cao PCCC lớn hơn 28 m", "Chỉ khi cao > 28 m", "Không làm: nhà cao 9,75 m, không có hành lang khép kín", 9.75 <= 28),
    yc("WC", "D.2 g)", "Diện tích từ 50 m2 trở lên, thường xuyên hoặc nhất thời tập trung đông người", "Chỉ gian ≥ 50 m², đông người", "Không làm: 29,4 m²", 29.4 < 50),
    yc("Tăng áp", "D.10", "Các buồng thang bộ không nhiễm khói loại N2", "Khi có thang N2, N3, hầm, thang chữa cháy", "Không làm: thang L1, không hầm", True),
    yc("Tắt thông gió chung", "D.1.4", "phải tắt các hệ thống thông gió, điều hòa không khí chung", "Tắt khi hút khói", "Liên động từ báo cháy", True),
]
NGAN = {"Giếng đứng": ("EI 45", "EI 120"), "Cấp bù": ("Bù đủ, ở phần dưới", f"{sum(map(len, CB.values()))} cụm cửa chớp, đủ cho 6 quạt"),
        "Lưu lượng, cháy dưới ô thông tầng": (f"{tron(V2 * 3600)} m³/h", f"{ng(NQ3 * L3)} m³/h"), "Biên dưới lớp khói": ("≥ 2,5 m", "2,5 m (số đưa vào tính)"),
        "Lưu lượng, cháy dưới sàn": (f"{tron(V1 * 3600)} m³/h", f"{ng(NQ * L12)}; T3 {ng(NQ3 * L3)} m³/h"), "Quạt chịu nhiệt": ("450 °C; 105 °C", "600 °C 1 h; 400 °C 1 h"),
        "Phòng 106: chiều rộng cửa mở": (f"≥ {vn(can106, 2)} m", f"{vn(co106)} m, đổi cửa thì 3,0 m"), "Không hút thủng lớp khói": (f"≤ {vn(h1, 2)}; T3 {vn(h3, 2)} m³/s", f"{vn(q1, 2)}; T3 {vn(q3, 2)} m³/s"),
        "Phòng 106: chiều sâu, cao cửa": ("≤ 20 m; trên ≥ 2,5 m", f"{vn(sau106)} m; +2,7 m"), "Sảnh thang máy, hành lang": ("Khi cao > 28 m", "Không làm: cao 9,75 m"),
        "WC": ("Gian ≥ 50 m², đông", "Không làm: 29,4 m²"), "Tăng áp": ("Khi có thang N2, N3, hầm", "Không làm: thang L1"), "Miệng hút": ("≤ 1 000 m²/miệng", f"{vn(A_khu / NM)}; T3 {vn(A_khu / NM3)} m²")}
de(X3, 22300, "8. YÊU CẦU CHÍNH")
ket = {True: "Đạt", False: "SỬA KT", None: "Chờ gốc"}
g.bang(TB, (X3, 21900), [56, 26, 46, 52, 18], [["Mục", "Căn cứ", "Cần", "Thiết kế", "Kết luận"]]
       + [[y_["muc"], y_["can_cu"].replace(V06, "").replace("CHÚ THÍCH", "CT"), *NGAN.get(y_["muc"], (y_["yeu_cau"], y_["thiet_ke"])), ket[y_["dat"]]] for y_ in Y],
       cao=6.2, cao_chu=2, lop_chu=TX)
g.chu(TX, (X3, 21900 - (len(Y) + 1) * 620 - 400), "Chờ gốc: kho chưa có TCVN 5687, NFPA 92; lưu lượng và biên khói chưa kết luận.", 2, "trai")

b.khai("khoi", Y,
       thong_so={"dem": {"mieng-hut": len(ds_m), "van-ngan-chay": len(VAN), "mieng-cap": len(ds_cb)}, "quat": NQ + NQ3, "L_tong_m3h": NQ * L12 + NQ3 * L3,
                 "L_HK12_m3h": L12, "L_HK36_m3h": L3, "P_kW": P_kW, "F_cap_bu_m2": {t: round(v, 1) for t, v in F.items()},
                 "toan_nha": {"mieng": 2 * NM + NM3, "van": 4, "cum_cap_bu": sum(map(len, CB.values())), "man": 2}},
       giao={"dien": {"P_kW": P_kW, "dong_thoi_kW": P_kW, "t_ph": 60,
                      "ghi": f"HK-1, 2: 2 x {kW12} kW; HK-3 đến 6: 4 x {kW3} kW; màn, van, cửa chớp {kW_PHU} kW. Hai nguồn, cáp chịu lửa >= 60 min, khởi động lần lượt"},
             "lien_dong": [["báo cháy", "quạt hút khói"], ["báo cháy", "van ngăn cháy"], ["báo cháy", "cửa cấp bù tự nhiên"], ["báo cháy", "màn ngăn khói"],
                           ["báo cháy", "thông gió, điều hòa"]],
             "ghi": "Không có quạt cấp bù: 'quạt cấp bù' là cửa chớp cấp bù tự nhiên; 'cửa cuốn ngăn cháy' là màn ngăn khói E 45. Từ vựng chưa có hai thiết bị này."},
       can_quyet=[
           "Công thức lưu lượng: cần bản gốc TCVN 5687 (cháy dưới sàn) và NFPA 92 (cột khói). Lưu lượng, biên khói, số miệng chưa kết luận được cho tới khi đối chiếu.",
           f"Cháy dưới ô thông tầng quyết định cỡ hệ. (a) Giữ ghế, cây, lấy {ng(Q_CHAY)} kW: 4 quạt mái {ng(NQ3 * L3)} m³/h, đang vẽ. (b) Màn ngang E 45 tự đóng kín ô ở sàn tầng 2: "
           f"cụm mái giảm còn khoảng {tron(V1 * RO_RI['mai'] * 3600)} m³/h, nhưng 4.35 c nói màn hạ xuống, cần cơ quan thẩm định đồng ý.",
           "Phòng 106, cả ba tầng: (a) đổi S1 sang cửa mở quay đủ 3,0 m, rẻ; (b) giữ cửa trượt thì phải thêm miệng hút, van, ống cho phòng. Đang lấy (a).",
           f"Cửa chớp cấp bù thay {vn(CAO_CB / 1000)} m chân vách kính phía Nam: 6 cụm tầng 1, 2 cụm tầng 2, 4 cụm tầng 3 (tầng 2, 3 phải có lan can). "
           "Phương án khác: quạt cấp bù, giữ nguyên vách nhưng thêm quạt, ống và điện.",
           "Hai giếng khói ốp ngoài tường Bắc giữa các cửa sổ: không mất diện tích nhưng đổi mặt đứng. Đưa vào trong thì mất khoảng 1,5 m² mỗi giếng mỗi tầng và phải khoét sàn.",
           f"Quạt, ống trên mái: kết cấu phải kiểm tải và {NM3} lỗ 700×700; kiến trúc chừa lối bảo trì.",
           "Gió thổi vào mặt Nam, nhiệt độ ngoài trời cao nhất chưa tính: cần kiểm bằng mô hình khi thiết kế kỹ thuật."])
