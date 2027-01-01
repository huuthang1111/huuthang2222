"""Đọc khung.json: hình học chung và phân công của tổ đội vẽ. Đơn vị mm.
Mọi agent tính từ đây nên vẽ song song mà vẫn khớp nhau."""
import json, math, os
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

# lớp: (màu ACI, màu trình xem, nét mm/100, kiểu nét)
LOP = {
    "A-AXIS": (8, "#8b97a5", 13, "TRUC"),
    "A-COLS": (7, "#f4f7fa", 35, "Continuous"),
    "A-WALL": (7, "#f4f7fa", 50, "Continuous"),
    "A-DOOR": (4, "#35e0e6", 25, "Continuous"),
    "A-GLAZ": (4, "#35e0e6", 25, "Continuous"),
    "A-STRS": (7, "#c9d3dd", 18, "Continuous"),
    "A-SANR": (4, "#2cc4cf", 18, "Continuous"),
    "A-FURN": (2, "#ffd21f", 18, "Continuous"),
    "A-PLNT": (3, "#3be07f", 13, "Continuous"),
    "A-VOID": (4, "#35e0e6", 25, "KHUAT"),
    "A-FLOR": (8, "#5f6d7c", 9, "Continuous"),
    "A-TEXT": (7, "#f4f7fa", 18, "Continuous"),
    "A-DIMS": (9, "#b9c4d0", 13, "Continuous"),
    "A-ELEV": (7, "#f4f7fa", 30, "Continuous"),
    "A-LOUV": (30, "#ff9a3c", 13, "Continuous"),
    "A-SECT": (7, "#ffffff", 60, "Continuous"),
    "A-BEYD": (9, "#8fa0b2", 13, "Continuous"),
    "A-HATC": (8, "#64748b", 9, "Continuous"),
    "A-DETL": (7, "#f4f7fa", 35, "Continuous"),
    "A-INSU": (2, "#ffd21f", 13, "Continuous"),
    "A-TABL": (4, "#35e0e6", 18, "Continuous"),
    "A-MODL": (7, "#dfe7ef", 9, "Continuous"),
    "A-SHET": (7, "#aebccb", 50, "Continuous"),
    "S-FRAM": (140, "#6fb4ff", 50, "Continuous"),      # cột, kèo thép
    "S-PURL": (4, "#35e0e6", 18, "Continuous"),      # xà gồ, dầm tường
    "S-BRAC": (6, "#e07bff", 25, "Continuous"),      # giằng, ty giằng
    "S-FNDN": (8, "#8fa0b2", 35, "KHUAT"),           # móng, bu lông neo
    "A-NEN": (8, "#4b5866", 9, "Continuous"),        # nền kiến trúc mờ dưới bản vẽ hệ thống
    "F-DETC": (1, "#ff5a5a", 25, "Continuous"),      # thiết bị báo cháy
    "F-WIRE": (1, "#ff8f8f", 13, "KHUAT"),           # dây báo cháy
    "F-SPRK": (140, "#5aa9ff", 25, "Continuous"),      # đầu phun
    "F-PIPE": (150, "#3d8bff", 50, "Continuous"),      # ống nước chữa cháy
    "F-HYDR": (1, "#ff4d6d", 35, "Continuous"),      # họng, trụ, họng tiếp nước
    "F-PUMP": (4, "#35e0e6", 35, "Continuous"),      # trạm bơm, bể, van
    "F-GASS": (30, "#ff9a3c", 35, "Continuous"),     # khí, bọt, sol-khí
    "F-FOAM": (30, "#ffb35a", 35, "Continuous"),     # bọt: ống dung dịch, buồng bọt, lăng bọt
    "F-COOL": (4, "#35e0e6", 35, "Continuous"),      # phun sương, drencher, làm mát bồn
    "F-GDET": (2, "#ffe14d", 25, "Continuous"),      # đầu báo nồng độ khí, báo lửa ngoài trời
    "F-HAZA": (6, "#e07bff", 25, "KHUAT"),           # vùng nguy hiểm nổ, vòng bức xạ nhiệt
    "F-EXTG": (1, "#ff3b3b", 25, "Continuous"),      # bình, phương tiện ban đầu
    "F-SMOK": (6, "#e07bff", 35, "Continuous"),      # hút khói, tăng áp
    "F-EGRS": (3, "#3be07f", 25, "Continuous"),      # đèn chỉ dẫn, chiếu sáng sự cố, loa
    "F-PATH": (3, "#7dffb0", 35, "KHUAT"),           # đường thoát nạn
    "F-COMP": (1, "#ff3b3b", 70, "Continuous"),      # bộ phận ngăn cháy
    "F-ELEC": (2, "#ffd21f", 25, "Continuous"),      # điện cho PCCC
    "F-ZONE": (8, "#7c8da0", 9, "KHUAT"),            # vùng, bán kính bảo vệ
    "F-TEXT": (7, "#f4f7fa", 18, "Continuous"),
    "F-DIMS": (9, "#b9c4d0", 13, "Continuous"),
    "F-TABL": (4, "#35e0e6", 18, "Continuous"),
}
LOP_VAT = {"A-FURN", "A-PLNT", "A-SANR"}  # vật đặt trên sàn: kiểm va chạm


