"""Tính lưới thiết bị và kiểm bản vẽ do nhiều agent vẽ qua AutoGAD. Chỉ dùng thư viện chuẩn, Python 3.8+.
XUAT = file JSON do lệnh GADEXPORT của AutoGAD ghi cạnh DWG. Mọi số dài theo đơn vị bản vẽ.

  ve.py nen  XUAT --ra nen.json [--lop-phong "A-ROOM*"] [--lop-cot "A-COL*"] [--dich X,Y] [--ti-le S] [--xoay ĐỘ]
        phòng (polyline kín kèm chữ bên trong) và vật cản. --dich/--ti-le/--xoay: vị trí chèn xref vào bản vẽ chính
  ve.py rai  nen.json --phong P001 --s-max S --tuong-max W [--s-min S] [--tuong-min W] [--dt-max A] [--r R] [--goc ĐỘ]
             [--cach-vat-can D] [--khoi KHỐI --lop LỚP] [--lop-nhanh LỚP] [--lo 10] [--ra lenh.json]
        lưới thiết bị trong một phòng (nhánh chạy theo --goc, 90 là chạy dọc), kiểm phủ, và lệnh "draw" chia sẵn từng lô
  ve.py kiem XUAT --phan-cong phan-cong.json --truoc XUAT_TRUOC [--nen nen.json] [--viec TÊN,TÊN]
        --viec: chỉ các việc của đợt này; lớp của việc khác coi là không được đụng
        mã thoát 0: không thấy lỗi và luật nào cũng đã kiểm; 1: có lỗi; 2: không lỗi nhưng còn luật chưa kiểm
  ve.py dem  XUAT --lop "PC-*" [--lop ...]          số khối và chiều dài theo lớp
  ve.py moi  XUAT --truoc XUAT_TRUOC --lop "PC-SPK-*"   handle các đối tượng mới, để xóa khi phải vẽ lại
"""
import argparse, collections, fnmatch, json, math, sys


# ---------- hình học ----------

def dien_tich(d):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(d, d[1:] + d[:1]))) / 2


