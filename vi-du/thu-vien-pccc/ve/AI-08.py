# AI-08: điện PCCC và liên động. DI-SD: sơ đồ một sợi, tải, máy phát, cáp. DI-LD: ma trận, trình tự, xung đột.
import math

E_, T, TB, KT, Z = "F-ELEC", "F-TEXT", "F-TABL", "F-DIMS", "F-ZONE"
V06, V10, V75 = "QCVN 06:2022/BXD ", "QCVN 10:2025/BCA ", "TCVN 7568-14:2025 "
vn = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
ct = k.d["pccc"]["cong_trinh"]
MP, NB = ct["may_phat"]["bien"], ct["nha_bom"]["bien"]
Y_BAC, Z_MAI = dict(k.truc_y)["D"] + 110, k.cao_mai()

# ================= 1. tải, chép từ giao["dien"] của từng hệ (không được mở file nên ghi lại, soát bằng lệnh ngoài)
# tên: (số máy cùng chạy, kW mỗi máy, hiệu suất, cosφ, AI, ghi chú); hiệu suất, cosφ của động cơ là giả định
TAI = {"BC1 bơm chính": (1, 4, .84, .83, "AI-04", "chạy khi tụt áp, nút ấn"),
       "BC2 bơm dự phòng": (1, 4, .84, .83, "AI-04", "có thể chạy trùng BC1"),
       "BB bơm bù áp": (1, .75, .77, .78, "AI-04", ""),
       "HK-1, HK-2": (2, 15, .90, .86, "AI-06", "khởi động mềm"),
       "HK-3 đến HK-6": (4, 11, .89, .85, "AI-06", "khởi động mềm"),
       "Màn, van, cửa chớp": (1, 1.5, 1, .9, "AI-06, 09", "24 V có pin; gồm 0,96 kW của AI-09"),
       "Tủ báo cháy": (1, .15, 1, .9, "AI-01", "ắc quy 24 h + 30 min"),
       "Đèn chỉ dẫn, sự cố": (1, .97, 1, .9, "AI-02", "pin riêng 2 h"),
       "Phụ trợ hai nhà phụ, tủ": (1, 1, 1, .9, "AI-08", "sạc, sưởi tủ, đèn (giả định)")}
AC = 400
P_dat = sum(t[0] * t[1] for t in TAI.values())
P_he = P_dat - 4 - 1                                        # tổng các hệ khai: trừ BC2 và phụ trợ do AI-08 cộng thêm
VAO_ = {n: (t[0] * t[1] / t[2], t[0] * t[1] / t[2] * math.tan(math.acos(t[3]))) for n, t in TAI.items()}
P1, Q1 = (sum(v[i] for v in VAO_.values()) for i in (0, 1))
S1 = math.hypot(P1, Q1)
dong = lambda n: TAI[n][1] / (math.sqrt(3) * AC / 1000 * TAI[n][2] * TAI[n][3])       # A một máy
I = {n: dong(n) for n in TAI}


def khoi_dong(n, boi, cosk=.35):
    """kVA lúc máy cuối cùng khởi động khi mọi máy khác đang chạy."""
    _, p_, e, c, *_r = TAI[n]
    Sk = boi * p_ / e / c
    return math.hypot(P1 - p_ / e + Sk * cosk, Q1 - p_ / e * math.tan(math.acos(c)) + Sk * math.sqrt(1 - cosk ** 2)), Sk


S_MP, P_MP, XD = 150, 120, .18                              # kVA, kW liên tục; điện kháng quá độ giả định
KD = {"HK-1, HK-2": (3, *khoi_dong("HK-1, HK-2", 3)), "BC1 bơm chính": (7, *khoi_dong("BC1 bơm chính", 7)), "tt": (6.5, *khoi_dong("HK-1, HK-2", 6.5))}
sut_mp = lambda Sk: 100 * XD * Sk / S_MP / (1 + XD * Sk / S_MP)
T_CAN, T_DAU, SUAT = 1, 3, .27                              # h cần, h dự trữ, L/kWh (giả định)
DAU_H = SUAT * P1
THUNG = 120
t_thung = THUNG * .85 / DAU_H
print(f"P đặt {P_dat:.2f} (các hệ {P_he:.2f}); vào {P1:.1f} kW {Q1:.1f} kvar {S1:.1f} kVA; tải {P1 / P_MP:.0%} kW {S1 / S_MP:.0%} kVA; khởi động {KD}; dầu {DAU_H:.1f} L/h, {t_thung:.1f} h")

# ================= 2. vị trí, tuyến, chiều dài cáp (m, cộng 15 %)
TDT = (MP[1][0] - 700, MP[0][1] + 1000)                     # tủ điện tổng, tựa tường Đông nhà máy phát
TDB = (NB[0][0] + 4575, NB[0][1] + 650)                     # tủ bơm theo TB-SD
TDK, TDTR = (22300, 20300), (21300, 5500)                   # tủ quạt khói trên mái; tủ trực cạnh tủ báo cháy
X_TAY, X_DONG, X_TR = 18500, 30700, 24000                   # hai trục cáp lên mái, cạnh hai giếng khói; lối vào tầng 1
dai = lambda *d: math.ceil(1.15 * sum(math.dist(a, c) for a, c in zip(d, d[1:])) / 1000)
Y_HAO = Y_BAC + 1300
len_mai = lambda x: dai((*TDT, 0), (*TDT, -1400), (TDT[0], Y_HAO, -1400), (x, Y_HAO, -1400), (x, Y_BAC, -1400), (x, Y_BAC, Z_MAI), (x, TDK[1], Z_MAI), (*TDK, Z_MAI))
L_K = {"L": len_mai(X_TAY), "G": len_mai(X_DONG)}
L_B = dai((*TDT, 0), (*TDT, -1400), (TDB[0], TDT[1], -1400), (*TDB, -1400), (*TDB, 0))
L_T = dai((*TDT, 0), (*TDT, -1400), (TDT[0], Y_HAO, -1400), (X_TR, Y_HAO, -1400), (X_TR, Y_BAC, -1400), (X_TR, Y_BAC, 3900), (X_TR, TDTR[1], 3900), (*TDTR, 3900), (*TDTR, 1200))
cs = [(min(c["a"][0], c["b"][0]), max(c["a"][0], c["b"][0])) for t in ("T1", "T2", "T3") for c in k.cua(t) if c["loai"] in ("so", "vach", "di") and min(c["a"][1], c["b"][1]) > 23000]
CACH_CS = min(max(a - x, x - c) for x in (X_TAY, X_DONG) for a, c in cs) / 1000
QM = {"HK-1": (17150, 22000), "HK-2": (29250, 22000), "HK-3": (12000, 6000), "HK-4": (12000, 14000), "HK-5": (36000, 6000), "HK-6": (36000, 14000)}
L_Q = {n: dai(TDK, (q[0], TDK[1]), q, (q[0], q[1] + 1500)) for n, q in QM.items()}
vach = [(c["a"][0] + c["b"][0]) / 2 for c in k.cua("T1") if c["loai"] == "vach"]
L_24 = max(dai((*TDTR, 1200), (*TDTR, 3900), (x, TDTR[1], 3900), (x, 0, 3900), (x, 0, 800)) for x in vach)
L_230 = dai((*TDK, Z_MAI), (TDTR[0], TDK[1], Z_MAI), (TDTR[0], TDK[1], 3900), (*TDTR, 3900), (*TDTR, 1200))
print("dài", L_K, L_B, L_T, L_Q, L_24, L_230, "cách cửa sổ", round(CACH_CS, 2), "cửa Bắc", sorted(set(cs)))

