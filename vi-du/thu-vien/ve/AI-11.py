# Khối toàn nhà, nhìn từ Tây Nam. Khối chỉ chạm mặt nhau, không xuyên nhau.
import math

h = b.hinh("3D")
KINH, TUONG, SAN, LAM, COT, DAT = "#5fb7d6", "#e8edf2", "#c4ced8", "#e08a3c", "#aeb9c4", "#59636e"
KHUNG, CUA, NEN, LAT = "#8f9ba7", "#7d6a58", "#9aa5b0", "#75808b"

x0, y0, x1, y1 = k.bien()
tangs = list(k.tang.values())
day = max(w["day"] for w in tangs[0]["tuong"] if w["tu"][1] == w["den"][1] == y0)
r = day / 2
X0, Y0, X1, Y1 = x0 - r, y0 - r, x1 + r, y1 + r             # mặt ngoài tường
CX0, CY0, CX1, CY1 = (f(p.bounds[i] for _, p in k.cot()) for i, f in enumerate((min, min, max, max)))  # mặt ngoài cột
ZM, DM = k.cao_mai(), k.mai["day"]
NGOAI = -450                                                # cốt nền, theo ghi_chu
lo = k.mai["trong"][0]
(cx, cy), R = lo["tam"], lo["r"]
R_GO = R + 200                                              # gờ 150 và tôn úp nhô 50, như CT-2
_m = k.d["chung"]["mai_sanh"]
(MX0, MX1), VUON, MZ, SO, MEP = _m["x"], _m["vuon"], _m["day"], _m["so_nhip"], _m["mep_cao"]


def giac(rr, n=24, xoay=0.0):
    return [(cx + rr * math.cos(2 * math.pi * i / n + xoay), cy + rr * math.sin(2 * math.pi * i / n + xoay)) for i in range(n)]


def tam_san(z0, z1, co_lo):
    """Tấm sàn tới mặt ngoài tường; ô tròn khoét thành bát giác gần bằng diện tích ô, tám mảnh lồi, mép nằm khuất dưới gờ vòm."""
    if not co_lo:
        return h.hop(X0, Y0, X1, Y1, z0, z1, SAN)
    a = R_GO * math.cos(math.pi / 24) * math.cos(math.pi / 8)
    c = a * math.tan(math.pi / 8)
    h.hop(cx + a, Y0, X1, Y1, z0, z1, SAN)
    h.hop(cx - a, cy + a, cx + a, Y1, z0, z1, SAN)
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        h.dun([(cx + sx * a, cy + sy * a), (cx + sx * c, cy + sy * a), (cx + sx * a, cy + sy * c)], z0, z1, SAN)
    h.hop(cx - a, Y0, cx + a, cy - a, z0, z1, SAN)
    h.hop(X0, Y0, cx - a, Y1, z0, z1, SAN)


# ---- nền, bệ nhà, bậc cửa
def nen():
    v = h.v["khung_nhin"]
    d0, d1 = (v[0] + 400) / .8660254, (v[2] - 400) / .8660254   # giới hạn x - y để không ra ngoài khung nhìn
    xa, ya, xb, yb = CX0 - 2600, -4800, CX1 + 1000, CY1 + 1000
    h.dun([(xa, ya), (ya + d1, ya), (xb, xb - d1), (xb, yb), (yb + d0, yb), (xa, xa - d0)], NGOAI - 250, NGOAI, DAT)
    h.hop(MX0, ya, MX1, CY0 - 1800 - 600, NGOAI, NGOAI + 20, LAT)   # sân lát trước sảnh, bằng bề rộng mái sảnh
    h.hop(CX0, CY0, CX1, CY1, NGOAI, 0, NEN)


def bac(xa, xb, sau, huong):
    """Chiếu nghỉ và hai bậc 150x300 bằng mặt ngoài cột; huong: NAM, TAY, DONG."""
    bac_ngang = {"NAM": lambda n0, n1, z: h.hop(xa, CY0 - n1, xb, CY0 - n0, NGOAI, z, SAN),
                 "TAY": lambda n0, n1, z: h.hop(CX0 - n1, xa, CX0 - n0, xb, NGOAI, z, SAN),
                 "DONG": lambda n0, n1, z: h.hop(CX1 + n0, xa, CX1 + n1, xb, NGOAI, z, SAN)}[huong]
    bac_ngang(0, sau, 0)
    bac_ngang(sau, sau + 300, NGOAI * 1 / 3)
    bac_ngang(sau + 300, sau + 600, NGOAI * 2 / 3)


