"""Bút vẽ của một agent. Script DIR/ve/AI-xx.py nhận sẵn hai biến: b (But) và k (Khung).
Vẽ sai lớp, sai hình hoặc ra ngoài vùng được giao là báo lỗi ngay, không ghi gì."""
import json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
from khung import chieu, rong_chu

# Khối dùng chung: tâm tại (0,0), mặt trước quay về -y. Mỗi phần: ("n", điểm, kín) hoặc ("c", tâm, bán kính)
def _hcn(x0, y0, x1, y1):
    return ("n", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], True)


def _ghe(x, y, quay=1):
    """Ghế 450; quay=1: lưng ghế phía +y."""
    return [_hcn(x - 225, y - 225, x + 225, y + 225), ("n", [(x - 225, y + quay * 165), (x + 225, y + quay * 165)], False)]


def _vong(n, r, xoay=0.0):
    """n ghế vuông quanh tâm, quay mặt vào tâm."""
    kq = []
    for i in range(n):
        a = xoay + 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        kq.append(("n", [(c * (r + dr) - s * t, s * (r + dr) + c * t)
                         for dr, t in ((-200, -200), (200, -200), (200, 200), (-200, 200))], True))
    return kq


def _la(n, r):
    return [("n", [(0, 0), (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n))], False) for i in range(n)]


KHOI = {
    "ban-doc-6": [_hcn(-1200, -500, 1200, 500), ("n", [(-1200, 0), (1200, 0)], False)]
                 + [q for x in (-800, 0, 800) for q in _ghe(x, 750) + _ghe(x, -750, -1)],
    "ban-tron-6": [("c", (0, 0), 600)] + _vong(6, 900),
    "ban-tron-4": [("c", (0, 0), 450)] + _vong(4, 750),
    "ban-hop-10": [_hcn(-2000, -600, 2000, 600)] + [q for x in (-1500, -500, 500, 1500) for q in _ghe(x, 850) + _ghe(x, -850, -1)]
                  + [_hcn(-2475, -225, -2025, 225), _hcn(2025, -225, 2475, 225)],
    "ban-may": [_hcn(-600, -300, 600, 300), _hcn(-250, 50, 250, 200)] + _ghe(0, -550, -1),
    "quay": [_hcn(-1800, -350, 1800, 350), ("n", [(-1800, 100), (1800, 100)], False)] + _ghe(-800, 650) + _ghe(800, 650),
    "ke-doi": [_hcn(-2700, -300, 2700, 300), ("n", [(-2700, 0), (2700, 0)], False)]
              + [("n", [(x, -300), (x, 300)], False) for x in (-1800, -900, 0, 900, 1800)],
    "ke-tuong": [_hcn(-900, -175, 900, 175), ("n", [(0, -175), (0, 175)], False)],
    "sofa-3": [_hcn(-1050, -425, 1050, 425), _hcn(-850, -425, 850, 225), ("n", [(-283, -425), (-283, 225)], False),
               ("n", [(283, -425), (283, 225)], False)],
    "sofa-1": [_hcn(-425, -425, 425, 425), _hcn(-250, -425, 250, 225)],
    "ban-tra": [_hcn(-600, -300, 600, 300), _hcn(-520, -220, 520, 220)],
    "giuong-doi": [_hcn(-900, -1000, 900, 1000), _hcn(-800, 550, -100, 900), _hcn(100, 550, 800, 900), ("n", [(-900, 400), (900, 400)], False)],
    "tu-ao": [_hcn(-900, -300, 900, 300), ("n", [(-900, -300), (900, 300)], False), ("n", [(-900, 300), (900, -300)], False)],
    "cay": [("c", (0, 0), 350), ("c", (0, 0), 120)] + _la(10, 350),
    "cay-lon": [("c", (0, 0), 1100), ("c", (0, 0), 700), ("c", (0, 0), 250)] + _la(16, 1100),
    "xi": [_hcn(-200, 150, 200, 350), ("n", [(190 * math.cos(math.pi * i / 12), -80 + 260 * math.sin(math.pi * i / 12)) for i in range(24)], True)],
    "tieu": [_hcn(-190, 60, 190, 180), ("n", [(-160, 60), (-130, -150), (0, -180), (130, -150), (160, 60)], False)],
    "chau": [_hcn(-300, -250, 300, 250), ("c", (0, -20), 170)],
}