ba_pha = lambda I_, L, S: p.sut_ap(I_, L, S, AC)[0] * math.sqrt(3) / 2
I_K = 2 * I["HK-1, HK-2"] + 4 * I["HK-3 đến HK-6"] + 1.5 / (math.sqrt(3) * .4 * .9)
I_KK = I_K + 2 * I["HK-1, HK-2"]                            # máy cuối khởi động mềm 3 lần dòng
I_B = 2 * I["BC1 bơm chính"] + I["BB bơm bù áp"] + .5
I_BK = I_B + 6 * I["BC1 bơm chính"]
I_T = (.15 + .97) / .23 / .9
# dòng cho phép cáp đồng XLPE 3 pha: trị số nhớ của IEC 60364-5-52, đã nhân 0,93 (đất 30 °C, trong ống) hoặc 0,91 (không khí 40 °C)
IZ = {"70n": 178 * .93, "10n": 58 * .93, "6k": 54 * .91, "4k": 42 * .91, "4t": 49 * .91}
Lk = max(L_K.values())
CAP = [  # tên, từ - tới, dòng, aptomat, tiết diện, Iz, L, %ΔU chạy, %ΔU khởi động
    ["C-K (2 tuyến)", "Tủ tổng, máy phát - tủ quạt khói", I_K, 160, "4×70", IZ["70n"], Lk, ba_pha(I_K, Lk, 70) / AC * 100, ba_pha(I_KK, Lk, 70) / AC * 100],
    ["C-B (2 tuyến)", "Tủ tổng, máy phát - tủ bơm", I_B, 40, "4×10", IZ["10n"], L_B, ba_pha(I_B, L_B, 10) / AC * 100, ba_pha(I_BK, L_B, 10) / AC * 100],
    ["C-T (2 cáp)", "Tủ tổng, máy phát - tủ trực, 230 V", I_T, 16, "3×4", IZ["4t"], L_T, p.sut_ap(I_T, L_T, 4, 230)[1], None]]
duoi = [["HK-1, HK-2", "Tủ quạt khói - quạt 15 kW", I["HK-1, HK-2"], 40, "4×6", IZ["6k"], max(L_Q["HK-1"], L_Q["HK-2"]), 6],
        ["HK-3 đến HK-6", "Tủ quạt khói - quạt 11 kW", I["HK-3 đến HK-6"], 32, "4×6", IZ["6k"], max(L_Q[f"HK-{i}"] for i in (3, 4, 5, 6)), 6],
        ["BC1, BC2", "Tủ bơm - bơm 4 kW", I["BC1 bơm chính"], 16, "4×4", IZ["4k"], 6, 4]]
for r in duoi:
    goc, boi = (CAP[1], 7) if r[0][0] == "B" else (CAP[0], 3)
    CAP.append(r[:7] + [goc[7] + ba_pha(r[2], r[6], r[7]) / AC * 100, goc[8] + ba_pha(boi * r[2], r[6], r[7]) / AC * 100])
dU230, dU24 = p.sut_ap(1.5 / .23 / .9, L_230, 4, 230)[1], p.sut_ap(80 / 24, L_24, 4, 24)[1]
L_24M = dai((*TDK, Z_MAI), (max(vach), TDK[1], Z_MAI), (max(vach), 0, Z_MAI), (max(vach), 0, 800))
dU24M, dU24N = (p.sut_ap(80 / 24, L_24M, s, 24)[1] for s in (4, 2.5))
CAP += [["HN-1 đến HN-3", "Tủ quạt khói - hộp nguồn 24 V mỗi tầng, 230 V", 1.5 / .23 / .9, 16, "3×4", IZ["4t"], L_230, CAP[0][7] + dU230, None],
        ["24 V", "Hộp nguồn tầng 1 - cụm cửa chớp xa nhất", 80 / 24, 6, "2×4", IZ["4t"], L_24, dU24, None]]
cap_dat = all(r[2] <= r[3] <= r[5] for r in CAP)
U_max, U_kd = max(r[7] for r in CAP[:-1]), max(r[8] for r in CAP if r[8])
print("cáp", *[[x if isinstance(x, str) or x is None else round(x, 1) for x in r] for r in CAP], f"24 V từ mái {L_24M} m {dU24M}%", cap_dat, U_max, U_kd, sep="\n  ")

# ================= 3. trình tự thời gian (s), lưới mất đúng lúc báo cháy
T_MP, T_ATS, T_MO, NHIP = 15, 18, 60, 10
GIO = {n: T_MO + NHIP * i for i, n in enumerate(QM)}        # hai cụm cùng chạy: từng quạt cách nhau 10 s
T_BOM = T_ATS + 5
T_BC2 = T_BOM + 10

# ================= DI-SD
h = b.hinh("DI-SD")
chu = lambda p_, t, cao=2, can="giua", goc=0: h.chu(T, p_, t, cao, can, goc)
net = lambda *d: h.net(E_, *d)
de = lambda x, y, t: h.chu(T, (x, y), t, 3, "trai")
b.tao_khoi("dong-co", [("c", (0, 0), 330)])
b.tao_khoi("khoi-dong-mem", [("n", [(-280, -220), (280, -220), (280, 220), (-280, 220)], True), ("n", [(-280, -220), (280, 220)], False)])
b.tao_khoi("cong-tac-to", [("n", [(-200, -170), (200, -170), (200, 170), (-200, 170)], True)])


def lo(x, y0, y1, at=None, nhay=None):
    """Dây đứng từ y0 xuống y1, có aptomat tại `at`, nhảy qua dây ngang tại `nhay`."""
    if nhay:
        net((x, y0), (x, nhay + 130))
        h.cung(E_, (x, nhay), 130, 270, 90)
        y0 = nhay - 130
    if at:
        net((x, y0), (x, at + 200))
        net((x - 80, at + 120), (x + 80, at + 280))
        net((x - 80, at + 280), (x + 80, at + 120))
        net((x, at - 200), (x - 190, at + 170))
        y0 = at - 200
    net((x, y0), (x, y1))


