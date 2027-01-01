"""AI-03: họng nước chữa cháy trong nhà. Mặt bằng tầng 1 (HN-T1), sơ đồ đứng (HN-SD), tính cho cả ba tầng."""
import math
from shapely.geometry import LineString, Point, box
from shapely.ops import substring, unary_union

so = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
ct = k.d["pccc"]["cong_trinh"]
TANG = list(k.tang)
COT = {t: k.tang[t]["cot_san"] / 1000 for t in TANG}

# ---- 1. Chọn lăng theo Bảng H.7: DN50, đầu lăng 13, vòi 20 m: chiều cao tia đặc m -> (L/s, MPa)
H7 = {12: (2.6, .210), 14: (2.8, .245), 16: (3.2, .328), 18: (3.6, .406)}
MPA = 101.97  # m cột nước / MPa
VOI, Z_HONG, Z_LANG = 20, 1.2, 1.35
dinh = k.cao_mai() / 1000 + k.mai["vom"]["cao"] / 1000  # đỉnh vòm trên ô thông tầng
cao_khu = {t: dinh - COT[t] for t in TANG}
tia = {t: min(c for c in H7 if c >= max(6, cao_khu[t])) for t in TANG}
# tầm với: vòi trải hết + hình chiếu bằng của tia đặc nhỏ nhất 6 m khi phun lên trần tầng thường
tran = (k.tang["T1"]["cao"] - k.tang["T1"]["san_day"]) / 1000
TIA_BANG = math.sqrt(6 ** 2 - (tran - Z_LANG) ** 2)
VOI_TOI = VOI + TIA_BANG

# ---- 2. Vị trí tủ (giống nhau ở ba tầng), kiểm tầm với theo đường đi thật
yC = dict(k.truc_y)["C"]
mat = yC - 110  # mặt Nam tường trục C
TU = [(5125, mat - 125), (39175, mat - 125)]
ONG_DUNG = [(5125, yC + 240), (39640, mat - 190)]
for t in TANG:
    p.vat.setdefault(t, p.vat["T1"])  # tầng 2, 3 khung chưa có đồ đạc: giả định như tầng 1
chan = {t: unary_union([k.tuong_lien(t), *[c for _, c in k.cot()]]) for t in TANG}
xa, tia_vuong = {}, 0
for t in TANG:
    r = p.duong_di(t, [(x, y - 125) for x, y in TU])
    for q in k.phong(t):
        xa[t, q["ma"]] = r.xa_nhat(q["long"])
        x0, y0, x1, y1 = q["long"].bounds
        for x in range(int(x0) + 250, int(x1), 500):
            for y in range(int(y0) + 250, int(y1), 500):
                if q["long"].contains(Point(x, y)) and not any(v.contains(Point(x, y)) for v in p.vat[t] + k.o_trong(t)) and r._gan((x, y), 2):
                    d = LineString(r.duong((x, y)))  # đoạn vượt quá vòi phải phun thẳng được, không xuyên tường
                    if d.length > VOI * 1000 and substring(d, 0, d.length - VOI * 1000).intersects(chan[t]):
                        tia_vuong += 1
    if t == "T1":
        rT1 = r
XA = max(v[0] for v in xa.values())
print("xa nhất:", sorted(((v[0], *a) for a, v in xa.items()), reverse=True)[:6], "| tầm với", round(VOI_TOI, 2), "| điểm tia bị tường chắn:", tia_vuong)

cua_vuong = [c.bounds for t in TANG for c in k.quet_cua(t) for x, y in TU if c.intersects(box(x - 350, y - 125, x + 350, y + 125))]
print("tủ vướng cửa:", cua_vuong)

# ---- 3. Mạng ống: tuyến đo trên mặt bằng; cục bộ tính theo K từng phụ kiện
nb = ct["nha_bom"]
NHA_BOM = (*nb["bien"][0], *nb["bien"][2])
Z_BOM, Z_NGAM, Z_TREO = nb["cot_san"] / 1000, -1.2, 3.4  # treo dưới đáy dầm trục (+3,500)
VAO, RE = (47700, 13900), (50200, 13900)
NGAM = [(NHA_BOM[2], 31500), (RE[0], 31500), RE, VAO]
TRU = (31200, -3100)  # trụ cho xe lấy nước: mặt Nam, ngoài mái sảnh và lối ra D1
MEP_DUONG = -5110  # đường nội bộ: mép trong cách mặt ngoài tường 5 m
TRU_TUONG, TRU_DUONG = (-110 - TRU[1]) / 1000, (TRU[1] - MEP_DUONG) / 1000
VAN_TRU = (TRU[0] + 1100, TRU[1])
VAN_TE = (RE[0], RE[1] - 700)  # cô lập nhánh trụ ngay sau tê, khóa mở
VAN_CHAN = [(43300, mat - 320), (400, 15200), VAN_TE, VAN_TRU]  # trên mặt bằng; thêm 1 van ở mỗi ống đứng
NGAM_TRU = [RE, (RE[0], TRU[1]), TRU]
PHU = nb["cot_san"] / 1000 - Z_NGAM - .089 / 2  # lớp đất phủ trên lưng ống DN80
yT = mat - 320  # ống treo, tránh mép ô thông tầng phía trên
TREO2 = [VAO, (46700, VAO[1]), (46700, yT), (ONG_DUNG[1][0], yT)]
TREO1 = [(ONG_DUNG[1][0], yT), (ONG_DUNG[0][0], yT)]
TIEP, LEN = (-260, 14500), (400, yT)  # họng chờ: tường Tây, không có lam
Z_TIEP = .55  # cao 1,0 m so với nền -0,450
NOI = [(-110, TIEP[1]), (LEN[0], TIEP[1]), LEN, (ONG_DUNG[0][0], yT)]
L_NOI = LineString(NOI).length / 1000 + Z_TREO - Z_TIEP
dai = lambda ds: LineString(ds).length / 1000
CUT, TE_T, TE_R, CHAN, GOC, THU = .9, .6, 1.8, .2, 5, .5  # cút 90, tê thẳng, tê rẽ, van chặn mở, van góc DN50, côn thu
L_TRAM = 5
TANG_Z = {t: COT[t] + Z_HONG for t in TANG}


