# AI-02: chữa cháy bằng khí IG-541 cho kho lưu trữ sách quý (phòng 106). Tính, mặt bằng, sơ đồ, trình tự xả.
import math
from shapely.geometry import Point, Polygon, box

G, D, C, T, KT, B, Z = "F-GASS", "F-DETC", "F-COMP", "F-TEXT", "F-DIMS", "F-TABL", "F-ZONE"
Q10, Q06, TC, K1, K15 = "QCVN 10:2025/BCA ", "QCVN 06:2022/BXD ", "TCVN 7568-14:2025 ", "TCVN 7161-1", "TCVN 7161-15"
vn = lambda x, n=1: f"{x:.{n}f}".replace(".", ",")

# ================= 1. Gian bảo vệ
PH = p.phong("T1", "106")
t1 = k.tang["T1"]
X0, Y0, X1, Y1 = PH.bounds
H = (t1["cao"] - t1["san_day"]) / 1000               # thông thủy tới đáy sàn, không trần treo, không sàn kỹ thuật
S = PH.area / 1e6
V = S * H                                            # không trừ dầm, giá, sách: lượng khí tính dư về phía dập được lửa
XD = [x for _, x in k.truc_x if X0 < x < X1]         # dầm trục 300x700 cắt qua phòng
RDAM, DAY_DAM = 300, H - (.7 - t1["san_day"] / 1000)
D5 = next(c for c in k.cua("T1") if c["ma"] == "D5")
xa, xb = sorted((D5["a"][0], D5["b"][0]))
XC, YT = (xa + xb) / 2, D5["a"][1]                   # tâm cửa, tim tường

# giá di động: 11 giá kép, chạy theo phương x; vị trí bất lợi khi lối duy nhất mở ở mép Đông hoặc mép Tây
GIA_W, GIA_L, GIA_H, NG = 600, 6000, 2.4, 11
gy0 = Y1 - 350 - GIA_L
gia = lambda x: [(x + i * GIA_W, gy0, x + (i + 1) * GIA_W, gy0 + GIA_L) for i in range(NG)]
LOI = X1 - X0 - NG * GIA_W
V_DAC = NG * GIA_W * GIA_L * GIA_H * .6 / 1e6        # sách và thép chiếm khoảng 60% khối giá
V_TINH = V - V_DAC
MET_GIA = NG * 2 * GIA_L / 1000 * 6                  # sáu tầng giá, hai mặt

# ================= 2. Thời gian ra khỏi kho: giá ở hai vị trí cực đoan và cả bàn ghế nền
DICH = (XC, YT - 300)
xa_nhat = []
for vat in ([Polygon([(a, b_), (c, b_), (c, d), (a, d)]) for a, b_, c, d in gia(X0)],
            [Polygon([(a, b_), (c, b_), (c, d), (a, d)]) for a, b_, c, d in gia(X1 - NG * GIA_W)]):
    r = type(p)(k, {"T1": vat}).duong_di("T1", [DICH])
    xa_nhat.append((*r.xa_nhat(PH), r))
nen = p.duong_di("T1", [DICH]).xa_nhat(PH)
XA, DXA, RXA = max(xa_nhat, key=lambda q: q[0])
DUONG = RXA.duong(DXA)
VDI, TPU = .5, 10                                    # m/s đi chậm, khuất giá; s nghe còi và phản ứng
T_RA = TPU + max(XA, nen[0]) / VDI
TRE = 45
print("đường ra", [(round(q[0], 2), q[1]) for q in xa_nhat], "nền", nen, "t ra", T_RA)

# ================= 3. Lượng khí IG-541 (trị số nhớ theo ISO 14520, chưa có bản gốc TCVN 7161)
CTK, NOAEL, LOAEL = 41.2, 43, 52                     # % thể tích
TMIN, TMAX = 15, 30                                  # °C, kho có điều hòa
Q_CAN = p.khi_tro(V, CTK, TMIN)                      # m3 khí ở 20 °C
Q_BINH, VB, PB = 12.3, 80, 150                       # m3 một bình 80 L, 150 bar
NB = math.ceil(Q_CAN / Q_BINH)
Q_TK = NB * Q_BINH
ty = lambda t: (273.15 + t) / 293.15
nong = lambda q, v, t: 100 * (1 - math.exp(-q / v * ty(t)))
C_MIN = nong(Q_TK, V, TMIN)
C_MAX_RONG, C_MAX_DAY = nong(Q_TK, V, TMAX), nong(Q_TK, V_TINH, TMAX)
O2 = 20.9 * (1 - C_MAX_DAY / 100)
Q_TRAN = -V_TINH * math.log(1 - LOAEL / 100) / ty(TMAX)   # trên mức này kho đầy vượt LOAEL
TXA, TGIU = 60, 20                                   # s, phút
print(f"S {S:.2f} H {H} V {V:.1f} Vtịnh {V_TINH:.1f} giá {MET_GIA:.0f} m, lối {LOI}; cần {Q_CAN:.1f}, {NB} bình = {Q_TK:.1f}, trần {Q_TRAN:.1f}; C {C_MIN:.1f} {C_MAX_RONG:.1f} {C_MAX_DAY:.1f} O2 {O2:.1f}")

# ================= 4. Xả áp, kín khí, ống
DP, CD, RO, DINH = 250, .61, 1.3, .027               # Pa, -, kg/m3, phần khí xả trong giây đỉnh khi không điều áp
QD = Q_TK * DINH
A_XA = QD / (CD * math.sqrt(2 * DP / RO))
CUA_XA, TIET = (1000, 600), .55                      # cửa chớp, tỷ lệ thông
A_TK = CUA_XA[0] * CUA_XA[1] / 1e6 * TIET
ro_k, ro_h = 1.205, 1.205 * (1 - C_MIN / 100) + 1.418 * C_MIN / 100
A_RO = 4 * S * (math.sqrt(H) - math.sqrt(GIA_H)) / (CD * math.sqrt(2 * 9.81 * (ro_h - ro_k) / (ro_h + ro_k)) * TGIU * 60)
Q_ONG = Q_TK * .95 / TXA                             # m3/s ở áp suất khí quyển, trung bình
v_ong = lambda d, n: Q_ONG / n / 40 / (math.pi * (d / 1000) ** 2 / 4)   # vận tốc ở áp suất trung bình 40 bar
ONG = [("Ống góp, ống chính", 50, 1), ("Ống nhánh", 40, 2), ("Ống tới đầu phun", 25, 4)]
Q_HUT = math.ceil(V * 6 / 100) * 100                 # m3/h, 6 lần/h
print(f"đỉnh {QD:.2f} m3/s, cửa xả {A_XA:.3f} / {A_TK:.3f} m2; lỗ rò tối đa {A_RO:.3f} m2; v {[round(v_ong(d, n), 1) for _, d, n in ONG]}; hút {Q_HUT}")

