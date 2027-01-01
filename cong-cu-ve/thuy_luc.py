"""Lõi tính thuỷ lực hệ nước. Hình học đọc từ bo_tri_nuoc.py.
1) cay(): phương pháp truy ngược từ đầu phun bất lợi về bơm, cân bằng tại nút bằng đặc tính nhánh (TCVN 7336:2021 Phụ lục B), tổn thất dọc đường Hazen - Williams.
2) mang_kin(): lời giải độc lập, giải đồng thời toàn mạng (gradient toàn cục), dùng để đối chiếu và giải mạng vòng.
Đơn vị: l/s, MPa, m."""
import math
from collections import defaultdict
import numpy as np
import bo_tri_nuoc as B
C = 120; G = .00981
D_TRONG = {25: 27.3, 32: 36.0, 40: 41.9, 50: 53.1, 65: 68.9, 80: 81.7, 100: 106.3, 125: 131.7, 150: 159.3, 200: 207.3, 250: 260.4, 300: 311.1}
# chiều dài tương đương (m), C = 120: cút 90, tê rẽ, van chặn, van một chiều
LTD = {25: (.6, 1.5, 0, 1.5), 32: (.9, 1.8, 0, 2.1), 40: (1.2, 2.4, 0, 2.7), 50: (1.5, 3.0, .3, 3.4), 65: (1.8, 3.7, .3, 4.3), 80: (2.1, 4.6, .3, 4.9), 100: (3.0, 6.1, .6, 6.7), 125: (3.7, 7.6, .6, 8.2), 150: (4.3, 9.1, .9, 9.8), 200: (5.5, 10.7, 1.2, 13.7), 250: (6.7, 15.2, 1.5, 16.8), 300: (8.2, 18.3, 1.8, 19.8)}
PK = ("cut", "te", "chan", "mc"); EPS = {100: 3.02e-3, 150: 8.68e-4}   # van báo động: h = EPS.Q2 (m; l/s)
KRO = 5.0                                               # hệ số cục bộ rọ hút có van một chiều
def j_hw(q, DN): return 6.05e4 * (q * 60) ** 1.85 / (C ** 1.85 * D_TRONG[DN] ** 4.87)      # MPa/m
def v_(q, DN): return 4 * q / 1000 / (math.pi * (D_TRONG[DN] / 1000) ** 2)
def huong(a, b): L = math.dist(a, b); return tuple((q - p) / L for p, q in zip(a, b))
def _pk_van(c):
    r = dict(cut=0, te=0, chan=0, mc=0, bd=0, ro=0)
    for v in c["van"]:
        if v["loai"] in ("chan", "ngam", "buom"): r["chan"] += 1
        elif v["loai"] == "mot_chieu": r["mc"] += 1
        elif v["loai"] == "bao_dong": r["bd"] += 1
        elif v["loai"] == "ro_hut": r["ro"] += 1
    return r
def _khop(bac, h0, h1):
    return None if sum(a * b for a, b in zip(h0, h1)) > .95 else "cut" if bac == 2 else "te"

class Dong:   # một dòng của bảng thuỷ lực: bắt đầu tại nút, kết thúc tại nút phía bơm
    pass
