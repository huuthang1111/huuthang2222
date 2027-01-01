"""AI-07: bình chữa cháy và phương tiện ban đầu. Mặt bằng tầng 1 (BI-T1), số lượng tính cho cả ba tầng và hai nhà phụ."""
import math
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

so = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
ct = k.d["pccc"]["cong_trinh"]
TANG = list(k.tang)
X, Y = dict(k.truc_x), dict(k.truc_y)

# ---- 1. Trị số tính. Kho chưa có bản gốc TCVN 7435-1: lấy số chặt hơn đang biết, khai dat=None
L_MAX = 20        # m đi bộ tới bình: số chặt hơn giữa 23 m (TCVN 7435-1, nhớ lại) và 20 m (TCVN 3890:2009, hết hiệu lực)
M2_1A = 140       # m² sàn cho mỗi 1A, mức trung bình
M2_BINH = 75      # m² sàn cho mỗi bình, mức trung bình, TCVN 3890:2009
A_ABC = 2         # mỗi bình bột đạt ít nhất 2A
bx = k.bien("T1")
bao = (bx[2] - bx[0] + 220) * (bx[3] - bx[1] + 220) / 1e6
S = {t: bao - sum(o.area for o in k.o_trong(t)) / 1e6 for t in TANG}

# ---- 2. Vị trí: tên, tâm nhóm, hướng xếp hai bình, loại, chỗ đặt
mat = Y["C"] - 110 - 230        # bình treo mặt Nam tường trục C
VT = [("V1", (X["1"] + 340, 14300), "y", ("binh-bot", "binh-khi"), "tường Tây, cạnh cửa thang 1"),
      ("V2", (X["2"] + 490, Y["B"]), "y", ("binh-bot", "binh-bot"), "cột 2-B"),
      ("V3", (X["3"] + 490, Y["B"]), "y", ("binh-bot", "binh-khi"), "cột 3-B, cạnh quầy trực"),
      ("V4", (X["4"], Y["A"] + 440), "x", ("binh-bot", "binh-bot"), "cột 4-A, giữa hai cửa D1"),
      ("V5", (X["3"] + 490, Y["C"]), "y", ("binh-bot", "binh-khi"), "cột 3-C, lối vào khu tra cứu"),
      ("V6", (31150, mat), "x", ("binh-bot", "binh-bot"), "tường phòng 106, cạnh D5"),
      ("V7", (X["6"] + 20, Y["C"] - 440), "x", ("binh-bot", "binh-khi"), "cột 6-C, cạnh tủ HN1.2"),
      ("V8", (X["6"] - 490, Y["B"]), "y", ("binh-bot", "binh-bot"), "cột 6-B")]
BINH = [(n, loai, (x + (s * 225 if truc == "x" else 0), y + (0 if truc == "x" else s * 225)))
        for n, (x, y), truc, hai, _ in VT for s, loai in zip((-1, 1), hai)]
nABC, nCO2 = (sum(q[1] == t for q in BINH) for t in ("binh-bot", "binh-khi"))
DC = (20250, 1950)              # tủ dụng cụ phá dỡ, đầu Nam quầy trực
TAM = {v[0]: v[1] for v in VT}
KHI = [v[1] for v in VT if "binh-khi" in v[3]]

# ---- 3. Kiểm khoảng cách theo đường đi thật, từng phòng, từng tầng
for t in TANG:
    p.vat.setdefault(t, p.vat["T1"])   # tầng 2, 3 chưa có đồ đạc: giả định như tầng 1
xa, xa_khi, rT1 = {}, {}, None
for t in TANG:
    r, rk = p.duong_di(t, TAM.values()), p.duong_di(t, KHI)
    rT1 = rT1 or r
    for q in k.phong(t):
        xa[t, q["ma"]], xa_khi[t, q["ma"]] = r.xa_nhat(q["long"]), rk.xa_nhat(q["long"])
XA, XQ = max((v[0], a[1]) for a, v in xa.items())
XT = ", ".join(t for t in TANG if xa[t, XQ][0] == XA)
MAY = ("101", "102", "105")     # khu có máy tính, quầy trực
XK = max(xa_khi[t, m][0] for t in TANG for m in MAY)
can_dt, can_A = {t: math.ceil(S[t] / M2_BINH) for t in TANG}, {t: S[t] / M2_1A for t in TANG}
print("diện tích", {t: round(v) for t, v in S.items()}, "| bình cần", can_dt, "có", len(BINH), "| A cần", {t: round(v, 1) for t, v in can_A.items()}, "có", nABC * A_ABC)
print({f"{t}/{m}": round(v[0], 1) for (t, m), v in xa.items()}, "| CO2", round(XK, 1))