def trong(p, d):
    x, y, kq = p[0], p[1], False
    for (x1, y1), (x2, y2) in zip(d, d[1:] + d[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            kq = not kq
    return kq


def cach_doan(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n)) if n else 0
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def cach_vien(p, d):
    return min(cach_doan(p, a, b) for a, b in zip(d, d[1:] + d[:1]))


def xoay(p, do, tam=(0, 0)):
    c, s = math.cos(math.radians(do)), math.sin(math.radians(do))
    x, y = p[0] - tam[0], p[1] - tam[1]
    return [tam[0] + x * c - y * s, tam[1] + x * s + y * c]


def cat(a, b, c, d):
    """Hai đoạn cắt nhau thật (không tính chạm đầu mút)."""
    def h(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return h(a, b, c) * h(a, b, d) < 0 and h(c, d, a) * h(c, d, b) < 0


# ---------- đọc file xuất ----------

def doc(p):
    with open(p, encoding="utf-8-sig") as f:
        return json.load(f)


def doi_tuong(xuat):
    for s in xuat.get("spaces", []):
        if s.get("name", "").lower() == "*model_space":
            return s["entities"]
    sys.exit("File xuất không có Model Space. Có đúng là file của GADEXPORT không?")


def hop(lop, mau):
    mau = [mau] if isinstance(mau, str) else mau
    return any(fnmatch.fnmatchcase(lop.upper(), m.upper()) for m in mau)


def dinh(e):
    return [v[:2] for v in e.get("vertices") or []]


def kin(e):
    d = dinh(e)
    return len(d) >= 3 and (e.get("closed") or math.dist(d[0], d[-1]) < 1e-6)


def doan(e):
    if e["type"] == "Line":
        return [(e["start"][:2], e["end"][:2])]
    d = dinh(e)
    r = list(zip(d, d[1:]))
    return r + [(d[-1], d[0])] if e.get("closed") and len(d) > 2 else r


def diem(e):
    p = e.get("position") if e["type"] == "BlockReference" else e.get("center")
    return p[:2] if p else None


def giua(e):
    b = e.get("bbox")
    return [(b["min"][i] + b["max"][i]) / 2 for i in (0, 1)] if b else diem(e)


def noi_chu(e):
    return " ".join(str(e.get("text") or "").split())


# ---------- nền ----------

def lenh_nen(a):
    x = doc(a.xuat); E = doi_tuong(x); cb = []
    dx, dy = (float(t) for t in a.dich.split(","))

    def dat(p):
        q = xoay([p[0] * a.ti_le, p[1] * a.ti_le], a.xoay)
        return [round(q[0] + dx, 3), round(q[1] + dy, 3)]

    chu = [(noi_chu(e), dat(e["position"])) for e in E if e["type"] in ("DBText", "MText") and noi_chu(e)]
    phong, can = [], []
    for e in E:
        if not kin(e):
            continue
        d = [dat(p) for p in dinh(e)]
        if d[0] == d[-1]:
            d.pop()
        cung = e.get("length") and abs(e["length"] - sum(math.dist(p, q) for p, q in doan(e))) > 1e-3 * e["length"]
        if a.lop_cot and hop(e["layer"], a.lop_cot):
            can.append({"dinh": d, "lop": e["layer"]})
        elif a.lop_phong and hop(e["layer"], a.lop_phong):
            m = {"ma": f"P{len(phong) + 1:03d}", "handle": e["handle"], "lop": e["layer"], "dinh": d,
                 "dien_tich": round(dien_tich(d), 3), "chu": [t for t, p in chu if trong(p, d)]}
            phong.append(m)
            if cung:
                cb.append(f"{m['ma']} có cạnh cong; ranh giới chỉ gần đúng")
            if not m["chu"]:
                cb.append(f"{m['ma']} không có tên phòng bên trong")
    if a.lop_phong and not phong:
        cb.append("không có polyline kín nào trên lớp phòng đã nêu")
    if a.lop_cot and not can:
        cb.append("không có polyline kín nào trên lớp vật cản đã nêu")
    xr = [t["name"] for t in x.get("xrefs", [])]
    if xr:
        cb.append("hình trong xref không có ở đây, phải mở riêng file xref rồi xuất: " + ", ".join(xr))
    kq = {"don_vi": (x.get("units") or {}).get("insUnits"), "phong": phong, "vat_can": can, "canh_bao": cb}
    with open(a.ra, "w", encoding="utf-8") as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)
    print(f"{len(phong)} phòng, {len(can)} vật cản, đơn vị {kq['don_vi']} -> {a.ra}")
    if not phong:
        n = collections.Counter(e["layer"] for e in E if kin(e))
        print("Lớp có polyline kín:", ", ".join(f"{k} ({v})" for k, v in n.most_common(20)) or "không có")
    for c in cb:
        print("CẢNH BÁO", c)
    return 0


# ---------- rải lưới ----------

def luoi(d, s_max, tuong_max, dt_max=None, goc=0):
    """Lưới đều; nhịp a, cách tường a/2. Trả (hàng điểm, a, b)."""
    q = [xoay(p, -goc) for p in d]
    x0, x1 = min(p[0] for p in q), max(p[0] for p in q)
    y0, y1 = min(p[1] for p in q), max(p[1] for p in q)
    L, B, s = x1 - x0, y1 - y0, min(s_max, 2 * tuong_max)
    nx, ny = max(1, math.ceil(L / s - 1e-9)), max(1, math.ceil(B / s - 1e-9))
    while dt_max and L / nx * B / ny > dt_max * (1 + 1e-9):
        if L / nx >= B / ny:
            nx += 1
        else:
            ny += 1
    a, b = L / nx, B / ny
    hang = [[xoay([x0 + a * (i + .5), y0 + b * (j + .5)], goc) for i in range(nx)] for j in range(ny)]
    return [[p for p in h if trong(p, d)] for h in hang], a, b


def ho_phu(d, P, r):
    """Chỗ xa thiết bị nhất trong phòng: (khoảng cách, điểm). Không xét tường, dầm che."""
    x0, x1 = min(p[0] for p in d), max(p[0] for p in d)
    y0, y1 = min(p[1] for p in d), max(p[1] for p in d)
    n = max(20, min(200, math.ceil(max(x1 - x0, y1 - y0) / r * 12)))
    mau = [[x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n] for i in range(n + 1) for j in range(n + 1)]
    mau = [p for p in mau if trong(p, d)] + d
    return max(((min(math.dist(p, q) for q in P) if P else math.inf), p) for p in mau)


def lenh_rai(a):
    nen = doc(a.nen)
    ph = next((p for p in nen["phong"] if p["ma"] == a.phong), None) or sys.exit(f"Không có phòng {a.phong}")
    if bool(a.khoi) != bool(a.lop):
        sys.exit("--khoi và --lop phải đi cùng nhau")
    for ten, v in (("--s-max", a.s_max), ("--tuong-max", a.tuong_max), ("--lo", a.lo)):
        if v <= 0:
            sys.exit(f"{ten} phải lớn hơn 0")
    d = ph["dinh"]
    hang, na, nb = luoi(d, a.s_max, a.tuong_max, a.dt_max, a.goc)
    P, loi = [p for h in hang for p in h], []
    r = a.r or a.s_max / math.sqrt(2)
    xa, cho = ho_phu(d, P, r)
    print(f"{a.phong} {' / '.join(ph.get('chu') or [])}: {len(P)} thiết bị, nhịp {na:.0f} x {nb:.0f}, "
          f"cách tường {na / 2:.0f} và {nb / 2:.0f}, chỗ xa nhất {xa:.0f} (cho phép {r:.0f})")
    if xa > r * 1.001:
        loi.append(f"hở vùng phủ quanh ({cho[0]:.0f}, {cho[1]:.0f}); phải thêm thiết bị hoặc chia phòng")
    if a.s_min and len(P) > 1:
        g = min(math.dist(p, q) for i, p in enumerate(P) for q in P[:i])
        if g < a.s_min:
            loi.append(f"hai thiết bị cách nhau {g:.0f}, nhỏ hơn {a.s_min:.0f}")
    for p in P:
        t = cach_vien(p, d)
        if a.tuong_min and t < a.tuong_min:
            loi.append(f"({p[0]:.0f}, {p[1]:.0f}) cách tường {t:.0f}, nhỏ hơn {a.tuong_min:.0f}")
        for v in nen.get("vat_can", []):
            c = 0 if trong(p, v["dinh"]) else cach_vien(p, v["dinh"])
            if c == 0 or c < a.cach_vat_can:
                loi.append(f"({p[0]:.0f}, {p[1]:.0f}) " + ("nằm trong vật cản" if c == 0 else f"cách vật cản {c:.0f}"))
    lenh = []
    canh = list(zip(d, d[1:] + d[:1]))
    if a.lop_nhanh:
        for h in hang:
            for p, q in zip(h, h[1:]):
                if any(cat(p, q, u, v) for u, v in canh):
                    loi.append(f"nhánh từ ({p[0]:.0f}, {p[1]:.0f}) đi xuyên tường nên chưa nối")
                elif any(cat(p, q, u, v) for w in nen.get("vat_can", []) for u, v in zip(w["dinh"], w["dinh"][1:] + w["dinh"][:1])):
                    loi.append(f"nhánh từ ({p[0]:.0f}, {p[1]:.0f}) đi xuyên vật cản nên chưa nối; thử --goc 90 hoặc dời nhánh")
                else:
                    lenh.append({"type": "line", "x1": round(p[0], 1), "y1": round(p[1], 1),
                                 "x2": round(q[0], 1), "y2": round(q[1], 1), "layer": a.lop_nhanh})
    if a.khoi:
        lenh += [{"type": "insert", "block": a.khoi, "x": round(p[0], 1), "y": round(p[1], 1),
                  "rotation": a.goc, "layer": a.lop} for p in P]
    for t in loi:
        print("LỖI", t)
    if a.ra:
        with open(a.ra, "w", encoding="utf-8") as f:
            json.dump({"phong": a.phong, "diem": [[round(v, 1) for v in p] for p in P], "loi": loi,
                       "lo": [lenh[i:i + a.lo] for i in range(0, len(lenh), a.lo)]}, f, ensure_ascii=False, indent=1)
        print(f"{len(lenh)} đối tượng, {math.ceil(len(lenh) / a.lo)} lô -> {a.ra}")
    return 1 if loi else 0


# ---------- kiểm ----------

class O:
    """Lưới ô để tìm đối tượng gần nhau mà không so mọi cặp."""
    def __init__(self, co):
        self.co, self.o = max(co, 1e-6), collections.defaultdict(list)

    def khoa(self, x0, y0, x1, y1):
        c = self.co
        for i in range(math.floor(x0 / c), math.floor(x1 / c) + 1):
            for j in range(math.floor(y0 / c), math.floor(y1 / c) + 1):
                yield i, j

    def them(self, hop_, v):
        for k in self.khoa(*hop_):
            self.o[k].append(v)

    def gan(self, hop_):
        r = {}
        for k in self.khoa(*hop_):
            for v in self.o.get(k, ()):
                r[id(v)] = v
        return r.values()


def quanh(p, s):
    return p[0] - s, p[1] - s, p[0] + s, p[1] + s


def hop_doan(a, b, s=0):
    return min(a[0], b[0]) - s, min(a[1], b[1]) - s, max(a[0], b[0]) + s, max(a[1], b[1]) + s


def o_doan(D, s):
    """Cỡ ô theo chiều dài trung bình; đoạn quá dài vẫn đúng, chỉ chậm hơn."""
    tb = sum(math.dist(a, b) for _, a, b in D) / len(D) if D else 1
    o = O(max(tb, s, max((math.dist(a, b) for _, a, b in D), default=1) / 200))
    for v in D:
        o.them(hop_doan(v[1], v[2], s), v)
    return o


def ten(e):
    p = giua(e)
    return f"{e['type']} {e['handle']} lớp {e['layer']}" + (f" tại ({p[0]:.0f}, {p[1]:.0f})" if p else "")


def ds_doan(E, mau):
    return [(e, a, b) for e in E if hop(e["layer"], mau) and e["type"] in ("Line", "Polyline", "Polyline2d")
            for a, b in doan(e)]


def ds_diem(E, mau):
    return [(e, diem(e)) for e in E if e["type"] in ("BlockReference", "Circle") and diem(e) and hop(e["layer"], mau)]


def kiem(E, truoc, pc, nen=None, chi=None):
    """Trả (lỗi, chưa kiểm)."""
    loi, chua = [], []
    cu, nay = {e["handle"]: e for e in truoc}, {e["handle"]: e for e in E}
    moi = [e for e in E if e["handle"] not in cu]
    luat = pc.get("luat", {})

    # 1. không ai động vào hình có sẵn
    for h, e in cu.items():
        if h not in nay:
            loi.append("mất đối tượng có sẵn: " + ten(e))
        elif nay[h] != e:
            loi.append("đối tượng có sẵn bị đổi: " + ten(e))

    # 2. đúng lớp, đúng khu, không ai trống việc. Một hệ chia nhiều khu thì nhiều việc dùng chung lớp
    viec = {t: v for t, v in pc.get("viec", {}).items() if not chi or t in chi}
    for t in set(chi or ()) - set(viec):
        loi.append(f"phân công không có việc {t}")

    def trong_khu(e, v):
        p, k = giua(e), [pc["khu"][x] for x in v.get("khu", [])]
        return not k or not p or any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for x0, y0, x1, y1 in k)
    co_hinh = set()
    for e in moi:
        dung_lop = [t for t, v in viec.items() if hop(e["layer"], v["lop"])]
        dung = [t for t in dung_lop if trong_khu(e, viec[t])]
        co_hinh.update(dung)
        if not dung_lop:
            loi.append("nằm ngoài các lớp đã giao: " + ten(e))
        elif not dung:
            loi.append("ngoài khu được giao: " + ten(e))
    chua += [f"{t}: chưa có đối tượng nào trên {', '.join(v['lop'])}" for t, v in viec.items() if t not in co_hinh]
    if not moi:
        chua.append("không có đối tượng mới nào so với file trước")

    # 3. trùng
    thay = {}
    for e in moi:
        if e["type"] == "BlockReference":
            k = ("k", e["layer"], e.get("blockName"), *(round(v) for v in e["position"][:2]))
        elif e["type"] == "Line":
            k = ("l", e["layer"], *sorted(tuple(round(v) for v in e[c][:2]) for c in ("start", "end")))
        elif e["type"] == "Circle":
            k = ("c", e["layer"], round(e["radius"]), *(round(v) for v in e["center"][:2]))
        else:
            continue
        if k in thay:
            loi.append(f"vẽ trùng {thay[k]}: " + ten(e))
        thay.setdefault(k, e["handle"])

    # 4. thiết bị phải nằm trên ống hoặc cáp
    for l in luat.get("noi", []):
        nhan, s = f"nối {l['thiet_bi']}", l.get("sai_so")
        T, D = ds_diem(E, l["thiet_bi"]), ds_doan(E, l["ong"])
        if s is None or not T:
            chua.append(nhan + (": chưa có sai_so" if s is None else ": không thấy thiết bị"))
            continue
        o = o_doan(D, s)
        for e, p in T:
            if not any(cach_doan(p, a, b) <= s for _, a, b in o.gan(quanh(p, 0))):
                loi.append("chưa có ống hoặc cáp nối tới: " + ten(e))

    # 5. mạng ống phải liền về nguồn
    for l in luat.get("lien_thong", []):
        nhan, s = f"liền mạch {l['ong']}", l.get("sai_so")
        D, N = ds_doan(E, l["ong"]), ds_diem(E, l["nguon"])
        if s is None or not D or not N:
            chua.append(nhan + (": chưa có sai_so" if s is None else ": không thấy ống" if not D else ": không thấy nguồn"))
            continue
        cha = list(range(len(D)))

        def goc(i):
            while cha[i] != i:
                cha[i] = cha[cha[i]]; i = cha[i]
            return i
        o = o_doan([(i, a, b) for i, (_, a, b) in enumerate(D)], s)
        for i, (_, a, b) in enumerate(D):
            for p in (a, b):
                for j, c, d in o.gan(quanh(p, 0)):
                    if j != i and cach_doan(p, c, d) <= s:
                        cha[goc(i)] = goc(j)
        # ống qua thân thiết bị (van, khớp) thì khối là chỗ nối
        for _, p in ds_diem(E, l.get("qua", []) + ([l["nguon"]] if isinstance(l["nguon"], str) else l["nguon"])):
            g = [j for j, c, d in o.gan(quanh(p, 0)) if cach_doan(p, c, d) <= s]
            for j in g[1:]:
                cha[goc(j)] = goc(g[0])
        co = {goc(j) for _, p in N for j, c, d in o.gan(quanh(p, 0)) if cach_doan(p, c, d) <= s}
        roi = collections.OrderedDict()
        for i, (e, _, _) in enumerate(D):
            if goc(i) not in co:
                roi.setdefault(goc(i), []).append(e)
        for g in roi.values():
            loi.append(f"cụm {len(g)} đoạn không liền về {l['nguon']}: từ " + ten(g[0]))

    # 6. khoảng cách tối thiểu giữa hai hệ
    for l in luat.get("cach", []):
        nhan, m = f"khoảng cách {l['a']} - {l['b']}", l.get("min")
        A, B = ds_diem(E, l["a"]), [(e, p, p) for e, p in ds_diem(E, l["b"])] + ds_doan(E, l["b"])
        if m is None or not A or not B:
            chua.append(nhan + (": chưa có min" if m is None else ": một bên không có đối tượng"))
            continue
        o, bao = o_doan(B, m), set()
        for e, p in A:
            for f, c, d in o.gan(quanh(p, 0)):
                k = frozenset((e["handle"], f["handle"]))
                if len(k) == 2 and k not in bao and cach_doan(p, c, d) < m - 1e-6:
                    bao.add(k)
                    loi.append(f"cách {cach_doan(p, c, d):.0f} < {m:.0f}: {ten(e)} và {ten(f)}")

    # 7. thiết bị nằm trong cột, vật cản
    for l in luat.get("khong_nam_trong", []):
        V = [dinh(e) for e in E if l.get("vung") and hop(e["layer"], l["vung"]) and kin(e)]
        V += [v["dinh"] for v in (nen or {}).get("vat_can", [])]
        T = ds_diem(moi, l["thiet_bi"])
        if not V or not T:
            chua.append(f"vật cản {l['thiet_bi']}: " + ("không có dữ liệu vật cản" if not V else "không thấy thiết bị"))
            continue
        for e, p in T:
            if any(trong(p, v) for v in V):
                loi.append("nằm trong cột hoặc vật cản: " + ten(e))

    # 8. chữ mới đè chữ khác
    C = [e for e in E if e["type"] in ("DBText", "MText") and e.get("bbox") and noi_chu(e)]
    if C:
        def hc(e):
            b = e["bbox"]; s = .05 * (e.get("height") or 0)
            return b["min"][0] + s, b["min"][1] + s, b["max"][0] - s, b["max"][1] - s
        o = O(sum(hc(e)[2] - hc(e)[0] for e in C) / len(C))
        for e in C:
            o.them(hc(e), e)
        bao = set()
        for e in moi:
            if e in C:
                a = hc(e)
                for f in o.gan(a):
                    b, k = hc(f), frozenset((e["handle"], f["handle"]))
                    if len(k) == 2 and k not in bao and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                        bao.add(k)
                        loi.append(f"chữ đè nhau: \"{noi_chu(e)[:30]}\" và \"{noi_chu(f)[:30]}\", " + ten(e))
    return loi, chua


