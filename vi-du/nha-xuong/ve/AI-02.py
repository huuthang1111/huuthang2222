"""Mặt bằng kết cấu mái và mặt cắt khung chính."""
import math
C = k.d["chung"]
x0, y0, x1, y1 = k.bien()
noc, K, X = k.mai["noc"], C["keo"], C["xa_go"]


def cao_keo(y):
    """Bề cao kèo tại y: to ở nách, nhỏ dần rồi to lại ở nóc."""
    d = min(y - y0, y1 - y)
    u, L = K["u_nhip"], noc - y0
    if d <= u:
        return K["cao_dau_cot"] + (K["cao_nhip"] - K["cao_dau_cot"]) * d / u
    return K["cao_nhip"] + (K["cao_noc"] - K["cao_nhip"]) * (d - u) / (L - u)


n = math.ceil((noc - y0 - 600) / X["buoc"])
xa_go = [y0 + 300 + (noc - y0 - 600) * i / n for i in range(n + 1)]
xa_go += [y0 + y1 - y for y in reversed(xa_go)]

h = b.hinh("KC-MAI")
R = h.mm(4)
for ten, x in k.truc_x:
    h.net("A-AXIS", (x, y0 - 5000), (x, y1 + 5000))
    for y in (y0 - 5000 - R, y1 + 5000 + R):
        h.tron("A-AXIS", (x, y), R)
        h.chu("A-AXIS", (x, y), ten, 3)
for ten, y in (k.truc_y[0], k.truc_y[2], k.truc_y[-1]):
    h.net("A-AXIS", (x0 - 5000, y), (x1 + 5000, y))
    for x in (x0 - 5000 - R, x1 + 5000 + R):
        h.tron("A-AXIS", (x, y), R)
        h.chu("A-AXIS", (x, y), ten, 3)
r = K["rong_canh"] / 2
for _, x in k.truc_x:
    h.hcn("S-FRAM", x - r, y0 - 250, x + r, y1 + 250)
    h.net("S-FRAM", (x, y0 - 250), (x, y1 + 250))
for y in xa_go:
    h.net("S-PURL", (x0 - 300, y), (x1 + 300, y))
xs = [x for _, x in k.truc_x]
buoc = (y1 - y0) / 8
for i in C["giang"]["khoang"]:
    a, c = xs[i - 1], xs[i]
    for j in range(8):
        h.net("S-BRAC", (a + r, y0 + j * buoc), (c - r, y0 + (j + 1) * buoc))
        h.net("S-BRAC", (a + r, y0 + (j + 1) * buoc), (c - r, y0 + j * buoc))
h.kt_ngang(xs, y0 - 2500, y0 - 400)
h.kt_ngang([x0, x1], y0 - 3600, y0 - 400)
h.kt_dung([y0, noc, y1], x0 - 2500, x0 - 400)
h.kt_dung([y0, y1], x0 - 3600, x0 - 400)
o = {1: "K1 (khung hồi)", 7: "K1 (khung hồi)"}
for ten, x in k.truc_x:
    h.chu("A-TEXT", (x + 450, y0 + 3400), o.get(int(ten), "K2 (khung giữa)"), 2.5, goc=90)
h.chu("A-TEXT", (x0 + 20000, noc + 380), "NÓC MÁI", 2.5)
h.chu("A-TEXT", ((x0 + x1) / 2, y0 - 7000 + h.mm(8)), f"{len(xa_go)} dãy xà gồ C{X['cao']}, bước không quá {X['buoc']} mm; giằng mái khoang {' và '.join(map(str, C['giang']['khoang']))}", 2.5)
h.ten_hinh(((x0 + x1) / 2, y0 - 7300 + h.mm(3)))

h = b.hinh("MC")
ze = k.cao_mai()
dk = 60 + X["cao"]  # từ mặt dưới tôn xuống mặt trên kèo: xà gồ
tren = lambda y: k.z_mai(0, y) - X["cao"]
# nền
h.net("A-SECT", (y0 - 3000, -150), (y0 - 250, -150), (y0 - 250, 0), (y1 + 250, 0), (y1 + 250, -150), (y1 + 3000, -150))
h.net("A-SECT", (y0 - 250, -200), (y1 + 250, -200))
# cột vát và kèo: nửa trái rồi đối xứng
for s, g in ((1, y0), (-1, y1)):
    P = lambda d, z: (g + s * d, z)
    yy = lambda d: g + s * d
    b0, bt = -150, -150 + K["cao_dau_cot"]
    day_keo = lambda d: tren(yy(d)) - cao_keo(yy(d))
    h.net("S-FRAM", P(b0, 0), P(b0, tren(yy(b0))), P(noc - y0, tren(noc)))
    h.net("S-FRAM", P(b0 + C["cot_chan"]["cao"], 0), P(bt, day_keo(bt)), P(K["u_nhip"], day_keo(K["u_nhip"])), P(noc - y0, tren(noc) - K["cao_noc"]))
    h.net("S-FRAM", P(b0 + 20, 0), P(b0 + 20, tren(yy(b0)) - 20))
    h.net("S-FRAM", P(bt, day_keo(bt)), P(bt, tren(yy(bt))))      # bản mã nách
    h.net("S-FRAM", P(K["u_nhip"], day_keo(K["u_nhip"])), P(K["u_nhip"], tren(yy(K["u_nhip"]))))
    h.hcn("S-FRAM", min(yy(b0 - 60), yy(b0 + 460)), -30, max(yy(b0 - 60), yy(b0 + 460)), 0)
    h.hcn("S-FNDN", min(yy(-900), yy(1000)), -1600, max(yy(-900), yy(1000)), -1200)
    h.hcn("S-FNDN", min(yy(-250), yy(350)), -1200, max(yy(-250), yy(350)), -200)
    for z in C["dam_tuong"]["z"]:
        h.hcn("S-PURL", min(yy(-350), yy(-150)), z, max(yy(-350), yy(-150)), z + 65)
    h.net("A-SECT", P(-350, -100), P(-350, k.z_mai(0, yy(-350)) + 60), P(noc - y0, k.z_mai(0, noc) + 60))
    h.net("A-SECT", P(-350, k.z_mai(0, yy(-350))), P(noc - y0, k.z_mai(0, noc)))
h.net("S-FRAM", (noc, tren(noc)), (noc, tren(noc) - K["cao_noc"]))
for y in xa_go:
    h.hcn("S-PURL", y - X["rong"] / 2, tren(y) + 5, y + X["rong"] / 2, k.z_mai(0, y) - 5)
for ten, y in (k.truc_y[0], k.truc_y[-1]):
    h.net("A-AXIS", (y, -2600), (y, ze + 600))
    h.tron("A-AXIS", (y, -2600 - h.mm(4)), h.mm(4))
    h.chu("A-AXIS", (y, -2600 - h.mm(4)), ten, 3)
h.kt_ngang([y0, noc, y1], -2200, -1700)
h.cao_do((y0 - 2200, 0), 0, phia=-1)
h.cao_do((y0 - 2200, ze), ze, phia=-1)
h.cao_do((noc, k.cao_noc() + 60), k.cao_noc())
h.kt_dung([0, ze], y1 + 2600, y1 + 500)
h.chu("A-TEXT", (noc / 2, k.z_mai(0, noc / 2) + 700), f"i = {k.mai['doc_pt']}%", 2.5)
h.chu("A-TEXT", (noc, 4200), f"Kèo I vát {K['cao_dau_cot']}-{K['cao_nhip']}-{K['cao_noc']}, cánh {K['rong_canh']} (số minh họa)", 2.5)
h.ten_hinh((noc, -4300))
