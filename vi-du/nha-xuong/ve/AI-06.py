"""Kích thước, tên phòng, mã cửa, tên hình."""
h = b.hinh("MB")
x0, y0, x1, y1 = k.bien()
xs, ys = [x for _, x in k.truc_x], [y for _, y in k.truc_y]
h.kt_ngang(xs, y0 - 3200, y0 - 1800)
h.kt_ngang([x0, x1], y0 - 4200, y0 - 1800)
h.kt_dung(ys, x0 - 3200, x0 - 2700)
h.kt_dung([y0, y1], x0 - 4200, x0 - 2700)
for p in k.phong("T1"):
    x, y = p["nhan"]
    h.chu("A-TEXT", (x, y + h.mm(2)), p["ten"], 2.5)
    h.chu("A-TEXT", (x, y - h.mm(2)), f"{p['dt']:.1f} m²".replace(".", ","), 2)
for c in k.cua("T1"):
    x, y = (c["a"][0] + c["b"][0]) / 2, (c["a"][1] + c["b"][1]) / 2
    s = -1 if c["phia"] == "trai" else 1  # phía không có cánh mở
    if c["loai"] == "so":
        s = 1
    h.chu("A-TEXT", (x + s * c["n"][0] * 700, y + s * c["n"][1] * 500), c["ma"], 2)
h.cao_do((8500, 17000), 0)
h.ten_hinh(((x0 + x1) / 2, y0 - 7400 + h.mm(3)))
