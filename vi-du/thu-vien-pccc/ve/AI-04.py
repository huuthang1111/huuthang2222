"""AI-04: trạm bơm, bể nước chữa cháy (TB-SD). Nhu cầu chép từ phan/AI-03.json (hệ hong-nuoc → giao → bom-be)."""
import math

so = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
G, MPA, BAR = 9.81, 101.97, 10.197  # m/s2; m cột nước / MPa, / bar

# ---- 1. Nhu cầu: AI-03, hong-nuoc. Sprinkler, khí-bọt, ngoài nhà: khung ghi không phải trang bị
CAN = {"hong-nuoc": {"ai": "AI-03", "Q": 3.25, "H": 36.0, "t": 60, "khoa_max": 47.5}}
HONG_XA = (3.2, .328, 1.2)   # HN1.1 theo HN-SD: Q L/s, MPa, cao độ họng
HONG_GAN = (3.22, .332, 1.2)  # HN1.2
Q, H_CAN = sum(c["Q"] for c in CAN.values()), max(c["H"] for c in CAN.values())
V_CAN = sum(c["Q"] * c["t"] * .06 for c in CAN.values())

# ---- 2. Bể ngầm dưới nhà bơm. Khuôn nhà bơm theo ve/AI-03.py
NHA = (42600, 25700, 47600, 29000)
Z_SAN = -.45
TUONG, VACH = .2, .2
A_NGAN = ((NHA[2] - NHA[0]) / 1000 - 2 * TUONG - VACH) / 2, (NHA[3] - NHA[1]) / 1000 - 2 * TUONG
MNCN, MNTN, DAY, RON = -1.0, -2.2, -2.25, -2.75
Z_HUT, Z_TRUC = -2.55, -.05   # miệng rọ hút; trục bơm, mặt đặt áp kế
V_NGAN = A_NGAN[0] * A_NGAN[1] * (MNCN - MNTN)
V = 2 * V_NGAN
BU = 0  # chưa có số liệu mạng khu vực nên không trừ phần bù
T_HOI = 24
D_CAP, V_CAP = 25, 1.0
q_cap = V_CAP * math.pi * (D_CAP / 1000) ** 2 / 4 * 3600

# ---- 3. Cột áp toàn phần tại mực nước thấp nhất, chỉ còn một ống hút
DN = 80
v = p.van_toc(Q, DN)
K_HUT = 8 + 2 * .9 + 2 * 1.8 + 3 * .2 + .5      # rọ hút có van đáy, 2 cút, 2 tê, 3 van chặn, côn lệch
K_DAY = 2.5 + 2 * 1.8 + 3 * .2 + 2 * .9         # van một chiều, 2 tê, 3 van chặn, 2 cút
h_hut = K_HUT * v ** 2 / (2 * G) + p.ton_that(Q, DN, 7)
h_day = K_DAY * v ** 2 / (2 * G) + p.ton_that(Q, DN, 6)
h_cu = p.ton_that(Q, DN, 5 * 1.3)               # AI-03 đã tính 5 m ống trong trạm
h_them = max(0, h_day - h_cu)
nang = Z_SAN - MNTN
H_TP = H_CAN + nang + h_hut + h_them
H_B = float(math.ceil(H_TP))
H_KHOA = round(1.2 * H_B, 1)                    # giới hạn đặt cho nhà cung cấp
H_DAY = H_B - nang - h_hut - h_them             # còn lại ở đầu đẩy, tính từ sàn
khoa_day = H_KHOA - (Z_SAN - MNCN)              # khóa van, bể đầy, tính từ sàn
p_khoa = (khoa_day - (HONG_XA[2] - Z_SAN)) / MPA
a = (H_KHOA - H_B) / Q ** 2                     # đường đặc tính tối thiểu H = Hk - a.q2
H_150 = H_KHOA - a * (1.5 * Q) ** 2


def lam_viec(hong, mn):
    """Lưu lượng thật khi một họng mở, mực nước mn."""
    q0, _, z = hong
    R = (H_CAN - (z - Z_SAN)) / q0 ** 2 if hong is HONG_GAN else (HONG_XA[1] * MPA + .88) / q0 ** 2
    return math.sqrt((H_KHOA - (Z_SAN - mn) - (z - Z_SAN)) / (R + a + (h_hut + h_them) / Q ** 2))


