"""Kiểm hình học bo_tri_khac.py. Chạy: python3 kiem_bo_tri_khac.py [--sinh]. --sinh: dò lại đường thoát nạn và ghi vào bo_tri_khac.py.
Hàm kiem() trả về dict số đo (dùng cho bảng tính, kq-khac.json) và danh sách lỗi."""
import heapq, math, re, sys, os, numpy as np
sys.dont_write_bytecode = True
import nen; from ve import DA
HM = DA["hang_muc"]; KE = HM["NK"]["ke"]; CUA = DA["cua"]; G = .25
KT = {k: (HM[k]["dai_x"], HM[k]["dai_y"]) for k in HM}
# ---- vật cản
DAY_CHUYEN = [(x, y, x + 18, y + 2) for x in (20, 42, 64) for y in (8, 14, 29, 40)]; TAP_KET = [(84, 5, 88.5, 20), (84, 28, 88.5, 40)]   # như kt.py hàm kt02
_P = DA["NX_phong"]["khoi_phu"]["phong"]; CUA_PHONG = [14.5, 21, 27.75, 33.25]
_yy = [12] + [v for c in CUA_PHONG for v in (c - .5, c + .5)] + [36]
VACH = [(0, y - .1, 9, y + .1) for y in [12] + [p[4] for p in _P]] + [(8.8, _yy[i], 9, _yy[i + 1]) for i in range(0, len(_yy), 2)]
COT_NX = [(x - .13, y - h / 2, x + .13, y + h / 2) for x, y, h in nen.cot_nx()]; COT_NK = [(x - h / 2, y - .15, x + h / 2, y + .15) for x, y, h in nen.cot_nk()]
_k0 = KE["y_dau"] + 2.7 * 9; KE_O = [(a, KE["y_dau"], b, _k0) for a, b in KE["day_x"]] + [(a, _k0 + 2.7, b, KE["y_cuoi"]) for a, b in KE["day_x"]]
CAN = {"NX": DAY_CHUYEN + TAP_KET + VACH + COT_NX, "NK": KE_O + COT_NK}
def luoi(he, no=.3, bien=.5):
    W, H = KT[he]; f = np.ones((int(W / G) + 1, int(H / G) + 1), bool); X = np.arange(f.shape[0]) * G; Y = np.arange(f.shape[1]) * G
    f[(X < bien) | (X > W - bien), :] = 0; f[:, (Y < bien) | (Y > H - bien)] = 0
    for a, b, c, d in CAN[he]: f[np.ix_((X > a - no + 1e-6) & (X < c + no - 1e-6), (Y > b - no + 1e-6) & (Y < d + no - 1e-6))] = 0
    if he == "NK":       # khe 1,1 m giữa kệ đơn và tường bị cột chiếm: không phải lối đi, trừ đoạn lối ngang
        s = (Y > KE["y_dau"]) & (Y < KE["y_cuoi"]) & ~((Y >= _k0 + .3 - 1e-6) & (Y <= _k0 + 2.4 + 1e-6)); f[np.ix_(X < 1.3, s)] = 0; f[np.ix_(X > 46.7, s)] = 0
    return f
def gan(f, x, y):
    """Ô đi được gần nhất."""
    a = np.argwhere(f); i = np.argmin((a[:, 0] * G - x)**2 + (a[:, 1] * G - y)**2); p = a[i]; return tuple(p), math.hypot(p[0] * G - x, p[1] * G - y)
def dij(f, ng, cheo=False, re_=0.):
    """Khoảng cách đi bộ. ng: [(ô, d0)]. cheo: cho đi chéo (quãng đường đi thật), không thì đi vuông góc. re_: phạt rẽ rất nhỏ để đường ít gấp khúc."""
    nb = [(1, 0, G), (-1, 0, G), (0, 1, G), (0, -1, G)] + ([(s, t, G * 2**.5) for s in (1, -1) for t in (1, -1)] if cheo else [])
    if re_:       # chi phí rất nhỏ cho ô sát vật cản, để đường đi giữa lối
        sat = np.zeros(f.shape); g = f.copy()
        for n in range(5):
            h = g.copy(); h[1:] &= g[:-1]; h[:-1] &= g[1:]; h[:, 1:] &= g[:, :-1]; h[:, :-1] &= g[:, 1:]; g = h; sat += ~g
    D = {}; T = {}; q = []; R = np.full(f.shape, 1e9); S = np.full(f.shape, -1, int); ket = {}
    for i, (o, d0) in enumerate(ng): heapq.heappush(q, (d0, o, -1, i, None))
    while q:
        d, o, h, i, tr = heapq.heappop(q); k = (o, h) if re_ else o
        if k in D: continue
        D[k] = d; T[k] = tr
        if d < R[o]: R[o] = d; S[o] = i; ket[o] = k
        for j, (s, t, w) in enumerate(nb):
            p = (o[0] + s, o[1] + t)
            if 0 <= p[0] < f.shape[0] and 0 <= p[1] < f.shape[1] and f[p]:
                k2 = (p, j) if re_ else p
                if k2 not in D: heapq.heappush(q, (d + w + ((re_ if h >= 0 and h != j else 0) + sat[p] * 2e-4 if re_ else 0), p, j, i, k))
    return R, S, ket, T