def tuyen(d, i):
    """Các đoạn nối tiếp từ đầu đẩy bơm tới họng tầng i, ống đứng d: (tên, DN, L, tổng K)."""
    z = TANG_Z[TANG[i]]
    ds = [("Trong trạm, chỉ dọc đường", 80, L_TRAM, 0),
          ("Chôn ngầm vào nhà", 80, dai(NGAM) + (Z_BOM - Z_NGAM) + (Z_TREO - Z_NGAM), 5 * CUT + TE_R),
          ("Treo trần tới Đ2", 80, dai(TREO2), 2 * CUT + CHAN + (TE_R if d == "2" else TE_T))]
    if d == "1":
        ds.append(("Treo trần tới Đ1", 80, dai(TREO1), TE_R))
    ngang = LineString([(ONG_DUNG[int(d) - 1][0], yT), ONG_DUNG[int(d) - 1]]).length / 1000
    ds.append((f"Ống đứng Đ{d}", 65, ngang + abs(z - Z_TREO), CUT + CHAN + TE_R + (TE_T if i == 2 else 0) + TE_R))
    return ds + [("Nhánh, van góc", 50, .6, THU + GOC)]


def mat_ap(ds, q, he=lambda D: 1):
    """[(h dọc, h cục bộ)] từng đoạn khi lưu lượng q L/s; he(DN): số họng cùng chạy qua đoạn đó."""
    return [(p.ton_that(q * he(D), D, L), K * p.van_toc(q * he(D), D) ** 2 / 19.62) for _, D, L, K in ds]


def ap_that(H, d, i, he=lambda D: 1):
    """(áp còn tại họng m, lưu lượng L/s) khi bơm giữ cột áp H."""
    Q, P = H7[tia[TANG[i]]]
    Kv, q = Q / math.sqrt(P * MPA), Q
    for _ in range(60):
        con = H - sum(map(sum, mat_ap(tuyen(d, i), q, he))) - (TANG_Z[TANG[i]] - Z_BOM)
        q = (q + Kv * math.sqrt(con)) / 2
    return con, q


HONG, CAN, MUC = [], {}, {}
for d in ("1", "2"):
    for i, t in enumerate(TANG):
        n, (Q, P) = f"HN{i + 1}.{d}", H7[tia[t]]
        HONG.append((n, t, TANG_Z[t]))
        MUC[n] = (d, i)
        CAN[n] = P * MPA + TANG_Z[t] - Z_BOM + sum(map(sum, mat_ap(tuyen(d, i), Q)))
bat_loi = max(CAN, key=CAN.get)
H_BOM = math.ceil(CAN[bat_loi] * 2) / 2
thuc = {n: ap_that(H_BOM, *MUC[n]) for n in MUC}
Q_BOM = math.ceil(max(q for _, q in thuc.values()) * 20) / 20
P_MAX = max(a for a, _ in thuc.values()) / MPA
H_GIAM = .45 * MPA + Z_HONG - Z_BOM  # cột áp đẩy bơm mà họng thấp nhất chạm 0,45 MPa
V = Q_BOM * 60 * .06
# phương án hai tia cho phòng 106: hai họng tầng 1 cùng chạy, chung ống DN80
a2, q2 = ap_that(H_BOM, "2", 0, lambda D: 2 if D == 80 else 1)
Q2 = math.ceil(2 * q2 * 10) / 10
xa106 = p.duong_di("T1", [(TU[0][0], TU[0][1] - 125)]).xa_nhat(p.phong("T1", "106"))[0]
K_TRU = TE_T + 2 * CUT + 2 * CHAN
H_TRU = [p.ton_that(Q_BOM, 80, dai(NGAM_TRU) + 1), K_TRU * p.van_toc(Q_BOM, 80) ** 2 / 19.62]  # nhánh trụ, từ tê tại RE
H_KHOA_DAY = 45.45  # m tại đầu đẩy khi khóa van, bể đầy: AI-04, thong_so H_khoa_van_dau_day_max_m
P_TINH = (H_KHOA_DAY - (Z_HONG - Z_BOM)) / MPA
print("trụ: tường", TRU_TUONG, "đường", TRU_DUONG, "L", dai(NGAM_TRU), "h nhánh", [round(v, 2) for v in H_TRU], "| đất phủ", round(PHU, 3), "| áp tĩnh", round(P_TINH, 3))
TRU_XA = 60 + math.hypot(k.truc_x[-1][1], k.truc_y[-1][1]) / 1000  # trụ công cộng tới góc xa nhất, cận trên
print("bất lợi", bat_loi, {n: round(v, 2) for n, v in CAN.items()}, "H", H_BOM, "Q", Q_BOM, "V", round(V, 1), "Pmax", round(P_MAX, 3), "H giảm áp", round(H_GIAM, 1))
print({n: (round(a / MPA, 3), round(q, 2)) for n, (a, q) in thuc.items()}, "| 2 tia", round(a2 / MPA, 3), Q2, "| HN1.1 tới 106", xa106, "| nối họng chờ", round(L_NOI, 1), "| tới trụ", round(dai(NGAM_TRU), 1))