q_cuoi, q_day = lam_viec(HONG_XA, MNTN), lam_viec(HONG_GAN, MNCN)
V_THAT = q_day * 60 * .06
t_be = V / (q_day * .06)
H_KHI, H_HOI = 10.33, .57                       # khí quyển mức biển; hơi nước 35 °C
cao_hut = Z_TRUC - MNTN
NPSH = H_KHI - H_HOI - cao_hut - h_hut
NPSH_R = 4.0
h_lt = 3 * p.van_toc(Q, 150) ** 2 / (2 * G)     # chênh mực nước hai ngăn qua ống liên thông
ngap = MNTN - Z_HUT
D_RO = .15
ngap_can = D_RO + 2.3 * (Q / 1000 / (math.pi * D_RO ** 2 / 4)) / math.sqrt(G * D_RO) * D_RO

# ---- 4. Động cơ, bơm bù, áp cài đặt
ETA, KD = .50, 1.3
DC = (.37, .55, .75, 1.1, 1.5, 2.2, 3, 4, 5.5, 7.5, 11)
chon = lambda P: min(x for x in DC if x >= P)
P_TT = 1000 * G * Q / 1000 * H_B / (1000 * ETA) * KD
P_B = chon(P_TT)
Q_BU, H_BU, ETA_BU, KD_BU = .3, 50.0, .35, 1.5
P_BU = chon(1000 * G * Q_BU / 1000 * H_BU / (1000 * ETA_BU) * KD_BU)
AP = {"ngat_bu": 4.4, "chay_bu": 3.7, "chay_1": 3.3, "chay_2": 2.7, "an_toan": 5.0}  # bar tại trục bơm
p_bu = (AP["ngat_bu"] * BAR - (HONG_XA[2] - Z_TRUC)) / MPA
p_at = (AP["an_toan"] * BAR - (HONG_XA[2] - Z_TRUC)) / MPA
V_MOI, v_ong = .5, 2 * 7 * math.pi * .08 ** 2 / 4
for t, x in (("Q,H cần", (Q, H_CAN)), ("V cần, có", (V_CAN, V, V_THAT, t_be)), ("v, h hút, đẩy, thêm", (v, h_hut, h_day, h_them)), ("H tp, chọn, khóa, đầu đẩy", (H_TP, H_B, H_KHOA, H_DAY)),
             ("khóa van tính từ sàn, MPa", (khoa_day, p_khoa)), ("q phút cuối, bể đầy", (q_cuoi, q_day)), ("NPSH", (NPSH,)), ("P", (P_TT, P_B, P_BU)),
             ("bù", (p_bu, p_at)), ("liên thông, ngập", (h_lt, ngap, ngap_can)), ("nạp", (q_cap, V / q_cap, H_150, v_ong))):
    print(t, [round(float(i), 3) for i in x])
assert H_BU > AP["ngat_bu"] * BAR + cao_hut + .3

# ================= SƠ ĐỒ
h = b.hinh("TB-SD")
T, O, B_, E, Z = "F-TEXT", "F-PIPE", "F-PUMP", "F-ELEC", "F-ZONE"
b.tao_khoi("ro-hut", [("n", [(-200, -200), (200, -200), (120, 200), (-120, 200)], True), ("n", [(-170, -60), (170, -60)], False), ("n", [(-150, 70), (150, 70)], False)])
b.tao_khoi("luu-luong", [("c", (0, 0), 260), ("n", [(-130, -150), (0, 160), (130, -150)], False)])
b.tao_khoi("cam-bien-ap", [("c", (0, 0), 200), ("n", [(-60, -110), (-60, 110), (60, 110), (60, 0), (-60, 0)], False)])
b.tao_khoi("van-an-toan", [("n", [(-200, -120), (200, 120), (200, -120), (-200, 120)], True), ("n", [(0, 0), (0, 260)], False), ("n", [(-80, 130), (80, 190)], False), ("n", [(-80, 200), (80, 260)], False)])
chu = lambda q, t, c=2.0, can="trai", goc=0: h.chu(T, q, t, c, can, goc)
Y_SAN, Y_TRAN, Y_HUT, Y_BOM, Y_DAY = 14500, 13800, 17000, 19600, 24500
XB, XS = {"BC1": 8500, "BC2": 21500, "BB": 27000}, (12800, 17200)
# bể
h.hcn(Z, 2500, Y_SAN, 36500, 27500)
chu((2900, 26900), "NHÀ BƠM, sàn -0,450", 2.8)
h.hcn(B_, 3700, Y_TRAN, 29300, Y_SAN)
h.to(B_, [(3700, Y_TRAN), (29300, Y_TRAN), (29300, Y_SAN), (3700, Y_SAN)])
for s in (-1, 1):  # hai ngăn đối xứng, hố hút sát vách ngăn
    X = lambda d: 15000 + s * d
    xn = 29000 if s > 0 else 4000
    h.net(B_, [(xn, Y_TRAN), (xn, 8000), (X(3200), 8000), (X(3200), 6300), (X(150), 6300), (X(150), Y_TRAN)], kin=True)
    for y in (12300, 8300):
        h.net(Z, (min(xn, X(150)), y), (max(xn, X(150)), y))
