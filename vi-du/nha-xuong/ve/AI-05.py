"""3D bóc lớp: nửa sau có tôn mái, vách; nửa trước để lộ khung."""
import math
h = b.hinh("3D-NHA")
C = k.d["chung"]
K, X = C["keo"], C["xa_go"]
x0, y0, x1, y1 = k.bien()
noc, r, ze = k.mai["noc"], K["rong_canh"] / 2, k.cao_mai()
tren = lambda x, y: k.z_mai(x, y) - X["cao"]
boc = k.truc_x[3][1]  # từ trục này về phía lớn: đã lợp mái, dựng vách
h.hop(x0 - 4000, y0 - 4000, x1 + 4000, y1 + 4000, -300, -50, "#7f8c6d")
h.hop(x0 - 300, y0 - 300, x1 + 300, y1 + 300, -50, 0, "#b9c0c7")
for ten, x in k.truc_x:
    for s, g in ((1, y0), (-1, y1)):
        ya, yb = sorted((g - s * 150, g + s * 450))
        h.dun([(x - r, ya), (x + r, ya), (x + r, yb), (x - r, yb)], 0, tren, "#4d5f78")
        moc = [(450, K["cao_dau_cot"]), (K["u_nhip"], K["cao_nhip"]), (noc - y0, K["cao_noc"])]
        for (d0, c0), (d1, c1) in zip(moc, moc[1:]):
            a, c = sorted((g + s * d0, g + s * d1))
            f = lambda X_, Y_, g=g, s=s, d0=d0, d1=d1, c0=c0, c1=c1: tren(X_, Y_) - c0 - (c1 - c0) * (s * (Y_ - g) - d0) / (d1 - d0)
            h.dun([(x - r, a), (x + r, a), (x + r, c), (x - r, c)], f, tren, "#4d5f78")
n = math.ceil((noc - y0 - 600) / X["buoc"])
ds = [y0 + 300 + (noc - y0 - 600) * i / n for i in range(n + 1)]
xs = [x for _, x in k.truc_x]
for y in ds + [y0 + y1 - y for y in ds]:
    for a, c in zip(xs, xs[1:]):
        h.dun([(a, y - 65), (c, y - 65), (c, y + 65), (a, y + 65)], tren, k.z_mai, "#9fb0c2")
ton = lambda x, y: k.z_mai(x, y) + 60
for a, c in zip(xs, xs[1:]):
    if a >= boc:
        for p, q in ((y0 - 400, noc), (noc, y1 + 400)):
            h.dun([(a, p), (c, p), (c, q), (a, q)], k.z_mai, ton, "#3f7fe0")
# vách Nam từ trục bóc lớp: chia theo cửa
mo = sorted((c for c in k.mat_dung("NAM") if c["u0"] >= boc), key=lambda c: c["u0"])
Y = (y0 - 350, y0 - 300)
v = lambda a, c, z0, z1, m="#dfe5ea", d=0: h.hop(a, Y[0] + d, c, Y[1], z0, z1, m)
u = boc
for c in mo:
    v(u, c["u0"], 0, ze - 60)
    if c["z0"] > 0:
        v(c["u0"], c["u1"], 0, c["z0"])
    v(c["u0"], c["u1"], c["z0"], c["z1"], "#5fb7d6" if c["loai"] == "so" else "#8a5a34", 25)
    v(c["u0"], c["u1"], c["z1"], ze - 60)
    u = c["u1"]
v(u, x1 + 300, 0, ze - 60)
h.ten_hinh((3000, -5300))