# ================= 5. Thiết bị
cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
dx, dy = (X1 - X0) / 4, (Y1 - Y0) / 4
DAU = [(cx + s * dx, cy + t * dy) for t in (1, -1) for s in (-1, 1)]
BAN_DAU = p.phu(PH, DAU, 3.5)["xa_nhat_m"]
HX, HY = 29890, 23890                                # góc hốc trong phòng 105
BINH = [(HX - 190, HY - 620 - 300 * i) for i in range(NB)]
XG = HX - 490                                        # ống góp
YC = HY - 330                                        # ống chính qua tường
TU = (29010, BINH[-1][1] - 260, HX, HY)              # buồng bình
o_tran = [PH.intersection(box(a, 0, b_, 9e4)) for a, b_ in zip([X0, *(x + RDAM / 2 for x in XD)], [*(x - RDAM / 2 for x in XD), X1])]
tam = [((o.bounds[0] + o.bounds[2]) / 2) for o in o_tran]
KENH = {1: [(x, cy - 750) for x in tam], 2: [(x, cy + 750) for x in tam]}
bk, bt, trong = 0, 0, []
for n, ds in KENH.items():
    for o, q in zip(o_tran, ds):
        trong.append(o.contains(Point(q)))
        bk = max(bk, p.phu(o, [q], 7.2)["xa_nhat_m"])
        bt = max(bt, q[0] - o.bounds[0], o.bounds[2] - q[0], q[1] - o.bounds[1], o.bounds[3] - q[1])
bt = bt / 1000
print("đầu báo: xa nhất", bk, "tới tường", bt, "ô trần", [round(o.area / 1e6, 1) for o in o_tran], trong, "| đầu phun", BAN_DAU)
TUBC, NXA, NDUNG = (32625, 15640), (34800, 15740), (35080, 15740)
COI, DEN = [(XC - 180, Y0 + 170), (X1 - 170, cy)], [(XC + 180, Y0 + 170), (X1 - 170, cy + 330), (XC, YT - 1750)]
COI_NGOAI = (XC - 400, YT - 1750)
XXA, XQ = 34900, 37200

# ================= 6. Mặt bằng
h = b.hinh("KH-T1")
b.tao_khoi("binh-80", [("c", (0, 0), 133.5), ("c", (0, 0), 45)])
b.tao_khoi("nut-xa", [("n", [(-125, -125), (125, -125), (125, 125), (-125, 125)], True), ("c", (0, 0), 70)])
b.tao_khoi("nut-dung", [("n", [(-125, -125), (125, -125), (125, 125), (-125, 125)], True), ("n", [(-60, -60), (60, 60)], False), ("n", [(-60, 60), (60, -60)], False)])
b.tao_khoi("van-khoa", [("n", [(-110, -65), (110, 65), (110, -65), (-110, 65)], True), ("n", [(0, 0), (0, 120)], False)])

# ranh giới kín khí, giá
h.da_giac(Z, PH.buffer(-60))
for a, b_, c, d in gia(X0 if DXA[0] > cx else X1 - NG * GIA_W):
    h.hcn(Z, a + 15, b_, c - 15, d)
# cửa, bịt cửa sổ
S1 = [c for c in k.cua("T1") if c["loai"] == "so" and c["a"][1] > 23000 and X0 < (c["a"][0] + c["b"][0]) / 2 < X1][0]
sa, sb = sorted((S1["a"][0], S1["b"][0]))
h.to(C, [(sa, 23890), (sb, 23890), (sb, 24110), (sa, 24110)], "ANSI31")
h.net(C, (xa, YT), (xb, YT))
h.net(C, (xa, YT - 30), (xb, YT - 30))
# buồng bình
x0, y0, x1, y1 = TU
h.net(C, (x1, y0), (x0, y0), (x0, y1), (x1, y1))
h.net(C, (x1, y0 + 60), (x0 + 60, y0 + 60), (x0 + 60, y1 - 60))
for q in BINH:
    h.khoi(G, "binh-80", q)
    h.net(G, (q[0] - 133, q[1]), (XG, q[1]))
h.net(G, (XG, BINH[-1][1]), (XG, YC), (cx, YC), (cx, cy))
h.khoi(G, "van-khoa", (XG + 260, YC))
for s in (-1, 1):
    h.net(G, (cx, cy), (cx + s * dx, cy))
    for t in (-1, 1):
        h.net(G, (cx + s * dx, cy), (cx + s * dx, cy + t * dy))
for q in DAU:
    h.khoi(G, "dau-phun-khi", q, ty_le=.8)
# xả áp, quạt hút
w = CUA_XA[0] / 2
h.hcn(G, XXA - w, 23880, XXA + w, 24120)
h.khoi(G, "van-xa-ap", (XXA, 24000), ty_le=.6)
h.net(G, (XXA, 24120), (XXA, 24420))
h.net(G, (XXA - 60, 24330), (XXA, 24420), (XXA + 60, 24330))
h.khoi(G, "quat", (XQ, 24290), 90, .45)
h.net(G, (XQ, 24140), (XQ, 23760))
# báo cháy, điều khiển
for n, ds in KENH.items():
    for q in ds:
        h.khoi(D, "bc-khoi", q, ty_le=.6)
