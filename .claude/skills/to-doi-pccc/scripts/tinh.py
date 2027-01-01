"""Công cụ tính cho agent PCCC, có sẵn trong script vẽ dưới tên `p`. Kết quả hình học theo mét, mét vuông.
Hàm chỉ tính; giới hạn (7,2 m, 45 m...) agent tự tra văn bản rồi đưa vào."""
import heapq, math
import numpy as np
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import nearest_points, unary_union
from shapely.prepared import prep


class Tinh:
    def __init__(self, k, vat=None):
        """vat: {tầng: [Polygon]} đồ đạc trên mặt bằng kiến trúc, tọa độ nhà (mm)."""
        self.k, self.vat, self._luoi = k, vat or {}, {}

    # ---- hình học phòng
    def phong(self, tang, ma):
        for q in self.k.phong(tang):
            if q["ma"] == ma:
                return q["long"]
        raise ValueError(f"tầng {tang} không có phòng {ma}")

    def khu(self, tang, *ma):
        """Gộp các khu không có tường ngăn thành một vùng."""
        return unary_union([self.phong(tang, m).buffer(1) for m in ma])

    @staticmethod
    def luoi(vung, buoc, mep_max, mep_min=0):
        """Lưới điểm thưa nhất cho vùng (Polygon, mm): cách nhau ≤ buoc, cách mép ≤ mep_max, mọi số đơn vị m.
        Vùng không phải chữ nhật thì bỏ điểm rơi ra ngoài: phải kiểm lại bằng phu()."""
        x0, y0, x1, y1 = vung.bounds

        def chia(a, b):
            L, n = (b - a) / 1000, 1
            while L / n > buoc + 1e-9 or L / n / 2 > mep_max + 1e-9:
                n += 1
            return [a + (i + .5) * (b - a) / n for i in range(n)]
        trong = vung.buffer(-mep_min * 1000)
        return [(x, y) for y in chia(y0, y1) for x in chia(x0, x1) if trong.contains(Point(x, y))]

    @staticmethod
    def phu(vung, diem, r):
        """Mức phủ bán kính r (m) trong một vùng, chỉ tính thiết bị nằm trong vùng đó.
        → {'ho_m2', 'ho_pt', 'xa_nhat_m', 'diem_xa'}; đạt khi xa_nhat_m ≤ r."""
        ds = [Point(d) for d in diem if vung.buffer(1).contains(Point(d))]
        if not ds:
            return {"ho_m2": round(vung.area / 1e6, 2), "ho_pt": 100.0, "xa_nhat_m": math.inf, "diem_xa": tuple(vung.representative_point().coords[0])}
        ho = vung.difference(unary_union([q.buffer(r * 1000, 64) for q in ds]))
        x0, y0, x1, y1 = vung.bounds
        b, pv, D = 250, prep(vung), np.array([q.coords[0] for q in ds])
        xa = (0, None)
        for g in getattr(vung, "geoms", [vung]):  # đỉnh và lưới 250 mm
            ung = list(g.exterior.coords) + [(x, y) for x in np.arange(x0 + b / 2, x1, b) for y in np.arange(y0 + b / 2, y1, b) if pv.contains(Point(x, y))]
            A = np.array(ung)
            m = np.sqrt(((A[:, None, :] - D[None]) ** 2).sum(2)).min(1)
            i = int(m.argmax())
            if m[i] > xa[0]:
                xa = (float(m[i]), tuple(float(v) for v in A[i]))
        return {"ho_m2": round(ho.area / 1e6, 2), "ho_pt": round(100 * ho.area / vung.area, 1), "xa_nhat_m": round(xa[0] / 1000, 2), "diem_xa": xa[1]}

    @staticmethod
    def khoang_cach(vung, diem):
        """{'giua_max_m','giua_min_m','tuong_max_m','tuong_min_m'}: tới thiết bị gần nhất và tới mép vùng gần nhất."""
        ds = [d for d in diem if vung.buffer(1).contains(Point(d))]
        g = [min(math.dist(a, b) for b in ds if b is not a) / 1000 for a in ds] if len(ds) > 1 else [0]
        t = [vung.boundary.distance(Point(d)) / 1000 for d in ds] or [0]
        return {"giua_max_m": round(max(g), 2), "giua_min_m": round(min(g), 2), "tuong_max_m": round(max(t), 2), "tuong_min_m": round(min(t), 2)}

    # ---- đường đi bộ thật, vòng qua tường, cột, đồ đạc
    def _o_luoi(self, tang, than, co_vat):
        khoa = (tang, than, co_vat)
        if khoa not in self._luoi:
            k, b = self.k, 100
            x0, y0, x1, y1 = k.bien(tang)
            x0, y0, x1, y1 = x0 - 1500, y0 - 1500, x1 + 1500, y1 + 1500
            can = [k.tuong_lien(tang)] + [q for _, q in k.cot()] + k.o_trong(tang) + [
                k._o(c) for c in k.cua(tang) if c["loai"] in ("so", "vach")]
            # thang máy không phải đường thoát
            can += [Polygon(v["bien"]) for v in k.tang[tang].get("co_dinh", []) if v["loai"] == "thang-may"]
            if co_vat:
                can += self.vat.get(tang, [])
                if self.vat and not self.vat.get(tang):
                    print(f"CHÚ Ý: tầng {tang} chưa có mặt bằng đồ đạc, đường đi đo như phòng trống, ngắn hơn thực tế")
            can = unary_union(can).buffer(than)
            nx, ny = int((x1 - x0) / b), int((y1 - y0) / b)
            import matplotlib.path as mp
            X, Y = np.meshgrid(x0 + (np.arange(nx) + .5) * b, y0 + (np.arange(ny) + .5) * b, indexing="ij")
            P, chan = np.column_stack([X.ravel(), Y.ravel()]), np.zeros(nx * ny, bool)
            for g in getattr(can, "geoms", [can]):
                if g.is_empty:
                    continue
                t = mp.Path(g.exterior.coords).contains_points(P)
                for h in g.interiors:
                    t &= ~mp.Path(h.coords).contains_points(P)
                chan |= t
            self._luoi[khoa] = (x0, y0, b, ~chan.reshape(nx, ny), prep(can), can)
        return self._luoi[khoa]

    def duong_di(self, tang, dich, than=300, co_vat=True):
        """Trường khoảng cách đi bộ tới điểm đích gần nhất. than: nửa bề rộng lối đi nhỏ nhất (mm), chừa quanh
        tường, cột và đồ đạc: 300 nghĩa là không lách qua khe hẹp hơn 0,6 m."""
        return DuongDi(self, tang, [tuple(d) for d in dich], than, co_vat)

    # ---- thủy lực (Hazen-Williams); áp lực m cột nước, Q L/s, D trong mm
    @staticmethod
    def ton_that(Q, D, L, C=120):
        """Tổn thất dọc đường, m. L gồm chiều dài tương đương của phụ kiện."""
        return 10.67 * (Q / 1000) ** 1.852 * L / (C ** 1.852 * (D / 1000) ** 4.8704)

    @staticmethod
    def van_toc(Q, D):
        return Q / 1000 / (math.pi * (D / 1000) ** 2 / 4)

    def mang_cay(self, goc, ong, nut, C=120):
        """Mạng nhánh. ong: [(từ, đến, D_mm, L_m)], đi từ gốc ra. nut: {tên: {'z': cao độ m, 'K': hệ số, 'Hmin': m} hoặc {'z', 'Q', 'Hmin'}}.
        K theo q[L/min] = K·√P[bar]; Q: lưu lượng cố định L/s. Tìm cột áp tại gốc nhỏ nhất để mọi nút đạt Hmin.
        → {'H_m', 'Q_Ls', 'nut': {tên: {H, q}}, 'ong': [{tu, den, D, L, Q, v, h}]}"""
        con = {}
        for o in ong:
            con.setdefault(o[0], []).append(o)
        if len({o[1] for o in ong}) != len(ong):
            raise ValueError("mạng có vòng hoặc một nút có hai đường cấp")
        z = lambda n: nut.get(n, {}).get("z", 0)

        def giai(H0):
            q = {n: v.get("Q", 0) for n, v in nut.items()}
            for _ in range(200):
                H, duong = {goc: H0}, []

                def tai(n):
                    return q.get(n, 0) + sum(tai(o[1]) for o in con.get(n, []))

                def di(n):
                    for o in con.get(n, []):
                        Q = tai(o[1])
                        h = self.ton_that(Q, o[2], o[3], C)
                        H[o[1]] = H[n] - h - (z(o[1]) - z(n))
                        duong.append({"tu": o[0], "den": o[1], "D": o[2], "L": o[3], "Q": round(Q, 3), "v": round(self.van_toc(Q, o[2]), 2), "h": round(h, 3)})
                        di(o[1])
                di(goc)
                moi = {n: (v["K"] * math.sqrt(max(H[n], 0) / 10.197) / 60 if "K" in v else v.get("Q", 0)) for n, v in nut.items() if n in H}
                lech = max((abs(moi[n] - q.get(n, 0)) for n in moi), default=0)
                q = {n: (q.get(n, 0) + moi[n]) / 2 for n in moi}
                if lech < 1e-4:
                    break
            return H, q, duong
        thieu = [n for n in nut if n != goc and n not in {o[1] for o in ong}]
        if thieu:
            raise ValueError(f"nút không nối với mạng: {thieu}")
        can = {n: v["Hmin"] for n, v in nut.items() if "Hmin" in v}
        a, b = 0.0, 400.0
        for _ in range(50):
            m = (a + b) / 2
            H, *_ = giai(m)
            a, b = (a, m) if all(H[n] >= h for n, h in can.items()) else (m, b)
        H, q, duong = giai(b)
        if b > 399:
            raise ValueError("cần cột áp trên 400 m: xem lại đường kính hoặc số liệu")
        return {"H_m": round(b, 2), "Q_Ls": round(sum(q.values()), 3), "nut": {n: {"H": round(H[n], 2), "q": round(q[n], 3)} for n in q}, "ong": duong}

    def mang_vong_K(self, ong, nut, nguon, C=120, cat=()):
        """Như mang_vong, nhưng nút được có 'K' (đầu phun, q[L/min] = K·√P[bar]): lặp đến khi lưu lượng khớp áp.
        Kết quả thêm 'q': {nút: L/s} và 'Q_Ls' tổng."""
        q = {n: v.get("Q", 0) + (v["K"] * .7 / 60 if "K" in v else 0) for n, v in nut.items()}
        for _ in range(300):
            r = self.mang_vong(ong, {n: {**v, "Q": q[n]} for n, v in nut.items()}, nguon, C, cat)
            moi = {n: v.get("Q", 0) + (v["K"] * math.sqrt(max(r["ap_tho"].get(n, 0), 0) / 10.197) / 60 if "K" in v else 0) for n, v in nut.items()}
            lech = max((abs(moi[n] - q[n]) for n in q), default=0)
            q = {n: (q[n] + moi[n]) / 2 for n in q}
            if lech < 1e-4:
                break
        else:
            raise ValueError("mạng không hội tụ: cột áp nguồn quá thấp hoặc đường kính sai")
        return {**r, "q": {n: round(x, 3) for n, x in q.items() if x}, "Q_Ls": round(sum(q.values()), 3)}

    def ap_can_vong(self, ong, nut, nguon, C=120, cat=()):
        """Cột áp chung nhỏ nhất (m, trên cao độ nút nguồn) tại các nút `nguon` [tên...] để mọi nút đạt 'Hmin'.
        → kết quả mang_vong_K kèm 'H_m'. Dùng cho vòng sprinkler: chạy một lần đủ ống, rồi từng lần với cat=[một đoạn]."""
        du = lambda H: self.mang_vong_K(ong, nut, {n: H for n in nguon}, C, cat)
        if (r := du(400.0))["thieu"]:
            raise ValueError(f"không cấp được tới {r['thieu']}: nút bị cắt rời hoặc cần trên 400 m")
        a, b = 0.0, 400.0
        for _ in range(26):
            m = (a + b) / 2
            try:
                dat = not du(m)["thieu"]
            except ValueError:
                dat = False
            a, b = (a, m) if dat else (m, b)
        return {**du(b), "H_m": round(b, 2)}

    def mang_vong(self, ong, nut, nguon, C=120, cat=()):
        """Mạng vòng, mạng nhiều nguồn. ong: [(a, b, D_mm, L_m)] hoặc thêm phần tử thứ 5 là tên ống; nut: {tên: {'z', 'Q' L/s lấy ra, 'Hmin'}};
        nguon: {tên: cột áp m tại nút nguồn, trên cao độ nút}. cat: tên (hoặc cặp (a, b)) các ống bị cô lập, để thử hỏng một đoạn.
        → {'nut': {tên: cột áp tự do m}, 'ong': [{ten, tu, den, Q, v, h}], 'nguon': {tên: Q cấp}, 'thieu': [nút dưới Hmin]}"""
        ds = [(o[4] if len(o) > 4 else f"{o[0]}-{o[1]}", *o[:4]) for o in ong]
        cat = {c if isinstance(c, str) else tuple(c) for c in cat}
        ds = [o for o in ds if o[0] not in cat and (o[1], o[2]) not in cat and (o[2], o[1]) not in cat]
        ten = sorted({x for o in ds for x in o[1:3]})
        # nút bị cắt rời khỏi nguồn
        noi, hang = set(nguon), list(nguon)
        while hang:
            n = hang.pop()
            for o in ds:
                for a, b in ((o[1], o[2]), (o[2], o[1])):
                    if a == n and b not in noi:
                        noi.add(b)
                        hang.append(b)
        roi = [n for n in {*ten, *nut} if n not in noi]
        ds = [o for o in ds if o[1] in noi]
        an = [n for n in ten if n in noi and n not in nguon]
        z = lambda n: nut.get(n, {}).get("z", 0)
        i, m = {n: j for j, n in enumerate(an)}, len(ds)
        A, b0 = np.zeros((m, len(an))), np.zeros(m)
        for j, o in enumerate(ds):  # A·H = tổn thất: H[đầu] - H[cuối]
            for n, d in ((o[1], 1), (o[2], -1)):
                if n in i:
                    A[j, i[n]] = d
                else:
                    b0[j] += d * (nguon[n] + z(n))
        r = np.array([self.ton_that(1, o[3], o[4], C) for o in ds])
        q0 = np.array([nut.get(n, {}).get("Q", 0) for n in an])
        q = np.full(m, 1.0)
        for _ in range(200):  # thuật toán gradient toàn cục (Todini)
            g = 1.852 * r * np.maximum(np.abs(q), 1e-4) ** .852
            f = r * q * np.abs(q) ** .852 - b0
            if an:
                H = np.linalg.solve((A.T / g) @ A, (A.T / g) @ f - A.T @ q - q0)
                moi = q - (f - A @ H) / g
            else:
                H, moi = np.zeros(0), q - f / g
            lech = np.abs(moi - q).max() if m else 0
            q = moi
            if lech < 1e-7:
                break
        tu_do = {n: round(float(H[i[n]] - z(n)), 2) for n in an} | dict(nguon) | {n: 0.0 for n in roi}
        cap = {n: round(float(sum(q[j] * (1 if o[1] == n else -1) for j, o in enumerate(ds) if n in o[1:3])) + nut.get(n, {}).get("Q", 0), 3) for n in nguon}
        return {"nut": tu_do, "nguon": cap, "thieu": sorted(n for n, v in nut.items() if tu_do.get(n, 0) < v.get("Hmin", 0) - .01),
                "ap_tho": {n: float(H[i[n]] - z(n)) for n in an},  # chưa làm tròn, để lặp
                "ong": [{"ten": o[0], "tu": o[1], "den": o[2], "D": o[3], "L": o[4], "Q": round(float(x), 3), "v": round(self.van_toc(abs(float(x)), o[3]), 2),
                         "h": round(float(c * x * abs(x) ** .852), 3)} for o, x, c in zip(ds, q, r)]}

    # ---- bọt, khí, tăng áp, bức xạ, âm: cường độ, nồng độ, hệ số đều do người gọi tra và đưa vào
    @staticmethod
    def bot(S, cuong_do, t_ph, ty_le_tron, du_tru=1.0):
        """Bọt: S m², cường độ dung dịch L/ph.m², thời gian phút, tỷ lệ trộn % (3, 6), hệ số dự trữ.
        → {'Q_Lph', 'Q_Ls', 'dd_m3', 'chat_bot_L', 'nuoc_m3'}"""
        Q = S * cuong_do
        V = Q * t_ph / 1000 * du_tru
        return {"Q_Lph": round(Q, 1), "Q_Ls": round(Q / 60, 2), "dd_m3": round(V, 2), "chat_bot_L": round(V * ty_le_tron * 10, 0), "nuoc_m3": round(V * (1 - ty_le_tron / 100), 2)}

    @staticmethod
    def mat_bon(loai, D, L):
        """Diện tích mặt ngoài m² để làm mát: 'cau' (D), 'nam' (trụ nằm, D x L, đáy phẳng), 'dung' (thành + mái phẳng, L là chiều cao), 'thanh' (chỉ thành)."""
        return round({"cau": math.pi * D * D, "nam": math.pi * D * L + math.pi * D * D / 2, "dung": math.pi * D * L + math.pi * D * D / 4, "thanh": math.pi * D * L}[loai], 1)

    @staticmethod
    def khi_sach(V, C, k1, k2, T):
        """Khí hóa lỏng (FK-5-1-12, HFC-227ea...): kg = V/(k1 + k2·T)·C/(100 − C). V m³, C %, T °C nhỏ nhất; k1, k2 theo bảng của chất."""
        return V / (k1 + k2 * T) * C / (100 - C)

    @staticmethod
    def khi_tro(V, C, T, T0=20):
        """Khí trơ (N2, Ar, IG-541...): m³ khí ở T0 = V·ln(100/(100 − C))·(273+T0)/(273+T)."""
        return V * math.log(100 / (100 - C)) * (273.15 + T0) / (273.15 + T)

    @staticmethod
    def ro_ap(A, dP):
        """Lưu lượng rò m³/s qua khe diện tích A m² ở chênh áp dP Pa: 0,83·A·√dP."""
        return .83 * A * math.sqrt(dP)

    @staticmethod
    def luc_mo_cua(dP, rong, cao, F_tu_dong=30, tay=.07):
        """Lực mở cửa (N) khi chênh áp dP Pa: cửa rộng x cao m, lực tự đóng, khoảng cách tay nắm tới mép."""
        return F_tu_dong + dP * rong * cao * rong / 2 / (rong - tay)

    @staticmethod
    def chay_ho(D, m, dHc, chi=.3):
        """Cháy bề mặt chất lỏng đường kính D m; m kg/m².s, dHc kJ/kg, chi phần bức xạ. → {'Q_MW', 'L_lua_m'} (chiều cao lửa Heskestad)."""
        Q = m * dHc * math.pi * D * D / 4
        return {"Q_MW": round(Q / 1000, 1), "L_lua_m": round(max(0, .235 * Q ** .4 - 1.02 * D), 1), "Q_buc_xa_MW": round(chi * Q / 1000, 1)}

    def buc_xa(self, D, m, dHc, r, chi=.3, tau=1.0):
        """Thông lượng nhiệt kW/m² tại khoảng cách r m từ TÂM đám cháy, mô hình nguồn điểm. Chỉ tin khi r ≥ 2,5·D; gần hơn phải dùng mô hình ngọn lửa đặc."""
        return chi * tau * self.chay_ho(D, m, dHc)["Q_MW"] * 1000 / (4 * math.pi * r * r)

    def tam_buc_xa(self, D, m, dHc, q, chi=.3, tau=1.0):
        """Khoảng cách m từ tâm đám cháy tới chỗ thông lượng còn q kW/m²."""
        return math.sqrt(chi * tau * self.chay_ho(D, m, dHc)["Q_MW"] * 1000 / (4 * math.pi * q))

    @staticmethod
    def am(L1, r, giam=0):
        """Mức âm dBA cách nguồn r m, nguồn L1 dBA ở 1 m, trừ suy giảm qua cửa, vách."""
        return L1 - 20 * math.log10(max(r, 1)) - giam

    @staticmethod
    def cong_am(*ds):
        return 10 * math.log10(sum(10 ** (x / 10) for x in ds))

    # ---- điện
    @staticmethod
    def ac_quy(I_tinh, I_bao, t_tinh=24, t_bao=.5, he_so=1.25, Fc=2):
        """Ah theo TCVN 7568-14:2025 công thức A.1: he_so·(I_tinh·t_tinh + Fc·I_bao·t_bao)."""
        return he_so * (I_tinh * t_tinh + Fc * I_bao * t_bao)

    @staticmethod
    def sut_ap(I, L, S, U=24, ro=.0225):
        """(V, %) trên đường dây hai sợi dài L (m), tiết diện S (mm²); ro đồng nóng Ω·mm²/m."""
        dU = 2 * I * L * ro / S
        return round(dU, 2), round(100 * dU / U, 2)