# ================= MẶT BẰNG
h = b.hinh("HN-T1")
T, TC = "F-TEXT", 2.2
h.hcn("F-ZONE", *NHA_BOM)
h.chu(T, (45200, 32350), "NHÀ BƠM, BỂ NGẦM", 2.5)
h.chu(T, (45200, 31550), "cốt sàn -0,450 (xem TB-SD)", 2)
h.net("F-PIPE", NGAM)
h.chu(T, (RE[0] + 350, 20600), f"DN80 chôn ngầm {so(Z_NGAM, 2)}, L = {so(dai(NGAM))} m", TC, goc=90)
h.tron("F-PIPE", VAO, 110)
h.net("F-PIPE", TREO2 + TREO1[1:] + [ONG_DUNG[0]])
h.khoi("F-PIPE", "van-chan", (43300, yT), ty_le=.8)
# họng chờ tiếp nước, tường Tây
h.khoi("F-HYDR", "hong-tiep", TIEP, goc=90)
h.net("F-PIPE", NOI)
h.khoi("F-PIPE", "van-1-chieu", (LEN[0], 14780), goc=90, ty_le=.8)
h.khoi("F-PIPE", "van-chan", (LEN[0], 15200), goc=90, ty_le=.8)
h.tron("F-PIPE", LEN, 110)
h.net(T, [(-410, 14300), (-1500, 13350), (-1700, 13350)])
for i, (c, cao) in enumerate((("HỌNG CHỜ TIẾP NƯỚC", TC), (f"2 x DN65, tâm +{so(Z_TIEP, 3)} (cao 1,0 m)", 2), (f"ống nối DN80, L = {so(L_NOI)} m", 2), ("van một chiều; van chặn khóa", 2), ("MỞ, có kim báo đóng/mở", 2))):
    h.chu(T, (-1800, 13700 - 480 * i), c, cao, "phai")
# trụ cho xe lấy nước, mặt Nam
h.net("F-PIPE", NGAM_TRU)
h.khoi("F-PIPE", "van-chan", VAN_TRU, ty_le=.8)
h.khoi("F-PIPE", "van-chan", VAN_TE, goc=90, ty_le=.8)
h.net(T, [(VAN_TE[0] + 200, VAN_TE[1]), (51300, VAN_TE[1])])
h.chu(T, (51400, VAN_TE[1] + 130), "van cô lập nhánh trụ DN80", 2, "trai")
h.chu(T, (51400, VAN_TE[1] - 320), "khóa MỞ, có hộp van", 2, "trai")
h.khoi("F-HYDR", "tru-nuoc", TRU)
h.chu(T, (42500, TRU[1] + 320), f"DN80 chôn ngầm {so(Z_NGAM, 2)}, L = {so(dai(NGAM_TRU))} m", TC)
h.net(T, [(TRU[0] - 320, TRU[1]), (30100, TRU[1])])
h.chu(T, (30000, -2850), "TRỤ CHO XE LẤY NƯỚC, 2 CỬA DN65", TC, "phai")
h.chu(T, (30000, -3330), "QCVN 06, 5.1.4.8; van chặn sát trụ, thường đóng, có hộp van", 2, "phai")
h.chu(T, (30000, -3810), "CHỈ MỞ TRỤ KHI KHÔNG CÒN DÙNG HỌNG TRONG NHÀ", TC, "phai")
h.net("F-ZONE", (24500, MEP_DUONG), (38500, MEP_DUONG))
h.chu(T, (36900, MEP_DUONG + 250), "mép đường nội bộ", 2)
h.kt_dung([MEP_DUONG, TRU[1], -110], 34200, 33700, "F-DIMS")
h.net(T, [VAO, (48900, 9700), (51300, 9700)])
h.chu(T, (51400, 10050), "ỐNG CẤP VÀO NHÀ DN80", TC, "trai")
h.chu(T, (51400, 9500), f"lên +{so(Z_TREO, 3)} treo trần", 2, "trai")
for x, n in ((14900, dai(TREO1)), (43700, dai(TREO2))):
    h.chu(T, (x, yT - 320), f"DN80 treo +{so(Z_TREO, 3)}, L = {so(n)} m", TC)
# tủ, ống đứng
for i, (c, o) in enumerate(zip(TU, ONG_DUNG), 1):
    if i == 2:
        h.net("F-PIPE", [(o[0], yT), o])
        h.net("F-PIPE", [(o[0], c[1]), (c[0] + 350, c[1])])
    h.tron("F-PIPE", o, 90)
    h.khoi("F-HYDR", "hong-nuoc", c)
for (px, py), (qx, qy), can, n in (((5125, 15640), (7400, 13900), "trai", 1), ((39175, 15640), (37900, 14350), "phai", 2)):
    d = 1 if can == "trai" else -1
    h.net(T, [(px, py), (qx - d * 150, qy)])
    h.chu(T, (qx, qy + 130), f"TỦ HN1.{n} - DN50, VÒI 20 m, LĂNG 13", TC, can)
    h.chu(T, (qx, qy - 420), f"ống đứng Đ{n} DN65, van chặn DN65", 2, can)
# đường kéo vòi tới các điểm xa nhất
for ma, nhan, dx, dy, can in (("101", "", 400, 1300, "trai"), ("105", "", 350, 0, "trai"), ("108", "", -250, 950, "phai"), ("104", "", -300, -1300, "phai"), ("102", "", 250, -1300, "trai")):
    L, q = xa["T1", ma]
    d = LineString(rT1.duong(q))
    h.net("F-ZONE", list(d.coords))
    h.tron("F-ZONE", q, 180)
    if d.length > VOI * 1000:
        h.tron("F-ZONE", d.interpolate(d.length - VOI * 1000).coords[0], 110)
    nhan = "ĐIỂM XA NHẤT" if L == XA else ""
    nd = (nhan + " " if nhan else "") + f"{so(L)} m"
    yy = max(q[1] + dy, -900) if q[1] < 12000 else q[1] + dy
    h.chu("F-ZONE", (q[0] + dx, yy), nd, 2.5 if nhan else TC, can)
