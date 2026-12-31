"""Hình học bố trí thiết bị: lưới, vùng phủ, quãng đường di chuyển. Đơn vị mm."""
import heapq
import math

import numpy as np
from shapely import contains_xy
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union


def da_giac(phong):
    return Polygon(phong["da_giac"])


def luoi(phong, khoang_cach, tuong_max=None, ban_kinh=None, tuong_min=0):
    """Lưới đều ít thiết bị nhất thỏa khoảng cách, cách tường và bán kính bảo vệ.

    Phòng không phải chữ nhật: bỏ điểm ngoài phòng rồi thêm điểm ở chỗ còn hở.
    """
    P = da_giac(phong)
    x0, y0, x1, y1 = P.bounds
    L, W = x1 - x0, y1 - y0
    tuong_max = tuong_max or khoang_cach / 2
    ban_kinh = ban_kinh or khoang_cach * math.sqrt(2) / 2

    def toi_thieu(d):
        return max(1, math.ceil(d / khoang_cach - 1e-9), math.ceil(d / (2 * tuong_max) - 1e-9))

    nx0, ny0 = toi_thieu(L), toi_thieu(W)
    ung = [(nx * ny, abs(L / nx - W / ny), nx, ny)
           for nx in range(nx0, nx0 + 60) for ny in range(ny0, ny0 + 60)
           if math.hypot(L / nx / 2, W / ny / 2) <= ban_kinh + 1e-6]
    if not ung:
        raise ValueError(f"Phòng {phong['ma']}: không tìm được lưới")
    _, _, nx, ny = min(ung)
    trong = P.buffer(-tuong_min) if tuong_min else P
    diem = [(x0 + (i + .5) * L / nx, y0 + (j + .5) * W / ny) for j in range(ny) for i in range(nx)]
    diem = [p for p in diem if trong.covers(Point(p))]
    while True:
        ho = P.difference(unary_union([Point(p).buffer(ban_kinh, 32) for p in diem])) if diem else P
        if ho.area < 1e4:  # nhỏ hơn 0,01 m²: sai số xấp xỉ đường tròn
            return diem
        manh = max(getattr(ho, "geoms", [ho]), key=lambda g: g.area)
        q = manh.representative_point()
        if not trong.covers(q):
            q = trong.exterior.interpolate(trong.exterior.project(q))
        if any(math.dist(p, (q.x, q.y)) < 1 for p in diem):
            raise ValueError(f"Phòng {phong['ma']}: còn hở {ho.area / 1e6:.2f} m² không phủ được")
        diem.append((q.x, q.y))


def vung_ho(phong, diem, ban_kinh):
    "Phần diện tích phòng (m²) nằm ngoài bán kính của mọi thiết bị"
    P = da_giac(phong)
    if not diem:
        return P.area / 1e6
    return P.difference(unary_union([Point(p).buffer(ban_kinh, 32) for p in diem])).area / 1e6