de(600, 29400, "1. SƠ ĐỒ MỘT SỢI")
Y_L, Y_G, Y_AT, Y_TU, Y_TC = 26300, 24900, 23700, 19500, 18000
COT = {"B": 9600, "K": 20000, "T": 31000}
h.hcn(Z, 700, 22700, 37800, 28900)
chu((900, 28550), "NHÀ MÁY PHÁT, TỦ ĐIỆN TỔNG (nhà riêng)", 2.2, "trai")
net((1500, Y_L), (32500, Y_L))
chu((23000, Y_L + 250), "THANH CÁI LƯỚI 400/230 V, TRƯỚC APTOMAT TỔNG", 2, "trai")
net((8000, Y_G), (36800, Y_G))
chu((23000, Y_G + 250), "THANH CÁI MÁY PHÁT", 2, "trai")
lo(12500, 29500, Y_L, 27300)
chu((12700, 29250), "LƯỚI ĐIỆN", 2.5, "trai")
chu((12800, 27300), "QL, theo tải cả nhà", 2, "trai")
lo(36000, 27600, Y_G, 26000)
h.khoi(E_, "may-phat", (36000, 27900))
chu((35300, 27950), f"MÁY PHÁT DIEZEN {S_MP} kVA / {P_MP} kW", 2.2, "phai")
chu((35300, 27550), f"lên nguồn ≤ {T_MP} s, dầu {THUNG} L", 2, "phai")
chu((36300, 26000), "QG 250 A", 2, "trai")
lo(2600, Y_L, 21500, Y_AT)
chu((2850, Y_AT), "Q0 APTOMAT TỔNG", 2, "trai")
net((2450, 21700), (2600, 21500), (2750, 21700))
for i, t in enumerate(["PHỤ TẢI THƯỜNG:", "chiếu sáng, ổ cắm,", "điều hòa, thông gió,", "thang máy.", "Cắt Q0 khi cháy:", "điện PCCC vẫn còn."]):
    chu((900, 21000 - 400 * i), t, 2, "trai")
so_cap = {"B": ("4×10", L_B, L_B, 40), "K": ("4×70", L_K["L"], L_K["G"], 160), "T": ("3×4", L_T, L_T, 16)}
for m, x in COT.items():
    S_, a, c, A = so_cap[m]
    lo(x - 700, Y_L, Y_TU + 350, Y_AT, Y_G)
    lo(x + 700, Y_G, Y_TU + 350, Y_AT)
    for s, L, q, ten in ((-1, a, "phai", "L"), (1, c, "trai", "G")):
        chu((x + s * 950 - (150 if s < 0 else 0), Y_AT), f"Q{ten}-{m} {A} A", 2, q)
        chu((x + s * 850, 21900), f"Cu/FR {S_}", 2, q)
        chu((x + s * 850, 21500), f"L = {L} m", 2, q)
    h.hcn(E_, x - 1000, Y_TU - 350, x + 1000, Y_TU + 350)
    chu((x, Y_TU), f"ATS-{m}", 2.5)
    net((x, Y_TU - 350), (x, Y_TC))
chu((COT["K"] - 850, 21100), "trục Tây", 2, "phai")
chu((COT["K"] + 850, 21100), "trục Đông", 2, "trai")
KHUNG = {"B": (6000, 13300, "TỦ BƠM, NHÀ BƠM"), "K": (13700, 27300, "TỦ QUẠT KHÓI, TRÊN MÁI"), "T": (27700, 34700, "TỦ TRỰC, QUẦY TẦNG 1")}
TAI_VE = {"B": [("BC1", "4 kW", "4×4", "ct"), ("BC2", "4 kW", "4×4", "ct"), ("BB", "0,75 kW", "4×2,5", "ct"), ("P.TRỢ", "0,3 kW", "3×2,5", None)],
          "K": [(n, f"{vn(TAI['HK-1, HK-2' if n in ('HK-1', 'HK-2') else 'HK-3 đến HK-6'][1], 0)} kW", f"4×6; {L_Q[n]} m", "km") for n in QM] + [("HỘP 24 V", "1,5 kW", f"3×4; {L_230} m", None)],
          "T": [("BÁO CHÁY", "0,15 kW", "3×2,5", None), ("ĐÈN S.CỐ", "0,97 kW", "3×2,5", None), ("DỰ PHÒNG", "-", "-", None)]}
for m, (x0, x1, ten) in KHUNG.items():
    h.hcn(Z, x0, 12300, x1, 20300)
    chu((x0 + 200, 12600), ten, 2.2, "trai")
    ds = TAI_VE[m]
    nh = (x1 - x0 - 300) / len(ds)
    xs = [x0 + 150 + nh * (i + .5) for i in range(len(ds))]
    net((min(xs) - 400, Y_TC), (max(xs) + 400, Y_TC))
    for x, (n, kw, day, kieu) in zip(xs, ds):
        if kieu:
            lo(x, Y_TC, 16620 if kieu == "km" else 16570, 17300)
            h.khoi(E_, "khoi-dong-mem" if kieu == "km" else "cong-tac-to", (x, 16400))
            net((x, 16180 if kieu == "km" else 16230), (x, 15230))
            h.khoi(E_, "dong-co", (x, 14900))
            chu((x, 14900), "M", 2.2)
        else:
            lo(x, Y_TC, 14700, 17300)
            net((x - 130, 14900), (x, 14700), (x + 130, 14900))
        for i, t in enumerate((n, kw, day)):
            chu((x, 14200 - 420 * i), t, 2.2 if i == 0 else 2)
for i, t in enumerate(["X gạch chéo: aptomat.", "Ô vuông: công tắc tơ.", "Ô gạch chéo:", "khởi động mềm,", "có nối tắt."]):
    chu((900, 17800 - 400 * i), t, 2, "trai")

# ---- vị trí tủ, tuyến cáp 1:400
de(600, 11500, "2. VỊ TRÍ TỦ, TUYẾN CÁP, TL 1:400")
M = lambda q: (1300 + q[0] * .25, 2300 + q[1] * .25)
x0, y0, x1, y1 = k.bien()
h.hcn(Z, *M((x0, y0)), *M((x1, y1)))
for nha in (MP, NB):
    h.hcn(Z, *M(nha[0]), *M(nha[2]))
