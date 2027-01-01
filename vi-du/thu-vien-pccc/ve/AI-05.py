"""AI-05: ngăn cháy, khoang cháy, đường xe chữa cháy. Hình NC-T1, NC-BANG, NC-TMB. Mọi kích thước lấy từ khung rồi tính."""
import math
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

so = lambda v, n=2: f"{v:.{n}f}".replace(".", ",")
ng = lambda v: f"{v:,.0f}".replace(",", " ")
dv = lambda x: {True: "ĐẠT", False: "KHÔNG", None: "CHƯA RÕ"}[x]
CT = k.d["pccc"]["cong_trinh"]
QC = "QCVN 06:2022/BXD "
T, C, Z, D, TB = "F-TEXT", "F-COMP", "F-ZONE", "F-DIMS", "F-TABL"
DO, CAM = "#ff3b3b", "#ffb020"
X0, Y0, X1, Y1 = k.bien("T1")
R = 110                                                     # nửa bề dày tường
N_X0, N_Y0, N_X1, N_Y1 = X0 - R, Y0 - R, X1 + R, Y1 + R      # mặt ngoài tường
CUA = k.cua("T1")
PH = {q["ma"]: q for q in k.phong("T1")}
O = k.o_trong("T2")[0]
TAM, RO = (O.centroid.x, O.centroid.y), (O.bounds[2] - O.bounds[0]) / 2
RM, H_MK = 300, 1600   # màn ngăn khói: cách mép ô, cao khi hạ, theo ve/AI-06.py
SANH, LAM = k.d["chung"]["mai_sanh"], k.d["chung"]["lam"]

# ================= 1. Khoang cháy
H_PC, TANG_, NGUOI = CT["chieu_cao_pccc_m"], CT["so_tang"], sum(CT["so_nguoi"][t] for t in k.tang)
S_TUONG = (X1 - X0 - 2 * R) * (Y1 - Y0 - 2 * R) / 1e6          # H.6.2: theo chu vi bên trong tường bao
S_THANG = PH["108"]["dt"] + PH["111"]["dt"]
S_SANH = (SANH["x"][1] - SANH["x"][0]) * SANH["vuon"] / 1e6    # mái che gắn với nhà phải cộng
S_KC = TANG_ * (S_TUONG - S_THANG) + S_SANH                     # không trừ ô thông tầng
S_MAX = TANG_ * S_TUONG + S_SANH                                # kể cả buồng thang
S_CP = 4000                                                    # Bảng H.2, bậc II, S0, 3 tầng
print("khoang cháy", round(S_TUONG, 1), round(S_THANG, 1), S_SANH, round(S_KC, 1), round(S_MAX, 1), "| người", NGUOI)

# ================= 2. Tường, vách ngăn cháy lấy đúng theo tường của khung
TL = k.tuong_lien("T1")
xA, xL0, xG, xL1, yC, yG = 4000, 38000, 40250, 42500, 16000, 21000
TR = Y1 - R                                                 # mặt trong tường Bắc
V90 = [(N_X0, yC - R, xA + R, yC + R), (xA - R, yC - R, xA + R, TR), (xL1 - R, yC - R, xL1 + R, TR), (xL1 - R, yC - R, N_X1, yC + R)]   # W5, W6, W12, W9
V45 = [(xL0 - R, yG - R, xL0 + R, TR), (xL0 - R, yG - R, xL1 - R, yG + R), (xG - R, yG - R, xG + R, TR)]                                # W11, W13, W14
g90 = TL.intersection(unary_union([box(*v) for v in V90]))
g45 = TL.intersection(unary_union([box(*v) for v in V45])).difference(g90)
tam = lambda c: ((c["a"][0] + c["b"][0]) / 2, (c["a"][1] + c["b"][1]) / 2)
loc = lambda ma: sorted((c for c in CUA if c["ma"] == ma), key=lambda c: tam(c)[0])
D2, TM = loc("D2"), loc("TM")
CAO = (k.tang["T1"]["cao"] - k.tang["T1"]["san_day"]) / 1000   # tường tới mặt dưới sàn
LO = [c["rong"] * c["cao"] / 1e6 / (dai / 1000 * CAO) * 100 for c, dai in zip(D2, (xA - X0 - 2 * R, TR - yC - R))]


def dai_dac(truc, c, v, tang):
    """Dải tường ngoài không lỗ quanh điểm v (truc 0: dọc x, 1: dọc y; c: tọa độ tim tường)."""
    ds = [sorted((q["a"][truc], q["b"][truc])) for q in k.cua(tang) if all(abs(q[e][1 - truc] - c) < 1 for e in "ab")]
    return max([q for _, q in ds if q <= v], default=(X0, Y0)[truc]), min([q for q, _ in ds if q >= v], default=(X1, Y1)[truc])


NUT = {"W5": (1, X0, yC), "W6": (0, Y1, xA), "W11": (0, Y1, xL0), "W12": (0, Y1, xL1), "W9": (1, X1, yC)}
DAI = {n: dai_dac(*v, "T1") for n, v in NUT.items()}
DAI_MIN = min((q[1] - q[0]) / 1000 for t in k.tang for q in (dai_dac(*v, t) for v in NUT.values()))
print("dải tường ngoài", DAI, "nhỏ nhất", DAI_MIN, "| lỗ/tường %", [round(v, 1) for v in LO])

# ================= 3. Tổng mặt bằng
KD = Polygon(CT["khu_dat"]["bien"])
KX0, KY0, KX1, KY1 = KD.bounds
DUONG = (-27000, -20000)              # khung: khu_dat.duong
XE, CACH = 4000, 5000                 # đường nội bộ rộng; mép trong cách tường ở Nam, Đông, Tây
NHA_BEN = 70000
NB, MP = Polygon(CT["nha_bom"]["bien"]).bounds, Polygon(CT["may_phat"]["bien"]).bounds
YB0 = int(CT["khu_dat"]["duong"].split("mép trong tại y=")[1].split(".")[0])
VONG = box(N_X0 - CACH, N_Y0 - CACH, N_X1 + CACH, YB0)                     # mép trong đường nội bộ
NGOAI = box(*[v + d * XE for v, d in zip(VONG.bounds, (-1, -1, 1, 1))])    # mép ngoài
(TX0, TY0, TX1, _), (AX0, AY0, AX1, AY1) = VONG.bounds, NGOAI.bounds
VUONG = NGOAI.difference(VONG).intersection(unary_union([box(*NB), box(*MP), box(N_X0, N_Y0 - SANH["vuon"], N_X1, N_Y1)])).area
TIEP, TRU = (-260, 14500), (31200, -750)                                   # theo ve/AI-03.py
KC = {"ben": (NHA_BEN - N_X1) / 1000, "phu": (min(NB[1], MP[1]) - N_Y1) / 1000, "bm": (NB[0] - MP[2]) / 1000}
RG = {"dong": (KX1 - N_X1 - LAM["sau"]) / 1000, "tay": (N_X0 - KX0) / 1000, "bac": (KY1 - N_Y1) / 1000, "nam": (N_Y0 - LAM["sau"] - KY0) / 1000,
      "phu_bac": (KY1 - NB[3]) / 1000, "bom_dong": (KX1 - NB[2]) / 1000}
