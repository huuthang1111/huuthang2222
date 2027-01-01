"""Thư viện vẽ hồ sơ: mỗi lệnh vẽ ghi đồng thời vào DXF (R2013, có layer, block, khung nhìn đúng tỷ lệ) và PDF A1.

Dùng:
    from ve import To, DA
    t = To("PCCC", "PC-01", "TÊN BẢN VẼ", hang_muc="NHÀ KHO", ty_le="1:200")
    v = t.nhin(x, y, w, h, tl=200, gx=-5, gy=-5)   # khung nhìn: ô giấy mm (góc dưới trái), tỷ lệ 1:tl, (gx, gy) = toạ độ thật (m) ở góc dưới trái ô
    v.duong([(0,0),(10,0)], "KT-TUONG"); v.chu(5, 5, "chữ", h=2.5); v.kh("SPR", 3, 3)    # toạ độ thật, m; h chữ = mm trên giấy
    t.g  là khung nhìn giấy (đơn vị mm giấy) để vẽ bảng, ghi chú: t.bang(...), t.ghi_chu(...)
    t.luu()
"""
import json, math, os, re
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

GOC = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "HO_SO_MAU_NX_NK"))
DA = json.load(open(os.path.join(GOC, "du-an.json"), encoding="utf-8"))
_F = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
pdfmetrics.registerFont(TTFont("VN", _F % "Regular"))
pdfmetrics.registerFont(TTFont("VNB", _F % "Bold"))
MM = 72 / 25.4
CAP = 0.716  # chiều cao chữ hoa / cỡ chữ

# tên: (màu ACI, màu in RGB, nét mm, kiểu nét)
LOP = {
    "KH-KHUNG": (7, (0, 0, 0), .5, ""), "KH-CHU": (7, (0, 0, 0), .18, ""), "KH-MANH": (8, (.45, .45, .45), .13, ""),
    "KT-TUONG": (7, (0, 0, 0), .5, ""), "KT-COT": (7, (0, 0, 0), .35, ""), "KT-CUA": (4, (0, .35, .5), .25, ""), "KT-MANH": (8, (.4, .4, .4), .13, ""),
    "KT-NET": (7, (0, 0, 0), .25, ""), "KT-TRUC": (1, (.7, .1, .1), .13, "TRUC"), "KT-KT": (3, (.1, .1, .1), .13, ""), "KT-KHUAT": (8, (.35, .35, .35), .18, "KHUAT"),
    "KT-KE": (30, (.55, .35, .1), .2, ""), "KT-DUONG": (8, (.35, .35, .35), .25, ""), "KT-CAY": (82, (.3, .55, .3), .13, ""), "KT-RANH": (6, (.6, 0, .6), .6, "TRUC"),
    "NEN": (9, (.62, .62, .62), .13, ""), "NEN-DAM": (9, (.5, .5, .5), .25, ""), "NEN-CHU": (9, (.5, .5, .5), .13, ""),
    "KC-BT": (7, (0, 0, 0), .4, ""), "KC-THEP": (5, (0, .1, .6), .5, ""), "KC-GIANG": (4, (0, .45, .5), .3, ""), "KC-XAGO": (8, (.4, .4, .4), .13, ""), "KC-MONG": (34, (.45, .25, .05), .35, ""), "KC-COT-THEP": (1, (.8, .1, .1), .35, ""),
    "CC-DAU": (5, (0, .15, .8), .18, ""), "CC-NHANH": (5, (0, .25, .9), .25, ""), "CC-CHINH": (5, (0, 0, .75), .6, ""), "CC-HONG": (1, (.85, 0, 0), .35, ""), "CC-ONG-HONG": (30, (.9, .4, 0), .4, ""),
    "CC-NGOAI": (6, (.65, 0, .65), .5, ""), "CC-TB": (7, (0, 0, 0), .35, ""), "CC-VUNG": (151, (.45, .65, .95), .13, ""), "CC-BATLOI": (1, (.9, 0, 0), .5, "KHUAT"), "CC-NGAM": (5, (0, 0, .75), .5, "KHUAT"),
    "BC-TB": (1, (.85, 0, 0), .25, ""), "BC-CAP": (1, (.9, .25, .25), .25, ""), "BC-TIA": (1, (.9, .2, .2), .18, "TRUC"), "BC-VUNG": (11, (.95, .6, .6), .13, ""),
    "HK-TB": (3, (0, .5, .15), .35, ""), "HK-MAN": (3, (0, .45, .1), .7, "KHUAT"), "HK-GIO": (92, (.1, .6, .4), .3, ""), "HK-CAP": (4, (0, .5, .6), .3, ""),
    "TN-MUI": (3, (0, .6, .1), .35, ""), "TN-CHU": (1, (.85, 0, 0), .18, ""), "TN-DEN": (3, (0, .5, 0), .25, ""), "TN-DIEN": (30, (.85, .45, 0), .2, ""),
    "NC-60": (1, (.9, 0, 0), .8, ""), "NC-45": (3, (0, .65, 0), .8, ""), "NC-90": (30, (.95, .5, 0), .8, ""), "NC-15": (5, (0, .2, .9), .8, ""),
    "BI-BINH": (1, (.8, 0, .1), .25, ""), "BI-VUNG": (11, (.9, .7, .7), .1, "KHUAT"),
    "DI-LUC": (1, (.7, .1, .1), .4, ""), "DI-DK": (5, (.1, .1, .7), .25, "KHUAT"),
}
NET = {"": None, "TRUC": (6, 1.2, .6, 1.2), "KHUAT": (2.2, 1.2)}