ya, xr = TUBC[1] + 150, TUBC[0]
d1, d2 = KENH[1]
h.net(D, (xr - 120, ya), (xr - 120, Y0 + 560), (d1[0], Y0 + 560), (d1[0], d1[1] - 150))
h.net(D, (d1[0] + 150, d1[1]), (d2[0] - 150, d2[1]))
e1, e2 = KENH[2]
h.net(D, (xr + 120, ya), (xr + 120, Y0 + 330), (X0 + 330, Y0 + 330), (X0 + 330, e1[1]), (e1[0] - 150, e1[1]))
h.net(D, (e1[0] + 150, e1[1]), (e2[0] - 150, e2[1]))
h.khoi(D, "bc-tu", TUBC, ty_le=.6)
h.khoi(D, "nut-xa", NXA)
h.khoi(D, "nut-dung", NDUNG)
for q in [*COI, COI_NGOAI]:
    h.khoi(D, "loa", q, ty_le=.6)
for q in DEN:
    h.khoi(D, "bc-den", q, ty_le=.6)
yw = TUBC[1] - 280                                   # cáp điều khiển chịu lửa 30 phút
h.net(D, (xr, TUBC[1] - 150), (xr, yw), (NDUNG[0], yw), (NDUNG[0], NDUNG[1] - 125))
h.net(D, (NXA[0], yw), (NXA[0], NXA[1] - 125))
h.net(D, (xr - 200, TUBC[1] - 150), (xr - 200, yw), (29850, yw), (29850, y0 + 130), (XG, y0 + 130), (XG, BINH[-1][1]))
h.net(D, (COI_NGOAI[0] - 150, COI_NGOAI[1]), (xr + 150, COI_NGOAI[1]), (xr + 150, yw))
h.net(D, (COI_NGOAI[0] + 120, COI_NGOAI[1]), (DEN[2][0] - 150, DEN[2][1]))
h.net(D, (xr + 220, ya), (xr + 220, Y0 + 170), (COI[0][0] - 150, Y0 + 170))
h.net(D, (DEN[0][0] + 150, Y0 + 170), (X1 - 170, Y0 + 170), (X1 - 170, COI[1][1] - 150))
h.net(D, (X1 - 90, cy + 480), (X1 - 90, 23840), (XQ, 23840))
h.net(D, (XQ, 23840), (XXA, 23840), (XXA, 23880))
# đường ra xa nhất
h.net(Z, DUONG)
h.tron(Z, DXA, 90)
u, w_ = DUONG[-2], DUONG[-1]
g = math.atan2(w_[1] - u[1], w_[0] - u[0])
for s in (-.4, .4):
    h.net(Z, (w_[0] - 180 * math.cos(g + s), w_[1] - 180 * math.sin(g + s)), w_)

# nhãn
def nhan(t, q, tro=None, can="trai", cao=2.3):
    """Chữ nhiều dòng; tro: điểm được chỉ."""
    t = [t] if isinstance(t, str) else t
    for i, s in enumerate(t):
        h.chu(T, (q[0], q[1] - i * 125), s, cao, can)
    if tro:
        h.net(T, tro, (q[0] - (45 if can == "trai" else -45), q[1]))

h.chu(T, (cx, cy - 1330), "KHO LƯU TRỮ SÁCH QUÝ (106)", 3.5)
h.chu(T, (cx, cy - 1500), f"{vn(S)} m² × {vn(H, 2)} m = {vn(V)} m³", 2.5)
nhan([f"4 đầu phun khí, miệng +3,15", "dưới đáy dầm, trên nóc giá"], (DAU[2][0] + 250, DAU[2][1] - 200), (DAU[2][0] + 70, DAU[2][1] - 90))
nhan("DN50", (cx - 900, YC - 110))
nhan("DN40", (cx + 700, cy + 90))
nhan("DN25", (cx + dx + 70, cy + 1100))
nhan("K1", (d1[0] + 200, d1[1] - 200)), nhan("K1", (d2[0] + 200, d2[1] - 200))
nhan("K2", (e1[0] + 200, e1[1] + 200)), nhan("K2", (e2[0] + 200, e2[1] + 200))
nhan([f"{NB} bình IG-541", "80 L, 150 bar", "buồng EI 45", "nóc +2,30,", "cửa khóa, có", "khe thông gió"], (29060, y0 - 130))
nhan(["Van khóa xả khi bảo trì,", "có giám sát về tủ"], (X0 + 120, YC - 330), (XG + 260, YC - 60))
nhan([f"Cửa xả áp {CUA_XA[0]}×{CUA_XA[1]}, tự đóng, đáy +2,85"], (XXA + 620, 24650), (XXA + 300, 24130))
nhan([f"Quạt hút sau chữa cháy {Q_HUT} m³/h,", "ống hút sát sàn, van kín khí"], (XQ + 320, 24420), (XQ + 150, 24330))
nhan("Cửa sổ S1 xây bịt EI 45", (sa + 250, 24330), None, "phai")
nhan(["D5: EI 60, kín khí,", "tự đóng, mở ra ngoài"], (XC + 950, YT - 1100), (XC + 300, YT - 60))
nhan("Nút xả tay, nút dừng tạm, cao 1,4 m", (NDUNG[0] + 420, NDUNG[1] - 480), (NDUNG[0] + 130, NDUNG[1] - 60))
nhan(["Tủ điều khiển xả khí,", "khóa chọn tự động / tay"], (TUBC[0] - 420, TUBC[1] - 480), (TUBC[0] - 250, TUBC[1] - 100), "phai")
h.hcn(Z, XC - 900, YT - 2290, XC + 900, YT - 1980)
h.chu(T, (XC, YT - 2070), "KHÍ CHỮA CHÁY ĐANG XẢ", 2.3)
h.chu(T, (XC, YT - 2200), "KHÔNG VÀO KHI ĐÈN SÁNG", 2.3)
h.chu(T, (XC, YT - 1480), "còi, đèn, biển ngoài cửa", 2.2)
nhan(f"Xa nhất {vn(XA)} m tới cửa", (DXA[0] + (160 if DXA[0] < cx else -160), DXA[1] + 130), None, "trai" if DXA[0] < cx else "phai")
nhan(["Còi, đèn", "“RA NGAY”"], (X1 - 420, cy + 330), None, "phai")

