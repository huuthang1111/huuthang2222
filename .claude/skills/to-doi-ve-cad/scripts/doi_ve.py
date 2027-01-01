"""Tổ đội vẽ CAD: nhiều agent cùng vẽ một bản vẽ, mỗi agent một phần, ghép lại thành DXF.
Cần: pip install ezdxf shapely matplotlib

  doi_ve.py kiem-khung --goc DIR                 kiểm khung.json, xuất khung.png để người dùng duyệt
  doi_ve.py ve    --goc DIR AI-04 [AI-05 ...]    chạy DIR/ve/AI-04.py, ghi phần của agent đó
  doi_ve.py kiem  --goc DIR [--ai AI-04]         kiểm va chạm, chữ chồng, thiếu mã; mã thoát 1 nếu còn LOI
  doi_ve.py anh   --goc DIR --ra FILE.png [--hinh MB-T1] [--ai AI-04]   ảnh từ DXF để xem mắt
                                                 --vung X0 Y0 X1 Y1: chỉ một vùng, tọa độ của hình
  doi_ve.py ghep  --goc DIR                      ra/ban-ve.dxf, ra/mo-hinh-3d.dxf, ra/xem.html
  doi_ve.py to    --goc DIR [--truoc DIR0 ...] [--ra THƯ_MỤC_ẢNH]   đóng tờ có khung tên: ra/ho-so.dxf, ra/ho-so.pdf
                                                 --truoc: bản vẽ xếp trước trong cùng bộ (kiến trúc, kết cấu)
  doi_ve.py khoi-luong --goc DIR                 ra/khoi-luong.xlsx từ thiết bị, tuyến ống đã vẽ
  doi_ve.py thuyet-minh --goc DIR                ra/thuyet-minh.docx từ DIR/thuyet-minh.md, số lấy từ bản khai
  doi_ve.py xem   --goc DIR [--cong 8765]        xem trực tiếp trong khi các agent đang vẽ
"""
import argparse, http.server, json, os, runpy, sys, traceback

DAY = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [DAY, os.path.join(DAY, "..", "..", "to-doi-pccc", "scripts")]  # bộ PCCC, nếu có cài
from khung import Khung


def ve(k, ma):
    from but import But
    p = os.path.join(k.goc, "ve", ma + ".py")
    if not os.path.exists(p):
        sys.exit(f"chưa có {p}")
    b = But(k, ma)
    try:
        san = {"b": b, "k": k}
        if k.d.get("pccc"):
            import ghep, tinh
            san["p"] = tinh.Tinh(k, ghep.do_dac(k))
        runpy.run_path(p, init_globals=san)
    except Exception:
        traceback.print_exc()
        sys.exit(f"{ma}: script lỗi, phần cũ giữ nguyên")
    if not b.net and not b.ho_so:
        sys.exit(f"{ma}: script không vẽ nét nào")
    b.luu()
    print(f"{ma}: {len(b.net)} nét")


def trang_xem(du_lieu):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "xem.html"), encoding="utf-8") as f:
        # "</" trong chữ của bản vẽ không được đóng thẻ script
        return f.read().replace("/*DU_LIEU*/null", json.dumps(du_lieu, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))


