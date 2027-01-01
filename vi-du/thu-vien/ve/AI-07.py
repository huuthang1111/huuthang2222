# Mặt đứng Nam (trục 1-7). Vật ở trước che vật ở sau: mọi nét phía sau đi qua khuat() với vùng che.
import math

h = b.hinh("MD-NAM")
X0, _, X1, _ = k.bien()
DAT, MAI = -450, k.cao_mai()                      # ghi_chu: cốt nền ngoài -0.450
DINH, NT = MAI + k.mai["tuong_chan"], 110         # đỉnh tường chắn mái; nửa bề dày tường ngoài
CUA, TANG = k.mat_dung("NAM"), list(k.tang.values())
NC = k.d["cot"]["rong"] / 2
MS, BS, VK, LM = (k.d["chung"][q] for q in ("mai_sanh", "bac_sanh", "vom", "lam"))
(S0, S1), SZ, SD = MS["x"], MS["day"], MS["mep_cao"]
SANH, (L0, L1) = LM["tru_x"], LM["z"]             # đoạn không có lam; chân và đỉnh lam


def khuat(lop, diem, che, kin=False):
    """Vẽ phần của đường gấp khúc không bị các đa giác trong che lấp."""
    ds = list(diem) + ([diem[0]] if kin else [])
    duong = []
    for (ax, ay), (bx, by) in zip(ds, ds[1:]):
        dx, dy, dai = bx - ax, by - ay, math.hypot(bx - ax, by - ay)
        kq = []                                   # các khoảng bị che, tham số 0..1
        for q in che:
            xs, ys = [p[0] for p in q], [p[1] for p in q]
            if max(ax, bx) < min(xs) or min(ax, bx) > max(xs) or max(ay, by) < min(ys) or min(ay, by) > max(ys):
                continue
            ts = [0, 1]
            for (px, py), (qx, qy) in zip(q, q[1:] + q[:1]):
                ex, ey = qx - px, qy - py
                m = dx * ey - dy * ex
                if abs(m) > 1e-9:
                    r, w = ((px - ax) * ey - (py - ay) * ex) / m, ((px - ax) * dy - (py - ay) * dx) / m
                    if 0 < r < 1 and 0 <= w <= 1:
                        ts.append(r)
            ts.sort()
            kq += [(r0, r1) for r0, r1 in zip(ts, ts[1:])
                   if trong(ax + dx * (r0 + r1) / 2, ay + dy * (r0 + r1) / 2, q)]
        r = 0
        for r0, r1 in sorted(kq) + [(1, 1)]:
            if (r0 - r) * dai > 5:
                a, c = (ax + r * dx, ay + r * dy), (ax + r0 * dx, ay + r0 * dy)
                if duong and r == 0 and math.dist(duong[-1][-1], a) < .01:
                    duong[-1].append(c)
                else:
                    duong.append([a, c])
            r = max(r, r1)
    for d in duong:
        h.net(lop, d)


def trong(x, y, q):
    """Điểm nằm trong đa giác q."""
    return sum((a[1] > y) != (c[1] > y) and x < a[0] + (y - a[1]) * (c[0] - a[0]) / (c[1] - a[1])
               for a, c in zip(q, q[1:] + q[:1])) % 2 == 1


