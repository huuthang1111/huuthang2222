# Khu đọc tự do phía Tây: bàn đọc sát vách kính Nam, kệ sách và sofa phía Bắc, đối xứng qua trục 2.
# Lối chính Đông-Tây ở giữa và dọc tường khu vệ sinh; lối Bắc-Nam theo trục 2.
h = b.hinh("MB-T1")
x2 = k.truc_x[1][1]
p = next(p for p in k.phong("T1") if p["ma"] == "102")
xt, yn = p["long"].bounds[:2]         # mặt trong tường Tây, Nam
w5 = k.tuong("T1", "W5")
yb = w5["tu"][1] - w5["day"] / 2      # mặt Nam tường khu vệ sinh

LOI = 1200                            # giữa hai dãy
nua = 1200                            # đầu bàn, đầu kệ cách trục 2

# Bàn đọc 6 chỗ: 2 dãy, mỗi dãy 4 bàn, lưng ghế cách vách kính 900
y1 = yn + 900 + 975
hang_ban = [y1, y1 + 1950 + LOI]
cot_ban = [x2 + s * (nua + 1200 + i * 3900) for s, i in ((-1, 1), (-1, 0), (1, 0), (1, 1))]
for y in hang_ban:
    for x in cot_ban:
        h.khoi("A-FURN", "ban-doc-6", (x, y))

# Kệ đôi: 3 hàng phía Tây, hàng trên cùng nối tiếp sang phía Đông
hang_ke = [k.truc_y[1][1] + 1000 + i * (600 + LOI) for i in range(3)]
for y in hang_ke:
    h.khoi("A-FURN", "ke-doi", (x2 - nua - 2700, y))
h.khoi("A-FURN", "ke-doi", (x2 + nua + 2700, hang_ke[2]))

# Hai góc sofa soi gương, lưng quay về kệ, mở ra lối giữa
xg = x2 + nua + 3150
ys = hang_ke[2] - 300 - LOI - 425
for s in (-1, 1):
    x = xg + s * 1450
    h.khoi("A-FURN", "sofa-3", (x, ys))
    h.khoi("A-FURN", "ban-tra", (x, ys - 1125))
    h.khoi("A-FURN", "sofa-1", (x + s * 1425, ys - 1125), goc=-s * 90)

# Tường Bắc: kệ giữa cửa thang và cửa WC, máy tra cứu cạnh cửa WC nữ
cua = sorted((c for c in k.cua("T1") if c["tuong"] == "W5"), key=lambda c: c["a"][0])
h.khoi("A-FURN", "ke-tuong", ((cua[0]["b"][0] + cua[1]["a"][0]) / 2, yb - 175))
h.khoi("A-FURN", "ban-may", (cua[2]["b"][0] + 900, yb - 300))

# Cây: hai bên cột 2-C, chân cột 2-A, giữa hai góc sofa, đầu kệ Đông, cuối lối giữa
for q in [(x2 - 650, yb - 400), (x2 + 650, yb - 400), (x2, yn + 640), (xg, ys),
          (x2 + nua + 5400 + 550, hang_ke[2]), (xt + 410, hang_ban[1] + 975 + 675)]:
    h.khoi("A-PLNT", "cay", q)
