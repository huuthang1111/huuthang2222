"""Mặt bằng nền: trục, cột, tường, cửa."""
h = b.hinh("MB")
x0, y0, x1, y1 = k.bien()
R = h.mm(4)
for ten, x in k.truc_x:
    h.net("A-AXIS", (x, y0 - 5000), (x, y1 + 5000))
    for y in (y0 - 5000 - R, y1 + 5000 + R):
        h.tron("A-AXIS", (x, y), R)
        h.chu("A-AXIS", (x, y), ten, 3)
for ten, y in k.truc_y:
    h.net("A-AXIS", (x0 - 5000, y), (x1 + 5000, y))
    for x in (x0 - 5000 - R, x1 + 5000 + R):
        h.tron("A-AXIS", (x, y), R)
        h.chu("A-AXIS", (x, y), ten, 3)
for _, c in k.cot():
    h.to("A-COLS", list(c.exterior.coords)[:-1], "SOLID", "#8fa0b2")
    h.da_giac("A-COLS", c)
h.da_giac("A-WALL", k.tuong_lien("T1"))
for c in k.cua("T1"):
    h.ve_cua(c)