def phuc_vu(k, cong):
    from ghep import doc_phan, du_lieu_xem
    d = os.path.join(k.goc, "phan")

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/":
                nd, loai = trang_xem(None), "text/html"
            elif self.path == "/dau":  # dấu thời gian từng phần, trang hỏi mỗi 2 giây
                nd = json.dumps({f[:-5]: os.path.getmtime(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith(".json")}
                                if os.path.isdir(d) else {})
                loai = "application/json"
            elif self.path == "/du-lieu":
                nd, loai = json.dumps(du_lieu_xem(k, doc_phan(k)), ensure_ascii=False), "application/json"
            else:
                return self.send_error(404)
            nd = nd.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", loai + "; charset=utf-8")
            self.send_header("Content-Length", str(len(nd)))
            self.end_headers()
            self.wfile.write(nd)

        def log_message(self, *a):
            pass
    print(f"Mở http://127.0.0.1:{cong} · Ctrl+C để dừng", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", cong), H).serve_forever()


def anh_khung(k, ra):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(k.tang) + bool(k.thiet_bi)
    fig, axs = plt.subplots(n, 1, figsize=(15, 9 * n), squeeze=False)

    def to(ax, g, **o):
        for q in getattr(g, "geoms", [g]):
            if q.geom_type == "Polygon" and not q.is_empty:
                ax.fill(*q.exterior.xy, **o)
    for ax, (ma, t) in zip(axs[:, 0], k.tang.items()):
        for p in k.phong(ma):
            to(ax, p["long"], color="#dbeafe", ec="#93c5fd")
            ax.text(*p["nhan"], f"{p['ma']} {p['ten']}\n{p['dt']:.1f} m²", ha="center", va="center", fontsize=8)
        # tường có lỗ (phòng kín) nên vẽ bằng nét, không tô
        g = k.tuong_lien(ma)
        for q in getattr(g, "geoms", [g]):
            for v in [q.exterior, *q.interiors]:
                ax.plot(*v.xy, color="#111", lw=1.2)
        for _, p in k.cot():
            to(ax, p, color="#333")
        for c in k.cua(ma):
            ax.plot(*zip(c["a"], c["b"]), color="#e11d48" if c["loai"] == "di" else "#0891b2", lw=2)
            ax.text((c["a"][0] + c["b"][0]) / 2, (c["a"][1] + c["b"][1]) / 2, c["ma"], fontsize=6, color="#be123c")
        for q in k.quet_cua(ma):
            to(ax, q, color="#fecdd3", alpha=.5)
        for v in k.o_trong(ma):
            to(ax, v, fc="none", ec="#0891b2", ls="--")
        from shapely.geometry import Polygon
        for v in t.get("co_dinh", []):
            to(ax, Polygon(v["bien"]), color="#fde68a")
            ax.text(*Polygon(v["bien"]).centroid.coords[0], v["ma"], fontsize=7, ha="center")
        ax.set_aspect("equal")
        ax.set_title(f"{ma} {t.get('ten', '')} · cốt {t['cot_san']} · cao {t['cao']}")
        ax.set_xticks([x for _, x in k.truc_x], [n for n, _ in k.truc_x])
        ax.set_yticks([y for _, y in k.truc_y], [n for n, _ in k.truc_y])
        ax.grid(alpha=.3)
    if k.thiet_bi:
        ax = axs[-1, 0]
        for ma, t in k.thiet_bi.items():
            ax.plot(*t["hinh"].exterior.xy, color="#0f766e", lw=1)
            ax.text(*(t.get("nhan") or t["hinh"].representative_point().coords[0]), t.get("ten", ma), fontsize=7, ha="center")
        ax.set_aspect("equal")
        ax.set_title("Thiết bị, đê, đường")
    fig.tight_layout()
    fig.savefig(ra, dpi=80)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("lenh", choices=["kiem-khung", "ve", "kiem", "anh", "ghep", "xem", "to", "khoi-luong", "thuyet-minh"])
    a.add_argument("ma", nargs="*")
    a.add_argument("--goc", required=True)
    a.add_argument("--ai", action="append")
    a.add_argument("--hinh", action="append")
    a.add_argument("--truoc", action="append", default=[])
    a.add_argument("--ra")
    a.add_argument("--vung", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"))
    a.add_argument("--rong", type=int, default=2200)
    a.add_argument("--cong", type=int, default=8765)
    a = a.parse_args()
    k = Khung(a.goc)
    if a.lenh == "kiem-khung":
        loi = k.kiem()
        print("\n".join("LOI " + x for x in loi) or f"khung ổn: {len(k.tang)} tầng, {len(k.thiet_bi)} thiết bị, {len(k.hinh)} hình, {len(k.doi)} AI")
        anh_khung(k, os.path.join(k.goc, "khung.png"))
        sys.exit(bool(loi))
    if a.lenh == "ve":
        for m in a.ma or sys.exit("thiếu mã AI"):
            ve(k, m)
        return
    if a.lenh == "xem":
        return phuc_vu(k, a.cong)
    import ghep
    if a.lenh == "to":
        import dong_to
        ks = [(os.path.basename(x.goc), x) for x in [Khung(d) for d in a.truoc] + [k]]
        kq = dong_to.kiem(ks)
        phan = [ghep.doc_phan(x) for _, x in ks]
        for (ten, x), p in zip(ks, phan):
            thieu = [m for m in x.doi if m not in p]
            if thieu:
                kq.append(("LOI", f"{ten}: AI chưa vẽ: {', '.join(thieu)}"))
        for x in kq:
            print(" | ".join(x))
        if any(x[0] == "LOI" for x in kq):
            sys.exit(1)
        dong_to.dong([(t, x, p) for (t, x), p in zip(ks, phan)], a.ra)
        return
    if a.lenh in ("khoi-luong", "thuyet-minh"):
        try:
            import khoi_luong, thuyet_minh
        except ModuleNotFoundError as e:
            sys.exit(f"thiếu {e.name}: cần skill to-doi-pccc và pip install openpyxl python-docx")
        sys.exit((khoi_luong if a.lenh == "khoi-luong" else thuyet_minh).chay(k, ghep.doc_phan(k)))
    for h in a.hinh or []:
        if h not in k.hinh:
            sys.exit(f"không có hình {h}; có: {', '.join(k.hinh)}")
    phan = ghep.doc_phan(k, a.ai if a.lenh == "anh" else None)
    if a.lenh == "anh":
        ghep.anh(k, phan, a.ra or sys.exit("thiếu --ra"), a.hinh, a.rong, a.vung)
        print(a.ra)
        return
    kq = ghep.kiem(k, phan)
    if a.ai:  # phần của mình, phần va với mình, và mục thiếu ở hình mình có vẽ
        cua_minh = {g["hinh"] for m in a.ai if m in k.doi for g in k.doi[m]["giao"]}
        kq = [x for x in kq if x[1] in a.ai or any(m in x[3] for m in a.ai) or (not x[1] and x[2] in cua_minh)]
    for x in kq:
        print(" | ".join(x))
    loi = sum(x[0] == "LOI" for x in kq)
    kt = sum(x[0] == "KT" for x in kq)
    print(f"{loi} LOI, {kt} KT (phải sửa kiến trúc), {len(kq) - loi - kt} XEM; {len(phan)}/{len(k.doi)} AI đã vẽ")
    if a.lenh == "kiem":
        sys.exit(bool(loi))
    ra = os.path.join(k.goc, "ra")
    os.makedirs(ra, exist_ok=True)
    doc = ghep.dung_dxf(k, phan)
    sai = doc.audit()
    doc.saveas(os.path.join(ra, "ban-ve.dxf"))
    print(f"ban-ve.dxf: {len(doc.modelspace())} đối tượng, {len(sai.errors)} lỗi cấu trúc")
    d3 = ghep.dung_3d(k, phan)
    if d3:
        d3.saveas(os.path.join(ra, "mo-hinh-3d.dxf"))
        print(f"mo-hinh-3d.dxf: {len(d3.modelspace())} khối")
    if k.d.get("pccc"):
        import kiem_pccc
        with open(os.path.join(ra, "bang-giai-phap.md"), "w", encoding="utf-8") as f:
            f.write(kiem_pccc.bang(k, phan))
        print("bang-giai-phap.md")
    with open(os.path.join(ra, "xem.html"), "w", encoding="utf-8") as f:
        f.write(trang_xem(ghep.du_lieu_xem(k, phan)))
    sys.exit(bool(loi or sai.errors))


if __name__ == "__main__":
    main()
