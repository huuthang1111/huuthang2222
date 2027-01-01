"""Đóng các hình vào tờ A0 đến A3 có khung tên, lập danh mục, xuất DXF có layout và PDF cả bộ.
Tờ khai trong khung.json, khóa "to". Xem references/to-ban-ve.md."""
import os
from concurrent.futures import ProcessPoolExecutor
from khung import LOP, rong_chu

KHO = {"A0": (1189, 841), "A1": (841, 594), "A2": (594, 420), "A3": (420, 297)}
LE_TRAI, LE = 25, 10  # mép đóng gáy, ba mép còn lại
KHE = 4  # giữa hai hình
O_TEN = [("chu_dau_tu", "CHỦ ĐẦU TƯ"), ("cong_trinh", "CÔNG TRÌNH"), ("dia_diem", "ĐỊA ĐIỂM"), ("hang_muc", "HẠNG MỤC"), ("tu_van", "TƯ VẤN THIẾT KẾ")]
O_KY = ["GIÁM ĐỐC", "CHỦ TRÌ", "THIẾT KẾ", "KIỂM TRA"]  # luôn để trống


def rong_ten(kho):
    return {"A0": 150, "A1": 120, "A2": 95, "A3": 70}[kho]


def vung_ve(kho):
    W, H = KHO[kho]
    return LE_TRAI, LE, W - LE - rong_ten(kho), H - LE


def co(k, h):
    """Bề rộng, cao của hình trên giấy, mm."""
    x0, y0, x1, y1 = k.nhin(h)
    return (x1 - x0) / k.ty_le, (y1 - y0) / k.ty_le


def xep(k, hinh, kho):
    """{hình: (x, y) góc dưới trái trên giấy}, xếp trái sang phải rồi xuống hàng; None nếu không vừa."""
    x0, y0, x1, y1 = vung_ve(kho)
    W, H, hang, x = x1 - x0, y1 - y0, [[]], 0
    for h in hinh:
        w = co(k, h)[0]
        if hang[-1] and x + w > W:
            hang.append([])
            x = 0
        hang[-1].append(h)
        x += w + KHE
    cao = [max(co(k, h)[1] for h in r) for r in hang]
    rong = [sum(co(k, h)[0] for h in r) + KHE * (len(r) - 1) for r in hang]
    thua = H - sum(cao) - KHE * (len(hang) - 1)
    if thua < 0 or max(rong) > W:
        return None
    kq, y = {}, y1 - thua / 2
    for r, c, w in zip(hang, cao, rong):
        y -= c
        x = x0 + (W - w) / 2
        for h in r:
            kq[h] = (x, y + (c - co(k, h)[1]) / 2)
            x += co(k, h)[0] + KHE
        y -= KHE
    return kq


def cac_to(k):
    """Tờ của một bản vẽ, đã điền giá trị mặc định."""
    return [{"kho": "A1", **t} for t in k.d.get("to", [])]


def kiem(ks):
    """ks: [(nhãn, Khung)]. [(mức, nội dung)]"""
    kq, so = [], {}
    for ten, k in ks:
        ds = cac_to(k)
        if not ds:
            kq.append(("LOI", f"{ten}: khung.json chưa khai 'to'"))
        da = set()
        for t in ds:
            s = t.get("so", "?")
            if s in so:
                kq.append(("LOI", f"số tờ {s} dùng hai lần: {so[s]}, {ten}"))
            so[s] = ten
            if not t.get("ten"):
                kq.append(("LOI", f"tờ {s}: thiếu tên"))
            if t["kho"] not in KHO:
                kq.append(("LOI", f"tờ {s}: khổ {t['kho']} không có; dùng {', '.join(KHO)}"))
                continue
            la = [h for h in t.get("hinh", []) if h not in k.hinh]
            if la or not t.get("hinh"):
                kq.append(("LOI", f"tờ {s}: {'không có hình ' + ', '.join(la) if la else 'chưa có hình nào'}"))
                continue
            da |= set(t["hinh"])
            if not xep(k, t["hinh"], t["kho"]):
                lon = [q for q in ("A3", "A2", "A1", "A0") if xep(k, t["hinh"], q)]
                c = ", ".join(f"{h} {co(k, h)[0]:.0f}×{co(k, h)[1]:.0f}" for h in t["hinh"])
                v = vung_ve(t["kho"])
                kq.append(("LOI", f"tờ {s}: hình không vừa {t['kho']} (vùng vẽ {v[2] - v[0]}×{v[3] - v[1]} mm; {c}). "
                                  + (f"Dùng {lon[0]}, hoặc tách tờ" if lon else "Tách tờ, hoặc đổi ty_le của khung")))
        thieu = [h for h, v in k.hinh.items() if h not in da and v["loai"] != "khung-ten"]
        if ds and thieu:
            kq.append(("LOI", f"{ten}: hình chưa vào tờ nào: {', '.join(thieu)}"))
    hs = ks[-1][1].d.get("ho_so", {})
    trong = [b for a, b in O_TEN if not hs.get(a)]
    if trong:
        kq.append(("XEM", f"khung tên còn trống: {', '.join(trong)}"))
    return kq