class LuoiDi:
    """Quãng đường đi bộ có né tường, qua ô cửa. Đi 8 hướng nên kết quả dài hơn
    thực tế tối đa khoảng 8%, tức thiên về an toàn."""

    def __init__(self, tang, o=200):
        tuong = unary_union([LineString([t["tu"], t["den"]]).buffer(t.get("day", 200) / 2 + o / 2, cap_style="flat")
                             for t in tang.get("tuong", [])])
        cua = []
        for c in tang.get("cua", []):
            a = math.radians(c.get("goc", 0))
            dx, dy = math.cos(a), math.sin(a)
            cx, cy = c["tam"]
            r = c["rong"] / 2 - o / 2
            cua.append(LineString([(cx - dx * r, cy - dy * r), (cx + dx * r, cy + dy * r)]).buffer(500, cap_style="flat"))
        cot = unary_union([box(x - b / 2, y - c / 2, x + b / 2, y + c / 2).buffer(o / 2) for x, y, b, c in tang.get("cot", [])])
        chan = (tuong.difference(unary_union(cua)) if cua else tuong).union(cot)
        # chỉ đi trong phòng và ô cửa: không được vòng ra ngoài nhà để rút ngắn quãng đường
        trong = unary_union([da_giac(p) for p in tang["phong"]] + cua)
        x0, y0, x1, y1 = trong.bounds
        self.o, self.x0, self.y0 = o, x0, y0
        self.nx, self.ny = int((x1 - x0) / o) + 1, int((y1 - y0) / o) + 1
        X, Y = np.meshgrid(x0 + np.arange(self.nx) * o, y0 + np.arange(self.ny) * o, indexing="ij")
        self.di_duoc = contains_xy(trong, X, Y) & ~contains_xy(chan, X, Y)
        self.X, self.Y = X, Y

    def _o_gan(self, p, r=1200):
        "Các ô đi được gần nhất quanh p (thiết bị gắn tường nằm trong tường)"
        d = np.hypot(self.X - p[0], self.Y - p[1])
        d = np.where(self.di_duoc, d, np.inf)
        i = np.unravel_index(np.argmin(d), d.shape)
        if d[i] > r:
            raise ValueError(f"Điểm {p} không nằm cạnh chỗ đi được")
        return i, float(d[i])

    def tu(self, nguon):
        "Ma trận quãng đường ngắn nhất từ mỗi ô đến nguồn gần nhất"
        D = np.full((self.nx, self.ny), np.inf)
        Q = []
        for p in nguon:
            i, d = self._o_gan(p)
            D[i] = min(D[i], d)
            heapq.heappush(Q, (D[i], int(i[0]), int(i[1])))
        buoc = [(a, b, self.o * math.hypot(a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
        while Q:
            d, i, j = heapq.heappop(Q)
            if d > D[i, j]:
                continue
            for a, b, w in buoc:
                u, v = i + a, j + b
                if 0 <= u < self.nx and 0 <= v < self.ny and self.di_duoc[u, v] and d + w < D[u, v]:
                    # đi chéo không được cắt góc tường
                    if a and b and not (self.di_duoc[i + a, j] and self.di_duoc[i, j + b]):
                        continue
                    D[u, v] = d + w
                    heapq.heappush(Q, (d + w, u, v))
        return D

    def xa_nhat(self, phong, D):
        "(quãng đường lớn nhất, điểm đó) trong phòng; inf nếu có chỗ không đến được"
        m = self.di_duoc & contains_xy(da_giac(phong), self.X, self.Y)
        if not m.any():
            return math.inf, None
        d = np.where(m, D, -1)
        i = np.unravel_index(np.argmax(d), d.shape)
        return float(D[i]), (float(self.X[i]), float(self.Y[i]))

    def tuyen(self, tu, D):
        "Đường đi ngắn nhất từ điểm `tu` xuống nguồn, đã bỏ điểm thẳng hàng"
        (i, j), _ = self._o_gan(tu)
        if not np.isfinite(D[i, j]):
            raise ValueError(f"Từ {tu} không đến được đích")
        P = [(i, j)]
        while True:
            ke = [(D[i + a, j + b], i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)
                  if (a or b) and 0 <= i + a < self.nx and 0 <= j + b < self.ny
                  and not (a and b and not (self.di_duoc[i + a, j] and self.di_duoc[i, j + b]))]
            d, u, v = min(ke)
            if d >= D[i, j]:
                break
            i, j = u, v
            P.append((i, j))
        L = LineString([(self.x0 + a * self.o, self.y0 + b * self.o) for a, b in P]) if len(P) > 1 else None
        return [tuple(c) for c in L.simplify(self.o * .3).coords] if L else [tuple(tu)]


def mang_nhanh(diem, huong_chinh="x", vi_tri=None, nguon=None, dn_theo_so_dau=None):
    """Mạng cụt: một ống chính và các nhánh vuông góc đi qua lưới đầu phun.

    huong_chinh: ống chính chạy theo trục x hay y. vi_tri: tọa độ ống chính.
    nguon: tọa độ dọc ống chính nơi ống cấp nối vào (mặc định đầu đầu tiên); ống
    chính tự kéo dài tới đó và số đầu phun phía sau tính cho từng phía.
    dn_theo_so_dau: [[số đầu tối đa phía sau, DN], ...] do người thiết kế cấp từ
    bảng tính thủy lực; không có thì không gán DN.
    Trả về danh sách (điểm đầu, điểm cuối, DN, "chinh"|"nhanh"), hướng theo dòng nước.
    """
    k, m = (0, 1) if huong_chinh == "x" else (1, 0)

    def dn(n):
        for toi_da, d in dn_theo_so_dau or []:
            if n <= toi_da:
                return d
        if dn_theo_so_dau:
            raise ValueError(f"Bảng DN không có dòng cho {n} đầu phun")
        return None

    def diem_(a, b):
        return (a, b) if k == 0 else (b, a)

    cot = {}
    for p in diem:
        cot.setdefault(round(p[k]), []).append(p[m])
    if vi_tri is None:
        ds = sorted({round(p[m]) for p in diem})
        vi_tri = (ds[(len(ds) - 1) // 2] + ds[len(ds) // 2]) / 2
        if len(ds) % 2:
            vi_tri += 300  # ống chính không đi trùng hàng đầu phun
    ong = []
    for a in sorted(cot):
        for phia in (1, -1):
            ds = sorted([b for b in cot[a] if (b - vi_tri) * phia > 0], key=lambda b: abs(b - vi_tri))
            tu = vi_tri
            for n, b in enumerate(ds):
                ong.append((diem_(a, tu), diem_(a, b), dn(len(ds) - n), "nhanh"))
                tu = b
    nguon = min(cot) if nguon is None else nguon
    for phia in (1, -1):
        truc = sorted([a for a in cot if (a - nguon) * phia > 0], key=lambda a: abs(a - nguon))
        tu, con = nguon, sum(len(cot[a]) for a in truc)
        for a in truc:
            ong.append((diem_(tu, vi_tri), diem_(a, vi_tri), dn(con), "chinh"))
            con -= len(cot[a])
            tu = a
    return ong


def hop(x0, y0, x1, y1):
    return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