RG_TV = min(RG[n] for n in ("dong", "tay", "bac", "nam"))
XA_THANG = (N_Y1 - DUONG[1]) / 1000                                        # chiếu bằng, chỉ kể đường khu vực
r = p.duong_di("T1", [tam(c) for c in loc("D1")])
XA_VOI, D_XA = max(r.xa_nhat(q["long"]) for q in PH.values())
XA_VOI += (Y0 - DUONG[1]) / 1000
MAI = (k.cao_mai() + k.mai["tuong_chan"] - CT["nha_bom"]["cot_san"]) / 1000   # nền ngoài -450
print("khoảng cách", KC, RG, "| đường vướng m²", VUONG / 1e6, "| tiếp cận", XA_THANG, XA_VOI, D_XA, "| mép ngoài", NGOAI.bounds, "| đỉnh tường chắn", MAI)

# ================= NC-T1
h = b.hinh("NC-T1")
b.tao_khoi("cua-nc", [("n", [(-230, 0), (0, 230), (230, 0), (0, -230)], True), ("n", [(-115, 0), (115, 0)], False)])
b.tao_khoi("bit-lo", [("n", [(-150, -130), (150, -130), (0, 170)], True), ("c", (0, -30), 45)])
for g, mau in ((g90, DO), (g45, CAM)):
    for q in getattr(g, "geoms", [g]):
        if q.area > 1:
            h.to(C, list(q.exterior.coords)[:-1], "SOLID", mau)
    h.da_giac(C, g)
# biên khoang cháy, gồm mái sảnh; ô thông tầng và màn ngăn khói
m, sx0, sx1, sy = 450, *SANH["x"], Y0 - SANH["vuon"]
h.net(Z, [(N_X0 - m, N_Y0 - m), (sx0 - m, N_Y0 - m), (sx0 - m, sy - m), (sx1 + m, sy - m), (sx1 + m, N_Y0 - m), (N_X1 + m, N_Y0 - m), (N_X1 + m, N_Y1 + m), (N_X0 - m, N_Y1 + m)], kin=True)
h.tron(Z, TAM, RO)
h.tron(C, TAM, RO + RM)
chu = lambda q, t, c=2.2, can="trai", goc=0: h.chu(T, q, t, c, can, goc)
for i, t in enumerate(("Ô THÔNG TẦNG", f"D{2 * RO:.0f} ở sàn T2, T3", "quanh mép: màn ngăn", "khói tự hạ E 45")):
    chu((TAM[0], TAM[1] + 750 - 480 * i), t, 2, "giua")
chu((24000, 7000), f"KHOANG CHÁY KC1 = T1 + T2 + T3: {ng(S_KC)} / {ng(S_CP)} m²", 3, "giua")
CN = [("CN1", D2[0], "EI 60", (0, -700)), ("CN2", D2[1], "EI 60", (-700, 0)), ("CN3", TM[0], "E 30", (0, -600)), ("CN4", TM[1], "E 30", (0, -600))]
for ten, c, gh, (dx, dy) in CN:
    x, y = tam(c)[0] + dx, tam(c)[1] + dy
    h.khoi(C, "cua-nc", (x, y))
    if dy:
        chu((x, y - 430), f"{ten} {gh}", 2, "giua")
    else:
        chu((x, y - 430), ten, 2, "giua")
        chu((x, y - 830), gh, 2, "giua")
# lỗ xuyên ở tầng 1: giao điểm tuyến dây của AI-01, ống của AI-03 với tường ngăn cháy; trục đứng qua sàn
CAP = [(2000, yC), (2900, yC), (xA, 17400), (xA, 16400), (xL1, 17230), (xL1, 16360), (44000, yC)]
DUNG = [(5125, 16240), (39640, 15700), (16000, 15400)]
for q in CAP + DUNG:
    h.khoi(T, "bit-lo", q, ty_le=.8)


def nhom(x, y, dau, dong, can="trai"):
    h.net(T, dau)
    for i, t in enumerate(dong):
        chu((x, y - 480 * i), t, 2.5 if i == 0 else 2.2, can)


nhom(-1700, 23000, [(xA - R, 22700), (-1500, 22700)], ["BUỒNG THANG 1", "tường W5, W6: REI 90", "gạch đặc 190, trát hai mặt", "CN1: EI 60, tự đóng", "D3 ra ngoài: không cần EI"], "phai")
nhom(N_X1 + 1700, 23200, [(xL1 + R, 22900), (N_X1 + 1500, 22900)], ["BUỒNG THANG 2", "tường W9, W12: REI 90", "gạch đặc 190, trát hai mặt", "CN2: EI 60, tự đóng"])
nhom(40400, 27900, [(41375, yG + R), (41375, 26300)], ["GIẾNG THANG MÁY", "vách W11, W13, W14: EI 45, gạch đặc 190", "cửa tầng CN3, CN4: E 30"])
# dải tường ngoài tại chỗ vách ngăn gặp tường ngoài (4.32.1)
for n in ("W6", "W11"):
    h.kt_ngang(DAI[n], N_Y1 + 1000, N_Y1, lop=D)
for n, x, d in (("W5", N_X0, -1), ("W9", N_X1, 1)):
    h.kt_dung(DAI[n], x + d * 1000, x, lop=D)
chu((5900, 26200), f"Dải tường ngoài đặc tại chỗ vách gặp tường ngoài ≥ 1 m (4.32.1); hẹp nhất {so(DAI_MIN)} m", 2.2)
# lam gỗ
for a, c in ((X0, LAM["tru_x"][0]), (LAM["tru_x"][1], X1)):
    h.hcn(C, a, N_Y0 - LAM["sau"], c, N_Y0)