def _o(r, them=()):
    return [_hcn(-r, -r, r, r), *them]


def _n(*d, kin=False):
    return ("n", list(d), kin)


# Ký hiệu PCCC, cỡ cho bản 1:100 (5 mm trên giấy). Hình tỷ lệ khác thì dùng ty_le=.
KHOI.update({
    "bc-khoi": _o(250, [_n((-150, -150), (-60, 90), (60, -90), (150, 150))]),
    "bc-nhiet": _o(250, [_n((-130, 130), (130, 130)), _n((0, 130), (0, -150))]),
    "bc-tia": _o(250, [_n((-170, 0), (170, 0)), _n((70, 80), (170, 0), (70, -80))]),
    "bc-nut": _o(250, [("c", (0, 0), 130), ("c", (0, 0), 50)]),
    "bc-chuong": [("c", (0, 0), 250), _n((-170, -60), (170, -60)), _n((-120, -60), (-90, 110), (90, 110), (120, -60))],
    "bc-den": [("c", (0, 0), 250), _n((-177, -177), (177, 177)), _n((-177, 177), (177, -177))],
    "bc-modun": [_hcn(-250, -150, 250, 150), _n((-250, -150), (250, 150))],
    "bc-tu": [_hcn(-500, -250, 500, 250), _n((-500, -250), (500, 250)), _hcn(-400, -150, 400, 150)],
    "loa": [_hcn(-250, -120, -60, 120), _n((-60, -120), (200, -250), (200, 250), (-60, 120))],
    "dau-phun": [("c", (0, 0), 150), _n((-230, 0), (230, 0)), _n((0, -230), (0, 230))],
    "dau-phun-tuong": [("c", (0, 0), 150), _n((-230, 0), (230, 0)), _n((-120, -260), (0, -150), (120, -260))],
    "hong-nuoc": [_hcn(-350, -125, 350, 125), _n((-350, -125), (350, 125)), _n((-350, 125), (350, -125))],
    "tru-nuoc": [("c", (0, 0), 300), _n((0, 300), (-260, -150), (260, -150), kin=True)],
    "hong-tiep": [_hcn(-350, -150, 350, 150), ("c", (-170, 0), 110), ("c", (170, 0), 110)],
    "bom": [("c", (0, 0), 300), _n((-210, 210), (300, 0), (-210, -210))],
    "van-chan": [_n((-200, -120), (200, 120), (200, -120), (-200, 120), kin=True)],
    "van-1-chieu": [_n((-200, -120), (200, 120), (200, -120), (-200, 120), kin=True), _n((-200, 190), (200, 190), (120, 240))],
    "van-dien": [_n((-200, -120), (200, 120), (200, -120), (-200, 120), kin=True), _n((0, 0), (0, 200)), _hcn(-90, 200, 90, 330)],
    "cong-tac-dong": [("c", (0, 0), 180), _n((-90, 60), (90, 60)), _n((0, 60), (0, -90))],
    "ap-ke": [("c", (0, 120), 120), _n((0, 0), (0, -120)), _n((0, 120), (70, 190))],
    "binh-bot": [_n((-200, -170), (200, -170), (0, 210), kin=True)],
    "binh-khi": [_n((-200, -170), (200, -170), (0, 210), kin=True), _n((-95, 20), (95, 20))],
    "binh-xe": [_n((-250, -170), (250, -170), (0, 250), kin=True), ("c", (-120, -260), 80), ("c", (120, -260), 80)],
    "dung-cu": [_hcn(-250, -200, 250, 200), _n((-150, -110), (150, 110)), _n((40, 130), (170, 60))],
    "mat-na": [("c", (0, 0), 220), ("c", (-80, 40), 50), ("c", (80, 40), 50), _n((-70, -90), (70, -90))],
    "den-exit": [_hcn(-350, -130, 350, 130), _n((-230, 0), (230, 0)), _n((120, 70), (230, 0), (120, -70))],
    "den-su-co": [_hcn(-250, -90, 250, 90), ("c", (-130, 0), 70), ("c", (130, 0), 70)],
    "mui-ten": [_n((-400, 0), (400, 0)), _n((220, 110), (400, 0), (220, -110))],
    "mieng-hut": _o(250, [_n((-250, -250), (250, 250)), _n((-250, 250), (250, -250))]),
    "mieng-cap": _o(250, [_n((-250, -250), (250, 250))]),
    "quat": [("c", (0, 0), 350), _n((0, 0), (160, 280)), _n((0, 0), (160, -280)), _n((0, 0), (-330, 0))],
    "van-ngan-chay": [_hcn(-250, -150, 250, 150), _n((-250, 0), (250, 0)), ("c", (0, 0), 90)],
    "cum-binh-khi": [_hcn(-450, -200, 450, 200), ("c", (-270, 0), 130), ("c", (0, 0), 130), ("c", (270, 0), 130)],
    "dau-phun-khi": [("c", (0, 0), 150), _n((-150, 0), (0, 150), (150, 0), (0, -150), kin=True)],
    "van-tran": [_n((-200, -120), (200, 120), (200, -120), (-200, 120), kin=True), ("c", (0, 230), 110), _n((0, 0), (0, 120))],
    "dau-ho": [("c", (0, 0), 150), _n((-150, 0), (150, 0)), _n((-110, -250), (0, -150), (110, -250)), _n((0, -150), (0, -270))],
    "dau-phun-suong": [("c", (0, 0), 130), _n((0, -130), (-170, -330)), _n((0, -130), (0, -350)), _n((0, -130), (170, -330))],
    "lang-gia": [("c", (0, 0), 260), _n((0, 0), (0, 520)), _n((-90, 380), (0, 520), (90, 380))],
    "lang-bot": [("c", (0, 0), 260), ("c", (0, 0), 130), _n((0, 130), (0, 520)), _n((-90, 380), (0, 520), (90, 380))],
    "buong-bot": [_hcn(-200, -130, 200, 130), _n((-200, -130), (0, 130), (200, -130))],
    "bon-bot": [_hcn(-500, -250, 500, 250), _n((-500, -80), (-250, 40), (0, -80), (250, 40), (500, -80))],
    "tron-bot": [_n((-250, -150), (0, 0), (-250, 150), kin=True), _n((250, -150), (0, 0), (250, 150), kin=True), ("c", (0, 0), 90)],
    "tru-noi": [("c", (0, 0), 300), _n((0, 300), (-260, -150), (260, -150), kin=True), _n((-420, 0), (-300, 0)), _n((300, 0), (420, 0))],
    "bc-khi": _o(250, [("c", (0, 0), 150), _n((-60, 0), (60, 0)), _n((0, -60), (0, 60))]),
    "bc-lua": _o(250, [_n((0, 170), (-110, -40), (0, -150), (110, -40), kin=True)]),
    "bc-day": [_hcn(-250, -90, 250, 90), _n((-250, 0), (-150, 60), (-50, -60), (50, 60), (150, -60), (250, 0))],
    "van-esd": [_n((-220, -130), (220, 130), (220, -130), (-220, 130), kin=True), _hcn(-130, 130, 130, 370), _n((-130, 130), (130, 370))],
    "coi-gio": [_n((0, -250), (0, 250)), _n((0, 250), (330, 180), (330, 90), (0, 40))],
    "loa-tran": [("c", (0, 0), 250), ("c", (0, 0), 150), ("c", (0, 0), 50)],
    "loa-coi": [_n((-100, -80), (250, -230), (250, 230), (-100, 80), kin=True), _hcn(-230, -80, -100, 80)],
    "van-xa-ap": [_hcn(-300, -200, 300, 200), _n((-300, -100), (300, -100)), _n((-300, 0), (300, 0)), _n((-300, 100), (300, 100))],
    "tu-dien": [_hcn(-400, -200, 400, 200), _n((60, 150), (-60, 10), (60, 10), (-60, -150))],
    "may-phat": [_hcn(-500, -300, 500, 300), ("c", (0, 0), 200), _n((-110, 0), (-50, 80), (50, -80), (110, 0))],
})


