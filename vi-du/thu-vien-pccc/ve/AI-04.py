"""AI-04: trạm bơm, bể nước chữa cháy (TB-SD). Nhu cầu chép từ phan/AI-03.json (hệ hong-nuoc → giao → bom-be)."""
import math

so = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
ETA, KD = .50, 1.3          # hiệu suất bơm, dự trữ động cơ: giả định
G, MPA, BAR = 9.81, 101.97, 10.197  # m/s2; m cột nước / MPa, / bar

# ---- 1. Nhu cầu: AI-03, hong-nuoc. Sprinkler, khí-bọt, ngoài nhà: khung ghi không phải trang bị
CAN = {"hong-nuoc": {"ai": "AI-03", "Q": 3.25, "H": 37.5, "t": 60, "khoa_max": 47.5}}
H_TRAM_CO = .041             # AI-03 đã tính: dọc 5 m ống DN80 trong trạm, chưa có phụ kiện
HONG_XA = (3.22, 1.2, 3.2)   # HN1.1 khi đầu đẩy giữ 37,5 m: Q L/s, cao độ họng, Q cần (HN-SD)
HONG_GAN = (3.24, 1.2, 3.2)  # HN1.2
Q, H_CAN = sum(c["Q"] for c in CAN.values()), max(c["H"] for c in CAN.values())
V_CAN = sum(c["Q"] * c["t"] * .06 for c in CAN.values())

# ---- 2. Bể ngầm dưới nhà bơm; khuôn nhà bơm, nguồn nước theo khung
ct = k.d["pccc"]["cong_trinh"]
NHA = (*ct["nha_bom"]["bien"][0], *ct["nha_bom"]["bien"][2])
Z_SAN = ct["nha_bom"]["cot_san"] / 1000
CAP = 2.0                    # m3/h, khung: nguon_nuoc
TUONG, VACH = .2, .2
A_NGAN = ((NHA[2] - NHA[0]) / 1000 - 2 * TUONG - VACH) / 2, (NHA[3] - NHA[1]) / 1000 - 2 * TUONG
MNCN, MNTN, DAY, RON = -1.0, -2.2, -2.25, -2.75
Z_HUT, Z_TRUC = -2.55, -.05   # miệng rọ hút; trục bơm, mặt đặt áp kế
V_NGAN = A_NGAN[0] * A_NGAN[1] * (MNCN - MNTN)
V = 2 * V_NGAN
BU = 0                       # cho phép trừ phần bù (H.1.5.4) nhưng để dự trữ
T_HOI = 24
# ---- 3. Cột áp toàn phần tại mực nước thấp nhất, chỉ còn một ống hút
DN = 80
v = p.van_toc(Q, DN)
L_DAY = 10                                       # ống đẩy trong trạm đo trên mặt bằng 1:50, kể cả đoạn xuống -0,900
K_HUT = 8 + 2 * .9 + 2 * 1.8 + 4 * .2 + .5      # rọ hút có van đáy, 2 cút, 2 tê, 4 van chặn, côn lệch
K_DAY = 2.5 + 2 * 1.8 + 3 * .2 + 4 * .9         # van một chiều, 2 tê, 3 van chặn, 4 cút
h_hut = K_HUT * v ** 2 / (2 * G) + p.ton_that(Q, DN, 7)
h_day = K_DAY * v ** 2 / (2 * G) + p.ton_that(Q, DN, L_DAY)
h_them = h_day - H_TRAM_CO
nang = Z_SAN - MNTN
H_TP = H_CAN + nang + h_hut + h_them
H_B = float(math.ceil(H_TP))
H_KHOA = round(1.15 * H_B, 1)                   # cột áp TOÀN PHẦN khi khóa van, giới hạn cho nhà cung cấp
H_DAY = H_B - nang - h_hut - h_them             # còn lại ở đầu đẩy, tính từ sàn
khoa_day = H_KHOA - (Z_SAN - MNCN)              # khóa van, bể đầy, tính từ sàn
p_khoa = (khoa_day - (HONG_XA[1] - Z_SAN)) / MPA
a = (H_KHOA - H_B) / Q ** 2                     # đường đặc tính tối thiểu H = Hk - a.q2
H_150 = H_KHOA - a * (1.5 * Q) ** 2


Z_GOP = 1.65                 # tim ống góp đẩy: nơi đặt áp kế, công tắc áp, van an toàn
Z_MOI, CAO_MOI, Z_CO = 1.4, .8, 2.4   # đáy, chiều cao bể mồi 1,3 x 0,5 x 0,8; đỉnh ống xả nhỏ, cao hơn nước bể mồi
LO = 3                       # mm, lỗ tiết lưu trên ống xả nhỏ trước van một chiều
q_xa = .62 * math.pi * (LO / 1000) ** 2 / 4 * math.sqrt(2 * G * (H_KHOA - (Z_CO - MNTN))) * 1000
nong = 1000 * G * .001 * H_B / (1000 * ETA) * Q / (4.186 * q_xa)  # cận trên: cả công suất trục lúc đủ tải thành nhiệt