def cay(goc, phun, dong, P0, cat=()):
    """goc: nút gốc (phía bơm). phun: {nút: (mã, K, z đầu phun)}. P0: {mã: áp yêu cầu tại đầu phun, MPa}. Trả về (khối chính, danh sách khối). cat: nút trên ống góp, nơi khối của từng hệ được chốt."""
    canh, _ = B.mang(dong); ke = defaultdict(list)
    for c in canh:
        if c.get("bom"): continue
        ke[c["u"]].append((c["v"], c)); ke[c["v"]].append((c["u"], c))
    cha = {goc: None}; tt = [goc]
    for n in tt:
        for m, c in ke[n]:
            if cha[n] and m == cha[n][0]: continue
            if m in cha: raise ValueError(f"mạng còn vòng tại {m} {c['ten']}")
            cha[m] = (n, c); tt.append(m)
    con = defaultdict(list); co = set()
    for p in phun:
        if p not in cha: raise ValueError(f"đầu phun {phun[p]} không nối")
        n = p
        while n != goc and n not in co: co.add(n); con[cha[n][0]].append(n); n = cha[n][0]
    khoi, nho = [], {}
    def lap(n):
        """Trả về khối bắt đầu từ đầu phun xa nhất, kết thúc tại nút n (chưa tính đoạn từ n lên)."""
        if n in phun and not con[n]: return dict(dong=[], dau=n, ket=n)
        ds = [(len(_dem(m)), lap_doan(n, m)) for m in con[n]]
        return ds
    def _dem(n):
        r = [n] if n in phun else []
        for m in con[n]: r += _dem(m)
        return r
    # duyệt: mỗi nút trả về (chuỗi dòng đang dở)
    def xu(n):
        """chuỗi = list mục: ("phun", nút) hoặc ("doan", cạnh tổng hợp) hoặc ("nhap", khối con)"""
        ds = []; gop_ = False
        for m in con[n]:
            s = xu(m); c = cha[m][1]; pk = _pk_van(c)
            if cha[n]:
                t = _khop(len(ke[n]), huong(cha[n][0], n), huong(n, m))
                if t: pk[t] += 1
            if s and s[-1][0] == "doan" and s[-1][1]["DN"] == c["DN"]:
                e = s[-1][1]; e["L"] += c["L"]; e["den"] = n
                for k in pk: e["pk"][k] += pk[k]
                e["ten"].append(c["ten"])
            else: s.append(("doan", dict(tu=m, den=n, DN=c["DN"], L=c["L"], pk=pk, ten=[c["ten"]])))
            s_ong_gop = c["he"].endswith("CUM") or c["he"] in ("CAP", "TB-A"); ds.append(s if n not in cat or s_ong_gop else [("nhap", ghi(s, n))]); gop_ |= s_ong_gop
        if n in cat and len(ds) > 1: ds.sort(key=lambda s: s[0][0] == "nhap" and len(s) == 1); r = ds[0] + [x for s in ds[1:] for x in s]; return r
        if not ds: return [("phun", n)]
        if len(ds) > 1:
            ds.sort(key=lambda s: -_ap(s)); r = ds[0]
            for s in ds[1:]: r.append(("nhap", ghi(s, n)))
        else: r = ds[0]
        if n in phun: r.append(("phun", n))
        return r
    def _ap(s): return tinh(s, P0, phun)["P"]
    def ky(s):
        r = []
        for k, e in s:
            if s[0][0] == "nhap": return ("ong gop", id(s))
            if k == "phun": z0 = s[0][1][2]; r.append((round(e[2] - z0, 3), phun[e][1], round(phun[e][2] - z0, 3), P0[phun[e][0]]))
            elif k == "doan": r.append((e["DN"], round(e["L"], 2), tuple(e["pk"].values()), round(e["tu"][2] - e["den"][2], 3)))
            else: r.append(("kh", e["so"]))
        return tuple(r) + (s[0][1][2],)
    def ghi(s, n):
        k = ky(s)
        if k in nho: nho[k]["lap"].append((s[0][1], n)); return nho[k]
        b = dict(so=len(khoi) + 1, chuoi=s, ket=n, lap=[(s[0][1], n)]); b.update(tinh(s, P0, phun)); nho[k] = b; khoi.append(b); return b
    s = xu(goc); b = ghi(s, goc); return b, khoi
