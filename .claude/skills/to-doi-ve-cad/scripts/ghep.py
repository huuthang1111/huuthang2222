"""Ghép phần của các agent thành một bản vẽ: DXF, ảnh, dữ liệu trình xem; và kiểm phần ghép."""
import heapq, json, math, os
import numpy as np
from shapely.affinity import affine_transform
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from khung import C30, LOP, LOP_VAT, S30, chieu, rong_chu
from but import KHOI, bao_khoi, mat_phang, xoay


def doc_phan(k, chi_ai=None):
    """{mã AI: phần đã vẽ}, theo thứ tự trong khung.json."""
    kq = {}
    for ma in k.doi:
        p = os.path.join(k.goc, "phan", ma + ".json")
        if os.path.exists(p) and (not chi_ai or ma in chi_ai):
            with open(p, encoding="utf-8") as f:
                kq[ma] = json.load(f)
    return kq


# ---------------------------------------------------------------- nền kiến trúc
BO_NEN = ("A-DIMS", "A-TEXT", "A-PLNT")


def phan_nen(k):
    """Phần vẽ của bản kiến trúc được kế thừa; {} nếu không có."""
    if not k.nen or not any("nen" in v for v in k.hinh.values()):
        return {}
    ph = doc_phan(k.nen)
    if not ph:
        raise SystemExit(f"nền {k.nen.goc} chưa có phần vẽ: chạy `doi_ve.py ve --goc` cho bản kiến trúc trước")
    return ph


def net_nen(k, hinh=None):
    """[("NEN", nét)]: nét kiến trúc chép sang các hình có khóa 'nen', một màu mờ; kèm tên phòng."""
    kq, goc = [], phan_nen(k)
    for h, v in k.hinh.items():
        if hinh and h not in hinh:
            continue
        if v.get("nen_thiet_bi"):
            kt = v.get("phong_to", 1)
            f = lambda p: [round(v["goc"][i] + p[i] * kt, 2) for i in (0, 1)]
            for ma, t in k.thiet_bi.items():
                o = {"h": h, "l": "A-NEN"}
                if "D" in t and "tam" in t:
                    kq.append(("NEN", {**o, "k": "tron", "c": f(t["tam"]), "r": t["D"] / 2 * kt}))
                else:
                    kq.append(("NEN", {**o, "k": "net", "p": [f(p) for p in t["bien"]], "kin": True}))
                c = t.get("nhan") or t["hinh"].representative_point().coords[0]
                kq.append(("NEN", {**o, "k": "chu", "p": f(c), "t": t.get("ten", ma), "cao": 1.8 * k.ty_le, "can": "giua", "goc": 0}))
        if "nen" not in v:
            continue
        u = k.nen.hinh[v["nen"]]
        t = v.get("phong_to", 1) / u.get("phong_to", 1)
        f = lambda p: [round(v["goc"][i] + (p[i] - u["goc"][i]) * t, 2) for i in (0, 1)]
        for d in goc.values():
            for o in d["net"]:
                if o["h"] != v["nen"] or o["l"] in BO_NEN or o["k"] == "kt" or (o["k"] == "chu" and o["l"] != "A-AXIS"):
                    continue
                m = {**o, "h": h, "l": "A-NEN"}
                for c in ("p", "c"):
                    if c in o:
                        m[c] = f(o[c]) if isinstance(o[c][0], (int, float)) else [f(q) for q in o[c]]
                for c in ("r", "s"):
                    if c in o:
                        m[c] = o[c] * t
                if o["k"] == "to":
                    m["rgb"] = "#3a4552"
                kq.append(("NEN", m))
        if v.get("tang") and v.get("ten_phong", True):
            kt = v.get("phong_to", 1)
            for p in k.phong(v["tang"]):
                kq.append(("NEN", {"h": h, "l": "A-NEN", "k": "chu", "p": [v["goc"][i] + p["nhan"][i] * kt for i in (0, 1)],
                                   "t": p["ten"], "cao": 2 * k.ty_le, "can": "giua", "goc": 0}))
    return kq


# ---------------------------------------------------------------- hình 3D trục đo
def _to_mau(rgb, he_so):
    return "#" + "".join(f"{min(255, int(int(rgb[i:i + 2], 16) * he_so)):02x}" for i in (1, 3, 5))