# ---- tường ngoài
def tuong_ngoai(t, w, zt):
    """Một tường ngoài của một tầng: bệ và lanh tô chạy suốt nhịp cột, mảng đặc và kính ở giữa."""
    (ax, ay), (bx, by) = w["tu"], w["den"]
    L = math.hypot(bx - ax, by - ay)
    u, z = ((bx - ax) / L, (by - ay) / L), t["cot_san"]

    def hop(s0, s1, z0, z1, mau, d0=-r, d1=r):
        if s1 - s0 > 1 and z1 - z0 > 1:
            ps = [(ax + u[0] * s - u[1] * d, ay + u[1] * s + u[0] * d) for s in (s0, s1) for d in (d0, d1)]
            h.hop(min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps), z0, z1, mau)

    def lap(c, s, z0, z1):
        """Kính chia ô khoảng 1500 với đố 60; cửa D3 là cánh đặc."""
        dac = c["loai"] == "di" and c["rong"] < 1800
        n = max(c.get("canh", 1), 1) if c["loai"] == "di" else max(1, round(c["rong"] / 1500))
        o = c["rong"] / n
        for i in range(n):
            hop(s + i * o + (30 if i else 0), s + (i + 1) * o - (30 if i < n - 1 else 0), z0, z1, CUA if dac else KINH, -20, 20)
            if i:
                hop(s + i * o - 30, s + i * o + 30, z0, z1, KHUNG, -45, 45)

    cot = sorted({(round((p[0] - ax) * u[0] + (p[1] - ay) * u[1]), n) for n, p in
                  ((n, p.centroid.coords[0]) for n, p in k.cot()) if abs((p[0] - ax) * u[1] - (p[1] - ay) * u[0]) < 1})
    nua = k.d["cot"]["rong"] / 2
    for (sa, _), (sb, _) in zip(cot, cot[1:]):
        sa, sb = sa + nua, sb - nua
        ds = sorted((c for c in t["cua"] if c["tuong"] == w["ma"] and sa - 1 <= c["cach"] < sb), key=lambda c: c["cach"])
        if not ds:
            hop(sa, sb, z, zt, TUONG)
            continue
        d, c1 = z + min(c["be"] for c in ds), z + max(c["be"] + c["cao"] for c in ds)
        hop(sa, sb, z, d, TUONG)
        s = sa
        for c in ds:
            e, m0, m1 = c["cach"] + c["rong"], z + c["be"], z + c["be"] + c["cao"]
            hop(s, c["cach"], d, c1, TUONG)
            hop(c["cach"], e, d, m0, TUONG)
            hop(c["cach"], e, m1, c1, TUONG)
            lap(c, c["cach"], m0, m1)
            s = e
        hop(s, sb, d, c1, TUONG)
        hop(sa, sb, c1, zt, TUONG)


def ngoai(w):
    return any(abs(w["tu"][i] - m) < 1 and abs(w["den"][i] - m) < 1 for i, m in ((0, x0), (0, x1), (1, y0), (1, y1)))


nen()
bac(MX0, MX1, 1800, "NAM")                                  # rộng bằng mái sảnh, khớp MD-NAM
for c in k.cua("T1"):
    if c["loai"] == "di" and c["ma"] != "D1" and abs(c["a"][0] - c["b"][0]) < 1 and c["a"][0] in (x0, x1):
        ys = sorted((c["a"][1], c["b"][1]))
        bac(ys[0] - 300, ys[1] + 300, k.d["chung"]["bac_d3"]["sau_chieu_nghi"], "TAY" if c["a"][0] == x0 else "DONG")

# ---- thân nhà, từ dưới lên
for i, t in enumerate(tangs):
    z = t["cot_san"]
    zt = tangs[i + 1]["cot_san"] - tangs[i + 1]["san_day"] if i + 1 < len(tangs) else ZM - DM
    if i:
        tam_san(z - t["san_day"], z, bool(t.get("trong")))
    for _, p in k.cot():                                    # phần cột nằm trong mặt ngoài tường
        a = p.bounds
        h.hop(max(a[0], X0), max(a[1], Y0), min(a[2], X1), min(a[3], Y1), z, zt, COT)
    for w in sorted((w for w in t["tuong"] if ngoai(w)), key=lambda w: -(w["tu"][0] + w["den"][0] + w["tu"][1] + w["den"][1])):
        tuong_ngoai(t, w, zt)