chu(M((3500, 12500)), "THƯ VIỆN", 2.5, "trai")
net(M(TDT), M((TDT[0], Y_HAO)), M((X_TAY, Y_HAO)), M((X_TAY, TDK[1])), M(TDK))
net(M((TDT[0] - 500, TDT[1])), M((TDT[0] - 500, Y_HAO + 900)), M((X_DONG, Y_HAO + 900)), M((X_DONG, TDK[1])), M(TDK))
net(M((X_TR, Y_HAO + 900)), M((X_TR, TDTR[1])), M(TDTR))
net(M(TDT), M((TDB[0], TDT[1])), M(TDB))
for q, t, dx, dy, can in ((TDT, "tủ tổng", 0, 820, "giua"), (TDB, "tủ bơm", 0, 1000, "giua"), (TDK, "tủ quạt khói (mái)", 250, -450, "phai"), (TDTR, "tủ trực, báo cháy", 0, -450, "giua")):
    h.khoi(E_, "tu-dien", M(q), ty_le=.9)
    chu((M(q)[0] + dx, M(q)[1] + dy), t, 2, can)
for n, q in QM.items():
    h.tron(E_, M(q), 110)
    chu((M(q)[0] + 180, M(q)[1]), n, 2, "trai")
chu(M((X_TAY - 700, Y_HAO + 400)), "trục Tây", 2, "phai")
chu((M((X_DONG, 0))[0] + 50, M((0, Y_HAO + 900))[1] + 280), "trục Đông", 2, "phai")
chu((1300, 1800), f"Hai trục lên mái cách nhau {vn((X_DONG - X_TAY) / 1000)} m, cách mép cửa sổ {vn(CACH_CS, 2)} m, máng thép kín.", 2, "trai")
chu((1300, 1400), "Cáp nhánh tới quạt đi sát mặt mái, không vẽ.", 2, "trai")

# ---- nhà máy phát 1:50, đề nghị nới về phía Tây
NOI = 2300
X0_, Y0_ = 21600, 3900
H_ = lambda x, y: (X0_ + 2 * x, Y0_ + 2 * y)
R = lambda lop, a, c, d, e: h.hcn(lop, *H_(a, c), *H_(d, e))
de(17600, 11500, "3. NHÀ MÁY PHÁT, TL 1:50 (đề nghị nới, chờ duyệt)")
W, D = NOI + MP[1][0] - MP[0][0], MP[2][1] - MP[0][1]
R(Z, 0, 0, W, D)
R(Z, 190, 190, W - 190, D - 190)
h.net(Z, H_(NOI, -350), H_(NOI, 0))
XV = 190 + 700 + 2400 + 1000
R(Z, XV, 190, XV + 150, D - 190)
MAY = (890, 190 + 800, 3290, 190 + 800 + 1050)
R(E_, *MAY)
chu(H_(2090, 1620), "MÁY PHÁT", 2.2)
chu(H_(2090, 1390), f"{S_MP} kVA", 2)
R(E_, 190, MAY[1], 890, D - 190)
chu(H_(540, 2400), "hộp gió nóng", 2, goc=90)
for a, c, t in ((230, 850, "gió ra"), (1100, 2300, "gió vào"), (2600, 3800, "cửa"), (XV + 350, XV + 1250, "cửa")):
    h.net(E_ if t != "cửa" else Z, H_(a, D), H_(a, D + 110), H_(c, D + 110), H_(c, D))
    chu(H_((a + c) / 2, D + 220), t, 2)
for y_, t in ((350, "TỦ TỔNG"), (1250, "TỦ M.PHÁT")):
    R(E_, W - 690, y_, W - 190, y_ + 850)
    chu(H_(W - 440, y_ + 425), t, 2, goc=90)
chu(H_(NOI - 60, -420), "mép nhà trong khung", 2, "phai")
chu(H_(XV - 130, 900), "vách EI 60", 2, goc=90)


def kt(a, c, y_, t):
    (p0, q0), (p1, _) = H_(a, y_), H_(c, y_)
    h.net(KT, (p0, q0), (p1, q0))
    for x in (p0, p1):
        h.net(KT, (x, q0 - 130), (x, q0 + 130))
        h.net(KT, (x - 90, q0 - 90), (x + 90, q0 + 90))
    h.chu(KT, ((p0 + p1) / 2, q0 + 200), t, 2)


kt(0, NOI, -800, str(NOI))
kt(NOI, W, -800, str(W - NOI))
chu((17600, 1250), "Nhà 4,0 × 3,3 m trong khung không đủ chỗ cho máy, lối đi 0,8 m và vách ngăn tủ. Cỡ máy 2,4 × 1,05 m (giả định).", 2, "trai")
chu((17600, 850), "Tường Nam, Đông không lỗ; cửa, lỗ gió quay lên Bắc (AI-05). Tủ tổng cách máy bằng vách EI 60: cháy máy không mất lưới.", 2, "trai")

# ---- bảng
X2 = 38800
de(X2, 29400, "4. TẢI PCCC: HAI CỤM QUẠT KHÓI VÀ BƠM CÙNG CHẠY, HỆ SỐ ĐỒNG THỜI 1")
B1 = [["Tải", "Số máy", "kW đặt", "kW từ nguồn", "kVA", "A mỗi máy", "Từ hệ", "Ghi chú"]]
for n, t in TAI.items():
    ba = n[:2] in ("BC", "BB", "HK")
    B1.append([n, str(t[0]), vn(t[0] * t[1], 2), vn(VAO_[n][0]), vn(math.hypot(*VAO_[n])), vn(I[n]) if ba else "-", t[4], t[5] or "-"])
B1.append(["CỘNG", "", vn(P_dat, 2), vn(P1), vn(S1), "", "", f"các hệ khai {vn(P_he, 2)} kW"])
h.bang(TB, (X2, 29100), [44, 16, 20, 26, 18, 24, 24, 76], B1, 6.3, 2.1, T)
y = 29100 - 630 * len(B1) - 750
de(X2, y, "5. MÁY PHÁT")
B2 = [["Mục", "Kết quả"],
      ["Chạy đủ tải", f"{vn(P1)} kW; {vn(S1)} kVA; {vn(100 * P1 / P_MP, 0)} % của {P_MP} kW"],
      ["Quạt 15 kW cuối cùng, mềm 3 lần", f"{vn(KD['HK-1, HK-2'][1], 0)} kVA; sụt khoảng {vn(sut_mp(KD['HK-1, HK-2'][2]), 0)} %"],
      ["Bơm 4 kW, trực tiếp 7 lần", f"{vn(7 * I['BC1 bơm chính'], 0)} A; {vn(KD['BC1 bơm chính'][1], 0)} kVA; sụt khoảng {vn(sut_mp(KD['BC1 bơm chính'][2]), 0)} %"],
      ["Nếu quạt 15 kW trực tiếp 6,5 lần", f"{vn(KD['tt'][1], 0)} kVA; sụt khoảng {vn(sut_mp(KD['tt'][2]), 0)} %: không chọn"],
      ["Dầu", f"{vn(DAU_H)} L/h; thùng {THUNG} L chạy {vn(t_thung)} h"]]