def lenh_kiem(a):
    loi, chua = kiem(doi_tuong(doc(a.xuat)), doi_tuong(doc(a.truoc)), doc(a.phan_cong), doc(a.nen) if a.nen else None,
                     a.viec.split(",") if a.viec else None)
    for t in loi:
        print("LỖI", t)
    for t in chua:
        print("CHƯA KIỂM", t)
    print(f"{len(loi)} lỗi, {len(chua)} mục chưa kiểm")
    return 1 if loi else 2 if chua else 0


def lenh_dem(a):
    k, d = collections.Counter(), collections.Counter()
    for e in doi_tuong(doc(a.xuat)):
        if hop(e["layer"], a.lop):
            if e["type"] == "BlockReference":
                k[e["layer"], e.get("blockName") or "?"] += 1
            elif e["type"] in ("Line", "Polyline", "Polyline2d", "Arc"):
                d[e["layer"]] += e.get("length") or sum(math.dist(p, q) for p, q in doan(e))
    for (l, b), n in sorted(k.items()):
        print(f"{l}\t{b}\t{n}")
    for l, v in sorted(d.items()):
        print(f"{l}\tchiều dài\t{v:.0f}")
    if not k and not d:
        print("Không có đối tượng nào trên các lớp này"); return 1
    return 0