class DuongDi:
    def __init__(self, t, tang, dich, than, co_vat):
        self.t, self.tang = t, tang
        self.x0, self.y0, self.b, self.mo, self.can, self.hinh_can = t._o_luoi(tang, than, co_vat)
        nx, ny = self.mo.shape
        D = np.full((nx, ny), np.inf)
        self.truoc, hang = {}, []
        for d in dich:
            o = self._gan(d)
            if o is None:
                raise ValueError(f"điểm đích {d} nằm trong vật cản, không có ô trống trong 1,2 m quanh đó")
            D[o] = math.dist(self._tam(o), d)
            self.truoc[o] = d
            heapq.heappush(hang, (D[o], o))
        buoc = [(i, j, math.hypot(i, j) * self.b) for i, j in
                ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2))]
        mo = self.mo
        while hang:
            d, (i, j) = heapq.heappop(hang)
            if d > D[i, j]:
                continue
            for a, c, l in buoc:
                u, v = i + a, j + c
                if 0 <= u < nx and 0 <= v < ny and mo[u, v] and d + l < D[u, v]:
                    if abs(a) + abs(c) == 3 and not (mo[i + a // 2 if abs(a) == 2 else i, j + c // 2 if abs(c) == 2 else j]
                                                     and mo[u - (a // 2 if abs(a) == 2 else 0), v - (c // 2 if abs(c) == 2 else 0)]):
                        continue
                    D[u, v] = d + l
                    self.truoc[u, v] = (i, j)
                    heapq.heappush(hang, (d + l, (u, v)))
        self.D = D

    def _tam(self, o):
        return self.x0 + (o[0] + .5) * self.b, self.y0 + (o[1] + .5) * self.b

    def _gan(self, p, r=12):
        i, j = int((p[0] - self.x0) / self.b), int((p[1] - self.y0) / self.b)
        ds = [(math.dist(self._tam((a, c)), p), (a, c)) for a in range(max(0, i - r), min(self.mo.shape[0], i + r + 1))
              for c in range(max(0, j - r), min(self.mo.shape[1], j + r + 1)) if self.mo[a, c]]
        return min(ds)[1] if ds else None

    def duong(self, p):
        """Đường đi từ p tới đích gần nhất, đã kéo thẳng: [điểm] mm. None nếu không tới được."""
        o = self._gan(p)
        if o is None or not np.isfinite(self.D[o]):
            return None
        ds = [tuple(p)]
        while o in self.truoc:
            ds.append(self._tam(o))
            o = self.truoc[o]
            if isinstance(o[0], float) or o not in self.truoc:
                ds.append(tuple(o))
                break
        kq, i = [ds[0]], 0
        while i < len(ds) - 1:
            j = len(ds) - 1
            while j > i + 1 and self.can.intersects(LineString([ds[i], ds[j]])):
                j = max(i + 1, j - max(1, (j - i) // 8))
            kq.append(ds[j])
            i = j
        return kq

    def dai(self, p):
        """Mét đi bộ từ p tới đích gần nhất; inf nếu không tới được."""
        d = self.duong(p)
        return math.inf if d is None else round(LineString(d).length / 1000, 2)

    def xa_nhat(self, vung):
        """(mét, điểm) xa nhất trong vùng (Polygon mm), xét mọi ô 100 mm. Chỗ không đứng được (dưới bàn, kệ) bỏ qua;
        chỗ đứng được mà không có đường tới thì trả inf."""
        import matplotlib.path as mp
        I, J = np.nonzero(self.mo)
        P = np.column_stack([self.x0 + (I + .5) * self.b, self.y0 + (J + .5) * self.b])
        trong = np.zeros(len(P), bool)
        for g in getattr(vung, "geoms", [vung]):
            t = mp.Path(g.exterior.coords).contains_points(P)
            for h in g.interiors:
                t &= ~mp.Path(h.coords).contains_points(P)
            trong |= t
        P, d = P[trong], self.D[I[trong], J[trong]]
        if not len(P):
            return math.inf, None
        kin = ~np.isfinite(d)
        # vài ô lọt giữa chân ghế không phải chỗ người đứng: cần ít nhất 2% vùng mới coi là bị nhốt
        if kin.mean() > .02:
            return math.inf, tuple(map(float, P[kin][0]))
        P, d = P[~kin], d[~kin]
        ds = [tuple(map(float, P[i])) for i in np.argsort(-d)[:25]]
        return max((self.dai(q), q) for q in ds)