# kích thước
h.kt_ngang([X0, cx - dx, cx + dx, X1], gy0 - 250, gy0 - 200, KT)
h.kt_dung([Y0, cy - dy, cy + dy, Y1], cx - dx - 420, cx - dx - 370, KT)

# chú thích ký hiệu: đặt trên sảnh thang máy (nền trống)
lx, ly = 38330, 20700
h.chu(T, (lx, ly), "KÝ HIỆU, SỐ LƯỢNG", 3, "trai")
KH = [(G, "binh-80", 1, f"Bình khí: {NB}"), (G, "dau-phun-khi", .8, f"Đầu phun khí: {len(DAU)}"), (G, "van-khoa", 1, "Van khóa bảo trì: 1"),
      (G, "van-xa-ap", .6, "Cửa xả áp: 1"), (G, "quat", .4, "Quạt hút sau chữa cháy: 1"), (D, "bc-khoi", .6, "Đầu báo khói: 4, hai kênh K1, K2"),
      (D, "bc-tu", .5, "Tủ điều khiển xả khí: 1"), (D, "nut-xa", 1, "Nút xả tay, có nắp: 1"), (D, "nut-dung", 1, "Nút dừng tạm, giữ tay: 1"),
      (D, "loa", .6, f"Còi: {len(COI) + 1}"), (D, "bc-den", .6, f"Đèn cảnh báo: {len(DEN)}")]
for i, (l, ten, s, t) in enumerate(KH):
    y = ly - 330 - i * 340
    h.khoi(l, ten, (lx + 220, y), ty_le=s, chu_thich=True)
    h.chu(T, (lx + 520, y), t, 2.3, "trai")
h.chu(T, (lx, ly - 4150), "Nền bàn thảo luận, hai kệ chỗ bình: bỏ.", 2.2, "trai")
h.chu(T, (lx, ly - 4290), "Giá vẽ ở vị trí lối ra dài nhất.", 2.2, "trai")
# bảng kết quả ở dải phía Bắc
h.bang(B, (29100, 25950), [46, 26, 40], [["Lượng khí, người", "Tính", "Thiết kế"],
    ["Khí IG-541 ở 20 °C", f"{vn(Q_CAN)} m³", f"{NB} bình, {vn(Q_TK)} m³"],
    [f"Nồng độ, {TMIN} °C, kho rỗng", f"≥ {vn(CTK)} %", f"{vn(C_MIN)} %"],
    [f"Nồng độ, {TMAX} °C, kho đầy", f"LOAEL {LOAEL} %", f"{vn(C_MAX_DAY)} %, cấm ở lại"],
    ["Ra khỏi kho / trễ xả", f"{math.ceil(T_RA)} s", f"{TRE} s"]], 6, 2.3, T)
h.bang(B, (33300, 25950), [44, 26, 28], [["Gian kín, xả", "Tính", "Thiết kế"],
    ["Lỗ xả áp thông thủy", f"{vn(A_XA, 2)} m²", f"{vn(A_TK, 2)} m²"],
    ["Xả 95 % lượng khí", "≤ 60 s", f"{TXA} s"],
    ["Giữ nồng độ", "≥ 10 min", f"{TGIU} min"],
    ["Tổng lỗ rò khi thử kín", f"≤ {vn(A_RO, 2)} m²", "thử quạt cửa"]], 6, 2.3, T)
h.ten_hinh((40400, 12700), lop=T)

# ================= 7. Sơ đồ nguyên lý (không tỷ lệ), trình tự theo giây, bảng
s = b.hinh("KH-SD")
s.ten_hinh((33000, 1700), lop=T)
c_ = lambda q, t, cao=2.3, can="giua", goc=0: s.chu(T, q, t, cao, can, goc)
s.chu(T, (1000, 45000), "A. SƠ ĐỒ NGUYÊN LÝ", 3.5, "trai")
RX, RY, RW, RH = 14500, 30500, 17000, 9500           # kho
z = lambda m: RY + m / H * RH
s.hcn(Z, RX, RY, RX + RW, RY + RH)
s.hcn(Z, RX - 200, RY - 200, RX + RW + 200, RY + RH + 200)
for i in range(NG):
    a = RX + 2600 + i * 1000
    s.hcn(Z, a, RY, a + 850, z(GIA_H))
c_((RX + 8000, z(1.2)), "GIÁ DI ĐỘNG 2,4 m: khi báo cháy tự dừng, tách khe đều cho khí vào", 2.5)
# cụm bình
bx = [1900 + i * 1000 for i in range(NB)]
s.hcn(Z, 1000, RY - 200, bx[-1] + 1000, z(2.75))
ym = z(2.1)
for i, x in enumerate(bx):
    s.hcn(G, x - 330, RY, x + 330, z(1.3))
    s.net(G, (x, z(1.3)), (x, ym))
    s.khoi(G, "van-1-chieu", (x, z(1.72)), 90, .8)
s.net(G, (bx[0], ym), (bx[-1] + 500, ym), (bx[-1] + 500, z(3.35)), (RX + 13500, z(3.35)))
s.khoi(G, "van-khoa", (bx[-1] + 500, z(2.45)), 90, 2.5)
s.net(G, (bx[0] - 500, z(1.45)), (bx[-1] + 330, z(1.45)))
s.khoi(G, "van-dien", (bx[0] - 500, z(1.45)), 90, .9)
c_((6900, z(2.95)), f"{NB} BÌNH IG-541 80 L, 150 bar, tổng {vn(Q_TK)} m³", 2.5)
c_((1100, RY - 650), "Bình chủ: van điện và tay kéo cơ khí; áp kế có tiếp điểm báo tụt áp", 2.3, "trai")
c_((9200, z(3.6)), "Van khóa bảo trì → giảm áp", 2.3)
for x in (RX + 4500, RX + 13500):
    s.net(G, (x, z(3.35)), (x, z(3.0)))
    s.khoi(G, "dau-phun-khi", (x, z(2.95)), ty_le=1.6)
