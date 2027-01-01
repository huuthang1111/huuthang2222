"""Dựng lại DXF bằng trình vẽ của ezdxf để so với PDF; kiểm audit mọi file."""
import sys, glob, os, ezdxf
from ve import GOC
from ezdxf.addons.drawing import RenderContext, Frontend, pymupdf, layout, config
def dung(f, ra, dpi=60):
    d = ezdxf.readfile(f); b = pymupdf.PyMuPdfBackend(); Frontend(RenderContext(d), b, config=config.Configuration(background_policy=config.BackgroundPolicy.WHITE)).draw_layout(d.paperspace())
    open(ra, "wb").write(b.get_pixmap_bytes(layout.Page(841, 594, layout.Units.mm), fmt="png", dpi=dpi))
if __name__ == "__main__":
    if len(sys.argv) > 2: dung(sys.argv[1], sys.argv[2])
    else:
        for f in sorted(glob.glob(os.path.join(GOC, "01_BAN_VE_DXF", "*", "*.dxf"))):
            a = ezdxf.readfile(f).audit(); print(os.path.basename(f), len(a.errors), len(a.fixes)) if a.errors or a.fixes else None
        print("xong")