def lam_viec(hong, mn):
    """Lưu lượng thật khi một họng mở, mực nước mn; bơm gánh thêm q_xa chạy về bể."""
    q0, z, _ = hong
    R, q = (H_CAN - (z - Z_SAN)) / q0 ** 2, q0
    for _ in range(60):
        con = H_KHOA - (a + (h_hut + h_them) / Q ** 2) * (q + q_xa) ** 2 - (Z_SAN - mn) - (z - Z_SAN)
        q = (q + math.sqrt(con / R)) / 2
    return q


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
DC = (.37, .55, .75, 1.1, 1.5, 2.2, 3, 4, 5.5, 7.5, 11)
chon = lambda P: min(x for x in DC if x >= P)
P_TT = 1000 * G * Q / 1000 * H_B / (1000 * ETA) * KD
P_B = chon(P_TT)
Q_BU, H_BU, ETA_BU, KD_BU = .3, 47.0, .35, 1.5
P_BU = chon(1000 * G * Q_BU / 1000 * H_BU / (1000 * ETA_BU) * KD_BU)
P_DIEN = 2 * P_B + P_BU      # BC2 tự chạy trong khi BC1 chưa dừng
AP = {"ngat_bu": 4.0, "chay_bu": 3.3, "chay_1": 2.9, "chay_2": 2.3, "an_toan": 4.3, "mo_het": 4.4}  # bar, đo tại Z_GOP
LECH = .05                   # bar, sai lệch cài đặt cho phép
tai_hong = lambda bar: (bar * BAR - (HONG_XA[1] - Z_GOP)) / MPA   # MPa tại họng tầng 1
p_bu, p_at, p_mh = (tai_hong(AP[c]) for c in ("ngat_bu", "an_toan", "mo_het"))
p_xau = tai_hong(AP["mo_het"] + LECH)
khoa_bar = (khoa_day - (Z_GOP - Z_SAN)) / BAR
V_MOI, v_ong = .5, 2 * 7 * math.pi * .08 ** 2 / 4
for t, x in (("Q,H cần", (Q, H_CAN)), ("V cần, có", (V_CAN, V, V_THAT, t_be)), ("v, h hút, đẩy, thêm", (v, h_hut, h_day, h_them)), ("H tp, chọn, khóa, đầu đẩy", (H_TP, H_B, H_KHOA, H_DAY)),
             ("khóa van tính từ sàn, MPa", (khoa_day, p_khoa)), ("q phút cuối, bể đầy", (q_cuoi, q_day)), ("NPSH", (NPSH,)), ("P", (P_TT, P_B, P_BU)),
             ("bù, van an toàn, lệch, khóa van bar", (p_bu, p_at, p_mh, p_xau, khoa_bar)), ("xả nhỏ L/s, nóng thêm", (q_xa, nong)), ("liên thông, ngập", (h_lt, ngap, ngap_can)), ("nạp", (V / CAP, H_150, v_ong))):
    print(t, [round(float(i), 3) for i in x])
assert H_BU > (AP["ngat_bu"] + LECH) * BAR + Z_GOP - MNTN + .3, "bơm bù không lên tới mức ngắt"
assert AP["ngat_bu"] + LECH < AP["an_toan"] - LECH and khoa_bar < AP["an_toan"] and p_xau <= .45 and Z_CO > Z_MOI + CAO_MOI

# ================= SƠ ĐỒ
h = b.hinh("TB-SD")
T, O, B_, E, Z = "F-TEXT", "F-PIPE", "F-PUMP", "F-ELEC", "F-ZONE"
b.tao_khoi("ro-hut", [("n", [(-200, -200), (200, -200), (120, 200), (-120, 200)], True), ("n", [(-170, -60), (170, -60)], False), ("n", [(-150, 70), (150, 70)], False)])
b.tao_khoi("luu-luong", [("c", (0, 0), 260), ("n", [(-130, -150), (0, 160), (130, -150)], False)])
b.tao_khoi("cam-bien-ap", [("c", (0, 0), 200), ("n", [(-60, -110), (-60, 110), (60, 110), (60, 0), (-60, 0)], False)])
b.tao_khoi("van-an-toan", [("n", [(-200, -120), (200, 120), (200, -120), (-200, 120)], True), ("n", [(0, 0), (0, 260)], False), ("n", [(-80, 130), (80, 190)], False), ("n", [(-80, 200), (80, 260)], False)])
chu = lambda q, t, c=2.0, can="trai", goc=0: h.chu(T, q, t, c, can, goc)
Y_SAN, Y_TRAN, Y_HUT, Y_BOM, Y_DAY, Y_RA = 14500, 13800, 17000, 19600, 24500, 26000
Y_CAO, Y_THAP, Y_DAYBE, Y_RON = 12600, 9600, 9300, 7600
XB, XS, XV = {"BC1": 9000, "BC2": 17500, "BB": 23500}, (11000, 15500, 18800), 13250


def van(x, y, doc=False, tl=1):
    h.khoi(B_, "van-chan", (x, y), goc=90 if doc else 0, ty_le=tl)


def ap_ke(x, y):
    h.net(O, (x, y), (x - 500, y))
    h.khoi(B_, "ap-ke", (x - 500, y + 120))


# nhà, bể hai ngăn, hố hút sát vách
h.hcn(Z, 2500, Y_SAN, 36500, 28800)
chu((2900, 28300), "NHÀ BƠM, sàn -0,450", 2.8)
h.hcn(B_, 3700, Y_TRAN, 25000, Y_SAN)
h.to(B_, [(3700, Y_TRAN), (25000, Y_TRAN), (25000, Y_SAN), (3700, Y_SAN)])
for xn, xh, xg, nhan in ((4000, 10000, XV - 150, 8350), (24700, 19700, XV + 150, 22700)):
    h.net(B_, [(xn, Y_TRAN), (xn, Y_DAYBE), (xh, Y_DAYBE), (xh, Y_RON), (xg, Y_RON), (xg, Y_TRAN)], kin=True)
    for y in (Y_CAO, Y_THAP):
        h.net(Z, (min(xn, xg), y), (max(xn, xg), y))
    h.chu(T, (nhan, 11300), "NGĂN 1" if xn < XV else "NGĂN 2", 2.8)
    h.chu(T, (nhan, 10750), f"{so(A_NGAN[0], 2)} x {so(A_NGAN[1], 2)} x {so(MNCN - MNTN, 2)} m", 2)
    h.chu(T, (nhan, 10330), f"= {so(V_NGAN, 2)} m³ hữu ích", 2)