ytu = mat - 250
h.kt_ngang([0, TU[0][0]], 13300, 13900, "F-DIMS")
h.kt_ngang([TU[1][0], dict(k.truc_x)["6"]], 13300, 13900, "F-DIMS")
h.ten_hinh((24000, -7400), lop=T)
# chú thích ký hiệu
y = -9300
h.chu(T, (-8000, y + 600), "KÝ HIỆU", 2.8, "trai")
for ve, chu in ((lambda q: h.khoi("F-HYDR", "hong-nuoc", q, chu_thich=True), f"Tủ họng nước DN50, vòi 20 m, lăng 13: {len(TU)} tủ/tầng, cả nhà {len(HONG)}"),
                (lambda q: h.khoi("F-HYDR", "hong-tiep", q, chu_thich=True), "Họng chờ tiếp nước 2 x DN65: 1"),
                (lambda q: h.khoi("F-HYDR", "tru-nuoc", q, chu_thich=True), "Trụ cho xe lấy nước 2 cửa DN65: 1"),
                (lambda q: h.net("F-PIPE", (q[0] - 400, q[1]), (q[0] + 400, q[1])), "Ống cấp nước chữa cháy"),
                (lambda q: h.tron("F-PIPE", q, 90), f"Ống đứng DN65: {len(ONG_DUNG)}"),
                (lambda q: h.khoi("F-PIPE", "van-chan", q, ty_le=.8, chu_thich=True), f"Van chặn: {len(VAN_CHAN)} trên mặt bằng, {len(ONG_DUNG)} ở ống đứng"),
                (lambda q: h.khoi("F-PIPE", "van-1-chieu", q, ty_le=.8, chu_thich=True), "Van một chiều"),
                (lambda q: (h.net("F-ZONE", (q[0] - 400, q[1]), (q[0] + 400, q[1])), h.tron("F-ZONE", q, 110)), "Đường kéo vòi; chấm tròn: hết 20 m vòi")):
    ve((-7500, y))
    h.chu(T, (-6800, y), chu, TC, "trai")
    y -= 680
h.chu(T, (-8000, y), "Nút ấn khởi động bơm gắn trên mặt từng tủ. Ống xuyên tường", 2, "trai")
h.chu(T, (-8000, y - 450), "chèn bịt kín, không giảm giới hạn chịu lửa của tường.", 2, "trai")
h.bang("F-TABL", (9500, -8900), [62, 88, 98, 42], [
    ["NỘI DUNG", "YÊU CẦU", "THIẾT KẾ", "QCVN 10:2025"],
    ["Số tia, lưu lượng", "1 tia x 2,5 L/s (≤10 tầng, ≤25 000 m³)", f"1 tia x {so(H7[tia['T1']][0])} L/s", "Bảng H.5"],
    ["Tia đặc, tầng 1", f"≥ {so(cao_khu['T1'])} m (sàn tới đỉnh vòm thông tầng)", f"{tia['T1']} m: {so(H7[tia['T1']][0])} L/s, {so(H7[tia['T1']][1], 3)} MPa", "H.2.7, Bảng H.7"],
    ["Tầm với (xa nhất)", f"≤ 20 m vòi + {so(TIA_BANG)} m tia = {so(VOI_TOI)} m", f"{so(XA)} m theo đường đi, vòng kệ, bàn", "H.2.7"],
    ["Cột áp đầu đẩy bơm", f"họng bất lợi {bat_loi}: {so(CAN[bat_loi])} m", f"Q = {so(Q_BOM, 2)} L/s; H = {so(H_BOM)} m", "H.2.1, H.2.7"],
    ["Thời gian, nước dự trữ", "1 h", f"60 min; {so(V)} m³", "H.2.9"],
    ["Áp giữa van và đầu nối", "≤ 0,45 MPa, quá thì giảm áp", f"{so(P_MAX, 2)} MPa khi bơm ở H tính toán", "H.2.6"],
    ["Cao miệng họng", "1,20 ± 0,15 m", f"{so(Z_HONG, 2)} m", "H.2.12"]], cao=6.5, lop_chu=T)

# ================= SƠ ĐỒ ĐỨNG: cao độ đúng tỷ lệ, chiều ngang ước lệ
s = b.hinh("HN-SD")
Y = lambda z: 7000 + z * 1000
X0, X1, HO = 4200, 37900, (14600, 21400)  # HO: ô thông tầng
mai = k.cao_mai() / 1000
s.net("F-ZONE", (X0, Y(0)), (X1 - 7200, Y(0)))
for z in [COT[t] for t in TANG[1:]] + [mai]:
    s.net("F-ZONE", (X0, Y(z)), (HO[0], Y(z)))
    s.net("F-ZONE", (HO[1], Y(z)), (X1 - 7200, Y(z)))
g = (HO[0] + HO[1]) / 2
s.net("F-ZONE", [(g - 3400 * math.cos(math.pi * i / 24), Y(mai + (dinh - mai) * math.sin(math.pi * i / 24))) for i in range(25)])
s.chu(T, (g, Y(mai - .9)), "Ô THÔNG TẦNG, VÒM KÍNH", TC)
for z in [0] + [COT[t] for t in TANG[1:]] + [mai, dinh]:
    if z == dinh:
        s.net("F-ZONE", (X0, Y(z)), (HO[1], Y(z)))
    s.cao_do((X0 - 400, Y(z)), z * 1000, "F-DIMS", -1)