def mat_khoi(o):
    """((a, b, c) mặt dưới, (a, b, c) mặt trên) của một khối đùn."""
    return tuple(mat_phang(o["p"], z) for z in o["zz"]) if "zz" in o else tuple((0, 0, z) for z in o["z"])


def tren_duoi(giao, m1, m2, sai=3.0):
    """1: khối 1 nằm dưới khối 2 trên phần đáy chung; -1: nằm trên; 0: không chung đáy hoặc xuyên nhau."""
    if giao.area < 1:
        return 0
    ds = [p for g in getattr(giao, "geoms", [giao]) if g.geom_type == "Polygon" for p in g.exterior.coords]
    z = lambda m, p: m[0] * p[0] + m[1] * p[1] + m[2]
    if all(z(m1[1], p) <= z(m2[0], p) + sai for p in ds):
        return 1
    return -1 if all(z(m2[1], p) <= z(m1[0], p) + sai for p in ds) else 0


def truc_do(k, h, duns):
    """duns: [(ai, op dun)] → [(ai, op mat)] xếp từ xa đến gần, mặt khuất bị che."""
    if not duns:
        return []
    v = k.hinh[h]
    kt, (gx, gy) = v.get("phong_to", 1), v["goc"]
    B = np.array([[min(p[0] for p in o["p"]), max(p[0] for p in o["p"]), min(p[1] for p in o["p"]),
                   max(p[1] for p in o["p"]), *o["z"]] for _, o in duns])
    U = np.stack([(B[:, 0] - B[:, 3]) * C30, (B[:, 1] - B[:, 2]) * C30,
                  (B[:, 0] + B[:, 2]) * S30 + B[:, 4], (B[:, 1] + B[:, 3]) * S30 + B[:, 5]], 1)
    e, n = .5, len(duns)

    def sau(i):  # khối i không thể che khối j nào: xa hơn theo x, theo y, hoặc nằm dưới
        return (B[i, 0] >= B[:, 1] - e) | (B[i, 2] >= B[:, 3] - e) | (B[i, 5] <= B[:, 4] + e)
    F = np.stack([sau(i) for i in range(n)])
    # khối dốc: hộp bao chồng nhau theo z nên so cao độ thật ở chỗ hai đáy giao nhau
    doc = [i for i, (_, o) in enumerate(duns) if "zz" in o]
    if doc:
        day, mp = [Polygon(o["p"]) for _, o in duns], [mat_khoi(o) for _, o in duns]
        cay = STRtree(day)
        for i in doc:
            for j in cay.query(day[i]):
                if j == i or ("zz" in duns[j][1] and j < i):
                    continue
                s = tren_duoi(day[i].intersection(day[j]), mp[i], mp[j])
                if s:
                    F[i, j], F[j, i] = s > 0, s < 0
    chung = np.stack([(U[i, 0] < U[:, 1]) & (U[:, 0] < U[i, 1]) & (U[i, 2] < U[:, 3]) & (U[:, 2] < U[i, 3]) for i in range(n)])
    T = F & ~F.T & chung  # T[i, j]: i phải tô trước j
    np.fill_diagonal(T, False)
    cho, khoa = T.sum(0), [(B[i, 4], -(B[i, 0] + B[i, 2])) for i in range(n)]
    hang, con, thu_tu = [(khoa[i], i) for i in range(n) if cho[i] == 0], set(range(n)), []
    heapq.heapify(hang)
    while con:
        if not hang:  # vòng che lẫn nhau: tách ở khối thấp và xa nhất
            i = min(con, key=lambda q: khoa[q])
            cho[i] = 0
            hang = [(khoa[i], i)]
        _, i = heapq.heappop(hang)
        if i not in con:
            continue
        con.discard(i)
        thu_tu.append(i)
        for j in np.nonzero(T[i])[0]:
            cho[j] -= 1
            if cho[j] == 0 and j in con:
                heapq.heappush(hang, (khoa[j], int(j)))
    # cạnh trên trùng nhau của hai khối đồng phẳng, cùng màu: đường ghép, không kẻ
    canh = {}
    def khoa_canh(o, a, b):
        t = o["zz"][1] if "zz" in o else None
        z = lambda q: t[o["p"].index(q)] if t else o["z"][1]
        return (*sorted(((*a, z(a)), (*b, z(b)))), o["rgb"])
    for _, o in duns:
        for a, b in zip(o["p"], o["p"][1:] + o["p"][:1]):
            canh[khoa_canh(o, a, b)] = canh.get(khoa_canh(o, a, b), 0) + 1
    kq = []
    for i in thu_tu:
        ai, o = duns[i]
        p, (z0, z1) = o["p"], o["zz"] if "zz" in o else [[z] * len(o["p"]) for z in o["z"]]
        z0, z1 = ({tuple(q): z for q, z in zip(p, zs)} for zs in (z0, z1))
        C = lambda q, z: chieu(q, z[tuple(q)])
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) < 0:
            p = p[::-1]
        mat = []
        for a, b in zip(p, p[1:] + p[:1]):
            nx, ny = b[1] - a[1], a[0] - b[0]  # pháp tuyến ngoài
            if nx + ny < 0:
                L = math.hypot(nx, ny) or 1
                an = [2] if canh[khoa_canh(o, a, b)] > 1 else []
                mat.append(([C(a, z0), C(b, z0), C(b, z1), C(a, z1)], .62 + .24 * max(0, -ny / L), an))
        mat.append(([C(q, z1) for q in p], 1,
                    [j for j, (a, b) in enumerate(zip(p, p[1:] + p[:1])) if canh[khoa_canh(o, a, b)] > 1]))
        for q, sang, an in mat:
            kq.append((ai, {"an": an, "h": h, "l": o["l"], "k": "mat", "rgb": _to_mau(o["rgb"], sang),
                            "p": [[round(gx + x * kt, 1), round(gy + y * kt, 1)] for x, y in q]}))
    return kq