h.bang(TB, (X2, y - 300), [58, 84], B2, 6.3, 2.1, T)
for i, t in enumerate(["Tải nặng nhất là quạt khói, không phải bơm.", f"Điện kháng quá độ {vn(XD, 2)}, {vn(SUAT, 2)} L/kWh là giả định.",
                       "Máy phát chạy khi bất kỳ ATS nào mất pha lưới;", "mạch gọi máy kiểu đứt dây là chạy.", "Đang cháy: không tự trả về lưới, trừ khi máy phát hỏng.",
                       "Quá tải bơm, quạt khói: chỉ báo, không cắt máy."]):
    chu((X2 + 14700, y - 500 - 480 * i), t, 2.1, "trai")
y -= 300 + 630 * len(B2) + 750
de(X2, y, "6. CÁP CHỊU LỬA 120 min, SỤT ÁP TÍNH TỪ TỦ TỔNG")
B3 = [["Mạch", "Từ - tới", "I, A", "Aptomat, A", "Cu, mm²", "Iz, A", "L, m", "ΔU chạy", "ΔU k.động"]]
for r in CAP:
    B3.append([r[0], r[1], vn(r[2]), str(r[3]), r[4], vn(r[5], 0), str(r[6]), f"{vn(r[7])} %", f"{vn(r[8])} %" if r[8] else "-"])
h.bang(TB, (X2, y - 300), [36, 76, 18, 22, 18, 18, 16, 20, 22], B3, 6.3, 2.1, T)
y -= 300 + 630 * len(B3) + 450
for i, t in enumerate(["Iz: trị số nhớ của IEC 60364-5-52, đã giảm theo nhiệt độ (chưa có bản gốc). Giới hạn dùng: chạy 5 %, khởi động 15 %, mạch 24 V 10 %.",
                       f"Kéo 24 V thẳng từ tủ trên mái dài {L_24M} m: sụt {vn(dU24M)} % với 4 mm², {vn(dU24N)} % với 2,5 mm². Vì vậy đặt hộp nguồn 24 V có pin ở từng tầng.",
                       "Aptomat động cơ chỉ cắt ngắn mạch. Cáp lực và dây tín hiệu đi máng riêng. Lỗ xuyên tường, sàn chèn bịt theo NC-BANG.",
                       f"Tủ trên mái: vỏ IP55, trong rào khu quạt, cách quạt gần nhất {vn(min(math.dist(TDK, q) for q in QM.values()) / 1000)} m, lên bằng lối mái ở thang 1 (AI-05 đề xuất)."]):
    chu((X2, y - 400 * i), t, 2.1, "trai")
print("đáy bảng DI-SD", y - 1300)
h.ten_hinh((52000, y - 3600), lop=T)

# ================= DI-LD
g = b.hinh("DI-LD")
gc = lambda p_, t, cao=2, can="giua", goc=0: g.chu(T, p_, t, cao, can, goc)
gd = lambda x, y, t: g.chu(T, (x, y), t, 3, "trai")
gd(600, 29400, "1. MA TRẬN: TRẠNG THÁI THIẾT BỊ VÀ GIÂY KỂ TỪ TÍN HIỆU (dấu *: cặp AI-08 thêm; ô trống: không tác động)")
RA_ = ["Chuông, đèn chớp", "Truyền tin", "Đèn sự cố", "Khóa điện cửa", "Thang máy", "Thông gió, đ.hòa", "Màn ngăn khói", "Van khói T1", "Van khói T2",
       "Cửa chớp T1", "Cửa chớp T2", "Cửa chớp T3", "HK-1, HK-2", "HK-3 đến HK-6", "Bơm BC1", "Bơm BC2", "Bơm bù BB", "Máy phát"]
q12, q36 = f"CHẠY {T_MO}, {T_MO + NHIP}", f"CHẠY {T_MO} đến {T_MO + 3 * NHIP}"
CH = ["KÊU 0", "GỬI 0", "SÁNG 0", "MỞ 0", "VỀ T1 0", "TẮT 0"]
CHs = ["KÊU 0", "GỬI 0 *", "SÁNG 0", "MỞ 0 *", "VỀ T1 0 *", "TẮT 0 *"]
K0 = ["-"] * 4
MT = [["Khói T1 (101 đến 107)", *CH, "HẠ 0", "MỞ 0", "ĐÓNG", "MỞ 0", "-", "-", q12, "-", *K0],
      ["Khói T2 (101 đến 107)", *CH, "HẠ 0", "ĐÓNG", "MỞ 0", "MỞ 0", "MỞ 0", "-", q12, "-", *K0],
      ["Khói T3 (101 đến 107)", *CH, "HẠ 0", "ĐÓNG", "ĐÓNG", "MỞ 0", "-", "MỞ 0", "-", q36, *K0],
      ["Khói ở vòm kính", *CH, "HẠ 0", "GIỮ", "GIỮ", "MỞ 0", "-", "MỞ 0", "GIỮ", q36, *K0],
      ["Nhiệt; khói thang, giếng", *CH, *["-"] * 8, *K0],
      ["Nút ấn báo cháy (7 nút)", *CHs, *["-"] * 8, *K0],
      ["Nút ấn bơm (6 tủ họng)", *["-"] * 14, "CHẠY 0", "sau 10", "-", "-"],
      ["Tụt áp đường ống", *["-"] * 14, "CHẠY ≤ 5", "sau 10", "CHẠY 0", "-"],
      ["Mất điện lưới", "GIỮ, ắc quy", "GIỮ, ắc quy", "SÁNG 0", "MỞ 0", "VỀ TẦNG GẦN *", "-", *["GIỮ, pin"] * 6, "CHẠY LẠI *", "CHẠY LẠI *", f"CÓ ĐIỆN {T_ATS} *", f"CÓ ĐIỆN {T_ATS} *", f"CÓ ĐIỆN {T_ATS}", f"CHẠY ≤ {T_MP}"],
      ["Tay, tại quầy trực", "CHỌN", "CHỌN", "-", "MỞ", "VỀ T1", "TẮT", "HẠ", *["CHỌN"] * 7, "CHẠY *", "CHẠY *", "-", "CHẠY"],
      ["Khi mất lệnh, mất cả hai nguồn", "ắc quy", "ắc quy", "pin 2 h", "mở", "pin, mở cửa", "tắt", *["pin"] * 6, "dừng", "dừng", "dừng", "dừng", "dừng", "-"]]