for t in TANG:
    s.chu(T, (X0 + 200, Y(COT[t] + 2.9)), k.tang[t]["ten"].upper(), 2.5, "trai")
    s.chu(T, (X0 + 200, Y(COT[t] + 2.35)), f"tia đặc {tia[t]} m", 2, "trai")
s.kt_dung([Y(0), Y(dinh)], HO[1] - 500, HO[1] - 1100, "F-DIMS")
# trạm bơm
bx = X1 - 6300
s.hcn("F-ZONE", bx, Y(Z_BOM), X1, Y(3))
s.chu(T, ((bx + X1) / 2, Y(2.5)), "NHÀ BƠM (TB-SD, AI-04)", TC)
s.cao_do((X1 - 900, Y(Z_BOM)), Z_BOM * 1000, "F-DIMS", 1)
yb = Y(.5)
s.khoi("F-PUMP", "bom", (bx + 4200, yb), goc=180)
s.net("F-PIPE", (bx + 4500, yb), (X1 - 200, yb))
s.net("F-PIPE", (bx + 3900, yb), (bx + 700, yb), (bx + 700, Y(Z_NGAM)), (bx - 2300, Y(Z_NGAM)), (bx - 2300, Y(Z_TREO)))
s.khoi("F-PUMP", "van-1-chieu", (bx + 2900, yb), goc=180)
s.khoi("F-PUMP", "van-chan", (bx + 1700, yb))
s.chu(T, (bx + 3200, Y(1.45)), f"Q = {so(Q_BOM, 2)} L/s; H = {so(H_BOM)} m", TC)
s.chu(T, (bx - 800, Y(Z_NGAM) - 350), f"DN80 chôn ngầm {so(Z_NGAM, 2)}", TC)
s.chu(T, (31800, Y(-2.25)), f"Van trên: cách trụ {so((VAN_TRU[0] - TRU[0]) / 1000)} m, thường đóng. Van dưới: tại tê nhánh, khóa MỞ.", 2)
s.chu(T, (31800, Y(-2.75)), "CHỈ MỞ TRỤ KHI KHÔNG CÒN DÙNG HỌNG TRONG NHÀ", TC)
# trụ cho xe lấy nước
xn = bx - 2300
xt = xn + 1300
s.net("F-PIPE", (xt, Y(Z_NGAM)), (xt, Y(0)))
for z in (-.38, -.88):  # trên: van trụ; dưới: van cô lập tại tê
    s.khoi("F-PUMP", "van-chan", (xt, Y(z)), goc=90, ty_le=.8)
s.khoi("F-HYDR", "tru-nuoc", (xt, Y(.3)))
for i, c in enumerate(("TRỤ CHO XE", "LẤY NƯỚC", "2 x DN65")):
    s.chu(T, (xn + 200, Y(2 - .45 * i)), c, 2, "trai")
# ống ngang, ống đứng
XD = {"2": 23800, "1": 9600}
yn = Y(Z_TREO)
s.net("F-PIPE", (xn, yn), (XD["2"] + 200, yn))
s.cung("F-PIPE", (XD["2"], yn), 200, 0, 180)
s.net("F-PIPE", (XD["2"] - 200, yn), (XD["1"] + 1500, yn), (XD["1"] + 1500, Y(2.7)), (XD["1"], Y(2.7)))
s.net("F-PIPE", (XD["2"] + 1500, yn), (XD["2"] + 1500, Y(2.7)), (XD["2"], Y(2.7)))
s.khoi("F-PUMP", "van-chan", (XD["2"] + 2700, yn))
s.chu(T, (g, yn + 330), f"DN80, +{so(Z_TREO, 3)}, L = {so(dai(TREO1))} m", TC)
# họng chờ tiếp nước nối vào cuối ống treo
xc = XD["1"] - 1900
s.net("F-PIPE", (XD["1"] + 1500, yn), (XD["1"] + 200, yn))
s.cung("F-PIPE", (XD["1"], yn), 200, 0, 180)
s.net("F-PIPE", (XD["1"] - 200, yn), (xc, yn), (xc, Y(Z_TIEP)), (5450, Y(Z_TIEP)))
s.khoi("F-PUMP", "van-1-chieu", (xc, Y(1.15)), goc=90)
s.khoi("F-PUMP", "van-chan", (xc, Y(1.9)), goc=90)
s.khoi("F-HYDR", "hong-tiep", (5300, Y(Z_TIEP)), goc=90)
s.chu(T, (4300, Y(1.65)), "HỌNG CHỜ", 2, "trai")
s.chu(T, (4300, Y(1.2)), f"2 x DN65, +{so(Z_TIEP, 2)}", 2, "trai")
s.chu(T, (xc + 250, Y(1.9)), "khóa MỞ", 2, "trai")
for d, x in XD.items():
    s.net("F-PIPE", (x, Y(.45)), (x, Y(COT["T3"] + 2.4)))
    s.khoi("F-PUMP", "van-chan", (x + 750, Y(2.7)))
    s.khoi("F-PUMP", "van-chan", (x, Y(.65)), goc=90, ty_le=.8)
    s.chu(T, (x + 300, Y(.35)), "xả cặn DN25", 2, "trai")
    s.khoi("F-PUMP", "ap-ke", (x, Y(COT["T3"] + 2.6)))
    s.chu(T, (x + 350, Y(COT["T3"] + 2.75)), "áp kế, van xả khí", 2, "trai")
    s.chu(T, (x - 300, Y(COT["T2"] + 2.4)), f"Đ{d} - DN65", TC, goc=90)
    for n, t, z in [q for q in HONG if q[0].endswith("." + d)]:
        s.net("F-PIPE", (x, Y(z)), (x + 1100, Y(z)))
        s.khoi("F-HYDR", "hong-nuoc", (x + 1450, Y(z)))
        s.chu(T, (x + 1950, Y(z) + 200), f"{n} - DN50", TC, "trai")
        s.chu(T, (x + 1950, Y(z) - 250), f"{so(thuc[n][0] / MPA, 3)} MPa; {so(thuc[n][1], 2)} L/s", 2, "trai")