for y, z, t in ((Y_SAN, Z_SAN, ""), (Y_CAO, MNCN, "nước cao nhất"), (Y_THAP, MNTN, "nước thấp nhất"), (Y_RON, RON, "đáy hố hút")):
    h.cao_do((25700, y), z * 1000, "F-DIMS", 1)
    if t:
        chu((25300, y - 320), t)
# ba ống hút riêng, liên thông hút hai van
for i, (x, d) in enumerate(zip(XS, (DN, DN, 40)), 1):
    h.khoi(B_, "ro-hut", (x, 8350))
    h.net(O, *(((x, 8550), (x, Y_HUT)) if i < 3 else ((x, 8550), (x, 16500), (XB["BB"], 16500), (XB["BB"], Y_HUT))))
    van(x, 15750, True)
    chu((x - 300, 11150), f"HÚT {i} - DN{d}", 2.2, "giua", 90)
h.net(O, (XB["BC1"], Y_HUT), (XB["BC2"], Y_HUT))
for x in (12450, 14050):
    van(x, Y_HUT)
h.chu(T, (XV, Y_HUT - 380), "V1, V2 THƯỜNG ĐÓNG", 2)
h.net(O, (XV, Y_HUT), (XV, Y_HUT + 500))
van(XV, Y_HUT + 260, True, .6)
h.chu(T, (XV, Y_HUT + 750), "mồi, xả khí DN15", 2)
h.net(O, (12300, 7950), (14300, 7950))
van(12700, 7950)
h.net(B_, (12700, 7950), (12700, 14900))
h.net(B_, (12550, 14900), (12850, 14900))
h.chu(T, (XV, 15250), "ty van liên thông", 2)
h.net(T, (13900, 7950), (14300, 7250), (14800, 7250))
chu((14900, 7250), "ỐNG LIÊN THÔNG DN150, VAN THƯỜNG MỞ")
# ba bơm
Qb = {"BC1": (Q, H_B, P_B, "BC1 - CHÍNH"), "BC2": (Q, H_B, P_B, "BC2 - DỰ PHÒNG"), "BB": (Q_BU, H_BU, P_BU, "BB - BÙ ÁP")}
for n, x in XB.items():
    h.net(O, (x, Y_HUT), (x, Y_BOM - 300))
    van(x, 17500, True)
    ap_ke(x, 17950)
    h.khoi(B_, "bom", (x, Y_BOM), goc=90)
    h.net(O, (x, Y_BOM + 300), (x, Y_DAY))
    h.khoi(B_, "van-1-chieu", (x, 21950), goc=90)
    ap_ke(x, 22650)
    van(x, 23500, True)
    h.net(E, (x + 300, Y_BOM), (x + 500, Y_BOM))
    h.tron(E, (x + 750, Y_BOM), 250)
    h.chu(T, (x + 750, Y_BOM), "M", 2.2)
    chu((x + 1150, Y_BOM + 200), Qb[n][3], 2.2)
    chu((x + 1150, Y_BOM - 250), f"{so(Qb[n][0], 2)} L/s; {so(Qb[n][1], 0)} m; {str(Qb[n][2]).replace('.', ',')} kW")
# xả nhỏ về bể trước van một chiều, đỉnh ống cao hơn nước bể mồi
for x, xx, ys in ((XB["BC1"], 8100, ()), (XB["BC2"], 16750, (21200, 20600, Y_HUT))):
    h.net(O, (x, 21600), (xx + 250, 21600), (xx + 250, 22050), (xx, 22050), (xx, ys[0] + 150 if ys else 12900))
    for d in (-60, 60):
        h.net(B_, (x - 320 + d, 21480), (x - 320 + d, 21720))
    for i, yy in enumerate(ys):
        h.cung(O, (xx, yy), 150, 90, 270)
        h.net(O, (xx, yy - 150), (xx, ys[i + 1] + 150 if i + 1 < len(ys) else 12900))
h.chu(T, (6850, 20900), "XẢ NHỎ DN15", 2)
h.chu(T, (6850, 20500), f"lỗ {LO}, đỉnh +{so(Z_CO, 3)}", 2)
# ống góp đẩy: tê ra mạng nằm giữa V3, V4, mỗi bơm một bên
XC = 12300  # ống cấp bể mồi vượt qua ống góp
h.net(O, (5500, Y_DAY), (XC - 200, Y_DAY))
h.cung(O, (XC, Y_DAY), 200, 0, 180)
h.net(O, (XC + 200, Y_DAY), (29500, Y_DAY))
for x, t in ((11200, "V3"), (15300, "V4")):
    van(x, Y_DAY)
    h.chu(T, (x, Y_DAY + 350), t, 2)
chu((18300, Y_DAY + 300), f"ỐNG GÓP ĐẨY DN{DN}, V3, V4 THƯỜNG MỞ")
h.net(O, (XV + 400, Y_DAY), (XV + 400, Y_RA), (38900, Y_RA))
h.net(O, (38600, Y_RA + 150), (38900, Y_RA), (38600, Y_RA - 150))
van(31000, Y_RA)
h.khoi(B_, "ap-ke", (15500, Y_RA + 120))
for q in ((26300, Y_DAY), (22600, Y_RA)):
    h.cao_do(q, Z_GOP * 1000, "F-DIMS", 1)
