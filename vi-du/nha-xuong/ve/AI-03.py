"""Hai mặt đứng: vách tôn, cửa, mái."""
C = k.d["chung"]
x0, y0, x1, y1 = k.bien()
ze, zn = k.cao_mai(), k.cao_noc()
for ma, huong in (("MD-NAM", "NAM"), ("MD-TAY", "TAY")):
    h = b.hinh(ma)
    truc = k.truc_x if huong == "NAM" else [(t, -y) for t, y in reversed(k.truc_y)]
    u0, u1 = truc[0][1], truc[-1][1]
    from shapely.geometry import Polygon, box
    cua = k.mat_dung(huong)
    o = [box(c["u0"], c["z0"], c["u1"], c["z1"]) for c in cua]
    h.net("A-ELEV", (u0 - 3000, -150), (u1 + 3000, -150))
    if huong == "NAM":
        vach = [(u0 - 350, 0), (u1 + 350, 0), (u1 + 350, ze), (u0 - 350, ze)]
        h.hcn("A-ELEV", u0 - 500, ze, u1 + 500, zn + 60)
        u = u0 - 400
        while u < u1 + 500:
            h.net("A-HATC", (u, ze), (u, zn + 60))
            u += 500
    else:
        vach = [(u0 - 350, 0), (u1 + 350, 0), (u1 + 350, ze), ((u0 + u1) / 2, zn), (u0 - 350, ze)]
        h.net("A-ELEV", (u0 - 500, ze + 60), ((u0 + u1) / 2, zn + 60), (u1 + 500, ze + 60))
    g = Polygon(vach)
    h.da_giac("A-ELEV", g)
    u = u0 - 350 + 500
    while u < u1 + 350:
        from shapely.geometry import LineString
        d = LineString([(u, 1000), (u, zn)]).intersection(g)
        if d.length > 1:
            h.net("A-HATC", list(d.coords), che=o)
        u += 500
    h.net("A-ELEV", (u0 - 350, 1000), (u1 + 350, 1000), che=o)
    for c in cua:
        h.hcn("A-GLAZ", c["u0"], c["z0"], c["u1"], c["z1"])
        if c["ma"] != "D1":
            m = (c["u0"] + c["u1"]) / 2
            h.net("A-GLAZ", (m, c["z0"]), (m, c["z1"]))
        h.chu("A-TEXT", ((c["u0"] + c["u1"]) / 2, c["z0"] + (c["z1"] - c["z0"]) * .3), c["ma"], 2)
    for t, v in truc:
        h.net("A-AXIS", (v, -2600), (v, -150))
        h.tron("A-AXIS", (v, -2600 - h.mm(4)), h.mm(4))
        h.chu("A-AXIS", (v, -2600 - h.mm(4)), t, 3)
    h.kt_ngang([v for _, v in truc], -1900, -400)
    for z in (0, ze, zn):
        h.cao_do((u0 - 2200, z), z, phia=-1)
    h.ten_hinh(((u0 + u1) / 2, -4300))