c_((RX + 9000, z(2.95)), "4 đầu phun (2 hàng × 2), cân bằng", 2.3)
c_((RX + 9000, z(3.35) + 300), "DN50 → DN40 → DN25", 2.3)
for x, n in ((RX + 1700, 1), (RX + 3000, 2), (RX + 10000, 1), (RX + 11300, 2)):
    s.khoi(D, "bc-khoi", (x, z(3.95)), ty_le=.9)
    c_((x + 600, z(3.93)), f"K{n}", 2.3)
s.khoi(D, "loa", (RX + 700, z(2.9)))
s.khoi(D, "bc-den", (RX + 700, z(2.55)))
c_((RX + 300, z(2.25)), "“RA NGAY”", 2.2, "trai")
# cửa xả áp, quạt
RX2 = RX + RW
s.hcn(G, RX2 - 200, z(2.85), RX2 + 400, z(3.45))
for i in range(4):
    s.net(G, (RX2 - 150, z(2.9 + i * .14)), (RX2 + 350, z(3.0 + i * .14)))
s.net(G, (RX2 + 400, z(3.15)), (RX2 + 1400, z(3.15)))
s.net(G, (RX2 + 1100, z(3.15) + 180), (RX2 + 1400, z(3.15)), (RX2 + 1100, z(3.15) - 180))
c_((RX2 + 600, z(3.62)), "Xả áp ra", 2.2, "trai")
c_((RX2 + 600, z(3.5)), "ngoài nhà", 2.2, "trai")
s.net(G, (RX2 - 900, z(.3)), (RX2 + 1100, z(.3)))
s.khoi(G, "van-dien", (RX2 - 500, z(.3)), ty_le=.8)
s.khoi(G, "quat", (RX2 + 1450, z(.3)))
c_((RX2 + 600, z(.72)), "Quạt hút,", 2.2, "trai")
c_((RX2 + 600, z(.6)), f"{Q_HUT} m³/h", 2.2, "trai")
# điều khiển
s.chu(T, (1000, 27800), "Tín hiệu điều khiển", 2.8, "trai")
yk = 26300
HOP = [("K1, K2 · nút xả tay", 6400), ("TỦ ĐIỀU KHIỂN XẢ KHÍ", 7400), (f"Trễ {TRE} s · nút dừng tạm", 7000), ("Van điện bình chủ", 5800)]
x = 1000
for i, (t, rw) in enumerate(HOP):
    s.hcn(D, x, yk - 500, x + rw, yk + 500)
    c_((x + rw / 2, yk), t, 2.5)
    if i:
        s.net(D, (x - 1400, yk), (x, yk))
        s.net(D, (x - 300, yk + 150), (x, yk), (x - 300, yk - 150))
    if i == 1:
        xt = x + rw / 2
    x += rw + 1400
s.net(D, (xt, yk - 500), (xt, yk - 1100), (xt + 800, yk - 1100))
c_((xt + 1000, yk - 1100), "↔ tủ báo cháy của nhà: cháy K1, cháy K2, đã xả, sự cố, tụt áp, van khóa; tắt điều hòa", 2.3, "trai")

# ---- trình tự
s.chu(T, (1000, 23600), "B. TRÌNH TỰ XẢ THEO GIÂY (mốc 0 là khi cả hai kênh K1 và K2 báo cháy, hoặc ấn nút xả tay)", 3.5, "trai")
t_giu = TRE + TXA + TGIU * 60
M = {"k1": 12800, 0: 16200, TRE: 21600, TRE + TXA: 26200, t_giu: 31200, "het": 35400}
vt = lambda g: M[0] + (M[TRE] - M[0]) * g / TRE
yd, hg = 21700, 1330
TEN = [("Chuông báo trước, báo phòng trực", "k1", "het"), ("Còi, đèn “RA NGAY” trong kho", 0, t_giu), ("Tắt điều hòa, đóng van gió (≤ 15 s)", 0, 15),
       ("Giá di động dừng, tách khe", 0, 15), ("Người ra khỏi kho", 0, math.ceil(T_RA)), ("Nút dừng tạm có tác dụng", 0, TRE),
       ("Mở van, xả 95 % lượng khí", TRE, TRE + TXA), ("Cửa xả áp mở rồi tự đóng", TRE, TRE + TXA), ("Đèn ngoài cửa “KHÔNG VÀO”", TRE, "het"),
       ("Cửa đóng, giữ nồng độ", TRE + TXA, t_giu), ("Bật quạt hút, đo O2", t_giu, "het")]
yc = yd - hg * len(TEN) - 100
for t, x in M.items():
    if t != "het":
        s.net(Z, (x, yd + 250), (x, yc))
        c_((x, yd + 550), {"k1": "K1 báo", 0: "0 s"}.get(t, f"{t} s"), 2.5)
for i, (t, a, e) in enumerate(TEN):
    y = yd - hg * (i + .5)
    c_((1000, y), t, 2.5, "trai")
    xa_, xe = (M[q] if q in M else vt(q) for q in (a, e))
    l = G if "xả" in t and a == TRE else D
    s.hcn(l, xa_, y - 300, xe, y + 300)
    if "Mở van" in t:
        s.to(G, [(xa_, y - 300), (xe, y - 300), (xe, y + 300), (xa_, y + 300)], "ANSI31")
    if "Người ra" in t:
        c_((M[TRE] + 200, y), f"{math.ceil(T_RA)} s, dự phòng {TRE - math.ceil(T_RA)} s", 2.3, "trai")
    if "giữ nồng độ" in t:
        c_(((xa_ + xe) / 2, y), f"{TGIU} min", 2.3)