chu((32700, Y_RA + 800), f"DN{DN} ra HN-SD", 2)
chu((32700, Y_RA + 370), f"{so(Q, 2)} L/s; {so(H_CAN)} m", 2)
# nhánh tới trụ cho xe chữa cháy lấy nước
h.net(O, (37900, Y_RA), (37900, 23700))
van(37900, 24900, True)
h.khoi("F-HYDR", "tru-nuoc", (37900, 23400))
for i, c in enumerate(("TRỤ CHO XE", "LẤY NƯỚC", "2 x DN65,", "phía Nam nhà;", "van thường", "đóng (HN-T1)")):
    h.chu(T, (38050, 22700 - 400 * i), c, 2)
# bình tích áp
h.net(O, (7200, Y_DAY), (7200, 23000))
van(7200, 23800, True)
h.tron(B_, (7200, 22550), 450)
h.chu(T, (7200, 22550), "100 L", 2)
h.chu(T, (7200, 21850), "bình tích áp", 2)
# ống thử; van an toàn có đường xả riêng, không van
h.net(O, (5500, Y_DAY), (5500, 12900))
van(5500, 23600, True)
h.khoi(B_, "luu-luong", (5500, 21300), goc=180)
van(5500, 19900, True)
chu((5150, 17600), "ỐNG THỬ DN50, XẢ VỀ BỂ", 2.2, "giua", 90)
h.net(O, (29500, Y_DAY), (29500, 15900), (22800, 15900), (22800, 12900))
h.khoi(B_, "van-an-toan", (29500, 23500), goc=-90)
h.net(B_, (29250, 21700), (29500, 21300), (29750, 21700))
chu((29950, 21600), "phễu hở")
chu((29950, 21200), "nhìn nước")
chu((29350, 16150), "XẢ VAN AN TOÀN DN40, KHÔNG VAN", 2, "phai")
# bể mồi
h.hcn(B_, 11800, 22000, 14900, 23500)
h.chu(T, (13350, 23020), f"BỂ MỒI {V_MOI * 1000:.0f} L", 2.2)
h.chu(T, (13350, 22500), f"đáy +{so(Z_MOI, 3)}", 2)
h.net(O, (3600, 15400), (3600, 25300), (XC, 25300), (XC, 23480))
h.tron(B_, (XC, 23350), 130)
van(8300, 25300)
chu((3800, 25650), "cấp bể mồi DN20, van phao")
h.net(O, (13350, 22000), (13350, 20600))
h.net(O, (XB["BC1"], 20600), (XB["BC2"], 20600))
h.net(O, (14100, 20600), (14100, 21200), (XB["BC2"] - 200, 21200))
h.cung(O, (XB["BC2"], 21200), 200, 0, 180)
h.net(O, (XB["BC2"] + 200, 21200), (XB["BB"], 21200))
for xv, xc, y, g in ((12100, 10900, 20600, 180), (14900, 15900, 20600, 0), (19000, 20200, 21200, 0)):
    van(xv, y, tl=.8)
    h.khoi(B_, "van-1-chieu", (xc, y), goc=g, ty_le=.8)
chu((18300, 21600), "ỐNG MỒI DN25, VAN KHÓA MỞ")
# nước cấp vào hai ngăn
for x0, x1, y, xv in ((700, 4600, 15400, 1700), (38900, 24000, 15200, 34900)):
    h.net(O, (x0, y), (x1, y), (x1, 13050))
    van(xv, y)
    h.tron(B_, (x1, 12900), 150)
chu((700, 15070), "DN25", 2)
chu((36300, 14870), f"nước khu vực {so(CAP, 0)} m³/h, 2 x DN25", 2, "phai")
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
h.net(E, (XB["BC1"] + 750, 18950), (31900, 18950), (31900, Y_BOM - 100), (xt - 400, Y_BOM - 100))
for x in XB.values():
    h.net(E, (x + 750, 18950), (x + 750, Y_BOM - 250))
for i, x in enumerate((18300, 19500, 20700), 1):
    h.net(O, (x, Y_RA), (x, 26500))
    h.khoi(B_, "cam-bien-ap", (x, 26700))
    chu((x - 260, 26700), f"P{i}", 2, "phai")
    h.net(E, (x, 26900), (x, 27500))
h.net(E, (18300, 27500), (32300, 27500), (32300, Y_BOM + 100), (xt - 400, Y_BOM + 100))
chu((18300, 27850), "3 công tắc áp: P1 bơm bù, P2 bơm chính, P3 bơm dự phòng")
h.net(E, (6200, Y_THAP), (6200, 18550), (33500, 18550), (33500, Y_BOM - 200))
h.net(E, (20600, Y_THAP), (20600, 18550))
for x in (6200, 20600):
    for y in (Y_CAO, Y_THAP):
        h.tron(E, (x, y), 110)
h.tron(E, (14600, 22250), 110)
h.net(E, (14600, 22250), (16300, 22250), (16300, 18550))
chu((24600, 18200), "báo mực nước: 2 ngăn, bể mồi")
for i, (tren, duoi) in enumerate((("6 nút ấn", "tủ họng"), ("quầy trực: lệnh", "chạy BC1, BC2"), ("báo trạng thái,", "lỗi, mực nước"))):
    yy, xx = 18850 - 1100 * i, xt + 350 - 170 * i
    h.net(E, (38900, yy), (xx, yy), (xx, Y_BOM - 200))
    chu((38900, yy + 230), tren, can="phai")
    chu((38900, yy - 230), duoi, can="phai")

# ================= MẶT BẰNG TRẠM 1:50 (khung hình 1:100 nên nhân 2; số đo ghi là số thật)
L = lambda x, y: (28600 + 2 * x, 1500 + 2 * y)
R = lambda lop, x0, y0, x1, y1: h.hcn(lop, *L(x0, y0), *L(x1, y1))
N = lambda lop, *ds: h.net(lop, *[L(*d) for d in ds])
Cm = lambda x, y, t, c=2, goc=0, can="giua": h.chu(T, L(x, y), t, c, can, goc)
W, D = NHA[2] - NHA[0], NHA[3] - NHA[1]
R(Z, 0, 0, W, D)
R(Z, 200, 200, W - 200, D - 200)
for x in (2400, 2600):
    N(Z, (x, 200), (x, D - 200))