def tinh(s, P0, phun):
    """Tính một chuỗi, trả về P, Q tại nút cuối, zb (cao độ trung bình đầu phun theo lưu lượng) và các dòng."""
    P = Q = zb = None; ds = []; d = None
    for k, e in s:
        if k == "phun":
            ma, K, zd = phun[e]
            if P is None: P = P0[ma] - G * (e[2] - zd); Q = 0.; zb = 0.; d = dict(nut=e, P=P, he_so=1., vao=[], phun=[])
            elif d is None or d.get("xong"): d = dict(nut=e, P=P, he_so=1., vao=[], phun=[])
            q = 10 * K * math.sqrt(P + G * (e[2] - zd)); zb = (zb * Q + zd * q) / (Q + q); Q += q; d["phun"].append((ma, K, zd, q)); d["Q"] = Q
        elif k == "nhap":
            if P is None: nut = e["ket"]; P, Q, zb = e["P"], e["Q"], e["zb"]; d = dict(nut=nut, P=P, he_so=1., vao=[[e, Q]], phun=[], Q=Q); continue
            if d is None or d.get("xong"): d = dict(nut=nut, P=P, he_so=1., vao=[], phun=[], Pc=P, Qc=Q, zc=zb)
            z = nut[2]; Pm = max(P, e["P"]); f = lambda Pi, zi: math.sqrt((Pm - G * (zi - z)) / (Pi - G * (zi - z))); h = f(P, zb); qb = e["Q"] * f(e["P"], e["zb"])
            for a in d["vao"]: a[1] *= h
            zb = (zb * Q * h + e["zb"] * qb) / (Q * h + qb); Q = Q * h + qb; P = Pm; d["P"] = P; d["he_so"] *= h; d["vao"].append([e, qb]); d["Q"] = Q
        else:
            if d is None or d.get("xong"): d = dict(nut=e["tu"], P=P, he_so=1., vao=[], phun=[])
            pk = e["pk"]; L = LTD[e["DN"]]; Lt = pk["cut"] * L[0] + pk["te"] * L[1] + pk["chan"] * L[2] + pk["mc"] * L[3]
            j = j_hw(Q, e["DN"]); dm = j * (e["L"] + Lt); db = pk["bd"] * EPS.get(e["DN"], 0) * Q * Q * G + pk["ro"] * KRO * v_(Q, e["DN"]) ** 2 / 19.62 * G; dz = G * (e["tu"][2] - e["den"][2])
            d.update(xong=True, Q=Q, doan=e, v=v_(Q, e["DN"]), j=j, Lt=Lt, dm=dm, db=db, dz=dz, P2=P + dm + db + dz, zb=zb); P = d["P2"]; nut = e["den"]; ds.append(d)
    if d is not None and not d.get("xong"): ds.append(d)
    return dict(P=P, Q=Q, zb=zb, ds=ds)

