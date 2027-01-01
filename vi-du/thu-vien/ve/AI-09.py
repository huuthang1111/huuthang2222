# CT-1: mái sảnh kính. Trong hàm P: u = khoảng cách từ trục A ra ngoài, v = cao độ so với đáy mái.
import math, re

h = b.hinh("CT-1")
m = h.mm
gc = next(t for t in k.d["ghi_chu"] if "mái che kính" in t)
VUON = int(re.search(r"vươn (\d+)", gc)[1])
X0, X1 = map(int, re.search(r"x=(\d+) đến x=(\d+)", gc).groups())
DAY_MAI = round(float(re.search(r"đáy ở \+(\d+\.\d+)", gc)[1]) * 1000)
D1 = next(c for c in k.cua("T1") if c["ma"] == "D1")
DC = D1["be"] + D1["cao"] - DAY_MAI            # đỉnh cửa D1
T = D1["day"] / 2                              # nửa tường
A0, VT, DOC = -650, 15, .05                    # hoành độ trục A; vữa trát; dốc kính
H0, XG, JO, KI, MANG = 260, 50, 6, 17.5, 200   # dầm ở gốc, xà gồ, gioăng, kính, máng
UD = VUON - MANG                               # hết dầm, bắt đầu máng
COT = 2440                                     # cột chữ
P = lambda u, v: (A0 + u, v)
Q = lambda *ps: [P(*p) for p in ps]
dinh = lambda u: H0 - DOC * (u - T)            # mặt trên dầm
def S(u, d):                                   # điểm cách mặt trên dầm d theo pháp tuyến
    n = math.hypot(1, DOC)
    return P(u + d * DOC / n, dinh(u) + d / n)
def dan(neo, y, t):                            # dẫn: chấm, chéo 45 độ, ngang tới cột chữ
    x, v = neo
    h.tron("A-TEXT", neo, m(.35))
    h.net("A-TEXT", neo, (x + abs(y - v), y), (COT - m(1), y))
    h.chu("A-TEXT", (COT, y), t, 2.3, "trai")
def ngat(x0, x1, y):                           # nét ngắt ngang
    c, d = (x0 + x1) / 2, m(1.2)
    h.net("A-DETL", (x0, y), (c - d, y), (c - d / 2, y + 2 * d), (c + d / 2, y - 2 * d), (c + d, y), (x1, y))
def dac(lop, ps, rgb):
    h.to(lop, ps, "SOLID", rgb=rgb)
    h.net(lop, ps, kin=True)

# ---- tường, dầm kiêm lanh tô
TREN, DUOI, DB = 1050, -1000, 415
L = T - VT
h.net("A-DETL", Q((-T, TREN), (-T, DC), (T - 25, DC), (T - 25, DC + 10), (T - VT, DC + 10), (T - VT, DC), (T, DC), (T, TREN)))
for s in (-1, 1):
    h.net("A-DETL", Q((s * L, TREN), (s * L, DC + VT)))
    h.net("A-DETL", Q((s * T, DC), (s * T, DUOI)))
h.net("A-DETL", Q((-L, DC + VT), (L, DC + VT)))
h.net("A-DETL", Q((-L, DB), (L, DB)))
h.to("A-HATC", Q((-L, DC + VT), (L, DC + VT), (L, DB), (-L, DB)), "AR-CONC")
h.to("A-HATC", Q((-L, DB), (L, DB), (L, TREN), (-L, TREN)), "ANSI31")
ngat(A0 - T - 60, A0 + T + 60, TREN)

# ---- cửa D1
h.hcn("A-DETL", *P(-50, DC - 50), *P(50, DC))
h.hcn("A-DETL", *P(-25, DC - 135), *P(25, DC - 55))
dac("A-GLAZ", Q((-6, DUOI), (6, DUOI), (6, DC - 135), (-6, DC - 135)), "#7fb9d6")
ngat(A0 - T - 60, A0 + T + 60, DUOI)

# ---- bản mã, bu lông, dầm vát
h.hcn("A-DETL", *P(T, 0), *P(T + 12, H0 + 10))
for v in (60, 200):
    h.hcn("A-DETL", *P(T - 160, v - 8), *P(T + 12, v + 8))
    h.hcn("A-DETL", *P(T + 12, v - 13), *P(T + 26, v + 13))
h.net("A-DETL", [P(T + 12, 0), P(UD, 0), P(UD, dinh(UD)), P(T + 12, dinh(T + 12))], kin=True)
h.net("A-DETL", P(T + 12, 10), P(UD - 10, 10))
h.net("A-DETL", S(T + 12, -10), S(UD - 10, -10))
h.net("A-DETL", P(UD - 10, 0), P(UD - 10, dinh(UD - 10)))