def _tim(k, h):
    v = k.hinh[h]
    return v["goc"][0], v["goc"][1], v.get("phong_to", 1)


class But:
    """Mở một hình bằng b.hinh("MB-T1") rồi vẽ trên đối tượng trả về."""
    def __init__(self, k, ma):
        if ma not in k.doi:
            raise SystemExit(f"khung.json không có {ma} trong 'doi'")
        self.k, self.ma, self.viec, self.net, self.khoi_moi, self.ho_so = k, ma, k.doi[ma], [], {}, []

    def hinh(self, ma):
        return Hinh(self, ma)

    def tao_khoi(self, ten, phan):
        """Khối riêng của agent này, dùng qua h.khoi(ten, ...). phan: như KHOI trong but.py."""
        if ten in KHOI:
            raise ValueError(f"khối {ten} đã có sẵn")
        self.khoi_moi[f"{self.ma}-{ten}"] = [list(p) for p in phan]

    def khai(self, he, yeu_cau, thong_so=None, giao=None, can_quyet=None):
        """Khai một hệ thống PCCC để máy kiểm chéo với các hệ khác. Xem to-doi-pccc/references/khai.md."""
        if any(x["he"] == he for x in self.ho_so):
            raise ValueError(f"hệ {he} đã khai")
        self.ho_so.append({"he": he, "yeu_cau": list(yeu_cau), "thong_so": thong_so or {}, "giao": giao or {}, "can_quyet": can_quyet or []})

    def luu(self):
        d = os.path.join(self.k.goc, "phan")
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, self.ma + ".json")
        with open(p + ".tam", "w", encoding="utf-8") as f:
            json.dump({"ai": self.ma, "khoi": self.khoi_moi, "net": self.net, "khai": self.ho_so}, f, ensure_ascii=False)
        os.replace(p + ".tam", p)
        return p