COTM = [52] + [33] * 18
g.bang(TB, (600, 29100), COTM, [["Tín hiệu vào", *RA_], *[["" if o == "-" else o for o in r] for r in MT]], 6.8, 2, T)
y = 29100 - 680 * (len(MT) + 1) - 450
for i, t in enumerate([f"Chạy quạt khói: màn đã hạ, van nhánh đã mở, mỗi tầng phải mở thiếu không quá 1 cụm cửa chớp. Sau {T_MO} s còn thiếu đúng 1 cụm: vẫn chạy, báo lỗi về quầy trực. Thiếu hơn, hoặc màn chưa hạ: chưa tự chạy, người trực chạy tay.",
                       "Van của một nhánh kẹt: chỉ dừng quạt của nhánh đó (HK-1 nhánh Tây, HK-2 nhánh Đông), quạt kia vẫn chạy. Tầng báo trước giữ quyền chọn van. Có lệnh bơm khi quạt đang khởi động: bơm chạy ngay, không chờ.",
                       "Hai loại nút ấn là hai mạch riêng: nút ấn báo cháy không chạy bơm, không chạy quạt khói; nút ấn bơm ở tủ họng đi thẳng về tủ bơm. Bơm chính chỉ dừng bằng tay tại trạm."]):
    gc((600, y - 420 * i), t, 2.1, "trai")
y -= 420 * 3 + 450
Y_DUOI = y

# ---- cặp
LD = [("báo cháy", "loa, chuông, đèn", "AI-01, AI-02"), ("báo cháy", "truyền tin báo cháy", "AI-01"), ("báo cháy", "thang máy", "AI-01, AI-02"), ("báo cháy", "cửa từ, khóa điện", "AI-02"),
      ("báo cháy", "thông gió, điều hòa", "AI-01, AI-06"), ("báo cháy", "quạt hút khói", "AI-01, AI-06"), ("báo cháy", "van ngăn cháy", "AI-01, AI-06"), ("báo cháy", "màn ngăn khói", "AI-01, 05, 06"),
      ("báo cháy", "cửa cấp bù tự nhiên", "AI-01, 06, 09"), ("nút ấn", "loa, chuông, đèn", "AI-01"), ("nút ấn", "truyền tin báo cháy", "thêm"), ("nút ấn", "cửa từ, khóa điện", "thêm"),
      ("nút ấn", "thang máy", "thêm"), ("nút ấn", "thông gió, điều hòa", "thêm"), ("nút ấn", "bơm chữa cháy", "AI-03 (nút ở tủ họng)"), ("tụt áp đường ống", "bơm chữa cháy", "AI-03"),
      ("mất điện lưới", "máy phát", "AI-04"), ("mất điện lưới", "cửa từ, khóa điện", "AI-02"), ("mất điện lưới", "loa, chuông, đèn", "AI-02"), ("mất điện lưới", "thang máy", "thêm"),
      ("mất điện lưới", "bơm chữa cháy", "thêm"), ("mất điện lưới", "quạt hút khói", "thêm")]
gd(600, y, f"2. CẶP LIÊN ĐỘNG: {len(LD)} CẶP, {sum(c == 'thêm' for *_, c in LD)} CẶP THÊM")
g.bang(TB, (600, y - 300), [36, 44, 46], [["Vào", "Ra", "Hệ yêu cầu"], *[list(c) for c in LD]], 5.5, 2, T)
print("đáy cặp", y - 300 - 550 * (len(LD) + 1))

# ---- xung đột
X3 = 14000
gd(X3, y, "3. CHỖ VƯỚNG GIỮA CÁC HỆ VÀ CÁCH XỬ LÝ")
XD_ = [["Chỗ vướng", "Cách xử lý trong sơ đồ này", "Báo"],
       ["AI-06, AI-01 đòi đủ cửa chớp mở; kẹt 1 cụm là mất hút khói", "Thiếu không quá 1 cụm mỗi tầng thì vẫn chạy, báo lỗi (AI-09 đã tính đạt)", "01, 06"],
       ["Một từ “nút ấn” cho hai loại nút", "Tách hai hàng, hai mạch; nút báo cháy không chạy bơm, không chạy quạt", "01, 03"],
       ["BC1 chạy mà không lên áp: BC2 chạy thêm, BC1 chưa dừng", "Tính máy phát, cáp với cả hai bơm: cộng thêm 4 kW", "04"],
       ["Đèn sự cố lấy điện máy phát: tưởng còn lưới, không sáng", "Dò điện ở lộ chiếu sáng thường của từng khu; mất lộ đó là sáng", "02"],
       ["Chưa có mô-đun mở khóa điện cửa, bật đèn sự cố", "Thêm 2 ngõ ra mỗi tầng; khóa mất điện là mở, cửa buồng thang vẫn tự đóng", "01, 02"],
       [f"Cơ cấu 24 V cách tủ trên mái {L_24M} m, sụt áp {vn(dU24M)} đến {vn(dU24N)} %", "Hộp nguồn 24 V có pin ở mỗi tầng", "06, 09"],
       ["Cháy ngay sảnh thang máy tầng 1 mà thang về tầng 1", "Khói 107 tầng 1: cho thang dừng tầng 2; mô-đun thang máy thêm 1 ngõ ra", "01, 02"],
       ["Màn ngăn khói kẹt thì quạt không tự chạy", "Giữ theo AI-06, người trực chạy tay; chờ quyết", "06"],
       ["Máy phát và tủ tổng chung một phòng", "Nới nhà, vách EI 60 giữa hai bên; chờ quyết", "05"]]
g.bang(TB, (X3, y - 300), [88, 112, 20], XD_, 6.2, 2, T)
y3 = y - 300 - 620 * len(XD_) - 750

# ---- trình tự
gd(X3, y3, "4. TRÌNH TỰ KHI LƯỚI MẤT ĐÚNG LÚC BÁO CHÁY, HAI CỤM QUẠT CÙNG CẦN CHẠY (giây)")
TS = lambda s: X3 + 4600 + 125 * s
HANG = [("Màn, van, cửa chớp (pin)", [(0, T_MO)]), ("Máy phát lên nguồn", [(0, T_MP)]), ("ATS chuyển", [(T_MP, T_ATS)]),
        ("Bơm BC1", [(T_BOM, 130)]), ("BC2, nếu BC1 không lên áp", [(T_BC2, 130)]), *[(n, [(t, 130)]) for n, t in GIO.items()]]
g.net(KT, (TS(0), y3 - 700), (TS(130), y3 - 700))
for s in range(0, 131, 10):
    g.net(KT, (TS(s), y3 - 700), (TS(s), y3 - 600))
    g.chu(KT, (TS(s), y3 - 430), str(s), 2)