# Ký hiệu: danh sách nét, đơn vị mm trên giấy. Mỗi ký hiệu là một BLOCK trong DXF, nên đếm được.
KH = {}


def dn_kh(ten, lop, mo_ta, *net):
    """Định nghĩa ký hiệu. net: ("d",[(x,y)..]) nét; ("k",[(x,y)..]) kín; ("K",[..]) kín tô đặc; ("c",x,y,r) tròn; ("C",x,y,r) tròn đặc; ("t",x,y,chữ,cao); ("a",x,y,r,g1,g2) cung."""
    KH[ten] = (lop, mo_ta, net)


def _cn(a, b):
    return [(-a, -b), (a, -b), (a, b), (-a, b)]


dn_kh("SPR-LEN", "CC-DAU", "Đầu phun sprinkler quay lên, lắp dưới mái", ("c", 0, 0, .8), ("C", 0, 0, .3))
dn_kh("SPR-GIA", "CC-DAU", "Đầu phun sprinkler trong giá đỡ, dưới tấm chắn ngang", ("k", [(-.8, -.6), (.8, -.6), (0, .9)]))
dn_kh("SPR-XUONG", "CC-DAU", "Đầu phun sprinkler quay xuống", ("c", 0, 0, .8), ("d", [(-.8, 0), (.8, 0)]), ("d", [(0, -.8), (0, .8)]))
dn_kh("HONG", "CC-HONG", "Tủ họng nước chữa cháy trong nhà DN50", ("k", _cn(2.2, 1.3)), ("K", [(-2.2, -1.3), (2.2, -1.3), (2.2, 1.3)]))
dn_kh("TRU", "CC-NGOAI", "Trụ nước chữa cháy ngoài nhà", ("c", 0, 0, 1.8), ("K", [(-1.8, 0), (1.8, 0), (0, 1.8)]), ("d", [(-2.8, 0), (2.8, 0)]))
dn_kh("TIEP", "CC-HONG", "Họng tiếp nước từ xe chữa cháy", ("k", [(-2, -1.5), (2, -1.5), (0, 2)]), ("t", 0, -1.1, "TN", 1.2))
dn_kh("HONG2", "CC-HONG", "Họng lấy nước hai cửa DN65 ngoài nhà", ("k", _cn(2, 1.4)), ("t", 0, -.7, "2C", 1.5))
dn_kh("VAN", "CC-TB", "Van khóa", ("k", [(-1.6, -.9), (1.6, .9), (1.6, -.9), (-1.6, .9)]))
dn_kh("VAN-GS", "CC-TB", "Van khóa có công tắc giám sát trạng thái", ("k", [(-1.6, -.9), (1.6, .9), (1.6, -.9), (-1.6, .9)]), ("d", [(0, 0), (0, 1.6)]), ("k", [(-.8, 1.6), (.8, 1.6), (.8, 2.8), (-.8, 2.8)]))
dn_kh("VAN-1C", "CC-TB", "Van một chiều", ("k", [(-1.5, -.9), (-1.5, .9), (1.5, 0)]), ("d", [(1.5, -.9), (1.5, .9)]))
dn_kh("VAN-BD", "CC-TB", "Cụm van báo động (van kiểu ướt)", ("c", 0, 0, 2.2), ("K", [(-1.3, -.8), (-1.3, .8), (1.3, 0)]))
dn_kh("FS", "CC-TB", "Công tắc dòng chảy", ("k", _cn(1.6, 1.2)), ("t", 0, -.65, "FS", 1.3))
dn_kh("PS", "CC-TB", "Công tắc áp lực", ("k", _cn(1.6, 1.2)), ("t", 0, -.65, "PS", 1.3))
dn_kh("AP", "CC-TB", "Đồng hồ áp suất", ("c", 0, 0, 1.3), ("d", [(0, 0), (.8, .8)]))
dn_kh("XK", "CC-TB", "Van xả khí", ("k", [(-1, -1), (1, -1), (1, .4), (-1, .4)]), ("a", 0, .4, 1, 0, 180))
dn_kh("XN", "CC-TB", "Van xả nước, kiểm tra cuối tuyến", ("k", [(-1.2, -.7), (1.2, .7), (1.2, -.7), (-1.2, .7)]), ("t", 0, 1.1, "XN", 1.1))
dn_kh("BOM", "CC-TB", "Máy bơm", ("c", 0, 0, 3), ("K", [(-1.5, -2.2), (-1.5, 2.2), (2.6, 0)]))
dn_kh("LOC-Y", "CC-TB", "Lọc chữ Y", ("k", _cn(1.3, 1)), ("d", [(0, 0), (1.2, -2)]))
dn_kh("KHOP", "CC-TB", "Khớp nối mềm", ("d", [(-1.2, -1), (-1.2, 1)]), ("d", [(1.2, -1), (1.2, 1)]), ("a", 0, -1.3, 1.6, 40, 140), ("a", 0, 1.3, 1.6, 220, 320))

