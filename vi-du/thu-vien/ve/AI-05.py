# AI-05: khu sách mới (103), khu đọc nhóm (104), phòng thảo luận (106) tầng 1
h = b.hinh("MB-T1")
X, Y = dict(k.truc_x), dict(k.truc_y)
P = {p["ma"]: p["long"].bounds for p in k.phong("T1")}
F, C = "A-FURN", "A-PLNT"


def cn(x0, y0, x1, y1):
    return ("n", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], True)


# Kệ đôi 3 khoang, bàn trưng bày sách mới 2700x900, bảng trắng 2400x60 (mặt trước quay -y)
b.tao_khoi("ke-doi-3", [cn(-1350, -300, 1350, 300), ("n", [(-1350, 0), (1350, 0)], False)]
           + [("n", [(x, -300), (x, 300)], False) for x in (-450, 450)])
b.tao_khoi("ban-trung-bay", [cn(-1350, -450, 1350, 450)]
           + [cn(x - 110, y - 150, x + 110, y + 150) for y in (225, -225) for x in range(-1125, 1126, 450)])
b.tao_khoi("bang-trang", [cn(-1200, -30, 1200, 30), ("n", [(-1100, -90), (1100, -90)], False)])

# ---- 103: kệ dựa tường trục C, hai dãy kệ đôi, dãy bàn trưng bày thấp nhìn ra lối trục B
tx, ty = X["6"] - 1250, X["6"] + 1250          # hai đầu dãy, chừa lối dọc giữa 2500
tuong_c, tuong_d = P["103"][3], P["103"][2]    # mặt trong tường trục C và trục 7
for x in (tx - 2700, tx - 900, 44125, 45925):
    h.khoi(F, "ke-tuong", (x, tuong_c - 190))
for y in (Y["C"] - 2600, Y["C"] - 4400):
    h.khoi(F, "ke-doi", (tx - 2700, y))
    h.khoi(F, "ke-doi-3", (ty + 1350, y))
for x in (tx - 4050, tx - 1350, ty + 1350):
    h.khoi(F, "ban-trung-bay", (x, Y["B"] + 1650))

# Góc đọc cạnh cửa sổ trục 7, tâm trùng dãy kệ giữa
yg = Y["C"] - 4400
h.khoi(F, "sofa-3", (tuong_d - 435, yg), -90)
h.khoi(F, "ban-tra", (tuong_d - 1560, yg), 90)
h.khoi(F, "sofa-1", (tuong_d - 1560, yg + 1400), 0)
h.khoi(F, "sofa-1", (tuong_d - 1560, yg - 1400), 180)

# ---- 104: dãy bàn tròn phía trong, dãy bàn dài quay đầu ra vách kính
cot_ban = [X["6"] + d for d in (-5800, -2150, 2150, 5800)]
for x in cot_ban:
    h.khoi(F, "ban-tron-6", (x, 4880))
for x in cot_ban:
    h.khoi(F, "ban-doc-6", (x, 1400), 90)

# ---- 106: bốn cụm 6 chỗ, lối giữa 1500 nối thẳng cửa D5, bảng trắng tường Đông
x0, y0, x1, y1 = P["106"]
xm = (x0 + x1) / 2
for y in (y0 + 1915, y0 + 5065):
    for s in (-1, 1):
        h.khoi(F, "ban-doc-6", (xm + s * 1950, y))
h.khoi(F, "bang-trang", (x1 - 40, y0 + 3490), -90)

# ---- cây
for p in [(47300, tuong_c - 490), (tuong_d - 440, yg + 1500), (tuong_d - 440, yg - 1500),
          (tuong_d - 440, Y["B"] + 700), (tuong_d - 440, Y["B"] - 700), (x0 + 500, y1 - 500), (x1 - 500, y1 - 500)]:
    h.khoi(C, "cay", p)