# vị trí: không trong tầm quét cửa, không đè đồ đạc, lối còn lại trước bình
vat, tuong = unary_union(p.vat["T1"]), unary_union([k.tuong_lien("T1")] + [c for _, c in k.cot()])
h = b.hinh("BI-T1")
va, ho_loi = [], {}
for n, loai, q in BINH:
    va += [(n, v) for v in h.vuong(loai, q) if not v.startswith("cột")]
    ho_loi[n] = min(ho_loi.get(n, 9), Point(q).buffer(125).distance(vat) / 1000)
    if Point(q).buffer(125).intersects(tuong) or Point(q).buffer(125).intersects(vat):
        va.append((n, "đè tường, đồ đạc"))
gan = min(math.dist(a[1], c[1]) / 1000 for a in VT for c in VT if a is not c)
print("va:", va, "| hở tới đồ đạc m:", {n: round(v, 2) for n, v in ho_loi.items()}, "| hai vị trí gần nhau nhất", round(gan, 1), "| tủ dụng cụ", h.vuong("dung-cu", DC), box(DC[0] - 250, DC[1] - 200, DC[0] + 250, DC[1] + 200).intersects(vat))

# nhà phụ: bình treo ngoài, cạnh cửa; xa nhất lấy đường chéo nhà
PHU = {}
for ten, m in (("Nhà bơm", "nha_bom"), ("Nhà máy phát, tủ điện tổng", "may_phat")):
    g = Polygon(ct[m]["bien"])
    x0, y0, x1, y1 = g.bounds
    PHU[ten] = (g.area / 1e6, (x1 - x0 + y1 - y0) / 1000)
TONG_ABC, TONG_CO2 = nABC * len(TANG) + len(PHU), nCO2 * len(TANG) + len(PHU)

# ================= MẶT BẰNG
T, TC = "F-TEXT", 2.2
def nhan(q):  # sát tường ngoài thì ghi ra ngoài nhà, còn lại ghi ngay trên điểm
    return 24480 if q[1] > 22800 else -480 if q[1] < 1000 else q[1] + 380


for ma in ("111", "109", "110", "105", "106", "107", "108", "102", "101", "103", "104"):
    L, q = xa["T1", ma]
    h.net("F-PATH", rT1.duong(q))
    h.tron("F-PATH", q, 130)
    nhat = L == max(v[0] for a, v in xa.items() if a[0] == "T1")
    h.chu("F-PATH", (q[0], 25050 if nhat else nhan(q)), ("XA NHẤT " if nhat else "") + so(L) + " m", 2.8 if nhat else TC)
for n, loai, q in BINH:
    h.khoi("F-EXTG", loai, q)
h.khoi("F-EXTG", "dung-cu", DC)
NHAN = {"V1": (700, -800, "trai"), "V2": (900, 500, "trai"), "V3": (900, 500, "trai"), "V4": (1500, 1300, "trai"), "V5": (900, -700, "trai"),
        "V6": (-700, -1000, "phai"), "V7": (900, -900, "trai"), "V8": (-900, 500, "phai")}
for n, c, truc, hai, _ in VT:
    dx, dy, can = NHAN[n]
    s = 1 if can == "trai" else -1
    nd = "2 BỘT ABC 2A" if hai[1] == "binh-bot" else "1 BỘT ABC 2A + 1 CO2"
    d = (c[0] + dx, c[1] + dy)
    h.net(T, [(c[0] + s * 240, c[1] + (230 if dy > 0 else -230)), d])
    h.chu(T, (d[0] + s * 120, d[1]), f"{n}: {nd}", TC, can)
h.net(T, [(DC[0] - 260, DC[1]), (DC[0] - 900, DC[1] - 500)])
h.chu(T, (DC[0] - 1000, DC[1] - 500), "TỦ DỤNG CỤ PHÁ DỠ", TC, "phai")
h.kt_dung([TAM["V1"][1], Y["C"]], -900, -300, "F-DIMS")
h.kt_ngang([TAM["V6"][0], X["5"]], 15000, 15400, "F-DIMS")
h.ten_hinh((24000, -7400), lop=T)