for i, t in enumerate(["Giữ nút dừng tạm: đồng hồ trễ ngừng; thả ra: đếm lại từ đầu. Đã xả thì không dừng được.",
                       "Vào kho: gạt khóa về “tay”. Ở lại làm việc hoặc bảo trì: đóng thêm van khóa, tủ báo “hệ thống bị cô lập”.",
                       "Chỉ vào lại khi O2 ≥ 19,5 % đo ở sàn và ở nóc giá; đội vào trước đeo bình thở."]):
    c_((1000, yc - 500 - i * 480), t, 2.4, "trai")

# ---- bảng
xb_, yb_ = 37500, 45200
def bang(ten, cot, dong, cao=6.2):
    global yb_
    s.chu(T, (xb_, yb_ - 200), ten, 3.2, "trai")
    s.bang(B, (xb_, yb_ - 600), cot, dong, cao, 2.3, T)
    yb_ -= 600 + len(dong) * cao * 100 + 700
bang("C. LƯỢNG KHÍ, XẢ ÁP, ỐNG", [112, 70, 90], [["Đại lượng", "Công thức, điều kiện", "Kết quả"],
    ["Thể tích gian, không trừ giá và sách", f"{vn(S)} × {vn(H, 2)}", f"{vn(V)} m³"],
    ["Thể tích tịnh khi giá đầy (trừ 60 % khối giá)", f"V - {vn(V_DAC)}", f"{vn(V_TINH)} m³"],
    ["Nồng độ thiết kế (*)", "lấy trị loại B, ≥ loại A", f"{vn(CTK)} %"],
    [f"Khí cần ở {TMIN} °C, quy về 20 °C", "V·ln[100/(100-C)]·293/288", f"{vn(Q_CAN)} m³"],
    ["Bình 80 L, 150 bar (*)", f"{vn(Q_BINH)} m³ mỗi bình", f"{NB} bình, {vn(Q_TK)} m³"],
    ["Lượng khí ứng với LOAEL 52 % khi kho đầy", f"ở {TMAX} °C", f"{vn(Q_TRAN)} m³"],
    ["Nồng độ thấp nhất: kho rỗng", f"{TMIN} °C", f"{vn(C_MIN)} %"],
    ["Nồng độ cao nhất: kho rỗng / kho đầy", f"{TMAX} °C", f"{vn(C_MAX_RONG)} % / {vn(C_MAX_DAY)} %"],
    ["O2 còn lại thấp nhất, kho đầy", "20,9·(1 - C)", f"{vn(O2)} %"],
    ["Lưu lượng khí đỉnh", "2,7 % lượng khí mỗi giây", f"{vn(QD, 2)} m³/s"],
    ["Lỗ xả áp, tường chịu 250 Pa", "Qđ/[0,61·√(2ΔP/ρ)]", f"cần {vn(A_XA, 2)}, có {vn(A_TK, 2)} m²"],
    ["Vận tốc DN50 / DN40 / DN25, ở 40 bar", "sơ bộ", " / ".join(vn(v_ong(d, n), 0) for _, d, n in ONG) + " m/s"]])
bang("D. CHỌN CHẤT CHỮA CHÁY (đám cháy A1: giấy, cháy âm ỉ)", [42, 52, 178], [["Chất", "Bảng 2, loại A", "Kết luận"],
    ["IG-541", "khí trơ: thấp (+)", "CHỌN: không để cặn, không sinh axit làm hỏng giấy, CO2 giúp người lỡ kẹt thở sâu hơn"],
    ["IG-100 (nitơ)", "thấp (+)", "Phương án hai: cùng cỡ bình; không có CO2 hỗ trợ thở"],
    ["CO2", "thấp (+)", "LOẠI: nồng độ dập lửa gây chết người"],
    ["HFC-227ea, FK-5-1-12", "thấp (+)", "Không chọn: phân hủy sinh HF ăn mòn giấy, da; yếu với cháy âm ỉ"],
    ["Sol-khí", "hiệu quả (++)", "LOẠI: cặn kiềm bám sách, che mắt người đang chạy ra"],
    ["Bột", "hiệu quả (++)", "LOẠI: cặn phá hỏng tài liệu, không giữ được nồng độ"],
    ["Nước phun sương", "hiệu quả (++)", "Dập âm ỉ tốt nhất nhưng ướt sách; chủ đầu tư loại kho khỏi vùng nước"]])
bang("E. ĐIỀU KIỆN PHẢI THỬ TRƯỚC KHI ĐƯA VÀO DÙNG", [150, 122], [["Việc", "Trị số"],
    ["Thử kín bằng quạt cửa; tổng diện tích lỗ rò tương đương", f"≤ {vn(A_RO, 2)} m² để giữ {TGIU} min tại nóc giá"],
    ["Chèn kín lỗ ống, cáp, đỉnh tường sát đáy sàn", "EI 45, kín khí"],
    ["Còi trong kho", "65 đến 105 dBA, trên nền ≥ 10 dBA"],
    ["Cáp đầu báo và cáp điều khiển xả", "chịu lửa 30 min"],
    ["Nguồn nuôi dự phòng của tủ xả khí", "cùng mức tủ báo cháy"],
    ["Tính lại ống, đầu phun, lỗ giảm áp bằng phần mềm của hãng bình", "trước khi đặt hàng"]])
c_((xb_, yb_ + 200), "(*) Trị số nhớ theo bộ ISO 14520, chưa đối chiếu TCVN 7161-1, 7161-15.", 2.3, "trai")
# ---- mặt cắt ngang kho, đúng tỷ lệ 1:100
s.chu(T, (xb_, 21300), "F. MẶT CẮT NGANG KHO, NHÌN VỀ PHÍA BẮC (TL 1:100)", 3.2, "trai")
ox, oy = 45500 - X0, 14300
P_ = lambda x, m: (ox + x, oy + m * 1000)
o = lambda l, x0_, m0, x1_, m1: s.hcn(l, *P_(x0_, m0), *P_(x1_, m1))
o(Z, 29010, -.15, X1 + 220, 0), o(Z, 29010, H, X1 + 220, H + .15)
o(Z, 29890, 0, X0, H), o(Z, X1, 0, X1 + 220, H), o(Z, 29010, 0, 29070, 2.3), o(Z, 29010, 2.3, 29890, 2.36)
for x in XD:
    o(Z, x - RDAM / 2, DAY_DAM, x + RDAM / 2, H)