def lenh_moi(a):
    cu = {e["handle"] for e in doi_tuong(doc(a.truoc))}
    print(",".join(e["handle"] for e in doi_tuong(doc(a.xuat)) if e["handle"] not in cu and hop(e["layer"], a.lop)))
    return 0


def main(argv=None):
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__); return 0
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="lenh", required=True)
    q = s.add_parser("nen"); q.add_argument("xuat"); q.add_argument("--ra", required=True)
    q.add_argument("--lop-phong", action="append"); q.add_argument("--lop-cot", action="append")
    q.add_argument("--dich", default="0,0"); q.add_argument("--ti-le", type=float, default=1); q.add_argument("--xoay", type=float, default=0)
    q = s.add_parser("rai"); q.add_argument("nen"); q.add_argument("--phong", required=True)
    for t in ("--s-max", "--tuong-max"):
        q.add_argument(t, type=float, required=True)
    for t in ("--s-min", "--tuong-min", "--dt-max", "--r"):
        q.add_argument(t, type=float)
    q.add_argument("--goc", type=float, default=0); q.add_argument("--cach-vat-can", type=float, default=0)
    for t in ("--khoi", "--lop", "--lop-nhanh", "--ra"):
        q.add_argument(t)
    q.add_argument("--lo", type=int, default=10)
    q = s.add_parser("kiem"); q.add_argument("xuat"); q.add_argument("--phan-cong", required=True)
    q.add_argument("--truoc", required=True); q.add_argument("--nen"); q.add_argument("--viec")
    q = s.add_parser("dem"); q.add_argument("xuat"); q.add_argument("--lop", action="append", required=True)
    q = s.add_parser("moi"); q.add_argument("xuat"); q.add_argument("--truoc", required=True); q.add_argument("--lop", action="append", required=True)
    a = p.parse_args(argv)
    return {"nen": lenh_nen, "rai": lenh_rai, "kiem": lenh_kiem, "dem": lenh_dem, "moi": lenh_moi}[a.lenh](a)


if __name__ == "__main__":
    sys.exit(main())
