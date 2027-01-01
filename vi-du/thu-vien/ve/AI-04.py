# AI-04: sảnh tròn (101) và khu tra cứu (105) tầng 1. Sảnh đối xứng qua trục 4, khu tra cứu đối xứng qua tâm phòng.
import math
h = b.hinh("MB-T1")
F, C = "A-FURN", "A-PLNT"
P = {p["ma"]: p for p in k.phong("T1")}
vom = k.mai["vom"]
cx, cy = vom["tam"]

# ---- vòng ghế quanh cây lớn: bốn băng cong, hở bốn phía Đông, Tây, Nam, Bắc
R0, R1, LOI = 2050, 2650, 1400          # mép trong, mép ngoài băng ghế; bề rộng mỗi lối vào


def goc_dau(r):
    """Nửa góc băng ghế tại bán kính r, để hai đầu băng song song với lối vào."""
    return math.pi / 4 - math.asin(LOI / 2 / r)


def cuc(r, a):                          # a tính từ trục +y của khối
    return (r * math.sin(a), r * math.cos(a) - (R0 + R1) / 2)


def cung(r, n=16):
    g = goc_dau(r)
    return [cuc(r, -g + 2 * g * i / n) for i in range(n + 1)]


chia = [("n", [cuc(R0, t * goc_dau(R0)), cuc(R1, t * goc_dau(R1))], False) for t in (-.5, 0, .5)]
b.tao_khoi("bang-cong", [("n", cung(R0) + cung(R1)[::-1], True), ("n", cung(R1 - 120), False)] + chia)

h.khoi(C, "cay-lon", (cx, cy))
rt = (R0 + R1) / 2
for g in (45, 135, 225, 315):
    a = math.radians(g)
    h.khoi(F, "bang-cong", (cx + rt * math.cos(a), cy + rt * math.sin(a)), g - 90)

# ---- hai quầy thủ thư hai bên cửa chính, mặt quầy quay vào lối vào, thẳng mép vòm kính
y_quay = 4100
for s in (-1, 1):
    h.khoi(F, "quay", (cx + s * (vom["r"] + 350), y_quay), -s * 90)
    for d in (-1, 1):                   # kệ sách trả, sách đặt trước sau lưng thủ thư, thẳng mép cột trục B
        h.khoi(F, "ke-tuong", (cx + s * 7575, y_quay + d * 900), -s * 90)

# ---- hai góc ngồi chờ Đông, Tây, nhìn vào vòng cây
y_cho = 10950
for s in (-1, 1):
    x = cx + s * 6675
    h.khoi(F, "sofa-3", (x, y_cho), -s * 90)
    h.khoi(F, "ban-tra", (x - s * 1125, y_cho), 90)
    for d in (-1, 1):
        h.khoi(F, "sofa-1", (x - s * 1125, y_cho + d * 1400), 0 if d > 0 else 180)
        h.khoi(C, "cay", (x, y_cho + d * 1450))

# ---- khu tra cứu: dãy máy phía sảnh, dãy bàn đọc phía cửa sổ, lối giữa 1800 qua tâm phòng
xa, yn, xb, yb = P["105"]["long"].bounds
xm = (xa + xb) / 2
y_may, y_ban = yn + 2495, yb - 1000 - 975
for s in (-1, 1):
    for d in (1, -1):                   # hai hàng máy đấu lưng
        for i in range(5):
            h.khoi(F, "ban-may", (xm + s * (900 + 600 + 1200 * i), y_may - d * 300), 0 if d > 0 else 180)
    for i in range(2):
        h.khoi(F, "ban-doc-6", (xm + s * (900 + 1200 + 3600 * i), y_ban))
    # kệ tài liệu dựa hai tường ngăn, cây ở mảng tường giữa hai cửa sổ
    for i in range(4):
        h.khoi(F, "ke-tuong", (xm + s * ((xb - xa) / 2 - 185), yn + 1300 + 1800 * i), -s * 90)
    h.khoi(C, "cay", (xm + s * 3900, yb - 400))