def ngat(t, cao, rong):
    """Ngắt dòng theo bề rộng mm."""
    kq = [""]
    for c in str(t).split():
        thu = (kq[-1] + " " + c).strip()
        if kq[-1] and rong_chu(thu, cao) > rong:
            kq.append(c)
        else:
            kq[-1] = thu
    return kq


class Giay:
    """Nét trên layout, đơn vị mm giấy."""
    def __init__(self, lo):
        self.lo = lo

    def net(self, *p, day=25):
        self.lo.add_lwpolyline(p, dxfattribs={"layer": "A-SHET", "lineweight": day})

    def hcn(self, x0, y0, x1, y1, day=25):
        self.net((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0), day=day)

    def chu(self, x, y, t, cao=2.5, can="giua", mau=None):
        from ezdxf.enums import TextEntityAlignment as A
        e = self.lo.add_text(str(t), height=cao, dxfattribs={"layer": "A-SHET", "style": "CHU", **({"true_color": mau} if mau is not None else {})})
        e.set_placement((x, y), align={"trai": A.MIDDLE_LEFT, "giua": A.MIDDLE_CENTER}[can])


def khung_ten(g, t, hs, ty_le, tt):
    W, H = KHO[t["kho"]]
    R = rong_ten(t["kho"])
    f = R / 120
    g.hcn(0, 0, W, H, 13)
    g.hcn(LE_TRAI, LE, W - LE, H - LE, 70)
    x0, x1 = W - LE - R, W - LE
    g.net((x0, LE), (x0, H - LE), day=50)
    xm = (x0 + x1) / 2

    def o(y, cao, nhan, nd, chu=3.0):
        """Một ô từ y trở lên; trả về mép trên."""
        g.net((x0, y + cao), (x1, y + cao))
        g.chu(x0 + 2, y + cao - 2.5 * f, nhan, 1.8 * f, "trai")
        ds = ngat(nd, chu * f, R - 6)
        buoc = min(1.6 * chu * f, (cao - 5 * f) / max(len(ds), 1))
        for i, d in enumerate(ds):
            g.chu(xm, y + (cao - 4 * f) / 2 + buoc * ((len(ds) - 1) / 2 - i), d, min(chu * f, buoc * .75))
        return y + cao
    y = LE
    y = o(y, 20 * f, "KÝ HIỆU BẢN VẼ", t["so"], 7)
    # ba ô nhỏ trên một hàng
    c = 11 * f
    for i, (n, v) in enumerate((("TỶ LỆ", t.get("ty_le") or ty_le), ("NGÀY", hs.get("ngay", "")), ("TỜ SỐ", tt))):
        a, b = x0 + R * i / 3, x0 + R * (i + 1) / 3
        g.net((a, y), (a, y + c))
        g.chu(a + 1.5, y + c - 2.5 * f, n, 1.6 * f, "trai")
        g.chu((a + b) / 2, y + 3.5 * f, v, min(2.5 * f, 2.5 * f * (R / 3 - 3) / max(rong_chu(v, 2.5 * f), 1)))
    g.net((x0, y + c), (x1, y + c))
    y += c
    y = o(y, 12 * f, "GIAI ĐOẠN", hs.get("giai_doan", ""), 2.6)
    y = o(y, 26 * f, "TÊN BẢN VẼ", t["ten"], 3.6)
    for n in reversed(O_KY):
        g.net((x0 + R * .4, y), (x0 + R * .4, y + 15 * f))
        y = o(y, 15 * f, n, "")
    for khoa, n in reversed(O_TEN):
        y = o(y, 22 * f, n, hs.get(khoa, ""))
    if y + 30 * f < H - LE:  # bảng sửa đổi, phần còn lại
        for i in range(5):
            g.net((x0, y + 6 * f * i), (x1, y + 6 * f * i))
        for q in (.12, .7):
            g.net((x0 + R * q, y), (x0 + R * q, y + 24 * f))
        for q, n in ((.06, "LẦN"), (.41, "NỘI DUNG SỬA ĐỔI"), (.85, "NGÀY")):
            g.chu(x0 + R * q, y + 21 * f, n, 1.8 * f)
    if hs.get("dong_chu"):  # ví dụ: bản mẫu, không dùng để nộp
        x0_, _, x1_, _ = vung_ve(t["kho"])
        g.chu((x0_ + x1_) / 2, H - LE - 4 * f, hs["dong_chu"], 3 * f, mau=0xD01010)


