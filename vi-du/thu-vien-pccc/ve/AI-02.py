# AI-02: thoát nạn, đèn chỉ dẫn, chiếu sáng sự cố. Hình TN-T1, TN-BANG
import math
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

CT = k.d["pccc"]["cong_trinh"]
P = {q["ma"]: q for q in k.phong("T1")}
tam = lambda c: ((c["a"][0] + c["b"][0]) / 2, (c["a"][1] + c["b"][1]) / 2)
vn = lambda v, n=2: f"{v:.{n}f}".replace(".", ",")
dv = lambda ok: {True: "ĐẠT", False: "KHÔNG", None: "CHƯA RÕ"}[ok]


def cua(ma, tuong=None, tang="T1"):
    return [c for c in k.cua(tang) if c["ma"] == ma and tuong in (None, c["tuong"])]


# ---- số quy định (đã mở văn bản) và số giả định
NG_M = 165            # người/m, bậc II: QCVN 06 G.2.1.1, G.5
L_MAX = 30            # m, Bảng G.2a hàng 2, mật độ ≤ 2: trị nhỏ nhất trong các bảng áp dụng được
B_MIN = 1200          # mm, 3.2.9: lối ra cho hơn 50 người
KHUON, CANH = 50, 40  # giả định: khuôn mỗi bên, chiều dày mỗi cánh mở 90 độ
VE = 1500             # rộng vế thang theo bản kiến trúc (thu-vien AI-02)
thong = lambda c: c["rong"] - (2 * KHUON + CANH * c["canh"] if c["loai"] == "di" else 0)

D1 = sorted(cua("D1"), key=lambda c: tam(c)[0])
TH1, TH2, RA1, RA2 = cua("D2", "W5")[0], cua("D2", "W12")[0], cua("D3", "W4")[0], cua("D3", "W2")[0]
D5, LT = cua("D5")[0], cua("LT")[0]
suc = lambda *ds: int(NG_M * min(ds) / 1000)
Q1, QT1, QT2 = suc(thong(D1[0])), suc(thong(TH1), VE, thong(RA1)), suc(thong(TH2), VE, thong(RA2))

# ---- số người: A = Bảng G.9; B = số lớn hơn của chỗ ngồi đếm trên MB-T1 và hệ số hàng 2 (sảnh), 10 (thư viện)
HS = {"101": 3.0, "102": 1.5, "103": 7.0, "104": 1.5, "105": 1.5, "106": 1.5}
CHO = {"101": 14, "102": 57, "103": 5, "104": 48, "105": 44, "106": 24}
MO = ["101", "102", "103", "104", "105"]              # thông nhau, không tường ngăn: một gian phòng
ng = lambda S, hs: math.ceil(S / hs - 1e-9)
A1 = {m: ng(P[m]["dt"], HS[m]) for m in HS}
B1 = {m: max(CHO[m], ng(P[m]["dt"], 3.0 if m == "101" else 7.0)) for m in HS}
S101 = P["101"]["dt"] - k.o_trong("T2")[0].area / 1e6  # tầng 2, 3 trừ ô thông tầng
A2 = sum(A1.values()) - A1["101"] + ng(S101, HS["101"])
NA, NB = sum(A1.values()), sum(B1.values())
CHAN2 = 200                                           # phương án B: số người tối đa đăng ký cho mỗi tầng 2, 3

# ---- khoảng cách đi bộ tầng 1: không tính thang 2 vì phải đi qua sảnh thang máy (3.3.3)
NUA_LOI = 350                                         # lối đi trống ít nhất 0,7 m (3.3.6, lối tới chỗ làm việc đơn lẻ)
pd = type(p)(k, {"T1": p.vat["T1"], "T2": p.vat["T1"]})   # tầng 2, 3 chưa có bản đồ đạc: mượn của tầng 1
di = lambda tang, ds: pd.duong_di(tang, ds, than=NUA_LOI)
dich = [tam(c) for c in D1] + [tam(TH1)]
r = di("T1", dich)
XA = {m: r.xa_nhat(P[m]["long"]) for m in HS}
r106 = di("T1", [tam(D5)])
XA106 = r106.xa_nhat(P["106"]["long"])
# khi D2 chưa nới, chỉ hai cửa D1 đủ điều kiện
rD1 = di("T1", dich[:2])
LD1 = max(rD1.xa_nhat(P[m]["long"])[0] for m in HS)
# lối đi trống 1,2 m giữa đồ đạc: nới vật cản 0,6 m mà mọi khu vẫn tới được lối ra
rong = pd.duong_di("T1", dich, than=B_MIN / 2)
L12 = max(rong.xa_nhat(P[m]["long"])[0] for m in HS)
LOI12 = math.isfinite(L12)
r2, r2x = di("T2", [tam(TH1), tam(TH2)]), di("T2", [tam(TH1)])
X2 = max(r2.xa_nhat(p.phong("T2", m)) for m in HS)
X2x = max(r2x.xa_nhat(p.phong("T2", m)) for m in HS)
Lmax = max(XA[m][0] for m in HS)
mx = max(XA, key=lambda m: XA[m][0])

