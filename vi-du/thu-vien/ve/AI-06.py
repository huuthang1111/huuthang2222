# AI-06: ghi chú mặt bằng tầng 1: tên phòng, mã cửa, kích thước, cao độ, vết cắt, hướng Bắc, tên hình
import math
h = b.hinh("MB-T1")
m, T = h.mm, k.tang["T1"]
x0, y0, x1, y1 = k.bien()
cua = k.cua("T1")
day = {w["ma"]: w["day"] / 2 for w in T["tuong"]}
tuong = {w["ma"]: w for w in T["tuong"]}
mep = day["W1"]                                  # tim tường ngoài ra mặt tường
TX, TY = [x for _, x in k.truc_x], [y for _, y in k.truc_y]
phong = {p["ma"]: p for p in k.phong("T1")}


def ma_hai(tuong, i):
    """Hai má của mọi cửa trên một tường, theo x (i=0) hoặc y (i=1)."""
    return sorted(q[i] for c in cua if c["tuong"] == tuong for q in (c["a"], c["b"]))


def tim(ma, i):
    return tuong[ma]["tu"][i]


# ---- tên phòng, diện tích
for p in phong.values():
    x, y = p["nhan"]
    h.chu("A-TEXT", (x, y + m(1.7)), p["ten"], 2.5)
    h.chu("A-TEXT", (x, y - m(2.2)), f"{p['dt']:.1f} m²", 2)

# ---- mã cửa: cửa đi nằm trong hình quạt cánh quét, cửa sổ và vách kính ở ngoài mặt tường
for c in cua:
    (ax, ay), (bx, by), (ux, uy), (nx, ny), r = c["a"], c["b"], c["u"], c["n"], c["day"] / 2
    if c["loai"] == "di":
        d, R = (1 if c["phia"] == "trai" else -1), c["rong"] / c["canh"]
        (ox, oy), s = ((ax, ay), 1) if c["canh"] == 2 or c["ban_le"] == "dau" else ((bx, by), -1)
        g = R * .4
        q = ox + ux * s * g + nx * d * (r + g), oy + uy * s * g + ny * d * (r + g)
    else:
        gx, gy = (ax + bx) / 2, (ay + by) / 2
        t = r + m(2.4)
        if c["loai"] == "trong":                 # ô cửa không cánh: ghi phía sảnh thang máy
            xp, yp = phong["107"]["nhan"]
            t *= 1 if (xp - gx) * nx + (yp - gy) * ny > 0 else -1
        else:
            t *= -1                              # pháp tuyến trái của tường ngoài quay vào nhà
        q = gx + nx * t, gy + ny * t
    h.chu("A-TEXT", q, c["ma"], 1.8)

def kem_truc(ds, truc):
    """Thêm trục vào chuỗi khi còn đủ chỗ ghi số hai bên, để nét trục không cắt qua số."""
    return sorted(set(ds) | {t for t in truc if min(ds) < t < max(ds) and min(abs(t - q) for q in ds) >= m(7)})


# ---- ba chuỗi ngoài: cách mặt tường 10, 18, 26 mm giấy; cạnh Nam lùi thêm ra khỏi cánh cửa D1
L = [mep + m(10 + 8 * i) for i in range(3)]
D = m(3)
nua = k.d["cot"]["rong"] / 2
# Nam: mốc 21500 và 26500 (mảng tường 200) dời vào chuỗi trong nhà
nam = ma_hai("W1", 0)
vk2 = sorted(q for c in cua if c["ma"] == "VK2" for q in (c["a"][0], c["b"][0]))
h.kt_ngang(kem_truc([x0 - nua] + [x for x in nam if x not in vk2[1:3]] + [x1 + nua], TX), y0 - L[0] - D, y0 - mep)
h.kt_ngang(TX, y0 - L[1] - D, y0 - mep)
h.kt_ngang([x0, x1], y0 - L[2] - D, y0 - mep)
# Tây
h.kt_dung(kem_truc([y0] + ma_hai("W4", 1) + [y1], TY), x0 - L[0], x0 - mep)
h.kt_dung(TY, x0 - L[1], x0 - mep)
h.kt_dung([y0, y1], x0 - L[2], x0 - mep)
# Bắc: cửa sổ kèm tim các vách ngăn chạm tường
vach = [tim(w, 0) for w in ("W6", "W7", "W8", "W10", "W11", "W14", "W12")]
h.kt_ngang(kem_truc([x0] + ma_hai("W3", 0) + vach + [x1], TX), y1 + L[0], y1 + mep)
h.kt_ngang(TX, y1 + L[1], y1 + mep)
# Đông
h.kt_dung(kem_truc([y0] + ma_hai("W2", 1) + [y1], TY), x1 + L[0], x1 + mep)
h.kt_dung(TY, x1 + L[1], x1 + mep)