# ký hiệu
y = -9300
h.chu(T, (-8000, y + 700), "KÝ HIỆU", 2.8, "trai")
for ten, chu in (("binh-bot", f"Bình bột ABC xách tay ≥ 4 kg, ≥ 2A: {nABC}/tầng, cả công trình {TONG_ABC}"),
                 ("binh-khi", f"Bình khí CO2 xách tay 5 kg: {nCO2}/tầng, cả công trình {TONG_CO2}"),
                 ("dung-cu", "Bộ rìu, xà beng, búa, kìm cộng lực: 1"),
                 ("", "Đường tới bình gần nhất từ điểm xa nhất từng phòng")):
    if ten:
        h.khoi("F-EXTG", ten, (-7600, y), chu_thich=True)
    else:
        h.net("F-PATH", (-8000, y), (-7330, y))
        h.tron("F-PATH", (-7200, y), 130)
    h.chu(T, (-6900, y), chu, TC, "trai")
    y -= 650
for c in (f"Treo giá trên tường, cột; đỉnh bình ≤ 1,5 m; có biển chỉ vị trí.",
          "Tầng 2, 3: đặt tại đúng các vị trí V1 đến V8 như tầng 1.",
          *(f"{n} ({so(s)} m²): 1 bột ABC + 1 CO2, treo ngoài, cạnh cửa." for n, (s, _) in PHU.items()),
          "V4, V1 đặt cạnh nút ấn báo cháy: bình treo thấp hơn, không che nút.",
          "CO2 dùng cho máy tính, tủ điện; không dùng trong phòng kín có người."):
    h.chu(T, (-8000, y), c, 2, "trai")
    y -= 480

# bảng theo phòng
LOAI = {"101": "A, E", "102": "A, E", "105": "A, E"}
THAP = ("107", "108", "109", "110", "111")
ganV = lambda q: min(TAM, key=lambda n: math.dist(TAM[n], rT1.duong(q)[-1]))
dong = [["Phòng", "Tên", "m²", "Đám cháy", "Mức nguy hiểm", "Bình gần nhất", "Xa nhất T1, m", "T2, T3, m"]]
for q in k.phong("T1"):
    m = q["ma"]
    dong.append([m, q["ten"], so(q["dt"]), LOAI.get(m, "A"), "thấp" if m in THAP else "trung bình", ganV(xa["T1", m][1]), so(xa["T1", m][0]), so(max(xa[t, m][0] for t in TANG[1:]))])
h.bang("F-TABL", (11000, -9000), [13, 38, 14, 19, 27, 25, 25, 19], dong, cao=5.2, cao_chu=2, lop_chu=T)
co = f"{len(BINH)} bình: {nABC} bột, {nCO2} CO2"
Smax = max(S.values())
h.bang("F-TABL", (30500, -9000), [52, 66, 82, 50], [
    ["NỘI DUNG", "YÊU CẦU", "THIẾT KẾ", "CĂN CỨ"],
    ["Khoảng cách tới bình", f"≤ {L_MAX} m (*)", f"{so(XA)} m (phòng {XQ}, {XT})", "QCVN 10 2.6.2, TCVN 7435-1"],
    ["Tới bình CO2, khu có máy tính", f"≤ {L_MAX} m (*)", f"{so(XK)} m", "TCVN 7435-1"],
    ["Công suất loại A mỗi tầng", f"{so(Smax, 0)}/{M2_1A} = {so(max(can_A.values()))}A (*)", f"{nABC} x {A_ABC}A = {nABC * A_ABC}A", "TCVN 7435-1"],
    ["Số bình mỗi tầng", f"{so(Smax, 0)}/{M2_BINH}: {max(can_dt.values())} bình (*)", co, "TCVN 3890:2009 (tham khảo)"],
    ["Khu không thông nhau", "có bình riêng", "không có khu nào bị tách", "QCVN 10 2.6.3"],
    ["Dụng cụ phá dỡ", "không có tên trong Bảng E.1", "1 bộ tại quầy trực", "QCVN 10 2.7.1"],
    ["Mặt nạ", "không thuộc Bảng F.1", "không trang bị", "QCVN 10 2.7.2"],
    ["Chữa cháy cơ giới", "không thuộc Bảng D.1", "không trang bị", "QCVN 10 2.8.1"]], cao=5.2, cao_chu=2, lop_chu=T)
