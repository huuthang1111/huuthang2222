"""Tra trị số tiêu chuẩn có theo dõi trạng thái đối chiếu.

Mỗi lần `lay()` một số chưa đối chiếu bản gốc, số đó vào danh sách XM (cần xác minh)
và bản vẽ dùng nó mang nhãn "BẢN NHÁP". Trị số riêng của dự án đặt ở mục "tieu_chuan"
của du-an.json, cùng cấu trúc, và được ưu tiên.
"""
import json
import pathlib


class ThieuTriSo(Exception):
    "Chưa có trị số tiêu chuẩn; phải tra, không được tự điền."


class TieuChuan:
    def __init__(self, rieng=None):
        goc = pathlib.Path(__file__).with_name("tieu-chuan.json")
        self.bang = {k: v for k, v in json.loads(goc.read_text("utf-8")).items() if not k.startswith("_")}
        self.bang.update(rieng or {})
        self.can_xac_minh = {}

    def muc(self, ma):
        if ma not in self.bang:
            raise KeyError(f"Không có mã '{ma}' trong tieu-chuan.json")
        m = self.bang[ma]
        if not (m["trang_thai"] == "da_doi_chieu" and m.get("doi_chieu")):
            self.can_xac_minh[ma] = m
        return m

    def lay(self, ma, bat_buoc=True):
        m = self.muc(ma)
        if m["gia_tri"] is None and bat_buoc:
            raise ThieuTriSo(f"{ma}: {m['noi_dung']} ({m['van_ban']}, {m['dieu']}). {m['nguon']}")
        return m["gia_tri"]

    def can_cu(self, ma, thiet_ke):
        """Dòng (căn cứ, yêu cầu, thiết kế) cho bảng đối chiếu trên tờ. Không ghi kết luận."""
        m = self.muc(ma)
        dieu = m["dieu"]
        noi = f"{m['van_ban']}" + (f", {dieu if dieu[:1].isalpha() else 'điều ' + dieu}" if dieu else "")
        v = m["gia_tri"]
        so = "chờ tra bản gốc" if v is None else f"{m['so_sanh']} {so_vn(v)} {m.get('don_vi', 'mm')}"
        return noi, f"{m['noi_dung']}: {so}", str(thiet_ke)


def so_vn(v, le=None):
    "Số kiểu Việt Nam: 10200 -> 10.200; 0.08 -> 0,08"
    s = f"{v:,.{le}f}" if le is not None else (f"{v:,}" if isinstance(v, int) else f"{v:,.6g}")
    return s.replace(",", "_").replace(".", ",").replace("_", ".")
