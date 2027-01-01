# Mặt cắt 1-1: cắt y = 12000, nhìn về trục D. Vật xếp từ gần đến xa, vật xa bị cắt bỏ phần khuất.
import math
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union

h = b.hinh("MC-1")
v = h.v
mc = k.mat_cat(v["truc"], v["tai"], v["nhin"])
X0, Y0, X1, Y1 = k.bien()
NGOAI = -450                                   # ghi_chu: cốt nền ngoài nhà
ZM, TC, VOM = k.cao_mai(), k.mai["tuong_chan"], k.mai["vom"]
CX, RV = VOM["tam"][0], VOM["r"]
CV0, LAM = k.d["chung"]["vom"], k.d["chung"]["lam"]
DINH = ZM + CV0["cao"]
TIM = [x for _, x in k.truc_x]
CR = k.d["cot"]["rong"] / 2
TANG = [(m, t["cot_san"], t["cot_san"] + t["cao"]) for m, t in k.tang.items()]
DAM, DAM_R, VANH, GO = 700, 300, 500, CV0["go_cao"]   # giả định: dầm 300x700, dầm vành cao 500
TM = max(c["u1"] for c in mc["tuong"]) - X1     # nửa bề dày tường ngoài
XAM = "#8794a3"

lenh = {n: [] for n in ("sau", "tuong", "cot", "o", "kinh", "vat", "cay", "nguoi")}
che = [Polygon()]


def khuat(*g):
    che[0] = unary_union([che[0], *g])


def nhin(nhom, lop, *ds, bao=None):
    """Đường ở phía sau: chỉ giữ phần chưa bị vật gần hơn che."""
    for d in ds:
        q = LineString(d).difference(che[0])
        for g in getattr(q, "geoms", [q]):
            if g.length > 15:
                lenh[nhom].append(lambda lop=lop, p=list(g.coords): h.net(lop, p))
    if bao is not None:
        khuat(bao)