def mang_kin(dong, phun, ap, rut=None, canh_loc=None, lap=3):
    """Giải đồng thời. phun {nút: (mã, K, z)}; ap {nút: áp cố định MPa}; rut {nút: l/s lấy ra}. Trả về P tại nút, q từng cạnh, q đầu phun."""
    canh, _ = B.mang(dong); rut = rut or {}; canh = [dict(c) for c in canh if not c.get("bom") and (canh_loc is None or canh_loc(c))]
    ke = defaultdict(list)
    for i, c in enumerate(canh): ke[c["u"]].append(i); ke[c["v"]].append(i)
    tt = list(ap); th = set(ap)                                     # phần liên thông với nút áp cố định
    for n in tt:
        for i in ke[n]:
            for m in (canh[i]["u"], canh[i]["v"]):
                if m not in th: th.add(m); tt.append(m)
    canh = [c for c in canh if c["u"] in th]; bac = defaultdict(int)
    for c in canh: bac[c["u"]] += 1; bac[c["v"]] += 1
    giu = set(phun) | set(ap) | set(rut)                             # bỏ nhánh cụt không có nước chảy, vẫn nhớ bậc nút để tính phụ kiện
    while True:
        dg = defaultdict(int)
        for c in canh: dg[c["u"]] += 1; dg[c["v"]] += 1
        c2 = [c for c in canh if not any(dg[x] == 1 and x not in giu for x in (c["u"], c["v"]))]
        if len(c2) == len(canh): break
        canh = c2
    con = {x for c in canh for x in (c["u"], c["v"])}; tt = [n for n in tt if n in con]; th = set(tt); N = {n: i for i, n in enumerate([n for n in tt if n not in ap])}; ke = defaultdict(list)
    for i, c in enumerate(canh): ke[c["u"]].append(i); ke[c["v"]].append(i)
    ph = [p for p in phun if p in th]; m, k = len(canh), len(ph); q = np.full(m, 1.); qe = np.full(k, 1.); H = np.zeros(len(N)); hz = lambda n: ap[n] / G + n[2]
    Lt = np.zeros(m); pkv = [_pk_van(c) for c in canh]; d = np.array([D_TRONG[c["DN"]] for c in canh]); L0 = np.array([c["L"] for c in canh])
    hso = 6.05e4 * 60 ** 1.85 / C ** 1.85 / d ** 4.87 / G; eb = np.array([p["bd"] * EPS.get(c["DN"], 0) for p, c in zip(pkv, canh)]) + np.array([p["ro"] for p in pkv]) * KRO * (4 / math.pi / 1000 / (d / 1000) ** 2) ** 2 / 19.62
    Ke = np.array([phun[p][1] for p in ph]); ze = np.array([phun[p][2] for p in ph]); re_ = 1 / (100 * Ke ** 2 * G)
    iu = np.array([N.get(c["u"], -1) for c in canh]); iv = np.array([N.get(c["v"], -1) for c in canh]); hu = np.array([hz(c["u"]) if c["u"] in ap else 0 for c in canh]); hv = np.array([hz(c["v"]) if c["v"] in ap else 0 for c in canh]); ie = np.array([N[p] for p in ph], int)
    b = np.zeros(len(N)); 
    for n, x in rut.items(): b[N[n]] = x
    for vong in range(lap):
        for it in range(200):
            aq = np.maximum(np.abs(q), 1e-4); r = hso * (L0 + Lt); g = 1.85 * r * aq ** .85 + 2 * eb * aq + 1e-7; h = (r * aq ** .85 + eb * aq) * q
            ae = np.maximum(np.abs(qe), 1e-4); ge = 2 * re_ * ae; he = re_ * ae * qe
            w = 1 / g; we = 1 / ge; f = q - w * h; fe = qe - we * he + we * (-ze)        # q = f + w (Hu - Hv); qe = fe' + we (Hn - ze)
            rs = -b.copy(); ro, cl, dt = [], [], []
            mu, mv = iu >= 0, iv >= 0
            ro += list(iu[mu]); cl += list(iu[mu]); dt += list(w[mu]); ro += list(iv[mv]); cl += list(iv[mv]); dt += list(w[mv]); mm = mu & mv; ro += list(iu[mm]) + list(iv[mm]); cl += list(iv[mm]) + list(iu[mm]); dt += list(-w[mm]) * 2
            if k: ro += list(ie); cl += list(ie); dt += list(we)
            A = np.zeros((len(N), len(N))); np.add.at(A, (np.array(ro, int), np.array(cl, int)), np.array(dt))
            np.add.at(rs, iu[mu], (-f + w * hv)[mu]); np.add.at(rs, iv[mv], (f + w * hu)[mv])
            if k: np.add.at(rs, ie, -fe)
            H = np.linalg.solve(A, rs); Hu = np.where(mu, H[iu], hu); Hv = np.where(mv, H[iv], hv); q2 = f + w * (Hu - Hv); qe2 = fe + we * H[ie] if k else qe
            e = max(np.abs(q2 - q).max(), np.abs(qe2 - qe).max() if k else 0); q = .5 * (q + q2) if it < 8 else q2; qe = .5 * (qe + qe2) if it < 8 else qe2
            if e < 1e-7: break
        else: raise RuntimeError("không hội tụ")
        # phụ kiện theo chiều dòng chảy thật
        L2 = np.zeros(m)
        for i, c in enumerate(canh):
            a, z = (c["u"], c["v"]) if q[i] >= 0 else (c["v"], c["u"]); pk = pkv[i]; L = LTD[c["DN"]]; L2[i] = pk["chan"] * L[2] + pk["mc"] * L[3]
            vao = [(abs(q[o]), o) for o in ke[a] if o != i and ((canh[o]["v"] == a) == (q[o] >= 0))]
            if vao:
                o = max(vao)[1]; x = canh[o]["u"] if canh[o]["v"] == a else canh[o]["v"]; t = _khop(bac[a], huong(x, a), huong(a, z))
                if t: L2[i] += L[PK.index(t)]
        Lt = L2
    P = {n: (H[i] - n[2]) * G for n, i in N.items()}; P.update(ap)
    return P, [dict(c, q=float(x), v=v_(abs(x), c["DN"])) for c, x in zip(canh, q)], {phun[p][0]: float(x) for p, x in zip(ph, qe)}