def cua_tn(he):
    W, H = KT[he]; o = []
    for m, c, *_ in CUA[he]["TN"]: o.append(({"S": (c, .5), "N": (c, H - .5), "W": (.5, c), "E": (W - .5, c)}[m], {"S": (c, 0), "N": (c, H), "W": (0, c), "E": (W, c)}[m], f"{m}{c:g}"))
    return o
def sinh_thoat_nan():
    o = []
    for he in ("NX", "NK"):
        f = luoi(he); C = cua_tn(he); ng = []
        for p, q, t in C:
            a, e = gan(f, *p); ng.append((a, .5 + e))
        R, S, ket, T = dij(f, ng, re_=.004)
        def duong(oo):
            k = ket[oo]; ds = []
            while k is not None: ds.append((k[0][0] * G, k[0][1] * G)); k = T[k]
            c = C[S[oo]]; ds += [c[1]] if (abs(ds[-1][0] - c[1][0]) < 1e-6 or abs(ds[-1][1] - c[1][1]) < 1e-6) else [(c[1][0], ds[-1][1]) if c[2][0] in "SN" else (ds[-1][0], c[1][1]), c[1]]
            g = [ds[0]]
            for p, q in zip(ds[1:], ds[2:] + [None]):
                if q is None or not ((abs(g[-1][0] - p[0]) < 1e-6 and abs(p[0] - q[0]) < 1e-6) or (abs(g[-1][1] - p[1]) < 1e-6 and abs(p[1] - q[1]) < 1e-6)): g.append(p)
            return [(float(round(x, 3)), float(round(y, 3))) for x, y in g]
        for i, c in enumerate(C):
            m = f & (S == i) & (R < 1e8)
            if he == "NX": m[:int(9 / G) + 1, int(12 / G):int(36 / G) + 1] = 0      # gian chính; các phòng tính riêng ở dưới
            oo = tuple(np.argwhere(m & (R >= R[m].max() - 1e-9))[0]); g = duong(oo); o.append(dict(he=he, cua=c[2], ds=g, dai=dai(g)))
        if he == "NX":
            for ten, x1, y1, x2, y2, h in _P:
                m = np.zeros(f.shape, bool); m[int(.5 / G):int(8.5 / G) + 1, int((y1 + .5) / G):int((y2 - .5) / G) + 1] = 1; m &= f; oo = tuple(np.argwhere(m & (R >= R[m].max() - 1e-9))[0]); g = duong(oo); o.append(dict(he="NX", cua=C[S[oo]][2], ds=g, dai=dai(g), phong=ten))
    return o
def dai(ds): return round(sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(ds, ds[1:])), 2)
def trong(x, y, r, e=0): return r[0] - e < x < r[2] + e and r[1] - e < y < r[3] + e
def cat(p, q, r):
    """Đoạn pq cắt phần trong hình chữ nhật r."""
    t0, t1 = 0., 1.
    for a, d, lo, hi in ((p[0], q[0] - p[0], r[0] + 1e-4, r[2] - 1e-4), (p[1], q[1] - p[1], r[1] + 1e-4, r[3] - 1e-4)):
        if abs(d) < 1e-9:
            if a <= lo or a >= hi: return False
        else:
            u, v = (lo - a) / d, (hi - a) / d; u, v = min(u, v), max(u, v); t0, t1 = max(t0, u), min(t1, v)
            if t0 >= t1: return False
    return True