tam_san(ZM - DM, ZM, True)
for _, p in k.cot():                                        # phần cột nhô ra ngoài tường, chạy suốt chiều cao
    a = p.bounds
    if a[3] > Y1:
        h.hop(a[0], Y1, a[2], a[3], 0, ZM, COT)
    if a[1] < Y0:
        h.hop(a[0], a[1], a[2], Y0, 0, ZM, COT)
    if a[2] > X1:
        h.hop(X1, max(a[1], Y0), a[2], min(a[3], Y1), 0, ZM, COT)
    if a[0] < X0:
        h.hop(a[0], max(a[1], Y0), X0, min(a[3], Y1), 0, ZM, COT)

# ---- mái: tường chắn, gờ và vòm kính
TC, NAP = ZM + k.mai["tuong_chan"], 60
LM = k.d["chung"]["loi_mai"]                                          # cửa nắp lên mái trên thang 1
h.hop(*[LM["tam"][i] - LM["kich"][i] / 2 for i in (0, 1)], *[LM["tam"][i] + LM["kich"][i] / 2 for i in (0, 1)], ZM, ZM + LM["go_cao"], COT)
for za, zb, mau in ((ZM, TC - NAP, TUONG), (TC - NAP, TC, COT)):
    h.hop(X0, y1 - r, X1, Y1, za, zb, mau)
    h.hop(x1 - r, y0 + r, X1, y1 - r, za, zb, mau)
    h.hop(X0, y0 + r, x0 + r, y1 - r, za, zb, mau)
    h.hop(X0, Y0, X1, y0 + r, za, zb, mau)

vom = k.mai["vom"]
rv, cv = vom["r"], vom["cao"]
GO, N = k.d["chung"]["vom"]["go_cao"], 10
ck = cv - GO                                                # phần kính nằm trên gờ
RC = (rv * rv + ck * ck) / (2 * ck)                         # bán kính cầu
h.dun(giac(R_GO), ZM, ZM + GO, TUONG)     # gờ quanh ô trống
for i in range(N):
    za, zb = GO + ck * i / N, GO + ck * (i + 1) / N
    zg = (za + zb) / 2 + RC - cv
    h.dun(giac(math.sqrt(RC * RC - zg * zg)), ZM + za, ZM + zb, KINH)

# ---- lam nhôm đứng 100x200 cách 600, ngoài mặt cột; trừ đoạn sảnh; hở trên cửa phía Đông
LR, LS, LC, Z0 = 100, 200, 600, 300
sanh = (16000, 32000)
d_dong = [(sorted((c["a"][1], c["b"][1])), c["cao"]) for c in k.cua("T1") if c["loai"] == "di" and c["a"][0] == c["b"][0] == x1]
n = int((y1 - y0) // LC)
for i in reversed(range(n)):
    y = y0 + k.d["chung"]["lam"]["tim_dau_cach_truc"] + i * LC
    z0 = next((cao + 150 for (a, e), cao in d_dong if a - LR < y < e + LR), Z0)
    h.hop(CX1, y - LR / 2, CX1 + LS, y + LR / 2, z0, ZM, LAM)
for a, e in ((sanh[1], x1), (x0, sanh[0])):                 # chia đối xứng trong từng đoạn, khớp MD-NAM
    n = int((e - a) // LC) + 1
    for i in reversed(range(n)):
        x = (a + e) / 2 + (i - (n - 1) / 2) * LC
        h.hop(x - LR / 2, CY0 - LS, x + LR / 2, CY0, Z0, ZM, LAM)

# ---- mái che kính sảnh: x 19000..29000, vươn 3000 trước trục A, đáy +3.000
o = (MX1 - MX0) / SO
h.hop(MX0, -VUON, MX1, -VUON + 100, MZ, MZ + MEP, KHUNG)
for i in reversed(range(SO + 1)):                           # dầm công xôn tới mặt tường, kính gác trên dầm
    x = MX0 + i * o - 50 + 50 * ((i == 0) - (i == SO))
    h.hop(x, -VUON + 100, x + 100, Y0, MZ, MZ + MEP, KHUNG)
for i in reversed(range(SO)):
    h.hop(MX0 + i * o, -VUON, MX0 + (i + 1) * o, CY0, MZ + MEP, MZ + MEP + 24, KINH)


# ---- chữ
def chieu(x, y, z=NGOAI):
    return (x - y) * .8660254, (x + y) * .5 + z


h.chu("A-TEXT", chieu(37000, -6600), "MẶT NAM (TRỤC A)", 2.5, goc=30)
h.chu("A-TEXT", chieu(-4600, 12000), "MẶT TÂY (TRỤC 1)", 2.5, goc=-30)
h.ten_hinh((22000, -4500))