for y, z in ((Y_SAN, Z_SAN), (12300, MNCN), (8300, MNTN), (6300, RON)):
    h.cao_do((30000, y), z * 1000, "F-DIMS", 1)
for y, t in ((12300, "mực nước cao nhất"), (8300, "mực nước thấp nhất"), (6300, "đáy hố hút")):
    chu((29500, y - 320), t)
for x, n in ((8300, 1), (22000, 2)):
    h.chu(T, (x, 11000), f"NGĂN {n}", 2.8)
    h.chu(T, (x, 10450), f"{so(A_NGAN[0], 2)} x {so(A_NGAN[1], 2)} x {so(MNCN - MNTN, 2)} m = {so(V_NGAN, 2)} m³ hữu ích", 2)
# ống hút, ống góp hút
for i, x in enumerate(XS, 1):
    h.khoi(B_, "ro-hut", (x, 7100))
    h.net(O, (x, 7300), (x, Y_HUT))
    h.khoi(B_, "van-chan", (x, 15700), goc=90)
    chu((x - 300 if i == 1 else x + 350, 10600), f"ỐNG HÚT {i} - DN{DN}", 2.2, "giua", 90)
h.net(O, (14000, 6750), (16000, 6750))
h.khoi(B_, "van-chan", (14400, 6750))
h.net(B_, (14400, 6750), (14400, 14900))
h.net(B_, (14250, 14900), (14550, 14900))
h.chu(T, (14400, 15250), "ty van DN150", 2)
h.net(T, (15600, 6750), (16000, 5850), (18500, 5850))
chu((18600, 5850), "ỐNG LIÊN THÔNG DN150, VAN THƯỜNG MỞ", 2)
h.net(O, (XB["BC1"], Y_HUT), (XB["BB"], Y_HUT))
h.khoi(B_, "van-chan", (15000, Y_HUT))
chu((9000, Y_HUT + 250), f"ỐNG GÓP HÚT DN{DN}", 2)
# ba bơm: hút từ dưới, đẩy lên trên
Qb = {"BC1": (Q, H_B, P_B, "BC1 - BƠM CHÍNH"), "BC2": (Q, H_B, P_B, "BC2 - BƠM DỰ PHÒNG"), "BB": (Q_BU, H_BU, P_BU, "BB - BƠM BÙ ÁP")}
for n, x in XB.items():
    h.net(O, (x, Y_HUT), (x, Y_BOM - 300))
    h.khoi(B_, "van-chan", (x, 17800), goc=90)
    h.net(O, (x, 18350), (x - 500, 18350))
    h.khoi(B_, "ap-ke", (x - 500, 18470))
    h.khoi(B_, "bom", (x, Y_BOM), goc=90)
    h.net(O, (x, Y_BOM + 300), (x, Y_DAY))
    h.khoi(B_, "van-1-chieu", (x, 21950), goc=90)
    h.net(O, (x, 22650), (x - 500, 22650))
    h.khoi(B_, "ap-ke", (x - 500, 22770))
    h.khoi(B_, "van-chan", (x, 23500), goc=90)
    h.net(E, (x + 300, Y_BOM), (x + 500, Y_BOM))
    h.tron(E, (x + 750, Y_BOM), 250)
    h.chu(T, (x + 750, Y_BOM), "M", 2.2)
    chu((x + 1150, Y_BOM + 200), Qb[n][3], 2.2)
    chu((x + 1150, Y_BOM - 250), f"{so(Qb[n][0], 2)} L/s; {so(Qb[n][1], 0)} m; {str(Qb[n][2]).replace('.', ',')} kW")
# ống góp đẩy
h.net(O, (5500, Y_DAY), (14800, Y_DAY))
h.cung(O, (15000, Y_DAY), 200, 0, 180)
h.net(O, (15200, Y_DAY), (38800, Y_DAY))
h.net(O, (38500, Y_DAY + 150), (38800, Y_DAY), (38500, Y_DAY - 150))
for x in (17800, 31400):
    h.khoi(B_, "van-chan", (x, Y_DAY))
