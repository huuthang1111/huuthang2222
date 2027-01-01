"""Mặt bằng nền kiến trúc dùng lại cho mọi bộ môn. mo=True: nét xám mờ cho bản vẽ PCCC, KC."""
from ve import DA
HM = DA["hang_muc"]


def _l(mo, lop): return ("NEN-DAM" if lop in ("KT-TUONG", "KT-COT") else "NEN") if mo else lop


def tong_mat_bang(v, mo=False, chu=True):
    K = DA["khu_dat"]; L = lambda a: _l(mo, a); m = (.5, .5, .5) if mo else None
    for x1, y1, x2, y2, t in DA["duong"]: v.to_cn(x1, y1, x2, y2, L("KT-MANH"), (.93, .93, .93))
    v.chu_nhat(0, 0, K["x"], K["y"], "KT-RANH", mau=m)
    for a, b, t in DA["cong"]:
        v.to_cn(a, -.6, b, .6, "KT-MANH", (1, 1, 1)); v.duong([(a, -.8), (a, .8)], L("KT-TUONG")); v.duong([(b, -.8), (b, .8)], L("KT-TUONG"))
    # mép đường: hợp các hình chữ nhật, vẽ phần biên không nằm trong hình khác
    R = [d[:4] for d in DA["duong"]]
    def trong(x, y): return any(a + 1e-6 < x < c - 1e-6 and b + 1e-6 < y < d - 1e-6 for a, b, c, d in R)
    for a, b, c, d in R:
        for (p, q) in (((a, b), (c, b)), ((a, d), (c, d)), ((a, b), (a, d)), ((c, b), (c, d))):
            n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1])) * 2); cu = None
            for i in range(n + 1):
                x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n; xm, ym = p[0] + (q[0] - p[0]) * (i + .5) / n, p[1] + (q[1] - p[1]) * (i + .5) / n
                e = .01; hor = p[1] == q[1]
                ngoai = i < n and not (trong(xm, ym + e) and trong(xm, ym - e) if hor else trong(xm + e, ym) and trong(xm - e, ym))
                if ngoai and cu is None: cu = (x, y)
                if not ngoai and cu is not None: v.duong([cu, (x, y)], L("KT-DUONG")); cu = None
    for k, h in HM.items():
        x, y, X, Y = h["x"], h["y"], h["x"] + h["dai_x"], h["y"] + h["dai_y"]
        v.chu_nhat(x, y, X, Y, L("KT-TUONG"), kieu="KHUAT" if k in ("BN", "NS") else "", net=.6 if k in ("NX", "NK") else .4)


def _tuong(v, L, W, H, cua, day=.2):
    """Tường bao nhà chữ nhật W x H (gốc 0,0), chừa lỗ cửa; trả về nothing."""
    mat = {"S": [], "N": [], "W": [], "E": []}
    for loai in ("TN", "CC"):
        for m, c, r, *_ in cua[loai]: mat[m].append((c - r / 2, c + r / 2, loai))
    for m, ds in mat.items():
        D = W if m in "SN" else H; p = 0
        for a, b, _ in sorted(ds) + [(D, D, "")]:
            if a > p:
                if m == "S": r = (p, 0, a, day)
                elif m == "N": r = (p, H - day, a, H)
                elif m == "W": r = (0, p, day, a)
                else: r = (W - day, p, W, a)
                v.chu_nhat(*r, L("KT-TUONG"), net=.25); v.to_cn(*r, L("KT-TUONG"), (.8, .8, .8) if L("KT-TUONG") != "KT-TUONG" else (.55, .55, .55))
            p = b
        for a, b, loai in ds:
            if loai == "TN":   # hai cánh mở ra ngoài
                r = (b - a) / 2
                if m == "S": v.cung(a, 0, r, 270, 360, L("KT-CUA")); v.cung(b, 0, r, 180, 270, L("KT-CUA")); v.duong([(a, 0), (a, -r)], L("KT-CUA")); v.duong([(b, 0), (b, -r)], L("KT-CUA"))
                if m == "N": v.cung(a, H, r, 0, 90, L("KT-CUA")); v.cung(b, H, r, 90, 180, L("KT-CUA")); v.duong([(a, H), (a, H + r)], L("KT-CUA")); v.duong([(b, H), (b, H + r)], L("KT-CUA"))
                if m == "W": v.cung(0, a, r, 90, 180, L("KT-CUA")); v.cung(0, b, r, 180, 270, L("KT-CUA")); v.duong([(0, a), (-r, a)], L("KT-CUA")); v.duong([(0, b), (-r, b)], L("KT-CUA"))
                if m == "E": v.cung(W, a, r, 0, 90, L("KT-CUA")); v.cung(W, b, r, 270, 360, L("KT-CUA")); v.duong([(W, a), (W + r, a)], L("KT-CUA")); v.duong([(W, b), (W + r, b)], L("KT-CUA"))
            else:
                q = {"S": [(a, .1), (b, .1)], "N": [(a, H - .1), (b, H - .1)], "W": [(.1, a), (.1, b)], "E": [(W - .1, a), (W - .1, b)]}[m]
                v.duong(q, L("KT-CUA"), kieu="KHUAT", net=.35)


NX_X = [9 * i for i in range(11)]; NX_Y = [0, 24, 48]
NK_X = [0, 24, 48]; NK_Y = [9 * i for i in range(9)]