class Hinh:
    """Tọa độ là tọa độ riêng của hình (mặt bằng: tọa độ nhà; mặt đứng, mặt cắt: u, z; mm thật)."""
    def __init__(self, b, ma):
        self.b, self.k, self.ma, self.v = b, b.k, ma, b.k.hinh[ma]
        self.giao = [g for g in b.viec["giao"] if g["hinh"] == ma]
        if not self.giao:
            raise ValueError(f"{b.ma} không được giao hình {ma}")
        self.gx, self.gy, self.phong_to = _tim(b.k, ma)

    def mm(self, v):
        """v mm trên giấy → đơn vị của hình."""
        return v * self.k.ty_le / self.phong_to

    def _w(self, p):
        return [round(self.gx + p[0] * self.phong_to, 2), round(self.gy + p[1] * self.phong_to, 2)]

    def _ghi(self, lop, bao, **o):
        """bao: các điểm bao của nét, để kiểm vùng."""
        co = [g for g in self.giao if lop in g["lop"]]
        if not co:
            raise ValueError(f"{self.b.ma} không giữ lớp {lop} ở {self.ma}; được giao: {[g['lop'] for g in self.giao]}")
        if bao:
            x0, y0 = min(p[0] for p in bao), min(p[1] for p in bao)
            x1, y1 = max(p[0] for p in bao), max(p[1] for p in bao)
            vs = [g.get("vung") or self.v["khung_nhin"] for g in co]
            if not any(v[0] - 1 <= x0 and v[1] - 1 <= y0 and x1 <= v[2] + 1 and y1 <= v[3] + 1 for v in vs):
                raise ValueError(f"{self.b.ma}: nét {o['k']} ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}) lớp {lop} "
                                 f"ra ngoài vùng {vs} của {self.ma}")
        self.b.net.append({"h": self.ma, "l": lop, **o})

    # ---- nét cơ bản
    def net(self, lop, *diem, kin=False, che=None):
        """che: hình shapely (hoặc danh sách) nằm phía trước; đoạn bị che không vẽ."""
        if len(diem) == 1:
            diem = diem[0]
        if che:
            con = LineString([*diem, diem[0]] if kin else diem).difference(unary_union(che))
            for g in getattr(con, "geoms", [con]):
                if g.length > 1:
                    self.net(lop, list(g.coords))
            return
        self._ghi(lop, diem, k="net", p=[self._w(p) for p in diem], kin=bool(kin))

    def ong(self, lop, diem, dn, kin=False):
        """Tuyến ống, máng, cáp có cỡ ghi kèm ("DN100", "600x300", "2x1,5"): như net(), thêm dữ liệu cho bảng khối lượng."""
        self._ghi(lop, diem, k="net", p=[self._w(p) for p in diem], kin=bool(kin), dn=str(dn))

    def hcn(self, lop, x0, y0, x1, y1):
        self.net(lop, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], kin=True)

    def tron(self, lop, tam, r):
        x, y = tam
        self._ghi(lop, [(x - r, y - r), (x + r, y + r)], k="tron", c=self._w(tam), r=r * self.phong_to)

    def cung(self, lop, tam, r, a0, a1):
        """Cung ngược chiều kim đồng hồ từ góc a0 đến a1 (độ)."""
        while a1 <= a0:
            a1 += 360
        ps = [(tam[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / 24)),
               tam[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / 24))) for i in range(25)]
        self._ghi(lop, ps, k="cung", c=self._w(tam), r=r * self.phong_to, a=[a0, a1])

    def da_giac(self, lop, hinh):
        """Vẽ đường bao một hình shapely, gồm cả lỗ."""
        for g in getattr(hinh, "geoms", [hinh]):
            if g.is_empty:
                continue
            for v in [g.exterior, *g.interiors]:
                self.net(lop, list(v.coords)[:-1], kin=True)

    def to(self, lop, diem, mau="ANSI31", rgb=None):
        """Tô một vùng kín. mau: SOLID, ANSI31 (gạch chéo), ANSI37, AR-CONC, EARTH, DOTS. rgb '#rrggbb' chỉ cho SOLID."""
        self._ghi(lop, diem, k="to", p=[self._w(p) for p in diem], mau=mau, rgb=rgb)

    def chu(self, lop, p, t, cao=2.5, can="giua", goc=0):
        """cao: mm trên giấy. can: trai|giua|phai; điểm p nằm giữa chiều cao chữ."""
        if can not in ("trai", "giua", "phai"):
            raise ValueError("can phải là trai, giua hoặc phai")
        w, h = self.mm(rong_chu(t, cao)), self.mm(cao)
        x0 = {"trai": 0, "giua": -w / 2, "phai": -w}[can]
        c, s = math.cos(math.radians(goc)), math.sin(math.radians(goc))
        bao = [(p[0] + c * x - s * y, p[1] + s * x + c * y) for x in (x0, x0 + w) for y in (-h / 2, h / 2)]
        self._ghi(lop, bao, k="chu", p=self._w(p), t=str(t), cao=cao * self.k.ty_le, can=can, goc=goc)

    def _khoi(self, ten):
        rieng = f"{self.b.ma}-{ten}"
        ten = rieng if rieng in self.b.khoi_moi else ten
        phan = self.b.khoi_moi.get(ten) or KHOI.get(ten)
        if not phan:
            raise ValueError(f"không có khối {ten}; có: {', '.join(KHOI)}")
        return ten, phan

    def vuong(self, ten, p, goc=0, ty_le=1.0, ho=0):
        """Tên những thứ khối sẽ đè lên nếu đặt tại p (rỗng là đặt được): vùng cấm của tầng và khối mình đã đặt
        trong hình này. ho: khoảng hở phải chừa quanh khối, mm."""
        g = Polygon(xoay(bao_khoi(self._khoi(ten)[1]), p, goc, ty_le)).buffer(ho, join_style="mitre")
        kq = [n for n, c in self.k.vung_cam(self.v["tang"]) if g.intersection(c).area > 100]
        for o in self.b.net:
            if o["h"] == self.ma and o["k"] == "khoi":
                q = [((x - self.gx) / self.phong_to, (y - self.gy) / self.phong_to)
                     for x, y in xoay(bao_khoi(self._khoi(o["ten"])[1]), o["p"], o["goc"], o["s"])]
                if g.intersection(Polygon(q)).area > 100:
                    kq.append(o["ten"])
        return kq

    def khoi(self, lop, ten, p, goc=0, ty_le=1.0, chu_thich=False):
        """chu_thich=True: ký hiệu trong bảng chú thích, không tính vào số lượng thiết bị."""
        ten, phan = self._khoi(ten)
        self._ghi(lop, xoay(bao_khoi(phan), p, goc, ty_le), k="khoi", ten=ten, p=self._w(p), goc=goc, s=ty_le * self.phong_to,
                  **({"ct": 1} if chu_thich else {}))

    # ---- kích thước: chuỗi liên tục, số ghi là số thật
    def kt_ngang(self, xs, y, moc, lop="A-DIMS"):
        """Chuỗi ngang qua các hoành độ xs, đường kích thước ở cao độ y, chân gióng từ moc."""
        self._kt(lop, [((a, moc), (b, moc), (a, y)) for a, b in zip(sorted(xs), sorted(xs)[1:])], 0)

    def kt_dung(self, ys, x, moc, lop="A-DIMS"):
        self._kt(lop, [((moc, a), (moc, b), (x, a)) for a, b in zip(sorted(ys), sorted(ys)[1:])], 90)

    def _kt(self, lop, ds, goc):
        for a, b, q in ds:
            if abs(a[0] - b[0]) + abs(a[1] - b[1]) < 1:
                continue
            self._ghi(lop, [a, b, q], k="kt", a=self._w(a), b=self._w(b), q=self._w(q), goc=goc, so=1 / self.phong_to)

    def cao_do(self, p, z, lop="A-DIMS", phia=1):
        """Ký hiệu cao độ tại p; z mm so với ±0.000. phia=-1: chữ quay về bên trái."""
        m, (x, y) = self.mm, p
        self.net(lop, [(x, y), (x - m(1.5), y + m(1.5)), (x + m(1.5), y + m(1.5))], kin=True)
        self.net(lop, [(x, y + m(1.5)), (x + phia * m(12), y + m(1.5))])
        t = "±0.000" if abs(z) < .5 else f"{z / 1000:+.3f}"
        self.chu(lop, (x + phia * m(6.5), y + m(3)), t, 2)

    def ten_hinh(self, p, ten=None, lop="A-TEXT"):
        """Tên hình, gạch chân đôi và tỷ lệ; p là giữa dòng chữ."""
        ten = ten or self.v["ten"]
        w, m = self.mm(rong_chu(ten, 4)) / 2, self.mm
        self.chu(lop, p, ten, 4)
        for d in (3.6, 4.4):
            self.net(lop, [(p[0] - w, p[1] - m(d)), (p[0] + w, p[1] - m(d))])
        if self.v["loai"] == "bang":
            return
        self.chu(lop, (p[0], p[1] - m(7)), "KHÔNG TỶ LỆ" if self.v["loai"] in ("3d", "so-do") else f"TL 1:{round(self.k.ty_le / self.phong_to, 1):g}", 2.5)

    def bang(self, lop, goc, cot, dong, cao=7, cao_chu=2.2, lop_chu="A-TEXT"):
        """Bảng, góc trên trái tại goc. cot: bề rộng cột (mm giấy); dong: các hàng chữ, hàng đầu là tiêu đề."""
        x, y = goc
        W, H = self.mm(sum(cot)), self.mm(cao)
        for i in range(len(dong) + 1):
            self.net(lop, [(x, y - i * H), (x + W, y - i * H)])
        xs = [x]
        for c in cot:
            xs.append(xs[-1] + self.mm(c))
        for q in xs:
            self.net(lop, [(q, y), (q, y - len(dong) * H)])
        for i, r in enumerate(dong):
            if len(r) != len(cot):
                raise ValueError(f"hàng {i} có {len(r)} ô, bảng có {len(cot)} cột")
            for j, t in enumerate(r):
                if rong_chu(t, cao_chu) > cot[j] - 1:
                    raise ValueError(f"ô '{t}' rộng {rong_chu(t, cao_chu):.0f} mm, cột chỉ {cot[j]} mm")
                if str(t):
                    self.chu(lop_chu, ((xs[j] + xs[j + 1]) / 2, y - (i + .5) * H), t, cao_chu)

    # ---- phần dựng sẵn từ khung
    def ve_cua(self, c, lop_di="A-DOOR", lop_so="A-GLAZ"):
        """Ký hiệu một cửa lấy từ k.cua(tầng)."""
        (ax, ay), (bx, by), (ux, uy), (nx, ny), r = c["a"], c["b"], c["u"], c["n"], c["day"] / 2
        P = lambda q, t: (q[0] + nx * t, q[1] + ny * t)
        if c["loai"] in ("so", "vach"):
            for t in (-r, 0, r) if c["loai"] == "so" else (-r / 3, r / 3):
                self.net(lop_so, [P((ax, ay), t), P((bx, by), t)])
            for q in ((ax, ay), (bx, by)):
                self.net(lop_so, [P(q, -r), P(q, r)])
        elif c["loai"] == "di":
            d = 1 if c["phia"] == "trai" else -1
            R = c["rong"] / c["canh"]
            le = [((ax, ay), 1), ((bx, by), -1)] if c["canh"] == 2 else \
                 [((ax, ay), 1)] if c["ban_le"] == "dau" else [((bx, by), -1)]
            for q, s in le:
                o = P(q, d * r)
                self.net(lop_di, [o, (o[0] + nx * d * R, o[1] + ny * d * R)])
                a, m = math.degrees(math.atan2(uy * s, ux * s)), math.degrees(math.atan2(ny * d, nx * d))
                self.cung(lop_di, o, R, *((a, m) if (m - a) % 360 < 180 else (m, a)))

    def dun(self, diem, z0, z1, rgb="#dfe7ef", lop="A-MODL"):
        """Khối đùn 3D trong hình loại '3d': đáy là đa giác điểm (x, y) lồi, từ cao z0 đến z1. Tọa độ nhà.
        z0, z1 là số, hoặc hàm phẳng (x, y) → z cho mặt dốc (kèo, xà gồ, tôn mái, ống theo dốc)."""
        if self.v["loai"] != "3d":
            raise ValueError("dun() chỉ dùng trong hình loại 3d")
        p = [[round(x, 1), round(y, 1)] for x, y in diem]
        if not (callable(z0) or callable(z1)):
            if z1 <= z0:
                raise ValueError("z1 phải lớn hơn z0")
            self._ghi(lop, [], k="dun", p=p, z=[z0, z1], rgb=rgb)
            return
        zz = [[round(f(x, y) if callable(f) else f, 1) for x, y in p] for f in (z0, z1)]
        giua = [((a[0] + c[0]) / 2, (a[1] + c[1]) / 2) for i, a in enumerate(p) for c in p[i + 1:]]  # vắt qua nóc: góc bằng nhau mà giữa vồng
        for f, z in zip((z0, z1), zz):
            if not phang(p + giua, z + [f(*q) if callable(f) else f for q in giua]):
                raise ValueError("mặt dốc không phẳng trên đáy này: chia khối tại nóc mái")
        if any(b <= a for a, b in zip(*zz)):
            raise ValueError("z1 phải lớn hơn z0 tại mọi đỉnh")
        self._ghi(lop, [], k="dun", p=p, z=[min(zz[0]), max(zz[1])], zz=zz, rgb=rgb)

    def thanh(self, a, b, rong, cao, rgb="#6fb4ff", lop="A-MODL"):
        """Thanh 3D từ a đến b (x, y, z là tim): bề rộng ngang `rong`, bề cao `cao`. Cho kèo, xà gồ, giằng, ống, máng.
        Thanh đứng thì rong × cao là tiết diện."""
        (x0, y0, zA), (x1, y1, zB) = a, b
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1:
            return self.hop(x0 - rong / 2, y0 - cao / 2, x0 + rong / 2, y0 + cao / 2, min(zA, zB), max(zA, zB), rgb)
        ux, uy, r = (x1 - x0) / L, (y1 - y0) / L, rong / 2
        z = lambda d: lambda x, y: zA + (zB - zA) * ((x - x0) * ux + (y - y0) * uy) / L + d
        self.dun([(x0 + uy * r, y0 - ux * r), (x1 + uy * r, y1 - ux * r), (x1 - uy * r, y1 + ux * r), (x0 - uy * r, y0 + ux * r)],
                 z(-cao / 2), z(cao / 2), rgb, lop)

    def chieu(self, x, y, z=0):
        """Điểm (x, y, z) của nhà → tọa độ (u, v) của hình 3d, để đặt chữ."""
        return chieu((x, y), z)

    def hop(self, x0, y0, x1, y1, z0, z1, rgb="#dfe7ef"):
        self.dun([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, rgb)


def mat_phang(p, z):
    """(a, b, c) của mặt z = ax + by + c gần nhất qua các đỉnh."""
    M = np.array([[x, y, 1] for x, y in p], float)
    return np.linalg.lstsq(M, np.array(z, float), rcond=None)[0]


def phang(p, z, sai=2.0):
    a, b, c = mat_phang(p, z)
    return all(abs(a * x + b * y + c - t) <= sai for (x, y), t in zip(p, z))


def bao_khoi(phan):
    """Bốn góc hình bao của khối."""
    ps = []
    for q in phan:
        if q[0] == "n":
            ps += q[1]
        else:
            (x, y), r = q[1], q[2]
            ps += [(x - r, y - r), (x + r, y + r)]
    x0, y0 = min(p[0] for p in ps), min(p[1] for p in ps)
    x1, y1 = max(p[0] for p in ps), max(p[1] for p in ps)
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def xoay(ps, tam, goc, s=1.0):
    c, n = math.cos(math.radians(goc)) * s, math.sin(math.radians(goc)) * s
    return [(tam[0] + c * x - n * y, tam[1] + n * x + c * y) for x, y in ps]
