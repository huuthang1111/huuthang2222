# AI-12: phối cảnh tách tầng. Mỗi tầng và mái được nâng thêm một khoảng TACH, tường cắt ở +1500 so với sàn.
import math

h = b.hinh("3D-TACH")
KINH, TUONG, SAN, LAM, COT, DAT = "#5fb7d6", "#e8edf2", "#c4ced8", "#e08a3c", "#aeb9c4", "#59636e"
GO, GHE, KE, NEM, LA, SU, CUA = "#d9b779", "#6f8fb0", "#9c6b43", "#4f9d8f", "#4caf6a", "#ffffff", "#8a5a34"
CAT, HO = 1500, 250                             # cao cắt tường; sàn đua tới mép ngoài cột
X0, Y0, X1, Y1 = k.bien()
X, Y = [x for _, x in k.truc_x], [y for _, y in k.truc_y]
M, ZM, CH = k.mai, k.cao_mai(), k.d["chung"]
C, S = math.cos(math.pi / 6), .5
chieu = lambda x, y, z: ((x - y) * C, (x + y) * S + z)
# đỉnh cao nhất của hình là góc Đông Bắc tường chắn mái; chia đều phần còn lại của khung nhìn cho các khe tách
TACH = (h.v["khung_nhin"][3] - 600 - chieu(X1 + HO, Y1 + HO, ZM + M["tuong_chan"])[1]) // len(k.tang)
SAU = {ma: i * TACH for i, ma in enumerate(k.tang)}


def o_vuong(g):
    """Chia hình vuông góc thành các ô chữ nhật rời nhau."""
    from shapely.geometry import box
    kq, mo = [], {}
    ys = sorted({round(y, 1) for q in getattr(g, "geoms", [g]) for v in [q.exterior, *q.interiors] for _, y in v.coords})
    for y0, y1 in zip(ys, ys[1:]):
        r = g.intersection(box(X0 - 9e3, y0, X1 + 9e3, y1))
        doan = {(round(q.bounds[0], 1), round(q.bounds[2], 1)) for q in getattr(r, "geoms", [r]) if q.area > 1}
        for d in [d for d in mo if d not in doan]:
            kq.append((d[0], mo.pop(d), d[1], y0))
        for d in doan:
            mo.setdefault(d, y0)
    return kq + [(d[0], y, d[1], ys[-1]) for d, y in mo.items()]


def bi_che(ma, x, y, du=0):
    """Điểm trên sàn có bị sàn tầng trên (hoặc mái) che hết không; chỗ nhìn qua ô thông tầng thì không."""
    ds = list(k.tang)
    i = ds.index(ma)
    d = k.tang[ma]["cao"] + TACH - (k.tang[ds[i + 1]]["san_day"] if i + 1 < len(ds) else M["day"])
    lo = k.tang[ds[i + 1]].get("trong", []) if i + 1 < len(ds) else []
    return x - d > X0 + du and y - d > Y0 + du and not any(
        math.hypot(x - d - v["tam"][0], y - d - v["tam"][1]) < v["r"] + 2000 for v in lo)


def san(lo_tron, lo_vuong, z0, z1, HO=HO):
    """Bản sàn có lỗ: phần ngoài là chữ nhật, quanh lỗ tròn là các dải ngang."""
    from shapely.geometry import box
    g = box(X0 - HO, Y0 - HO, X1 + HO, Y1 + HO)
    for v in lo_vuong:
        g = g.difference(box(*v))
    for v in lo_tron:
        (x, y), r = v["tam"], v["r"]
        g = g.difference(box(x - r, y - r, x + r, y + r))
    for q in o_vuong(g):
        h.hop(*q, z0, z1, SAN)
    for v in lo_tron:
        (x, y), r = v["tam"], v["r"]
        a = [math.pi * (i / 10 - .5) for i in range(11)]
        for p, q in zip(a, a[1:]):
            for s in (-1, 1):
                h.dun([(x + s * r, y + r * math.sin(p)), (x + s * r * math.cos(p), y + r * math.sin(p)),
                       (x + s * r * math.cos(q), y + r * math.sin(q)), (x + s * r, y + r * math.sin(q))], z0, z1, SAN)


