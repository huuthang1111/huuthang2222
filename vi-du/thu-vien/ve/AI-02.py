import math

h = b.hinh("MB-T1")
T = k.tang["T1"]
CD = {v["ma"]: (min(p[0] for p in v["bien"]), min(p[1] for p in v["bien"]),
                max(p[0] for p in v["bien"]), max(p[1] for p in v["bien"])) for v in T["co_dinh"]}
PHONG = {p["ma"]: p["long"].bounds for p in k.phong("T1")}

# ---- tường, cửa
h.da_giac("A-WALL", k.tuong_lien("T1"))
for c in k.cua("T1"):
    h.ve_cua(c)

# ---- thang bộ hai vế
BAC = 2 * math.ceil(T["cao"] / 165 / 2)     # tổng số bậc, chẵn để hai vế bằng nhau
MAT, VE, RONG = 280, 1500, 3780             # mặt bậc, rộng vế, rộng cả thang
N = BAC // 2                                # số cổ bậc mỗi vế


def thang(bien, dong, len_dong):
    """dong: thang ép về vách Đông của ô; len_dong: vế lên nằm phía Đông."""
    S = "A-STRS"
    x0, y0, x1, y1 = bien
    x0 = x1 - RONG if dong else x0
    x1 = x0 + RONG
    yc = y0 + (N - 1) * MAT                 # mép chiếu nghỉ
    if y1 - yc < VE:
        raise ValueError(f"chiếu nghỉ {y1 - yc} hẹp hơn vế thang {VE}")
    tay, dongve = (x0, x0 + VE), (x1 - VE, x1)
    ve_len, ve_xuong = (dongve, tay) if len_dong else (tay, dongve)
    a, e = ve_len
    # nét cắt: hai đường xiên song song, bậc bị ngắt ở giữa
    doc, day = 700 / VE, 220
    cat = lambda x: y0 + 6.2 * MAT + (x - a) * doc
    for i in range(N):
        y = y0 + i * MAT
        q0, q1 = a + (y - day - (cat(a))) / doc, a + (y - cat(a)) / doc   # đoạn x nằm giữa hai nét cắt
        if q1 <= a or q0 >= e:
            h.net(S, (a, y), (e, y))
        else:
            if q0 > a:
                h.net(S, (a, y), (q0, y))
            if q1 < e:
                h.net(S, (q1, y), (e, y))
    for d in (0, day):
        g = (a + e) / 2
        h.net(S, (a, cat(a) + d), (g - 90, cat(g - 90) + d), (g - 30, cat(g) + d + 130),
              (g + 30, cat(g) + d - 130), (g + 90, cat(g + 90) + d), (e, cat(e) + d))
    for i in reversed(range(N)):
        h.net(S, (ve_xuong[0], y0 + i * MAT), (ve_xuong[1], y0 + i * MAT))
    h.net(S, (tay[1], yc), (dongve[0], yc))
    # tay vịn quanh giếng thang
    for d in (0, 60):
        h.net(S, (tay[1] - d, y0), (tay[1] - d, yc + d), (dongve[0] + d, yc + d), (dongve[0] + d, y0))
    if dong:                                # cạnh Tây hở: thêm lan can
        for d in (0, 60):
            h.net(S, (x0 + d, y0), (x0 + d, y1))
    # hướng lên
    m0, m1, yn = sum(ve_len) / 2, sum(ve_xuong) / 2, (yc + y1) / 2
    h.chu(S, (m0, y0 + MAT / 2), "LÊN", 1.8)
    h.tron(S, (m0, y0 + 1.5 * MAT), 45)
    h.net(S, (m0, y0 + 1.5 * MAT + 45), (m0, yn), (m1, yn), (m1, y0))
    h.net(S, (m1 - 80, y0 + 260), (m1, y0), (m1 + 80, y0 + 260))


# vế xuống đặt cạnh cửa D3 ra ngoài nhà
thang(CD["ST-1"], False, True)
thang(CD["ST-2"], True, False)

# ---- chiếu nghỉ và bậc ngoài cửa D3
B3 = k.d["chung"]["bac_d3"]
for c in k.cua("T1"):
    if c["ma"] == "D3":
        s, (y0, y1) = (1 if c["a"][0] > 0 else -1), sorted((c["a"][1], c["b"][1]))
        x, y0, y1 = c["a"][0] + s * B3["cach_truc"], y0 - B3["ria"], y1 + B3["ria"]
        xs = [x + s * (B3["sau_chieu_nghi"] + B3["rong"] * i) for i in range(B3["so_bac"])]
        h.hcn("A-STRS", min(x, xs[-1]), y0, max(x, xs[-1]), y1)
        for q in xs[:-1]:
            h.net("A-STRS", (q, y0), (q, y1))

