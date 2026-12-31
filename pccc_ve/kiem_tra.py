"""Soát máy một hay nhiều tệp DXF do pccc_ve tạo. Đọc lại từ DXF, không tin số liệu lúc vẽ.
  python -m pccc_ve.kiem_tra DU-AN.json TEP.dxf...
Mức: LOI phải sửa; XEM cần người đọc xét. Có LOI thì mã thoát 1.
"""
import json
import math
import pathlib
import re
import sys

import ezdxf
from shapely.geometry import LineString, Point, box
from shapely.strtree import STRtree

from . import bo_tri
from .ban_ve import _co_khoi, _tam_khoi, rong_chu
from .ky_hieu import KY_HIEU
from .tieu_chuan import TieuChuan

TU_CAM = [
    (r"(?<!\w)(KHÔNG ĐẠT|ĐẠT)(?!\w)|[Đđ]ạt yêu cầu|KẾT LUẬN|(?<![\w.])OK(?![\w.])", "từ kết luận thay cán bộ"),
    (r"(?i)giả thiết|giả định|tạm tính", "số giả định"),
    (r"(?i)catalog|đặt hàng|nhà cung cấp|\bvendor\b|\bsupplier\b", "sắp đặt hãng"),
    (r"TCVN ?3890|TCVN ?5738|TCVN ?4513|136/2020|27/2001", "căn cứ hết hiệu lực"),
    (r"\bTODO\b|\bXXX\b", "ghi chú làm việc"),
]
CAN_TUYEN = {"BC": ("BC_CAP",), "CC": ("CC_ONG", "CC_THIET_BI")}
KHONG_CAN = {"BC_CUOI_DUONG"}
TREN_TRAN = {"BC_DAU_KHOI", "BC_DAU_NHIET", "CC_SPK_XUONG", "CC_DAU_PHUN_KHI", "CC_DAU_PHUN_BOT", "HK_MIENG_HUT"}