# ---- phân tán: nối hai cạnh xa nhất, so với nửa đường chéo tầng
x0, y0, x1, y1 = k.bien("T1")
NUA = math.hypot(x1 - x0, y1 - y0) / 2000
xa_canh = lambda c, d: max(math.dist(a, b_) for a in (c["a"], c["b"]) for b_ in (d["a"], d["b"])) / 1000
PT1, PT2, PTD1 = xa_canh(TH1, D1[1]), xa_canh(TH1, TH2), xa_canh(*D1)

trong_ = unary_union([p.khu("T1", *MO)]).difference(unary_union(p.vat["T1"])).area / 1e6
MATDO = NA / trong_
con1 = Q1 + QT1                      # một cửa D1 bị chặn, không kể thang 2
con2 = min(QT1, QT2)                                  # một buồng thang bị chặn
print("người", A1, B1, NA, NB, A2, "| sức thoát", Q1, QT1, QT2, "còn", con1, con2)
print("xa", {m: XA[m][0] for m in XA}, "106 tới D5", XA106[0], "| tầng 2", X2, "chỉ thang 1", X2x, "| tầng 1 chỉ D1", LD1)
print("phân tán", round(NUA, 1), round(PT1, 1), round(PT2, 1), round(PTD1, 1), "| mật độ", round(MATDO, 2), "| theo lối 1,2 m:", L12)

# =================== TN-T1
h = b.hinh("TN-T1")
TX, TB = "F-TEXT", "F-TABL"


def mui(lop, a, c, co=260):
    g = math.atan2(c[1] - a[1], c[0] - a[0])
    h.to(lop, [c, *[(c[0] - co * math.cos(g + s), c[1] - co * math.sin(g + s)) for s in (.38, -.38)]], "SOLID", rgb="#7dffb0")


# đường dài nhất từng khu, mét ghi cạnh điểm đầu
NHAN = {"101": (-1300, 250), "102": (-1400, 0), "103": (-1650, 0), "104": (-700, -950), "105": (500, 950), "106": (-1300, 680)}
TUYEN = {}
for m in HS:
    d = TUYEN[m] = r.duong(XA[m][1])
    h.to("F-PATH", [(d[0][0] + 140 * math.cos(i * math.pi / 8), d[0][1] + 140 * math.sin(i * math.pi / 8)) for i in range(16)], "SOLID", rgb="#7dffb0")
    h.net("F-PATH", d)
    mui("F-PATH", d[-2], d[-1])
    q = (d[0][0] + NHAN[m][0], d[0][1] + NHAN[m][1])
    h.chu("F-PATH", q, f"{vn(XA[m][0], 1)} m", 3 if m == mx else 2.5)
# qua buồng thang ra ngoài
for c, e, s in ((TH1, RA1, -1), (TH2, RA2, 1)):
    a, z = tam(c), tam(e)
    g = (a[0], z[1]) if s < 0 else (a[0] + 1900, z[1])
    d = [a, g, (z[0] + s * 1300, z[1])] if s < 0 else [a, (a[0] + 1400, a[1] - 100), g, (z[0] + s * 1300, z[1])]
    h.net("F-PATH", d)
    mui("F-PATH", d[-2], d[-1])
for c in D1:
    h.net("F-PATH", tam(c), (tam(c)[0], -1300))
    mui("F-PATH", tam(c), (tam(c)[0], -1300))

# đèn chỉ dẫn: mũi tên trong ký hiệu theo hướng đi
EXIT = [((tam(D1[0])[0], 420), -90), ((tam(D1[1])[0], 420), -90), ((tam(TH1)[0], 15450), 90), ((620, tam(RA1)[1]), 180),
        ((tam(LT)[0], 15450), 90), ((42050, tam(TH2)[1]), 0), ((47380, tam(RA2)[1]), 0), ((tam(D5)[0], 16620), -90)]
HUONG = [((24000, 7400), -90), ((32000, 15400), 180), ((40000, 7500), 180), ((20000, 16000), -90)]   # treo, hai mặt
for q, g in EXIT + HUONG:
    h.khoi("F-EGRS", "den-exit", q, g)
# đèn sự cố: gắn cột, tường, cao 2,7 m
SC = [(x, y) for y in (420, 8550) for x in (600, 8000, 16000, 24000, 32000, 40000, 46900)] + [
    (600, 13900), (8000, 15400), (16000, 15400), (24000, 15400), (37000, 15600), (47400, 13900), (16000, 23450), (24000, 23450), (12600, 20000), (29500, 20000),
    (30500, 20000), (37500, 20000), (39200, 16500), (46500, 16500), (44600, 23000), (3400, 16500), (3200, 23000), (6000, 20800), (10000, 20800),
    (-500, 19000), (48500, 19000), (24000, -700)]