def rong_chu(t, cao):
    """Bề rộng gần đúng của chữ Arial."""
    w = 0
    for c in str(t):
        w += .37 if c in "iljI.,:;'|!ìíĩỉị" else .39 if c == " " else .95 if c.isupper() else .78 if c.isdigit() else .7
    return w * cao


C30, S30 = math.cos(math.radians(30)), .5


def chieu(p, z):
    """Trục đo nhìn từ phía Tây Nam, trên cao."""
    return (p[0] - p[1]) * C30, (p[0] + p[1]) * S30 + z


class LoiKhung(ValueError):
    pass


class Khung:
    def __init__(self, goc):
        self.goc = os.path.abspath(goc)
        with open(os.path.join(self.goc, "khung.json"), encoding="utf-8") as f:
            d = json.load(f)
        self.nen = None  # khung của bản kiến trúc làm nền
        if "ke_thua" in d:  # đường dẫn tới thư mục bản vẽ kiến trúc: lấy mọi khóa chưa khai
            self.nen = Khung(os.path.join(self.goc, d["ke_thua"]))
            d = {**self.nen.d, **d}
        self.d = d
        self.ty_le = d.get("ty_le", 100)
        self.truc_x = [(str(a), float(b)) for a, b in d.get("truc", {}).get("x", [])]
        self.truc_y = [(str(a), float(b)) for a, b in d.get("truc", {}).get("y", [])]
        self.hinh = d["hinh"]
        self.doi = {a["ma"]: a for a in d["doi"]}
        self.tang = {}
        for t in d.get("tang", []):  # "nhu": lấy các khóa còn thiếu từ một tầng đã khai trước đó
            if "nhu" in t:
                t = {**self.tang[t["nhu"]], **t}
            self.tang[t["ma"]] = t
        self.mai = d.get("mai", {})
        # công trình công nghiệp: bồn, tháp, máy, đê, đường. Tròn: tam + D; chữ nhật, đa giác: bien
        self.thiet_bi = {t["ma"]: {**t, "hinh": Point(t["tam"]).buffer(t["D"] / 2, 48) if "D" in t and "tam" in t else Polygon(t["bien"])}
                         for t in d.get("thiet_bi", [])}
        self._nho = {}

    # ---- mặt bằng
    def cot(self):
        """[(tên, Polygon)] cột tại giao trục, trừ các cột trong cot.bo."""
        c = self.d.get("cot")
        if not c:
            return []
        r, s = c["rong"] / 2, c["cao"] / 2
        return [(f"{nx}-{ny}", box(x - r, y - s, x + r, y + s))
                for nx, x in self.truc_x for ny, y in self.truc_y
                if f"{nx}-{ny}" not in c.get("bo", [])]

    def tuong(self, tang, ma):
        for w in self.tang[tang]["tuong"]:
            if w["ma"] == ma:
                return w
        raise LoiKhung(f"tầng {tang} không có tường {ma}")

    def cua(self, tang):
        """Mỗi cửa kèm: a, b (hai má, trên tim tường), u (dọc tường), n (pháp tuyến trái), day."""
        kq = []
        for c in self.tang[tang].get("cua", []):
            w = self.tuong(tang, c["tuong"])
            (x0, y0), (x1, y1) = w["tu"], w["den"]
            L = math.hypot(x1 - x0, y1 - y0)
            u = ((x1 - x0) / L, (y1 - y0) / L)
            s = c["cach"]
            if s < 0 or s + c["rong"] > L + 1:
                raise LoiKhung(f"{tang}: cửa {c['ma']} vượt ra ngoài tường {w['ma']}")
            kq.append({"be": 0, "canh": 1, "ban_le": "dau", "phia": "trai", **c,
                       "a": (x0 + u[0] * s, y0 + u[1] * s),
                       "b": (x0 + u[0] * (s + c["rong"]), y0 + u[1] * (s + c["rong"])),
                       "u": u, "n": (-u[1], u[0]), "day": w["day"]})
        return kq

    @staticmethod
    def _o(c, du=0):
        """Ô trống của cửa xuyên tường, nới mỗi mặt `du`."""
        r = c["day"] / 2 + du
        nx, ny = c["n"]
        (ax, ay), (bx, by) = c["a"], c["b"]
        return Polygon([(ax + nx * r, ay + ny * r), (bx + nx * r, by + ny * r),
                        (bx - nx * r, by - ny * r), (ax - nx * r, ay - ny * r)])

    def _tuong_dac(self, tang):
        return unary_union([LineString([w["tu"], w["den"]]).buffer(w["day"] / 2, cap_style="square")
                            for w in self.tang[tang]["tuong"]])

    def tuong_lien(self, tang):
        """Hình tường đã nối góc, trừ cột và lỗ cửa: đường bao để vẽ."""
        if ("t", tang) not in self._nho:
            t = self._tuong_dac(tang)
            tru = [p for _, p in self.cot()] + [self._o(c, 5) for c in self.cua(tang)]
            self._nho["t", tang] = t.difference(unary_union(tru)) if tru else t
        return self._nho["t", tang]

    def o_trong(self, tang):
        kq = []
        for v in self.tang[tang].get("trong", []):
            kq.append(Point(v["tam"]).buffer(v["r"], 48) if "tam" in v else Polygon(v["bien"]))
        return kq

    def quet_cua(self, tang):
        """Vùng cánh cửa quét và lối qua cửa: không đặt vật vào đây."""
        kq = []
        for c in self.cua(tang):
            if c["loai"] not in ("di", "trong"):
                continue
            r = c["rong"] / c["canh"] if c["loai"] == "di" else 600
            kq.append(self._o(c, max(r, 600)))
        return kq

    def phong(self, tang):
        """Mỗi phòng kèm: long (hình lọt lòng tường), dt (m2, lọt lòng), nhan (tâm nhãn), o_nhan (ô giữ chỗ cho nhãn)."""
        kq = []
        for p in self.tang[tang].get("phong", []):
            g = Polygon(p["bien"]).difference(unary_union([self._tuong_dac(tang)] + [q for _, q in self.cot()]))
            x, y = p.get("nhan") or g.representative_point().coords[0]
            w, h = max(rong_chu(p["ten"], 2.5), rong_chu("000.0 m²", 2)) * self.ty_le / 2, 4.2 * self.ty_le
            kq.append({**p, "long": g, "dt": g.area / 1e6, "nhan": (x, y), "o_nhan": box(x - w, y - h, x + w, y + h)})
        return kq

    def vung_cam(self, tang):
        """[(tên, hình)] chỗ không được đặt nội thất."""
        kq = [("tường", self.tuong_lien(tang))] + [(f"cột {n}", p) for n, p in self.cot()]
        kq += [("lối cửa " + c["ma"], q) for c, q in zip(
            [c for c in self.cua(tang) if c["loai"] in ("di", "trong")], self.quet_cua(tang))]
        kq += [("ô trống", p) for p in self.o_trong(tang)]
        kq += [(v["ma"], Polygon(v["bien"])) for v in self.tang[tang].get("co_dinh", [])]
        kq += [("nhãn phòng " + p["ma"], p["o_nhan"]) for p in self.phong(tang)]
        return kq

    def bien(self, tang=None):
        """(x0, y0, x1, y1) theo tim tường."""
        ts = [tang] if tang else list(self.tang)
        ps = [p for t in ts for w in self.tang[t]["tuong"] for p in (w["tu"], w["den"])]
        ps = ps or [p for t in self.thiet_bi.values() for p in t["hinh"].exterior.coords]
        return (min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps))

    # ---- mặt đứng, mặt cắt: u là phương ngang của hình, z là cao độ
    def cao_mai(self):
        """Cao độ mặt mái bằng; mái dốc: cao độ đỉnh cột (diềm mái)."""
        t = max(self.tang.values(), key=lambda t: t["cot_san"])
        return t["cot_san"] + t["cao"]

    def z_mai(self, x, y):
        """Cao độ mặt dưới tấm lợp tại (x, y). Mái dốc khai {"dang": "doc", "song_song": "x"|"y", "noc": tọa độ nóc, "doc_pt": 10};
        bỏ "noc" là dốc một phía, thấp dần về phía tọa độ lớn."""
        z, m = self.cao_mai(), self.mai
        if m.get("dang") != "doc":
            return z
        i = 1 if m["song_song"] == "x" else 0  # phương ngang nóc
        b = self.bien()
        lo, hi, v, s = b[i], b[i + 2], (x, y)[i], m["doc_pt"] / 100
        if "noc" not in m:
            return z + (hi - v) * s
        cao = max(m["noc"] - lo, hi - m["noc"]) * s  # nóc lệch thì diềm phía ngắn cao hơn
        return z + cao - abs(v - m["noc"]) * s

    def cao_noc(self):
        """Cao độ điểm cao nhất của mái."""
        b, m = self.bien(), self.mai
        if m.get("dang") != "doc":
            return self.cao_mai()
        v = m.get("noc", b[1 if m["song_song"] == "x" else 0])
        return self.z_mai(v, v)

    def mat_dung(self, huong):
        """Cửa nhìn thấy trên mặt NAM|BAC|DONG|TAY: [{ma, loai, tang, u0, u1, z0, z1}].
        u: NAM = x, BAC = -x, DONG = y, TAY = -y. Chỉ đúng với nhà có mặt ngoài thẳng, song song trục."""
        truc, dau, cuc = {"NAM": (0, 1, 1), "BAC": (0, -1, 3), "DONG": (1, 1, 2), "TAY": (1, -1, 0)}[huong]
        kq = []
        for ma, t in self.tang.items():
            bien = self.bien(ma)[cuc]
            for c in self.cua(ma):
                if all(abs(p[1 - truc] - bien) < 1 for p in (c["a"], c["b"])):
                    u = sorted(dau * p[truc] for p in (c["a"], c["b"]))
                    z = t["cot_san"] + c["be"]
                    kq.append({"ma": c["ma"], "loai": c["loai"], "tang": ma,
                               "u0": u[0], "u1": u[1], "z0": z, "z1": z + c["cao"]})
        return kq

    def mat_cat(self, truc, tai, nhin=1):
        """Cắt bởi mặt x=tai (truc='x') hoặc y=tai (truc='y').
        u = tọa độ còn lại, đổi dấu nếu nhin=-1. Trả {'tuong','cua','cot','san'}: hình chữ nhật u0,u1,z0,z1
        của phần bị cắt. 'san' đã trừ ô trống của tầng đó."""
        far = 1e7
        g = LineString([(tai, -far), (tai, far)] if truc == "x" else [(-far, tai), (far, tai)])
        i = 1 if truc == "x" else 0

        def khoang(hinh):
            r = hinh.intersection(g)
            for m in getattr(r, "geoms", [r]):
                if not m.is_empty and m.length > 1:
                    q = sorted(nhin * p[i] for p in m.coords)
                    yield q[0], q[-1]
        kq = {"tuong": [], "cua": [], "cot": [], "san": []}

        def them(loai, ma, tang, u, z0, z1):
            if z1 - z0 > 1:
                kq[loai].append({"ma": ma, "tang": tang, "u0": u[0], "u1": u[1], "z0": z0, "z1": z1})
        for ma, t in self.tang.items():
            z, day = t["cot_san"], t.get("san_day", 150)
            tran = z + t["cao"] - day
            for u in khoang(self.tuong_lien(ma)):
                them("tuong", "", ma, u, z, tran)
            for n, p in self.cot():
                for u in khoang(p):
                    them("cot", n, ma, u, z, tran)
            for c in self.cua(ma):
                for u in khoang(self._o(c)):
                    them("tuong", c["ma"], ma, u, z, z + c["be"])
                    them("cua", c["ma"], ma, u, z + c["be"], z + c["be"] + c["cao"])
                    them("tuong", c["ma"], ma, u, z + c["be"] + c["cao"], tran)
            nha = san = box(*self._tuong_dac(ma).bounds)  # sàn và mái ra đến mặt ngoài tường
            for v in self.o_trong(ma):
                san = san.difference(v)
            for u in khoang(san):
                them("san", ma, ma, u, z - day, z)
        zm = self.cao_mai()
        if self.mai.get("dang") == "doc":  # mái dốc không có tấm phẳng: người vẽ lấy k.z_mai()
            return kq
        mai = nha
        for v in self.mai.get("trong", []):
            mai = mai.difference(Point(v["tam"]).buffer(v["r"], 48) if "tam" in v else Polygon(v["bien"]))
        for u in khoang(mai):
            them("san", "MÁI", "MÁI", u, zm - self.mai.get("day", 150), zm)
        return kq

    # ---- bố cục hình và phân công
    def nhin(self, h):
        """Khung của hình h trên bản vẽ (tọa độ thật của file DXF)."""
        v = self.hinh[h]
        k, (gx, gy), (x0, y0, x1, y1) = v.get("phong_to", 1), v["goc"], v["khung_nhin"]
        return gx + x0 * k, gy + y0 * k, gx + x1 * k, gy + y1 * k

    def kiem(self):
        """Danh sách lỗi của khung.json. Rỗng thì mới giao việc."""
        loi = []
        if self.mai.get("dang") == "doc":
            m = self.mai
            if m.get("song_song") not in ("x", "y") or not 0 < m.get("doc_pt", 0) < 100:
                return ["mái dốc cần song_song 'x' hoặc 'y' và doc_pt từ 0 đến 100"]
            i = 1 if m["song_song"] == "x" else 0
            if "noc" in m and not self.bien()[i] < m["noc"] < self.bien()[i + 2]:
                loi.append("nóc mái nằm ngoài nhà")

        def thu(f, *a):
            try:
                return f(*a)
            except (LoiKhung, KeyError, ZeroDivisionError) as e:
                loi.append(f"{f.__name__}{a}: {e!r}")
        for ma, t in self.tang.items():
            cs = thu(self.cua, ma) or []
            for i, c in enumerate(cs):
                for n, p in self.cot():
                    if self._o(c).intersection(p).area > 100:
                        loi.append(f"{ma}: cửa {c['ma']} đè cột {n}")
                for w in t["tuong"]:
                    if w["ma"] != c["tuong"] and self._o(c).intersection(
                            LineString([w["tu"], w["den"]]).buffer(w["day"] / 2)).area > 1000:
                        loi.append(f"{ma}: tường {w['ma']} cắt ngang cửa {c['ma']} trên {c['tuong']}")
                for e in cs[i + 1:]:
                    if self._o(c).intersection(self._o(e)).area > 100:
                        loi.append(f"{ma}: cửa {c['ma']} đè cửa {e['ma']}")
                if c["be"] + c["cao"] > t["cao"] - t.get("san_day", 150):
                    loi.append(f"{ma}: cửa {c['ma']} cao quá trần")
            ps = [(p["ma"], Polygon(p["bien"])) for p in t.get("phong", [])]
            for i, (m, p) in enumerate(ps):
                if not p.is_valid:
                    loi.append(f"{ma}: biên phòng {m} tự cắt")
                    continue
                for m2, p2 in ps[i + 1:]:
                    if p2.is_valid and p.intersection(p2).area > 1e4:
                        loi.append(f"{ma}: phòng {m} chồng phòng {m2}")
            if not loi:
                for p in self.phong(ma):
                    vuong = [self.tuong_lien(ma), *[q for _, q in self.cot()], *[Polygon(v["bien"]) for v in t.get("co_dinh", [])]]
                    if p["o_nhan"].intersection(unary_union(vuong)).area > 100:
                        loi.append(f"{ma}: nhãn phòng {p['ma']} đè tường, cột hoặc vật cố định, dời 'nhan'")
        for h, v in self.hinh.items():
            if "nen" in v and (not self.nen or v["nen"] not in self.nen.hinh):
                loi.append(f"hình {h}: không có nền {v['nen']} trong bản kế thừa")
        ho = [(h, box(*self.nhin(h))) for h in self.hinh]
        for i, (h, p) in enumerate(ho):
            for h2, p2 in ho[i + 1:]:
                # khung tên bao quanh cả tờ nên được phép chồng
                if "khung-ten" not in (self.hinh[h]["loai"], self.hinh[h2]["loai"]) and p.intersection(p2).area > 1:
                    loi.append(f"hình {h} chồng hình {h2}")
        giao = []
        if len(self.doi) != len(self.d["doi"]):
            loi.append("có mã AI trùng nhau trong 'doi'")
        for ma, a in self.doi.items():
            for g in a["giao"]:
                if g["hinh"] not in self.hinh:
                    loi.append(f"{ma}: không có hình {g['hinh']}")
                    continue
                for l in g["lop"]:
                    if l not in LOP:
                        loi.append(f"{ma}: không có lớp {l}")
                giao.append((ma, g["hinh"], set(g["lop"]), g.get("vung") or self.hinh[g["hinh"]]["khung_nhin"]))
        for i, (m, h, l, v) in enumerate(giao):
            for m2, h2, l2, v2 in giao[i + 1:]:
                if m != m2 and h == h2 and l & l2 and box(*v).intersection(box(*v2)).area > 1:
                    loi.append(f"{m} và {m2} cùng giữ {h} lớp {', '.join(sorted(l & l2))} ở vùng chồng nhau")
        for h in self.hinh:
            if not any(g[1] == h for g in giao):
                loi.append(f"hình {h} chưa giao cho ai")
        return loi