# ---- xà gồ, gioăng, kính
xa = [T + 110 + 625 * i for i in range(5)]
for u in xa:
    h.net("A-DETL", [S(u - 25, 0), S(u + 25, 0), S(u + 25, XG), S(u - 25, XG)], kin=True)
    h.net("A-DETL", [S(u - 21, 4), S(u + 21, 4), S(u + 21, XG - 4), S(u - 21, XG - 4)], kin=True)
    dac("A-INSU", [S(u - 20, XG), S(u + 20, XG), S(u + 20, XG + JO), S(u - 20, XG + JO)], "#3d3d3d")
D0, G0, G1 = XG + JO, T + 20, UD + 60
dac("A-GLAZ", [S(G0, D0), S(G1, D0), S(G1, D0 + KI), S(G0, D0 + KI)], "#7fb9d6")
h.net("A-GLAZ", S(G0, D0 + KI / 2), S(G1, D0 + KI / 2))

# ---- máng nước
h.net("A-DETL", Q((UD, dinh(UD)), (UD, 0), (VUON, 0), (VUON, 150), (VUON - 20, 150), (VUON - 20, 147),
                  (VUON - 3, 147), (VUON - 3, 3), (UD + 3, 3), (UD + 3, dinh(UD))), kin=True)

for s in (-1, 1):                              # ống xuống ở đầu máng, thấy phía sau
    h.net("A-DETL", P(VUON - MANG / 2 + 30 * s, 0), P(VUON - MANG / 2 + 30 * s, -45))
h.net("A-DETL", P(VUON - MANG / 2 - 38, -40), P(VUON - MANG / 2 + 38, -50))

# ---- chống thấm, tấm che khe
MK = dinh(T) + D0 + KI                         # mặt kính sát tường
CHE = round(MK + 150)
dac("A-INSU", Q((L, -100), (L + 4, -100), (L + 4, MK + 300), (L, MK + 300)), "#e0a030")
h.tron("A-INSU", P(T + 10, MK - KI / 2 - 4), 10)
h.net("A-DETL", [P(L + 5, CHE), P(T + 3, CHE), P(T + 3, MK + 5), S(T + 130, D0 + KI + 3), S(T + 130, D0 + KI)])
dac("A-INSU", Q((L + 5, CHE), (T + 12, CHE), (T, CHE + 14), (L + 5, CHE + 14)), "#c8c8c8")

# ---- độ dốc
U0, N = 1530, D0 + KI + 32
h.net("A-TEXT", S(U0, N), S(U0 + 420, N))
h.net("A-TEXT", S(U0 + 380, N + 12), S(U0 + 420, N), S(U0 + 380, N - 12))
h.chu("A-TEXT", S(U0 + 200, N + 38), f"i = {DOC:.0%}", 2.3, goc=-math.degrees(math.atan(DOC)))

# ---- trục A
v = 1040
while v > -1090:
    h.net("A-DIMS", P(0, v), P(0, max(v - 120, -1090)))
    h.net("A-DIMS", P(0, v - 145), P(0, v - 155))
    v -= 180
h.tron("A-DIMS", P(0, -1090 - m(4)), m(4))
h.chu("A-TEXT", P(0, -1090 - m(4)), k.truc_y[0][0], 3)

# ---- dấu cắt 2-2 tại chỗ dầm cao 200
HC = 200
UC = T + (H0 - HC) / DOC
for y0, y1, yt in ((355, 415, 385), (-325, -385, -355)):
    h.net("A-TEXT", P(UC, y0), P(UC, y1))
    h.chu("A-TEXT", P(UC - m(2), yt), "2", 2.5)

# ---- kích thước
KT = lambda us, v: h.kt_ngang([A0 + u for u in us], v, 0)
KT([T, *xa, UD], -m(5))
KT([T, UD, VUON], -m(9.5))
KT([0, VUON], -m(14))
h.kt_ngang([A0 - T, A0, A0 + T], 1125, 1070)
h.kt_dung([DC, 0, H0, MK, CHE], A0 - T - m(6), A0 - T)
h.kt_dung([0, 150], COT, A0 + VUON)
h.net("A-DIMS", (COT, 0), (COT + m(24), 0))
h.cao_do((COT + m(7), 0), DAY_MAI)