for q in SC:
    h.khoi("F-EGRS", "den-su-co", q)

# kiểm đèn: nhìn thấy đèn chỉ dẫn, phủ đèn sự cố
can = unary_union([k.tuong_lien("T1"), *[q for _, q in k.cot()]])
khu = p.khu("T1", *MO)
thay = (0, None)
for m in [*HS, "107", "108", "111"]:
    g = P[m]["long"]
    a0, b0, a1, b1 = g.bounds
    for i in range(int((a1 - a0) // 1000) + 1):
        for j in range(int((b1 - b0) // 1000) + 1):
            q = (a0 + 400 + i * 1000, b0 + 400 + j * 1000)
            if g.contains(Point(q)):
                d = min((math.dist(q, e) for e, _ in EXIT + HUONG if not LineString([q, e]).intersects(can)), default=math.inf)
                thay = max(thay, (d, q))
diem_d = [LineString(TUYEN[m]).interpolate(s).coords[0] for m in HS for s in range(0, int(LineString(TUYEN[m]).length), 500)]
DUONG_SC = max(min(math.dist(q, e) for e in SC if not LineString([q, e]).intersects(k.tuong_lien("T1"))) for q in diem_d) / 1000
PHU = {m: p.phu(g, SC, 5.7)["xa_nhat_m"] for m, g in [("khu", khu), *[(m, P[m]["long"]) for m in ("106", "107", "108", "109", "110", "111")]]}
lux = lambda d, I=100, z=2.7: I * z / (d * d + z * z) ** 1.5   # một đèn, cường độ I (cd), cao z
print("thấy đèn chỉ dẫn xa nhất", round(thay[0] / 1000, 1), thay[1], "| đèn sự cố: trên đường", round(DUONG_SC, 2), vn(lux(DUONG_SC)), "lux; khu", PHU)

# kích thước ô cửa và nhãn lối ra
h.kt_ngang([D1[0]["a"][0], D1[0]["b"][0], D1[1]["a"][0], D1[1]["b"][0]], -2200, -1400, "F-DIMS")
h.kt_dung(sorted([RA1["a"][1], RA1["b"][1]]), -2000, -300, "F-DIMS")
h.kt_dung(sorted([RA2["a"][1], RA2["b"][1]]), 50000, 48300, "F-DIMS")


def nhan(so, q, dong, can, neo):
    """Số hiệu lối ra trong vòng tròn, các dòng chữ bên cạnh, nét dẫn tới cửa."""
    s = 1 if can == "trai" else -1
    h.tron(TX, q, 330)
    h.chu(TX, q, so, 2.5)
    for i, t in enumerate(dong):
        h.chu(TX, (q[0] + s * 480, q[1] + (len(dong) - 1) * 190 - i * 380), t, 2.2, can)
    g = math.atan2(neo[1] - q[1], neo[0] - q[0])
    h.net(TX, (q[0] + 330 * math.cos(g), q[1] + 330 * math.sin(g)), neo)


nhan("L1", (19800, -2200), ["D1 · thông thủy " + vn(thong(D1[0]) / 1000) + " m", f"tối đa {Q1} người"], "phai", (21900, -500))
nhan("L2", (28300, -2200), ["D1 · thông thủy " + vn(thong(D1[1]) / 1000) + " m", f"tối đa {Q1} người"], "trai", (26100, -500))
nhan("L3", (-1500, 13300), ["D2 · thang 1 · thông thủy", vn(thong(TH1) / 1000) + " m < 1,2 m", f"tối đa {QT1} người"], "phai", (1150, 15900))
nhan("L4", (-3300, 20300), ["D3 · thông thủy " + vn(thong(RA1) / 1000) + " m", f"tối đa {suc(thong(RA1))} người"], "phai", (-250, 18300))
nhan("L5", (43300, 26400), ["D2 · thang 2, thông thủy " + vn(thong(TH2) / 1000) + " m", "chỉ tính là lối thoát khi", "cửa tầng thang máy ≥ E 30"], "trai", (42560, 18900))
nhan("L6", (50800, 20300), ["D3 · thông thủy " + vn(thong(RA2) / 1000) + " m", f"tối đa {suc(thong(RA2))} người"], "trai", (48250, 18200))
nhan("L7", (35400, 14700), ["D5: đổi chiều, mở ra sảnh"], "trai", (34500, 15850))

# phân tán
a_, b_ = max(((a, c) for a in (TH1["a"], TH1["b"]) for c in (D1[1]["a"], D1[1]["b"])), key=lambda q: math.dist(*q))
h.net("F-ZONE", a_, b_)
h.chu(TX, (17100, 6450), f"L3 - L2 cách nhau {vn(PT1, 1)} m ≥ {vn(NUA, 1)} m", 2, goc=math.degrees(math.atan2(b_[1] - a_[1], b_[0] - a_[0])))

# chú thích, bảng khoảng cách
Y = -7200
h.chu(TX, (-8500, Y + 500), "CHÚ THÍCH", 3, "trai")
CHU = [("den-exit", 0, f"Đèn chỉ dẫn lối ra, mũi tên theo hướng đi: {len(EXIT)} tại cửa, {len(HUONG)} treo hai mặt"),
       ("den-su-co", 0, f"Đèn chiếu sáng sự cố, pin riêng, cao 2,7 m: {len(SC)} bộ, ≥ 100 cd mỗi bộ")]
for i, (t, g, c) in enumerate(CHU):
    # ký hiệu mẫu vẽ bằng nét để không lẫn vào số đếm
    q = (-7900, Y - 500 - 800 * i)
    w, e = (350, 130) if i == 0 else (250, 90)
    h.hcn("F-EGRS", q[0] - w, q[1] - e, q[0] + w, q[1] + e)
    if i:
        for s in (-130, 130):
            h.tron("F-EGRS", (q[0] + s, q[1]), 70)
    else:
        h.net("F-EGRS", (q[0] - 230, q[1]), (q[0] + 230, q[1]))
        h.net("F-EGRS", (q[0] + 120, q[1] + 70), (q[0] + 230, q[1]), (q[0] + 120, q[1] - 70))
    h.chu(TX, (-7200, q[1]), c, 2.2, "trai")
q = Y - 2100
h.net("F-PATH", (-8400, q), (-7500, q))
mui("F-PATH", (-8400, q), (-7400, q))
h.chu(TX, (-7200, q), "Đường đi dài nhất từng khu, lối trống ≥ 0,7 m giữa đồ đạc, chưa tính thang 2", 2.2, "trai")
h.net("F-ZONE", (-8400, q - 800), (-7400, q - 800))
h.chu(TX, (-7200, q - 800), "Kiểm tra phân tán hai lối ra (3.2.8)", 2.2, "trai")
for i, t in enumerate([f"Bất lợi nhất: {P[mx]['ten'].lower()}, {vn(Lmax, 1)} m tới lối ra gần nhất, giới hạn {L_MAX} m.",
                       "D1, D3: cả hai cánh mở bằng thanh đẩy, không chốt cánh phụ.",
                       "D2: nới ô cửa lên 1400, cửa ngăn cháy EI 60, tự đóng, chèn kín khe."]):
    h.chu(TX, (-8500, q - 1700 - 550 * i), t, 2.2, "trai")
h.bang(TB, (21000, Y + 700), [14, 52, 22, 26, 26, 30, 30],
       [["Phòng", "Tên", "Người (A)", "Lối ra cần", "Có", "Giới hạn, m", "Xa nhất, m"]]
       + [[m, P[m]["ten"], A1[m], "", "", L_MAX, vn(XA[m][0], 1)] if m in MO else
          [m, P[m]["ten"], A1[m], 1, 1, L_MAX, vn(XA[m][0], 1)] for m in HS]
       + [["", "Cộng tầng 1", NA, 2, "3 + 1", L_MAX, vn(Lmax, 1)]], cao=6.2, lop_chu=TX)
h.chu(TX, (21000, Y - 4700), "101 đến 105 thông nhau, tính chung lối ra của tầng. “3 + 1”: thêm thang 2 khi cửa tầng thang máy ≥ E 30.", 2, "trai")
h.ten_hinh((24000, -14000), lop=TX)

# =================== khai
kn = CT["chieu_cao_pccc_m"]
s2 = cua("S2")[0]
DT_S2 = s2["rong"] * s2["cao"] / 1e6
n_ex, n_sc = len(EXIT) + len(HUONG), len(SC)
P_KW = round(k.d["pccc"]["cong_trinh"]["so_tang"] * (n_ex * 3 + n_sc * 8) / 1000, 2)
V06, V10 = "QCVN 06:2022/BXD ", "QCVN 10:2025/BCA "
Y_ = [  # mục, căn cứ, trích, cần, thiết kế, đạt
    ("Số lối ra tầng 1", V06 + "3.2.6.1", "Các tầng nhà sau đây phải có không ít hơn hai lối ra thoát nạn", "≥ 2", "2 cửa D1; thang 1 sau khi nới D2; thang 2 khi cửa thang máy E 30", len(D1) >= 2),
    ("Số lối ra tầng 2, 3", V06 + "3.3.3", "đáp ứng các yêu cầu như đối với bộ phận ngăn cháy", "≥ 2; cửa tầng thang máy E 30", "2 buồng thang; thang 2 qua sảnh thang máy, cửa tầng chưa rõ E", None),
    ("Số lối ra phòng 106", V06 + "3.2.5", "Các gian phòng có mặt đồng thời từ 50 người trở lên", "1 nếu < 50 người, ≤ 25 m", f"1 lối; {A1['106']} người; {vn(XA106[0], 1)} m tới D5", A1["106"] < 50 and XA106[0] <= 25),
    ("Phân tán tầng 1", V06 + "3.2.8", "đặt cách nhau một khoảng bằng hoặc lớn hơn một nửa chiều dài của đường chéo", f"≥ {vn(NUA, 1)} m", f"{vn(PT1, 1)} m: thang 1 (nới D2) - D1 phía Đông", PT1 >= NUA),
    ("Phân tán tầng 2, 3", V06 + "3.2.8", "đặt cách nhau một khoảng bằng hoặc lớn hơn một nửa chiều dài của đường chéo", f"≥ {vn(NUA, 1)} m", f"{vn(PT2, 1)} m (thang 1 - thang 2)", PT2 >= NUA),
    ("Khoảng cách tầng 1", V06 + "Bảng G.2a", "I, II, III 30 25 20 15 10", f"≤ {L_MAX} m (mật độ {vn(MATDO, 1)} ≤ 2)", f"{vn(Lmax, 1)} m từ phòng {mx}, chưa kể thang 2; {vn(LD1, 1)} m nếu chỉ tính D1", max(Lmax, LD1) <= L_MAX),
    ("Khoảng cách tầng 2, 3", V06 + "Bảng G.2a", "I, II, III 30 25 20 15 10", f"≤ {L_MAX} m", f"{vn(X2[0], 1)} m nếu thang 2 dùng được; {vn(X2x[0], 1)} m nếu không", None),
    ("Thông thủy D1, D3", V06 + "3.2.9", "chỉ được lấy bằng chiều rộng lối đi qua bên cánh mở", "≥ 1,2 m", f"D1 {vn(thong(D1[0]) / 1000)} m; D3 {vn(thong(RA1) / 1000)} m khi mở cả hai cánh", min(thong(D1[0]), thong(RA1), thong(RA2)) >= B_MIN),
    ("Thông thủy D2 vào buồng thang", V06 + "3.2.9", "số người thoát nạn lớn hơn 50 người", "≥ 1,2 m", f"{vn(thong(TH1) / 1000)} m (ô cửa 1,2 m trừ khuôn, cánh)", min(thong(TH1), thong(TH2)) >= B_MIN),
    ("Chiều mở D5, phòng 106", V06 + "3.2.10", "mở theo chiều lối thoát từ trong nhà ra ngoài", "Mở ra ngoài khi > 15 người", f"Khung cho mở vào trong; {A1['106']} người", A1["106"] <= 15 or D5["phia"] != "trai"),
    ("Chiều mở D1, D2, D3", V06 + "3.2.10", "mở theo chiều lối thoát từ trong nhà ra ngoài", "Mở theo chiều thoát", "D1, D3 mở ra ngoài nhà; D2 mở vào buồng thang", all(c["phia"] == "phai" for c in (*D1, RA1, RA2, TH2)) and TH1["phia"] == "trai"),
    ("Sức thoát tầng 1, một D1 bị chặn", V06 + "3.2.8", "Các lối ra còn lại phải bảo đảm khả năng thoát nạn an toàn cho tất cả số người", f"≥ {NA} người (phương án A)", f"{con1} người: D1 {Q1} + thang 1 {QT1}", con1 >= NA),
    ("Sức thoát tầng 2, 3, một thang bị chặn", V06 + "G.2.1.1", "Nhà có bậc chịu lửa I, II: 165 người/m", f"≥ {A2} người (phương án A)", f"{con2} người: D2 {vn(min(thong(TH1), thong(TH2)) / 1000)} m x 165", con2 >= A2),
    ("Chiều rộng vế thang", V06 + "3.4.1", "đối với nhà có số người trên tầng bất kỳ, trừ tầng một, lớn hơn 200 người", "≥ 1,2 m và ≥ cửa trên thang", f"{vn(VE / 1000)} m", VE >= max(B_MIN, thong(TH1), thong(RA1))),
    ("Loại buồng thang", V06 + "3.4.11", "có chiều cao PCCC tới 28 m", "L1 khi cao ≤ 28 m", f"L1; nhà cao {vn(kn)} m", kn <= 28),
    ("Lỗ lấy sáng buồng thang", V06 + "3.4.8", "nhỏ hơn 1,2 m2 trên các tường ngoài ở mỗi tầng", "≥ 1,2 m² mỗi tầng", f"S2: {vn(DT_S2)} m²", DT_S2 >= 1.2),
    ("Buồng thang ra ngoài", V06 + "3.4.7", "phải có lối ra ngoài trực tiếp tới khu đất liền kề nhà", "Trực tiếp", "D3 ở cả hai buồng thang", True if RA1 and RA2 else False),
    ("Cửa buồng thang D2", V06 + "3.2.11", "các cửa ra vào phải có cơ cấu tự đóng và khe cửa phải được chèn kín", "EI 60, tự đóng, kín khe", "Ghi yêu cầu trên bản vẽ; bảng cửa kiến trúc chưa có EI", None),
    ("Giật cấp ngoài cửa D3", V06 + "3.3.7", "bố trí bậc thang với số bậc không nhỏ hơn 3", "≥ 3 bậc hoặc dốc ≤ 1:6", "Nền ngoài thấp 0,45 m; khung chưa có bậc tại D3", None),
    ("Lối đi giữa đồ đạc", V06 + "3.3.6", "hơn 50 người – từ các gian phòng thuộc nhóm nguy hiểm cháy", "≥ 1,2 m", f"Mọi khu có lối trống 1,2 m tới lối ra, xa nhất {vn(L12, 2)} m" if LOI12 else "Có khu không có lối 1,2 m", LOI12),
    ("Đèn chỉ dẫn", "TCVN 13456", "chưa có bản gốc", "Từ mọi điểm thấy 1 đèn", f"{n_ex} bộ; đèn gần nhất nhìn thấy ≤ {vn(thay[0] / 1000, 1)} m", None),
    ("Chiếu sáng sự cố", "TCVN 13456", "chưa có bản gốc", "≥ 1 lux trên đường thoát", f"{n_sc} bộ; trên đường ≤ {vn(DUONG_SC, 1)} m, {vn(lux(DUONG_SC), 1)} lux; pin 2 h", None),
    ("Loa thông báo", V10 + "Bảng G.1", "Cao trên 10 tầng hoặc có từ 2 tầng", "Chỉ khi > 10 tầng hoặc ≥ 2 hầm", f"Không bắt buộc ({CT['so_tang']} tầng, không hầm); dùng chuông báo cháy", CT["so_tang"] <= 10),
]
b.khai("thoat-nan", [dict(zip(("muc", "can_cu", "trich", "yeu_cau", "thiet_ke", "dat", "sua_kt"), (*y, y[5] is False))) for y in Y_],
       thong_so={"dem": {"den-exit": n_ex, "den-su-co": n_sc}, "nguoi_T1": NA, "nguoi_T2_T3_moi_tang": A2, "nguoi_T1_phuong_an_B": NB,
                 "khoang_cach_max_m": Lmax, "P_ghi": "ước cho 3 tầng: 3 W mỗi đèn chỉ dẫn, 8 W mỗi đèn sự cố"},
       giao={"dien": {"P_kW": P_KW}, "lien_dong": [["báo cháy", "cửa từ, khóa điện"], ["mất điện lưới", "cửa từ, khóa điện"], ["báo cháy", "loa, chuông, đèn"],
                                                   ["mất điện lưới", "loa, chuông, đèn"], ["báo cháy", "thang máy"]]},
       can_quyet=[
           f"Số người. A: phòng đọc 1,5 m²/người (Bảng G.9 hàng 3), tầng 1 {NA}, tầng 2 và 3 mỗi tầng {A2}: phải thêm thang thứ ba, cửa D2, D3 thông thủy ≥ {vn(math.ceil(A2 / NG_M / 2 * 100) / 100)} m. "
           f"B: chủ đầu tư chốt số người theo thiết kế được duyệt (G.3), tầng 1 {NB}, tầng 2 và 3 tối đa {CHAN2} mỗi tầng: giữ hai thang, chỉ nới D2. Đang tính theo A.",
           "Cửa D2 vào hai buồng thang: nới ô cửa từ 1200 lên ≥ 1400, hai cánh, cả ba tầng; thông thủy 1,22 m, 201 người mỗi thang. Không nới thì sai 3.2.9 ở cả hai phương án.",
           "Cửa D5 phòng 106: đổi chiều mở ra sảnh, cả ba tầng; nếu giữ mở vào trong thì phòng không được quá 15 người.",
           f"Thang 2 đi qua sảnh thang máy: cửa tầng thang máy phải ≥ E 30, giếng bao che ngăn cháy loại 1. Không làm được thì phải mở lối riêng vào thang 2; nếu không tầng 2, 3 chỉ còn một lối ra, đường đi tới {vn(X2x[0], 1)} m.",
           f"Hai cửa D1 cách nhau {vn(PTD1, 1)} m (< 7 m): một đám cháy ở sảnh có thể chặn cả hai. Khi đó tầng 1 còn {QT1 + QT2} người theo hai thang, dưới {NA} (A), trên {NB} (B, khi thang 2 dùng được).",
           "Ngoài cửa D3: bổ sung chiếu tới và 3 bậc 150 hoặc đường dốc ≤ 1:6 xuống nền -0,450.",
           "Phòng đọc thông tầng trên 5 000 m³: Bảng G.2b hàng 2 yêu cầu luận chứng riêng nếu coi ba tầng là một gian. Đang áp 30 m cho từng tầng, không lớn hơn trị số nào của Bảng G.2b hàng 1, 2 cho bậc II.",
           f"Khoảng cách tầng 1 chỉ dư {vn(L_MAX - Lmax, 1)} m; nếu bắt buộc đi theo lối rộng 1,2 m thì xa nhất {vn(L12, 2)} m khi chưa tính thang 2. Cho thang 2 đủ điều kiện (E 30) thì hết vướng; đồ đạc đổi chỗ phải đo lại.",
           "Cần bản gốc TCVN 13456: kiểm lại độ rọi, thời gian pin (đang lấy 1 lux, 2 h), cỡ và khoảng nhìn của đèn chỉ dẫn."])

# =================== TN-BANG
h = b.hinh("TN-BANG")
de = lambda x, y, t: h.chu(TX, (x, y), t, 3, "trai")
X, y = 700, 29300
de(X, y, "1. SỐ NGƯỜI, SỐ LỐI RA, KHOẢNG CÁCH TẦNG 1")
h.bang(TB, (X, y - 400), [13, 50, 20, 26, 22, 22, 22, 24, 20, 28, 28],
       [["Phòng", "Tên", "S, m²", "m²/người", "Người A", "Chỗ ngồi", "Người B", "Lối ra cần", "Có", "Giới hạn, m", "Xa nhất, m"]]
       + [[m, P[m]["ten"], vn(P[m]["dt"], 1), vn(HS[m], 1), A1[m], CHO[m], B1[m], "" if m in MO else 1, "" if m in MO else 1, L_MAX, vn(XA[m][0], 1)] for m in HS]
       + [["", "Cộng tầng 1", vn(sum(P[m]["dt"] for m in HS), 1), "", NA, sum(CHO.values()), NB, 2, "3 + 1", L_MAX, vn(Lmax, 1)]], cao=6.2, lop_chu=TX)
y -= 400 + 8 * 620 + 750
de(X, y, "2. LỐI RA: ĐIỀU KIỆN VÀ SỨC THOÁT (165 người/m, bậc chịu lửa II)")
ra = [("L1, L2", "D1, mỗi cửa", D1[0], "Ngoài nhà", "Có, mở cả hai cánh"), ("L3", "D2 vào thang 1", TH1, "Vào buồng thang", "Chưa: hẹp hơn 1,2 m"),
      ("L4", "D3 thang 1", RA1, "Ngoài nhà", "Có, mở cả hai cánh"), ("L5", "D2 vào thang 2", TH2, "Vào buồng thang", "Chưa: hẹp; cửa thang máy E 30"),
      ("L6", "D3 thang 2", RA2, "Ngoài nhà", "Có, mở cả hai cánh"), ("L7", "D5 phòng 106", D5, "Vào phòng", "Chưa: sai chiều mở")]
h.bang(TB, (X, y - 400), [16, 42, 24, 30, 42, 62, 32, 27],
       [["Số", "Lối ra", "Ô cửa, mm", "Thông thủy, m", "Mở về phía", "Đủ điều kiện", "Tối đa, người", "Nới tới, mm"]]
       + [[s, t, c["rong"], vn(thong(c) / 1000), m, d, suc(thong(c)), 1400 if s in ("L3", "L5") else ""] for s, t, c, m, d in ra], cao=6.2, lop_chu=TX)
y -= 400 + 7 * 620 + 750
de(X, y, "3. KHI MỘT LỐI RA BỊ CHẶN (QCVN 06, 3.2.8)")
sau = suc(1400 - 2 * KHUON - 2 * CANH)
h.bang(TB, (X, y - 400), [62, 42, 30, 36, 30, 36, 39],
       [["Trường hợp", "Bị chặn", "Còn, người", "A cần, người", "A", "B cần, người", "B"],
        ["Tầng 1, theo khung", "Một cửa D1", con1, NA, dv(con1 >= NA), NB, dv(con1 >= NB)],
        ["Tầng 1, D2 nới, thang 2 dùng được", "Một cửa D1", Q1 + 2 * sau, NA, dv(Q1 + 2 * sau >= NA), NB, dv(Q1 + 2 * sau >= NB)],
        ["Tầng 2, 3, theo khung", "Một buồng thang", con2, A2, dv(con2 >= A2), CHAN2, dv(con2 >= CHAN2)],
        ["Tầng 2, 3, D2 nới 1400", "Một buồng thang", sau, A2, dv(sau >= A2), CHAN2, dv(sau >= CHAN2)],
        ["Tầng 2, 3, thêm thang 3, cửa 1,5 m", "Một buồng thang", 2 * suc(VE), A2, dv(2 * suc(VE) >= A2), CHAN2, dv(2 * suc(VE) >= CHAN2)]], cao=6.2, lop_chu=TX)
y -= 400 + 6 * 620 + 750
de(X, y, "4. SƠ ĐỒ TẦNG 2, 3 (THU NHỎ)")
K, ox, oy = .3, X + 300, y - 8700
M = lambda q: (ox + q[0] * K, oy + q[1] * K)
h.net("F-ZONE", [M(q) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kin=True)
for m in ("106", "107", "108", "109", "110", "111"):
    h.net("F-ZONE", [M(q) for q in P[m]["bien"]], kin=True)
vt = k.tang["T2"]["trong"][0]
h.tron("F-ZONE", M(vt["tam"]), vt["r"] * K)
h.chu(TX, M(vt["tam"]), "Ô THÔNG TẦNG", 1.5)
for m, t in (("111", "THANG 1"), ("108", "THANG 2")):
    c = P[m]["long"].centroid
    h.chu("F-EGRS", M((c.x, c.y)), t, 1.5)
for (L, q), rr in ((X2, r2), (X2x, r2x)):
    d = [M(z) for z in rr.duong(q)]
    h.net("F-PATH", d)
    mui("F-PATH", d[-2], d[-1], 200)
    h.tron("F-PATH", d[0], 70)
    h.chu("F-PATH", (d[0][0] + (800 if rr is r2 else -700), d[0][1] + (200 if rr is r2 else 230)), f"{vn(L, 1)} m", 2.2)
e1, e2 = M(tam(TH1)), M(tam(TH2))
yd = oy + y1 * K + 250
h.net("F-DIMS", (e1[0], yd - 250), (e1[0], yd), (e2[0], yd), (e2[0], yd - 250))
h.chu("F-DIMS", ((e1[0] + e2[0]) / 2, yd + 180), f"Hai lối vào thang cách nhau {vn(PT2, 1)} m ≥ {vn(NUA, 1)} m", 2)
for i, t in enumerate([
        f"{vn(X2[0], 1)} m: xa nhất khi cả hai thang dùng được.",
        f"{vn(X2x[0], 1)} m: khi thang 2 không được tính (cửa tầng", "thang máy không đạt E 30); vượt 30 m.",
        "Mượn đồ đạc tầng 1 vì chưa có bản tầng 2, 3.", "",
        "Người A: Bảng G.9 (sảnh 3,0; phòng đọc 1,5; kho sách mở 7,0).",
        "Người B: số lớn hơn của chỗ ngồi và 7,0 m²/người; sảnh 3,0;", f"tầng 2, 3 đăng ký tối đa {CHAN2} người mỗi tầng.",
        "Thông thủy = ô cửa - 2 x 50 khuôn - 40 mỗi cánh."]):
    h.chu(TX, (ox + x1 * K + 1300, y - 800 - i * 480), t, 2.2, "trai")

X = 31700
de(X, 29300, "5. YÊU CẦU CHÍNH")
ng_ = lambda s: s.replace(V06, "06: ").replace(V10, "10: ")
h.bang(TB, (X, 28900), [66, 34, 60, 130, 24, ], [["Mục", "Căn cứ QCVN", "Cần", "Thiết kế", "Kết luận"]]
       + [[y[0], ng_(y[1]), y[3], y[4], dv(y[5])] for y in Y_], cao=6.6, lop_chu=TX)
y = 28900 - (len(Y_) + 1) * 660 - 700
de(X, y, "6. PHẢI SỬA KIẾN TRÚC")
for i, t in enumerate([
        "a) D2 vào hai buồng thang, cả ba tầng: ô cửa từ 1200 lên ít nhất 1400, hai cánh, EI 60, tự đóng lần lượt, kín khe.",
        "b) D5 phòng thảo luận, cả ba tầng: đổi chiều, mở ra sảnh.",
        "c) Cửa tầng hai thang máy: ít nhất E 30, để thang 2 được tính là lối thoát (3.3.3, 4.23).",
        f"d) Số người: theo A phải thêm thang thứ ba; theo B đăng ký tối đa {CHAN2} người mỗi tầng 2, 3.",
        "e) Ngoài hai cửa D3: chiếu tới và 3 bậc 150 hoặc đường dốc xuống nền -0,450.",
        "g) D1, D3: thanh đẩy trên cả hai cánh; khóa điện (nếu có) tự nhả khi báo cháy và khi mất điện."]):
    h.chu(TX, (X, y - 650 - i * 520), t, 2.3, "trai")
h.ten_hinh((46500, 4200), lop=TX)