h.hcn(C, N_X1, Y0, N_X1 + LAM["sau"], Y1)
nhom(N_X1 + 1700, 6400, [(N_X1 + 100, 5600), (N_X1 + 1500, 6300)], ["LAM GỖ mặt Nam, Đông", "cháy được, chạy suốt 3 tầng", "S0 cần tường ngoài K0", "→ đổi lam nhôm hoặc thép"])
# bảng dưới
yb = -7200
h.bang(TB, (-8600, yb), [66, 42, 66, 24], [
    ["YÊU CẦU CHÍNH (QCVN 06)", "CẦN", "THIẾT KẾ", "KẾT LUẬN"],
    ["Số tầng, cao PCCC (H.7, H.2.12.10)", "≤ 3 tầng, ≤ 28 m", f"{TANG_} tầng, {so(H_PC)} m", dv(TANG_ <= 3 and H_PC <= 28)],
    ["Sức chứa cả nhà (Bảng H.7)", "≤ 800 chỗ", f"{NGUOI} người", dv(NGUOI <= 800)],
    ["Khoang cháy KC1 (Bảng H.2, H.6.2)", f"≤ {ng(S_CP)} m²", f"{ng(S_KC)}; kể cả thang {ng(S_MAX)} m²", dv(S_MAX <= S_CP)],
    ["Tường buồng thang (Bảng 4)", "REI 90", "gạch đặc 190: REI 120", "ĐẠT"],
    ["Cửa buồng thang (3.2.11)", "loại 1: EI 60", "EI 60 tự đóng, kín khe", "ĐẠT"],
    ["Giếng thang máy (4.23, Bảng 2)", "EI 45; cửa E 30", "EI 180; cửa E 30", "ĐẠT"],
    ["Lỗ cửa / tường ngăn cháy (4.19)", "≤ 25 %", f"{so(max(LO), 1)} %", dv(max(LO) <= 25)],
    ["Tường ngoài từ phía ngoài (Bảng 5)", "K0", "lam gỗ", "KHÔNG"]], lop_chu=T)
xl, yl = 12600, yb - 350
o_mau = lambda mau: lambda q: h.to(C, [(q[0] - 400, q[1] - 110), (q[0] + 400, q[1] - 110), (q[0] + 400, q[1] + 110), (q[0] - 400, q[1] + 110)], "SOLID", mau)
chu((xl, yl), "CHÚ THÍCH", 2.8)
for i, (lenh, t) in enumerate((
        (o_mau(DO), "Tường REI 90, liên tục từ sàn tầng 1 tới sàn mái"), (o_mau(CAM), "Vách ngăn cháy loại 1, EI 45"),
        (lambda q: h.khoi(C, "cua-nc", q, chu_thich=True), f"Cửa ngăn cháy: {len(CN)} bộ/tầng, cả nhà {len(CN) * TANG_}"),
        (lambda q: h.khoi(T, "bit-lo", q, ty_le=.8, chu_thich=True), f"Lỗ xuyên phải bịt: {len(CAP)} qua tường, {len(DUNG)} trục qua sàn"),
        (lambda q: h.net(Z, (q[0] - 400, q[1]), (q[0] + 400, q[1])), "Biên khoang cháy KC1, gồm cả mái sảnh"))):
    lenh((xl + 400, yl - 850 - 720 * i))
    chu((xl + 1150, yl - 850 - 720 * i), t)
xg = 28500
chu((xg, yl), "GHI CHÚ", 2.8)
for i, t in enumerate((
        "1. Tầng 2, 3: tường, cửa ngăn cháy bố trí như tầng 1 (không có D1, D3).",
        "2. Ba tầng thông nhau, không ngăn EI 60 quanh ô thông tầng nên cộng diện tích (H.6.2).",
        "3. Gạch đặc đất sét nung hoặc gạch bê tông. Gạch rỗng tổ ong chỉ có EI 60: không dùng cho tường đỏ.",
        "4. Cửa CN1, CN2 luôn đóng bằng cơ cấu tự đóng, hai cánh đóng lần lượt; không chèn mở.",
        "5. Xây kín tới mặt dưới sàn, dầm; khe chèn vật liệu chịu lửa đúng EI của tường.",
        "6. Không đặt tủ điện, kho, ống khí cháy, cáp động lực hở trong buồng thang (3.4.5).",
        "7. WC là gian ẩm ướt, không bắt buộc ngăn cháy (4.5). Trong nhà không có kho, phòng điện, gian máy.",
        "8. Lỗ xuyên lấy theo tuyến của AI-01, AI-03; đổi tuyến thì cập nhật. Cách bịt: NC-BANG.")):
    chu((xg, yl - 850 - 560 * i), t)
h.ten_hinh((24000, -14300), lop=T)

# ================= NC-BANG
g = b.hinh("NC-BANG")
chu = lambda q, t, c=2.2, can="trai", goc=0: g.chu(T, q, t, c, can, goc)
ve_bang = lambda q, cot, dong: g.bang(TB, q, cot, dong, cao=6.6, cao_chu=2.1, lop_chu=T)
chu((800, 29200), "1. GIỚI HẠN CHỊU LỬA CẤU KIỆN, BẬC II, S0 (Bảng 4, Bảng 5)", 3)
ve_bang((800, 28600), [46, 36, 68, 62, 26, 76], [
    ["CẤU KIỆN", "CẦN", "CẤU TẠO TRONG KHUNG", "TRA PHỤ LỤC F", "KẾT LUẬN", "VIỆC PHẢI LÀM"],
    ["Cột", "R 90, K0", "BTCT 500x500", "F.5: cạnh ≥ 450 → R 240", "ĐẠT", "tính chịu lửa khung siêu tĩnh"],
    ["Dầm khung", "R 90, K0", "BTCT 300x700, bảo vệ 40 dọc trục", "F.3: R 90 cần bảo vệ ≥ 35", "CHƯA RÕ", "xem ghi chú 1"],
    ["Sàn tầng 2, 3", "REI 45, K0", "BTCT dày 150", "F.9: 125 và 20 → REI 120", "ĐẠT", "bịt mọi lỗ xuyên"],
    ["Sàn mái", "RE 15, K0", "BTCT dày 200", "F.9: trên REI 120", "ĐẠT", "-"],
    ["Tường buồng thang", "REI 90, K0", "gạch 190 trát hai mặt", "F.1 mục 3: 100 → REI 120", "ĐẠT", "ghi rõ gạch đặc"],
    ["Bản, chiếu thang", "không quy định", "khung chưa ghi", "Bảng 4, chú thích 8", "ĐẠT", "phải là vật liệu không cháy"],
    ["Vách giếng thang máy", "EI 45, K0", "gạch 190 trát hai mặt", "F.1 mục 3: 170 → EI 180", "ĐẠT", "ghi rõ gạch đặc"],
    ["Tường ngoài, mức E", "không quy định", "gạch 190, kính", "Bảng 4, chú thích 6; 4.33.4", "ĐẠT", "giữ dải đặc ≥ 1 m tại chỗ gặp vách"],
    ["Ốp ngoài tường", "K0", "lam gỗ 100x200 cách 600", "gỗ cháy được: không phải K0", "KHÔNG", "đổi sang nhôm, thép"],
    ["Khung vòm kính", "không quy định", "thép không bọc", "2.5.3.3: cửa lấy sáng mái", "ĐẠT", "kính có cốt gia cường, an toàn (4.35 f)"],
    ["Mái che sảnh", "không quy định", "thép không bọc, kính", "H.2.12.4: không khai thác", "ĐẠT", "không để đồ cháy được bên dưới"]])