for x in (1600, 2600):
    R(Z, x, 200, x + 800, 1000)
MAY = {"BC1": (1300, 1500, 1700, 2450), "BC2": (2750, 1500, 3150, 2450), "BB": (3750, 1500, 4050, 1950)}
tim = {n: (m[0] + m[2]) / 2 for n, m in MAY.items()}
for n, m in MAY.items():
    R(B_, *m)
    Cm(m[2] + 180, 1750, n)
for x, n in ((250, 1), (3550, 2)):
    R(B_, x, 300, x + 600, 900)
    Cm(x + 300, 600, "nắp")
# hút: ba rọ, ống góp có V1, V2
N(O, (2050, 600), (2050, 1000))
N(O, (2800, 600), (2800, 1000))
N(O, (tim["BC1"], 1500), (tim["BC1"], 1000), (tim["BC2"], 1000), (tim["BC2"], 1500))
N(O, (3250, 600), (3250, 1130), (tim["BB"], 1130), (tim["BB"], 1500))
for x in (2050, 2800, 3250):
    h.tron(B_, L(x, 600), 130)
    h.khoi(B_, "van-chan", L(x, 800), goc=90, ty_le=.5)
for n in MAY:
    h.khoi(B_, "van-chan", L(tim[n], 1250 if n != "BB" else 1280), goc=90, ty_le=.5)
for x in (2270, 2560):
    h.khoi(B_, "van-chan", L(x, 1000), ty_le=.5)
# đẩy: ống góp treo sát tường Bắc, tê ra mạng giữa V3, V4
YG, YX = 2850, 1400
N(O, (500, 2250), (500, YG), (tim["BB"], YG))
for n in MAY:
    N(O, (tim[n], 1620), (tim[n], YG))
    h.khoi(B_, "van-1-chieu", L(tim[n], 2560), goc=90, ty_le=.5)
    h.khoi(B_, "van-chan", L(tim[n], 2720), goc=90, ty_le=.5)
for x in (1950, 2650):
    h.khoi(B_, "van-chan", L(x, YG), ty_le=.6)
N(O, (2300, YG), (2300, YX), (5250, YX))
h.tron(O, L(5250, YX), 110)
N(O, (5250, YX), (5250, 1300), (5450, 1300))
h.khoi(B_, "van-chan", L(2300, 1900), goc=90, ty_le=.6)
h.khoi(B_, "cam-bien-ap", L(2300, 2350), ty_le=.6)
N(O, (1000, YG), (1000, 800))
h.khoi(B_, "luu-luong", L(1000, 1900), goc=180, ty_le=.6)
h.tron(O, L(1000, 800), 90)
N(O, (3450, YG), (3450, 3010), (3080, 3010))
h.khoi(B_, "van-an-toan", L(3290, 3010), ty_le=.5)
h.tron(O, L(3080, 3010), 90)
h.net(T, L(3080, 3010), L(2950, 3430), L(2850, 3430))
Cm(2800, 3430, "xả van an toàn về ngăn 2", can="phai")
h.tron(B_, L(500, 2020), 450)
Cm(500, 2020, "100 L")
R(Z, 250, 1350, 750, 2650)
Cm(500, 1560, "B. MỒI")
R(E, 4400, 300, 4750, 1000)
Cm(4575, 650, "TỦ", goc=90)
for x in (3700, 4600):
    N(Z, (x, D - 200), (x, D))
N(Z, (4600, D), (4600, D + 900))
h.cung(Z, L(4600, D), 1800, 90, 180)


def kt(a, b_, lech, so_do, doc=False):
    """Kích thước thật của mặt bằng vẽ 1:50."""
    (x0, y0), (x1, y1) = L(*a), L(*b_)
    dx, dy = (-lech, 0) if doc else (0, -lech)
    h.net("F-DIMS", (x0 + dx, y0 + dy), (x1 + dx, y1 + dy))
    for x, y in ((x0, y0), (x1, y1)):
        h.net("F-DIMS", (x + dx * .4, y + dy * .4), (x + dx * 1.3, y + dy * 1.3))
        h.net("F-DIMS", (x + dx - 100, y + dy - 100), (x + dx + 100, y + dy + 100))
    h.chu("F-DIMS", ((x0 + x1) / 2 + dx + (-200 if doc else 0), (y0 + y1) / 2 + dy + (0 if doc else 200)), so_do, 2, goc=90 if doc else 0)


for a, c in ((200, 2400), (2600, W - 200)):
    kt((a, 0), (c, 0), 600, f"{c - a:.0f}")
kt((0, 0), (0, D), 600, f"{D:.0f}", True)
CACH = NHA[1] - dict(k.truc_y)["D"] - 110
h.chu(T, (32600, 12500), "MẶT BẰNG TRẠM BƠM, TL 1:50", 2.5)
for i, c in enumerate((f"cách mặt tường Bắc thư viện {so(CACH / 1000, 2)} m", f"ống góp đẩy, áp kế, van an toàn ở +{so(Z_GOP, 3)}", "ống ra mạng xuống -0,900 ở ngoài tường Đông",
                       "tủ điện kín nước, có tấm che phía ống", "ống mồi, ống xả nhỏ không vẽ")):
    h.chu(T, (32200, 12020 - 420 * i), c, 2)
