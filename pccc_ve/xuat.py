"""Xuất bản vẽ DXF.
  python -m pccc_ve.xuat pdf TEP.dxf THUMUC        mỗi tờ một trang trong THUMUC/<tệp>.pdf
  python -m pccc_ve.xuat anh TEP.dxf THUMUC [dpi] [TỜ] [x0,y0,x1,y1]   ảnh từng tờ; khung cắt theo mm giấy
  python -m pccc_ve.xuat dwg TEP.dxf THUMUC        cần ODA File Converter; không có thì SAVEAS trong AutoCAD
"""
import pathlib
import sys

import ezdxf
import pymupdf
from ezdxf.addons.drawing import Frontend, RenderContext, config, layout
from ezdxf.addons.drawing.pymupdf import PyMuPdfBackend

from .ban_ve import CO_NET


def trang(doc, ten):
    ps = doc.layouts.get(ten)
    # Trình kết xuất chia kiểu nét theo mm giấy rồi vẫn nhân thêm tỷ lệ khung nhìn k. DXF ghi hệ số
    # CO_NET x k (đúng cho AutoCAD, PSLTSCALE = 0) nên ở đây đổi thành CO_NET / k. Chỉ trong bộ nhớ.
    if not doc.header.get("$PSLTSCALE", 1) and not getattr(doc, "_da_bu_net", False):
        for e in doc.modelspace().query("LINE LWPOLYLINE CIRCLE ARC"):
            e.dxf.ltscale = CO_NET ** 2 / max(e.dxf.ltscale, CO_NET)
        doc._da_bu_net = True
    be = PyMuPdfBackend()
    cfg = config.Configuration(background_policy=config.BackgroundPolicy.WHITE, lineweight_scaling=.6,
                               color_policy=config.ColorPolicy.COLOR, min_lineweight=.05, min_dash_length=.003)
    Frontend(RenderContext(doc), be, config=cfg).draw_layout(ps)
    W, H = ps.dxf.paper_width, ps.dxf.paper_height
    return be.get_pdf_bytes(layout.Page(W, H, layout.Units.mm, layout.Margins.all(0)),
                            settings=layout.Settings(fit_page=False, scale=1))


def cac_to(doc):
    return [n for n in doc.layouts.names_in_taborder() if n != "Model"]


def pdf(tep, thu_muc):
    doc = ezdxf.readfile(tep)
    out = pymupdf.open()
    muc = []
    for i, t in enumerate(cac_to(doc), 1):
        out.insert_pdf(pymupdf.open("pdf", trang(doc, t)))
        muc.append([1, t, i])
    out.set_toc(muc)
    dich = pathlib.Path(thu_muc) / (pathlib.Path(tep).stem + ".pdf")
    dich.parent.mkdir(parents=True, exist_ok=True)
    out.save(dich, deflate=True)
    return dich


def anh(tep, thu_muc, dpi=100, to=None, khung=None):
    doc = ezdxf.readfile(tep)
    ra = []
    for t in [to] if to else cac_to(doc):
        p = pymupdf.open("pdf", trang(doc, t))[0]
        clip = None
        if khung:
            k, H = 72 / 25.4, p.rect.height
            clip = pymupdf.Rect(khung[0] * k, H - khung[3] * k, khung[2] * k, H - khung[1] * k)
        dich = pathlib.Path(thu_muc) / f"{t}{'_ct' if khung else ''}.png"
        dich.parent.mkdir(parents=True, exist_ok=True)
        p.get_pixmap(dpi=int(dpi), clip=clip).save(dich)
        ra.append(dich)
    return ra


def dwg(tep, thu_muc):
    from ezdxf.addons import odafc
    if not odafc.is_installed():
        sys.exit("Không có ODA File Converter. Mở DXF bằng AutoCAD rồi SAVEAS sang DWG 2018, "
                 "hoặc cài ODA File Converter và chạy lại.")
    dich = pathlib.Path(thu_muc) / (pathlib.Path(tep).stem + ".dwg")
    dich.parent.mkdir(parents=True, exist_ok=True)
    odafc.convert(tep, dich, version="R2018", replace=True)
    return dich


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ("pdf", "anh", "dwg"):
        sys.exit(__doc__)
    if a[0] == "anh":
        k = [float(v) for v in a[5].split(",")] if len(a) > 5 else None
        print(*anh(a[1], a[2], a[3] if len(a) > 3 else 100, a[4] if len(a) > 4 else None, k), sep="\n")
    else:
        print(globals()[a[0]](a[1], a[2]))