def quy_doi(k, phan, hinh=None):
    """[(ai, nét)] của mọi phần, nền trước, khối 3D đã chiếu thành mặt 2D."""
    kq, duns = net_nen(k, hinh), {}
    for ai, d in phan.items():
        for o in d["net"]:
            if hinh and o["h"] not in hinh:
                continue
            if o["k"] == "dun":
                duns.setdefault(o["h"], []).append((ai, o))
            else:
                kq.append((ai, o))
    return [m for h, ds in duns.items() for m in truc_do(k, h, ds)] + kq


# ---------------------------------------------------------------- nét → đường gấp khúc (trình xem, kiểm)
def _cung(c, r, a0, a1):
    n = max(6, int((a1 - a0) / 7.5))
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _gach(p, buoc):
    g = Polygon(p).buffer(0)
    if g.is_empty:
        return []
    x0, y0, x1, y1 = g.bounds
    kq, t = [], x0 - (y1 - y0)
    while t < x1:
        r = LineString([(t, y0), (t + y1 - y0, y1)]).intersection(g)
        kq += [list(q.coords) for q in getattr(r, "geoms", [r]) if q.geom_type == "LineString" and not q.is_empty]
        t += buoc
    return kq


def vien(o):
    """Viền của một mặt 3D, bỏ các cạnh ẩn (cạnh i nối điểm i với i+1)."""
    p = o["p"]
    if not o["an"]:
        return [p + p[:1]]
    return [[a, b] for i, (a, b) in enumerate(zip(p, p[1:] + p[:1])) if i not in o["an"]]