s.kt_dung([Y(COT["T3"]), Y(COT["T3"] + Z_HONG)], XD["2"] - 900, XD["2"] - 300, "F-DIMS")
s.ten_hinh((18500, 3300), lop=T)
s.chu(T, (18500, 1900), "Cao độ đúng tỷ lệ 1:100, chiều ngang ước lệ. Áp, lưu lượng ghi cạnh họng: khi chỉ họng đó mở, bơm giữ H tính toán.", 2)
# bảng tính tuyến bất lợi
bx0 = 38600
s.chu(T, (bx0, 28900), f"TÍNH THỦY LỰC, HỌNG BẤT LỢI {bat_loi} (Hazen-Williams, C = 120)", 2.8, "trai")
d0, i0 = MUC[bat_loi]
Qt, Pt = H7[tia[TANG[i0]]]
ds0 = tuyen(d0, i0)
tt = mat_ap(ds0, Qt)
hang = [[n, str(D), so(L), so(K), so(p.van_toc(Qt, D), 2), so(a, 2), so(c, 2)] for (n, D, L, K), (a, c) in zip(ds0, tt)]
h_ong, zb = sum(map(sum, tt)), TANG_Z[TANG[i0]]
s.bang("F-TABL", (bx0, 28300), [72, 24, 30, 30, 30, 32, 34], [["ĐOẠN", "DN", "L (m)", "TỔNG K", "v (m/s)", "h dọc (m)", "h cục bộ (m)"], *hang], cao=6.5, lop_chu=T)
y = 28300 - 650 * (len(hang) + 1) - 300
s.chu(T, (bx0, y), f"Q = {so(Qt)} L/s. K: cút 0,9; tê thẳng 0,6; tê rẽ 1,8; van chặn 0,2; côn thu 0,5; van góc DN50 5,0 (trị số sổ tay thủy lực).", 2, "trai")
y -= 400
s.bang("F-TABL", (bx0, y), [150, 102], [
    ["CỘT ÁP TẠI ĐẦU ĐẨY BƠM", "m CỘT NƯỚC"],
    [f"Áp tại họng: tia {tia[TANG[i0]]} m, lăng 13, vòi 20 m ({so(Pt, 3)} MPa, Bảng H.7)", so(Pt * MPA, 2)],
    [f"Chênh cao: họng +{so(zb, 2)}, sàn nhà bơm {so(Z_BOM, 2)}", so(zb - Z_BOM, 2)],
    ["Tổn thất dọc đường và cục bộ", so(h_ong, 2)],
    ["Cộng", f"{so(CAN[bat_loi], 2)}, lấy {so(H_BOM)}"],
    ["Lưu lượng lớn nhất khi họng gần bơm mở", f"{so(Q_BOM, 2)} L/s"],
    [f"Nước dự trữ: {so(Q_BOM, 2)} L/s x 60 min", f"{so(V)} m³"]], cao=6.5, lop_chu=T)
y -= 650 * 7 + 500
s.bang("F-TABL", (bx0, y), [30, 32, 52, 46, 46, 46], [
    ["HỌNG", "z (m)", "TRẦN CAO NHẤT (m)", "TIA ĐẶC (m)", "CẦN (MPa)", "CÓ (MPa)"],
    *[[n, f"+{so(z, 2)}", so(cao_khu[t]), str(tia[t]), so(H7[tia[t]][1], 3), so(thuc[n][0] / MPA, 3)] for n, t, z in HONG]], cao=6.5, lop_chu=T)
y -= 650 * 7 + 500
for i, c in enumerate(("GHI CHÚ",
                       "1. Bơm khởi động từ xa bằng nút ấn tại từng tủ và tự động khi tụt áp đường ống; không đặt bể áp lực (H.2.8).",
                       f"2. Cột áp bơm khi khóa van ≤ {so(H_GIAM)} m thì không cần giảm áp ở họng; cao hơn phải giảm áp tại tủ (H.2.6).",
                       "3. Tầng 2, 3 đặt tủ, ống đứng đúng vị trí tầng 1. Đồ đạc tầng 2, 3 giả định như tầng 1.",
                       f"4. Ống treo +{so(Z_TREO, 3)}, dưới đáy dầm trục +3,500. Ống đứng Đ1 nằm trong WC nam, sau lưng tủ.",
                       "5. Trong trạm chỉ tính 5 m ống DN80 dọc đường; phụ kiện trong trạm do TB-SD cộng.",
                       f"6. Họng chờ: tường Tây, tâm +{so(Z_TIEP, 3)}, ống nối DN80, van một chiều, van chặn khóa MỞ có kim báo. Có biển ghi khu vực phục vụ.",
                       f"7. Trụ cho xe lấy nước: chỉ mở khi không còn dùng họng trong nhà. Nhánh trụ DN80, L = {so(dai(NGAM_TRU))} m, mất {so(sum(H_TRU))} m ở {so(Q_BOM, 2)} L/s.",
                       f"8. Ống ngầm: tim {so(Z_NGAM, 2)}, đất phủ {so(PHU)} m, không nằm dưới đường xe. Trị số 0,7 m là thiết kế chọn, chưa có bản gốc quy định.")):
    s.chu(T, (bx0, y - 460 * i), c, 2.5 if i == 0 else 2, "trai")

for i, (kh, chu) in enumerate((("van-chan", "van chặn"), ("van-1-chieu", "van một chiều"), ("ap-ke", "áp kế"), ("bom", "bơm chữa cháy"))):
    s.khoi("F-PUMP", kh, (bx0 + 300 + 6000 * i, 5700), ty_le=.8, chu_thich=True)
    s.chu(T, (bx0 + 750 + 6000 * i, 5700), chu, TC, "trai")