def nhieu(x, y, r, n=8, a=0.0):
    return [(x + r * math.cos(a + 2 * math.pi * i / n), y + r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]


# ---------------------------------------------------------------- nội thất khối đơn giản, tâm (0, 0)
def ghe(*ps):
    return [(x - 225, y - 225, x + 225, y + 225, 0, 450, GHE) for x, y in ps]


VAT = {
    "ban-doc-6": [(-1200, -500, 1200, 500, 0, 750, GO)] + ghe(*[(x, s * 750) for x in (-800, 0, 800) for s in (1, -1)]),
    "ke-doi": [(-2700, -300, 2700, 300, 0, 1350, KE)],
    "ke-doi-3": [(-1350, -300, 1350, 300, 0, 1350, KE)],
    "ke-tuong": [(-900, -175, 900, 175, 0, 1450, KE)],
    "trung-bay": [(-1350, -450, 1350, 450, 0, 800, GO)],
    "quay": [(-1800, -350, 1800, 350, 0, 1050, GO)] + ghe((-800, 650), (800, 650)),
    "ban-may": [(-600, -300, 600, 300, 0, 750, GO), (-250, 50, 250, 200, 750, 1150, "#46525f")] + ghe((0, -550)),
    "sofa-3": [(-1050, -425, 1050, 225, 0, 420, NEM), (-1050, 225, 1050, 425, 0, 800, NEM)],
    "sofa-1": [(-425, -425, 425, 225, 0, 420, NEM), (-425, 225, 425, 425, 0, 800, NEM)],
    "ban-tra": [(-600, -300, 600, 300, 0, 400, GO)],
    "xi": [(-200, 150, 200, 350, 0, 800, SU), (-190, -340, 190, 150, 0, 400, SU)],
    "tieu": [(-190, -180, 190, 180, 400, 1000, SU)],
}


def vat(z, ten, x, y, goc=0):
    if bi_che(DANG, x, y, 1500):
        return
    c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][goc // 90 % 4]
    for x0, y0, x1, y1, z0, z1, rgb in VAT[ten]:
        a, d = (x + c * x0 - s * y0, y + s * x0 + c * y0), (x + c * x1 - s * y1, y + s * x1 + c * y1)
        h.hop(min(a[0], d[0]), min(a[1], d[1]), max(a[0], d[0]), max(a[1], d[1]), z + z0, z + z1, rgb)


def ban_tron(z, x, y, n):
    r = 600 if n == 6 else 450
    h.dun(nhieu(x, y, r, 12), z, z + 750, GO)
    for i in range(n):
        a = 2 * math.pi * i / n
        h.dun(nhieu(x + (r + 330) * math.cos(a), y + (r + 330) * math.sin(a), 260, 6), z, z + 450, GHE)


def cay(z, x, y, r=350):
    if bi_che(DANG, x, y, 1500):
        return
    h.dun(nhieu(x, y, r * .5), z, z + 400, "#b08968")
    h.dun(nhieu(x, y, r), z + 400, z + 850, LA)
    h.dun(nhieu(x, y, r * .6), z + 850, z + 1200, LA)


# ---------------------------------------------------------------- từng lớp của một tầng
def nen():
    """Đất, bệ nhà và bậc sảnh; cốt nền theo ghi_chu."""
    zn, zs = -450, -k.tang["T1"]["san_day"]
    h.hop(X0 - 600, Y0 - 600, X1 + 600, Y1 + 600, zn - 150, zn, DAT)
    h.hop(X[2], Y0 - 4000, X[4], Y0 - 600, zn - 150, zn, DAT)
    h.hop(X0 - HO, Y0 - HO, X1 + HO, Y1 + HO, zn, zs, "#8a96a3")
    B = CH["bac_sanh"]
    n, cb, rb = B["so_bac"], B["cao"], B["rong"]
    for i in range(n):
        h.hop(B["x"][0], Y0 - HO - 1800 - rb * (n - 1 - i), B["x"][1], Y0 - HO, zn + cb * i, zn + cb * (i + 1), SAN)
    for c in k.cua("T1"):                       # bậc ra cửa đầu hồi Tây; đầu hồi Đông khuất
        if c["loai"] == "di" and c["a"][0] == c["b"][0] == X0:
            y0, y1 = sorted((c["a"][1], c["b"][1]))
            h.hop(X0 - 2250, y0 - 300, X0 - 600, y1 + 300, zn - 150, zn, DAT)
            for i in range(n):
                h.hop(X0 - HO - 1200 - rb * (n - 1 - i), y0 - 300, X0 - HO, y1 + 300, zn + cb * i, zn + cb * (i + 1), SAN)


def khung_mai_sanh():
    """Mái sảnh theo chung.mai_sanh: dầm công xôn chia nhịp, không thanh treo; bỏ kính để không che sảnh."""
    m, w = CH["mai_sanh"], 100
    (xa, xb), ya, yb, z, n = m["x"], Y0 - m["vuon"], Y0 - HO, m["day"], m["so_nhip"]
    h.hop(xa, ya, xb, ya + w, z, z + m["mep_cao"], KINH)
    for i in range(n + 1):
        x = xa + i * (xb - xa - w) / n
        h.hop(x, ya + w, x + w, yb, z, z + m["mep_cao"], KINH)
    h.hop(xa, yb - 100, xb, yb, z + m["mep_cao"], z + m["mep_cao"] + 24, KINH)     # mép kính sát nhà


def tuong(ma, z):
    for q in o_vuong(k.tuong_lien(ma)):
        h.hop(*q, z, z + CAT, TUONG)
    for c in k.cua(ma):
        (ax, ay), (bx, by), (nx, ny) = c["a"], c["b"], c["n"]

        def tam(s0, s1, day, z0, z1, rgb):
            P = [(ax + (bx - ax) * s + nx * d, ay + (by - ay) * s + ny * d) for s, d in ((s0, -day / 2), (s1, day / 2))]
            h.hop(*[min(p[i] for p in P) for i in (0, 1)], *[max(p[i] for p in P) for i in (0, 1)], z0, z1, rgb)
        be = min(c["be"], CAT)
        if be:
            tam(0, 1, c["day"], z, z + be, TUONG)
        if c["loai"] in ("so", "vach") and be < CAT:
            n = 1 if bi_che(ma, ax, ay) and bi_che(ma, bx, by) else max(1, round(c["rong"] / 1500))
            for i in range(n):
                tam(i / n, (i + 1) / n, 60, z + be, z + CAT, KINH)
        elif c["loai"] == "di":
            for i in range(c["canh"]):
                tam(i / c["canh"], (i + 1) / c["canh"], 50, z, z + CAT, KINH if c["ma"] == "D1" else CUA)


def lam_go(ma, z, z0):
    """Lam đứng ngoài mặt cột Nam và Đông theo chung.lam, trừ đoạn sảnh; phần khuất sau tầng trên thì bỏ."""
    L = CH["lam"]
    r, sau, d0, t = L["rong"] / 2, L["sau"], L["tim_dau_cach_truc"], L["cach"]
    for a, e in ((X0, L["tru_x"][0]), (L["tru_x"][1], X1)):
        for i in range(int((e - a - d0) // t) + 1):
            x = a + d0 + t * i
            h.hop(x - r, Y0 - HO - sau, x + r, Y0 - HO, z + z0, z + CAT, LAM)
    for i in range(int((Y1 - Y0 - d0) // t) + 1):
        y = Y0 + d0 + t * i
        ho = L["ho"]["z"] if ma == "T1" and L["ho"]["y"][0] < y < L["ho"]["y"][1] else z0      # hở trước cửa D3
        if ho < CAT and not bi_che(ma, X1, y):
            h.hop(X1 + HO, y - r, X1 + HO + sau, y + r, z + ho, z + CAT, LAM)


# Thang hai vế như mặt bằng: vế 1500, mặt bậc 280; vế lên phía Đông ở ST-1, phía Tây ở ST-2
def thang(v):
    x0, y0, x1, y1 = [f(p[i] for p in v["bien"]) for f, i in ((min, 0), (min, 1), (max, 0), (max, 1))]
    dong = (x0 + x1) / 2 > (X0 + X1) / 2
    x0 = x1 - 3780 if dong else x0
    return ((x0, x0 + 1500) if dong else (x0 + 2280, x0 + 3780)), (x0, y0, x0 + 3780, y1), dong


def lo_thang(ma):
    """Lỗ sàn cho thang và giếng thang máy tới từ tầng dưới; vế lên tầng trên thì vẫn có bậc đứng trên sàn."""
    kq = []
    for v in k.tang[ma]["co_dinh"]:
        if v["loai"] == "thang-may":
            kq.append((*v["bien"][0], *v["bien"][2]))
            continue
        (a, e), (x0, y0, x1, y1), dong = thang(v)
        kq.append((x0, y0, x1, y1) if ma == list(k.tang)[-1] else (e, y0, x1, y1) if dong else (x0, y0, a, y1))
    return kq


def bac_thang(ma, z):
    t = k.tang[ma]
    n = 2 * math.ceil(t["cao"] / 165 / 2)
    for v in t["co_dinh"]:
        if v["loai"] == "thang-bo" and not bi_che(ma, *v["bien"][0]):
            (a, e), (_, y0, *_), _ = thang(v)
            if ma == list(k.tang)[-1]:          # tầng trên cùng không có vế lên: chỉ lan can đầu giếng thang
                h.hop(a, y0 - 60, e, y0, z, z + 1100, "#9fd3e6")
                continue
            for i in range(int(CAT // (t["cao"] / n))):
                h.hop(a, y0 + 280 * i, e, y0 + 280 * (i + 1), z, z + (i + 1) * t["cao"] / n, "#d5dce3")


def ve_sinh(ma, z):
    P = {p["ma"]: p["long"].bounds for p in k.phong(ma)}
    x0, y0, x1, y1 = P["109"]
    for i in range(4):
        vat(z, "xi", x0 + 350, y1 - 3325 + 950 * i, 90)
        vat(z, "tieu", x1 - 180, y1 - 3500 + 800 * i, 270)
        h.hop(x0, y1 - 3815 + 950 * i, x0 + 1300, y1 - 3785 + 950 * i, z, z + 1400, "#b8c7d3")
    h.hop(x0, y0 + 1000, x0 + 550, y0 + 3400, z, z + 800, SU)
    x0, y0, x1, y1 = P["110"]
    w = (x1 - x0) / 4
    for i in range(4):
        vat(z, "xi", x0 + w * (i + .5), y1 - 350, 0)
        if i:
            h.hop(x0 + w * i - 15, y1 - 1300, x0 + w * i + 15, y1, z, z + 1400, "#b8c7d3")
    for i in range(3):
        if i < 2:
            vat(z, "xi", x0 + 350, y1 - 3725 + 950 * i, 90)
        h.hop(x0, y1 - 4215 + 950 * i, x0 + 1300, y1 - 4185 + 950 * i, z, z + 1400, "#b8c7d3")
    h.hop(x1 - 550, y0 + 1000, x1, y0 + 3400, z, z + 800, SU)


def noi_that(ma, z):
    """Đúng khu, đúng chỗ như mặt bằng tầng 1; các tầng cùng công năng theo khung."""
    V = lambda *a: vat(z, *a)
    P = {p["ma"]: p["long"].bounds for p in k.phong(ma)}
    # 102 đọc tự do
    x2, yn, yb = X[1], P["102"][1], Y[2] - 110
    for y in (yn + 1875, yn + 5025):
        for s in (-1, 1):
            for i in (0, 1):
                V("ban-doc-6", x2 + s * (2400 + 3900 * i), y)
    ke = [Y[1] + 1000 + 1800 * i for i in range(3)]
    for y in ke:
        V("ke-doi", x2 - 3900, y)
    V("ke-doi", x2 + 3900, ke[2])
    for s in (-1, 1):
        x, y = x2 + 4350 + s * 1450, ke[2] - 1925
        V("sofa-3", x, y)
        V("ban-tra", x, y - 1125)
        V("sofa-1", x + s * 1425, y - 1125, -90 * s)
    V("ke-tuong", 3850, yb - 175)
    V("ban-may", 11300, yb - 300)
    for q in ((x2 - 650, yb - 400), (x2 + 650, yb - 400), (x2, yn + 640), (x2 + 4350, ke[2] - 1925),
              (x2 + 7150, ke[2]), (P["102"][0] + 410, yn + 6675)):
        cay(z, *q)
    # 103 sách mới
    x6, yc, xd = X[5], P["103"][3], P["103"][2]
    for x in (x6 - 3950, x6 - 2150, 44125, 45925):
        V("ke-tuong", x, yc - 190)
    for y in (Y[2] - 2600, Y[2] - 4400):
        V("ke-doi", x6 - 3950, y)
        V("ke-doi-3", x6 + 2600, y)
    for x in (x6 - 5300, x6 - 2600, x6 + 2600):
        V("trung-bay", x, Y[1] + 1650)
    yg = Y[2] - 4400
    V("sofa-3", xd - 435, yg, -90)
    V("ban-tra", xd - 1560, yg, 90)
    V("sofa-1", xd - 1560, yg + 1400)
    V("sofa-1", xd - 1560, yg - 1400, 180)
    for y in (Y[1] - 700, Y[1] + 700, yg - 1500, yg + 1500):
        cay(z, xd - 440, y)
    cay(z, 47300, yc - 490)
    # 104 đọc nhóm
    for d in (-5800, -2150, 2150, 5800):
        ban_tron(z, x6 + d, 4880, 6)
        V("ban-doc-6", x6 + d, 1400, 90)
    # 106 thảo luận
    x0, y0, x1, y1 = P["106"]
    for y in (y0 + 1915, y0 + 5065):
        for s in (-1, 1):
            V("ban-doc-6", (x0 + x1) / 2 + s * 1950, y)


def sanh(ma, z):
    """Hai góc ngồi chờ; tầng 1: cây lớn trong vòng ghế, hai quầy, kệ sau quầy; tầng trên: lan can ô thông tầng."""
    (cx, cy), r = M["vom"]["tam"], M["vom"]["r"]
    for s in (-1, 1):
        x, y = cx + s * 6675, cy - 1050
        vat(z, "sofa-3", x, y, -90 * s)
        vat(z, "ban-tra", x - s * 1125, y, 90)
        for d in (-1, 1):
            vat(z, "sofa-1", x - s * 1125, y + d * 1400, 0 if d > 0 else 180)
            cay(z, x, y + d * 1450)
    if not k.tang[ma].get("trong"):
        for s in (-1, 1):
            vat(z, "quay", cx + s * (r + 350), 4100, -90 * s)
            for d in (-1, 1):
                vat(z, "ke-tuong", cx + s * 7575, 4100 + d * 900, -90 * s)
        g = {q: math.pi / 4 - math.asin(700 / q) for q in (2050, 2650)}     # đầu băng song song lối vào 1400
        for i in range(4):
            for j in range(4):
                P = [(q, math.radians(45 + 90 * i) + g[q] * t) for q, t in
                     ((2050, j / 2 - 1), (2650, j / 2 - 1), (2650, j / 2 - .5), (2050, j / 2 - .5))]
                h.dun([(cx + q * math.cos(w), cy + q * math.sin(w)) for q, w in P], z, z + 450, NEM)
        h.dun(nhieu(cx, cy, 900, 12), z, z + 600, "#b08968")
        h.dun(nhieu(cx, cy, 130), z + 600, z + 1300, "#7a5a3c")
        for i, q in enumerate((900, 1100, 950, 500)):
            h.dun(nhieu(cx, cy, q, 12), z + 1300 + 400 * i, z + 1700 + 400 * i, LA)
        return
    for v in k.tang[ma]["trong"]:
        (cx, cy), r = v["tam"], v["r"]
        q0, q1 = nhieu(cx, cy, r + 60, 24), nhieu(cx, cy, r + 120, 24)
        for i in range(24):
            j = (i + 1) % 24
            h.dun([q0[i], q1[i], q1[j], q0[j]], z, z + 1100, "#9fd3e6")


for ma, t in k.tang.items():
    z, DANG = t["cot_san"] + SAU[ma], ma
    if ma == list(k.tang)[0]:
        nen()
    san(t.get("trong", []), lo_thang(ma) if SAU[ma] else [], z - t["san_day"], z)
    for _, p in k.cot():
        h.hop(*p.bounds, z, z + CAT, COT)
    tuong(ma, z)
    bac_thang(ma, z)
    ve_sinh(ma, z)
    noi_that(ma, z)
    sanh(ma, z)
    lam_go(ma, z, 0 if SAU[ma] else CH["lam"]["z"][0])
    if ma == list(k.tang)[0]:
        khung_mai_sanh()

# ---------------------------------------------------------------- mái, tường chắn, vòm kính
z = ZM + len(k.tang) * TACH
san(M["trong"], [], z - M["day"], z, k.tang["T1"]["tuong"][0]["day"] / 2)
r, zc = 110, z + M["tuong_chan"]
LM = CH["loi_mai"]                                          # cửa nắp lên mái trên thang 1
h.hop(*[LM["tam"][i] - LM["kich"][i] / 2 for i in (0, 1)], *[LM["tam"][i] + LM["kich"][i] / 2 for i in (0, 1)], z, z + LM["go_cao"], COT)
for q in ((X0 - r, Y0 - r, X1 + r, Y0 + r), (X0 - r, Y1 - r, X1 + r, Y1 + r),
          (X0 - r, Y0 + r, X0 + r, Y1 - r), (X1 - r, Y0 + r, X1 + r, Y1 - r)):
    h.hop(*q, z, zc, TUONG)
v, N, GO = M["vom"], 10, CH["vom"]["go_cao"]                    # gờ 300 quanh ô trống, chung chiều cao vòm như khối toàn nhà
ck = v["cao"] - GO                                              # phần kính nằm trên gờ
R = (v["r"] ** 2 + ck ** 2) / (2 * ck)
h.dun(nhieu(*v["tam"], v["r"] + 200, 24), z, z + GO, TUONG)
for i in range(N):
    a, e = [GO + (v["cao"] - GO) * j / N for j in (i, i + 1)]
    h.dun(nhieu(*v["tam"], math.sqrt(R * R - ((a + e) / 2 + R - v["cao"]) ** 2), 24), z + a, z + e, KINH)

# ---------------------------------------------------------------- đường gióng giữa các tầng, tên tầng, tên hình
muc = [(t["ten"], t["cot_san"], t["cot_san"] + SAU[ma]) for ma, t in k.tang.items()] + [("Mái", ZM, z)]
for (_, _, a), (_, _, e) in zip(muc, muc[1:]):
    for x, y in ((X0 - HO, Y1 + HO), (X1 + HO, Y0 - HO)):
        u, v0 = chieu(x, y, a + CAT)
        v1, d = chieu(x, y, e - 200)[1], h.mm(3)
        n = int((v1 - v0) / d)
        for i in range(1, n):
            h.net("A-MODL", (u, v0 + i * d), (u, v0 + (i + .55) * d))
for i, (ten, cot, a) in enumerate(muc):
    u, v0 = chieu(X0 - HO, Y1 + HO, 0)[0] + h.mm(1.5), chieu(X0, Y1, a)[1] - (0 if i else h.mm(11))
    h.chu("A-TEXT", (u, v0 - h.mm(12)), ten.upper(), 3, "trai")
    h.chu("A-TEXT", (u, v0 - h.mm(16.5)), f"{cot / 1000:+.3f}" if cot else "±0.000", 2.5, "trai")
h.ten_hinh((30500, 2400))