# ---- chữ dẫn
kinh = "8+1.52+8"
for neo, y, t in [
    (P(30, 900), 1000, f"Tường gạch {2 * L:.0f}, trát 2 mặt vữa dày {VT}"),
    (P(L + 2, 600), 900, "Màng chống thấm 4, cao hơn kính 300"),
    (P(T + 5, CHE + 7), 800, "Keo silicone chèn rãnh, chịu thời tiết"),
    (S(T + 75, D0 + KI + 3), 700, "Tấm nhôm che khe dày 2, lên tường 150"),
    (P(T + 19, 200), 600, "Bản mã 12, bu lông nở hóa chất M16 sâu 160"),
    (S(1000, D0 + KI / 2), 500, f"Kính cường lực dán 2 lớp {kinh}"),
    (S(xa[3], XG / 2), 400, f"Xà gồ thép hộp {XG}×{XG}×4, gioăng EPDM {JO}"),
    (P(2350, 70), 300, f"Dầm thép I vát {H0} còn {dinh(UD):.0f}, bụng 8, cánh 10"),
    (P(VUON - 12, 148.5), 200, "Máng inox 304 dày 3, dốc 1% về ống D60"),
    (P(60, -330), -480, f"Dầm kiêm lanh tô BTCT {2 * L:.0f}×{DB - DC - VT:.0f}"),
    (P(T - 20, DC + 5), -580, "Rãnh ngắt nước 10×10 dưới lanh tô"),
    (P(35, DC - 30), -680, f"Khung nhôm cửa D1, đỉnh cửa {(DC + DAY_MAI) / 1000:+.3f}"),
    (P(0, -720), -780, "Cánh cửa D1, kính cường lực 12"),
]:
    dan(neo, y, t)

# ---- mặt cắt 2-2: ngang mái, từ mép x = X0
BD, X, Y, SO = 100, -700, -2050, 5             # mép tới tim dầm; gốc hình; số nhịp
NH = (X1 - X0 - 2 * BD) / SO
HET = X + BD + NH + 550
R = lambda x0, y0, x1, y1, lop="A-DETL": h.hcn(lop, X + x0, Y + y0, X + x1, Y + y1)
E = HET - X
for x in (BD, BD + NH):                        # dầm bị cắt
    ps = [(50, 0), (50, 10), (4, 10), (4, HC - 10), (50, HC - 10), (50, HC)]
    ps = [(X + x + a, Y + c) for a, c in ps + [(-a, c) for a, c in ps[::-1]]]
    dac("A-DETL", ps, "#8a96a3")
h.net("A-DETL", (HET, Y + HC), (X + 20, Y + HC), (X + 20, Y + HC + XG), (HET, Y + HC + XG))
for y in (4, XG - 4):
    h.net("A-DETL", (X + 20, Y + HC + y), (HET, Y + HC + y))
dac("A-INSU", [(X + 20, Y + HC + XG), (HET, Y + HC + XG), (HET, Y + HC + D0), (X + 20, Y + HC + D0)], "#3d3d3d")
for x0, x1 in ((0, BD + NH - 5), (BD + NH + 5, E)):
    y0 = Y + HC + D0
    dac("A-GLAZ", [(X + x0, y0), (X + x1, y0), (X + x1, y0 + KI), (X + x0, y0 + KI)], "#7fb9d6")
    h.net("A-GLAZ", (X + x0, y0 + KI / 2), (X + x1, y0 + KI / 2))
R(BD + NH - 5, HC + D0, BD + NH + 5, HC + D0 + KI, "A-INSU")
h.net("A-DETL", (X + 15, Y + HC + D0 - 2), (X - 3, Y + HC + D0 - 2), (X - 3, Y + HC + D0 + KI + 25), (X + 12, Y + HC + D0 + KI + 25))
d, yg = m(1.2), Y + 130
h.net("A-DETL", (HET, Y - 60), (HET, yg - d), (HET + 2 * d, yg - d / 2), (HET - 2 * d, yg + d / 2), (HET, yg + d), (HET, Y + HC + D0 + KI + 60))
h.kt_ngang([X, X + BD, X + BD + NH], Y - m(7), Y)
h.kt_dung([Y, Y + HC], X - m(5), X)
for neo, y, t in [
    ((X + 5, Y + HC + D0 + KI + 25), Y + 620, "Nẹp biên nhôm chữ L, chặn nước tràn mép"),
    ((X + BD + NH, Y + HC + D0 + KI / 2), Y + 520, "Khe kính 10 trên tim dầm, bơm silicone"),
    ((X + BD + NH + 150, Y + HC + XG / 2), Y + 420, "Xà gồ liên tục, hàn lên cánh dầm"),
    ((X + BD + NH + 30, Y + 5), Y - 95, f"Dầm I cánh 100, {SO + 1} dầm cách {NH:.0f}"),
]:
    dan(neo, y, t)
h.chu("A-TEXT", (X + E / 2, Y - m(14)), "MẶT CẮT 2-2", 3)
h.ten_hinh((1500, -2700))