def luoi(v, xs, ys, tx, ty, d=5.5, kt=True):
    """Lưới trục, tên trục, kích thước."""
    X, Y = xs[-1], ys[-1]
    for x, t in zip(xs, tx): v.duong([(x, -d), (x, Y + 1.5)], "KT-TRUC"); v.truc(t, x, -d - 4 * v.ts / v.k)
    for y, t in zip(ys, ty): v.duong([(-d, y), (X + 1.5, y)], "KT-TRUC"); v.truc(t, -d - 4 * v.ts / v.k, y)
    if kt:
        u = v.ts / v.k
        v.ktn(xs, -d + 9.5 * u, -1); v.ktn([xs[0], xs[-1]], -d + 4.5 * u, -1); v.ktd(ys, -d + 9.5 * u, -1); v.ktd([ys[0], ys[-1]], -d + 4.5 * u, -1)


def _cot(v, L, x, y, doc_x, b=.25, h=.6):
    """Cột thép chữ I, chiều cao tiết diện theo x nếu doc_x."""
    a, c = (h / 2, b / 2) if doc_x else (b / 2, h / 2); t = .03
    if doc_x: pt = [(x - a, y - c, x - a + t, y + c), (x + a - t, y - c, x + a, y + c), (x - a + t, y - t / 2, x + a - t, y + t / 2)]
    else: pt = [(x - a, y - c, x + a, y - c + t), (x - a, y + c - t, x + a, y + c), (x - t / 2, y - c + t, x + t / 2, y + c - t)]
    for p in pt: v.to_cn(*p, L("KT-COT"), (.45, .45, .45) if L("KT-COT") != "KT-COT" else (0, 0, 0))


def cot_nx():
    """Tâm cột nhà xưởng: (x, y, h theo phương nhịp)."""
    return [(min(max(x, .15), 89.85), {0: .55, 24: 24, 48: 47.45}[y], .4 if y == 24 else .7) for x in NX_X for y in NX_Y]


def cot_nk():
    return [({0: .6, 24: 24, 48: 47.4}[x], min(max(y, .15), 71.85), .5 if x == 24 else .8) for y in NK_Y for x in NK_X]


def nx(v, mo=False, truc=True, phong=True, chu=True, kt=True):
    """Mặt bằng nhà xưởng, gốc trục 1-A."""
    L = lambda a: _l(mo, a)
    if truc: luoi(v, NX_X, NX_Y, [str(i + 1) for i in range(11)], "ABC", kt=kt)
    _tuong(v, L, 90, 48, DA["cua"]["NX"])
    for x, y, h in cot_nx(): _cot(v, L, x, y, False, h=h)
    if phong:
        m = (.8, .8, .8) if mo else (.55, .55, .55); T = .2
        P = DA["NX_phong"]["khoi_phu"]; ps = P["phong"]; ys = [ps[0][2]] + [p[4] for p in ps]
        cua = {0: (7.2, None), 1: None, 2: None, 3: None}
        for y in ys: v.to_cn(.2, y - T / 2, 9, y + T / 2, L("KT-TUONG"), m); v.chu_nhat(.2, y - T / 2, 9, y + T / 2, L("KT-NET"), net=.18)
        # tường đông khối phụ, cửa đi 0,9 m mở vào xưởng theo chiều thoát
        cs = [14.5, 21, 27.75, 33.25]; p = ys[0]
        for c in cs + [None]:
            e = c - .5 if c else ys[-1]; v.to_cn(9 - T, p, 9, e, L("KT-TUONG"), m); v.chu_nhat(9 - T, p, 9, e, L("KT-NET"), net=.18)
            if c: v.duong([(9, c - .5), (10, c - .5)], L("KT-CUA")); v.cung(9, c - .5, 1, 0, 90, L("KT-CUA")); p = c + .5
        if chu:
            for n, x1, y1, x2, y2, hg in ps: v.chu((x1 + x2) / 2, (y1 + y2) / 2 + .3, n + (f"\n(hạng {hg})" if hg else ""), 1.8, "giua", "NEN-CHU" if mo else "KH-CHU", w=36)


def nk(v, mo=False, truc=True, ke=True, kt=True):
    """Mặt bằng nhà kho, gốc trục A-1."""
    L = lambda a: _l(mo, a)
    if truc: luoi(v, NK_X, NK_Y, "ABC", [str(i + 1) for i in range(9)], kt=kt)
    _tuong(v, L, 48, 72, DA["cua"]["NK"])
    for x, y, h in cot_nk(): _cot(v, L, x, y, True, h=h)
    if ke: ke_hang(v, mo)


def ke_hang(v, mo=False):
    K = HM["NK"]["ke"]; L = "NEN" if mo else "KT-KE"; y0, n, b = K["y_dau"], K["so_khoang"], K["buoc_khoang"]
    for a, c in K["day_x"]:
        doi = c - a > 2; don = [(a, c)] if not doi else [(a, a + 1.1), (c - 1.1, c)]
        for p, q in don:
            v.chu_nhat(p, y0, q, y0 + n * b, L)
            for i in range(1, n): v.duong([(p, y0 + i * b), (q, y0 + i * b)], L, net=.13)
            for i in range(n):
                if i + 1 == K["khoang_lam_loi_di_ngang"]: continue
                if not mo:
                    for j in (0, 1): yy = y0 + i * b + .12 + j * 1.25; v.chu_nhat(p + .05, yy, q - .05, yy + 1.2, L, net=.1)
        i = K["khoang_lam_loi_di_ngang"] - 1; v.to_cn(a, y0 + i * b + .05, c, y0 + (i + 1) * b - .05, L, (.88, .96, .88)); 
    return


def mai_y(hm, d):
    """Cao độ mái tại khoảng cách d (m) từ trục biên theo phương nhịp 48 m."""
    h = HM[hm]; return h["H_ranh_thu"] + h["doc_mai"] * min(d, 48 - d)