KHE = min(MAY["BB"][0] - MAY["BC2"][2], W - 200 - MAY["BB"][2], MAY["BC2"][0] - MAY["BC1"][2]) / 1000
print("khe hẹp nhất giữa máy", KHE, "| cách nhà", CACH, "| ống góp hút tới bơm", MAY["BC1"][1] - 1000, "| ống ra cách tủ", YX - 1000)
h.ten_hinh((19500, 5300), lop=T)
h.chu(T, (19500, 3900), "Nét đứt trong mặt bằng: vách và hố hút bể ngầm, bể mồi trên cao.", 2)

# ---- ký hiệu
y0 = 5600
h.chu(T, (700, y0 + 550), "KÝ HIỆU", 2.8, "trai")
KH = [("bom", "Máy bơm ly tâm trục ngang: 3"), ("van-chan", "Van chặn"), ("van-1-chieu", "Van một chiều"), ("ro-hut", f"Rọ hút có van đáy: {len(XS)}"),
      ("ap-ke", "Áp kế, chân không kế"), ("luu-luong", "Đồng hồ lưu lượng: 1"), ("cam-bien-ap", "Công tắc áp lực: 3"), ("van-an-toan", "Van an toàn: 1"), ("tu-dien", "Tủ điều khiển bơm: 1")]
for i, (kh, t) in enumerate(KH):
    x, y = 1100 + (i // 5) * 5700, y0 - (i % 5) * 700
    h.khoi(E if kh == "tu-dien" else B_, kh, (x, y), ty_le=.8, chu_thich=True)
    chu((x + 500, y), t)
h.khoi("F-HYDR", "tru-nuoc", (6800, y0 - 2800), ty_le=.8, chu_thich=True)
chu((7300, y0 - 2800), "Trụ cho xe lấy nước")
for lop, x, t in ((O, 1100, "Ống nước"), (E, 6800, "Dây điện, tín hiệu")):
    h.net(lop, (x - 300, y0 - 3500), (x + 300, y0 - 3500))
    chu((x + 500, y0 - 3500), t)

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
    ["Trừ phần nước bù khi cháy", f"mạng cấp {so(CAP, 0)} m³/h, để dự trữ", f"{BU} m³"],
    ["Bể hữu ích, hai ngăn", f"2 x {so(A_NGAN[0], 2)} x {so(A_NGAN[1], 2)} x {so(MNCN - MNTN, 2)}", f"{so(V)} m³"],
    ["Thời gian chạy hết bể", f"{so(V)} / ({so(q_day, 2)} x 0,06)", f"{t_be:.0f} min"],
    ["Ngắt một ngăn, còn lại", f"{so(V_NGAN, 2)} / {so(V_CAN)}", f"{V_NGAN / V_CAN * 100:.0f}% (cần 50%)"],
    ["Phục hồi (H.1.3.4: 24 h)", f"{so(V)} / {so(CAP)} m³/h", f"{so(V / CAP)} h"]])
bang("3. CỘT ÁP TOÀN PHẦN, NƯỚC THẤP NHẤT, MỘT ỐNG HÚT CHO MỌI BƠM", C3, [
    ["NỘI DUNG", "PHÉP TÍNH", "KẾT QUẢ (m)"],
    ["Cần ở đầu đẩy, tính từ sàn -0,450", "HN-SD", so(H_CAN)],
    ["Nâng nước từ mực thấp nhất lên sàn", f"-0,45 + {so(-MNTN, 2)}", so(nang, 2)],
    ["Tổn thất hút", f"DN{DN}, {so(v, 2)} m/s, K = {so(K_HUT)}, ống 7 m", so(h_hut, 2)],
    ["Tổn thất đẩy thêm trong trạm", f"K = {so(K_DAY)}, ống {L_DAY} m: {so(h_day, 2)} - {so(H_TRAM_CO, 2)} (HN-SD)", so(h_them, 2)],
    ["Cộng", "", f"{so(H_TP)}, chọn {so(H_B, 0)}"],
    ["NPSH có", f"{so(H_KHI, 2)} - {so(H_HOI, 2)} - {so(cao_hut, 2)} - {so(h_hut, 2)}", f"{so(NPSH)} (bơm cần ≤ {so(NPSH_R)})"]])
bang("4. CHỌN BƠM", [66, 20, 26, 24, 62, 54], [
    ["THIẾT BỊ", "SỐ", "Q (L/s)", "H (m)", "P = ρgQH/(1000η) x k (kW)", "ĐỘNG CƠ (kW)"],
    ["BC1 bơm chính", "1", so(Q, 2), so(H_B, 0), f"η {so(ETA, 2)}; k {so(KD)}: {so(P_TT, 2)}", so(P_B)],
    ["BC2 dự phòng, như BC1", "1", so(Q, 2), so(H_B, 0), f"η {so(ETA, 2)}; k {so(KD)}: {so(P_TT, 2)}", so(P_B)],
    ["BB bơm bù áp", "1", so(Q_BU, 2), so(H_BU, 0), f"η {so(ETA_BU, 2)}; k {so(KD_BU)}: {so(G * Q_BU * H_BU / 1000 / ETA_BU * KD_BU, 2)}", so(P_BU, 2)],
    ["Cộng giao hệ điện", "3", "", "", "BC2 có thể chạy trùng BC1", so(P_DIEN, 2)]])
bang(f"5. ÁP ĐẶT, ĐO TẠI ỐNG GÓP ĐẨY CAO ĐỘ +{so(Z_GOP, 3)}", [34, 33, 33, 33, 33, 46, 40], [
    ["NƠI ĐO", "BB NGẮT", "BB CHẠY", "BC1 CHẠY", "BC2 CHẠY", "VAN AN TOÀN", "BC KHÓA VAN"],
    [f"+{so(Z_GOP, 3)} (bar)", *[so(AP[c]) for c in ("ngat_bu", "chay_bu", "chay_1", "chay_2")], f"mở {so(AP['an_toan'])}; hết {so(AP['mo_het'])}", f"≤ {so(khoa_bar, 2)}"],
    ["Họng T1 (MPa)", *[so(tai_hong(AP[c]), 3) for c in ("ngat_bu", "chay_bu", "chay_1", "chay_2")], f"{so(p_at, 3)}; {so(p_mh, 3)}", f"≤ {so(p_khoa, 3)}"]])