for i, (n, ds) in enumerate(HANG):
    yy = y3 - 1000 - 430 * i
    gc((X3 + 4400, yy), n, 2, "phai")
    for a, c in ds:
        g.hcn(E_, TS(a), yy - 130, TS(c), yy + 130)
yy = y3 - 1000 - 430 * len(HANG)
gc((X3, yy), f"Bơm có điện sau {T_ATS} s, chạy sau {T_BOM} s (giới hạn 180 s). Quạt cuối chạy lúc {max(GIO.values())} s. Lưới mất giữa chừng: bơm chạy lại trước,", 2, "trai")
gc((X3, yy - 380), f"rồi từng quạt cách nhau {NHIP} s; khoảng trống lâu nhất {T_ATS + NHIP * 5} s.", 2, "trai")
print("đáy trình tự", yy - 380)

# ---- yêu cầu chính
X4 = 36600
gd(X4, y, "5. YÊU CẦU CHÍNH")
dat = lambda v: "Chờ gốc" if v is None else "Đạt" if v else "KHÔNG"
D_MP = P1 <= .9 * P_MP and KD["HK-1, HK-2"][1] <= S_MP
B5 = [["Mục", "Cần", "Thiết kế", "Kết luận", "Căn cứ"],
      ["Hai nguồn độc lập", "Lưới + máy phát", "3 ATS đặt tại tủ tải; cáp lên mái đi 2 trục riêng", dat(True), "QCVN 06 3.1.10"],
      ["Hai nguồn cho bơm", "2 nguồn", "ATS-B trong nhà bơm, lộ riêng cho BC1, BC2", dat(True), "QCVN 10 H.3.2"],
      ["Công suất máy phát", f"{vn(P1)} kW; khởi động {vn(KD['HK-1, HK-2'][1], 0)} kVA", f"{P_MP} kW; {S_MP} kVA", dat(D_MP), "QCVN 06 3.1.10"],
      ["Bơm chạy kịp", "≤ 180 s", f"{T_BOM} s khi mất lưới; BC2 {T_BC2} s", dat(T_BC2 <= 180), "QCVN 06 5.3.2"],
      ["Thời gian cấp điện", "≥ 1 h", f"Thùng dầu {THUNG} L chạy {vn(t_thung)} h đủ tải", dat(t_thung >= T_CAN), "QCVN 10 H.2.9"],
      ["Cáp lực chịu lửa", "120 min (áp cho chắc)", "Cáp chịu lửa 120 min cho mọi mạch lực PCCC", dat(True), "QCVN 06 A.2.28.8"],
      ["Cáp điều khiển", "≥ 30 min", "Dây lệnh, phản hồi chịu lửa ≥ 30 min, máng riêng", dat(True), "TCVN 7568-14 5.14.6, 5.14.7"],
      ["Tắt thông gió chung", "Tắt khi hút khói", "Tắt ngay theo mọi tín hiệu báo cháy", dat(True), "QCVN 06 D.1.4"],
      ["Hút khói chắc chắn chạy", "Hỏng một cơ cấu vẫn chạy", "Thiếu 1 cụm cửa chớp mỗi tầng, hỏng 1 van nhánh: vẫn chạy", dat(True), "QCVN 06 D.1.3"],
      ["Cấp bù đi cùng hút khói", "Cùng một lệnh", "Cửa chớp mở trước, quạt chạy sau", dat(True), "QCVN 06 D.1.6"],
      ["Khóa điện cửa thoát nạn", "Tự mở", "Mở khi báo cháy, khi mất điện", dat(True), "QCVN 06 3.2.11"],
      ["Dòng cho phép của cáp", "I ≤ aptomat ≤ Iz", "Mọi mạch thỏa theo trị số nhớ" if cap_dat else "Có mạch không thỏa", dat(None), "IEC 60364-5-52"],
      ["Sụt áp", "Chạy ≤ 5 %, khởi động ≤ 15 %", f"Lớn nhất {vn(U_max)} %; khởi động {vn(U_kd)} %", dat(None), "IEC 60364-5-52"]]
g.bang(TB, (X4, y - 300), [50, 64, 104, 22, 50], B5, 6.3, 2, T)
gc((X4, y - 300 - 630 * len(B5) - 350), "Chờ gốc: kho chưa có IEC 60364-5-52. Hai trị số “áp cho chắc”, khóa điện: điều gốc viết cho nhà cao hơn nhà này.", 2, "trai")

