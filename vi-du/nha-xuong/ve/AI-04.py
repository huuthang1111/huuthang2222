"""3D khung thép: cột, kèo, xà gồ, dầm tường, giằng."""
import math
h = b.hinh("3D-KHUNG")
C = k.d["chung"]
K, X = C["keo"], C["xa_go"]
x0, y0, x1, y1 = k.bien()
noc, r, ze = k.mai["noc"], K["rong_canh"] / 2, k.cao_mai()
tren = lambda x, y: k.z_mai(x, y) - X["cao"]
h.hop(x0 - 1500, y0 - 1500, x1 + 1500, y1 + 1500, -300, 0, "#59636e")
for ten, x in k.truc_x:
    for s, g in ((1, y0), (-1, y1)):
        ya, yb = sorted((g - s * 150, g + s * 450))
        h.hop(x - r, ya, x + r, yb, 0, ze - 1000, "#6fb4ff")
        h.dun([(x - r, ya), (x + r, ya), (x + r, yb), (x - r, yb)], ze - 1000, tren, "#6fb4ff")
        # kèo chia hai đoạn: nách đến điểm đổi tiết diện, rồi đến nóc
        moc = [(450, K["cao_dau_cot"]), (K["u_nhip"], K["cao_nhip"]), (noc - y0, K["cao_noc"])]
        for (d0, c0), (d1, c1) in zip(moc, moc[1:]):
            P = [g + s * d0, g + s * d1]
            f = lambda X_, Y_, g=g, s=s, d0=d0, d1=d1, c0=c0, c1=c1: tren(X_, Y_) - c0 - (c1 - c0) * (s * (Y_ - g) - d0) / (d1 - d0)
            a, c = sorted(P)
            h.dun([(x - r, a), (x + r, a), (x + r, c), (x - r, c)], f, tren, "#6fb4ff")
    if ten in ("1", "7"):
        for _, y in k.truc_y[1:-1]:
            h.hop(x - 125, y - 125, x + 125, y + 125, 0, tren(x, y) - 1000, "#8fc4ff")
n = math.ceil((noc - y0 - 600) / X["buoc"])
ds = [y0 + 300 + (noc - y0 - 600) * i / n for i in range(n + 1)]
xs = [x for _, x in k.truc_x]
for y in ds + [y0 + y1 - y for y in ds]:
    w = X["rong"]
    for a, c in zip(xs, xs[1:]):
        h.dun([(a, y - w), (c, y - w), (c, y + w), (a, y + w)], tren, k.z_mai, "#35e0e6")
for z in C["dam_tuong"]["z"]:
    for a, c in zip(xs, xs[1:]):
        h.hop(a + r, y0 - 150, c - r, y0 - 30, z, z + 150, "#5fd7b0")
    for a, c in zip([y for _, y in k.truc_y], [y for _, y in k.truc_y][1:]):
        h.hop(x0 - r - 100, a + 500, x0 - r, c - 500, z, z + 150, "#5fd7b0")
for i in C["giang"]["khoang"]:
    a, c = xs[i - 1] + r + 60, xs[i] - r - 60
    h.thanh((a, y0 + 200, 400), (c, y0 + 200, ze - 1300), 50, 120, "#e07bff")
    buoc = (y1 - y0 - 1400) / 8
    for j in range(8):
        ya, yc = y0 + 700 + j * buoc, y0 + 700 + (j + 1) * buoc
        h.thanh((a, ya, tren(a, ya) - 200), (c, yc, tren(c, yc) - 200), 50, 60, "#e07bff")
h.ten_hinh((3000, -3800))