def so_hoa(k, o, khoi):
    """(đường, tô, chữ): đường = [điểm...]; tô = (điểm, màu); chữ = (x, y, cao, góc, căn, nội dung)."""
    t = o["k"]
    if t == "net":
        return [o["p"] + o["p"][:1] if o["kin"] else o["p"]], None, None
    if t == "tron":
        return [_cung(o["c"], o["r"], 0, 360)], None, None
    if t == "cung":
        return [_cung(o["c"], o["r"], *o["a"])], None, None
    if t == "mat":
        return vien(o), (o["p"], o["rgb"]), None
    if t == "to":
        if o["mau"] == "SOLID":
            return [], (o["p"], o["rgb"] or LOP[o["l"]][1]), None
        return _gach(o["p"], 3 * k.ty_le), None, None
    if t == "chu":
        return [], None, (*o["p"], o["cao"], o["goc"], o["can"], o["t"])
    if t == "khoi":
        ds = []
        for q in khoi[o["ten"]]:
            ps = _cung(q[1], q[2], 0, 360) if q[0] == "c" else list(q[1]) + (list(q[1][:1]) if q[2] else [])
            ds.append(xoay(ps, o["p"], o["goc"], o["s"]))
        return ds, None, None
    if t == "kt":
        (ax, ay), (bx, by), (qx, qy), m = o["a"], o["b"], o["q"], k.ty_le
        so, cao = kt_so(o), 2 * m
        if o["goc"] == 0:
            d = 1 if qy > ay else -1
            ds = [[(ax, ay + d * m), (ax, qy + d * m)], [(bx, by + d * m), (bx, qy + d * m)], [(ax, qy), (bx, qy)]]
            chu, g = ((ax + bx) / 2, qy + 1.6 * m), 0
            moc = [(ax, qy), (bx, qy)]
        else:
            d = 1 if qx > ax else -1
            ds = [[(ax + d * m, ay), (qx + d * m, ay)], [(bx + d * m, by), (qx + d * m, by)], [(qx, ay), (qx, by)]]
            chu, g = (qx - 1.6 * m, (ay + by) / 2), 90
            moc = [(qx, ay), (qx, by)]
        ds += [[(x - .7 * m, y - .7 * m), (x + .7 * m, y + .7 * m)] for x, y in moc]
        return ds, None, (*chu, cao, g, "giua", so)
    raise ValueError(f"nét lạ {t}")


def do_dac(k):
    """{tầng: [Polygon]} đồ đạc trên mặt bằng kiến trúc nền, tọa độ nhà: vật cản đường đi."""
    kq, goc = {}, phan_nen(k)
    khoi = thu_khoi(goc)
    for h, v in (k.nen.hinh if k.nen else {}).items():
        if v["loai"] != "mat-bang" or not v.get("tang"):
            continue
        kt, (gx, gy) = v.get("phong_to", 1), v["goc"]
        for d in goc.values():
            for o in d["net"]:
                if o["h"] == h and o["k"] == "khoi" and o["l"] in LOP_VAT:
                    q = xoay(bao_khoi(khoi[o["ten"]]), o["p"], o["goc"], o["s"])
                    kq.setdefault(v["tang"], []).append(Polygon([((x - gx) / kt, (y - gy) / kt) for x, y in q]))
    return kq


def kt_so(o):
    i = 0 if o["goc"] == 0 else 1
    return f"{abs(o['b'][i] - o['a'][i]) * o['so']:.0f}"


def thu_khoi(phan, k=None):
    kq = dict(KHOI)
    for d in [*(phan_nen(k).values() if k else ()), *phan.values()]:
        kq.update(d["khoi"])
    return kq