y2 = 28600 - 12 * 660 - 900
chu((800, y2), "2. BỘ PHẬN NGĂN CHÁY VÀ CỬA, CẢ BA TẦNG", 3)
ve_bang((800, y2 - 600), [24, 64, 20, 114, 16, 76], [
    ["MÃ", "VỊ TRÍ", "CẦN", "CẤU TẠO, PHỤ KIỆN", "SỐ", "CĂN CỨ"],
    ["CN1", "Cửa D2 vào thang 1, 1400x2200", "EI 60", "thép hai cánh, tự đóng lần lượt, gioăng khói", f"{TANG_}", "3.2.11: loại 1, bậc I, II; 3.2.9"],
    ["CN2", "Cửa D2 vào thang 2, 1400x2200", "EI 60", "như CN1", f"{TANG_}", "3.2.11; 3.2.9"],
    ["CN3, CN4", "Cửa tầng thang máy, 1100x2100", "E 30", "cửa tầng có chứng nhận E 30", f"{2 * TANG_}", "4.23; Bảng 2 mục 3"],
    ["MK", "Quanh ô thông tầng, trần T1, T2", "E 45", f"màn tự hạ theo báo cháy, cao {so(H_MK / 1000)} m, dài {so(2 * math.pi * (RO + RM) / 1000, 1)} m", "2", "4.35 c); AI-06 tính lớp khói"],
    ["NP1", "Tường Đông nhà máy phát", "E 60", "gạch đặc 190, không cửa, không lỗ thông gió", "1", "Bảng E.3, E.4b"],
    ["NP2", "Tường Tây nhà bơm", "E 60", "gạch đặc 190, không cửa, không lỗ thông gió", "1", "Bảng E.3, E.4b"]])
y3 = y2 - 600 - 7 * 660 - 900
chu((800, y3), "3. LỖ XUYÊN, VAN, KHE (4.12, 4.18, 4.22): giữ nguyên EI của tường, sàn", 3)
ve_bang((800, y3 - 600), [76, 134, 104], [
    ["CHỖ XUYÊN", "CÁCH BỊT", "VỊ TRÍ"],
    ["Cáp báo cháy, loa, điện", "ống lót thép, nhồi bông khoáng, keo trương nở hai mặt", f"{len(CAP)} lỗ/tầng ở W5, W6, W9, W12; trục qua sàn"],
    ["Ống thép nước chữa cháy DN50 đến DN80", "ống lót, nhồi bông khoáng, keo chịu lửa hai mặt", "ống đứng Đ1, Đ2 qua sàn tầng 2, 3"],
    ["Ống nhựa cấp, thoát nước WC", "vòng quấn trương nở ở mặt dưới sàn", "hộp ống WC qua sàn tầng 2, 3"],
    ["Ống gió qua tường, sàn ngăn cháy", "van ngăn cháy tự đóng: EI 60 ở tường thang, EI 30 chỗ khác", "chưa có ống nào xuyên tường đỏ, cam"],
    ["Khe đầu tường, khuôn cửa", "chèn bông khoáng, trám keo chịu lửa; khuôn cửa chèn đầy vữa", "mọi tường đỏ, cam trên NC-T1"]])
# sơ đồ đứng khoang cháy
ox, oy, kx, kz = 34200, 15000, .58, .72
P = lambda x, z: (ox + 800 + x * kx, oy + z * kz)
chu((ox, 29200), "4. SƠ ĐỒ ĐỨNG KHOANG CHÁY", 3)
ZM = k.cao_mai()
cs = [v["cot_san"] for v in k.tang.values()] + [ZM]
for i, z in enumerate(cs):
    for dz in (0, -200 if i == 3 else -150):
        for a, c in ([(X0, X1)] if i == 0 else [(X0, TAM[0] - RO), (TAM[0] + RO, X1)]):
            g.net(T, P(a, z + dz), P(c, z + dz))
for x in (X0, X1):
    g.net(T, P(x, 0), P(x, ZM + k.mai["tuong_chan"]))
g.net(T, [P(TAM[0] + RO * math.cos(a * math.pi / 12), ZM + k.mai["vom"]["cao"] * math.sin(a * math.pi / 12)) for a in range(13)])
for x, mau in ((xA, DO), (xL1, DO), (xL0, CAM)):
    for z0, z1 in zip(cs, cs[1:]):
        g.to(C, [P(x - 200, z0), P(x + 200, z0), P(x + 200, z1 - 150), P(x - 200, z1 - 150)], "SOLID", mau)
for z in cs[1:3]:
    for d in (-1, 1):
        g.net(C, P(TAM[0] + d * (RO + RM), z - 150), P(TAM[0] + d * (RO + RM), z - 150 - H_MK))
g.hcn(Z, *P(xA + 700, 250), *P(xL0 - 700, ZM - 400))
for t, x in (("THANG 1", (X0 + xA) / 2), ("THANG MÁY", (xL0 + xL1) / 2), ("THANG 2", (xL1 + X1) / 2)):
    chu(P(x, 6300), t, 2, "giua", 90)
