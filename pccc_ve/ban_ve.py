"""Dựng bản vẽ PCCC ra DXF: không gian mô hình theo mm thật, tờ in có khung tên và khung nhìn.

    bv = BanVe("ho-so/du-an.json", "BC")
    mb = bv.mat_bang("T1")                  # nền kiến trúc + chọn tỷ lệ
    mb.thiet_bi("BC_DAU_KHOI", x, y, nhan="1/001")
    mb.cap([(x1, y1), (x2, y2)], "TIN_HIEU")
    bv.to_giay("BC-201", "MẶT BẰNG BÁO CHÁY TẦNG 1", mb, can_cu=[...], ghi_chu=[...])
    bv.luu("ho-so/ban-ve/BC.dxf")
"""
import json
import math
import pathlib
from collections import Counter

import ezdxf
from ezdxf import xref
from ezdxf.enums import TextEntityAlignment as A
from ezdxf.fonts import fonts
from ezdxf.math import Vec2
from shapely.geometry import LineString, box

from . import bo_tri
from .ky_hieu import KY_HIEU, LOP_THIET_BI, tao_khoi
from .tieu_chuan import TieuChuan, so_vn

KHO = {"A0": (1189, 841), "A1": (841, 594), "A2": (594, 420), "A3": (420, 297)}
COT = {"A0": 190, "A1": 180, "A2": 150, "A3": 118}
TI_LE = [20, 25, 50, 75, 100, 125, 150, 200, 250, 300, 350, 400, 500, 600, 750, 1000, 1500, 2000]
HE = {"TM": "TỔNG MẶT BẰNG", "BC": "HỆ THỐNG BÁO CHÁY TỰ ĐỘNG", "CC": "HỆ THỐNG CHỮA CHÁY BẰNG NƯỚC",
      "CK": "HỆ THỐNG CHỮA CHÁY BẰNG KHÍ, BỌT", "TN": "THOÁT NẠN, CHIẾU SÁNG SỰ CỐ, PHƯƠNG TIỆN BAN ĐẦU",
      "HK": "HỆ THỐNG HÚT KHÓI, TĂNG ÁP"}

# tên lớp: (màu ACI, kiểu nét, bề rộng nét 1/100 mm)
LOP = {
    "KT_TUONG": (8, "CONTINUOUS", 18), "KT_COT": (8, "CONTINUOUS", 18), "KT_CUA": (9, "CONTINUOUS", 13),
    "KT_TRUC": (9, "CENTER", 9), "KT_CHU": (8, "CONTINUOUS", 13), "KT_KICH_THUOC": (8, "CONTINUOUS", 9),
    "KT_NEN": (9, "CONTINUOUS", 9),
    "TM_DUONG": (8, "CONTINUOUS", 18), "TM_RANH": (6, "PHANTOM", 35), "TM_DUONG_CC": (3, "DASHED", 35),
    "TM_NHA": (7, "CONTINUOUS", 50), "TM_CHU": (7, "CONTINUOUS", 18),
    "BC_THIET_BI": (1, "CONTINUOUS", 25), "BC_CAP": (1, "CONTINUOUS", 25), "BC_CHU": (1, "CONTINUOUS", 18),
    "BC_VUNG": (11, "CONTINUOUS", 5),
    "CC_THIET_BI": (5, "CONTINUOUS", 25), "CC_ONG": (5, "CONTINUOUS", 50), "CC_CHU": (5, "CONTINUOUS", 18),
    "CC_VUNG": (151, "CONTINUOUS", 5),
    "TN_THIET_BI": (1, "CONTINUOUS", 25), "TN_TUYEN": (3, "DASHED", 35), "TN_CHU": (3, "CONTINUOUS", 18),
    "TN_VUNG": (11, "CONTINUOUS", 5), "TN_CAP": (1, "DASHED", 18),
    "HK_THIET_BI": (30, "CONTINUOUS", 25), "HK_ONG": (30, "CONTINUOUS", 35), "HK_CHU": (30, "CONTINUOUS", 18),
    "HK_VUNG": (31, "CONTINUOUS", 5),
    "NC_RANH": (1, "PHANTOM", 60),
    "KH_KHUNG": (7, "CONTINUOUS", 50), "KH_NET": (7, "CONTINUOUS", 18), "KH_CHU": (7, "CONTINUOUS", 18),
    "KH_KHUNG_NHIN": (9, "CONTINUOUS", 9),
    "REV_CLOUD_RED": (1, "CONTINUOUS", 35), "REV_CLOUD_BOSUNG": (6, "CONTINUOUS", 35),
    "REV_CLOUD_YELLOW": (2, "CONTINUOUS", 35),
}
MAU_GHCL = {"EI60": 1, "REI90": 30, "EI45": 3, "EI15": 5}
LOAI_CAP = {"TIN_HIEU": ("CONTINUOUS", "Dây tín hiệu báo cháy"), "NGUON": ("DASHED", "Dây cấp nguồn 24 VDC"),
            "AM_THANH": ("DASHDOT", "Dây chuông, còi, loa"), "LIEN_DONG": ("DIVIDE", "Dây điều khiển liên động"),
            "DEN_SU_CO": ("DASHED", "Dây cấp nguồn đèn sự cố, đèn chỉ dẫn")}
FONT = "arial.ttf"
CO_NET = 3  # hệ số nét đứt trên giấy: DASHED dài 3,8 mm, hở 0,8 mm


def rong_chu(s, h):
    return max((fonts.make_font(FONT, h).text_width(d) for d in s.split("\n")), default=0) * 1.05