class SoatTep:
    def __init__(self, du_an, tep):
        self.da = json.loads(pathlib.Path(du_an).read_text("utf-8"))
        self.tc = TieuChuan(self.da.get("tieu_chuan"))
        self.doc = ezdxf.readfile(tep)
        self.ten = pathlib.Path(tep).name
        self.kq, self.moi_tb = [], []
        self.vung = {k[len("PCCC_VUNG_"):]: json.loads(v) for k, v in self.doc.header.custom_vars if k.startswith("PCCC_VUNG_")}

    def bao(self, muc, noi, loi):
        self.kq.append((muc, self.ten, noi, loi))

    def chay(self):
        self.to_in()
        self.tu_ngu()
        for ma, v in self.vung.items():
            self._doc_vung(ma, v)
            self.trung()
            self.noi_tuyen()
            tang = next((t for t in self.da["tang"] if t["ma"] == ma or ma.startswith(t["ma"] + "_")), None)
            if tang:
                self.moi_tb += [(tang["ma"], self.ten, ma, t) for t in self.tb]
                self.cot_chan_cua(tang)
            if tang and self.tb:
                self.trong_phong(tang)
                self.phu(tang)
        return self.kq

    # --- tờ in --------------------------------------------------------------
    def to_in(self):
        tren_to = set()
        ten_to = [n for n in self.doc.layouts.names_in_taborder() if n != "Model"]
        if not ten_to:
            self.bao("LOI", "tệp", "không có tờ in nào")
        for n in ten_to:
            ps = self.doc.layouts.get(n)
            W, H = ps.dxf.paper_width, ps.dxf.paper_height
            hop = []
            for e in ps.query("TEXT"):
                b = _hop_text(e)
                if b[0] < 0 or b[1] < 0 or b[2] > W or b[3] > H:
                    self.bao("LOI", n, f"chữ vượt tờ: {e.dxf.text}")
                hop.append((e.dxf.text, b))
            self._de_chu(n, hop)
            so_do = {e.dxf.name for e in ps.query("INSERT")}
            for vp in ps.query("VIEWPORT"):
                if vp.dxf.id == 1:
                    continue
                k = vp.dxf.view_height / vp.dxf.height
                c, w, h = vp.dxf.view_center_point, vp.dxf.width * k / 2, vp.dxf.view_height / 2
                nhin = box(c.x - w, c.y - h, c.x + w, c.y + h)
                for ma, v in self.vung.items():
                    q = box(*[a + v["goc"][i % 2] for i, a in enumerate(v["khung"])])
                    if nhin.intersection(q).area > .5 * q.area:
                        tren_to.add(ma)
                        if abs(k - v["ti_le"]) > .01:
                            self.bao("LOI", n, f"khung nhìn 1:{k:.1f} khác tỷ lệ ghi 1:{v['ti_le']}")
                thay = {e.dxf.name for e in self.doc.modelspace().query("INSERT")
                        if e.dxf.name in KY_HIEU and nhin.covers(Point(e.dxf.insert.x, e.dxf.insert.y))}
                for t in sorted(thay - so_do):
                    self.bao("LOI", n, f"ký hiệu {t} không có trong bảng chú thích")
        for ma in set(self.vung) - tren_to:
            self.bao("LOI", ma, "vùng vẽ không nằm trên tờ in nào")

    def tu_ngu(self):
        for lay in self.doc.layouts:
            for e in lay.query("TEXT MTEXT"):
                s = e.dxf.text if e.dxftype() == "TEXT" else e.plain_text()
                for mau, ly in TU_CAM:
                    if re.search(mau, s):
                        self.bao("LOI", lay.name, f"{ly}: \"{s}\"")
                if s.startswith("BẢN NHÁP"):
                    self.bao("XEM", lay.name, "tờ còn trị số tiêu chuẩn chờ đối chiếu bản gốc")

    # --- mô hình ---------------------------------------------------------------
    def _doc_vung(self, ma, v):
        self.ma, self.k = ma, v["ti_le"]
        gx, gy = v["goc"]
        q = box(*[a + v["goc"][i % 2] for i, a in enumerate(v["khung"])])
        self.tb, self.net, chu = [], {}, []
        for e in self.doc.modelspace():
            t = e.dxftype()
            if t == "INSERT" and e.dxf.name in KY_HIEU:
                p = e.dxf.insert
                if q.covers(Point(p.x, p.y)):
                    co, tam = _co_khoi(self.doc, e.dxf.name), ezdxf.math.Vec2(_tam_khoi(self.doc, e.dxf.name))
                    c = tam.rotate_deg(e.dxf.rotation) * e.dxf.xscale
                    a = math.radians(e.dxf.rotation)
                    r = [abs(math.cos(a)), abs(math.sin(a))]
                    w, h = (co[0] * r[0] + co[1] * r[1]) * e.dxf.xscale / 2, (co[0] * r[1] + co[1] * r[0]) * e.dxf.xscale / 2
                    x, y = p.x - gx, p.y - gy
                    self.tb.append((e.dxf.name, x, y, box(x + c.x - w, y + c.y - h, x + c.x + w, y + c.y + h)))
            elif t == "LWPOLYLINE" and e.dxf.layer in ("BC_CAP", "CC_ONG", "CC_THIET_BI", "HK_ONG", "TN_CAP"):
                L = [(x - gx, y - gy) for x, y in e.get_points("xy")]
                if q.covers(Point(L[0][0] + gx, L[0][1] + gy)) and len(L) > 1:
                    self.net.setdefault(e.dxf.layer, []).append(LineString(L))
            elif t == "TEXT":
                b = _hop_text(e)
                if q.covers(Point(b[0], b[1])):
                    chu.append((e.dxf.text, b))
        self._de_chu(ma, chu)
        if self.tb:
            cay = STRtree([t[3] for t in self.tb])
            for s, b in chu:
                h = box(b[0] - gx, b[1] - gy, b[2] - gx, b[3] - gy)
                for j in cay.query(h):
                    if h.intersection(self.tb[j][3]).area > .15 * min(h.area, self.tb[j][3].area):
                        self.bao("XEM", ma, f"chữ \"{s}\" đè {self.tb[j][0]}")

    def _de_chu(self, noi, ds):
        hop = [box(*b) for _, b in ds]
        cay = STRtree(hop)
        for i, h in enumerate(hop):
            for j in cay.query(h):
                if j > i and h.intersection(hop[j]).area > .15 * min(h.area, hop[j].area):
                    self.bao("XEM", noi, f"chữ đè: \"{ds[i][0]}\" và \"{ds[j][0]}\"")

    def trung(self):
        cay = STRtree([t[3] for t in self.tb]) if self.tb else None
        for i, (n, x, y, b) in enumerate(self.tb):
            for j in cay.query(b):
                if j > i and b.intersection(self.tb[j][3]).area > .2 * min(b.area, self.tb[j][3].area):
                    self.bao("LOI", self.ma, f"{n} và {self.tb[j][0]} chồng nhau tại ({x:.0f}, {y:.0f})")

    def noi_tuyen(self):
        """Mọi thiết bị báo cháy, chữa cháy phải chạm tuyến, và mọi tuyến cùng một mạng.
        Chạm: đầu tuyến chạm tuyến khác hoặc tuyến chạm thân thiết bị. Hai tuyến chỉ cắt
        ngang giữa đoạn thì không coi là nối."""
        for he, lop in CAN_TUYEN.items():
            tb = [t for t in self.tb if KY_HIEU[t[0]][0] == he and t[0] not in KHONG_CAN]
            net = [L for l in lop for L in self.net.get(l, [])]
            if not tb:
                continue
            eps = .35 * self.k
            nut = [t[3].buffer(eps) for t in tb] + net
            cha = list(range(len(nut)))

            def goc(i):
                while cha[i] != i:
                    cha[i] = cha[cha[i]]
                    i = cha[i]
                return i
            cay, n = STRtree(nut), len(tb)
            for i, g in enumerate(nut):
                for j in cay.query(g.buffer(eps)):
                    if j <= i:
                        continue
                    if i < n and j < n:
                        # hai thân thiết bị kề nhau không tính là nối
                        continue
                    if i < n:
                        noi = nut[i].intersects(nut[j])
                    else:
                        a, b = nut[i], nut[j]
                        noi = any(b.distance(Point(p)) <= eps for p in (a.coords[0], a.coords[-1])) or \
                            any(a.distance(Point(p)) <= eps for p in (b.coords[0], b.coords[-1]))
                    if noi:
                        cha[goc(i)] = goc(j)
            mang = {}
            for i in range(n):
                mang.setdefault(goc(i), []).append(i)
            lon = max(mang.values(), key=len)
            for ds in mang.values():
                if ds is lon:
                    continue
                t = tb[ds[0]]
                roi = len(ds) == 1 and not any(nut[ds[0]].intersects(L) for L in net)
                self.bao("LOI", self.ma, f"{len(ds)} thiết bị {'không chạm tuyến nào' if roi else 'thuộc mạng tách rời'}, "
                         f"vd {t[0]} tại ({t[1]:.0f}, {t[2]:.0f})")

    def cot_chan_cua(self, tang):
        for c in tang.get("cua", []):
            a, r = math.radians(c.get("goc", 0)), c["rong"] / 2
            x, y = c["tam"]
            o = LineString([(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)])
            for u, v, b, h in tang.get("cot", []):
                d = o.intersection(box(u - b / 2, v - h / 2, u + b / 2, v + h / 2)).length
                if d > 20:
                    self.bao("LOI", tang["ma"], f"cột tại ({u}, {v}) chắn {d:.0f} mm của cửa rộng {c['rong']} tại ({x}, {y})")

    def trong_phong(self, tang):
        P = [bo_tri.da_giac(p).buffer(400) for p in tang["phong"]]
        for n, x, y, _ in self.tb:
            if not any(p.covers(Point(x, y)) for p in P):
                self.bao("XEM", self.ma, f"{n} nằm ngoài mọi phòng tại ({x:.0f}, {y:.0f})")

    def phu(self, tang):
        co = {he for he in ("BC", "CC") if any(KY_HIEU[t[0]][0] == he for t in self.tb)}
        tk = self.da.get("thiet_ke", {}).get("sprinkler", {})
        for p in tang["phong"]:
            P = bo_tri.da_giac(p)
            o = lambda *ten: [(x, y) for n, x, y, _ in self.tb if n in ten and P.covers(Point(x, y))]
            noi = f"{self.ma} phòng {p['ma']}"
            if any(t[0].startswith("BC_DAU") for t in self.tb):
                k = p.get("dau_bao")
                if k in ("khoi", "nhiet"):
                    d = o("BC_DAU_KHOI" if k == "khoi" else "BC_DAU_NHIET")
                    self._phu(noi, p, d, self.tc.lay(f"bc.{k}.ban_kinh"), f"đầu báo {k}")
                    self._tuong(noi, P, d, self.tc.lay(f"bc.{k}.tuong_min"), None, f"đầu báo {k}")
                elif not k and not p.get("mien", {}).get("bao_chay"):
                    self.bao("LOI", noi, "không có đầu báo và không ghi căn cứ miễn (mien.bao_chay)")
            if "CC" in co and any(t[0].startswith("CC_SPK") for t in self.tb):
                if p.get("chua_chay") == "sprinkler":
                    d = o("CC_SPK_XUONG", "CC_SPK_LEN", "CC_SPK_TUONG")
                    s = tk.get("khoang_cach")
                    if not s:
                        self.bao("LOI", noi, "du-an.json thiếu thiet_ke.sprinkler.khoang_cach")
                        continue
                    gh = self.tc.lay("cc.spk.khoang_cach", bat_buoc=False)
                    if gh and s > gh:
                        self.bao("LOI", noi, f"khoảng cách thiết kế {s} > {gh}")
                    self._phu(noi, p, d, s * math.sqrt(2) / 2, "sprinkler")
                    self._gan(noi, d, s)
                elif not p.get("chua_chay") and not p.get("mien", {}).get("chua_chay"):
                    self.bao("LOI", noi, "không có chữa cháy tự động và không ghi căn cứ miễn (mien.chua_chay)")
        self._di(tang)

    def _phu(self, noi, p, diem, r, ten):
        ho = bo_tri.vung_ho(p, diem, r)
        if ho > .02:
            self.bao("LOI", noi, f"{ten}: {ho:.1f} m² ngoài bán kính {r:.0f} mm ({len(diem)} thiết bị)")

    def _tuong(self, noi, P, diem, nho, lon, ten):
        for q in diem:
            d = P.exterior.distance(Point(q))
            if nho and d < nho - 1:
                self.bao("LOI", noi, f"{ten} cách tường {d:.0f} < {nho} mm")

    def _gan(self, noi, diem, s):
        for i, a in enumerate(diem):
            g = min((math.dist(a, b) for j, b in enumerate(diem) if j != i), default=0)
            if g > s + 1:
                self.bao("LOI", noi, f"sprinkler cách đầu gần nhất {g:.0f} > {s} mm")

    def _di(self, tang):
        "Quãng đường đi bộ tới bình chữa cháy, nút ấn"
        co2 = [p for p in tang["phong"] if p.get("binh") == "CO2"]
        chung = [p for p in tang["phong"] if p.get("binh") != "CO2"]
        if co2 and any(t[0].startswith("BD_BINH") for t in self.tb) and not any(t[0] == "BD_BINH_CO2" for t in self.tb):
            self.bao("LOI", self.ma, "có phòng cần bình CO2 nhưng bản vẽ không có bình CO2")
        for ten, ma, nhan, ds in ((("BD_BINH_BOT",) if co2 else ("BD_BINH_BOT", "BD_BINH_CO2"), "bd.binh.di_chuyen", "bình chữa cháy", chung),
                                  (("BD_BINH_CO2",), "bd.binh.di_chuyen", "bình CO2", co2),
                                  (("BC_NUT_AN",), "bc.nut_an.di_chuyen", "nút ấn", tang["phong"])):
            nguon = [(x, y) for n, x, y, _ in self.tb if n in ten]
            if not nguon:
                continue
            gh, L = self.tc.lay(ma), bo_tri.LuoiDi(tang)
            D = L.tu(nguon)
            for p in ds:
                d, q = L.xa_nhat(p, D)
                if d > gh:
                    self.bao("LOI", f"{self.ma} phòng {p['ma']}", f"đi tới {nhan} {d / 1000:.1f} m > {gh / 1000:g} m tại {q}")