GC = ["GHI CHÚ",
      f"1. Lệch cài đặt ≤ ± {so(LECH, 2)} bar; lệch xấu nhất họng tầng 1 là {so(p_xau, 3)} MPa (≤ 0,45). Chỉnh tại chỗ bằng áp kế ở họng tầng 1 (+1,200).",
      f"2. Mua bơm: {so(Q, 2)} L/s ở ≥ {so(H_B, 0)} m, không nhận dung sai âm. Cột áp toàn phần khi khóa van ≤ {so(H_KHOA)} m kể cả dung sai,",
      f"    tức ≤ {so(khoa_day, 2)} m tại đầu đẩy tính từ sàn trạm khi bể đầy (HN-SD cho 47,5).",
      f"3. BC1, BC2 chạy theo áp, nút ấn tại tủ họng, lệnh từ xa tại quầy trực, tay tại trạm; chỉ dừng bằng tay tại trạm. BC2 tự chạy khi BC1 không lên áp.",
      f"4. Phút cuối, mực nước thấp nhất: họng HN1.1 còn {so(q_cuoi, 2)} L/s, cần {so(HONG_XA[2], 2)} L/s (đã trừ {so(q_xa, 2)} L/s xả nhỏ về bể).",
      f"5. Xả nhỏ DN15, lỗ {LO} mm trước van một chiều BC1, BC2, không van: bơm chạy không ra nước chỉ nóng thêm ≤ {nong:.0f} °C. Đỉnh ống +{so(Z_CO, 3)},",
      f"    có lỗ thông khí, cao hơn nước bể mồi (+{so(Z_MOI + CAO_MOI, 3)}) để bể mồi không chảy cạn qua ống này.",
      "6. Sửa van, bơm một bên: khóa V3 hoặc V4, bơm bên kia vẫn cấp nước. Chỉ khi thay chính V3, V4, tê ra mới phải ngừng trạm.",
      "7. V1, V2 thường đóng để bơm chạy không hút bể mồi qua bơm đứng yên. Hỏng một ống hút: khóa van ống đó, mồi đầy đoạn V1-V2",
      "    qua nút DN15 TRƯỚC KHI MỞ, mở V1, V2, khóa van mồi của bơm đứng yên.",
      f"8. Dọn ngăn 2: khóa van liên thông, khóa HÚT 2, HÚT 3, làm như ghi chú 7, tắt BB; BC1, BC2 bỏ chạy theo áp, chỉ chạy bằng nút ấn, lệnh quầy trực;",
      f"    cử người trực tại trạm. Ngăn 1 còn {so(V_NGAN, 2)} m³, chạy {V_NGAN / (q_day * .06):.0f} min: làm nhanh, báo trước. Dọn ngăn 1: tương tự, khóa HÚT 1, BB vẫn chạy.",
      f"9. Bể mồi 1,3 x 0,5 x {so(CAO_MOI)} m, đáy cao hơn trục bơm {so(Z_MOI - Z_TRUC, 2)} m, van ống mồi khóa mở, có biển; cạn thì báo về quầy trực.",
      "10. Van an toàn cùng phía BB, không van chặn trước và sau, xả qua phễu hở. Ống hút dốc lên về phía bơm, côn lệch phẳng trên.",
      "11. Trụ cho xe lấy nước chỉ có lưu lượng bơm, không cộng vào Q; chỉ mở khi không còn dùng họng trong nhà. Họng chờ tiếp nước ở tường Tây nhà (HN-T1).",
      "12. Giả định: η, k, K, NPSH bơm, nước 35 °C, kích thước máy. Mỗi ngăn có nắp thăm, thông hơi, ống tràn, thang. Ngưỡng cửa 150, rãnh thu nước."]
for i, c in enumerate(GC):
    chu((x, y - i * 400), c, 2.5 if i == 0 else 2)
print("ghi chú xuống tới y =", y - 400 * (len(GC) - 1))