h.khoi(B_, "ap-ke", (19300, Y_DAY + 120))
chu((8900, Y_DAY + 300), f"ỐNG GÓP ĐẨY DN{DN}", 2)
chu((32900, Y_DAY + 750), f"DN{DN} ra HN-SD", 2)
chu((32900, Y_DAY + 320), f"{so(Q, 2)} L/s; {so(H_CAN)} m", 2)
h.net(O, (29700, Y_DAY), (29700, 23000))
h.khoi(B_, "van-chan", (29700, 23800), goc=90)
h.tron(B_, (29700, 22550), 450)
h.chu(T, (29700, 22550), "100 L", 2)
h.chu(T, (29700, 21850), "bình tích áp", 2)
# ống thử, van an toàn, xả về bể
h.net(O, (5500, Y_DAY), (5500, 12700))
h.khoi(B_, "van-chan", (5500, 23600), goc=90)
h.net(O, (6900, Y_DAY), (6900, 22700), (5500, 22700))
h.khoi(B_, "van-an-toan", (6900, 23600), goc=-90)
h.khoi(B_, "luu-luong", (5500, 21300), goc=180)
h.khoi(B_, "van-chan", (5500, 19900), goc=90)
chu((5150, 17600), "ỐNG THỬ DN50, XẢ VỀ BỂ", 2.2, "giua", 90)
# bể mồi
h.hcn(B_, 13500, 25600, 16500, 26900)
h.chu(T, (15000, 26450), f"BỂ MỒI {V_MOI * 1000:.0f} L", 2.2)
h.chu(T, (15000, 25980), "van phao DN20", 2)
h.net(O, (15000, 25600), (15000, 20600))
h.net(O, (XB["BC1"], 20600), (XB["BC2"], 20600))
h.net(O, (19000, 20600), (19000, 21200), (21300, 21200))
h.cung(O, (21500, 21200), 200, 0, 180)
h.net(O, (21700, 21200), (XB["BB"], 21200))
for xv, xc, y, g in ((12600, 11500, 20600, 180), (19700, 20500, 20600, 0), (24200, 25200, 21200, 0)):
    h.khoi(B_, "van-chan", (xv, y), ty_le=.8)
    h.khoi(B_, "van-1-chieu", (xc, y), goc=g, ty_le=.8)
chu((15200, 22900), "ống mồi DN25")
# nước cấp vào hai ngăn
for x0, x1, y, can in ((700, 4700, 15400, "trai"), (38800, 28200, 15400, "phai")):
    h.net(O, (x0, y), (x1, y), (x1, 12750))
    h.khoi(B_, "van-chan", (3300 if x0 < x1 else 34900, y))
    h.tron(B_, (x1, 12600), 150)
    chu((x0 if x0 < x1 else 36300, y - 330), "nước khu vực DN25" if x0 > x1 else "DN25", 2, can)
# điện, tín hiệu
xt = 33700
h.khoi(E, "tu-dien", (xt, Y_BOM))
chu((xt + 480, Y_BOM + 180), "TỦ ĐIỀU")
chu((xt + 480, Y_BOM - 180), "KHIỂN BƠM")
h.hcn(E, xt - 450, 21000, xt + 450, 21500)
h.chu(T, (xt, 21250), "ATS", 2.2)
h.net(E, (xt, 21000), (xt, Y_BOM + 200))
for d, t in ((-1, "LƯỚI"), (1, "MÁY PHÁT")):
    h.net(E, (xt + d * 300, 21500), (xt + d * 300, 22100), (xt + d * 900, 22100), (xt + d * 900, 23000))
    h.chu(T, (xt + d * 900, 23300), t, 2.2)
h.net(E, (XB["BC1"] + 750, 18800), (31900, 18800), (31900, Y_BOM - 100), (xt - 400, Y_BOM - 100))
for x in XB.values():
    h.net(E, (x + 750, 18800), (x + 750, Y_BOM - 250))
for i, x in enumerate((23300, 24500, 25700), 1):
    h.net(O, (x, Y_DAY), (x, 25000))
    h.khoi(B_, "cam-bien-ap", (x, 25200))
    chu((x - 260, 25200), f"P{i}", 2, "phai")
    h.net(E, (x, 25400), (x, 26000))
h.net(E, (23300, 26000), (32300, 26000), (32300, Y_BOM + 100), (xt - 400, Y_BOM + 100))
chu((23000, 26400), "3 công tắc áp: P1 bơm bù, P2 bơm chính, P3 bơm dự phòng")
h.net(E, (27300, 8300), (27300, 16200), (33500, 16200), (33500, Y_BOM - 200))
h.tron(E, (27300, 12300), 110)
h.tron(E, (27300, 8300), 110)
h.chu(T, (29600, 16450), "báo mực nước cao, thấp", 2)
h.net(E, (38800, 17800), (33900, 17800), (33900, Y_BOM - 200))
chu((36300, 18100), "nút ấn 6 tủ họng,", can="phai")
chu((36300, 17480), "phòng trực", can="phai")
# họng chờ tiếp nước: AI-03 đặt ở tường Đông nhà
h.net(O, (37600, Y_DAY), (37600, 26700))
h.khoi(B_, "van-1-chieu", (37600, 25600), goc=-90)
h.khoi("F-HYDR", "hong-tiep", (37600, 26850))
h.chu(T, (36400, 28200), "HỌNG CHO XE CHỮA CHÁY TIẾP NƯỚC 2 x DN65", 2)
h.chu(T, (36400, 27800), "đặt ở tường Đông nhà (HN-T1)", 2)

