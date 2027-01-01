"""Khung ngang phẳng: phần tử thanh dầm-cột, hệ 3 cột, mái hai dốc. Ra nội lực và kiểm tiết diện. Đơn vị kN, m."""
import numpy as np, json, os
from ve import DA, GOC
E = 2.1e8; fy = 355e3; f = fy / 1.05
def I(h, b, tw, tf):
    hw = h - 2 * tf; A = 2 * b * tf + hw * tw; Ix = (b * h**3 - (b - tw) * hw**3) / 12; Iy = (2 * tf * b**3 + hw * tw**3) / 12
    return dict(h=h, b=b, tw=tw, tf=tf, A=A, I=Ix, W=2 * Ix / h, ix=(Ix / A)**.5, iy=(Iy / A)**.5, AmV=(4 * b - 2 * tw + 2 * h) / A)
TD = {"NX": {"CB": I(.7, .25, .008, .014), "CG": I(.4, .3, .008, .014), "XN": I(.75, .25, .008, .014), "XG": I(.55, .22, .008, .012)},
      "NK": {"CB": I(.8, .3, .010, .018), "CG": I(.5, .3, .010, .016), "XN": I(.85, .25, .010, .014), "XG": I(.6, .22, .008, .012)}}
TEN = {"CB": "Cột biên", "CG": "Cột giữa", "XN": "Xà mái, đoạn nút khung", "XG": "Xà mái, đoạn giữa nhịp"}
W0, GT = .95, .852            # kPa, vùng gió II; hệ số chuyển chu kỳ lặp 50 -> 10 năm (TCVN 2737:2023)
def khung(hm, B=9., L=24.):
    H = DA["hang_muc"][hm]; h1, h2 = H["H_ranh_thu"] - .35, H["H_dinh"] - .35; T = TD[hm]
    n = 24; xs = np.linspace(0, 2 * L, n + 1); nut = [(0, 0)] + [(x, h1 + (h2 - h1) * (1 - abs(x - L) / L)) for x in xs] + [(L, 0), (2 * L, 0)]
    nb, nc, ng, np_ = 0, n + 2, n + 3, len(nut); mid = 1 + n // 2
    th = [(0, 1, "CB"), (nc, mid, "CG"), (ng, n + 1, "CB")] + [(i + 1, i + 2, "XN" if min(xs[i], abs(xs[i] - L), abs(xs[i + 1] - L), 2 * L - xs[i + 1]) < 5.5 else "XG") for i in range(n)]
    def ke(a, b, t):
        (x1, y1), (x2, y2) = nut[a], nut[b]; l = np.hypot(x2 - x1, y2 - y1); c, s = (x2 - x1) / l, (y2 - y1) / l; EA, EI = E * T[t]["A"] / l, E * T[t]["I"]
        k = np.zeros((6, 6)); k[0, 0] = k[3, 3] = EA; k[0, 3] = k[3, 0] = -EA
        q = np.array([[12 / l**3, 6 / l**2, -12 / l**3, 6 / l**2], [6 / l**2, 4 / l, -6 / l**2, 2 / l], [-12 / l**3, -6 / l**2, 12 / l**3, -6 / l**2], [6 / l**2, 2 / l, -6 / l**2, 4 / l]]) * EI
        for i, u in enumerate((1, 2, 4, 5)):
            for j, v in enumerate((1, 2, 4, 5)): k[u, v] = q[i, j]
        R = np.zeros((6, 6)); r = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); R[:3, :3] = R[3:, 3:] = r
        return k, R, l, c, s
    K = np.zeros((3 * np_, 3 * np_))
    for a, b, t in th:
        k, R, *_ = ke(a, b, t); g = [3 * a, 3 * a + 1, 3 * a + 2, 3 * b, 3 * b + 1, 3 * b + 2]; K[np.ix_(g, g)] += R.T @ k @ R
    co = [0, 1, 3 * nc, 3 * nc + 1, 3 * ng, 3 * ng + 1]; td = [i for i in range(3 * np_) if i not in co]
    def giai(tai):   # tai(t, phần tử) -> (qx, qy) kN/m theo hệ chung
        F = np.zeros(3 * np_); fe = []
        for i, (a, b, t) in enumerate(th):
            k, R, l, c, s = ke(a, b, t); qx, qy = tai(i, a, b, t); p, w = qx * c + qy * s, -qx * s + qy * c
            f0 = np.array([p * l / 2, w * l / 2, w * l * l / 12, p * l / 2, w * l / 2, -w * l * l / 12]); fe.append(f0); g = [3 * a, 3 * a + 1, 3 * a + 2, 3 * b, 3 * b + 1, 3 * b + 2]; F[g] += R.T @ f0
        u = np.zeros(3 * np_); u[td] = np.linalg.solve(K[np.ix_(td, td)], F[td]); kq = []
        for i, (a, b, t) in enumerate(th):
            k, R, *_ = ke(a, b, t); g = [3 * a, 3 * a + 1, 3 * a + 2, 3 * b, 3 * b + 1, 3 * b + 2]; kq.append(k @ R @ u[g] - fe[i])
        return u, np.array(kq)
    g_mai, sd = .35, .30; kz = 1.0 if H["H_dinh"] < 12 else 1.08; w = W0 * GT * kz * .85
    TT = lambda i, a, b, t: (0, -(g_mai * B if t[0] == "X" else 0) - T[t]["A"] * 78.5 * 1.1)
    HT = lambda i, a, b, t: (0, -sd * B if t[0] == "X" else 0)
    def GIO(i, a, b, t):
        if i == 0: return (.8 * w * B, 0)
        if i == 2: return (.5 * w * B, 0)
        if t[0] == "X": return (0, (.8 if nut[a][0] < L - .01 else .5) * w * B)
        return (0, 0)
    u1, S1 = giai(TT); u2, S2 = giai(HT); u3, S3 = giai(GIO)
    th_ = {"1,1TT + 1,3HT": 1.1 * S1 + 1.3 * S2, "0,9TT + 2,1G": .9 * S1 + 2.1 * S3, "1,1TT + 1,17HT + 2,1G": 1.1 * S1 + 1.17 * S2 + 2.1 * S3}
    ra = {}
    for t in TD[hm]:
        ids = [i for i, x in enumerate(th) if x[2] == t]; best = None; s = T[t]
        lox = {"CB": 1.5 * h1 if True else 0, "CG": h2, "XN": 12, "XG": 12}[t]; loy = {"CB": 4.5, "CG": h2 / 2, "XN": 3, "XG": 3}[t]
        lam = max(lox / s["ix"], loy / s["iy"]); lb = lam * (fy / E)**.5; phi = min(1, 1 / (.5 * (1 + .34 * (lb / np.pi - .2) + (lb / np.pi)**2) + ((.5 * (1 + .34 * (lb / np.pi - .2) + (lb / np.pi)**2))**2 - (lb / np.pi)**2)**.5)) if lb > .6 else 1
        for ten, S in th_.items():
            for i in ids:
                N = max(-S[i][3], S[i][0]); M = max(abs(S[i][2]), abs(S[i][5])); V = max(abs(S[i][1]), abs(S[i][4])); r = max(N, 0) / (phi * s["A"] * f) + M / (s["W"] * f)
                if best is None or r > best[0]: best = (r, N, M, V, ten, V / (s["h"] * s["tw"] * .58 * f))
        ra[t] = dict(ty_so=round(float(best[0]), 2), N=round(float(best[1]), 1), M=round(float(best[2]), 1), V=round(float(best[3]), 1), to_hop=best[4], cat=round(float(best[5]), 2), lam=round(lam), phi=round(phi, 2), AmV=round(s["AmV"]), A=round(s["A"] * 1e4, 1), W=round(s["W"] * 1e6), ten=f"I{s['h']*1e3:.0f}x{s['b']*1e3:.0f}x{s['tw']*1e3:.0f}x{s['tf']*1e3:.0f}")
    uv = max(abs(u1[3 * i + 1] + u2[3 * i + 1]) for i in range(1, n + 2)) * 1e3; uh = abs(u3[3]) * 1e3
    pl = {}
    for ten, S in th_.items(): pl[ten] = {"bien": [round(float(S[0][0]), 1), round(float(S[0][1]), 1)], "bien2": [round(float(S[2][0]), 1), round(float(S[2][1]), 1)], "giua": [round(float(S[1][0]), 1), round(float(S[1][1]), 1)]}
    return dict(td=ra, vong=round(float(uv), 1), chuyen_vi=round(float(uh), 1), h1=h1, gioi_han_cv=round(h1 * 1e3 / 150, 1), gioi_han_vong=round(24000 / 250, 1), phan_luc=pl, w=round(float(w), 3), kz=kz)
KQ = {k: khung(k) for k in ("NX", "NK")}
if __name__ == "__main__":
    for k, v in KQ.items():
        print(k, {a: b for a, b in v.items() if a not in ("td", "phan_luc")}); print(json.dumps(v["phan_luc"], ensure_ascii=False))
        for t, r in v["td"].items(): print("  ", t, r)