h.chu(T, (30500, -14200), "(*) Chưa có bản gốc TCVN 7435-1 để đối chiếu; đã lấy trị số chặt hơn.", 2, "trai")

# ================= KHAI
Q10, TC7 = "QCVN 10:2025/BCA ", "TCVN 7435-1 "
CHUA = "chưa có bản gốc"
toi = all(math.isfinite(v[0]) for v in xa.values())
b.khai("binh", [
    {"muc": "Mọi khu vực có bình", "can_cu": Q10 + "2.6.1", "trich": "Tất cả các khu vực trong nhà, công trình kể cả những nơi đã được trang bị hệ thống chữa cháy phải trang bị bình chữa cháy",
     "yeu_cau": "mọi phòng, cả nhà phụ", "thiet_ke": f"{len(VT)} vị trí/tầng, {len(BINH)} bình/tầng; nhà bơm, nhà máy phát mỗi nhà 2; cộng {TONG_ABC + TONG_CO2} bình", "dat": toi and len(PHU) == 2},
    {"muc": "Khoảng cách di chuyển tới bình", "can_cu": TC7 + "điểm 7 (QCVN 10 2.6.2 dẫn)", "trich": CHUA, "yeu_cau": f"≤ {L_MAX} m (trị số chặt hơn đang biết)",
     "thiet_ke": f"{so(XA)} m, phòng {XQ} {XT}", "dat": None},
    {"muc": "Khoảng cách tới bình CO2, khu có máy tính", "can_cu": TC7 + "điểm 7", "trich": CHUA, "yeu_cau": f"≤ {L_MAX} m", "thiet_ke": f"{so(XK)} m", "dat": None},
    {"muc": "Công suất loại A mỗi tầng", "can_cu": TC7 + "điểm 6", "trich": CHUA, "yeu_cau": f"≥ {so(max(can_A.values()))}A (mức trung bình, {M2_1A} m² mỗi 1A)", "thiet_ke": f"{nABC * A_ABC}A", "dat": None},
    {"muc": "Số bình mỗi tầng (tham khảo, chặt hơn)", "can_cu": "TCVN 3890:2009 (hết hiệu lực)", "trich": CHUA, "yeu_cau": f"≥ {max(can_dt.values())} bình ({M2_BINH} m² mỗi bình)", "thiet_ke": co, "dat": None},
    {"muc": "Khu không thông nhau", "can_cu": Q10 + "2.6.3", "trich": "thì việc trang bị bình chữa cháy phải riêng biệt cho mỗi khu vực",
     "yeu_cau": "khu không có lối qua lại phải có bình riêng", "thiet_ke": "mọi phòng đều đi được tới bình trên cùng tầng", "dat": toi},
    {"muc": "Chất hợp đám cháy A", "can_cu": Q10 + "1.5.5, Bảng 2", "trich": "Bột   ++   +++   +++   +++   ++", "yeu_cau": "chất có hiệu quả với A", "thiet_ke": "bột ABC ở mọi vị trí",
     "dat": all("binh-bot" in v[3] for v in VT)},
    {"muc": "Chất hợp thiết bị mang điện E", "can_cu": Q10 + "1.5.5, Bảng 2", "trich": "Khí CO2, Nitơ   +   +   +   -   +++", "yeu_cau": "chất có hiệu quả với E", "thiet_ke": f"CO2 tại {', '.join(v[0] for v in VT if 'binh-khi' in v[3])} và hai nhà phụ", "dat": nCO2 > 0},
    {"muc": "Chỗ đặt", "can_cu": Q10 + "2.6.4", "trich": "Ở những vị trí khuất sau cửa ra, vào, trong tủ không quan sát được bình chữa cháy hoặc hốc sâu",
     "yeu_cau": "dễ thấy, gần lối ra, không khuất sau cửa, không cản lối", "thiet_ke": f"treo cột, tường cạnh cửa; ngoài tầm quét cửa; lối trước bình còn ≥ {so(min(ho_loi.values()), 2)} m", "dat": not va and min(ho_loi.values()) >= .7},
    {"muc": "Không tập trung, giống nhau giữa các tầng", "can_cu": Q10 + "2.6.4", "trich": "Ở các vị trí tương tự trên mỗi tầng, nơi các tầng có cấu trúc giống nhau",
     "yeu_cau": "rải đều, cùng vị trí mỗi tầng", "thiet_ke": f"{len(VT)} vị trí, mỗi nơi 2 bình, cách nhau ≥ {so(gan)} m, lặp lại ở ba tầng", "dat": len(VT) > 1 and max(len(v[3]) for v in VT) <= 2},
    {"muc": "Dụng cụ phá dỡ thô sơ", "can_cu": Q10 + "2.7.1, Bảng E.1", "trich": "Nhà, công trình phải trang bị dụng cụ phá dỡ thô sơ quy định tại Phụ lục E",
     "yeu_cau": "Bảng E.1 không có tên thư viện đứng riêng", "thiet_ke": "vẫn đặt 1 bộ tại quầy trực", "dat": True},
    {"muc": "Mặt nạ lọc độc, phòng độc cách ly", "can_cu": Q10 + "2.7.2, Bảng F.1", "trich": "Nhà, công trình phải trang bị mặt nạ lọc độc và mặt nạ phòng độc cách ly quy định tại Phụ lục F",
     "yeu_cau": "không thuộc Bảng F.1", "thiet_ke": "không trang bị", "dat": True},
    {"muc": "Phương tiện chữa cháy cơ giới", "can_cu": Q10 + "2.8.1, Bảng D.1", "trich": "Các kho, cơ sở sản xuất, cảng hàng không, bến cảng, khu công nghiệp, cụm công nghiệp",
     "yeu_cau": "không thuộc diện", "thiet_ke": "không trang bị", "dat": True},
], thong_so={"dem": {"binh-bot": nABC, "binh-khi": nCO2, "dung-cu": 1}, "xa_nhat_m": XA, "tong_bot_ABC": TONG_ABC, "tong_CO2": TONG_CO2, "vi_tri_moi_tang": len(VT)},
   can_quyet=[
    f"Cần bản gốc TCVN 7435-1 (điểm 5, 6, 7). Đang lấy {L_MAX} m, {M2_1A} m² mỗi 1A, đỉnh bình ≤ 1,5 m theo trí nhớ nghề, chưa kết luận đạt. Có bản gốc mà giới hạn nhỏ hơn {so(XA)} m thì phải thêm vị trí.",
    "Mức nguy hiểm: đang lấy trung bình cho khu đọc, khu sách vì nhiều giấy. Cơ quan thẩm duyệt chấp nhận mức thấp thì giảm được công suất, số bình; bị xếp mức cao (kho sách dày) thì phải tính lại.",
    f"Số bình mỗi tầng: (a) {len(BINH)} bình, thỏa cả định mức cũ {M2_BINH} m² mỗi bình; (b) giữ {len(VT)} vị trí, mỗi nơi 1 bột, thêm {nCO2} CO2, cộng {len(VT) + nCO2} bình, {len(VT) * A_ABC}A, khoảng cách không đổi. Đang vẽ (a); có bản gốc TCVN 7435-1 thì xét (b).",
    "Bột làm hỏng sách, máy. Có thể thay bình bột ở khu sách bằng bình gốc nước (Bảng 2: A +++), nhưng không dùng cho thiết bị mang điện trừ loại phun sương được phép. Đang giữ bột ABC vì dùng được cho cả A và E.",
    "Dụng cụ phá dỡ: thư viện đứng riêng không có tên trong Bảng E.1; nếu thuộc trường học hoặc cơ sở nghiên cứu chuyên ngành (mục 4) thì bắt buộc 1 bộ. Đang đặt 1 bộ; bỏ đi chỉ khi chủ đầu tư xác nhận nhà không thuộc các loại đó.",
    "Tầng 2, 3 chưa có bản bố trí đồ: khoảng cách tính với đồ đạc giả định như tầng 1. Có bản bố trí thì đo lại.",
    "Kiến trúc chưa chỉ vị trí tủ điện tầng. Tủ đặt xa các vị trí có CO2 thì thêm một bình CO2 cạnh tủ.",
    "Truyền tin báo cháy về cơ quan Công an: thuộc luật, nghị định về PCCC và CNCH hiện hành, kho chưa có bản gốc nên chưa khẳng định có thuộc diện hay không. Thiết bị do hệ báo cháy làm.",
])