# ================= khai
yc = lambda muc, cc, tr, can, tk, dat: {"muc": muc, "can_cu": cc, "trich": tr, "yeu_cau": can, "thiet_ke": tk, "dat": dat}
GOC = "chưa có bản gốc"
Y = [yc("Hai nguồn cho mọi thiết bị PCCC", V06 + "3.1.10", "phải được cấp điện ưu tiên từ hai nguồn độc lập (một nguồn điện lưới và một nguồn máy phát điện dự phòng)", "lưới + máy phát",
        "lưới lấy trước aptomat tổng + máy phát; 3 ATS đặt tại tủ bơm, tủ quạt khói, tủ trực; cáp lưới và cáp máy phát lên mái đi hai trục riêng", len(COT) == 3),
     yc("Hai nguồn cho bơm", V10 + "H.3.2", "Các máy bơm chữa cháy sử dụng động cơ điện phải được kết nối với hai nguồn điện độc lập", "2 nguồn", "ATS-B trong nhà bơm, lộ riêng cho BC1, BC2", True),
     yc("Công suất máy phát", V06 + "3.1.10", "Các thiết bị điện của hệ thống bảo vệ chống cháy của nhà phải được cấp điện", f"{vn(P1)} kW, {vn(S1)} kVA; lúc khởi động {vn(KD['HK-1, HK-2'][1], 0)} kVA",
        f"{P_MP} kW, {S_MP} kVA", D_MP),
     yc("Bơm chạy kịp", V06 + "5.3.2", "không chậm quá 3 phút kể từ khi có tín hiệu báo cháy", "≤ 180 s", f"{T_BOM} s khi mất lưới; BC2 {T_BC2} s; bơm chạy theo tụt áp, nút ấn tủ họng, tay tại quầy trực", T_BC2 <= 180),
     yc("Thời gian cấp điện", V10 + "H.2.9", "thời gian làm việc của họng nước là 1 h", "≥ 1 h (bơm; quạt khói AI-06 cũng cần 60 min)", f"thùng {THUNG} L chạy {vn(t_thung)} h đủ tải", t_thung >= T_CAN),
     yc("Cáp lực chịu lửa", V06 + "A.2.28.8", "điện và cáp điện có lớp khoáng hoặc dây điện và cáp điện khác có giới hạn chịu lửa không thấp hơn 120 phút",
        "120 min (điều này viết cho nhà trên 50 m, áp cho chắc; AI-06 cần ≥ 60 min)", "cáp chịu lửa 120 min cho mọi mạch lực PCCC", True),
     yc("Cáp điều khiển", V75 + "5.14.6", "Cáp tín hiệu điều khiển thiết bị ngoại vi", "chịu lửa ≥ 30 min", "dây lệnh, dây phản hồi tới tủ bơm, tủ quạt khói, hộp 24 V: chịu lửa ≥ 30 min", True),
     yc("Tách cáp lực và dây tín hiệu", V75 + "5.14.7", "với đường dây có điện áp khác trên 110 V trong cùng một đường ống, một hộp, một bó", "không đi chung", "máng riêng", True),
     yc("Lỗ xuyên cáp", V06 + "4.12", "phải được chèn bịt hoặc xử lý thích hợp để không làm giảm các chỉ tiêu kỹ thuật về cháy", "giữ nguyên EI", "chèn bịt theo NC-BANG; không đi cáp hở trong buồng thang", True),
     yc("Nguồn tủ báo cháy", V75 + "5.13", "phải có hai nguồn điện độc lập: Một nguồn 220 V xoay chiều và một nguồn là ắc quy dự phòng", "220 V + ắc quy", "lộ riêng từ ATS-T + ắc quy của AI-01", True),
     yc("Tắt thông gió khi hút khói", V06 + "D.1.4", "phải tắt các hệ thống thông gió, điều hòa không khí chung", "tắt", "mọi tín hiệu báo cháy, nút ấn báo cháy: tắt ngay", ("báo cháy", "thông gió, điều hòa", "AI-01, AI-06") in LD),
     yc("Hút khói chắc chắn chạy", V06 + "D.1.3", "phải luôn bảo đảm hoạt động đúng thiết kế khi có cháy", "một cơ cấu hỏng không làm mất cả hệ", f"thiếu 1 cụm cửa chớp mỗi tầng, hoặc hỏng 1 van nhánh: vẫn chạy; quạt cuối lúc {max(GIO.values())} s", True),
     yc("Cấp bù đi cùng hút khói", V06 + "D.1.6", "chỉ được dùng phối hợp với hệ thống hút xả khói", "hai hệ cùng lệnh", "cửa chớp mở trước, quạt chạy sau, cùng một tín hiệu", True),
     yc("Khóa điện trên cửa thoát nạn", V06 + "3.2.11", "Tất cả các khóa điện lắp trên cửa phải tự động mở khi hệ thống báo cháy tự động", "tự mở khi báo cháy, mất điện (viết cho thang từ 4 tầng, áp cho chắc)", "mở ngay; khóa kiểu mất điện là mở", True),
     yc("Dòng cho phép của cáp", "IEC 60364-5-52", GOC, "I ≤ aptomat ≤ Iz", "mọi mạch thỏa; Iz là trị số nhớ" if cap_dat else "có mạch không thỏa", None),
     yc("Sụt áp", "IEC 60364-5-52", GOC, "chạy ≤ 5 %, khởi động ≤ 15 %", f"lớn nhất {vn(U_max)} %; khởi động {vn(U_kd)} %; mạch 24 V {vn(dU24)} %", None)]
b.khai("dien", Y,
       thong_so={"P_kW": round(P_dat, 2), "P_cac_he_kW": round(P_he, 2), "P_tu_nguon_kW": round(P1, 1), "S_kVA": round(S1, 1), "S_khoi_dong_kVA": round(KD["HK-1, HK-2"][1]), "may_phat_kVA": S_MP,
                 "dau_L": THUNG, "chay_h": round(t_thung, 1), "ATS": 3, "I_khoi_dong_bom_A": round(7 * I["BC1 bơm chính"]), "lien_dong": [[a, c] for a, c, _ in LD]},
       giao={},
       can_quyet=[
           f"Nhà máy phát 4,0 × 3,3 m: máy {S_MP} kVA (khoảng 2,4 × 1,05 m) cùng tủ tổng không đủ lối đi, và cháy máy thì mất luôn cả lưới. (a) Nới về phía Tây {vn(NOI / 1000)} m, ngăn vách EI 60 giữa máy và tủ: đang vẽ, cần duyệt; (b) giữ nhà, đưa tủ tổng ra chỗ khác.",
           "Cửa chớp kẹt: đang lập trình cho quạt khói vẫn chạy khi thiếu tối đa 1 cụm mỗi tầng (AI-09 đã tính đạt). Chọn đòi đủ cửa như AI-06, AI-01 đang ghi thì một cơ cấu hỏng làm mất cả hệ hút khói.",
           "Màn ngăn khói kẹt: (a) quạt không tự chạy, người trực chạy tay, đang lấy theo AI-06; (b) sau 60 s vẫn tự chạy và báo lỗi, ít lệ thuộc người hơn. AI-06 cần tính khói tràn qua ô thông tầng rồi mới chọn được (b).",
           f"Cả hai cụm quạt khói cùng chạy chiếm {vn(75.5 / P_dat * 100, 0)} % tải. Chỉ cho một cụm chạy thì máy phát xuống khoảng 100 kVA, nhưng cháy lan sang tầng khác không hút được. Đang giữ cả hai.",
           "Báo cháy không tự chạy bơm: bơm chạy theo tụt áp, nút ấn tủ họng, hoặc nút từ xa tại quầy trực (AI-04 cần thêm đầu dây). Cơ quan thẩm duyệt hiểu 5.3.2 là phải tự chạy theo báo cháy thì thêm cặp báo cháy - bơm, và phải có đường xả nhỏ cho bơm chạy khi khóa van.",
           "Thang máy không lấy điện máy phát: cần bộ cứu hộ dùng pin đưa về tầng gần nhất và mở cửa khi mất điện. Khói ở sảnh thang máy tầng 1 thì nên cho thang dừng tầng 2.",
           "Quầy thủ thư làm nơi trực: khung đã chốt. Nếu thư viện bị xếp vào công trình tập trung đông người của 6.17.1 QCVN 06 thì phải có phòng trực riêng ≥ 6 m², ngăn cháy loại 1 (6.17.2); tủ trực và dây về quầy phải dời theo.",
           "Tủ quạt khói trên mái: rẻ, gần tải nhưng chịu mưa nắng, người trực phải lên mái khi cần thao tác tại chỗ. Phương án khác: phòng kỹ thuật EI 60 ở tầng 3, mất khoảng 4 m².",
           "Chưa có số liệu lưới điện (máy biến áp, dòng ngắn mạch), đất, máy phát và động cơ thật: hiệu suất, cosφ, điện kháng, suất tiêu hao dầu đang giả định; phải tính lại khi chọn máy. Cần bản gốc IEC 60364-5-52 hoặc TCVN tương ứng."])
g.ten_hinh((53500, 1700), lop=T)