# ---------------------------------------------------------------- DXF
def dung_dxf(k, phan, hinh=None):
    import ezdxf
    from ezdxf import colors
    from ezdxf.enums import TextEntityAlignment as A
    doc = ezdxf.new("R2018", setup=False)
    doc.units = ezdxf.units.MM
    doc.header["$LTSCALE"] = k.ty_le
    doc.header["$MEASUREMENT"] = 1
    doc.linetypes.add("TRUC", [18, 12, -2.5, 1, -2.5], description="Truc ____ _ ____")
    doc.linetypes.add("KHUAT", [4.5, 3, -1.5], description="Khuat __ __ __")
    doc.styles.add("CHU", font="arial.ttf")
    doc.appids.add("TO_DOI_VE")
    for ten, (aci, _, net, kieu) in LOP.items():
        doc.layers.add(ten, color=aci, lineweight=net, linetype=kieu)
    for ten, q in thu_khoi(phan, k).items():
        b = doc.blocks.new(ten)
        for p in q:
            if p[0] == "n":
                b.add_lwpolyline(p[1], close=bool(p[2]))
            else:
                b.add_circle(p[1], p[2])
    msp, CAN = doc.modelspace(), {"trai": A.MIDDLE_LEFT, "giua": A.MIDDLE_CENTER, "phai": A.MIDDLE_RIGHT}
    for ai, o in quy_doi(k, phan, hinh):
        at, t, es = {"layer": o["l"]}, o["k"], []
        if t == "net":
            es = [msp.add_lwpolyline(o["p"], close=o["kin"], dxfattribs=at)]
        elif t == "tron":
            if o["l"] == "A-AXIS":  # bong bóng trục: nét liền dù lớp là nét trục
                at["linetype"] = "Continuous"
            es = [msp.add_circle(o["c"], o["r"], dxfattribs=at)]
        elif t == "cung":
            es = [msp.add_arc(o["c"], o["r"], *o["a"], dxfattribs=at)]
        elif t in ("to", "mat"):
            e = msp.add_hatch(dxfattribs=at)
            if t == "mat" or o["mau"] == "SOLID":
                e.set_solid_fill()
                if o.get("rgb"):
                    e.rgb = colors.RGB.from_hex(o["rgb"])
            else:
                e.set_pattern_fill(o["mau"], scale=k.ty_le * {"AR-CONC": .05}.get(o["mau"], 1))
            e.paths.add_polyline_path(o["p"], is_closed=True)
            es = [e]
            if t == "mat":
                es += [msp.add_lwpolyline(d, dxfattribs={**at, "true_color": 0x2B3440}) for d in vien(o)]
        elif t == "chu":
            e = msp.add_text(o["t"].replace("^", "^ "), height=o["cao"], rotation=o["goc"], dxfattribs={**at, "style": "CHU"})
            e.set_placement(o["p"], align=CAN[o["can"]])
            es = [e]
        elif t == "khoi":
            es = [msp.add_blockref(o["ten"], o["p"], dxfattribs={**at, "rotation": o["goc"], "xscale": o["s"], "yscale": o["s"]})]
        elif t == "kt":
            ten = f"KT-{1 / o['so']:g}"
            if ten not in doc.dimstyles:
                m = k.ty_le
                doc.dimstyles.new(ten, dxfattribs=dict(dimtxt=2 * m, dimtsz=.7 * m, dimexo=m, dimexe=m, dimgap=.6 * m, dimtad=1,
                                  dimtih=0, dimtoh=0, dimdec=0, dimzin=8, dimlfac=o["so"], dimscale=1, dimtxsty="CHU", dimclrt=256, dimtix=1))
            d = msp.add_linear_dim(base=o["q"], p1=o["a"], p2=o["b"], angle=o["goc"], dimstyle=ten, dxfattribs=at)
            d.render()
            es = [d.dimension]
        for e in es:  # biết nét nào do agent nào vẽ
            e.set_xdata("TO_DOI_VE", [(1000, ai)])
    return doc


def dung_3d(k, phan):
    """File 3D riêng: mỗi khối đùn là một MESH đúng tọa độ nhà. None nếu không có khối nào."""
    import ezdxf
    from ezdxf.math import Vec3
    from ezdxf.render import MeshBuilder
    from ezdxf.render.forms import extrude
    ds = [(ai, o) for ai, d in phan.items() for o in d["net"] if o["k"] == "dun"]
    if not ds:
        return None
    doc = ezdxf.new("R2018")
    doc.units = ezdxf.units.MM
    doc.appids.add("TO_DOI_VE")
    msp = doc.modelspace()
    for ai, o in ds:
        ten = f"3D-{o['h']}"
        if ten not in doc.layers:
            doc.layers.add(ten)
        if "zz" in o:
            m, n = MeshBuilder(), len(o["p"])
            m.vertices = [Vec3(x, y, z) for zs in o["zz"] for (x, y), z in zip(o["p"], zs)]
            m.faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        else:
            m = extrude([(x, y, o["z"][0]) for x, y in o["p"]], [(0, 0, 0), (0, 0, o["z"][1] - o["z"][0])], close=True, caps=True)
        e = m.render_mesh(msp, dxfattribs={"layer": ten, "true_color": int(o["rgb"][1:], 16)})
        e.set_xdata("TO_DOI_VE", [(1000, ai)])
    return doc