for i, t in enumerate(k.tang):
    chu(P(6500, cs[i] + 1900), f"{k.tang[t]['ten'].upper()}: {ng(S_TUONG - S_THANG)} m²", 2.2)
for z in cs:
    chu(P(X1 + 700, z), f"{z / 1000:+.3f}" if z else "±0.000", 2)
chu(P(30000, cs[1] + 1900), "MK, màn ngăn khói", 2)
g.net(T, P(29800, cs[1] + 1900), P(TAM[0] + RO + RM, cs[2] - 1000))
chu(P(TAM[0], 1500), "KC1", 2.8, "giua")
chu((ox, 14000), "5. DIỆN TÍCH KHOANG CHÁY KC1 (H.6.2)", 3)
ve_bang((ox, 13400), [130, 84, 84], [
    ["THÀNH PHẦN", "PHÉP TÍNH", "m²"],
    ["Một tầng, theo chu vi trong của tường bao", f"{so((X1 - X0 - 2 * R) / 1000)} x {so((Y1 - Y0 - 2 * R) / 1000)}", so(S_TUONG, 1)],
    ["Trừ hai buồng thang bộ", f"{so(PH['111']['dt'], 1)} + {so(PH['108']['dt'], 1)}", so(S_THANG, 1)],
    ["Ba tầng thông nhau, không trừ ô thông tầng", f"3 x {so(S_TUONG - S_THANG, 1)}", so(TANG_ * (S_TUONG - S_THANG), 1)],
    ["Cộng mái che sảnh gắn với nhà", f"{so((sx1 - sx0) / 1000, 0)} x {so(SANH['vuon'] / 1000, 0)}", so(S_SANH, 1)],
    ["KC1 so với Bảng H.2 (bậc II, S0, 3 tầng)", f"{ng(S_KC)} ≤ {ng(S_CP)}", f"ĐẠT, dư {ng(S_CP - S_KC)}"]])
chu((ox, 8500), "GHI CHÚ", 2.8)
for i, t in enumerate((
        "1. Dầm: nếu 40 mm đo tới tim thép thì bảo vệ tới mặt thép chỉ khoảng 30 mm (thép d20), Bảng F.3 cho R 60. Chọn một:",
        "    a) bảo vệ tới mặt thép chịu lực ≥ 35 mm;  b) trát vữa xi măng 15 mm trên lưới thép mảnh (F.3 mục 2a: cần 20 mm);",
        "    c) bảng tính chịu lửa R 90 theo tiêu chuẩn được chấp thuận.",
        "2. Bảng Phụ lục F chỉ dùng cho kết cấu tĩnh định. Khung này siêu tĩnh: hồ sơ kết cấu phải có bảng tính chịu lửa.",
        "3. Không có chữa cháy tự động: không được nhân đôi diện tích (H.2.12.2), không dùng kính 6 mm thay vách EI 60 (4.35 b).",
        "4. Cửa giữ mở chỉ được dùng khi tự nhả đóng theo báo cháy (4.18); thiết kế này không dùng.",
        "5. Cửa, van, vật liệu bịt phải có kết quả thử chịu lửa đúng cấu tạo lắp đặt.")):
    chu((ox, 7850 - 540 * i), t, 2.2)
g.ten_hinh((16000, 6000), lop=T)

# ================= NC-TMB, tỷ lệ theo phong_to
s = b.hinh("NC-TMB")
PT, HY = "F-PATH", "F-HYDR"
chu = lambda q, t, c=2.2, can="trai", goc=0: s.chu(T, q, t, c, can, goc)
s.da_giac(Z, KD)
chu((KX0 + 800, KY0 + 900), "RANH GIỚI KHU ĐẤT")
for y in DUONG:
    s.net(PT, (-30000, y), (80000, y))
chu((55000, sum(DUONG) / 2), "ĐƯỜNG KHU VỰC RỘNG 7 m, CHỊU TẢI XE CHỮA CHÁY", 2.8, "giua")
# nhà
s.hcn(T, N_X0, N_Y0, N_X1, N_Y1)
s.hcn(T, sx0, sy, sx1, N_Y0)
s.tron(T, TAM, RO)
chu((34000, 19500), "THƯ VIỆN 3 TẦNG, F2.1, BẬC II, S0", 3.2, "giua")
chu((34000, 17500), f"cao PCCC {so(H_PC)} m ≤ 15 m: không yêu cầu bãi đỗ xe (6.2.2.1)", 2.2, "giua")
for q, t in ((NB, ("NHÀ", "BƠM")), (MP, ("MÁY", "PHÁT"))):
    s.hcn(T, *q)
    for i, v in enumerate(t):
        chu(((q[0] + q[2]) / 2, (q[1] + q[3]) / 2 + 500 - 1000 * i), v, 2.2, "giua")
for x, a in ((MP[2], MP[2] - 250), (NB[0], NB[0])):   # NP1, NP2
    s.to(C, [(a, NB[1]), (a + 250, NB[1]), (a + 250, NB[3]), (a, NB[3])], "SOLID", DO)
    s.net(C, (x, NB[1]), (x, NB[3]))
chu((39850, 32900), "NP1, NP2", 2, "giua")
# nhà bên: khung chỉ cho vị trí tường gần nhất
s.net(T, (NHA_BEN, -12000), (NHA_BEN, 36000))
for y in (-12000, 36000):
    s.net(T, [(NHA_BEN, y), (73500, y), (74100, y + 900), (74900, y - 900), (75500, y), (79000, y)])
chu((74800, 12000), "NHÀ VĂN PHÒNG 4 TẦNG, BẬC II", 2.5, "giua", 90)
chu((77300, 12000), "khung chưa cho chiều dài nhà, cấp S", 2, "giua", 90)
# đường nội bộ khép vòng
s.hcn(PT, AX0, AY0, AX1, AY1)
s.hcn(PT, TX0, TY0, TX1, YB0)
xt, xd, yn, yb_ = TX0 - XE / 2, TX1 + XE / 2, TY0 - XE / 2, YB0 + XE / 2
for q, a in (((xt, 4000), 90), ((xt, 29000), 90), ((6000, yb_), 0), ((46000, yb_), 0), ((xd, 30500), -90), ((xd, 3000), -90), ((47000, yn), 180), ((8000, yn), 180)):
    s.khoi(PT, "mui-ten", q, goc=a, ty_le=2.2)