def danh_muc(g, kho, ds):
    """ds: [(số, tên, khổ, tỷ lệ)], tối đa hai cột."""
    x0, y0, x1, y1 = vung_ve(kho)
    g.chu((x0 + x1) / 2, y1 - 18, "DANH MỤC BẢN VẼ", 6)
    cot = [12, 38, 185, 15, 30]
    R, h = sum(cot), 8
    moi = int((y1 - y0 - 45) // h) - 1
    if len(ds) > moi * int((x1 - x0) // (R + 10)):
        raise SystemExit(f"danh mục {len(ds)} tờ không vừa một tờ {kho}: tách bộ hồ sơ")
    so_cot = (len(ds) + moi - 1) // moi
    x = (x0 + x1 - so_cot * R - (so_cot - 1) * 10) / 2
    for c in range(so_cot):
        nhom = ds[c * moi:(c + 1) * moi]
        y = y1 - 32
        for i, r in enumerate([("TT", "KÝ HIỆU", "TÊN BẢN VẼ", "KHỔ", "TỶ LỆ")] + [(c * moi + j + 1, *q) for j, q in enumerate(nhom)]):
            g.net((x, y - i * h), (x + R, y - i * h))
            q = x
            for j, (w, t) in enumerate(zip(cot, r)):
                cao = min(2.8, 2.8 * (w - 4) / max(rong_chu(t, 2.8), 1))
                g.chu(q + 2 if j == 2 and i else q + w / 2, y - (i + .5) * h, t, cao, "trai" if j == 2 and i else "giua")
                q += w
        n = len(nhom) + 1
        g.net((x, y - n * h), (x + R, y - n * h))
        q = x
        for w in [0, *cot]:
            q += w
            g.net((q, y), (q, y - n * h))
        x += R + 10


def ty_le_to(k, hinh):
    """Tỷ lệ ghi ở khung tên: các tỷ lệ của hình trong tờ, bỏ hình không tỷ lệ."""
    ds = sorted({round(k.ty_le / k.hinh[h].get("phong_to", 1), 1) for h in hinh if k.hinh[h]["loai"] not in ("3d", "so-do", "bang")}, reverse=True)
    return "; ".join(f"1:{s:g}" for s in ds) or "-"


def _mau_in(h):
    """Màu lớp trên giấy trắng: giữ sắc, hạ độ sáng; xám và trắng thành đen."""
    c = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    if max(c) - min(c) < 45:
        return (0, 0, 0)
    sang = (.3 * c[0] + .59 * c[1] + .11 * c[2]) / 255
    s = min(1, .36 / sang)
    return tuple(int(v * s) for v in c)


def dung(k, phan, ds, hs, bat_dau, tong, muc_luc=None, chi=None):
    """Tài liệu DXF của một bản vẽ với mỗi tờ một layout; chi: chỉ dựng tờ có số này. Trả (doc, {số tờ: {hình: vị trí}})."""
    import ghep
    vt = {}
    to = ([{"so": "00", "ten": "Danh mục bản vẽ", "kho": "A1", "hinh": []}] if muc_luc else []) + ds
    # một hình không có thật khi tờ không có hình nào, để không dựng cả bản vẽ
    doc = ghep.dung_dxf(k, phan, [h for t in to if t["so"] == chi for h in t["hinh"]] or ["-"] if chi else None)
    doc.layers.add("VP", color=8).off()  # viền khung nhìn: ẩn
    for i, t in enumerate(to):
        if chi and t["so"] != chi:
            continue
        lo = doc.layouts.new(t["so"])
        W, H = KHO[t["kho"]]
        lo.page_setup(size=(W, H), margins=(0, 0, 0, 0), units="mm")
        for e in list(lo):  # khung nhìn mặc định
            if e.dxftype() != "VIEWPORT" or e.dxf.id != 1:
                lo.delete_entity(e)
        g = Giay(lo)
        khung_ten(g, t, hs, ty_le_to(k, t["hinh"]) if t["hinh"] else "-", f"{bat_dau + i}/{tong}")
        vt[t["so"]] = xep(k, t["hinh"], t["kho"]) if t["hinh"] else {}
        for h, (x, y) in vt[t["so"]].items():
            w, c = co(k, h)
            a = k.nhin(h)
            v = lo.add_viewport(center=(x + w / 2, y + c / 2), size=(w, c), view_center_point=((a[0] + a[2]) / 2, (a[1] + a[3]) / 2),
                                view_height=a[3] - a[1], status=2)
            v.dxf.layer = "VP"
        if not t["hinh"]:
            danh_muc(g, t["kho"], muc_luc)
    if "Layout1" in doc.layouts:
        doc.layouts.delete("Layout1")
    return doc, vt


def _phong_chu():
    from ezdxf.fonts import fonts
    for f in ("arial.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"):
        if fonts.font_manager.has_font(f):
            return f
    raise SystemExit("máy không có Arial, Liberation Sans hay DejaVu Sans")


def in_pdf(k, doc, vt, khos):
    """PDF vector, đúng cỡ giấy; thêm lớp chữ ẩn để tìm và quét được. Trả tài liệu fitz."""
    import pymupdf as fitz
    from ezdxf.addons.drawing import Frontend, RenderContext, layout as L, pymupdf
    from ezdxf.addons.drawing.config import BackgroundPolicy, Configuration
    from ezdxf.math import BoundingBox2d
    phong = _phong_chu()
    doc.styles.get("CHU").dxf.font = phong
    for ten, (_, mau, _, _) in LOP.items():
        doc.layers.get(ten).rgb = (165, 165, 165) if ten == "A-NEN" else _mau_in(mau)
    ra = fitz.open()
    chu_msp = [e for e in doc.modelspace().query("TEXT")]
    f_chu = _tim_tep_chu(phong)
    for so, hinh in vt.items():
        W, H = KHO[khos[so]]
        lo = doc.layouts.get(so)
        b = pymupdf.PyMuPdfBackend()
        cfg = Configuration(background_policy=BackgroundPolicy.WHITE, lineweight_scaling=1, min_lineweight=.3)
        Frontend(RenderContext(doc), b, config=cfg).draw_layout(lo)
        q = fitz.open("pdf", b.get_pdf_bytes(L.Page(W, H, L.Units.mm, L.Margins.all(0)), settings=L.Settings(fit_page=False, scale=1),
                                             render_box=BoundingBox2d([(0, 0), (W, H)])))
        tr, mm = q[0], 72 / 25.4
        an = [(e, 0, 0, 1) for e in lo.query("TEXT")]
        for h, (x, y) in hinh.items():
            a = k.nhin(h)
            an += [(e, x - a[0] / k.ty_le, y - a[1] / k.ty_le, 1 / k.ty_le) for e in chu_msp
                   if a[0] <= e.get_placement()[1].x <= a[2] and a[1] <= e.get_placement()[1].y <= a[3]]
        tr.insert_font(fontname="CHU", fontfile=f_chu)
        an_chu = tr.new_shape()  # ghi một lần: nhanh hơn hẳn ghi từng chữ
        for e, dx, dy, s in an:
            p, cao = e.get_placement()[1], e.dxf.height * s
            X, Y, w = p.x * s + dx, p.y * s + dy, rong_chu(e.dxf.text, cao)
            dung = abs(e.dxf.get("rotation", 0) % 180 - 90) < 1
            giua = e.dxf.get("halign", 0) in (1, 4)
            o = (X + cao / 2, Y - (w / 2 if giua else 0)) if dung else (X - (w / 2 if giua else 0), Y - cao / 2)
            an_chu.insert_text((o[0] * mm, (H - o[1]) * mm), e.dxf.text, fontsize=max(cao * mm * 1.38, 1), fontname="CHU",
                           fontfile=f_chu, rotate=90 if dung else 0, render_mode=3)
        an_chu.commit()
        ra.insert_pdf(q)
    return ra


def _in_mot(goc, phan, ds, hs, bat_dau, tong, muc_luc, so):
    """In một tờ trong tiến trình riêng; trả byte PDF."""
    from khung import Khung
    k = Khung(goc)
    doc, vt = dung(k, phan, ds, hs, bat_dau, tong, muc_luc, chi=so)
    return in_pdf(k, doc, vt, {"00": "A1", **{t["so"]: t["kho"] for t in ds}}).tobytes()


def _tim_tep_chu(ten):
    import glob
    for d in ("C:/Windows/Fonts", os.path.expanduser("~/AppData/Local/Microsoft/Windows/Fonts"), "/usr/share/fonts",
              "/Library/Fonts", "/System/Library/Fonts", os.path.expanduser("~/.fonts")):
        for p in glob.glob(os.path.join(d, "**", "*.[tT][tT][fF]"), recursive=True):
            if os.path.basename(p).lower() == ten.lower():
                return p
    raise SystemExit(f"không tìm thấy tệp chữ {ten}")


def dong(ks, anh=None):
    """ks: [(nhãn, Khung, phần vẽ)], bộ cuối là bộ chính: giữ ho_so, danh mục và nơi ghi PDF."""
    import pymupdf as fitz
    chinh = ks[-1][1]
    hs = {"cong_trinh": chinh.d.get("du_an", ""), **chinh.d.get("ho_so", {})}
    muc = [(t["so"], t["ten"], t["kho"], ty_le_to(k, t["hinh"])) for _, k, _ in ks for t in cac_to(k)]
    tong, stt, bo, toc = len(muc) + 1, 1, fitz.open(), []
    ten_to = {"00": "Danh mục bản vẽ", **{m[0]: m[1] for m in muc}}
    for i, (ten, k, phan) in enumerate(ks):
        ds = cac_to(k)
        doc, vt = dung(k, phan, ds, hs, stt, tong, muc if i == 0 else None)
        stt += len(vt)
        sai = doc.audit()
        if sai.errors:
            raise SystemExit(f"{ten}: DXF có {len(sai.errors)} lỗi cấu trúc")
        ra = os.path.join(k.goc, "ra")
        os.makedirs(ra, exist_ok=True)
        doc.saveas(os.path.join(ra, "ho-so.dxf"))
        print(f"{os.path.join(ra, 'ho-so.dxf')}: {len(vt)} layout")
        toc += [[1, f"{s}  {ten_to[s]}", len(bo) + j + 1] for j, s in enumerate(vt)]
        with ProcessPoolExecutor(max_workers=max(1, min(len(vt), (os.cpu_count() or 2) - 1, 6))) as ex:
            viec = [ex.submit(_in_mot, k.goc, phan, ds, hs, stt - len(vt), tong, muc if i == 0 else None, s) for s in vt]
            for v in viec:
                bo.insert_pdf(fitz.open("pdf", v.result()))
    bo.set_toc(toc)
    bo.set_metadata({"title": hs["cong_trinh"]})
    ra = os.path.join(chinh.goc, "ra", "ho-so.pdf")
    bo.subset_fonts()
    bo.save(ra, garbage=4, deflate=True)
    print(f"{ra}: {len(bo)} tờ")
    if anh:
        os.makedirs(anh, exist_ok=True)
        for (_, t, n) in toc:
            bo[n - 1].get_pixmap(dpi=75).save(os.path.join(anh, t.split("  ")[0] + ".png"))
        print(f"ảnh từng tờ: {anh}")
    return ra