for a, _, c, _ in gia(X0):
    o(Z, a + 15, 0, c - 15, GIA_H)
o(G, BINH[0][0] - 133, 0, BINH[0][0] + 133, 1.5)
zo = 3.35
s.net(G, P_(BINH[0][0], 1.5), P_(XG, 1.9), P_(XG, zo), P_(cx + dx, zo))
for x in (cx - dx, cx + dx):
    s.net(G, P_(x, zo), P_(x, zo - .1))
    s.khoi(G, "dau-phun-khi", P_(x, zo - .2), ty_le=.6)
o(G, XXA - 500, 2.85, XXA + 500, 3.45)
for x in tam:
    s.khoi(D, "bc-khoi", P_(x, H - .12), ty_le=.45)
s.kt_dung([oy, oy + GIA_H * 1000, oy + (zo - .2) * 1000, oy + H * 1000], ox + X1 + 1200, ox + X1 + 400, KT)
s.kt_ngang([ox + X0, ox + X0 + NG * GIA_W, ox + X1], oy - 1000, oy - 300, KT)
def chi(t, q, tu, can="trai"):
    c_(q, t, 2.3, can)
    s.net(T, tu, (q[0] - 100 if can == "trai" else q[0] + 100, q[1]))
chi("Buồng bình, 105", (43600, oy + 1000), P_(BINH[0][0] - 133, 1.0), "phai")
chi("Ống DN50", (43600, oy + 2900), P_(XG, 2.9), "phai")
chi("Dầm trục, đáy +3,50", (43600, oy + 4900), P_(XD[0] - RDAM / 2, 3.9), "phai")
chi("K1 (K2 ngay sau)", (ox + tam[1] + 900, oy + 4900), P_(tam[1] + 60, H))
chi("Cửa xả áp tường Bắc", (ox + X1 + 2100, oy + 3700), P_(XXA + 500, 3.3))
chi("Đầu phun +3,15", (ox + X1 + 2100, oy + 3050), P_(cx + dx + 90, zo - .2))
chi("Giá di động; lối 1180", (ox + X1 + 2100, oy + 550), P_(X0 + NG * GIA_W - 15, .55))
for i, t in enumerate(["Khí phun dưới đáy dầm nên qua được cả hai ô trần.", "Tường xây sát đáy sàn, bịt kín hai bên dầm; không có trần treo, sàn nâng.",
                       "Cửa xả áp, quạt hút: mép ngoài không hướng vào lối đi, có lưới và biển báo."]):
    c_((xb_, oy - 2200 - i * 480), t, 2.4, "trai")
print("đáy bảng", yb_, "đáy trình tự", yc - 1500)