chu((33500, yn), f"ĐƯỜNG NỘI BỘ RỘNG {XE / 1000:g} m, KHÉP VÒNG", 2.2, "giua")
chu((26000, yb_), f"NHÁNH BẮC {XE / 1000:g} m, VÒNG SAU NHÀ PHỤ", 2.2, "giua")
# khoảng cách
s.kt_ngang([KX0, N_X0], 22500, 22500, lop=D)
s.kt_ngang([TX1, AX1], 27000, 27000, lop=D)
s.kt_ngang([N_X1, KX1, NHA_BEN], 8000, 8000, lop=D)
s.kt_dung([N_Y1, NB[1]], 45200, NB[0], lop=D)
s.kt_dung([YB0, AY1], 13000, 13000, lop=D)
s.kt_dung([N_Y1, YB0], 10000, 10000, lop=D)
s.kt_dung([NB[3], KY1], 60000, NB[2], lop=D)
s.kt_ngang([MP[2], NB[0]], 31300, 31300, lop=D)
s.kt_dung(list(DUONG), -20500, -20500, lop=D)
s.kt_dung([AY0, TY0, N_Y0], 2500, 2500, lop=D)
s.kt_dung([DUONG[1], N_Y1], -12500, N_X0, lop=D)
ygn, xgn = (N_Y1 + NB[1]) / 2, (MP[2] + NB[0]) / 2
s.net(Z, (30500, ygn), (50500, ygn))
s.net(Z, (xgn, ygn), (xgn, YB0))
# điểm xa nhất khi kéo vòi từ đường khu vực qua cửa D1
duong = list(r.duong(D_XA))
dau = duong if Point(duong[-1]).distance(Point(D_XA)) < Point(duong[0]).distance(Point(D_XA)) else duong[::-1]
s.net(PT, [(dau[0][0], DUONG[1]), *dau])
s.tron(C, D_XA, 500)
trai = D_XA[0] < 24000
chu((D_XA[0] + (900 if trai else -900), D_XA[1] - 1600), f"xa nhất {so(XA_VOI, 1)} m kéo vòi từ đường khu vực", 2.2, "trai" if trai else "phai")
# nước cho xe, vị trí của AI-03
s.khoi(HY, "hong-tiep", TIEP, goc=90, ty_le=2)
s.net(T, [(-700, TIEP[1]), (-15400, TIEP[1])])
for i, t in enumerate(("HỌNG CHỜ TIẾP NƯỚC", "2 x DN65 (AI-03)", f"cách mép đường {so((TIEP[0] - TX0) / 1000)} m")):
    chu((-15800, TIEP[1] - 1100 * i), t, 2, "phai")
s.khoi(HY, "tru-nuoc", TRU, ty_le=1.8)
s.net(T, [(31800, -900), (33400, -2200)])
chu((33600, -2000), "TRỤ CHO XE LẤY NƯỚC (AI-03)", 2)
chu((33600, -3100), f"cách mép đường {so((TRU[1] - TY0) / 1000)} m", 2)
s.net(HY, [(KX0, KY0 + 3000), (-29000, KY0 + 3000), (-28300, KY0 + 3400)])
s.net(HY, [(-29000, KY0 + 3000), (-28300, KY0 + 2600)])
chu((-29300, KY0 + 5600), "TRỤ CÔNG CỘNG cách", 2)
chu((-29300, KY0 + 4400), "góc Tây Nam 60 m, 15 L/s", 2)
chu((23600, -14800), "Chỗ nối đường nội bộ ra đường khu vực, cổng: khung chưa có số liệu, chưa vẽ")
# bảng
s.bang(TB, (-29000, 58800), [86, 60, 86, 26], [
    ["YÊU CẦU (QCVN 06)", "CẦN", "THIẾT KẾ", "KẾT LUẬN"],
    ["Đường xe tới mọi điểm của nhà (6.2.2.1)", "≤ 60 m", f"{so(XA_THANG, 1)} m thẳng; {so(XA_VOI, 1)} m theo vòi", dv(XA_VOI <= 60)],
    ["Rộng đường nội bộ, không vật cản (6.2.1.1)", "≥ 3,5 m", f"{so(XE / 1000, 1)} m suốt vòng", dv(XE >= 3500 and not VUONG)],
    ["Mép đường tới tường (6.2.2.3), cao dưới 12 m", "≤ 5 m", f"{so(CACH / 1000, 1)} m ở ba mặt Nam, Tây, Đông", dv(CACH <= 5000)],
    ["Đường cụt (6.2.5)", "≤ 46 m", "không có, đường khép vòng", "ĐẠT"],
    ["Nhà văn phòng phía Đông (Bảng E.1)", "≥ 8 m; 6 m nếu S0", f"{so(KC['ben'])} m", dv(KC["ben"] >= 8)],
    ["Nhà bơm, máy phát tới thư viện (E.3)", "> 3 m mỗi bên", f"{so(KC['phu'])} m = 2 x {so(KC['phu'] / 2, 3)} m", dv(KC["phu"] / 2 > 3)],
    ["Nhà bơm tới máy phát (E.3)", "E 60 khi 1,5 đến 3 m", f"{so(KC['bm'])} m = 2 x {so(KC['bm'] / 2)}; tường đặc E 60", dv(KC["bm"] / 2 > 1.5)],
    ["Ranh giới đất (Bảng E.3)", "> 3 m", f"thư viện {so(RG_TV)} m; nhà phụ {so(RG['phu_bac'])} m", dv(min(RG.values()) > 3)]], cao=6.4, lop_chu=T)
for i, t in enumerate((
        f"1. Nhánh Bắc cách tường thư viện {so((YB0 - N_Y1) / 1000)} m, chỉ để xe chạy vòng; chữa cháy triển khai từ ba mặt kia.",
        f"    Mép trong cách nhà bơm, máy phát {so((YB0 - NB[3]) / 1000, 1)} m; mép ngoài cách ranh giới {so((KY1 - AY1) / 1000, 1)} m.",
        "2. Sơn phản quang hai bên đường, cách nhau ≤ 5 m; biển nền trắng chữ đỏ ở đầu và cuối đường,",
        "    mọi chỗ trên đường cách biển ≤ 15 m (6.2.8). Không trồng cây, không đỗ xe trên đường (6.2.7).",
        "3. Bán kính quay, tải trọng mặt đường: theo xe của Cảnh sát PCCC địa phương (6.2.9, 6.4), chưa có.",
        "4. NP1, NP2: tường gạch đặc, không cửa, không lỗ. Cửa, lỗ gió nhà máy phát quay lên Bắc,",
        "    không quay về Nam vì cửa sổ phòng 106 ở ngay đối diện.",
        "5. Nét đứt giữa các nhà: đường quy ước để tính khoảng cách theo E.3.2.")):
    chu((37500, 58200 - 1900 * i), t)