def _hop_text(e):
    _, p, _ = e.get_placement()
    x, y = p.x, p.y
    h = e.dxf.height
    w = rong_chu(e.dxf.text, 1) * h / 2
    c = h * .6
    if e.dxf.rotation % 180 == 90:
        return x - c, y - w, x + c, y + w
    canh = e.dxf.halign
    x = x + w if canh in (0, 3) else x - w if canh == 2 else x
    return x - w, y - c, x + w, y + c


def soat(du_an, *tep):
    ds = [SoatTep(du_an, t) for t in tep]
    return [k for s in ds for k in s.chay()] + cheo([t for s in ds for t in s.moi_tb])


def cheo(ds):
    "Thiết bị của các vùng, các hệ khác nhau nằm cùng một chỗ trên cùng tầng. Cùng gắn trần là LOI; còn lại có thể khác cao độ nên báo XEM."
    kq = []
    for tang in {d[0] for d in ds}:
        o = [d for d in ds if d[0] == tang]
        cay = STRtree([d[3][3] for d in o])
        for i, (_, tep, vung, t) in enumerate(o):
            for j in cay.query(t[3]):
                _, tep2, vung2, u = o[j]
                if j > i and (tep, vung) != (tep2, vung2) and t[3].intersection(u[3]).area > .2 * min(t[3].area, u[3].area):
                    tran = {t[0], u[0]} <= TREN_TRAN
                    kq.append(("LOI" if tran else "XEM", f"{tep}+{tep2}", tang, f"{t[0]} và {u[0]} cùng chỗ tại "
                               f"({t[1]:.0f}, {t[2]:.0f}){'' if tran else '; xét cao độ lắp'}"))
    return kq


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    kq = soat(*sys.argv[1:])
    for k in dict.fromkeys(kq):
        print(" | ".join(k))
    n = sum(k[0] == "LOI" for k in kq)
    print(f"{len(sys.argv) - 2} tệp: {n} LOI, {len(kq) - n} XEM")
    sys.exit(1 if n else 0)
