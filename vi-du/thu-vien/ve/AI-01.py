# AI-01: trục và cột mặt bằng tầng 1
h = b.hinh("MB-T1")
x0, y0, x1, y1 = k.bien()
R = h.mm(4)            # bong bóng đường kính 8 mm giấy
VUOT = h.mm(54)        # đầu nét trục, ngoài chuỗi kích thước xa nhất (4500 ngoài mặt tường)


def bong(p, ten):
    h.tron("A-AXIS", p, R)
    h.chu("A-AXIS", p, ten, cao=3.5)


# trục đứng từ trái sang phải, rồi trục ngang từ dưới lên
for ten, x in k.truc_x:
    h.net("A-AXIS", (x, y0 - VUOT), (x, y1 + VUOT))
    bong((x, y0 - VUOT - R), ten)
    bong((x, y1 + VUOT + R), ten)
for ten, y in k.truc_y:
    h.net("A-AXIS", (x0 - VUOT, y), (x1 + VUOT, y))
    bong((x0 - VUOT - R, y), ten)
    bong((x1 + VUOT + R, y), ten)

# cột: tô nhạt trước, nét bao đè lên
for ten, p in k.cot():
    h.to("A-COLS", list(p.exterior.coords)[:-1], mau="SOLID", rgb="#b8bec6")
    h.da_giac("A-COLS", p)