def anh(k, phan, ra, hinh=None, rong=2200, vung=None):
    """Kết xuất chính file DXF ra PNG. vung: (x0, y0, x1, y1) theo tọa độ của hình đầu tiên."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.config import BackgroundPolicy, Configuration
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.fonts import fonts
    doc = dung_dxf(k, phan, hinh)
    if not fonts.font_manager.has_font("arial.ttf") and fonts.font_manager.has_font("LiberationSans-Regular.ttf"):
        doc.styles.get("CHU").dxf.font = "LiberationSans-Regular.ttf"  # cùng bề rộng với Arial, đủ dấu tiếng Việt
    vs = [k.nhin(h) for h in (hinh or k.hinh)]
    x0, y0, x1, y1 = min(v[0] for v in vs), min(v[1] for v in vs), max(v[2] for v in vs), max(v[3] for v in vs)
    if vung:
        v = k.hinh[(hinh or list(k.hinh))[0]]
        x0, y0, x1, y1 = (v["goc"][i % 2] + q * v.get("phong_to", 1) for i, q in enumerate(vung))
    fig = plt.figure(figsize=(rong / 100, rong / 100 * (y1 - y0) / (x1 - x0)), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    cfg = Configuration(background_policy=BackgroundPolicy.CUSTOM, custom_bg_color="#1c232c", lineweight_scaling=.8, min_lineweight=.9)  # nét mảnh hơn một điểm ảnh sẽ bị nhạt
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace(), finalize=False)
    ax.set_aspect("equal")
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.axis("off")
    fig.savefig(ra, dpi=100, facecolor="#1c232c")
    plt.close(fig)


# ---------------------------------------------------------------- kiểm phần ghép
def hop_chu(c, cho=0.0):
    x, y, cao, goc, can, t = c
    w = rong_chu(t, cao)
    a = {"trai": 0, "giua": -w / 2, "phai": -w}[can]
    return Polygon(xoay([(a + cho, -cao / 2), (a + w - cho, -cao / 2), (a + w - cho, cao / 2), (a + cho, cao / 2)], (x, y), goc))


def loi_di(k, tang, vat, rong=800):
    """Các cửa không tới được từ vùng đi lại lớn nhất bằng lối rộng `rong` mm. vat: hình các món đồ, tọa độ nhà."""
    cua = [c for c in k.cua(tang) if c["loai"] in ("di", "trong") and c["ma"] != "TM"]
    nha = box(*k.bien(tang))
    # cửa ra ngoài: thêm chỗ đứng phía ngoài nhà để lối đi nối qua được ngưỡng cửa
    san = unary_union([p["long"].buffer(1) for p in k.phong(tang)] + [k._o(c, 1) for c in cua] + [k._o(c, 1000).difference(nha) for c in cua])
    can = [Polygon(v["bien"]) for v in k.tang[tang].get("co_dinh", [])] + k.o_trong(tang) + list(vat)
    trong = san.difference(unary_union(can)).buffer(1 - rong / 2, join_style="mitre")
    lon = max(getattr(trong, "geoms", [trong]), key=lambda g: g.area)
    return [(c["ma"], (c["a"][0] + c["b"][0]) / 2, (c["a"][1] + c["b"][1]) / 2) for c in cua if k._o(c, 1).intersection(lon).is_empty]


TRAN = ("bc-khoi", "bc-nhiet", "dau-phun", "dau-phun-khi", "mieng-hut", "mieng-cap")  # thiết bị gắn trần


def khoi_sai(ds):
    """Khối đùn đáy lõm, hoặc hai khối xuyên nhau: máy xếp che khuất sẽ sai. ds: [(ai, op dun)]."""
    kq, day = [], [Polygon(o["p"]) for _, o in ds]
    tai = lambda o: f"({o['p'][0][0]:.0f},{o['p'][0][1]:.0f}) cao độ {o['z'][0]:.0f}"
    for (ai, o), g in zip(ds, day):
        if not g.is_valid or g.convex_hull.area - g.area > 1e-3 * g.area + 100:
            kq.append((ai, f"khối tại {tai(o)} có đáy lõm hoặc tự cắt"))
    cay = STRtree(day)
    for i, (ai, o) in enumerate(ds):
        for j in cay.query(day[i]):
            b = ds[j][1]
            if j > i and min(o["z"][1], b["z"][1]) - max(o["z"][0], b["z"][0]) > 1 and day[i].is_valid and day[j].is_valid \
                    and day[i].intersection(day[j]).area > 1000 \
                    and not (("zz" in o or "zz" in b) and tren_duoi(day[i].intersection(day[j]), mat_khoi(o), mat_khoi(b))):
                kq.append((ai, f"khối tại {tai(o)} xuyên khối tại {tai(b)}"))
    return kq


def kiem(k, phan):
    """[(mức, ai, hình, nội dung)]. LOI phải sửa; XEM cần người nhìn ảnh quyết."""
    kq, khoi = [], thu_khoi(phan, k)
    for ma in k.doi:
        if ma not in phan or not phan[ma]["net"]:
            kq.append(("LOI", ma, "", "chưa có phần vẽ"))
            continue
        for g in k.doi[ma]["giao"]:
            for l in g["lop"]:
                if not any(o["h"] == g["hinh"] and o["l"] == l for o in phan[ma]["net"]):
                    kq.append(("XEM", ma, g["hinh"], f"lớp {l} được giao nhưng không có nét nào"))
    net = quy_doi(k, phan)
    for h, v in k.hinh.items():
        cua = [(ai, o) for ai, o in net if o["h"] == h]
        tang, kt, (gx, gy) = v.get("tang"), v.get("phong_to", 1), v["goc"]
        T = lambda p: [gx + p[0] * kt, gy + p[1] * kt]
        khung = box(*k.nhin(h)).buffer(1)
        ngoai = {ai for ai, o in cua if o["k"] == "mat" and not khung.contains(Polygon(o["p"]))}
        kq += [("LOI", ai, h, "hình 3D ra ngoài khung nhìn, giảm phong_to hoặc nới khung_nhin") for ai in ngoai]
        if v["loai"] == "3d":
            duns = [(ai, o) for ai, d in phan.items() for o in d["net"] if o["h"] == h and o["k"] == "dun"]
            kq += [("LOI", ai, h, x) for ai, x in khoi_sai(duns)]
        vat = [(ai, o, Polygon(xoay(bao_khoi(khoi[o["ten"]]), o["p"], o["goc"], o["s"]))) for ai, o in cua if o["k"] == "khoi"]
        ten = lambda o: f"{o['ten']} tại ({(o['p'][0] - gx) / kt:.0f},{(o['p'][1] - gy) / kt:.0f})"
        if v["loai"] == "mat-bang" and tang:
            cam = [(n, affine_transform(g, [kt, 0, 0, kt, gx, gy])) for n, g in k.vung_cam(tang)]
            sat = [x for x in vat if x[1]["l"] in LOP_VAT]
            for ai, o, g in sat:
                for n, c in cam:
                    # thiết bị vệ sinh và cây được chạm nhẹ tường, kê sát là bình thường
                    if g.intersection(c).area > 2e4 * kt * kt:
                        kq.append(("LOI", ai, h, f"{ten(o)} đè {n}"))
            if sat:
                cay = STRtree([g for *_, g in sat])
                for i, (ai, o, g) in enumerate(sat):
                    for j in cay.query(g):
                        if j > i and g.intersection(sat[j][2]).area > 2e4 * kt * kt:
                            kq.append(("LOI", ai, h, f"{ten(o)} đè {ten(sat[j][1])} của {sat[j][0]}"))
            if k.tang[tang].get("phong"):
                nguoc = [affine_transform(g, [1 / kt, 0, 0, 1 / kt, -gx / kt, -gy / kt]) for *_, g in sat]
                kq += [("LOI", "", h, f"không có lối 800 tới cửa {m} tại ({x:.0f},{y:.0f})") for m, x, y in loi_di(k, tang, nguoc)]
        chu = [(ai, so_hoa(k, o, khoi)[2]) for ai, o in cua if o["k"] in ("chu", "kt")]
        for ai, o in cua:
            if o["k"] == "kt" and rong_chu(kt_so(o), 2) * k.ty_le > float(kt_so(o)) / o["so"]:
                kq.append(("XEM", ai, h, f"đoạn kích thước {kt_so(o)} hẹp hơn chữ"))
        hop = [hop_chu(c, .1 * k.ty_le) for _, c in chu]
        if chu:
            cay = STRtree(hop)
            for i, (ai, c) in enumerate(chu):
                for j in cay.query(hop[i]):
                    if j > i and hop[i].intersection(hop[j]).area > .08 * min(hop[i].area, hop[j].area):
                        kq.append(("LOI", ai, h, f"chữ '{c[5]}' chồng chữ '{chu[j][1][5]}' của {chu[j][0]}"))
            for ai, o, g in vat:
                if ai == "NEN":
                    continue
                for j in cay.query(g):
                    if g.intersection(hop[j]).area > .15 * hop[j].area:
                        kq.append(("XEM", ai, h, f"{ten(o)} nằm dưới chữ '{chu[j][1][5]}' của {chu[j][0]}"))
        co = {c[5].strip() for _, c in chu}
        # AI giữ chữ hoặc trục của hình này chưa vẽ thì phần thiếu chưa phải lỗi
        du = all(ma in phan for ma, a in k.doi.items() for g in a["giao"] if g["hinh"] == h and {"A-TEXT", "A-AXIS"} & set(g["lop"]))
        muc = "LOI" if du else "XEM"
        if v["loai"] == "mat-bang" and tang:
            for n, ds in (("trục", [a for a, _ in k.truc_x + k.truc_y]), ("tên phòng", [p["ten"] for p in k.phong(tang)]),
                          ("mã cửa", [c["ma"] for c in k.cua(tang) if c["loai"] != "trong"])):
                thieu = sorted({x for x in ds if x not in co})
                if thieu:
                    kq.append((muc, "", h, f"thiếu {n}: {', '.join(thieu)}"))
        if v["loai"] == "pccc" and tang:
            tuong = affine_transform(unary_union([k.tuong_lien(tang), *[q for _, q in k.cot()]]), [kt, 0, 0, kt, gx, gy])
            for ai, o, g in vat:
                if ai != "NEN" and o["ten"] in TRAN and tuong.contains(Point(o["p"])):
                    kq.append(("LOI", ai, h, f"{ten(o)} nằm trong tường hoặc cột"))
        if v["loai"] != "khung-ten" and v.get("ten") and v["ten"] not in co:
            kq.append((muc, "", h, f"thiếu tên hình '{v['ten']}'"))
    if k.d.get("pccc"):
        import kiem_pccc
        kq += kiem_pccc.kiem(k, phan)
    return kq


# ---------------------------------------------------------------- dữ liệu trình xem
def du_lieu_xem(k, phan):
    khoi, lop, ai = thu_khoi(phan, k), list(LOP), {}
    for ma, o in quy_doi(k, phan):
        ds, to, chu = so_hoa(k, o, khoi)
        q = {"h": o["h"], "l": lop.index(o["l"])}
        if ds:
            q["d"] = [[round(v) for p in d for v in p] for d in ds]
        if to:
            q["f"] = [[round(v) for p in to[0] for v in p], to[1]]
        if chu:
            q["t"] = [round(chu[0]), round(chu[1]), *chu[2:]]
        if o["k"] == "khoi":
            q["b"] = 1
        if o["k"] == "tron" and o["l"] == "A-AXIS":
            q["c"] = 1
        ai.setdefault(ma, []).append(q)
    dot = {(ma, g["hinh"]): g.get("dot", a.get("dot", 1)) for ma, a in k.doi.items() for g in a["giao"]}
    nen = ai.pop("NEN", [])
    return {"du_an": k.d["du_an"], "nen": nen, "mau": [LOP[l][1] for l in lop], "net": [LOP[l][3] != "Continuous" for l in lop],
            "hinh": {h: {"o": [round(q) for q in k.nhin(h)], "ten": v.get("ten", h)} for h, v in k.hinh.items()},
            "ai": [{"ma": ma, "vai": k.doi[ma]["vai"], "viec": k.doi[ma].get("viec", ""),
                    "dot": {h: d for (m, h), d in dot.items() if m == ma}, "net": ds}
                   for ma, ds in sorted(ai.items())]}