s.chu(T, (bx0, 6600), "KÝ HIỆU", 2.5, "trai")

# ================= BẢN KHAI
V10 = "QCVN 10:2025/BCA "
R = lambda muc, dieu, trich, can, tk, dat: {"muc": muc, "can_cu": V10 + dieu, "trich": trich, "yeu_cau": can, "thiet_ke": tk, "dat": dat}
b.khai("hong-nuoc", [
    R("Phải trang bị", "Bảng B.1 mục 1.7", "Thư viện; nhà văn hóa, trung tâm hội nghị, nhà", "thư viện, tổng sàn ≥ 1 500 m²", f"có; tổng sàn {ct['dt_san_m2']} m²", ct["dt_san_m2"] >= 1500),
    R("Số tia, lưu lượng mỗi tia", "Bảng H.5 mục 4", "≤ 10 tầng và khối tích ≤ 25 000 m3 1 2,5", "1 tia, ≥ 2,5 L/s", f"1 tia, {so(min(H7[c][0] for c in tia.values()))} đến {so(H7[tia['T1']][0])} L/s", ct["so_tang"] <= 10 and ct["khoi_tich_m3"] <= 25000 and min(H7[c][0] for c in tia.values()) >= 2.5),
    R("Chiều cao tia đặc", "H.2.7", "phải bằng chiều cao của khu vực, tính từ sàn đến điểm cao nhất của xà", "tầng 1/2/3: " + "/".join(so(cao_khu[t]) for t in TANG) + " m (tới đỉnh vòm ô thông tầng), không dưới 6 m", "/".join(str(tia[t]) for t in TANG) + " m", all(tia[t] >= max(6, cao_khu[t]) for t in TANG)),
    R("Áp tại họng bất lợi", "Bảng H.7", "16 3,2 0,316 0,322 0,328", f"{so(H7[16][1], 3)} MPa (DN50, lăng 13, vòi 20 m, tia 16 m)", f"{bat_loi}: {so(thuc[bat_loi][0] / MPA, 3)} MPa", all(thuc[n][0] / MPA >= H7[tia[t]][1] for n, t, _ in HONG)),
    R("Cỡ họng", "H.2.7 chú thích 2", "Để nhận tia nước đặc lưu lượng đến 4 L/s thì sử dụng họng nước chữa cháy DN 50", "DN50 khi ≤ 4 L/s", f"DN50, lớn nhất {so(Q_BOM, 2)} L/s", Q_BOM <= 4),
    R("Tầm với mọi điểm, ba tầng", "H.2.7", "bán kính hoạt động của tia nước đặc", f"đường kéo vòi ≤ 20 + {so(TIA_BANG)} = {so(VOI_TOI)} m, đoạn phun không xuyên tường", f"xa nhất {so(XA)} m", XA <= VOI_TOI and tia_vuong == 0),
    R("Áp dư giữa van và đầu nối", "H.2.6", "lớn hơn 0,45 MPa thì phải có giải pháp giảm áp lực dư", "≤ 0,45 MPa", f"{so(P_MAX, 3)} MPa khi bơm ở {so(H_BOM)} m", P_MAX <= .45),
    R("Áp tĩnh họng thấp nhất", "H.2.6", "đặt ở mức nước thấp nhất không được vượt quá 0,6 MPa", "≤ 0,6 MPa; quá 0,45 MPa phải giảm áp", f"{so(P_TINH, 3)} MPa khi bơm khóa van, bể đầy (đầu đẩy {so(H_KHOA_DAY, 2)} m theo TB-SD)", P_TINH <= .45),
    R("Khởi động bơm", "H.2.8", "Khi lắp đặt hệ thống họng nước chữa cháy trong nhà được điều khiển tự động thì không cần xem xét đến bể nước áp lực", "tự động hoặc từ xa; nếu không phải có bể áp lực", "tự động theo tụt áp và nút ấn tại tủ", True),
    R("Thời gian", "H.2.9", "thời gian làm việc của họng nước là 1 h", "1 h", f"60 min, {so(V)} m³", True),
    R("Cao miệng họng", "H.2.12", "1,20 m ± 0,15 m so với mặt sàn", "1,20 ± 0,15 m", f"{so(Z_HONG, 2)} m", abs(Z_HONG - 1.2) <= .15),
    R("Họng chờ tiếp nước", "H.2.13", "phải có họng chờ tiếp nước lắp đặt ở ngoài nhà", "ngoài nhà, ≥ DN65, van một chiều, thể hiện đóng/mở", f"tường Tây ({TIEP[0]}, {TIEP[1]}), không có lam, xe tới theo đường nội bộ; 2 x DN65, tâm +{so(Z_TIEP, 3)}, ống nối DN80; van một chiều; van chặn khóa mở có kim báo", True),
    R("Họng cho xe lấy nước (QCVN 10)", "H.2.19", "hệ thống họng nước chữa cháy và hệ thống chữa cháy sprinkler tự động phải có đường ống kết nối từ trạm bơm", "viết cho nhà có cả họng nước và sprinkler; nhà này không có sprinkler", "vẫn đặt, theo mức của QCVN 06", True),
    {**R("Trụ cho xe lấy nước (QCVN 06)", "", "trụ cấp nước chữa cháy loại 03 cửa hoặc loại 02 cửa DN65 đặt ở vị trí mặt bên ngoài tường công trình", "≥ 1 trụ 2 cửa DN65 nối từ trạm bơm, mặt ngoài, phía đường", f"1 trụ 2 cửa DN65 đứng riêng trước mặt Nam ({TRU[0]}, {TRU[1]}), DN80 L = {so(dai(NGAM_TRU))} m; chỉ mở khi không còn dùng họng trong nhà", True), "can_cu": "QCVN 06:2022/BXD 5.1.4.8"},
    R("Vị trí trụ cho xe lấy nước", "H.1.4.6", "không lớn hơn 2,5 m đến mép đường, nhưng không gần hơn 1 m đến tường ngôi nhà", "≤ 2,5 m tới mép đường, ≥ 1 m tới tường", f"{so(TRU_DUONG, 2)} m tới mép đường nội bộ, {so(TRU_TUONG, 2)} m tới tường", TRU_DUONG <= 2.5 and TRU_TUONG >= 1),
    R("Miễn cấp nước ngoài nhà", "2.3.2", "nằm trong bán kính 400 m tính từ trụ cấp nước chữa cháy", "trụ ≤ 400 m tới mọi điểm của nhà, đủ 15 L/s (Bảng H.2)", f"trụ công cộng cách góc Tây Nam 60 m, tới góc xa nhất ≤ {so(TRU_XA, 0)} m, bảo đảm 15 L/s", TRU_XA <= 400),
    R("Vị trí tủ", "H.2.14", "tại các sảnh, hành lang, lối đi và những chỗ dễ tiếp cận khác", "cạnh lối vào buồng thang, sảnh; không cản thoát nạn", "cạnh lối vào thang 1; cạnh lối vào sảnh thang máy và thang 2; ngoài vùng mở cửa", not cua_vuong),
    R("Van cô lập", "H.2.17", "mỗi đoạn ống chỉ khóa nhiều nhất là 5 họng nước chữa cháy trên cùng một tầng", "≤ 5 họng/tầng", "van DN65 từng ống đứng: 1 họng/tầng; nhánh trụ có van DN80 khóa mở tại tê để cô lập", True),
    R("Phương án trang bị", "H.2.18", "Phương án 1: sử dụng các họng nước chữa cháy lưu lượng trung bình", "phương án 1 cho mọi công trình", "họng DN50, trên 1,5 L/s", min(H7[c][0] for c in tia.values()) > 1.5)],
    thong_so={"dem": {"hong-nuoc": len(TU), "hong-tiep": 1, "tru-nuoc": 1, "van-chan": len(VAN_CHAN)}, "so_tia": 1, "tong_so_hong": len(HONG), "xa_nhat_m": XA, "hong_bat_loi": bat_loi, "lang_mm": 13, "voi_m": VOI},
    giao={"bom-be": {"Q_Ls": Q_BOM, "H_m": H_BOM, "t_ph": 60, "dong_thoi": True, "H_khoa_van_max_m": round(H_GIAM, 1), "h_tram_da_tinh_m": round(p.ton_that(Q_BOM, 80, L_TRAM), 3),
                     "ghi": "H tính từ sàn nhà bơm -0,450, đã gồm tổn thất dọc 5 m ống DN80 trong trạm, CHƯA gồm phụ kiện trong trạm; ống ra DN80; thêm nhánh DN80 tới trụ cho xe lấy nước"},
          "dien": {"P_kW": 0}, "lien_dong": [["nút ấn", "bơm chữa cháy"], ["tụt áp đường ống", "bơm chữa cháy"]]},
    can_quyet=[
        f"Chiều cao tia ở ô thông tầng. Đang lấy tới đỉnh vòm +{so(dinh)} (tia 16 m, {so(H7[16][0])} L/s, H = {so(H_BOM)} m). Nếu cơ quan thẩm duyệt cho tính tới trần tầng (tia 6 m, lăng 16: 2,6 L/s, 0,100 MPa) thì bơm nhỏ đi, nhưng họng tầng 1 không phun tới mái ô thông tầng.",
        f"Phòng thảo luận 106, ba tầng. Nếu có thiết bị nghe nhìn để hội thảo, sinh hoạt thì Bảng H.5 mục 3 (≤ 300 chỗ) đòi 2 tia x 2,5 L/s, từ 2 tủ ở 2 ống đứng khác nhau (H.2.11). HN1.1 cách điểm xa nhất của phòng {so(xa106)} m, quá tầm {so(VOI_TOI)} m, nên phải thêm ống đứng Đ3 và 3 tủ gần cửa D5; lưu lượng thành khoảng {so(Q2)} L/s, nước {so(Q2 * 3.6)} m³, H vẫn khoảng {so(H_BOM)} m (họng còn {so(a2 / MPA, 2)} MPa). Đang vẽ 1 tia, coi 106 không có thiết bị nghe nhìn: cần chủ đầu tư xác nhận.",
        f"Giữ hay bỏ trụ cho xe lấy nước ({TRU[0]}, {TRU[1]}). QCVN 10 H.2.19 viết cho nhà có họng nước VÀ sprinkler (nhà này không có sprinkler); QCVN 06 5.1.4.8 viết họng nước CŨNG NHƯ sprinkler. Đang giữ theo QCVN 06. Hệ quả nếu giữ: bơm chỉ có {so(Q_BOM, 2)} L/s, mở một cửa DN65 thì họng HN1.1 chỉ còn khoảng 0,7 L/s (số của thẩm định), nên chỉ mở khi không còn dùng họng trong nhà; muốn dùng đồng thời phải tăng bơm và bể. Nếu bỏ: bớt trụ, van và {so(dai(NGAM_TRU), 0)} m ống DN80; xe lấy nước từ trụ công cộng 15 L/s.",
        "Khởi động bơm theo tụt áp cần bơm bù áp. Nút ấn tại tủ là bắt buộc theo QCVN 06 5.3.3; bỏ phần tự động thì bỏ được bơm bù nhưng người dùng phải nhớ ấn nút."])