# ---- thang máy: cabin, đối trọng, cửa tầng
tm = [c for c in k.cua("T1") if c["ma"] == "TM"]
for ma in ("TM-1", "TM-2"):
    x0, y0, x1, y1 = CD[ma]
    g = (x0 + x1) / 2
    c = next(c for c in tm if abs((c["a"][0] + c["b"][0]) / 2 - g) < 200)
    r = c["rong"] / 2
    h.hcn("A-STRS", g - 850, y0 + 120, g + 850, y0 + 1720)
    h.net("A-STRS", (g - 850, y0 + 120), (g + 850, y0 + 1720))
    h.net("A-STRS", (g - 850, y0 + 1720), (g + 850, y0 + 120))
    h.hcn("A-STRS", g - 550, y0 + 2000, g + 550, y0 + 2200)
    for s in (-1, 1):
        h.hcn("A-STRS", g + s * 610 - 40, y0 + 2060, g + s * 610 + 40, y0 + 2140)
        h.hcn("A-DOOR", min(g, g + s * r), y0 - 60, max(g, g + s * r), y0 - 10)

# ---- vệ sinh
V, DAY, CX = "A-SANR", 30, 600              # vách ngăn dày 30, cửa buồng 600


def buong(goc, u, n, so, rong, sau, xoay_xi, dau=True, cuoi=True):
    """Dãy buồng xí dựa tường: goc trên mặt tường, u dọc dãy, n hướng ra lối đi. dau, cuoi: có vách đầu dãy."""
    P = lambda s, t: (goc[0] + u[0] * s + n[0] * t, goc[1] + u[1] * s + n[1] * t)

    def vach(s0, t0, s1, t1):
        h.net(V, [P(s0, t0), P(s1, t0), P(s1, t1), P(s0, t1)], kin=True)
    for i in range(so + 1):
        if (i > 0 or dau) and (i < so or cuoi):
            vach(i * rong - DAY / 2, 0, i * rong + DAY / 2, sau - DAY)
    for i in range(so):
        s0, m = i * rong, (rong - CX) / 2
        vach(s0, sau - DAY, s0 + m, sau)
        vach(s0 + m + CX, sau - DAY, s0 + rong, sau)
        h.khoi(V, "xi", P(s0 + rong / 2, 350), xoay_xi)
        h.net(V, P(s0 + m, sau), P(s0 + m, sau + CX))
        au, an = (math.degrees(math.atan2(d[1], d[0])) for d in (u, n))
        h.cung(V, P(s0 + m, sau), CX, *((au, an) if (an - au) % 360 < 180 else (an, au)))


def chau(x_tuong, s, ys):
    """Dãy chậu trên mặt đá, s=1: tường ở phía Tây chậu."""
    xa, xb = sorted((x_tuong, x_tuong + s * 550))
    h.hcn(V, xa, ys[0] - 400, xb, ys[-1] + 400)
    for y in ys:
        h.khoi(V, "chau", (x_tuong + s * 250, y), 90 * s)


# WC nam: 4 buồng xí vách Tây, 4 tiểu vách Đông sau tấm chắn, 3 chậu gần cửa
x0, y0, x1, y1 = PHONG["109"]
chau(x0, 1, [y0 + 1400 + 800 * i for i in range(3)])
buong((x0, y1 - 4 * 950), (0, 1), (1, 0), 4, 950, 1300, 90, cuoi=False)
h.hcn(V, x1 - 1190, y1 - 4220, x1, y1 - 4220 + DAY)
for i in range(4):
    y = y1 - 3500 + 800 * i
    h.khoi(V, "tieu", (x1 - 180, y), 270)
    h.hcn(V, x1 - 450, y + 385, x1, y + 415)

# WC nữ: 4 buồng xí vách Bắc, 2 buồng vách Tây, 3 chậu vách Đông
x0, y0, x1, y1 = PHONG["110"]
chau(x1, -1, [y0 + 1400 + 800 * i for i in range(3)])
buong((x0, y1 - 4200), (0, 1), (1, 0), 2, 950, 1300, 90)
buong((x0, y1), (1, 0), (0, -1), 4, (x1 - x0) / 4, 1300, 0, dau=False, cuoi=False)