dn_kh("KHOI", "BC-TB", "Đầu báo cháy khói kiểu điểm, địa chỉ", ("c", 0, 0, 1.5), ("t", 0, -.75, "S", 1.5))
dn_kh("NHIET", "BC-TB", "Đầu báo cháy nhiệt kiểu điểm, địa chỉ", ("c", 0, 0, 1.5), ("t", 0, -.75, "H", 1.5))
dn_kh("TIA-P", "BC-TB", "Đầu báo cháy khói tia chiếu, bộ thu phát", ("k", _cn(1.6, 1.2)), ("K", [(-.8, -.7), (-.8, .7), (1, 0)]))
dn_kh("TIA-G", "BC-TB", "Tấm phản xạ của đầu báo khói tia chiếu", ("k", _cn(.7, 1.3)), ("d", [(-.7, -1.3), (.7, 1.3)]))
dn_kh("HUT", "BC-TB", "Đầu báo cháy khói kiểu hút, bộ phân tích", ("k", _cn(2.4, 1.6)), ("t", 0, -.7, "ASD", 1.4))
dn_kh("LO-HUT", "BC-TB", "Lỗ hút của ống lấy mẫu khói", ("c", 0, 0, .6))
dn_kh("NUT", "BC-TB", "Nút ấn báo cháy", ("k", _cn(1.4, 1.4)), ("C", 0, 0, .7))
dn_kh("CHUONG", "BC-TB", "Chuông báo cháy", ("a", 0, -.7, 1.5, 0, 180), ("d", [(-1.5, -.7), (1.5, -.7)]), ("d", [(0, -.7), (0, -1.5)]))
dn_kh("DEN-CHOP", "BC-TB", "Đèn báo cháy", ("c", 0, 0, 1.3), ("d", [(-.9, -.9), (.9, .9)]), ("d", [(-.9, .9), (.9, -.9)]))
dn_kh("TU-BC", "BC-TB", "Trung tâm báo cháy địa chỉ", ("k", _cn(4, 2.4)), ("K", [(-4, -2.4), (4, -2.4), (4, 2.4)]))
dn_kh("TU-HT", "BC-TB", "Tủ hiển thị phụ", ("k", _cn(3, 1.8)), ("t", 0, -.8, "HT", 1.6))
dn_kh("MD-GS", "BC-TB", "Mô đun giám sát đầu vào", ("k", _cn(1.5, 1.2)), ("t", 0, -.65, "MI", 1.3))
dn_kh("MD-DK", "BC-TB", "Mô đun điều khiển đầu ra", ("k", _cn(1.5, 1.2)), ("t", 0, -.65, "MO", 1.3))
dn_kh("MD-CL", "BC-TB", "Mô đun cách ly ngắn mạch", ("k", _cn(1.5, 1.2)), ("t", 0, -.65, "CL", 1.3))
dn_kh("HOP-KT", "BC-TB", "Hộp đấu dây kỹ thuật", ("k", _cn(1.8, 1.4)), ("d", [(-1.8, 1.4), (1.8, -1.4)]))

dn_kh("QUAT", "HK-TB", "Quạt hút khói đặt trên mái", ("c", 0, 0, 3), ("K", [(0, 0), (-1.1, 2.4), (1.1, 2.4)]), ("K", [(0, 0), (-2.6, -.3), (-1.5, -2.1)]), ("K", [(0, 0), (2.6, -.3), (1.5, -2.1)]))
dn_kh("CAP-GIO", "HK-CAP", "Cửa cấp không khí bù tự mở khi có cháy", ("k", _cn(3, 1)), ("K", [(-1.2, 1), (1.2, 1), (0, 3)]))
dn_kh("TU-QUAT", "HK-TB", "Tủ điều khiển quạt hút khói", ("k", _cn(2.2, 1.4)), ("t", 0, -.7, "QK", 1.4))

dn_kh("EXIT", "TN-DEN", "Đèn chỉ dẫn lối ra (EXIT)", ("k", _cn(2.4, 1)), ("t", 0, -.6, "EXIT", 1.2))
dn_kh("HUONG", "TN-DEN", "Đèn chỉ hướng thoát nạn", ("k", _cn(2.4, 1)), ("d", [(-1.6, 0), (1.6, 0)]), ("K", [(.7, -.6), (.7, .6), (1.8, 0)]))
dn_kh("SC", "TN-DIEN", "Đèn chiếu sáng sự cố có ắc quy", ("k", _cn(1.8, .9)), ("C", -.9, 0, .5), ("C", .9, 0, .5))
dn_kh("LOA", "BC-TB", "Loa thông báo", ("k", [(-1, -.6), (0, -.6), (1, -1.4), (1, 1.4), (0, .6), (-1, .6)]))

dn_kh("BINH-BOT", "BI-BINH", "Bình bột chữa cháy ABC xách tay 8 kg", ("K", [(-.9, -1.4), (.9, -1.4), (.9, .7), (-.9, .7)]), ("d", [(0, .7), (0, 1.5), (.9, 1.3)]))
dn_kh("BINH-CO2", "BI-BINH", "Bình khí CO2 xách tay 5 kg", ("k", [(-.9, -1.4), (.9, -1.4), (.9, .7), (-.9, .7)]), ("d", [(0, .7), (0, 1.5), (.9, 1.3)]), ("t", 0, -.9, "C", 1.2))
dn_kh("BINH-XE", "BI-BINH", "Bình bột chữa cháy ABC có bánh xe 35 kg", ("K", _cn(1.5, 1.5)), ("c", -1, -2, .5), ("c", 1, -2, .5))
dn_kh("TU-PD", "BI-BINH", "Tủ dụng cụ phá dỡ thô sơ", ("k", _cn(2, 1.5)), ("t", 0, -.7, "PD", 1.5))


def rong(s, h, dam=False):
    return pdfmetrics.stringWidth(s, "VNB" if dam else "VN", h / CAP)


def xuong_dong(s, h, w, dam=False):
    kq = []
    for doan in str(s).split("\n"):
        d = ""
        for tu in doan.split(" "):
            t = (d + " " + tu) if d else tu
            if rong(t, h, dam) > w and d:
                kq.append(d)
                d = tu
            else:
                d = t
        kq.append(d)
    return kq