# ================= 8. Khai
chua = "chưa có bản gốc"
Y = lambda muc, can, trich, yc_, tk, dat: {"muc": muc, "can_cu": can, "trich": trich, "yeu_cau": yc_, "thiet_ke": tk, "dat": dat}
b.khai("khi", [
    Y("Kho phải có chữa cháy tự động", Q10 + "Bảng A.3 mục 5.1.2", "Từ 250 000 đơn vị trở lên vào diện tích vào diện tích", "Có, mọi diện tích", f"Hệ thống khí IG-541, {NB} bình, phủ toàn kho", Q_TK >= Q_CAN),
    Y("Chất hợp đám cháy A1", Q10 + "1.5.5, Bảng 2", "được phép lựa chọn một trong các chất chữa cháy này nhằm hạn chế việc hư hại các thiết bị", "Chất có hiệu quả với loại A", "Khí trơ, hiệu quả thấp (+); chọn để không hỏng sách. Bảng 2 ghi CO2, nitơ, không ghi tên IG-541", None),
    Y("Người ra hết trước khi xả", Q10 + "2.5.3", "đảm bảo cho người cuối cùng thoát ra khỏi căn phòng hoặc vùng cần bảo vệ trước khi hệ thống tự động xả", f"≥ {math.ceil(T_RA)} s ({vn(max(XA, nen[0]))} m, 0,5 m/s, phản ứng 10 s)", f"Trễ {TRE} s", TRE >= T_RA),
    Y("Hai kênh báo cháy", TC + "5.13.2", "phải được kiểm soát bằng 2 đầu báo cháy tự động thuộc 2 kênh", "2 kênh phủ mọi điểm", f"K1, K2; điểm xa nhất {vn(bk, 2)} m với từng kênh", bk <= 7.2),
    Y("Tầm phủ đầu báo khói", TC + "5.9.1.1.2", "khoảng cách từ điểm bất kỳ trên trần phẳng đến đầu báo cháy gần nhất không vượt quá 7,2 m", "≤ 7,2 m", f"{vn(bk, 2)} m", bk <= 7.2),
    Y("Đầu báo tới tường, dầm", TC + "5.9.1.1.4.1", "Khoảng cách từ hàng đầu báo cháy gần nhất tới tường hoặc vách ngăn không được vượt quá 5,1 m", "0,5 đến 5,1 m", f"xa nhất {vn(bt, 2)} m", bt <= 5.1),
    Y("Ô trần giữa dầm", TC + "5.9.1.1.6 f", "diện tích của khu vực giữa các dầm nhà ≥ 9 m2, các đầu báo cháy phải được lắp đặt trong các khu vực giữa các dầm nhà", "Mỗi ô ≥ 9 m² có đầu báo", f"{len(o_tran)} ô, mỗi ô một đầu mỗi kênh", all(trong)),
    Y("Cáp kích hoạt xả", TC + "5.14.6", "báo cháy dùng để kích hoạt hệ thống chữa cháy tự động là loại chịu nhiệt cao", "Chịu lửa 30 min", "Cáp chịu lửa 30 min, trong ống thép", True),
    Y("Âm lượng còi", TC + "5.11.2.1", "độ âm không nhỏ hơn 65 dBA và không lớn hơn 105 dBA", "65 đến 105 dBA", "2 còi trong kho, 1 ngoài; đo khi nghiệm thu", None),
    Y("Ngăn cháy quanh kho", Q06 + "4.5", "bộ phận ngăn cháy có giới hạn chịu lửa tối thiểu EI 45", "≥ EI 45", "Tường gạch 190 trát hai mặt tới đáy sàn; cửa EI 60; cửa sổ xây bịt", True),
    Y("Miễn hút khói cho kho", Q06 + "D.3 b", "Các gian phòng được trang bị chữa cháy tự động bằng khí, bột, aerosol", "Không buộc hút khói", "Không hút khói khi cháy; quạt hút chỉ chạy sau giữ nồng độ", True),
    Y("Dùng đúng tiêu chuẩn khí", Q10 + "2.5.2", "TCVN 6101, TCVN 7161-1, TCVN 7161-5, TCVN 7161-9, TCVN 7161-13, TCVN 7161-14, TCVN 7161-15", "TCVN 7161-1, 7161-15", "Tính theo phương pháp ngập toàn phần, trị số nhớ", None),
    Y("Nồng độ thiết kế", K15, chua, f"≥ {vn(CTK)} % (trị loại B)", f"{vn(C_MIN)} % ở {TMIN} °C, kho rỗng", None),
    Y("Nồng độ với người", K1, chua, f"NOAEL {NOAEL} %, LOAEL {LOAEL} %", f"{vn(C_MAX_RONG)} % kho rỗng, {vn(C_MAX_DAY)} % kho đầy, O2 {vn(O2)} %: quá LOAEL khi kho đầy; không ai được ở lại, trễ xả {TRE} s và van khóa khi có người làm việc", None),
    Y("Thời gian xả 95 %", K1, chua, "≤ 60 s", f"{TXA} s, ống sơ bộ", None),
    Y("Thời gian giữ nồng độ", K1, chua, "≥ 10 min; cháy âm ỉ dài hơn", f"{TGIU} min, lỗ rò ≤ {vn(A_RO, 2)} m²", None),
    Y("Cửa xả áp", K1, chua, f"≥ {vn(A_XA, 2)} m² thông thủy ở 250 Pa", f"{CUA_XA[0]}×{CUA_XA[1]}, {vn(A_TK, 2)} m²", None),
  ],
  thong_so={"dem": {"binh-80": NB, "dau-phun-khi": len(DAU), "bc-khoi": 4, "bc-tu": 1, "nut-xa": 1, "nut-dung": 1, "loa": len(COI) + 1, "bc-den": len(DEN), "van-khoa": 1, "van-xa-ap": 1, "quat": 1},
            "V_gian_m3": round(V, 1), "khi_can_m3": round(Q_CAN, 1), "khi_co_m3": round(Q_TK, 1), "tre_xa_s": TRE, "giu_min": TGIU},
  giao={"dien": {"P_kW": .6}, "lien_dong": [["báo cháy", "xả khí"], ["nút ấn", "xả khí"], ["báo cháy", "thông gió, điều hòa"], ["báo cháy", "loa, chuông, đèn"]]},
  can_quyet=[
    f"Số 300 000 đơn vị không khớp diện tích: {vn(S, 0)} m² chỉ đủ khoảng {MET_GIA:.0f} m giá, chừng {MET_GIA * 35 / 1000:.0f} 000 quyển dày trung bình. Nếu “đơn vị” là quyển và thật sự dưới 250 000 thì mục 5.1.1 không buộc chữa cháy tự động; nếu giữ 300 000 thì cần kho lớn hơn nhiều, phải tính lại khí. Đang giữ hệ khí.",
    "Thiếu bản gốc TCVN 7161-1, 7161-15 (và 7161-13 nếu dùng nitơ): nồng độ, NOAEL, LOAEL, lượng nạp bình, thời gian xả và giữ là trị số nhớ. Phải bổ sung trước khi trình duyệt.",
    "Chọn IG-541 hay IG-100: Bảng 2 QCVN 10 chỉ ghi CO2, nitơ. IG-100 đúng tên trong bảng nhưng không có CO2 hỗ trợ thở; IG-541 an toàn hơn cho người, cần cơ quan thẩm duyệt chấp nhận xếp cùng nhóm khí trơ.",
    "Khí khó dập hẳn cháy âm ỉ trong khối giá đóng kín: cần giá di động có chế độ tách khe khi báo cháy. Không có chế độ này thì phải dùng giá cố định hoặc đổi sang phun sương.",
    f"Bình dự trữ: đang không đấu sẵn cụm thứ hai, sau khi xả kho không được bảo vệ tới khi nạp lại. Đấu sẵn {NB} bình dự trữ thì an toàn hơn cho sách, cần thêm khoảng 3 m² buồng bình.",
    "Buồng bình lấy chỗ hai kệ tường của khu tra cứu 105. Phương án khác: buồng cách nhiệt ngoài tường Bắc, giữ được kệ nhưng bình chịu nắng nóng, phải giữ 0 đến 50 °C.",
    f"Nhiệt độ kho lấy {TMIN} đến {TMAX} °C. Mất điều hòa mùa đông xuống dưới {TMIN} °C thì nồng độ giảm; cần báo động nhiệt độ; không nên thêm bình.",
    f"Kho chất đầy giá thì nồng độ lên tới {vn(C_MAX_DAY)} %, vượt LOAEL {LOAEL} % (lượng khí ứng với LOAEL là {vn(Q_TRAN)} m³, giả định sách và thép chiếm 60 % khối giá). Giữ 11 bình thì an toàn dựa hoàn toàn vào trễ xả và van khóa; giảm còn 10 bình thì nồng độ kho rỗng chỉ {vn(nong(10 * Q_BINH, V, TMIN))} %, không đủ dập cháy. Đang giữ 11 bình, cấm làm việc trong kho khi van khóa chưa đóng.",
    "Tường gạch lấy chịu 250 Pa; kết cấu phải xác nhận. Tải sàn cho giá di động đầy sách cũng chưa kiểm.",
  ])