# ---- chuỗi trong
yC = TY[2]
y_tay, y_dong = yC - m(17), yC - m(15)
h.kt_ngang([x0] + ma_hai("W5", 0) + [tim(w, 0) for w in ("W6", "W7", "W8")], y_tay, y_tay + m(4))
# mốc W12 cách má LT 200 nên nằm ở chuỗi Bắc
h.kt_ngang([tim("W10", 0)] + ma_hai("W9", 0) + [tim("W11", 0), x1], y_dong, y_dong + m(4))
y_vk = y0 + mep + m(7)
h.kt_ngang(kem_truc(vk2, TX), y_vk, y0 + mep)
# sảnh thang máy: ô cửa TM-1, W14, má đầu TM-2 (bề rộng như TM-1); cửa D2 và W13
y13, x12 = tim("W13", 1), tim("W12", 0)
h.kt_ngang([tim("W11", 0)] + ma_hai("W13", 0)[:3] + [tim("W14", 0)], y13 - m(9), y13 - day["W13"])
h.kt_dung([yC] + ma_hai("W12", 1) + [y13], x12 - m(3), x12 - day["W12"])

# ---- cao độ
h.cao_do((TX[3] + m(14), y0 + m(35)), T["cot_san"])
h.cao_do((TX[3] + m(14), y0 - L[2] - m(14)), -450)      # ghi_chu: cốt nền ngoài nhà

# ---- vết cắt
for ma, v in k.hinh.items():
    if v["loai"] == "mat-cat" and v["truc"] == "y":
        y, s, so = v["tai"], v.get("nhin", 1), ma.split("-")[1]
        for x, d in ((x0 - L[2] - m(6), -1), (x1 + L[2] + m(6), 1)):
            t = m(.35)
            h.to("A-TEXT", [(x, y - t), (x + d * m(12), y - t), (x + d * m(12), y + t), (x, y + t)], mau="SOLID")
            xm = x + d * m(9)
            h.net("A-TEXT", (xm, y), (xm, y + s * m(5)))
            h.to("A-TEXT", [(xm - m(1.3), y + s * m(4)), (xm + m(1.3), y + s * m(4)), (xm, y + s * m(8))], mau="SOLID")
            h.chu("A-TEXT", (x + d * m(4), y + s * m(4)), so, 3.5)

# ---- hướng Bắc (mặt Nam của khung là cạnh y nhỏ, nên Bắc theo +y)
cx, cy, R = x1 + m(55), y1 + m(50), m(8)
h.tron("A-TEXT", (cx, cy), R)
g = [(cx + R * math.sin(a), cy + R * math.cos(a)) for a in (0, math.radians(150), math.radians(210))]
h.to("A-TEXT", [g[0], g[1], (cx, cy - R * .45)], mau="SOLID")
h.net("A-TEXT", [g[0], g[1], (cx, cy - R * .45), g[2]], kin=True)
h.chu("A-TEXT", (cx, cy + R + m(3.5)), "B", 4)

# ---- tên hình dưới bong bóng trục
h.ten_hinh(((x0 + x1) / 2, y0 - m(85)))