s.ten_hinh((0, -27900), lop=T)

# ================= khai
yc = lambda muc, dieu, trich, can, tk, dat, **kw: {"muc": muc, "can_cu": QC + dieu, "trich": trich, "yeu_cau": can, "thiet_ke": tk, "dat": dat, **kw}
RONG = "Chiều rộng thông thủy của mặt đường cho xe chữa cháy không được nhỏ hơn"
b.khai("ngan-chay", [
    yc("Số tầng, chiều cao", "Bảng H.7", "II S0 9 (3) ≤ 800", "9 m hoặc 3 tầng", f"{so(H_PC)} m, {TANG_} tầng: lấy theo số tầng", TANG_ <= 3),
    yc("Điều kiện lấy theo số tầng", "H.2.12.10", "trang bị hệ thống báo cháy tự động hoặc hệ thống chữa cháy tự động, và chiều cao", "có báo cháy tự động, cao ≤ 28 m", "có báo cháy (AI-01)", bool(k.d["pccc"]["he"]["bao-chay"]["phai_co"]) and H_PC <= 28),
    yc("Sức chứa", "Bảng H.7", "II S0 9 (3) ≤ 800", "≤ 800 chỗ", f"{NGUOI} người cả ba tầng", NGUOI <= 800),
    yc("Diện tích khoang cháy", "Bảng H.2", "II S0 50 6 000 4 000 4 000", f"≤ {ng(S_CP)} m²", f"{ng(S_KC)} m² (ba tầng cộng mái sảnh); kể cả buồng thang {ng(S_MAX)} m²", S_MAX <= S_CP),
    yc("Cộng diện tích ba tầng thông nhau", "H.6.2", "Trường hợp không ngăn cách như quy định tại đoạn b) điểm 4.35 thì diện tích một tầng trong phạm vi một khoang", "cộng các tầng khi không ngăn EI 60", "không ngăn, đã cộng đủ ba tầng", True),
    yc("Sảnh thông tầng trong một khoang", "4.35 a", "Sảnh thông tầng phải được đặt trong khối tích của một khoang cháy", "một khoang", "KC1 gồm cả ba tầng", True),
    yc("Màn ngăn khói quanh ô thông tầng", "4.35 c", "giới hạn chịu lửa không nhỏ hơn E 45, được hạ xuống khi có cháy", "E 45, tự hạ, cao ≥ lớp khói 1,55 m (AI-06)", f"E 45, tự hạ, cao {so(H_MK / 1000)} m, ở trần T1, T2", H_MK >= 1550),
    yc("Kính vòm", "4.35 f", "kết cấu của tấm mái này phải được làm từ kính có cốt gia cường và an toàn", "không cháy, kính có cốt, an toàn", "khung thép; khung chưa ghi loại kính", None),
    yc("Cột", "Bảng F.5", "Không có biện pháp bảo vệ bổ sung 450 400 300 250 200 150", "R 90: cạnh ≥ 250", "500 x 500: R 240", True),
    yc("Dầm khung", "Bảng F.3", "bảo vệ cốt thép chịu lực 65 1) 55 1) 45 1) 35 25 15", "R 90: bảo vệ ≥ 35, rộng ≥ 140", "rộng 300; 40 mm nếu đo tới tim thép thì bảo vệ khoảng 30 mm, chỉ R 60", None),
    yc("Sàn tầng", "Bảng F.9", "Chiều cao tổng thể 1) của tiết diện 150 150 125 125 100 100", "REI 45", "dày 150: REI 120", True),
    yc("Tường buồng thang", "Bảng F.1", "Trát xi măng cát dày 13 mm 200 200 100 100 100 100 170 170", "REI 90 (Bảng 4, bậc II)", "gạch đặc 190 trát: REI 120", True),
    yc("Cửa buồng thang", "3.2.11", "cửa của buồng thang bộ phải bảo đảm là cửa ngăn cháy loại 1 đối với", "EI 60, tự đóng, kín khe", f"CN1, CN2: EI 60, {2 * TANG_} bộ cả nhà; bảng cửa kiến trúc phải sửa theo", True),
    yc("Giếng thang máy", "4.23", "phải đáp ứng các yêu cầu đặt ra như đối với các vách ngăn cháy loại", "EI 45", "gạch đặc 190: EI 180", True),
    yc("Cửa tầng thang máy", "Bảng 2", "Cửa giếng thang máy (khi có", "E 30", f"E 30, {2 * TANG_} bộ cả nhà", True),
    yc("Lỗ cửa trong tường ngăn cháy", "4.19", "không được vượt quá 25 % diện tích của bộ phận ngăn cháy đó", "≤ 25 %", f"{so(max(LO), 1)} % (W5, buồng thang 1)", max(LO) <= 25),
    yc("Dải tường ngoài tại vách ngăn cháy", "4.32.1", "phải tiếp giáp với dải ngăn cháy theo phương đứng, có bề rộng không nhỏ hơn 1 m", "≥ 1 m", f"hẹp nhất {so(DAI_MIN)} m", DAI_MIN >= 1),
    yc("Cháy lan theo phương đứng ngoài nhà", "4.33.4", "đối với nhà từ ba tầng trở", "miễn cho nhà ≤ 3 tầng", f"{TANG_} tầng", TANG_ <= 3),
    yc("Lam gỗ mặt Nam, Đông", "Bảng 5", "S0 K0 K0 K0 K0 K0", "tường ngoài từ phía ngoài K0", "gỗ cháy được, chạy suốt ba tầng", False, sua_kt=True),
    yc("Lỗ xuyên", "4.12", "phải được chèn bịt hoặc xử lý thích hợp để không làm giảm các chỉ tiêu kỹ thuật về cháy", "giữ nguyên EI", f"{len(CAP)} lỗ cáp, {len(DUNG)} trục đứng ở tầng 1; cách bịt ở NC-BANG", True),
    yc("Ngăn theo công năng", "4.5", "các gian phòng ẩm ướt hoặc có nguy cơ cháy thấp", "không bắt buộc với WC, phòng họp", "nhà không có kho, bếp, gian máy, phòng điện", True),
    yc("Mái che sảnh bằng thép", "H.2.12.4", "Không yêu cầu giới hạn chịu lửa của mái hiên", "mái không khai thác", "mái kính, không khai thác", True),
    yc("Nhà văn phòng phía Đông", "Bảng E.1", "I, II, III S0 6 8 8 10", "≥ 8 m (6 m nếu nhà bên S0)", f"{so(KC['ben'])} m", KC["ben"] >= 8),
    yc("Nhà bơm, nhà máy phát tới thư viện", "E.3.2", "một đường quy ước giữa tường ngoài của các nhà liền kề trong cùng một khu đất", "> 3 m mỗi bên đường quy ước, kể cả nhóm F5 hạng C", f"{so(KC['phu'])} m; đường quy ước cách mỗi nhà {so(KC['phu'] / 2, 3)} m", KC["phu"] / 2 > 3),
    yc("Nhà bơm tới nhà máy phát", "Bảng E.3", "Các nhóm còn lại E 60 E 60 0 0", "E 60, lỗ mở ≤ Bảng E.4b khi cách 1,5 đến 3 m", f"{so(KC['bm'])} m; hai tường đối diện gạch đặc 190, không lỗ", KC["bm"] / 2 > 1.5),
    yc("Ranh giới đất", "Bảng E.3", "Các nhóm còn lại E 60 E 60 0 0", "> 3 m thì không yêu cầu", f"thư viện gần nhất {so(RG_TV)} m; nhà phụ {so(RG['phu_bac'])} m", min(RG.values()) > 3),
    yc("Bãi đỗ xe, tiếp cận", "6.2.2.1", "điểm bất kỳ trên hình chiếu bằng của nhà không lớn hơn 60 m", "không cần bãi đỗ; ≤ 60 m", f"{so(XA_THANG, 1)} m thẳng, {so(XA_VOI, 1)} m theo đường kéo vòi, chỉ kể đường khu vực", XA_VOI <= 60),
    yc("Rộng đường nội bộ", "6.2.1.1", RONG, "≥ 3,5 m", f"{so(XE / 1000, 1)} m suốt vòng, không đè nhà phụ, không vật cản phía trên", XE >= 3500 and not VUONG),
    yc("Mép đường tới tường", "6.2.2.3", "không lớn hơn 5 m đối với các nhà có chiều cao PCCC nhỏ hơn 12 m", "≤ 5 m", f"{so(CACH / 1000, 1)} m ở ba mặt Nam, Tây, Đông; mặt Bắc {so((YB0 - N_Y1) / 1000)} m, không dùng để triển khai", CACH <= 5000),
    yc("Đường cụt", "6.2.5", "lớn hơn 46 m thì ở cuối đoạn cụt phải có bãi quay xe", "≤ 46 m nếu cụt", "đường khép vòng, không có đoạn cụt", True),
    yc("Lối lên mái", "6.6", "phải có các lối ra mái trực tiếp từ các buồng thang bộ", "≥ 1 lối khi cao ≥ 10 m", f"đỉnh tường chắn cao {so(MAI)} m; khung chưa có lối lên mái", None),
], thong_so={"dem": {"cua-nc": len(CN), "bit-lo": len(CAP) + len(DUNG)}, "khoang_chay_m2": round(S_KC), "khoang_chay_cho_phep_m2": S_CP, "cua_EI60": 2 * TANG_, "cua_E30": 2 * TANG_,
             "cach_nha_phu_m": KC["phu"], "tiep_can_m": round(XA_VOI, 1)},
    giao={"dien": {"P_kW": 0, "ghi": "điện của màn ngăn khói do AI-06 khai"}, "lien_dong": [["báo cháy", "màn ngăn khói"]]},
    can_quyet=[
    "Lam gỗ mặt Nam, Đông không đạt K0 mà S0 đòi. Phương án A (an toàn hơn): đổi lam nhôm hoặc thép. Phương án B: giữ gỗ, xếp nhà S1: Bảng H.7 chỉ cho 2 tầng, 600 chỗ, nhà 3 tầng này không hợp thức được.",
    "Dầm 300x700: cần kết cấu xác nhận lớp bảo vệ tính tới mặt thép. Dưới 35 mm thì trát 15 mm vữa trên lưới thép hoặc nộp bảng tính R 90. Khung siêu tĩnh nên hồ sơ dù sao cũng phải có bảng tính chịu lửa (chú thích 2 các bảng Phụ lục F).",
    "Ô thông tầng để hở: cộng diện tích ba tầng theo H.6.2, còn dư. Nếu cơ quan thẩm duyệt vẫn đòi ngăn theo 4.35 b) thì phải có vách EI 60 quanh ô ở tầng 2, 3; kính 6 mm không có giới hạn chịu lửa chỉ được dùng kèm sprinkler.",
    "Lối lên mái: đề xuất thang thép và cửa nắp EI 30, 0,6 x 0,8 m trong buồng thang 1 (6.7 cho phép khi cao ≤ 15 m). Phương án khác: thang P1 ngoài nhà, mặt Bắc. Vòm kính cao hơn mái 2,0 m: hỏi cơ quan thẩm duyệt có cần thang theo 6.10 không.",
    f"Nhà bơm, nhà máy phát: khung chưa ghi bậc chịu lửa, kết cấu. Đang yêu cầu tường gạch đặc, mái bê tông. Nếu coi nhà máy phát là nhà sản xuất theo Bảng E.1 mục 2 thì cần 10 m, hiện có {so(KC['phu'])} m; đang dựa vào E.3, là cách thứ hai mà 4.34 cho chọn.",
    f"Khoảng cách tới nhà phụ chỉ dư {so(KC['phu'] - 6)} m so với 6 m. Phải đo từ mặt hoàn thiện, không ốp thêm ở hai tường đối diện.",
    "Số liệu còn thiếu: cổng và chỗ nối đường nội bộ ra đường khu vực, bán kính quay và tải trọng xe của địa phương, loại gạch tường 190, loại kính vòm, chiều dài và cấp S của nhà văn phòng phía Đông.",
    ])