def ohcn(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---- vật phía trước, tính trước để che
def nguoi(x, z, s=1):
    than = [(-90, 0), (-110, 780), (-230, 800), (-250, 1330), (-120, 1430), (-60, 1450), (-105, 1560), (-80, 1680), (0, 1720),
            (80, 1680), (105, 1560), (60, 1450), (120, 1430), (250, 1330), (230, 800), (110, 780), (130, 0), (30, 0), (0, 700), (-20, 0)]
    return [(x + s * a, z + c) for a, c in than]


def bui(x0, x1, cao, buoc=420):
    n = round((x1 - x0) / buoc)
    ps = [(x0, DAT)]
    for i in range(n * 8 + 1):
        t = i / (n * 8)
        ps.append((x0 + t * (x1 - x0), DAT + cao * (.62 + .2 * abs(math.sin(math.pi * n * t)) + .13 * math.sin(5.3 * t * n / 3))))
    return ps + [(x1, DAT)]


NGUOI = [nguoi(20150, DAT), nguoi(20750, DAT, -1), nguoi(27300, DAT)]
BUI = [bui(a, c, 700) for a, c in ((600, 7000), (8700, 15400), (32700, 39300), (40700, 47400))]
truoc = NGUOI + BUI                               # vùng che nới 1 mm để nét trùng mép không vẽ hai lần
B0, B1 = BS["x"]
bac = [ohcn(B0 - 1, DAT - 1, B1 + 1, 1)]
mai_sanh = [ohcn(S0 - 1, SZ - 1, S1 + 1, SZ + SD + 1)]
LAM = []                                          # tim lam, đối xứng trong từng đoạn giữa trục biên và sảnh
for d0, d1 in ((X0, SANH[0]), (SANH[1], X1)):
    d0, d1 = d0 + LM["tim_dau_cach_truc"], d1 - LM["tim_dau_cach_truc"]
    LAM += [d0 + LM["cach"] * i for i in range(int((d1 - d0) // LM["cach"]) + 1)]
LR = LM["rong"] / 2
lam = [ohcn(u - LR - 1, L0 - 1, u + LR + 1, L1 + 1) for u in LAM]
COT = [x for _, x in k.truc_x]
cot = [ohcn(x - NC - 1, DAT, x + NC + 1, MAI + 1) for x in COT]
che_cot = truoc + bac + mai_sanh + lam
che_tuong = che_cot + cot
che_san = che_tuong + [ohcn(c["u0"] - 1, c["z0"] - 1, c["u1"] + 1, c["z1"] + 1) for c in CUA]

# ---- nền đất
h.net("A-ELEV", (-5000, DAT), (49900, DAT))
h.to("A-HATC", ohcn(-5000, DAT - 300, 49900, DAT), "EARTH")

# ---- bao nhà: cột nhô trước tường, dải tường từng tầng, tường chắn mái
for x in COT:
    khuat("A-ELEV", [(x - NC, DAT), (x - NC, MAI)], che_cot)
    khuat("A-ELEV", [(x + NC, DAT), (x + NC, MAI)], che_cot)
khuat("A-ELEV", [(X0 - NC, MAI), (X1 + NC, MAI)], lam)
for t in TANG:                                    # mép sàn; đáy dải tường là đỉnh vách kính
    khuat("A-ELEV", [(X0, t["cot_san"]), (X1, t["cot_san"])], che_san)
    if t["cot_san"]:
        khuat("A-ELEV", [(X0, t["cot_san"] - t["san_day"]), (X1, t["cot_san"] - t["san_day"])], che_tuong)
khuat("A-ELEV", [(X0, MAI - k.mai["day"]), (X1, MAI - k.mai["day"])], che_tuong)
h.hcn("A-ELEV", X0 - NT, MAI, X1 + NT, DINH - 60)
h.hcn("A-ELEV", X0 - NT - 50, DINH - 60, X1 + NT + 50, DINH)
h.to("A-HATC", ohcn(X0 - NT, MAI, X1 + NT, DINH - 60), "DOTS")

# ---- vòm kính: chỏm cầu trên gờ bê tông, chia như chi tiết 2; phần dưới đỉnh tường chắn bị khuất
v = k.mai["vom"]
vx, vr, vc, ZV = v["tam"][0], v["r"], VK["cao"] - VK["go_cao"], MAI + VK["cao"]
R = (vr ** 2 + vc ** 2) / (2 * vc)
RD = 400                                          # bán kính vành đỉnh, theo CT-2
g0, g1 = math.asin(RD / R), math.asin(vr / R)
ban_kinh = lambda z: math.sqrt(max(0, R * R - (z - ZV + R) ** 2))
zc = lambda r: ZV - R + math.sqrt(R * R - r * r)
bao = [DINH + (ZV - DINH) * math.sin(math.pi / 2 * i / 24) for i in range(25)]
h.net("A-GLAZ", [(vx - ban_kinh(z), z) for z in bao] + [(vx + ban_kinh(z), z) for z in bao[-2::-1]])
for i in range(1, VK["so_nan"] // 2):             # nan nửa trước, hai nan biên trùng đường bao
    c = -math.cos(2 * math.pi * i / VK["so_nan"])
    h.net("A-GLAZ", [(vx + c * ban_kinh(z), z) for z in (DINH + (zc(RD) - DINH) * j / 16 for j in range(17))])
for i in range(VK["so_vong_dai"] + 1):            # vành đỉnh rồi các vòng đai
    z = zc(R * math.sin(g0 + (g1 - g0) * i / (VK["so_vong_dai"] + 1)))
    if z > DINH:
        h.net("A-GLAZ", (vx - ban_kinh(z), z), (vx + ban_kinh(z), z))

# ---- cửa: vách kính và cửa đi, từng tầng, trái sang phải
for t in k.tang:
    for c in sorted((c for c in CUA if c["tang"] == t), key=lambda c: c["u0"]):
        u0, u1, z0, z1 = c["u0"], c["u1"], c["z0"], c["z1"]
        lop = "A-DOOR" if c["loai"] == "di" else "A-GLAZ"
        khuat(lop, ohcn(u0, z0, u1, z1), che_tuong, True)
        if c["loai"] == "di":
            um = (u0 + u1) / 2
            h.net(lop, (u0 + 50, z0), (u0 + 50, z1 - 50), (u1 - 50, z1 - 50), (u1 - 50, z0))
            h.net(lop, (um, z0), (um, z1 - 50))
            for a, e, s in ((u0 + 50, um, -1), (um, u1 - 50, 1)):
                h.hcn(lop, a + 90, z0 + 250, e - 90, z1 - 140)
                x = um + s * 45
                h.hcn(lop, x - 14, z0 + 850, x + 14, z0 + 1350)
                h.net("A-GLAZ", (a + 260, z0 + 1500), (a + 520, z0 + 2000))
                h.net("A-GLAZ", (a + 340, z0 + 1450), (a + 600, z0 + 1950))
            continue
        n = round((u1 - u0) / 1250)                                    # ô kính rộng khoảng 1250
        o = (u1 - u0) / n
        ngang = [2600] if z0 == 0 else [1100, 2600]
        for i in range(n):
            a, e = u0 + i * o + 30, u0 + (i + 1) * o - 30
            for d0, d1 in zip([0] + ngang, ngang + [z1 - z0]):
                khuat("A-GLAZ", ohcn(a, z0 + d0 + 30, e, z0 + d1 - 30), che_cot, True)
            if SANH[0] < a < SANH[1] and i % 2 == 0:                    # vệt phản chiếu, chỉ đoạn không lam
                for d in (0, 130):
                    khuat("A-GLAZ", [(a + 300 + d, z0 + 1500 - d / 2), (a + 750 + d, z0 + 2250 - d / 2)], che_cot)

# ---- lam nhôm đứng 100x200; lam mặt Đông thấy cạnh 200
for u in LAM:
    h.hcn("A-LOUV", u - LR, L0, u + LR, L1)
h.hcn("A-LOUV", X1 + NC, L0, X1 + NC + LM["sau"], L1)

# ---- mái sảnh công xôn: mép ngoài và mối chia nhịp; bậc cấp
h.hcn("A-ELEV", S0, SZ, S1, SZ + SD)
h.net("A-GLAZ", (S0, SZ + SD - 24), (S1, SZ + SD - 24))
for i in range(1, MS["so_nhip"]):
    x = S0 + (S1 - S0) * i / MS["so_nhip"]
    h.net("A-ELEV", (x, SZ), (x, SZ + SD))
for i in range(BS["so_bac"]):
    khuat("A-ELEV", ohcn(B0, DAT + BS["cao"] * i, B1, DAT + BS["cao"] * (i + 1)), truoc, True)

# ---- bậc ngoài cửa D3 hai đầu hồi
B3 = k.d["chung"]["bac_d3"]
for goc, s in ((X0, -1), (X1, 1)):
    for i in range(B3["so_bac"]):
        x = goc + s * B3["cach_truc"]
        q = x + s * (B3["sau_chieu_nghi"] + B3["rong"] * (B3["so_bac"] - 1 - i))
        h.hcn("A-ELEV", min(x, q), DAT + B3["cao"] * i, max(x, q), DAT + B3["cao"] * (i + 1))

# ---- người, bụi cây, cây
for p in NGUOI:
    h.net("A-ELEV", p, kin=True)
for p in BUI:
    h.net("A-PLNT", p)
    for i in range(6, len(p) - 6, 9):
        x, z = p[i]
        h.net("A-PLNT", (x - 60, DAT + 60), (x, z - 180), (x + 70, DAT + 90))
cx, cz = -2900, 4300
tan = [(cx + (1650 + 170 * abs(math.sin(a * 4.5)) + 90 * math.sin(2.3 * a)) * math.cos(a),
        cz + (2000 + 170 * abs(math.sin(a * 4.5)) + 90 * math.sin(3.1 * a)) * math.sin(a)) for a in (i * math.pi / 45 for i in range(90))]
h.net("A-PLNT", tan, kin=True)
khuat("A-PLNT", [(cx - 150, DAT), (cx - 90, 1500), (cx - 80, 3200)], [tan])
khuat("A-PLNT", [(cx + 150, DAT), (cx + 90, 1500), (cx + 80, 3200)], [tan])
for a, r in ((90, 1500), (55, 1250), (125, 1250), (20, 950), (160, 950)):
    a = math.radians(a)
    h.net("A-PLNT", (cx, 2600), (cx + .5 * r * math.cos(a), 3500 + .3 * r * math.sin(a)), (cx + r * math.cos(a), cz + r * math.sin(a)))
for i in range(16):
    a, r = i * 2.4, 350 + 72 * i
    h.cung("A-PLNT", (cx + .85 * r * math.cos(a), cz + r * math.sin(a)), 150, 200, 340)

# ---- trục, kích thước
for ten, x in k.truc_x:
    h.net("A-AXIS", (x, DAT - 400), (x, -2600))               # hở chỗ chữ kích thước tổng
    h.net("A-AXIS", (x, -3050), (x, -3500))
    h.tron("A-AXIS", (x, -3900), 400)
    h.chu("A-TEXT", (x, -3900), ten, 3)
h.kt_ngang(COT, -2300, -1700)
h.kt_ngang([X0, X1], -3000, -2300)
CAO = [(DAT, "NỀN NGOÀI NHÀ")] + [(t["cot_san"], t["ten"].upper()) for t in TANG] + \
      [(MAI, "MẶT MÁI"), (DINH, "ĐỈNH TƯỜNG CHẮN"), (ZV, "ĐỈNH VÒM KÍNH")]
h.kt_dung([z for z, _ in CAO[1:]], 50000, 48800)    # khoảng -0.450..0 quá thấp cho chữ số: đọc ở cao độ
h.kt_dung([DAT, ZV], 50800, 50200)
for z, ten in CAO:
    h.net("A-DIMS", (51100, z), (51900, z))
    h.cao_do((51700, z), z)
    h.chu("A-TEXT", (52980, z + 150), ten, 2, "trai")

# ---- chú thích, tên hình
def dan(p, q, r, dong, can):
    h.tron("A-TEXT", p, 40)
    h.net("A-TEXT", p, q, r)
    for i, t in enumerate(dong):
        h.chu("A-TEXT", (r[0] + (100 if can == "trai" else -100), r[1] - 330 * i), t, 2.2, can)


dan((LAM[4], 12200), (4000, 15200), (4600, 15200), [f"LAM NHÔM ĐỨNG {LM['rong']}x{LM['sau']}, CÁCH {LM['cach']}"], "trai")
dan((vx + 1200, 14100), (vx + 2600, 15600), (vx + 3200, 15600), ["VÒM KÍNH"], "trai")
dan((40000, 13000), (41200, 15200), (41800, 15200), ["TƯỜNG CHẮN MÁI"], "trai")
dan((28800, SZ + 75), (28800, -1050), (28600, -1050), ["MÁI SẢNH KÍNH", f"VƯƠN {MS['vuon']}, ĐÁY {SZ / 1000:+.3f}"], "phai")
h.ten_hinh((24000, -5000))