# ================= MẶT BẰNG TRẠM, đúng tỷ lệ
P = lambda x, y: (x - NHA[0] + 33000, y - NHA[1] + 5000)
L = lambda x, y: (33000 + x, 5000 + y)
R = lambda lop, x0, y0, x1, y1: h.hcn(lop, *L(x0, y0), *L(x1, y1))
W, D = NHA[2] - NHA[0], NHA[3] - NHA[1]
R(Z, 0, 0, W, D)
R(Z, 200, 200, W - 200, D - 200)
for x in (2400, 2600):
    h.net(Z, L(x, 200), L(x, D - 200))
for x in (1600, 2600):
    R(Z, x, 200, x + 800, 1000)
for x, n in ((700, "BC1"), (1800, "BC2")):
    R(B_, x, 1100, x + 400, 2100)
    h.chu(T, L(x + 200, 1600), n, 2, goc=90)
R(B_, 3000, 1200, 3300, 1700)
h.chu(T, L(3150, 1900), "BB", 2)
R(B_, 600, 2500, 1900, 3000)
h.chu(T, L(1250, 2750), "BỂ MỒI", 2)
R(E, 4400, 300, 4750, 1100)
h.chu(T, L(4575, 700), "TỦ", 2, goc=90)
for x in (250, 3650):
    R(B_, x, 250, x + 600, 850)
h.net(O, L(3900, 1600), L(5600, 1600))
chu(L(5150, 1850), "DN80")
for x in (3600, 4500):
    h.net(Z, L(x, D - 200), L(x, D))
h.net(Z, L(4500, D), L(4500, D + 900))
h.cung(Z, L(4500, D), 900, 90, 180)
h.chu(T, L(2000, D + 1000), "MẶT BẰNG TRẠM BƠM", 2.5)
h.chu(T, L(2000, D + 550), "cửa mở thẳng ra ngoài", 2)
yT = dict(k.truc_y)["D"] + 110
h.net(Z, P(NHA[0] - 400, yT), P(NHA[2] + 800, yT))
h.chu(T, (35300, P(0, yT)[1] - 300), "mặt tường Bắc thư viện, trục D", 2)
h.kt_dung([P(0, yT)[1], *(L(0, y)[1] for y in (0, D))], 32400, 32900, "F-DIMS")
for d in ((200, 2400), (2600, W - 200)):
    h.kt_ngang([L(x, 0)[0] for x in d], 4450, 4900, "F-DIMS")
h.ten_hinh((20300, 4300), lop=T)
h.chu(T, (20300, 2900), "Sơ đồ nguyên lý không theo tỷ lệ; mặt bằng trạm đúng 1:100. Nét đứt trong mặt bằng: vách, hố hút bể ngầm.", 2)

# ---- ký hiệu
y0 = 5300
h.chu(T, (700, y0 + 550), "KÝ HIỆU", 2.8, "trai")
KH = [("bom", "Máy bơm ly tâm trục ngang: 3"), ("van-chan", "Van chặn"), ("van-1-chieu", "Van một chiều"), ("ro-hut", "Rọ hút có van đáy: 2"),
      ("ap-ke", "Áp kế, chân không kế"), ("luu-luong", "Đồng hồ lưu lượng: 1"), ("cam-bien-ap", "Công tắc áp lực: 3"), ("van-an-toan", "Van an toàn: 1"), ("tu-dien", "Tủ điều khiển bơm: 1")]