def o(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def dat(nhom, lop, ten, u, z):
    """Khối nhìn ngang, gốc ở chân; bị che thì rã ra và cắt phần khuất."""
    phan, bao = KH[ten]
    bao = Polygon([(u + x, z + y) for x, y in bao])
    if bao.intersection(che[0]).area < 100:
        lenh[nhom].append(lambda: h.khoi(lop, ten, (u, z)))
        return khuat(bao)
    for q in phan:
        if q[0] == "c":
            ps = list(Point(u + q[1][0], z + q[1][1]).buffer(q[2]).exterior.coords)
        else:
            ps = [(u + x, z + y) for x, y in q[1]]
            ps += ps[:1] if q[2] else []
        nhin(nhom, lop, ps)
    khuat(bao)


# ---- khối nội thất nhìn ngang
hc = lambda x0, y0, x1, y1: ("n", o(x0, y0, x1, y1)[:4], True)
ng = lambda *p: ("n", list(p), False)
KH = {}


def khoi(ten, phan, bao):
    KH[ten] = (phan, bao)
    b.tao_khoi(ten, phan)


ghe = lambda x: [hc(x - 210, 480, x + 210, 860), hc(x - 225, 420, x + 225, 480),
                 ng((x - 200, 420), (x - 200, 0)), ng((x + 200, 420), (x + 200, 0))]
sp = [-1200, -1010, -590, -210, 210, 590, 1010, 1200]
khoi("ban-doc", [ng((a, z), (c, z)) for a, c in zip(sp[::2], sp[1::2]) for z in (715, 750)]
     + [ng((s * 1200, 750), (s * 1200, 715)) for s in (-1, 1)]
     + [ng((s * x, 715), (s * x, 0)) for s in (-1, 1) for x in (1100, 1160)] + ghe(-800) + ghe(0) + ghe(800),
     o(-1200, 0, 1200, 860))
sach = []
for i, z in enumerate((100, 480, 860, 1240, 1620)):
    sach += [ng((-425, z), (425, z)), ng((-425, z + 25), (425, z + 25))]
    x, j = -400, 0
    while x < 330 - 60 * (i % 3):
        w, c = 38 + (j * 17 + i * 23) % 34, 225 + (j * 31 + i * 13) % 75
        sach.append(ng((x, z + 25), (x, z + c), (x + w, z + c), (x + w, z + 25)))
        x, j = x + w, j + 1
khoi("ke-sach", [hc(-450, 0, 450, 2000), ng((-425, 0), (-425, 1970), (425, 1970), (425, 0))] + sach, o(-450, 0, 450, 2000))
khoi("ban-may-ngang", [ng((-600, 750), (600, 750)), ng((-600, 715), (-225, 715)), ng((225, 715), (600, 715)),
                       hc(-300, 860, 300, 1220), hc(-280, 885, 280, 1200),
                       ng((-570, 715), (-570, 0)), ng((570, 715), (570, 0))] + ghe(0),
     [(-600, 0), (600, 0), (600, 750), (300, 860), (300, 1220), (-300, 1220), (-300, 860), (-600, 750)])
khoi("sofa-ngang", [hc(-425, 100, -270, 620), hc(270, 100, 425, 620), hc(-270, 100, 270, 420),
                    ng((-270, 620), (-270, 800), (270, 800), (270, 620)), ng((-360, 100), (-360, 0)), ng((360, 100), (360, 0))],
     o(-425, 0, 425, 800))
khoi("chau-cay", [("n", [(-170, 0), (170, 0), (220, 420), (-220, 420)], True)]
     + [ng((0, 420), (r * .36 * math.cos(math.radians(a)), 420 + r * .7 * math.sin(math.radians(a))),
           (r * .72 * math.cos(math.radians(a - 8)), 420 + r * math.sin(math.radians(a - 8))))
        for a, r in ((22, 520), (42, 760), (62, 980), (84, 1080), (104, 1020), (126, 900), (146, 700), (170, 500))],
     [(-170, 0), (170, 0), (220, 420), (350, 700), (345, 1000), (150, 1450), (-150, 1450), (-345, 1000), (-350, 700), (-220, 420)])
khoi("sofa-dau-hoi", [hc(-425, 100, 200, 620), ("n", [(200, 100), (425, 100), (425, 800), (270, 800), (200, 620)], True),
                      ng((-360, 100), (-360, 0)), ng((360, 100), (360, 0))], o(-425, 0, 425, 800))
khoi("ban-tra-ngang", [hc(-300, 360, 300, 400), ng((-260, 360), (-260, 0)), ng((260, 360), (260, 0))], o(-300, 0, 300, 400))
nua = [(0, 1490), (55, 1480), (60, 1440), (190, 1400), (225, 1330), (240, 850), (195, 850), (165, 1220), (150, 860), (125, 0), (30, 0), (0, 800)]
khoi("nguoi", [("c", (0, 1610), 105), ("n", nua + [(-x, y) for x, y in nua[::-1]], True)],
     [(-240, 850), (-125, 0), (125, 0), (240, 850), (190, 1400), (90, 1715), (-90, 1715), (-190, 1400)])

# ---- phần bị cắt
san = []
for s in mc["san"]:
    u0, u1 = s["u0"], s["u1"]
    t1 = s["ma"] == TANG[0][0]
    ps = [box(u0, s["z0"], u1, s["z1"])]
    for x in TIM:
        if u0 <= x <= u1:
            r = TM if x in (X0, X1) else DAM_R / 2
            ps.append(box(x - r, s["z1"] - DAM, x + r, s["z1"]))
    ps += [box(u - 250 * (d > 0), s["z1"] - VANH, u + 250 * (d < 0), s["z1"])
           for u, d in ((u0, -1), (u1, 1)) if u not in (X0 - TM, X1 + TM)]
    san.append(unary_union(ps))
SAN = unary_union(san)
tuong = [box(c["u0"], c["z0"], c["u1"], c["z1"]).difference(SAN) for c in mc["tuong"]]
tuong += [box(x - TM, ZM, x + TM, ZM + TC) for x in (X0, X1)]
go = [box(CX + d * RV - 75 + 75 * d, ZM, CX + d * RV + 75 + 75 * d, ZM + GO) for d in (-1, 1)]
khuat(SAN, *go, *tuong, *[box(c["u0"], c["z0"], c["u1"], c["z1"]) for c in mc["cua"]])

# ---- sảnh: cây lớn giữa vòng ghế tròn, mặt cắt đi qua tâm
T1 = TANG[0][0]
SX, SZ = .536, .92                             # tán rộng 2200 như ký hiệu cay-lon trên mặt bằng
CZ = lambda z: 2700 + (z - 4050) * SZ
tan = unary_union([Polygon([(CX + (x + r * math.cos(t * math.pi / 18)) * SX, CZ(z + r * math.sin(t * math.pi / 18))) for t in range(36)]) for x, z, r in (
    (-1150, 5000, 720), (-1300, 5750, 700), (-750, 6500, 720), (100, 6950, 700), (850, 6450, 740), (1350, 5700, 700),
    (1100, 4950, 700), (300, 4800, 780), (-400, 4750, 700), (0, 5800, 1200))])
nhin("cay", "A-PLNT", list(tan.exterior.coords))
for i, (x, z, r) in enumerate([(-900, 5200, 420), (-650, 6050, 480), (150, 6450, 420), (750, 5900, 500), (850, 5100, 380),
                               (0, 5350, 460), (-1250, 5600, 300), (1350, 5500, 280), (-150, 6900, 300), (350, 5850, 260)]):
    a0 = 200 + 23 * i % 60
    nhin("cay", "A-PLNT", [(CX + (x + r * math.cos(math.radians(a0 + 15 * j))) * SX, CZ(z + r * math.sin(math.radians(a0 + 15 * j)))) for j in range(11)])
khuat(tan)
than = [(CX - 170, 620), (CX - 100, 1000), (CX - 85, 2000), (CX - 420, 3000)]
than2 = [(CX + 170, 620), (CX + 100, 1000), (CX + 90, 1950), (CX + 440, 3000)]
nhin("cay", "A-PLNT", than, than2, [(CX - 230, 3000), (CX - 15, 2300), (CX + 35, 2300), (CX + 250, 3000)],
     bao=Polygon(than + than2[::-1]))
nhin("vat", "A-FURN", o(CX - 700, 0, CX + 700, 600), [(CX - 700, 530), (CX + 700, 530)])
nhin("cay", "A-PLNT", [(CX - 660 + 60 * i, 605 + 35 * math.sin(math.pi * i / 22)) for i in range(23)])
khuat(box(CX - 700, 0, CX + 700, 640))
R0, R1, HO = 2050, 2650, 700                   # vòng ghế như mặt bằng: hở 1400 ở bốn phía, nên thấy hai băng phía sau
goc = lambda r, t: r * math.sin(math.pi / 4 - t * (math.pi / 4 - math.asin(HO / r)))
for d in (-1, 1):
    a, m1, c = (CX + d * q for q in (goc(R0, 1), goc(R0, -1), goc(R1, -1)))
    nhin("vat", "A-FURN", [(a, 0), (a, 450), (c, 450), (c, 0)], [(a, 390), (c, 390)], [(m1, 0), (m1, 450)],
         *[[(CX + d * goc(R0, t), 0), (CX + d * goc(R0, t), 390)] for t in (-.5, 0, .5)], bao=box(min(a, c), 0, max(a, c), 450))

# ---- nội thất và người, đúng khu trên mặt bằng
# Tầng 1 theo vị trí các AI nội thất đã đặt trên mặt bằng (phần y > 12000); tầng 2, 3 là giả định.
# mỗi hàng: tên khối, lớp, hoành độ; hàng trước gần người nhìn hơn
KE = lambda *us: ("ke-sach", "A-FURN", [u + 900 * i for u, n in us for i in range(n)])
BAY = {T1: [("nguoi", "A-BEYD", (7950, 20100, 28400, 40000)),
            ("sofa-ngang", "A-FURN", (18450, 29550)), ("chau-cay", "A-PLNT", (15150, 17325, 30675)),
            KE((1850, 6), (9650, 6)),
            ("sofa-dau-hoi", "A-FURN", (47455,)), ("ban-tra-ngang", "A-FURN", (46330,)), ("sofa-ngang", "A-FURN", (46330,)), ("chau-cay", "A-PLNT", (47450,)),
            KE((33800, 6), (41700, 3)), KE((43675, 4)), ("chau-cay", "A-PLNT", (7350, 8650))]}
for m, us in zip(list(k.tang)[1:], ((15400, 19900), (4250, 28000))):
    BAY[m] = [("nguoi", "A-BEYD", us), ("ban-doc", "A-FURN", (2400, 6100, 9800, 13500)), ("sofa-ngang", "A-FURN", (29200, 30200)),
              KE((35400, 5), (43100, 4)), ("chau-cay", "A-PLNT", (600, 31300, 47200))]
for m, z, zt in TANG:
    for ten, lop, us in BAY[m]:
        for u in us:
            dat("cay" if lop == "A-PLNT" else "vat", lop, ten, u, z)

# ---- nửa sau của ô thông tầng: lan can, mép sàn, vòm
for m, z, zt in TANG[1:]:
    for g in range(15, 180, 15):
        x = CX + RV * math.cos(math.radians(g))
        nhin("o", "A-BEYD", [(x - 20, z), (x - 20, z + 1050)], [(x + 20, z), (x + 20, z + 1050)])
        x2 = CX + RV * math.cos(math.radians(g + 7.5))
        nhin("kinh", "A-GLAZ", [(x2 - 60, z + 350), (x2 + 60, z + 700)])
    nhin("o", "A-BEYD", *[[(CX - RV, z + t), (CX + RV, z + t)] for t in (100, 1050, 1100)])
for z, tren in [(q[1], 0) for q in TANG[1:]] + [(ZM, GO)]:
    nhin("o", "A-BEYD", *[[(CX - RV, q), (CX + RV, q)] for q in sorted({z - VANH, z, z + tren})],
         bao=box(CX - RV, z - VANH, CX + RV, z + tren))
CV = DINH - ZM - GO
RC = (RV ** 2 + CV ** 2) / (2 * CV)            # bán kính chỏm cầu
ZC = DINH - RC
GOC = math.degrees(math.asin(RV / RC))
rong = lambda z: math.sqrt(max(RC ** 2 - (z - ZC) ** 2, 0))
cap = [ZM + GO + CV * i / 20 for i in range(21)]
RD = 400                                       # vành đỉnh như chi tiết 2; số nan, số vòng đai theo khung
zc = lambda r: ZC + math.sqrt(RC ** 2 - r ** 2)
gd = math.degrees(math.asin(RD / RC))
VONG = [RC * math.sin(math.radians(gd + (GOC - gd) * i / (CV0["so_vong_dai"] + 1))) for i in range(CV0["so_vong_dai"] + 1)]
for g in range(1, CV0["so_nan"] // 2):
    c = math.cos(2 * math.pi * g / CV0["so_nan"])
    nhin("o", "A-BEYD", [(CX + c * rong(z), z) for z in [ZM + GO + (zc(RD) - ZM - GO) * i / 20 for i in range(21)]])
for z in map(zc, VONG):
    nhin("o", "A-BEYD", [(CX - rong(z), z), (CX + rong(z), z)])
khuat(Polygon([(CX - rong(z), z) for z in cap] + [(CX + rong(z), z) for z in cap[::-1]]))
nhin("tuong", "A-BEYD", [(X0 + TM, ZM + TC), (X1 - TM, ZM + TC)], [(X0 + TM, ZM + TC - 60), (X1 - TM, ZM + TC - 60)])

# ---- hàng cột trục C, dầm, tường ngăn, cửa, rồi tường sau trục D
yc = min(y for _, y in k.truc_y if y > v["tai"])
for m, z, zt in TANG:
    for x in TIM:
        c0, c1 = (NGOAI if m == T1 and x == t else z for t in (X0, X1))   # mặt ngoài cột biên xuống tới nền
        nhin("cot", "A-BEYD", [(x - CR, c0), (x - CR, zt)], [(x + CR, c1), (x + CR, zt)], bao=box(x - CR, z, x + CR, zt))
    nhin("tuong", "A-BEYD", [(X0, zt - DAM), (X1, zt - DAM)], bao=box(X0, zt - DAM, X1, zt))
    cua = k.cua(m)
    ngang = [w for w in k.tang[m]["tuong"] if w["tu"][1] == w["den"][1] > v["tai"]]
    for y in sorted({w["tu"][1] for w in ngang}):
        for w in (w for w in ngang if w["tu"][1] == y):
            a, c = sorted((w["tu"][0], w["den"][0]))
            lo = []
            for q in (q for q in cua if q["tuong"] == w["ma"]):
                x0, x1 = sorted((q["a"][0], q["b"][0]))
                z0, z1 = z + q["be"], z + q["be"] + q["cao"]
                g, xm = box(x0, z0, x1, z1), (x0 + x1) / 2
                if q["loai"] == "so":           # khung, hai đố đứng, một đố ngang
                    nhin("kinh", "A-GLAZ", o(x0, z0, x1, z1), o(x0 + 60, z0 + 60, x1 - 60, z1 - 60))
                    n = max(1, round((x1 - x0) / 1000))
                    nhin("kinh", "A-GLAZ", *[[(x0 + (x1 - x0) * i / n, z0 + 60), (x0 + (x1 - x0) * i / n, z1 - 60)] for i in range(1, n)])
                elif q["loai"] == "di" or q["ma"] == "TM":
                    nhin("tuong", "A-BEYD", [(x0, z0), (x0, z1), (x1, z1), (x1, z0)],
                         [(x0 + 60, z0), (x0 + 60, z1 - 60), (x1 - 60, z1 - 60), (x1 - 60, z0)])
                    if q["canh"] == 2 or q["ma"] == "TM":
                        nhin("tuong", "A-BEYD", [(xm, z0), (xm, z1 - 60)])
                    if q["loai"] == "di":
                        for t in ((xm - 90, xm + 90) if q["canh"] == 2 else (x1 - 140,)):
                            nhin("tuong", "A-BEYD", [(t, z0 + 900), (t, z0 + 1150)])
                else:                           # lối trống: nhìn xuyên qua
                    nhin("tuong", "A-BEYD", [(x0, z0), (x0, z1), (x1, z1), (x1, z0)])
                    lo.append(g)
            if y > yc:
                continue
            nhin("tuong", "A-BEYD", *[[(t, z), (t, zt)] for t in (a - TM, c + TM) if X0 < t < X1],
                 bao=box(a - TM, z, c + TM, zt).difference(unary_union(lo)))
        if y == yc:                             # khu tra cứu, thấy qua khoảng hở giữa hai tường
            for u in [21000 + d * (1500 + 1200 * i) for d in (-1, 1) for i in range(5)] if m == T1 else (17200, 18400, 19600):
                dat("vat", "A-FURN", "ban-may-ngang", u, z)
            for u in (12295, 29705):            # kệ dựa tường ngăn, thấy đầu hồi
                nhin("vat", "A-FURN", o(u - 175, z, u + 175, z + 2000), bao=box(u - 175, z, u + 175, z + 2000))
            if m == T1:
                for u in (17100, 24900):
                    dat("cay", "A-PLNT", "chau-cay", u, z)

# ================= vẽ: đất, phần cắt, phần sau, nội thất, ghi chú =================
E, W = X1 + 3000, X0 - 3000
for a, c in ((W, X0 - TM), (X1 + TM, E)):
    h.net("A-SECT", (a, NGOAI), (c, NGOAI))
    h.to("A-HATC", [(a, NGOAI), (c, NGOAI), (c, NGOAI - 450), (a, NGOAI - 450)], "EARTH")
s1 = next(s for s in mc["san"] if s["ma"] == TANG[0][0])
for a, c in zip(TIM, TIM[1:]):
    a, c = a + (TM if a == X0 else DAM_R / 2), c - (TM if c == X1 else DAM_R / 2)
    h.to("A-HATC", [(a, s1["z0"]), (c, s1["z0"]), (c, s1["z0"] - 450), (a, s1["z0"] - 450)], "EARTH")
for p in san + go:
    for g in getattr(p, "geoms", [p]):
        h.to("A-HATC", list(g.exterior.coords)[:-1], "SOLID", rgb=XAM)
    h.da_giac("A-SECT", p)
for p in tuong:
    h.to("A-HATC", list(p.exterior.coords)[:-1], "ANSI31")
    h.da_giac("A-SECT", p)
for x in (X0, X1):
    h.hcn("A-SECT", x - TM - 40, ZM + TC - 60, x + TM + 40, ZM + TC)
for c in mc["cua"]:
    um = (c["u0"] + c["u1"]) / 2
    for u in (c["u0"], c["u1"]):
        h.net("A-BEYD", (u, c["z0"]), (u, c["z1"]))
    h.hcn("A-GLAZ", um - 12, c["z0"] + 60, um + 12, c["z1"] - 60)
    for z in (c["z0"], c["z1"] - 60):
        h.hcn("A-GLAZ", um - 50, z, um + 50, z + 60)
for m, z, zt in TANG[1:]:                      # lan can bị cắt ở hai mép ô
    for d in (-1, 1):
        a, c = sorted((CX + d * RV, CX + d * (RV + 40)))
        h.hcn("A-SECT", a, z, c, z + 1050)
        h.hcn("A-SECT", a - 15, z + 1050, c + 15, z + 1100)
for r in (RC, RC - 70):                        # vòm kính bị cắt
    g = math.degrees(math.asin(min(1, (ZM + GO - ZC) / r)))
    h.cung("A-GLAZ", (CX, ZC), r, g, 180 - g)
for q in VONG + [-q for q in VONG]:            # vòng đai bị cắt
    g = math.pi / 2 - math.asin(q / RC)
    h.net("A-SECT", [(CX + r * math.cos(g), ZC + r * math.sin(g)) for r in (RC - 130, RC + 20)])
lx = X1 + CR                                   # lam nhôm mặt Đông, thấy cạnh 200
h.hcn("A-BEYD", lx, LAM["z"][0], lx + LAM["sau"], LAM["z"][1])
for m, z, zt in TANG:
    h.net("A-BEYD", (X1 + TM, zt - 100), (lx, zt - 100))
# bậc ngoài cửa D3 hai đầu hồi, phía sau mặt cắt
B3 = k.d["chung"]["bac_d3"]
for goc, s in ((X0, -1), (X1, 1)):
    for i in range(B3["so_bac"]):
        x = goc + s * B3["cach_truc"]
        q = x + s * (B3["sau_chieu_nghi"] + B3["rong"] * (B3["so_bac"] - 1 - i))
        h.hcn("A-BEYD", min(x, q), NGOAI + B3["cao"] * i, max(x, q), NGOAI + B3["cao"] * (i + 1))
for nhom in lenh.values():
    for f in nhom:
        f()

for n, x in k.truc_x:
    z = DINH if abs(x - CX) < RV else ZM + TC    # chừa thân nhà để không gạch qua cây, cột
    h.net("A-AXIS", (x, -3600), (x, -DAM - 150))
    h.net("A-AXIS", (x, z + 100), (x, z + 700))
    h.tron("A-AXIS", (x, -4000), 400)
    h.chu("A-TEXT", (x, -4000), n, 3)
h.kt_ngang(TIM, -2000, -1000)
h.kt_ngang([X0, X1], -2900, -1000)
h.kt_ngang([CX - RV, CX, CX + RV], ZM - 1000, ZM - VANH)
cs = sorted({z for c in mc["cua"] for z in (c["z0"], c["z1"])} | {z for _, z, _ in TANG} | {ZM, ZM + TC})
h.kt_dung(cs, X0 - 1500, X0 - TM - 200)
moc = [(NGOAI, "NỀN NGOÀI NHÀ")] + [(z, k.tang[m]["ten"].upper()) for m, z, _ in TANG]
moc += [(ZM, "MẶT MÁI"), (ZM + TC, "ĐỈNH TƯỜNG CHẮN"), (DINH, "ĐỈNH VÒM KÍNH")]
h.kt_dung([z for z, _ in moc[1:]], X1 + 2000, X1 + 800)   # khoảng -0.450..0 đọc ở cao độ
h.kt_dung([NGOAI, DINH], X1 + 2800, X1 + 2200)
for z, t in moc:
    h.cao_do((X1 + 3300, z), z)
    h.chu("A-TEXT", (X1 + 4650, z + 150), t, 2, "trai")
for i, (m, z, zt) in enumerate(TANG):
    ten = {p["ma"]: p["ten"] for p in k.phong(m)}
    for ma, u in (("102", 4000), ("101", 18300), ("103", 36200), ("105", 14000)):
        h.chu("A-TEXT", (u, z + 3100), ten[ma], 2.5 if ma != "105" else 2)
h.net("A-TEXT", (CX + 1800, ZC + math.sqrt(RC ** 2 - 1800 ** 2)), (CX + 2700, DINH + 700), (CX + 5400, DINH + 700))
h.chu("A-TEXT", (CX + 2800, DINH + 900), "VÒM KÍNH", 2.5, "trai")
h.ten_hinh(((X0 + X1) / 2, -5150))