def ngat_dong(s, h, w):
    ra = []
    for doan in str(s).split("\n"):
        dong = ""
        for tu in doan.split(" "):
            thu = f"{dong} {tu}".strip()
            if dong and rong_chu(thu, h) > w:
                ra.append(dong)
                dong = tu
            else:
                dong = thu
        ra.append(dong)
    return ra


def canh_cua(c):
    "Điểm bản lề và đầu cánh cửa khi mở vuông góc"
    a, r, s = math.radians(c.get("goc", 0)), c["rong"] / 2, c.get("mo", 1)
    dx, dy = math.cos(a), math.sin(a)
    x, y = c["tam"]
    return (x - dx * r, y - dy * r), (x - dx * r - dy * s * 2 * r, y - dy * r + dx * s * 2 * r)


class Vung:
    "Một vùng vẽ trong không gian mô hình, có gốc và tỷ lệ riêng. Kích thước chữ, ký hiệu tính theo mm giấy."

    def __init__(self, bv, ma, goc, ti_le, khung):
        self.bv, self.ma, self.goc, self.ti_le, self.khung = bv, ma, goc, ti_le, khung
        self.dem, self.net, self.chiem, self.than = Counter(), {}, [], []
        self.chiem_net, self.cho_tuyen, self.cho_chu, self.canh_bao, self.xong = [], [], [], [], False
        self.tuyen_dung = {}  # (lớp, kiểu nét) -> diễn giải, cho bảng chú thích
        self.so_do = False  # sơ đồ không tỷ lệ: không thống kê số lượng, chiều dài
        bv.doc.header.custom_vars.append(f"PCCC_VUNG_{ma}", json.dumps({"goc": goc, "ti_le": ti_le, "khung": khung}))

    def w(self, p):
        return (p[0] + self.goc[0], p[1] + self.goc[1])

    # --- chữ ---------------------------------------------------------------
    def _hop_chu(self, s, h, tam):
        k = self.ti_le
        b, c = rong_chu(s, h) * k / 2, (h * 1.4 * (s.count("\n") + 1)) * k / 2
        return (tam[0] - b, tam[1] - c, tam[0] + b, tam[1] + c)

    def _de(self, b, ds=None):
        return sum(max(0, min(b[2], c[2]) - max(b[0], c[0])) * max(0, min(b[3], c[3]) - max(b[1], c[1])) for c in (self.chiem if ds is None else ds))

    def chu(self, s, x, y, h=2.5, lop="KH_CHU", goc=0, giua=True, chiem=True):
        "Chữ tại điểm cố định; h là chiều cao trên giấy (mm)"
        e = self.bv.msp.add_text(s, height=h * self.ti_le, rotation=goc, dxfattribs={"layer": lop, "style": "PCCC"})
        e.set_placement(self.w((x, y)), align=A.MIDDLE_CENTER if giua else A.MIDDLE_LEFT)
        if chiem:
            b = self._hop_chu(s, h, (x, y) if giua else (x + rong_chu(s, h) * self.ti_le / 2, y))
            if goc % 180 == 90:
                r, c = (b[2] - b[0]) / 2, (b[3] - b[1]) / 2
                b = (x - c, y - r, x + c, y + r)
            self.chiem.append(b)
        return e

    def chu_tranh(self, s, ung_vien, h, lop, goc=0):
        "Hẹn đặt chữ; vị trí chọn khi hoàn tất vùng, lúc đã biết mọi thiết bị và tuyến"
        self._con_mo()
        self.cho_chu.append((s, ung_vien, h, lop, goc))

    def _con_mo(self):
        if self.xong:
            raise RuntimeError(f"Vùng {self.ma} đã đưa lên tờ, không vẽ thêm được; vẽ xong rồi mới gọi to_giay")

    def hoan_tat(self):
        "Cắt tuyến tại thân thiết bị, đặt nhãn tránh đè. to_giay tự gọi."
        if self.xong:
            return
        from shapely.ops import unary_union
        m = .1 * self.ti_le
        than = unary_union([box(a + m, b + m, c - m, d - m) for a, b, c, d in self.than])
        for diem, at, rong in self.cho_tuyen:
            con = LineString(diem).difference(than)
            for g in getattr(con, "geoms", [con]):
                if g.is_empty:
                    continue
                pl = self.bv.msp.add_lwpolyline([self.w(p) for p in g.coords], dxfattribs=at)
                if rong:
                    pl.dxf.const_width = rong * self.ti_le
        for c in self.cho_chu:
            self._dat_chu(*c)
        self.xong = True

    def _dat_chu(self, s, ung_vien, h, lop, goc=0):
        def hop(p):
            b = self._hop_chu(s, h, p)
            if goc % 180 == 90:
                r, c = (b[2] - b[0]) / 2, (b[3] - b[1]) / 2
                b = (p[0] - c, p[1] - r, p[0] + c, p[1] + r)
            return b
        de, _, _, p = min((self._de(hop(p)), self._de(hop(p), self.chiem_net), i, p) for i, p in enumerate(ung_vien))
        if de > 0:
            self.canh_bao.append(f"{self.ma}: chữ '{s}' quanh ({p[0]:.0f}, {p[1]:.0f}) còn đè")
        n = s.count("\n") + 1
        for i, dong in enumerate(s.split("\n")):
            self.chu(dong, p[0], p[1] + ((n - 1) / 2 - i) * h * 1.6 * self.ti_le, h=h, lop=lop, goc=goc)

    # --- thiết bị, vùng bảo vệ ----------------------------------------------
    def thiet_bi(self, ten, x, y, nhan=None, goc=0, h=1.8, ti_le=1.0):
        self._con_mo()
        tao_khoi(self.bv.doc, ten)
        k = self.ti_le * ti_le
        he = KY_HIEU[ten][0]
        e = self.bv.msp.add_blockref(ten, self.w((x, y)), dxfattribs={
            "layer": LOP_THIET_BI[he], "xscale": k, "yscale": k, "zscale": k, "rotation": goc})
        if nhan:
            e.set_xdata("PCCC", [(1000, str(nhan))])
        self.dem[ten] += 1
        co = _co_khoi(self.bv.doc, ten)
        r = [abs(math.cos(math.radians(goc))), abs(math.sin(math.radians(goc)))]
        a, b = (co[0] * r[0] + co[1] * r[1]) * k / 2, (co[0] * r[1] + co[1] * r[0]) * k / 2
        # tâm khối có thể lệch điểm chèn (đồng hồ, van xả khí đứng trên ống)
        t = Vec2(_tam_khoi(self.bv.doc, ten)).rotate_deg(goc) * k
        x, y = x + t.x, y + t.y
        self.chiem.append((x - a, y - b, x + a, y + b))
        self.than.append((x - a, y - b, x + a, y + b))
        if nhan:
            rong, cao = rong_chu(nhan, h) * self.ti_le / 2, h * .7 * self.ti_le
            d = .6 * self.ti_le
            uv = [(x, y + b + cao + d), (x, y - b - cao - d), (x + a + rong + d, y), (x - a - rong - d, y),
                  (x + a + rong + d, y + b + cao), (x + a + rong + d, y - b - cao),
                  (x - a - rong - d, y + b + cao), (x - a - rong - d, y - b - cao)]
            self.chu_tranh(nhan, uv, h, LOP_THIET_BI[he].replace("THIET_BI", "CHU"))
        return e

    def vong_bao_ve(self, x, y, r, he="BC"):
        self.bv.msp.add_circle(self.w((x, y)), r, dxfattribs={"layer": f"{he}_VUNG"})

    # --- tuyến ---------------------------------------------------------------
    def _tuyen(self, diem, lop, net=None, mau=None, rong=0):
        self._con_mo()
        at = {"layer": lop}
        if net:
            at["linetype"] = net
        if mau:
            at["color"] = mau
        self.cho_tuyen.append(([tuple(p) for p in diem], at, rong))
        d = .5 * self.ti_le
        for a, b in zip(diem, diem[1:]):
            self.chiem_net.append((min(a[0], b[0]) - d, min(a[1], b[1]) - d, max(a[0], b[0]) + d, max(a[1], b[1]) + d))

    def ong(self, diem, dn=None, loai="SPRINKLER", ngam=False, nhan=True, lop="CC_ONG", h=1.8):
        """Ống. loai gộp khối lượng (SPRINKLER, HONG_NUOC, NGOAI_NHA, KHI, BOT, HUT_KHOI...).
        dn: số DN (mm) hoặc chuỗi "600x400" cho ống gió."""
        self._tuyen(diem, lop, "DASHED" if ngam else None, rong=.35)
        size = f"DN{dn}" if isinstance(dn, int) else dn
        L = LineString(diem).length
        self.net[(loai, size or "chưa có cỡ")] = self.net.get((loai, size or "chưa có cỡ"), 0) + L / 1000
        if nhan and size:
            self._nhan_tuyen(diem, size, h, lop.replace("ONG", "CHU"))

    def _nhan_tuyen(self, diem, s, h, lop):
        "Nhãn trên đoạn dài nhất, song song trục nếu đoạn ngang hoặc đứng"
        a, b = max(zip(diem, diem[1:]), key=lambda t: math.dist(*t))
        dung = abs(b[0] - a[0]) < abs(b[1] - a[1]) * .2
        d = math.dist(a, b) or 1
        n = (-(b[1] - a[1]) / d, (b[0] - a[0]) / d)
        n = n if n[1] >= 0 else (-n[0], -n[1])
        # lệch vuông góc đủ để hộp chữ không chạm nét, kể cả nét xiên
        lech = (h * .7 if dung else abs(n[0]) * rong_chu(s, h) / 2 + abs(n[1]) * h * .7) * self.ti_le + .6 * self.ti_le
        uv = [(a[0] + (b[0] - a[0]) * t + n[0] * lech * p, a[1] + (b[1] - a[1]) * t + n[1] * lech * p)
              for t in (.5, .35, .65, .2, .8) for p in (1, -1)]
        self.chu_tranh(s, uv, h, lop, 90 if dung else 0)

    def cap(self, diem, loai="TIN_HIEU", nhan=None, du_phong=1.0, lop="BC_CAP"):
        "Dây dẫn; loai theo LOAI_CAP. Khối lượng là chiều dài trên mặt bằng nhân hệ số du_phong."
        self._tuyen(diem, lop, LOAI_CAP[loai][0])
        self.net[(loai, nhan or "")] = self.net.get((loai, nhan or ""), 0) + LineString(diem).length / 1000 * du_phong
        self.tuyen_dung[(lop, LOAI_CAP[loai][0])] = LOAI_CAP[loai][1]
        if nhan:
            self._nhan_tuyen(diem, nhan, 1.8, lop.replace("CAP", "CHU"))

    def cap_chuoi(self, diem, loai="TIN_HIEU", **k):
        "Nối các thiết bị theo thứ tự bằng đoạn vuông góc (ngang trước, đứng sau)"
        P = [diem[0]]
        for a, b in zip(diem, diem[1:]):
            if abs(a[0] - b[0]) > 1 and abs(a[1] - b[1]) > 1:
                P.append((b[0], a[1]))
            P.append(b)
        self.cap(P, loai, **k)

    def tuyen_thoat_nan(self, diem, nhan=True):
        "Tuyến thoát nạn: nét xanh đứt có mũi tên, ghi chiều dài thực; nhan=\"104\" thì ghi \"104: L = ...\". Trả về chiều dài (mm)."
        self._tuyen(diem, "TN_TUYEN")
        self.tuyen_dung[("TN_TUYEN", "DASHED")] = "Tuyến thoát nạn từ điểm xa nhất, chiều dài thực"
        L = LineString(diem).length
        a, b = Vec2(diem[-2]), Vec2(diem[-1])
        d = (b - a).normalize(2.6 * self.ti_le)
        n = d.orthogonal().normalize(1 * self.ti_le)
        h = self.bv.msp.add_hatch(color=256, dxfattribs={"layer": "TN_TUYEN"})
        h.paths.add_polyline_path([self.w(b), self.w(b - d + n), self.w(b - d - n)], is_closed=True)
        if nhan:
            self._nhan_tuyen(diem, (f"{nhan}: " if isinstance(nhan, str) else "") + f"L = {so_vn(L / 1000, 1)} m", 2.2, "TN_CHU")
        return L

    # --- hình phụ -------------------------------------------------------------
    def net_ve(self, diem, lop="KH_NET", kin=False):
        self.bv.msp.add_lwpolyline([self.w(p) for p in diem], close=kin, dxfattribs={"layer": lop})

    def may_xac_minh(self, ma, x0, y0, x1, y1):
        "Mây vàng và mã XM-xxx quanh chỗ chờ xác nhận"
        from ezdxf.revcloud import add_entity
        p = [self.w(q) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        add_entity(self.bv.msp, p, segment_length=5 * self.ti_le, dxfattribs={"layer": "REV_CLOUD_YELLOW"})
        self.chu(ma, x1, y1 + 3 * self.ti_le, lop="REV_CLOUD_YELLOW")


class BanVe:
    def __init__(self, du_an, he, kho="A1"):
        self.tep = pathlib.Path(du_an)
        self.da = json.loads(self.tep.read_text("utf-8"))
        self.he, self.kho = he, kho
        self.tc = TieuChuan(self.da.get("tieu_chuan"))
        self.doc = d = ezdxf.new("R2018", setup=True)
        d.units = ezdxf.units.MM
        d.header["$LTSCALE"], d.header["$PSLTSCALE"] = 1, 0  # tỷ lệ nét đặt theo từng đối tượng khi lưu
        d.header["$LWDISPLAY"] = 1
        d.styles.add("PCCC", font=FONT)
        d.appids.add("PCCC")
        for t, (mau, net, day) in LOP.items():
            d.layers.add(t, color=mau, linetype=net, lineweight=day)
        d.layers.get("KH_KHUNG_NHIN").dxf.plot = 0
        self.msp, self.vung, self.to, self._x = d.modelspace(), {}, [], 0

    # --- vùng vẽ ---------------------------------------------------------------
    def cho_ve(self):
        "Bề rộng, cao (mm giấy) còn lại cho hình vẽ trên một tờ"
        W, H = KHO[self.kho]
        return W - COT[self.kho] - 45, H - 45

    def ve_tu_do(self, ma, rong, cao, ti_le=1):
        "Vùng trống cho sơ đồ nguyên lý, chi tiết. rong, cao theo đơn vị vẽ."
        v = Vung(self, ma, (self._x, 0), ti_le, (0, 0, rong, cao))
        self._x += rong * 1.3 + 1000
        self.vung[ma] = v
        v.so_do = ti_le == 1  # có tỷ lệ thật (tổng mặt bằng) thì vẫn thống kê
        return v

    def tang(self, ma):
        for t in self.da["tang"]:
            if t["ma"] == ma:
                return t
        raise KeyError(f"du-an.json không có tầng {ma}")

    def mat_bang(self, ma, ti_le=None, ma_vung=None):
        "Nền kiến trúc một tầng, tỷ lệ tự chọn cho vừa khổ giấy. ma_vung khác nhau khi cùng tầng vẽ hai lần."
        t = self.tang(ma)
        xs = [p[0] for q in t["phong"] for p in q["da_giac"]] + [w[k][0] for w in t.get("tuong", []) for k in ("tu", "den")]
        ys = [p[1] for q in t["phong"] for p in q["da_giac"]] + [w[k][1] for w in t.get("tuong", []) for k in ("tu", "den")]
        cx, cy = zip(*[q for c in t.get("cua", []) for q in canh_cua(c)] or [(xs[0], ys[0])])
        rg, cg = self.cho_ve()

        def tinh_khung(k):
            le = 25 * k
            return (min(min(xs) - le, min(cx) - 2 * k), min(min(ys) - le, min(cy) - 2 * k),
                    max(max(xs) + le * .6, max(cx) + 2 * k), max(max(ys) + le, max(cy) + 2 * k))
        if ti_le is None:
            ti_le = next(k for k in TI_LE for q in [tinh_khung(k)] if (q[2] - q[0]) / k <= rg and (q[3] - q[1]) / k <= cg)
        khung = tinh_khung(ti_le)
        v = Vung(self, ma_vung or ma, (self._x - khung[0], 0), ti_le, khung)
        self._x += khung[2] - khung[0] + 20 * ti_le
        self.vung[v.ma] = v
        v.tang = t
        self._nen(v, t, (min(xs), min(ys), max(xs), max(ys)))
        return v

    def _nen(self, v, t, bao):
        tep = t.get("nen_dxf")
        if tep:
            self._chen_nen(v, t, self.tep.parent / tep)
        else:
            self._ve_nen(v, t)
        k = v.ti_le
        for ten, x in t.get("truc_x", []):
            self._truc(v, ten, (x, bao[1] - 12 * k), (x, bao[3] + 8 * k), (x, bao[1] - 16 * k))
        for ten, y in t.get("truc_y", []):
            self._truc(v, ten, (bao[0] - 12 * k, y), (bao[2] + 8 * k, y), (bao[0] - 16 * k, y))
        for ds, ngang in ((t.get("truc_x", []), True), (t.get("truc_y", []), False)):
            self._chuoi_kt(v, [p[1] for p in ds], ngang, bao)
        for p in t["phong"]:
            # tên phòng ở góc trên trái, chừa tâm phòng cho thiết bị; "chu_tai" để đặt chỗ khác
            ten, dt = f"{p['ma']}. {p['ten']}", f"{so_vn(bo_tri.da_giac(p).area / 1e6, 1)} m²"
            r, hh = rong_chu(f"{ten}\n{dt}", 2) * k / 2 + 5 * k, 7 * k
            a, b, c, d = bo_tri.da_giac(p).bounds
            uv = [(x, y) for y in (d - hh, b + hh, (b + d) / 2) for x in (a + r, c - r, (a + c) / 2, (3 * a + c) / 4, (a + 3 * c) / 4)]
            P = bo_tri.da_giac(p)
            tam = P.representative_point().coords[0]
            uv = [q for q in uv + [tam] if P.buffer(-1.5 * k).covers(box(*v._hop_chu(f"{ten}\n{dt}", 2, q)))] or [tam]
            v.chu_tranh(f"{ten}\n{dt}", [p["chu_tai"]] if "chu_tai" in p else uv, 2, "KT_CHU")

    def _ve_nen(self, v, t):
        from shapely.ops import unary_union
        lo = []
        for c in t.get("cua", []):
            a = math.radians(c.get("goc", 0))
            dx, dy, r = math.cos(a), math.sin(a), c["rong"] / 2
            x, y = c["tam"]
            lo.append(LineString([(x - dx * r, y - dy * r), (x + dx * r, y + dy * r)]).buffer(260, cap_style="flat"))
            s = c.get("mo", 1)
            ban_le, dau = canh_cua(c)
            self.msp.add_line(v.w(ban_le), v.w(dau), dxfattribs={"layer": "KT_CUA"})
            g = math.degrees(a)
            self.msp.add_arc(v.w(ban_le), 2 * r, g if s > 0 else g - 90, g + 90 if s > 0 else g, dxfattribs={"layer": "KT_CUA"})
        tuong = [LineString([w["tu"], w["den"]]).buffer(w.get("day", 200) / 2, cap_style="square") for w in t.get("tuong", [])]
        hinh = unary_union(tuong)
        if lo:
            hinh = hinh.difference(unary_union(lo))
        for g in getattr(hinh, "geoms", [hinh]):
            for vong in [g.exterior, *g.interiors] if not g.is_empty else []:
                self.msp.add_lwpolyline([v.w(p) for p in vong.coords[:-1]], close=True, dxfattribs={"layer": "KT_TUONG"})
        for w in t.get("tuong", []):
            if w.get("ngan_chay"):
                self.msp.add_lwpolyline([v.w(w["tu"]), v.w(w["den"])], dxfattribs={
                    "layer": "NC_RANH", "color": MAU_GHCL.get(w["ngan_chay"], 1), "const_width": .5 * v.ti_le})
        for x, y, b, c in t.get("cot", []):
            self._dac(v, [(x - b / 2, y - c / 2), (x + b / 2, y - c / 2), (x + b / 2, y + c / 2), (x - b / 2, y + c / 2)], "KT_COT")
        for th in t.get("thang", []):
            x0, y0, x1, y1 = th["khung"]
            n = th.get("bac", 10)
            for i in range(n + 1):
                q = [(x0 + (x1 - x0) * i / n, y0), (x0 + (x1 - x0) * i / n, y1)] if x1 - x0 > y1 - y0 else \
                    [(x0, y0 + (y1 - y0) * i / n), (x1, y0 + (y1 - y0) * i / n)]
                self.msp.add_line(v.w(q[0]), v.w(q[1]), dxfattribs={"layer": "KT_CUA"})

    def _dac(self, v, p, lop):
        h = self.msp.add_hatch(color=256, dxfattribs={"layer": lop})
        h.paths.add_polyline_path([v.w(q) for q in p], is_closed=True)

    def _chen_nen(self, v, t, tep):
        "Chép mặt bằng kiến trúc DXF thật vào một khối, đưa mọi nét về xám"
        ten = f"NEN_{t['ma']}"
        if ten not in self.doc.blocks:
            sdoc = ezdxf.readfile(tep)
            b = self.doc.blocks.new(ten)
            nap = xref.Loader(sdoc, self.doc, conflict_policy=xref.ConflictPolicy.XREF_PREFIX)
            nap.load_modelspace(b)
            nap.execute()
            for kh in [b, *(x for x in self.doc.blocks if x.name.startswith(tep.stem + "$"))]:
                for e in kh:
                    e.dxf.color = 8
        x, y = t.get("nen_goc", [0, 0])
        k = t.get("nen_ti_le", 1)
        self.msp.add_blockref(ten, v.w((x, y)), dxfattribs={"layer": "KT_NEN", "xscale": k, "yscale": k})

    def _truc(self, v, ten, a, b, tam):
        self.msp.add_line(v.w(a), v.w(b), dxfattribs={"layer": "KT_TRUC"})
        self.msp.add_circle(v.w(tam), 4 * v.ti_le, dxfattribs={"layer": "KT_TRUC", "linetype": "CONTINUOUS"})
        v.chu(ten, *tam, h=3, lop="KT_CHU")

    def _chuoi_kt(self, v, ds, ngang, bao):
        k = v.ti_le
        ds = sorted(ds)
        dong = [list(zip(ds, ds[1:]))] + ([[(ds[0], ds[-1])]] if len(ds) > 2 else [])
        for i, doan in enumerate(dong):
            for a, b in doan:
                o = (6 + 4 * i) * k
                p1, p2, base, goc = ((a, bao[1]), (b, bao[1]), (a, bao[1] - o), 0) if ngang else \
                    ((bao[0], a), (bao[0], b), (bao[0] - o, a), 90)
                dim = self.msp.add_linear_dim(base=v.w(base), p1=v.w(p1), p2=v.w(p2), angle=goc, dimstyle="EZDXF",
                                              text=str(round(b - a)), override={
                                                  "dimtxt": 1.8 * k, "dimtxsty": "PCCC", "dimasz": 1.2 * k, "dimtsz": 0,
                                                  "dimblk": ezdxf.ARROWS.architectural_tick, "dimexe": .8 * k, "dimexo": 1.5 * k,
                                                  "dimgap": .5 * k, "dimlfac": 1, "dimclrt": 8, "dimclrd": 8, "dimclre": 8},
                                              dxfattribs={"layer": "KT_KICH_THUOC"})
                dim.render()

    # --- tờ in -------------------------------------------------------------------
    def to_giay(self, so, ten, vung, can_cu=(), ghi_chu=(), bang=(), ky_hieu_them=()):
        """Một tờ hoàn chỉnh. vung: một Vung hoặc danh sách [(Vung, (x0, y0, x1, y1) giấy)].
        can_cu: [(căn cứ, yêu cầu, thiết kế)]; bang: [(tiêu đề, [cột...], [[ô...]...], [bề rộng %...])]."""
        W, H = KHO[self.kho]
        cot = COT[self.kho]
        ps = self.doc.layouts.new(so)
        ps.page_setup(size=(W, H), margins=(0, 0, 0, 0), units="mm")
        for e in list(ps.query("VIEWPORT")):
            if e.dxf.id != 1:
                ps.delete_entity(e)
        x0, y0, x1, y1 = 25, 10, W - 10, H - 10
        self._hop(ps, 0, 0, W, H, "KH_NET")
        self._hop(ps, x0, y0, x1, y1, "KH_KHUNG")
        xc = x1 - cot
        ps.add_line((xc, y0), (xc, y1), dxfattribs={"layer": "KH_KHUNG"})
        khung = vung if isinstance(vung, list) else [(vung, (x0 + 3, y0 + 3, xc - 3, y1 - 3))]
        for v, (a, b, c, d) in khung:
            v.hoan_tat()
            vx0, vy0, vx1, vy1 = v.khung
            rong, cao = (vx1 - vx0) / v.ti_le, (vy1 - vy0) / v.ti_le
            if rong > c - a + .01 or cao > d - b - 11:
                raise ValueError(f"{so}: vùng {v.ma} {rong:.0f}x{cao:.0f} mm không vừa ô {c - a:.0f}x{d - b - 12:.0f} mm")
            cx, cy = (a + c) / 2, (b + 12 + d) / 2
            tam = v.w(((vx0 + vx1) / 2, (vy0 + vy1) / 2))
            vp = ps.add_viewport(center=(cx, cy), size=(rong, cao), view_center_point=tam, view_height=cao * v.ti_le)
            vp.dxf.layer = "KH_KHUNG_NHIN"
            tl = f"TỶ LỆ 1:{v.ti_le}" if v.ti_le > 1 else "KHÔNG THEO TỶ LỆ"
            nhan = getattr(v, "ten", None) or ten
            self._chu(ps, nhan, cx, b + 7.5, 4, A.MIDDLE_CENTER)
            r = rong_chu(nhan, 4) / 2
            ps.add_line((cx - r, b + 4.6), (cx + r, b + 4.6), dxfattribs={"layer": "KH_KHUNG"})
            self._chu(ps, tl, cx, b + 2, 2.5, A.MIDDLE_CENTER)
        y = y1
        day = y0 + 74
        if can_cu:
            y = self._bang(ps, xc, y, cot, "CĂN CỨ VÀ THÔNG SỐ THIẾT KẾ", ["Căn cứ", "Yêu cầu", "Thiết kế"], can_cu, [27, 45, 28])
        dem = sum((v.dem for v, _ in khung), Counter())
        for k in ky_hieu_them:
            dem.setdefault(k, 0)
        dung = {k: t for v, _ in khung for k, t in v.tuyen_dung.items()}
        y = self._bang_ky_hieu(ps, xc, y, cot, dem, dung, all(v.so_do for v, _ in khung))
        tuyen = {}
        for v in (v for v, _ in khung if not v.so_do):
            for k, L in v.net.items():
                tuyen[k] = tuyen.get(k, 0) + L
        if tuyen:
            ten_loai = lambda k: LOAI_CAP[k][1] if k in LOAI_CAP else "Ống " + TEN_ONG.get(k, k)
            y = self._bang(ps, xc, y, cot, "CHIỀU DÀI TUYẾN TRÊN MẶT BẰNG", ["Loại", "Cỡ", "m"],
                           [[ten_loai(k[0]), k[1], so_vn(L, 1)] for k, L in sorted(tuyen.items())], [56, 24, 20])
        for td, dau, hang, rg in bang:
            y = self._bang(ps, xc, y, cot, td, dau, hang, rg)
        if ghi_chu:
            y = self._ghi_chu(ps, xc, y, cot, ghi_chu)
        if y < day:
            raise ValueError(f"{so}: cột phải tràn {day - y:.0f} mm vào khung tên; tách bớt bảng sang tờ khác hoặc dùng khổ lớn hơn")
        self._khung_ten(ps, xc, y0, x1, day, so, ten, khung)
        self.to.append({"so": so, "ten": ten, "kho": self.kho,
                        "ti_le": [v.ti_le for v, _ in khung], "vung": [v.ma for v, _ in khung]})
        return ps

    def _hop(self, ps, a, b, c, d, lop):
        ps.add_lwpolyline([(a, b), (c, b), (c, d), (a, d)], close=True, dxfattribs={"layer": lop})

    def _chu(self, ps, s, x, y, h, canh=A.MIDDLE_LEFT, lop="KH_CHU"):
        ps.add_text(s, height=h, dxfattribs={"layer": lop, "style": "PCCC"}).set_placement((x, y), align=canh)

    def _bang(self, ps, x, y, w, tieu_de, dau, hang, rong, h=2):
        if y < 0:
            return y
        rg = [w * r / sum(rong) for r in rong]
        self._chu(ps, tieu_de, x + w / 2, y - 3.5, 2.6, A.MIDDLE_CENTER)
        y -= 7
        ps.add_line((x, y), (x + w, y), dxfattribs={"layer": "KH_NET"})
        tren = y
        for i, r in enumerate([dau, *hang]):
            o = [ngat_dong(c, h, b - 2.4) for c, b in zip(r, rg)]
            cao = max(len(d) for d in o) * h * 1.6 + 1.6
            a = x
            for d, b in zip(o, rg):
                for j, s in enumerate(d):
                    self._chu(ps, s, a + 1.2, y - .8 - h * 1.6 * (j + .5), h)
                a += b
            y -= cao
            ps.add_line((x, y), (x + w, y), dxfattribs={"layer": "KH_NET"})
        a = x
        for b in rg[:-1]:
            a += b
            ps.add_line((a, tren), (a, y), dxfattribs={"layer": "KH_NET"})
        return y

    def _bang_ky_hieu(self, ps, x, y, w, dem, tuyen, chi_ky_hieu=False):
        if not dem and not tuyen:
            return y
        self._chu(ps, "KÝ HIỆU" if chi_ky_hieu else "KÝ HIỆU VÀ SỐ LƯỢNG", x + w / 2, y - 3.5, 2.6, A.MIDDLE_CENTER)
        y -= 7
        ps.add_line((x, y), (x + w, y), dxfattribs={"layer": "KH_NET"})
        for ten in sorted(dem, key=list(KY_HIEU).index):
            tao_khoi(self.doc, ten)
            he, dg, dvt, _ = KY_HIEU[ten]
            co = _co_khoi(self.doc, ten)
            k = min(1, 13 / co[0], 6 / co[1])
            cao = max(5.4, co[1] * k + 1.4)
            tam = _tam_khoi(self.doc, ten)
            ps.add_blockref(ten, (x + 8 - tam[0] * k, y - cao / 2 - tam[1] * k),
                            dxfattribs={"layer": LOP_THIET_BI[he], "xscale": k, "yscale": k, "zscale": k})
            self._chu(ps, dg, x + 17.5, y - cao / 2, 2)
            if dem[ten] and not chi_ky_hieu:
                self._chu(ps, f"{dem[ten]} {dvt}", x + w - 2, y - cao / 2, 2, A.MIDDLE_RIGHT)
            y -= cao
            ps.add_line((x, y), (x + w, y), dxfattribs={"layer": "KH_NET"})
        for (lop, net), dg in tuyen.items():
            ps.add_line((x + 1, y - 2.7), (x + 16, y - 2.7), dxfattribs={"layer": lop, "linetype": net, "ltscale": CO_NET})
            self._chu(ps, dg, x + 17.5, y - 2.7, 2)
            y -= 5.4
            ps.add_line((x, y), (x + w, y), dxfattribs={"layer": "KH_NET"})
        return y

    def _ghi_chu(self, ps, x, y, w, ds, h=2):
        self._chu(ps, "GHI CHÚ", x + 2, y - 3.5, 2.6)
        y -= 6.5
        for i, s in enumerate(ds, 1):
            for j, d in enumerate(ngat_dong(s, h, w - 9)):
                if j == 0:
                    self._chu(ps, f"{i}.", x + 2, y - h * .8, h)
                self._chu(ps, d, x + 6.5, y - h * .8, h)
                y -= h * 1.6
            y -= .6
        return y

    def _khung_ten(self, ps, xc, y0, x1, y1, so, ten, khung):
        w = x1 - xc
        ps.add_line((xc, y1), (x1, y1), dxfattribs={"layer": "KH_KHUNG"})
        d = self.da["du_an"]
        y = y1
        for nhan, gt, cao, h in (("CHỦ ĐẦU TƯ", d.get("chu_dau_tu", ""), 9, 2.4), ("CÔNG TRÌNH", d["ten"], 11, 2.8),
                                 ("ĐỊA ĐIỂM", d.get("dia_diem", ""), 8, 2.2), ("ĐƠN VỊ TƯ VẤN", d.get("don_vi_tu_van", ""), 9, 2.4),
                                 ("HẠNG MỤC", HE[self.he], 8, 2.4), ("TÊN BẢN VẼ", ten, 12, 3)):
            self._chu(ps, nhan, xc + 1.5, y - 2.3, 1.6)
            ds = ngat_dong(gt, h, w - 4)
            while len(ds) * h * 1.4 > cao - 3.2 and h > 1.6:
                h -= .1
                ds = ngat_dong(gt, h, w - 4)
            for i, s in enumerate(ds):
                self._chu(ps, s, xc + w / 2, y - 3.4 - h * 1.4 * (i + .5), h, A.MIDDLE_CENTER)
            y -= cao
            ps.add_line((xc, y), (x1, y), dxfattribs={"layer": "KH_NET"})
        o = [("THIẾT KẾ", d.get("thiet_ke", "")), ("KIỂM TRA", d.get("kiem_tra", "")), ("CHỦ TRÌ", d.get("chu_tri", ""))]
        for i, (a, b) in enumerate(o):
            self._chu(ps, a, xc + w * i / 3 + 1.5, y - 2.3, 1.6)
            self._chu(ps, b, xc + w * i / 3 + 1.5, y - 6, 2)
        y -= 8
        ps.add_line((xc, y), (x1, y), dxfattribs={"layer": "KH_NET"})
        tl = " ; ".join(dict.fromkeys(f"1:{v.ti_le}" if v.ti_le > 1 else "KTL" for v, _ in khung))
        for i, (a, b) in enumerate((("SỐ BẢN VẼ", so), ("TỶ LỆ", tl), ("KHỔ GIẤY", self.kho), ("NGÀY", d.get("ngay", "")))):
            self._chu(ps, a, xc + w * i / 4 + 1.5, y - 2.3, 1.6)
            self._chu(ps, b, xc + w * i / 4 + 1.5, y - 6, 2.6 if i == 0 else 2.2)
        if self.tc.can_xac_minh:
            self._chu(ps, "BẢN NHÁP - CÒN TRỊ SỐ CHỜ ĐỐI CHIẾU BẢN GỐC", 28, KHO[self.kho][1] - 15, 3, lop="REV_CLOUD_YELLOW")

    def _ti_le_net(self, c=None):
        "Nét đứt in ra cùng cỡ ở mọi tỷ lệ: hệ số từng đối tượng = c x tỷ lệ của vùng chứa nó"
        c = c or CO_NET
        for e in self.msp.query("LINE LWPOLYLINE CIRCLE ARC"):
            x = {"LINE": lambda: e.dxf.start.x, "LWPOLYLINE": lambda: e[0][0]}.get(e.dxftype(), lambda: e.dxf.center.x)()
            v = next((v for v in self.vung.values() if v.goc[0] + v.khung[0] - 1 <= x <= v.goc[0] + v.khung[2] + 1), None)
            if v:
                e.dxf.ltscale = c * v.ti_le
            if e.dxftype() == "LWPOLYLINE":
                e.dxf.flags |= 128  # nét đứt chạy liên tục qua đỉnh

    # --- lưu -----------------------------------------------------------------------
    def luu(self, tep):
        tep = pathlib.Path(tep)
        tep.parent.mkdir(parents=True, exist_ok=True)
        if "Layout1" in self.doc.layouts and self.to:
            self.doc.layouts.delete("Layout1")
        for v in self.vung.values():
            v.hoan_tat()
        self._ti_le_net()
        loi = self.doc.audit()
        if loi.has_errors:
            raise RuntimeError("DXF lỗi cấu trúc: " + "; ".join(e.message for e in loi.errors[:5]))
        self.doc.saveas(tep)
        kq = {"tep": tep.name, "he": self.he, "du_an": str(self.tep), "to": self.to,
              "thiet_bi": {v.ma: dict(v.dem) for v in self.vung.values() if v.dem and not v.so_do},
              "tuyen_m": {v.ma: {" ".join(k).strip(): round(L, 1) for k, L in v.net.items()} for v in self.vung.values() if v.net and not v.so_do},
              "can_xac_minh": {k: f"{m['van_ban']} {m['dieu'] or ''}: {m['noi_dung']} = {m['gia_tri']} [{m['trang_thai']}] {m['nguon']}"
                               for k, m in self.tc.can_xac_minh.items()},
              "canh_bao": [c for v in self.vung.values() for c in v.canh_bao]}
        tep.with_suffix(".json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), "utf-8")
        return kq


TEN_ONG = {"SPRINKLER": "cấp nước sprinkler", "HONG_NUOC": "cấp nước họng trong nhà", "NGOAI_NHA": "cấp nước ngoài nhà",
           "KHI": "dẫn khí chữa cháy", "BOT": "dẫn dung dịch bọt", "HUT_KHOI": "gió hút khói", "TANG_AP": "gió tăng áp",
           "CAP_BU": "gió cấp bù", "TRAM_BOM": "trong trạm bơm"}


def _bao_khoi(doc, ten):
    from ezdxf import bbox
    return bbox.extents(doc.blocks.get(ten))


def _co_khoi(doc, ten):
    b = _bao_khoi(doc, ten)
    return b.size.x, max(b.size.y, .1)


def _tam_khoi(doc, ten):
    c = _bao_khoi(doc, ten).center
    return c.x, c.y