for i, (kh, t) in enumerate(KH):
    x, y = 1100 + (i // 5) * 5700, y0 - (i % 5) * 700
    h.khoi(E if kh == "tu-dien" else B_, kh, (x, y), ty_le=.8, chu_thich=True)
    chu((x + 500, y), t)
h.net(O, (6400, y0 - 2800), (7200, y0 - 2800))
chu((7300, y0 - 2800), "Ống nước")
h.net(E, (1000 - 200, y0 - 3500), (1500, y0 - 3500))
chu((1600, y0 - 3500), "Dây điện, tín hiệu")

# ================= BẢNG TÍNH
x, y = 40200, 29300


def bang(ten, cot, hang):
    global y
    h.chu(T, (x, y), ten, 2.5, "trai")
    h.bang("F-TABL", (x, y - 300), cot, hang, cao=6.5, cao_chu=2.2, lop_chu=T)
    y -= 300 + 650 * len(hang) + 650


C3 = [84, 120, 48]
bang("1. TỔ HỢP DÙNG NƯỚC", [84, 32, 32, 36, 68], [
    ["HỆ (NGUỒN SỐ)", "Q (L/s)", "H (m)", "t (min)", "V (m³)"],
    *[[f"Họng nước trong nhà ({c['ai']})", so(c["Q"], 2), so(c["H"]), str(c["t"]), f"{so(c['Q'], 2)} x {c['t']} x 0,06 = {so(V_CAN)}"] for c in CAN.values()],
    ["Sprinkler, ngoài nhà", "-", "-", "-", "khung: không phải trang bị"],
    ["Tổng chạy đồng thời", so(Q, 2), so(H_CAN), "60", so(V_CAN)]])
bang("2. DUNG TÍCH BỂ", C3, [
    ["NỘI DUNG", "PHÉP TÍNH", "KẾT QUẢ"],
    ["Lượng nước khi bể đầy, họng gần nhất mở", f"{so(q_day, 2)} L/s x 60 min x 0,06", f"{so(V_THAT)} m³"],
    ["Trừ phần nước bù khi cháy", "chưa có số liệu mạng khu vực", f"{BU} m³"],
    ["Bể hữu ích, hai ngăn", f"2 x {so(A_NGAN[0], 2)} x {so(A_NGAN[1], 2)} x {so(MNCN - MNTN, 2)}", f"{so(V)} m³"],
    ["Thời gian chạy hết bể", f"{so(V)} / ({so(q_day, 2)} x 0,06)", f"{t_be:.0f} min"],
    ["Ngắt một ngăn, còn lại", f"{so(V_NGAN, 2)} / {so(V_CAN)}", f"{V_NGAN / V_CAN * 100:.0f}% (cần 50%)"],
    ["Phục hồi trong 24 h (H.1.3.4)", f"{so(V)} / 24", f"≥ {so(V / T_HOI, 2)} m³/h"]])
bang("3. CỘT ÁP BƠM, MỰC NƯỚC THẤP NHẤT, MỘT ỐNG HÚT", C3, [
    ["NỘI DUNG", "PHÉP TÍNH", "KẾT QUẢ (m)"],
    ["Cần ở đầu đẩy, tính từ sàn -0,450", "HN-SD", so(H_CAN)],
    ["Nâng nước từ mực thấp nhất lên sàn", f"-0,45 + {so(-MNTN, 2)}", so(nang, 2)],
    ["Tổn thất hút", f"DN{DN}, {so(v, 2)} m/s, K = {so(K_HUT)}, ống 7 m", so(h_hut, 2)],
    ["Tổn thất đẩy thêm trong trạm", f"{so(h_day, 2)} - {so(h_cu, 2)} (đã có trong HN-SD)", so(h_them, 2)],
    ["Cộng", "", f"{so(H_TP)}, chọn {so(H_B, 0)}"],
    ["NPSH có", f"{so(H_KHI, 2)} - {so(H_HOI, 2)} - {so(cao_hut, 2)} - {so(h_hut, 2)}", f"{so(NPSH)} (bơm cần ≤ {so(NPSH_R)})"]])
bang("4. CHỌN BƠM", [66, 20, 26, 24, 62, 54], [
    ["THIẾT BỊ", "SỐ", "Q (L/s)", "H (m)", "P = ρgQH/(1000η) x k (kW)", "ĐỘNG CƠ (kW)"],
    ["BC1 bơm chính", "1", so(Q, 2), so(H_B, 0), f"η {so(ETA, 2)}; k {so(KD)}: {so(P_TT, 2)}", so(P_B)],
    ["BC2 dự phòng, như BC1", "1", so(Q, 2), so(H_B, 0), f"η {so(ETA, 2)}; k {so(KD)}: {so(P_TT, 2)}", f"{so(P_B)} (không cộng)"],
    ["BB bơm bù áp", "1", so(Q_BU, 2), so(H_BU, 0), f"η {so(ETA_BU, 2)}; k {so(KD_BU)}: {so(G * Q_BU * H_BU / 1000 / ETA_BU * KD_BU, 2)}", so(P_BU, 2)]])
bang("5. ÁP CÀI ĐẶT TẠI ỐNG GÓP ĐẨY (bar)", [42] * 6, [
    ["BB NGẮT", "BB CHẠY", "BC1 CHẠY", "BC2 CHẠY", "VAN AN TOÀN", "BC KHÓA VAN"],
    [so(AP[c]) for c in ("ngat_bu", "chay_bu", "chay_1", "chay_2", "an_toan")] + [f"≤ {so((khoa_day - (Z_TRUC - Z_SAN)) / BAR, 2)}"]])
for i, c in enumerate((
        "GHI CHÚ",
        f"1. Cột áp BC khi khóa van ≤ {so(H_KHOA)} m: họng thấp nhất {so(p_khoa, 3)} MPa, dưới 0,45 MPa, không cần giảm áp (H.2.6).",
        f"2. Phút cuối, mực nước thấp nhất: họng HN1.1 còn {so(q_cuoi, 2)} L/s, cần {so(HONG_XA[0], 2)} L/s.",
        "3. BC1, BC2 chạy tự động theo áp, bằng nút ấn tại tủ họng và bằng tay tại trạm; chỉ dừng bằng tay.",
        "4. BC2 tự chạy khi BC1 không lên áp. ATS chuyển máy phát khi mất lưới; hai bơm đủ nước trong 3 min.",
        "5. Hút âm: rọ hút có van đáy, bể mồi luôn mở, báo lỗi khi bể mồi cạn. Thử bơm định kỳ qua ống thử.",
        "6. Giả định: η, k, K cục bộ, NPSH bơm, nước 35 °C. Bơm mua về phải kiểm lại theo đường đặc tính.",
        "7. Ngưỡng cửa cao 150, rãnh thu nước sàn: sàn trạm ngang cốt nền ngoài nhà.",
        "8. Mỗi ngăn có nắp thăm 600 x 600, ống thông hơi, ống tràn và thang; đáy dốc về hố hút.")):
    chu((x, y - i * 450), c, 2.5 if i == 0 else 2)

# ================= KHAI
QC = "QCVN 10:2025/BCA "
yc = lambda muc, cc, trich, can, tk, dat: {"muc": muc, "can_cu": cc if cc.startswith("QCVN") else QC + cc, "trich": trich, "yeu_cau": can, "thiet_ke": tk, "dat": dat}
n_ngan = 2
b.khai("bom-be", [
    yc("Lưu lượng, cột áp bơm", "H.2.7", "Áp suất tự do của họng nước chữa cháy phải bảo đảm cho chiều cao của tia nước đặc cần thiết", f"{so(Q, 2)} L/s; {so(H_CAN)} m tại đầu đẩy",
       f"{so(Q, 2)} L/s; cột áp toàn phần {so(H_B, 0)} m, còn {so(H_DAY)} m ở mực nước thấp nhất", H_DAY >= H_CAN),
    yc("Đủ nước đến phút cuối", "H.2.7", "chữa cháy vào mọi thời điểm trong ngày đối với khu vực cao nhất và xa nhất", f"HN1.1 ≥ {so(HONG_XA[0], 2)} L/s", f"{so(q_cuoi, 2)} L/s ở mực nước -2,200", q_cuoi >= HONG_XA[0]),
    yc("Bơm dự phòng", "H.3.1", "Khi tính toán cần từ một đến ba máy bơm chữa cháy chính thì phải có ít nhất một máy bơm dự phòng", "≥ 1, thông số không nhỏ hơn bơm chính", "1 chính + 1 dự phòng giống nhau", Qb["BC2"][:3] >= Qb["BC1"][:3]),
    yc("Ống hút", "H.3.1", "Trạm bơm có từ 02 máy bơm chữa cháy trở lên phải có ít nhất 2 đường ống hút", "≥ 2, mỗi ống đủ lưu lượng", f"{len(XS)} ống DN{DN}, một ống {so(Q, 2)} L/s: {so(v, 2)} m/s, NPSH có {so(NPSH)} m", len(XS) >= 2 and NPSH > NPSH_R + 1),
    yc("Van để sửa chữa", "H.3.1", "Trên mỗi đường ống hút và đường ống đẩy phải bố trí các van", "thay được từng bơm, van; thử được bơm", "van hai phía mỗi bơm, van giữa hai ống góp, ống thử có đồng hồ", True),
    yc("Hai nguồn điện", "H.3.2", "phải được kết nối với hai nguồn điện độc lập từ nguồn điện lưới hoặc nguồn điện từ máy phát điện dự phòng", "2 nguồn độc lập", "lưới + máy phát qua ATS; chờ hệ điện xác nhận máy phát", None),
    yc("Điều khiển", "2.4.2", "phải được điều khiển bằng tay hoặc điều khiển tự động hoặc điều khiển từ xa", "một trong ba cách", "cả ba: tự động theo áp, nút ấn tại tủ, tay tại trạm", True),
    yc("Nút ấn tại họng", "QCVN 06:2022/BXD 5.3.3", "phải có bộ phận điều khiển máy bơm từ xa bố trí ngay ở họng nước chữa cháy", "có ở họng", "6 tủ, tín hiệu về tủ bơm", True),
    yc("Áp khi khóa van, họng thấp nhất", "H.2.6", "lớn hơn 0,45 MPa thì phải có giải pháp giảm áp lực dư", "≤ 0,45 MPa (tĩnh ≤ 0,6 MPa)", f"{so(p_khoa, 3)} MPa; bơm bù {so(p_bu, 3)}; van an toàn {so(p_at, 3)} MPa", max(p_khoa, p_bu) <= .45 and p_at <= .6),
    yc("Thể tích nước", "H.2.9", "thời gian làm việc của họng nước là 1 h", f"1 h: {so(V_CAN)} m³ (bể đầy: {so(V_THAT)})", f"{so(V)} m³ hữu ích, không trừ phần bù: {t_be:.0f} min", V >= max(V_CAN, V_THAT)),
    yc("Chia ngăn", "H.1.5.6", "không nhỏ hơn 50% của lượng nước yêu cầu cho chữa cháy", "≥ 50% khi ngắt một ngăn (điều này viết cho nước ngoài nhà, áp cho chắc)", f"{n_ngan} ngăn, còn {V_NGAN / V_CAN * 100:.0f}%", V_NGAN >= .5 * V_CAN),
    yc("Phục hồi nước", "H.1.3.4", "Thời gian lớn nhất để phục hồi nước dự trữ chữa cháy không lớn hơn", "24 h (mức chặt nhất; điều này không nêu thư viện)", f"cần ≥ {so(V / T_HOI, 2)} m³/h; DN25 ở 1 m/s cho {so(q_cap, 2)} m³/h, chưa có số liệu mạng khu vực", None),
], thong_so={"Q_Ls": Q, "H_m": round(H_DAY, 1), "H_toan_phan_m": H_B, "H_khoa_van_max_m": H_KHOA, "V_m3": round(V, 1), "bu_m3": BU, "so_ngan": n_ngan, "bom": "1 chính + 1 dự phòng điện, 1 bù áp",
             "P_bom_kW": P_B, "P_bu_kW": P_BU, "NPSH_co_m": round(NPSH, 1), "ghi": "H_m tại đầu đẩy, tính từ sàn -0,450, ở mực nước thấp nhất"},
  giao={"dien": {"P_kW": P_B + P_BU, "ghi": "BC1 + BB; BC2 không chạy cùng BC1 nhưng phải có lộ cấp riêng. Hai nguồn qua ATS, chạy ≥ 60 min, đủ nước trong 3 min; đèn sự cố trong trạm"},
        "lien_dong": [["mất điện lưới", "máy phát"]]},
  can_quyet=[
    f"Bơm dự phòng. Đang lấy điện + máy phát: hỏng một bơm cùng lúc mất lưới vẫn đủ nước. Phương án khác: BC2 động cơ diesel, H.3.2 cho dùng một nguồn điện, bỏ được máy phát cho bơm, nhưng mất lưới mà diesel hỏng thì không còn bơm; trạm phải thêm ống khói, thông gió, thùng dầu.",
    "Bể ngầm, sàn trạm -0,450 nên bơm hút âm 2,15 m, phụ thuộc van đáy và bể mồi. Phương án khác: bơm tua bin trục đứng (H.3.1 không quy định số ống hút), hoặc hạ sàn trạm xuống khoảng -2,6 để nước tự chảy vào bơm: chắc hơn, tốn hơn, phải chống ngập.",
    f"Nước ngoài nhà. Khung ghi không bắt buộc. Nếu không có trụ hoặc bến đủ 15 L/s trong 400 m (2.3.2) thì cộng 54 m³: bể cần {so(V_CAN + 54)} m³ và phải tính lại bơm; bể {so(V)} m³ hiện nay không đủ.",
    f"Nhà bơm cách tường Bắc thư viện {so((NHA[1] - yT) / 1000, 2)} m, dưới 6 m của QCVN 06 Bảng E.1. Cần người lo ngăn cháy chọn: áp chú thích 6 (cộng diện tích trong một khoang cháy), tường ngăn cháy loại 1 theo chú thích 4, hoặc dời nhà bơm ra xa và tính lại ống.",
    f"Nước cấp bể. Chủ đầu tư cần cho lưu lượng mạng khu vực, tối thiểu {so(V / T_HOI, 2)} m³/h; không đạt thì tăng bể theo công thức ΔW ở H.1.3.4.",
    f"Bơm mua phải có cột áp khóa van ≤ {so(H_KHOA)} m. Cao hơn thì phải giảm áp tại tủ họng tầng dưới (H.2.6).",
  ])