class Nhin:
    def __init__(s, t, x, y, w, h, tl, gx, gy, k, cat=True):
        s.t, s.x, s.y, s.w, s.h, s.tl, s.gx, s.gy = t, x, y, w, h, tl, gx, gy
        s.k = k                        # mm thật cho 1 đơn vị vẽ (m -> 1000, mm giấy -> 1)
        s.cat = cat
        s.giay = tl is None
        s.sp = t.doc.paperspace() if s.giay else t.doc.modelspace()
        s.ts = 1 if s.giay else tl     # mm giấy -> mm DXF
        s.ox, s.oy = (0, 0) if s.giay else (t._ox - gx * k, -gy * k)

    # chuyển toạ độ
    def _d(s, p): return (p[0] * s.k + s.ox, p[1] * s.k + s.oy)
    def _p(s, p):
        if s.giay: return (p[0] * MM, p[1] * MM)
        return ((s.x + (p[0] - s.gx) * s.k / s.tl) * MM, (s.y + (p[1] - s.gy) * s.k / s.tl) * MM)

    def _bat(s, lop, net=None, mau=None, kieu=None):
        c = s.t.c
        c.saveState()
        if s.cat and not s.giay:
            p = c.beginPath(); p.rect(s.x * MM, s.y * MM, s.w * MM, s.h * MM); c.clipPath(p, stroke=0, fill=0)
        _, rgb, lw, k = LOP[lop]
        k = kieu if kieu is not None else k
        c.setStrokeColorRGB(*(mau or rgb)); c.setFillColorRGB(*(mau or rgb)); c.setLineWidth((net or lw) * MM)
        c.setLineJoin(1)
        if NET[k]: c.setDash([a * MM for a in NET[k]])
        return c

    def _at(s, lop, mau=None, net=None, kieu=None):
        a = {"layer": lop}
        if mau: a["true_color"] = ezdxf.colors.rgb2int([int(255 * v) for v in mau])
        if net: a["lineweight"] = min((v for v in (13, 18, 20, 25, 30, 35, 40, 50, 60, 70, 80, 90, 100)), key=lambda v: abs(v - net * 100))
        if kieu is not None: a["linetype"] = kieu or "CONTINUOUS"
        return a

    def duong(s, ds, lop="KT-NET", kin=False, net=None, mau=None, kieu=None):
        """Đường gấp khúc qua các điểm."""
        s.sp.add_lwpolyline([s._d(p) for p in ds], close=kin, dxfattribs=s._at(lop, mau, net, kieu))
        c = s._bat(lop, net, mau, kieu); p = c.beginPath(); q = [s._p(a) for a in ds]
        p.moveTo(*q[0]); [p.lineTo(*a) for a in q[1:]]
        if kin: p.close()
        c.drawPath(p); c.restoreState()

    def chu_nhat(s, x1, y1, x2, y2, lop="KT-NET", **k):
        s.duong([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], lop, True, **k)

    def to_mau(s, ds, lop="KT-NET", mau=None, duc=1.0):
        """Tô đặc một đa giác."""
        h = s.sp.add_hatch(dxfattribs=s._at(lop, mau)); h.paths.add_polyline_path([s._d(p) for p in ds], is_closed=True)
        if not mau: h.dxf.color = LOP[lop][0]
        if duc < 1: h.transparency = 1 - duc
        c = s._bat(lop, None, mau); c.setFillAlpha(duc); p = c.beginPath(); q = [s._p(a) for a in ds]
        p.moveTo(*q[0]); [p.lineTo(*a) for a in q[1:]]; p.close(); c.drawPath(p, stroke=0, fill=1); c.restoreState()

    def to_cn(s, x1, y1, x2, y2, lop="KT-NET", mau=None, duc=1.0):
        s.to_mau([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], lop, mau, duc)

    def gach(s, ds, lop="KT-MANH", buoc=2.0, goc=45):
        """Gạch chéo đa giác, bước tính theo mm giấy."""
        h = s.sp.add_hatch(dxfattribs={"layer": lop, "color": LOP[lop][0]})
        h.set_pattern_fill("ANSI31", scale=buoc / 3.175 * s.ts, angle=goc - 45)
        h.paths.add_polyline_path([s._d(p) for p in ds], is_closed=True)
        c = s._bat(lop); q = [s._p(a) for a in ds]; p = c.beginPath(); p.moveTo(*q[0]); [p.lineTo(*a) for a in q[1:]]; p.close()
        c.clipPath(p, stroke=0, fill=0); g = math.radians(goc); xs = [a[0] for a in q]; ys = [a[1] for a in q]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; R = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 1
        n = int(R / (buoc * MM)) + 1
        for i in range(-n, n + 1):
            dx, dy = -math.sin(g) * i * buoc * MM, math.cos(g) * i * buoc * MM
            c.line(cx + dx - R * math.cos(g), cy + dy - R * math.sin(g), cx + dx + R * math.cos(g), cy + dy + R * math.sin(g))
        c.restoreState()

    def tron(s, x, y, r, lop="KT-NET", dac=False, net=None, mau=None, kieu=None):
        X, Y = s._d((x, y)); s.sp.add_circle((X, Y), r * s.k, dxfattribs=s._at(lop, mau, net, kieu))
        if dac:
            h = s.sp.add_hatch(color=LOP[lop][0], dxfattribs=s._at(lop, mau)); h.paths.add_edge_path().add_arc((X, Y), r * s.k, 0, 360)
        c = s._bat(lop, net, mau, kieu); a, b = s._p((x, y)); rr = r * s.k / (s.tl or 1) * MM
        c.circle(a, b, rr, stroke=1, fill=1 if dac else 0); c.restoreState()

    def cung(s, x, y, r, g1, g2, lop="KT-NET", net=None, kieu=None):
        s.sp.add_arc(s._d((x, y)), r * s.k, g1, g2, dxfattribs=s._at(lop, None, net, kieu))
        c = s._bat(lop, net, None, kieu); a, b = s._p((x, y)); rr = r * s.k / (s.tl or 1) * MM
        c.arc(a - rr, b - rr, a + rr, b + rr, g1, (g2 - g1) % 360 or 360); c.restoreState()

    def chu(s, x, y, txt, h=2.5, can="trai", lop="KH-CHU", goc=0, dam=False, mau=None, w=None, nen=False, dong=1.6):
        """Chữ; h = chiều cao chữ hoa, mm trên giấy. can: trai|giua|phai. w (mm giấy): tự xuống dòng. y là chân dòng đầu. nen=True: nền trắng phía sau."""
        ds = xuong_dong(txt, h, w, dam) if w else str(txt).split("\n")
        g = math.radians(goc); u = s.ts / s.k
        for i, d in enumerate(ds):
            if not d: continue
            X, Y = x + math.sin(g) * i * h * dong * u, y - math.cos(g) * i * h * dong * u
            st = "VN_DAM" if dam else "VN"
            e = s.sp.add_text(d, height=h * s.ts, rotation=goc, dxfattribs={**s._at(lop, mau), "style": st})
            e.set_placement(s._d((X, Y)), align={"trai": TA.LEFT, "giua": TA.CENTER, "phai": TA.RIGHT}[can])
            c = s._bat(lop, None, mau); a, b = s._p((X, Y)); c.translate(a, b); c.rotate(goc); f = "VNB" if dam else "VN"; c.setFont(f, h / CAP * MM)
            if nen:
                wd = rong(d, h, dam) * MM; x0 = {"trai": 0, "giua": -wd / 2, "phai": -wd}[can]
                c.saveState(); c.setFillColorRGB(1, 1, 1); c.rect(x0 - .4 * MM, -.5 * MM, wd + .8 * MM, (h + 1) * MM, stroke=0, fill=1); c.restoreState()
            {"trai": c.drawString, "giua": c.drawCentredString, "phai": c.drawRightString}[can](0, 0, d)
            c.restoreState()
        return len(ds)

    def kh(s, ten, x, y, goc=0, k=1.0, dem=True):
        """Đặt ký hiệu thiết bị; được đếm vào t.dem."""
        lop, mt, net = KH[ten]
        b = s.t.doc.blocks
        if ten not in b:
            bl = b.new(ten)
            for n in net:
                a = {"layer": lop}
                if n[0] in "dkK":
                    bl.add_lwpolyline(n[1], close=n[0] != "d", dxfattribs=a)
                    if n[0] == "K": h = bl.add_hatch(color=LOP[lop][0], dxfattribs=a); h.paths.add_polyline_path(n[1], is_closed=True)
                elif n[0] in "cC":
                    bl.add_circle((n[1], n[2]), n[3], dxfattribs=a)
                    if n[0] == "C": h = bl.add_hatch(color=LOP[lop][0], dxfattribs=a); h.paths.add_edge_path().add_arc((n[1], n[2]), n[3], 0, 360)
                elif n[0] == "a": bl.add_arc((n[1], n[2]), n[3], n[4], n[5], dxfattribs=a)
                elif n[0] == "t": bl.add_text(n[3], height=n[4], dxfattribs={**a, "style": "VN"}).set_placement((n[1], n[2]), align=TA.CENTER)
        s.sp.add_blockref(ten, s._d((x, y)), dxfattribs={"layer": lop, "xscale": k * s.ts, "yscale": k * s.ts, "rotation": goc})
        c = s._bat(lop); a, bb = s._p((x, y)); c.translate(a, bb); c.rotate(goc); c.scale(k * MM, k * MM); c.setLineWidth(LOP[lop][2])
        for n in net:
            if n[0] in "dkK":
                p = c.beginPath(); p.moveTo(*n[1][0]); [p.lineTo(*q) for q in n[1][1:]]
                if n[0] != "d": p.close()
                c.drawPath(p, stroke=1, fill=1 if n[0] == "K" else 0)
            elif n[0] in "cC": c.circle(n[1], n[2], n[3], stroke=1, fill=1 if n[0] == "C" else 0)
            elif n[0] == "a": c.arc(n[1] - n[3], n[2] - n[3], n[1] + n[3], n[2] + n[3], n[4], n[5] - n[4])
            elif n[0] == "t": c.setFont("VN", n[4] / CAP); c.drawCentredString(n[1], n[2], n[3])
        c.restoreState()
        s.t.kh_dung[ten] = mt
        if dem: s.t.dem[ten] = s.t.dem.get(ten, 0) + 1

    def _kt(s, a, b, base, goc, txt):
        u = s.ts / s.k
        try:
            d = s.sp.add_linear_dim(base=s._d(base), p1=s._d(a), p2=s._d(b), angle=goc, text=txt or "<>", dimstyle="VN", override={"dimtxt": 1.8 * s.ts, "dimasz": 0, "dimtsz": 1.0 * s.ts, "dimexo": 1.5 * s.ts, "dimexe": 1 * s.ts, "dimgap": .6 * s.ts}, dxfattribs={"layer": "KT-KT"})
            d.render()
        except Exception as e: print("dim", e)
        if goc == 0: p1, p2 = (a[0], base[1]), (b[0], base[1])
        else: p1, p2 = (base[0], a[1]), (base[0], b[1])
        c = s._bat("KT-KT"); P1, P2, A, B = s._p(p1), s._p(p2), s._p(a), s._p(b); c.line(*P1, *P2)
        for P, Q in ((P1, A), (P2, B)):
            c.line(P[0] - .7 * MM, P[1] - .7 * MM, P[0] + .7 * MM, P[1] + .7 * MM)
            dx, dy = Q[0] - P[0], Q[1] - P[1]; L = math.hypot(dx, dy)
            if L > 2 * MM: c.line(P[0] - dx / L * MM, P[1] - dy / L * MM, Q[0] - dx / L * 1.5 * MM, Q[1] - dy / L * 1.5 * MM)
        L = abs(a[0] - b[0]) if goc == 0 else abs(a[1] - b[1]); t = txt or f"{round(L * s.k):d}"
        h = 1.8; dai = L * s.k / (s.tl or 1)
        if rong(t, h) > dai - .4: h = max(1.2, h * (dai - .4) / rong(t, h)) if dai > 3 else 1.2
        mx, my = (P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2; c.translate(mx, my)
        if goc: c.rotate(90)
        wd = rong(t, h) * MM; c.saveState(); c.setFillColorRGB(1, 1, 1); c.rect(-wd / 2 - .3 * MM, .5 * MM, wd + .6 * MM, (h + .4) * MM, stroke=0, fill=1); c.restoreState()
        c.setFont("VN", h / CAP * MM); c.drawCentredString(0, .7 * MM, t); c.restoreState()

    def ktn(s, xs, y, y0=None, txt=None):
        """Chuỗi kích thước ngang qua các hoành độ xs tại cao độ y; y0: chân đường gióng."""
        xs = list(xs); y0 = y if y0 is None else y0
        for i, (a, b) in enumerate(zip(xs, xs[1:])): s._kt((a, y0), (b, y0), (a, y), 0, txt[i] if isinstance(txt, list) else txt)

    def ktd(s, ys, x, x0=None, txt=None):
        """Chuỗi kích thước đứng."""
        ys = list(ys); x0 = x if x0 is None else x0
        for i, (a, b) in enumerate(zip(ys, ys[1:])): s._kt((x0, a), (x0, b), (x, a), 90, txt[i] if isinstance(txt, list) else txt)

    def truc(s, ten, x, y, r=4):
        """Vòng tròn tên trục, r mm giấy."""
        u = s.ts / s.k; s.tron(x, y, r * u, "KT-TRUC", kieu="", net=.25, mau=(0, 0, 0)); s.chu(x, y - 1.25 * u, ten, 2.5, "giua", dam=True)

    def cao_do(s, x, y, txt, phai=True):
        """Ký hiệu cao độ trên mặt cắt."""
        u = s.ts / s.k; d = 1 if phai else -1
        s.duong([(x, y), (x - 1.5 * u, y + 2 * u), (x + 1.5 * u, y + 2 * u)], "KT-KT", True); s.duong([(x - 1.5 * u * d, y + 2 * u), (x + 12 * u * d, y + 2 * u)], "KT-KT")
        s.chu(x + 6 * u * d, y + 2.7 * u, txt, 2, "giua")

    def dan(s, x, y, x2, y2, txt, h=2, w=None, mau=None, lop="KH-CHU"):
        """Đường dẫn ghi chú từ (x, y) tới (x2, y2), có chấm ở gốc; chữ đặt ở cuối."""
        u = s.ts / s.k; phai = x2 >= x; dai = max(rong(d, h) for d in (xuong_dong(txt, h, w) if w else txt.split("\n")))
        xe = x2 + (dai + 1) * u * (1 if phai else -1); s.duong([(x, y), (x2, y2), (xe, y2)], "KT-MANH", net=.13, mau=mau or (0, 0, 0)); s.tron(x, y, .45 * u, "KT-MANH", True, mau=mau or (0, 0, 0))
        n = len(xuong_dong(txt, h, w)) if w else txt.count("\n") + 1
        s.chu(min(x2, xe) + .5 * u, y2 + (.7 + (n - 1) * h * 1.6) * u, txt, h, lop=lop, w=w, mau=mau)

    def mui(s, ds, lop="TN-MUI", h=3, net=None):
        """Đường gấp khúc có mũi tên đặc ở cuối; h = dài mũi tên mm giấy."""
        u = s.ts / s.k; (x1, y1), (x2, y2) = ds[-2], ds[-1]; L = math.hypot(x2 - x1, y2 - y1) or 1; a, b = (x2 - x1) / L, (y2 - y1) / L
        e = (x2 - a * h * u, y2 - b * h * u); s.duong(list(ds[:-1]) + [e], lop, net=net); w = h * .33 * u
        s.to_mau([(x2, y2), (e[0] - b * w, e[1] + a * w), (e[0] + b * w, e[1] - a * w)], lop)

    def tieu_de(s, txt, tl=True, x=None, y=None):
        """Tên hình đặt giữa, ngay dưới ô khung nhìn."""
        X = (s.x + s.w / 2) if x is None else x; Y = (s.y - 7) if y is None else y
        s.t.g.chu(X, Y, txt, 3.5, "giua", dam=True); w = rong(txt, 3.5, True)
        s.t.g.duong([(X - w / 2 - 3, Y - 1.8), (X + w / 2 + 3, Y - 1.8)], "KH-KHUNG")
        if tl and s.tl: s.t.g.chu(X, Y - 5.5, f"TỶ LỆ 1:{s.tl}", 2.2, "giua")


class To:
    W, H = 841, 594
    X0, Y0, X1, Y1 = 20, 10, 831, 584     # khung trong
    KT = 75                               # bề rộng cột khung tên bên phải
    """Vùng vẽ dùng được: x từ 20 đến 756, y từ 10 đến 584 (mm giấy)."""

    def __init__(s, bo, so, ten, hang_muc="", ty_le="", tong=None):
        s.bo, s.so, s.ten, s.hang_muc, s.ty_le = bo, so, ten, hang_muc, ty_le
        s.dem, s.kh_dung, s._ox, s._vp = {}, {}, 0, []
        d = s.doc = ezdxf.new("R2013", setup=False); d.units = ezdxf.units.MM
        d.header["$LTSCALE"] = 1; d.header["$PSLTSCALE"] = 1
        d.styles.add("VN", font="arial.ttf"); d.styles.add("VN_DAM", font="arialbd.ttf")
        d.linetypes.add("TRUC", pattern=[9.0, 6.0, -1.2, .6, -1.2], description="Truc ____ _ ____"); d.linetypes.add("KHUAT", pattern=[3.4, 2.2, -1.2], description="Khuat __ __")
        for n, (aci, rgb, lw, k) in LOP.items():
            l = d.layers.add(n, color=aci, linetype=k or "CONTINUOUS", lineweight=min((13, 18, 20, 25, 30, 35, 40, 50, 60, 70, 80), key=lambda v: abs(v - lw * 100)))
            if aci != 7: l.rgb = tuple(int(255 * v) for v in rgb)
        d.layers.add("VIEWPORT", color=8).dxf.plot = 0
        ds = d.dimstyles.new("VN"); ds.dxf.dimtxsty = "VN"; ds.dxf.dimdec = 0; ds.dxf.dimtad = 1; ds.dxf.dimclrt = 7; ds.dxf.dimtih = 0; ds.dxf.dimtoh = 0; ds.dxf.dimrnd = 1
        d.paperspace().page_setup(size=(s.W, s.H), margins=(0, 0, 0, 0), units="mm")
        s.thu = os.path.join(GOC, "01_BAN_VE_DXF", bo); os.makedirs(s.thu, exist_ok=True)
        s.pdf = os.path.join(GOC, "02_PDF", "_to", f"{so}.pdf"); os.makedirs(os.path.dirname(s.pdf), exist_ok=True)
        s.c = canvas.Canvas(s.pdf, pagesize=(s.W * MM, s.H * MM), invariant=1); s.c.setTitle(f"{so} {ten}")
        s.g = Nhin(s, 0, 0, s.W, s.H, None, 0, 0, 1)
        s._khung()

    def nhin(s, x, y, w, h, tl, gx, gy, k=1000, khung=False):
        """Khung nhìn: ô giấy (x, y, w, h) mm; tỷ lệ 1:tl; (gx, gy) toạ độ thật tại góc dưới trái. k=1000: đơn vị vẽ là m; k=1: mm."""
        v = Nhin(s, x, y, w, h, tl, gx, gy, k)
        W, H = w * tl, h * tl; cx, cy = s._ox + W / 2, H / 2
        p = s.doc.paperspace().add_viewport(center=(x + w / 2, y + h / 2), size=(w, h), view_center_point=(cx, cy), view_height=H); p.dxf.layer = "VIEWPORT"
        s._ox += W * 1.15 + 1000
        if khung: s.g.chu_nhat(x, y, x + w, y + h, "KH-MANH")
        return v

    def _khung(s):
        g = s.g; g.chu_nhat(0, 0, s.W, s.H, "KH-MANH"); g.chu_nhat(s.X0, s.Y0, s.X1, s.Y1, "KH-KHUNG", net=.7)
        x = s.X1 - s.KT; X = s.X1; g.duong([(x, s.Y0), (x, s.Y1)], "KH-KHUNG")
        def o(y1, y2, nhan, txt, h=2.5, dam=True):
            g.duong([(x, y1), (X, y1)], "KH-CHU"); g.chu(x + 2, y2 - 4, nhan, 1.8)
            n = len(xuong_dong(txt, h, s.KT - 6, dam)); g.chu((x + X) / 2, (y1 + y2 - 4) / 2 + (n - 1) * h * .8 - h / 2, txt, h, "giua", dam=dam, w=s.KT - 6)
        o(210, 236, "CHỦ ĐẦU TƯ:", DA["chu_dau_tu"]); o(178, 210, "CÔNG TRÌNH:", DA["ten"]); o(154, 178, "ĐỊA ĐIỂM:", DA["dia_diem"], 2.2, False)
        o(132, 154, "ĐƠN VỊ TƯ VẤN THIẾT KẾ:", DA["tu_van"]); g.duong([(x, 236), (X, 236)], "KH-CHU")
        ys = [132, 124, 116, 108, 100, 92]
        for i, a in enumerate(["GIÁM ĐỐC", "CHỦ NHIỆM THIẾT KẾ", "CHỦ TRÌ BỘ MÔN", "THIẾT KẾ", "KIỂM TRA"]):
            g.chu(x + 2, ys[i] - 5.2, a, 1.8); g.chu(x + 37, ys[i] - 5.2, "[Họ tên, chữ ký]", 1.8, mau=(.5, .5, .5)); g.duong([(x, ys[i + 1]), (X, ys[i + 1])], "KH-CHU")
        g.duong([(x + 35, 132), (x + 35, 92)], "KH-MANH")
        o(78, 92, "HẠNG MỤC:", s.hang_muc or "TOÀN CÔNG TRÌNH", 2.5); o(46, 78, "TÊN BẢN VẼ:", s.ten, 3)
        g.duong([(x, 34), (X, 34)], "KH-CHU"); g.duong([(x + 40, 34), (x + 40, 46)], "KH-CHU"); g.chu(x + 2, 42.5, "BƯỚC THIẾT KẾ:", 1.6); g.chu(x + 20, 36.5, "BẢN VẼ THI CÔNG", 2, "giua", dam=True); g.chu(x + 42, 42.5, "NGÀY:", 1.6); g.chu(x + 57, 36.5, DA["ngay"], 2.2, "giua", dam=True)
        g.duong([(x, 22), (X, 22)], "KH-CHU"); g.duong([(x + 40, 22), (x + 40, 34)], "KH-CHU"); g.chu(x + 2, 30.5, "TỶ LỆ:", 1.6); g.chu(x + 20, 24.5, s.ty_le or "-", 2.5, "giua", dam=True); g.chu(x + 42, 30.5, "LẦN XUẤT BẢN:", 1.6); g.chu(x + 57, 24.5, "00", 2.5, "giua", dam=True)
        g.chu(x + 2, 18.5, "SỐ BẢN VẼ:", 1.6); g.chu(x + 42, 12.8, s.so, 4.2, "giua", dam=True)
        g.chu(x + 3, 576, "HỒ SƠ MẪU", 3.2, dam=True, mau=(.75, 0, 0)); g.chu(x + 3, 571, "Ô trong ngoặc vuông do chủ đầu tư, tư vấn điền.", 1.7, mau=(.4, .4, .4))

    def ghi_chu(s, x, y, tieu_de, dong, w=180, h=2.2, cot=None):
        """Khối ghi chú trên giấy từ (x, y) đi xuống. dong: danh sách chuỗi. Trả về y cuối."""
        if tieu_de: s.g.chu(x, y, tieu_de, h * 1.25, dam=True); y -= h * 2.4
        for d in dong:
            dam = d.startswith("**"); d = d.strip("*"); n = s.g.chu(x, y, d, h, w=w, dam=dam); y -= n * h * 1.6 + h * .45
        return y

    def bang(s, x, y, cot, hang, h=2, tieu_de=None, dau=True, can=None, cao_min=None, dem_y=True):
        """Bảng trên giấy. (x, y) góc trên trái; cot: bề rộng mm; hang: danh sách hàng (hàng đầu là tiêu đề nếu dau). Chữ tự xuống dòng. Trả về y đáy."""
        g = s.g; can = can or ["trai"] * len(cot); W = sum(cot)
        if tieu_de: g.chu(x + W / 2, y + 2, tieu_de, h * 1.3, "giua", dam=True)
        g.duong([(x, y), (x + W, y)], "KH-KHUNG", net=.35); y0 = y
        for i, r in enumerate(hang):
            dd = dau and i == 0; gop = len(r) == 1
            ds = [xuong_dong(v, h, (W if gop else cot[j]) - 2, dd or gop) for j, v in enumerate(r)]
            H = max(max(len(d) for d in ds) * h * 1.6 + h * .9, cao_min or 0)
            if dd or gop: g.to_cn(x, y - H, x + W, y, "KH-MANH", (.9, .92, .95) if dd else (.96, .96, .93))
            X = x
            for j, d in enumerate(ds):
                cw = W if gop else cot[j]; c = "giua" if dd else ("trai" if gop else can[j]); tx = {"trai": X + 1, "giua": X + cw / 2, "phai": X + cw - 1}[c]
                yy = y - (H - len(d) * h * 1.6) / 2 - h * 1.25
                g.chu(tx, yy, "\n".join(d), h, c, dam=dd or gop); X += cw
            y -= H; g.duong([(x, y), (x + W, y)], "KH-MANH")
            X = x
            if not gop:
                for cw in cot[:-1]: X += cw; g.duong([(X, y), (X, y + H)], "KH-MANH")
        g.chu_nhat(x, y, x + W, y0, "KH-KHUNG", net=.35); return y

    def chu_thich(s, x, y, w=90, them=(), h=2.0, buoc=6.0, tieu_de="CHÚ THÍCH KÝ HIỆU"):
        """Bảng ký hiệu đã dùng trên tờ. them: [("lop", "mô tả")] cho các loại đường. Gọi sau khi vẽ xong. Trả về y đáy."""
        s.g.chu(x, y, tieu_de, 2.8, dam=True); y -= 6.5; dd = dict(s.dem)
        for t, mt in list(s.kh_dung.items()):
            s.g.kh(t, x + 5, y + .8, dem=False); n = s.g.chu(x + 13, y, mt, h, w=w - 14); y -= max(buoc, n * h * 1.6 + 2)
        for lop, mt in them:
            s.g.duong([(x, y + .8), (x + 11, y + .8)], lop); n = s.g.chu(x + 13, y, mt, h, w=w - 14); y -= max(buoc, n * h * 1.6 + 2)
        s.dem = dd; return y

    def luu(s):
        f = os.path.join(s.thu, f"{s.so}.dxf"); s.doc.saveas(f); s.c.showPage(); s.c.save()
        p = os.path.join(GOC, "02_PDF", "_to", f"{s.so}.json")
        json.dump({"bo": s.bo, "so": s.so, "ten": s.ten, "hang_muc": s.hang_muc, "ty_le": s.ty_le, "dem": s.dem}, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(s.so, s.ten, s.dem or "")


def anh(so, ra, dpi=60, vung=None):
    """Xem tờ PDF ra PNG. vung: (x1, y1, x2, y2) mm giấy tính từ góc dưới trái."""
    import pymupdf
    d = pymupdf.open(os.path.join(GOC, "02_PDF", "_to", f"{so}.pdf")); p = d[0]
    clip = pymupdf.Rect(vung[0] * MM, (594 - vung[3]) * MM, vung[2] * MM, (594 - vung[1]) * MM) if vung else None
    p.get_pixmap(dpi=dpi, clip=clip).save(ra)