def kiem(in_=True):
    import bo_tri_khac as b
    loi = []; K = {}
    def L(s): loi.append(s)
    TAT = b.THIET_BI_VONG + b.CHUONG_DEN + b.EXIT + b.HUONG + b.SC + b.TU_QUAT + b.BINH + b.TU_CS
    # 1. thiết bị trong nhà, không nằm trong kệ, dây chuyền, cột, cửa
    for d in TAT:
        W, H = KT[d["he"]]
        if not (0 <= d["x"] <= W and 0 <= d["y"] <= H): L(f"ngoài nhà {d}")
        z = d.get("z", 1.0)
        for r in (CAN[d["he"]] if d["he"] in CAN else []):
            cao = 8.6 if r in KE_O else (1.0 if r in DAY_CHUYEN else (2.0 if r in TAP_KET else (3.6 if r in VACH else 12)))
            if trong(d["x"], d["y"], r) and z < cao: L(f"{d.get('ma', d['kh'])} {d['he']} ({d['x']};{d['y']}) nằm trong vật cản {r}")
        if d["he"] in CUA and d["kh"] not in ("EXIT",) and z < 5.2:
            for l in ("TN", "CC"):
                for m, c, r, h in CUA[d["he"]][l]:
                    t, n = (d["x"], d["y"] if m == "S" else H - d["y"]) if m in "SN" else (d["y"], d["x"] if m == "W" else W - d["x"])
                    if n < .6 and abs(t - c) < r / 2 + .1 and z < h + .1: L(f"{d.get('ma', d['kh'])} {d['he']} ({d['x']};{d['y']}) trong cửa {m}{c}")
    # thiết bị trên tường chồng nhau
    TU = [d for d in b.NUT_AN + b.MO_DUN + b.TU_QUAT + b.BINH + b.TU_CS]
    rg = {"NUT": .12, "TU-QUAT": .8, "BINH-BOT": .5, "BINH-CO2": .5, "BINH-XE": .6, "TU-CS": .5}
    import bo_tri_nuoc as n
    hong = [(h["ht"], h["x"], h["y"]) for h in n.TU]; dung = [(d["ht"], d["a"][0], d["a"][1], min(d["a"][2], d["b"][2]), max(d["a"][2], d["b"][2]), d["DN"] / 1000) for d in n.DOAN if d["a"][:2] == d["b"][:2] and not d["ten"].split("-")[1:2] == ["T"]] + [(v["ht"], v["d"][0], v["d"][1], v["d"][2] - .2, v["d"][2] + .2, .25) for v in n.VAN]
    tu_ong = {(h["ht"], h["x"], h["y"]) for h in n.TU}
    for d in TU:
        for ht, x, y, z1, z2, D in dung:
            if ht == d["he"] and (ht, x, y) not in tu_ong and z1 - .3 < d.get("z", .5) < z2 + .3 and math.hypot(d["x"] - x, d["y"] - y) < (rg.get(d["kh"], .15) + D) / 2: L(f"{d.get('ma', d['kh'])} {ht} ({d['x']};{d['y']}) chạm ống, van tại ({x};{y})")
    DP = [(p["ht"], p["x"], p["y"]) for p in n.DAU if p["he"] in ("NX-MAI", "NK-MAI")]
    for i, d in enumerate(TU):
        for e in TU[i + 1:]:
            if d["he"] == e["he"] and math.hypot(d["x"] - e["x"], d["y"] - e["y"]) < (rg.get(d["kh"], .15) + rg.get(e["kh"], .15)) / 2 - .02: L(f"chồng {d.get('ma', d['kh'])} {e.get('ma', e['kh'])} {d['he']} ({d['x']};{d['y']})")
        for he, x, y in hong:
            if he == d["he"] and math.hypot(d["x"] - x, d["y"] - y) < (rg.get(d["kh"], .15) + .7) / 2 - .02: L(f"chồng tủ họng nước ({x};{y}) với {d.get('ma', d['kh'])} ({d['x']};{d['y']})")
    # 2. phủ đầu báo
    def phu(ds, x0, y0, x1, y1, n=.3):
        X, Y = np.meshgrid(np.arange(x0, x1 + 1e-6, n), np.arange(y0, y1 + 1e-6, n)); return float(np.min([np.hypot(X - d["x"], Y - d["y"]) for d in ds], axis=0).max())
    nx = [d for d in b.DAU_BAO if d["he"] == "NX" and d["z"] > 5]; K["NX_dau_khoi_xa"] = phu(nx, 0, 0, 90, 48)
    for (ten, x1, y1, x2, y2, h) in _P:
        ds = [d for d in b.DAU_BAO if d["he"] == "NX" and d["z"] < 5 and y1 < d["y"] < y2]; r = phu(ds, x1, y1, x2, y2); R = 7.2 if ds[0]["kh"] == "KHOI" else 5.1; K["phong " + ten] = r; r <= R or L(f"{ten}: {r:.2f} > {R}")
    K["NX_dau_khoi_xa"] <= 7.2 or L("đầu khói NX"); ty = sorted({t["y"] for t in b.TIA}); K["tia_buoc"] = max(q - p for p, q in zip(ty, ty[1:])); K["tia_tuong"] = max(ty[0], 72 - ty[-1]); (K["tia_buoc"] <= 14.4 and K["tia_tuong"] <= 7.2) or L("bước tia")
    for he, x0, x1, R in (("TB", 0, 3, 7.2), ("TB", 3, 12, 5.1), ("ND", 0, 5.5, 7.2), ("ND", 5.5, 12, 5.1), ("BV", 0, 6, 7.2)):
        r = phu([d for d in b.DAU_BAO if d["he"] == he and x0 <= d["x"] <= x1], x0, 0, x1, KT[he][1]); r <= R or L(f"{he} đầu báo {r:.2f} > {R}"); K[f"{he}_{x0}"] = r
    # 3. tia không bị kèo, hàng, đầu kệ cắt
    K["tia_cach_keo"] = min(abs(t["y"] - 9 * i) for t in b.TIA for i in range(9)) - .125; K["tia_cach_keo"] > .5 or L("tia gần kèo"); K["tia_cach_quat"] = min(abs(t["y"] - q["y"]) for t in b.TIA for q in b.QUAT if q["he"] == "NK") - b.LO_QUAT / 2
    K["tia_dai"] = max(math.hypot(t["x2"] - t["x1"], t["z2"] - t["z1"]) for t in b.TIA); K["tia_cach_hang"] = min(t["z1"] for t in b.TIA) - KE["cao_xep_hang"]
    for t in b.TIA:
        for o in n.DOAN:
            if o["ht"] == "NK" and max(o["a"][2], o["b"][2]) > 9:
                y1, y2 = sorted((o["a"][1], o["b"][1]))
                if y1 - .1 < t["y"] < y2 + .1 and min(o["a"][0], o["b"][0]) - .1 < max(t["x1"], t["x2"]) and max(o["a"][0], o["b"][0]) + .1 > min(t["x1"], t["x2"]):
                    zt = t["z1"] + (t["z2"] - t["z1"]) * (o["a"][0] - t["x1"]) / (t["x2"] - t["x1"]); min(abs(zt - o["a"][2]), abs(zt - o["b"][2])) < .15 and L(f"tia y={t['y']} gần ống {o['ten']}")
    for g in (1, 6):
        for t in b.TIA: (9 * g < t["y"] < 9 * g + 9) and L(f"tia y={t['y']} trong khoang giằng")
    for q in b.QUAT:
        t = q["x"] if q["he"] == "NX" else q["y"]; c = min(abs(t - 9 * i) for i in range(11)); c > b.LO_QUAT / 2 + .13 or L(f"quạt {q['ma']} trùng kèo")
        K["quat_dau_phun"] = min(K.get("quat_dau_phun", 9), min(math.hypot(q["x"] - x, q["y"] - y) for h, x, y in DP if h == q["he"]))
        for o in n.DOAN:        # ống dưới mái không chạy qua lỗ mở quạt
            if o["ht"] == q["he"] and max(o["a"][2], o["b"][2]) > 9.5 and cat(o["a"][:2], o["b"][:2], (q["x"] - .7, q["y"] - .7, q["x"] + .7, q["y"] + .7)): L(f"ống {o['ten']} dưới lỗ quạt {q['ma']}")
        V = {v["ma"]: v for v in b.VUNG_KHOI}[q["vung"]]; (V["x1"] < q["x"] < V["x2"] and V["y1"] < q["y"] < V["y2"]) or L(f"quạt {q['ma']} ngoài vùng khói")
    # diện tích mỗi quạt (ô gần nhất trong vùng khói)
    for v in b.VUNG_KHOI:
        ds = [q for q in b.QUAT if q["vung"] == v["ma"]]; X, Y = np.meshgrid(np.arange(v["x1"] + .25, v["x2"], .5), np.arange(v["y1"] + .25, v["y2"], .5)); i = np.argmin([np.hypot(X - q["x"], Y - q["y"]) for q in ds], axis=0)
        for j, q in enumerate(ds): s = float((i == j).sum() * .25); K.setdefault("quat_S", {})[q["ma"]] = round(s); s <= 1000 or L(f"{q['ma']} phục vụ {s} m2")
    # 4. quãng đường tới nút ấn, bình; thoát nạn
    for he in ("NX", "NK"):
        f = luoi(he)
        for ten, ds, gh in (("nut", [d for d in b.NUT_AN if d["he"] == he], 30), ("binh", [d for d in b.BINH if d["he"] == he and d["kh"] == "BINH-BOT" and not d["noi"]], 15)):
            f2 = f.copy()
            if he == "NX": f2[:int(9.01 / G) + 1, int(12 / G):int(36 / G) + 1] &= (ten == "nut")
            ng = []
            for d in ds: a, e = gan(f2, d["x"], d["y"]); ng.append((a, e)); e < 1.3 or L(f"{ten} {he} ({d['x']};{d['y']}) khó tới {e:.2f}")
            R, *_ = dij(f2, ng, True); m = f2 & (R < 1e8); K[f"{he}_{ten}_xa"] = float(R[m].max()); p = np.argwhere(m & (R > R[m].max() - 1e-6))[0] * G; K[f"{he}_{ten}_diem"] = tuple(map(float, p)); K[f"{he}_{ten}_xa"] <= gh or L(f"{ten} {he}: {R[m].max():.1f} > {gh} tại {p}"); (f2 & ~m).sum() == 0 or L(f"{he}: vùng không tới được {(f2 & ~m).sum()} ô")
    for d in b.DUONG_THOAT_NAN:
        if d["he"] in CAN:
            for p, q in zip(d["ds"], d["ds"][1:]):
                for r in CAN[d["he"]]: cat(p, q, r) and L(f"đường thoát nạn {d['cua']} cắt {r}")
            abs(dai(d["ds"]) - d["dai"]) < .02 or L("chiều dài thoát nạn")
    for he in ("NX", "NK"): K[he + "_thoat_xa"] = max([d["dai"] for d in b.DUONG_THOAT_NAN if d["he"] == he and "phong" not in d] or [0]); K[he + "_so_duong"] = len([d for d in b.DUONG_THOAT_NAN if d["he"] == he])
    # 5. cáp: nối kín, qua mọi thiết bị
    for ten, V in (("vòng", b.CAP_VONG), ("mạch", b.CAP_TIN_HIEU), ("điện", {k: v["doan"] for k, v in b.CAP_DIEN.items()}), ("quạt", b.CAP_QUAT), ("đèn", b.CAP_DEN)):
        for k, ds in V.items():
            for s, t in zip(ds, ds[1:]): e = math.dist(b.tmb(s["he"], *s["ds"][-1]), b.tmb(t["he"], *t["ds"][0])); e < .65 or L(f"{ten} {k}: hở {e:.2f} m giữa {s['he']} và {t['he']}")
            for s in ds:
                for p, q in zip(s["ds"], s["ds"][1:]): (abs(p[0] - q[0]) < .01 or abs(p[1] - q[1]) < .01) or L(f"{ten} {k} {s['he']}: đoạn xiên {p} {q}")
            if ten == "vòng": math.dist(b.tmb(ds[0]["he"], *ds[0]["ds"][0]), b.tmb(ds[-1]["he"], *ds[-1]["ds"][-1])) < .01 or L(f"vòng {k} không kín")
    def cach(d, doan):
        m = 9e9
        for s in doan:
            if s["he"] != d["he"] and "TMB" not in (s["he"],): continue
            x, y = (d["x"], d["y"]) if s["he"] == d["he"] else b.tmb(d["he"], d["x"], d["y"])
            for p, q in zip(s["ds"], s["ds"][1:]): dx, dy = q[0] - p[0], q[1] - p[1]; l = dx * dx + dy * dy; t = 0 if l == 0 else max(0, min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / l)); m = min(m, math.hypot(p[0] + t * dx - x, p[1] + t * dy - y))
        return m
    for d in b.THIET_BI_VONG: cach(d, b.CAP_VONG[d["vong"]]) < .05 or L(f"{d['ma']} {d['kh']} {d['he']} ({d['x']};{d['y']}) không có cáp vòng")
    for d in b.CHUONG_DEN: cach(d, b.CAP_TIN_HIEU[d["nac"]]) < .3 or L(f"chuông {d['he']} ({d['x']};{d['y']}) mạch {d['nac']} không có cáp: {cach(d, b.CAP_TIN_HIEU[d['nac']]):.2f}")
    for d in b.SC + b.EXIT + b.HUONG:
        if d["he"] in ("NX", "NK"): min(cach(d, v) for v in b.CAP_DEN.values()) < .05 or L(f"đèn {d['kh']} {d['he']} ({d['x']};{d['y']}) không có cáp")
    for q in b.QUAT: cach(q, b.CAP_QUAT[q["ma"]]) < .05 or L(f"quạt {q['ma']} không có cáp")
    for c in b.CUA_CAP_BU: cach(c, b.CAP_QUAT[c["ma"]]) < 3.0 or L(f"cửa {c['ma']} không có cáp")
    # tuyến ngầm không chui dưới nhà khác, bể
    for k, ds in list(b.CAP_VONG.items()) + list(b.CAP_TIN_HIEU.items()) + [(k, v["doan"]) for k, v in b.CAP_DIEN.items()]:
        for s in ds:
            if s["he"] == "TMB":
                for p, q in zip(s["ds"], s["ds"][1:]):
                    for h in HM:
                        e = .7; r = (HM[h]["x"] + e, HM[h]["y"] + e, HM[h]["x"] + HM[h]["dai_x"] - e, HM[h]["y"] + HM[h]["dai_y"] - e)
                        if h not in ("BV", "NS") and cat(p, q, r): L(f"tuyến {k} đi dưới {h}: {p} {q}")
    for k, ds in list(b.CAP_VONG.items()) + list(b.CAP_TIN_HIEU.items()) + [(k, v["doan"]) for k, v in b.CAP_DIEN.items()]:
        for s in ds:
            if s["he"] != "TMB": continue
            for p, q in zip(s["ds"], s["ds"][1:]):
                for o in n.DOAN:
                    if o["ht"] not in ("TMB", "TB") or max(o["a"][2], o["b"][2]) > -.3: continue
                    u, w = n.tmb(o["ht"], o["a"]), n.tmb(o["ht"], o["b"])
                    for i in (0, 1):
                        j = 1 - i
                        if abs(p[i] - q[i]) < .01 and abs(u[i] - w[i]) < .01 and abs(p[i] - u[i]) < .4 and min(max(p[j], q[j]), max(u[j], w[j])) - max(min(p[j], q[j]), min(u[j], w[j])) > .8: L(f"tuyến {k} sát ống {o['ten']}: {p} {q} / {u} {w}")
    # số địa chỉ giữa hai mô đun cách ly
    K["max_giua_CL"] = 0
    for v in b.VONG.values():
        n = 0
        for d in v: n = 0 if d["kh"] == "MD-CL" else n + 1; K["max_giua_CL"] = max(K["max_giua_CL"], n)
    # 6. độ rọi: E = I x h / (h2 + d2)^1,5 x 0,8 (hệ số duy trì); kệ, vách che sáng
    for he in ("NX", "NK"):
        f = luoi(he, no=.0); a = np.argwhere(f) * G; E = np.zeros(len(a)); W, H = KT[he]
        ng = np.array([trong(x, y, (0, 12, 9, 36)) for x, y in a]) if he == "NX" else np.zeros(len(a), bool); ch = [(0, 12, 9, 36)] if he == "NX" else KE_O
        for d in b.SC:
            if d["he"] != he or "phong" in d: continue
            r2 = (a[:, 0] - d["x"])**2 + (a[:, 1] - d["y"])**2; e = d["cd"] * .8 * d["z"] / (d["z"]**2 + r2)**1.5; e[r2 > (d["z"] * math.tan(math.radians(80)))**2] = 0
            for i in np.nonzero(e > .004)[0]:
                if any(cat((d["x"], d["y"]), a[i], r) for r in ch): e[i] = 0
            E += e
        E[ng] = 9; i = int(np.argmin(np.where(ng, 99, E))); K[he + "_E_min"] = float(E[~ng].min()); K[he + "_E_max"] = float(E[~ng].max()); K[he + "_E_diem"] = tuple(map(float, a[i])); K[he + "_E_max_diem"] = tuple(map(float, a[int(np.argmax(np.where(ng, 0, E)))])); K[he + "_E_ty"] = K[he + "_E_max"] / K[he + "_E_min"]
        # dọc tim đường thoát nạn
        m = []
        for d in b.DUONG_THOAT_NAN:
            if d["he"] == he and "phong" not in d:
                for p, q in zip(d["ds"], d["ds"][1:]):
                    for t in np.linspace(0, 1, int(math.dist(p, q) / .5) + 2): x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; (.45 < x < W - .45 and .45 < y < H - .45) and m.append((float(E[np.argmin((a[:, 0] - x)**2 + (a[:, 1] - y)**2)]), round(x, 2), round(y, 2)))
        if m: K[he + "_E_duong_min"], K[he + "_E_duong_max"] = min(m), max(m)
        K[he + "_E_min"] >= .5 or L(f"{he} độ rọi {K[he + '_E_min']:.2f} tại {K[he + '_E_diem']}"); (not m or min(m)[0] >= 1) or L(f"{he} độ rọi trên đường {min(m)}"); K[he + "_E_ty"] <= 40 or L(f"{he} tỷ số {K[he + '_E_ty']:.0f}")
        # 7. nhìn thấy biển chỉ dẫn trong 30 m
        ds = [(d["x"], d["y"]) for d in b.EXIT + b.HUONG if d["he"] == he]; xa = 0; ca = KE_O if he == "NK" else VACH
        for p in a[::3]:
            if he == "NX" and trong(*p, (0, 12, 9, 36)) or he == "NK" and KE["y_dau"] < p[1] < KE["y_cuoi"] and not (1.3 < p[0] < 46.7): continue
            g = min((math.dist(p, q) for q in ds if not any(cat(p, q, r) for r in ca)), default=99); xa = max(xa, g); g <= 30 or L(f"{he} điểm {p} không thấy biển trong 30 m ({g:.1f})")
        K[he + "_bien_xa"] = xa
        # 8. mức âm: cộng năng lượng, không kể phản xạ. NK lấy khoảng cách theo lối đi
        LW = b.MUC_AM_COI; I = np.zeros(f.shape); fd = luoi(he)
        for d in b.CHUONG_DEN:
            if d["he"] != he or d.get("voi", "").startswith(("văn", "thay")): continue
            if he == "NK": o, e = gan(fd, d["x"], d["y"]); R = dij(fd, [(o, max(e, 1))], True)[0]
            else: X, Y = np.meshgrid(np.arange(f.shape[0]) * G, np.arange(f.shape[1]) * G, indexing="ij"); R = np.maximum(np.hypot(X - d["x"], Y - d["y"]), 1)
            I += np.where(R < 1e8, 10**((LW - 20 * np.log10(np.maximum(R, 1))) / 10), 0)
        m = fd & (I > 0)
        if he == "NX": m[:int(9 / G) + 1, int(12 / G):int(36 / G) + 1] = 0
        A = 10 * np.log10(np.where(m, I, 1e30)); o = np.unravel_index(np.argmin(A), A.shape); K[he + "_am_min"] = float(A[o]); K[he + "_am_diem"] = (float(o[0] * G), float(o[1] * G)); K[he + "_am_max"] = float(10 * np.log10(I[m].max()))
    for k in (1, 2, 3, 4): K[f"dia_chi_L{k}"] = len(b.VONG[k])
    if in_:
        for k, v in K.items(): print(f"  {k}: {v}")
        print(len(loi), "lỗi"); [print("  LỖI", l) for l in loi]
    return K, loi
if __name__ == "__main__":
    if "--sinh" in sys.argv:
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bo_tri_khac.py"); s = open(f, encoding="utf-8").read(); o = sinh_thoat_nan()
        s = re.sub(r"#<TN>.*?#</TN>", lambda m: "#<TN>\nDUONG_THOAT_NAN = [\n" + "".join("    " + repr(d) + ",\n" for d in o) + "]\n#</TN>", s, flags=re.S); open(f, "w", encoding="utf-8").write(s); [print(d["he"], d["cua"], d["dai"], d.get("phong", ""), d["ds"]) for d in o]
    sys.exit(1 if kiem()[1] else 0)