# ================= KHAI
QC = "QCVN 10:2025/BCA "
yc = lambda muc, cc, trich, can, tk, dat: {"muc": muc, "can_cu": cc if cc.startswith("QCVN") else QC + cc, "trich": trich, "yeu_cau": can, "thiet_ke": tk, "dat": dat}
n_ngan = 2
b.khai("bom-be", [
    yc("Lưu lượng, cột áp bơm", "H.2.7", "Áp suất tự do của họng nước chữa cháy phải bảo đảm cho chiều cao của tia nước đặc cần thiết", f"{so(Q, 2)} L/s; {so(H_CAN)} m tại đầu đẩy",
       f"{so(Q, 2)} L/s; cột áp toàn phần {so(H_B, 0)} m, còn {so(H_DAY)} m ở mực nước thấp nhất", H_DAY >= H_CAN),
    yc("Đủ nước đến phút cuối", "H.2.7", "chữa cháy vào mọi thời điểm trong ngày đối với khu vực cao nhất và xa nhất", f"HN1.1 ≥ {so(HONG_XA[2], 2)} L/s", f"{so(q_cuoi, 2)} L/s ở mực nước -2,200", q_cuoi >= HONG_XA[2]),
    yc("Bơm dự phòng", "H.3.1", "Khi tính toán cần từ một đến ba máy bơm chữa cháy chính thì phải có ít nhất một máy bơm dự phòng", "≥ 1, thông số không nhỏ hơn bơm chính", "1 chính + 1 dự phòng giống nhau", Qb["BC2"][:3] >= Qb["BC1"][:3]),
    yc("Ống hút", "H.3.1", "Trạm bơm có từ 02 máy bơm chữa cháy trở lên phải có ít nhất 2 đường ống hút", "≥ 2, mỗi ống đủ lưu lượng", f"2 ống DN{DN} + 1 ống DN40 cho bơm bù; nối nhau qua V1, V2; một ống {so(Q, 2)} L/s: {so(v, 2)} m/s, NPSH có {so(NPSH)} m", len(XS) - 1 >= 2 and NPSH > NPSH_R + 1),
    yc("Van để sửa chữa", "H.3.1", "Trên mỗi đường ống hút và đường ống đẩy phải bố trí các van", "thay được từng bơm, van; thử được bơm", "van hai phía mỗi bơm; tê ra mạng giữa V3, V4, hai van V1, V2 giữa hai bên hút: sửa một bên, bên kia vẫn chạy; ống thử có đồng hồ", True),
    yc("Hai nguồn điện", "H.3.2", "phải được kết nối với hai nguồn điện độc lập từ nguồn điện lưới hoặc nguồn điện từ máy phát điện dự phòng", "2 nguồn độc lập", "lưới + máy phát (khung đã chốt) qua ATS", "may_phat" in ct),
    yc("Điều khiển", "2.4.2", "phải được điều khiển bằng tay hoặc điều khiển tự động hoặc điều khiển từ xa", "một trong ba cách", "cả ba: tự động theo áp; từ xa bằng nút ấn tại tủ và lệnh tại quầy trực; tay tại trạm", True),
    yc("Nút ấn tại họng", "QCVN 06:2022/BXD 5.3.3", "phải có bộ phận điều khiển máy bơm từ xa bố trí ngay ở họng nước chữa cháy", "có ở họng", "6 tủ, tín hiệu về tủ bơm", True),
    yc("Áp khi khóa van, họng thấp nhất", "H.2.6", "lớn hơn 0,45 MPa thì phải có giải pháp giảm áp lực dư", "≤ 0,45 MPa (tĩnh ≤ 0,6 MPa)", f"bơm {so(p_khoa, 3)}; bơm bù {so(p_bu, 3)}; van an toàn mở {so(p_at, 3)}, mở hết {so(p_mh, 3)}, lệch cài đặt xấu nhất {so(p_xau, 3)} MPa", max(p_khoa, p_bu, p_at, p_xau) <= .45),
    yc("Thể tích nước", "H.2.9", "thời gian làm việc của họng nước là 1 h", f"1 h: {so(V_CAN)} m³ (bể đầy: {so(V_THAT)})", f"{so(V)} m³ hữu ích, không trừ phần bù: {t_be:.0f} min", V >= max(V_CAN, V_THAT)),
    yc("Chia ngăn", "H.1.5.6", "không nhỏ hơn 50% của lượng nước yêu cầu cho chữa cháy", "≥ 50% khi ngắt một ngăn (điều này viết cho nước ngoài nhà, áp cho chắc)", f"{n_ngan} ngăn, còn {V_NGAN / V_CAN * 100:.0f}%", V_NGAN >= .5 * V_CAN),
    yc("Phục hồi nước", "H.1.3.4", "Thời gian lớn nhất để phục hồi nước dự trữ chữa cháy không lớn hơn", "24 h (mức chặt nhất; điều này không nêu thư viện)", f"mạng khu vực {so(CAP, 0)} m³/h: {so(V / CAP)} h", V / CAP <= T_HOI),
], thong_so={"Q_Ls": Q, "H_m": round(H_DAY, 1), "H_toan_phan_m": H_B, "H_khoa_van_toan_phan_max_m": H_KHOA, "H_khoa_van_dau_day_max_m": round(khoa_day, 2), "V_m3": round(V, 1), "bu_m3": BU, "so_ngan": n_ngan, "bom": "1 chính + 1 dự phòng điện, 1 bù áp",
             "muc_ap_bar": AP, "cao_do_do_ap_m": Z_GOP, "lech_cai_dat_bar": LECH, "P_bom_kW": P_B, "P_bu_kW": P_BU, "NPSH_co_m": round(NPSH, 1), "ghi": "H_m tại đầu đẩy, tính từ sàn -0,450, ở mực nước thấp nhất"},
  giao={"dien": {"P_kW": P_DIEN, "ghi": "BC1 + BC2 + BB: BC2 tự chạy khi BC1 không lên áp, BC1 chưa dừng; mỗi bơm một lộ riêng. Lệnh chạy từ xa tại quầy trực. Hai nguồn qua ATS, chạy ≥ 60 min, đủ nước trong 3 min; đèn sự cố trong trạm"},
        "lien_dong": [["mất điện lưới", "máy phát"]]},
  can_quyet=[
    f"Bơm hút âm {so(cao_hut, 2)} m vì sàn trạm -0,450, bể ngầm: phụ thuộc van đáy và bể mồi. Phương án khác: bơm tua bin trục đứng (H.3.1 không quy định số ống hút), hoặc hạ sàn trạm xuống khoảng -2,6 để nước tự chảy vào bơm: chắc hơn, tốn hơn, phải chống ngập.",
    f"Phòng 106. Nếu phải tính 2 tia (AI-03 nêu) thì bơm khoảng 6,4 L/s, nước 23,0 m³: bể {so(V)} m³ không đủ, phải sâu thêm khoảng {so(23 / (2 * A_NGAN[0] * A_NGAN[1]) - (MNCN - MNTN), 2)} m, chọn lại bơm, ống hút, máy phát. Cần chốt trước khi đào bể.",
  ])
