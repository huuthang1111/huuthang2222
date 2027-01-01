"""Thuyết minh Word từ DIR/thuyet-minh.md. Mọi con số thiết kế là ô {{...}} lấy từ bản khai, nên không lệch bản vẽ.

  {{sprinkler.Q_Ls}}        thong_so của hệ        {{giao:sprinkler.bom-be.H_m}}   số giao cho hệ khác
  {{cong_trinh.nhom_F}}     pccc.cong_trinh        {{ho_so.chu_dau_tu}}            ô khung tên
  Đứng riêng một dòng: {{bang:sprinkler}} bảng yêu cầu - thiết kế - căn cứ · {{dem:sprinkler}} bảng số lượng
  {{he-phai-co}} · {{lien-dong}} · {{to}} danh mục tờ · {{can-quyet}} (chỉ cho bản nội bộ)
"""
import os, re
import kiem_pccc

O = re.compile(r"\{\{([^{}]+)\}\}")
SO_TAY = re.compile(r"(?<![\w.,/:-])\d+(?:[.,]\d+)?\s*(?:L/s|l/s|m³/h|m³|m3|m²|kW|MPa|bar|phút|Ah|mm/phút|mm/min|m)(?![\w/])")


def so(x):
    if isinstance(x, bool) or x is None:
        return {True: "có", False: "không", None: "-"}[x]
    if isinstance(x, (int, float)):
        t = f"{x:,.2f}".rstrip("0").rstrip(".") if isinstance(x, float) else f"{x:,}"
        t = t.replace(",", " ").replace(".", ",")
        return t.replace(" ", ".") if abs(x) >= 10000 else t.replace(" ", "")
    return ", ".join(so(y) for y in x) if isinstance(x, (list, tuple)) else str(x)


class Nguon:
    def __init__(self, k, phan):
        self.k, self.ds = k, {h: x for h, (_, x) in kiem_pccc.khai(phan).items()}

    def _he(self, h):
        if h not in self.ds:
            raise KeyError(f"chưa có bản khai hệ {h}")
        return self.ds[h]

    def o(self, t):
        t = t.strip()
        if t.startswith("giao:"):
            h, d, c = t[5:].split(".", 2)
            return so(self._he(h)["giao"][d][c])
        h, c = t.split(".", 1)
        kho = self.k.d["pccc"].get("cong_trinh", {}) if h == "cong_trinh" else self.k.d.get("ho_so", {}) if h == "ho_so" else self._he(h)["thong_so"]
        for q in c.split("."):
            kho = kho[q]
        return so(kho)

    def bang(self, t):
        """Bảng đứng riêng một dòng; None nếu không phải ô bảng."""
        t = t.strip()
        if t.startswith("bang:"):
            x = self._he(t[5:])
            return [["Mục", "Yêu cầu", "Thiết kế", "Căn cứ"]] + [[r.get("muc", ""), so(r.get("yeu_cau")), so(r.get("thiet_ke")), r.get("can_cu", "")] for r in x["yeu_cau"]]
        if t.startswith("dem:"):
            from khoi_luong import TEN
            return [["Thiết bị", "Số lượng"]] + [[TEN.get(a, a), so(b)] for a, b in self._he(t[4:])["thong_so"].get("dem", {}).items()]
        if t == "he-phai-co":
            he = self.k.d["pccc"].get("he", {})
            return [["Hệ thống", "Trang bị", "Căn cứ"]] + [[n, "Bắt buộc" if he.get(h, {}).get("phai_co") else "Chủ đầu tư yêu cầu" if he.get(h, {}).get("van_lam")
                                                            else "Không bắt buộc" if h in he else "CHƯA XÁC ĐỊNH", he.get(h, {}).get("can_cu", "")]
                                                           for h, n in kiem_pccc.danh_muc(self.k).items()]
        if t == "lien-dong":
            return [["Tín hiệu vào", "Thiết bị tác động"]] + [list(c) for c in self._he("dien")["thong_so"].get("lien_dong", [])]
        if t == "to":
            return [["Ký hiệu", "Tên bản vẽ"]] + [[x["so"], x["ten"]] for x in self.k.d.get("to", [])]
        if t == "can-quyet":
            ten = kiem_pccc.danh_muc(self.k)
            ds = [[ten.get(h, h), q] for h, x in self.ds.items() for q in x["can_quyet"]]
            return [["Hệ", "Nội dung cần quyết"]] + ds
        return None


def chay(k, phan):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
    p = os.path.join(k.goc, "thuyet-minh.md")
    if not os.path.exists(p):
        print(f"LOI | chưa có {p}; mẫu ở to-doi-pccc/references/thuyet-minh.mau.md")
        return 1
    ng, loi, tay, noi_bo = Nguon(k, phan), [], [], set()
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height, s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(21), Cm(29.7), Cm(3), Cm(2), Cm(2), Cm(2)
    for ten in ("Normal", "Heading 1", "Heading 2", "Heading 3", "Title"):
        f = d.styles[ten].font
        f.name, f.color.rgb = "Times New Roman", RGBColor(0, 0, 0)
        rp = d.styles[ten].element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("w:eastAsia", "w:ascii", "w:hAnsi", "w:cs"):
            rp.set(qn(a), "Times New Roman")
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            rp.attrib.pop(qn(a), None)
    for ten, c in (("Normal", 13), ("Heading 1", 14), ("Heading 2", 13), ("Heading 3", 13), ("Title", 18)):
        d.styles[ten].font.size = Pt(c)

    def dien(t, n):
        def thay(m):
            try:
                return ng.o(m[1])
            except (KeyError, ValueError, TypeError) as e:
                loi.append(f"dòng {n}: {{{{{m[1]}}}}} không có trong bản khai ({e})")
                return "[THIẾU SỐ]"
        return O.sub(thay, t)

    def doan(t, kieu=None):
        q = d.add_paragraph(style=kieu)
        for i, x in enumerate(re.split(r"\*\*", t)):
            if x:
                q.add_run(x).bold = bool(i % 2)
        return q

    def bang(r):
        b = d.add_table(len(r), len(r[0]), style="Table Grid")
        b.autofit = False
        rong = {2: (5.5, 10.5), 3: (5, 3.5, 7.5), 4: (3.3, 4.4, 5, 3.3)}.get(len(r[0]), (16 / len(r[0]),) * len(r[0]))
        for c, w in zip(b.columns, rong):
            c.width = Cm(w)
        for i, h in enumerate(r):
            b.rows[i]._tr.get_or_add_trPr().append(b.rows[i]._tr.makeelement(qn("w:cantSplit"), {}))
            for j, x in enumerate(h):
                noi_bo.update(re.findall(r"\bAI-\d+[^,;.)]{0,40}", str(x)))
                b.cell(i, j).width = Cm(rong[j])
                c = b.cell(i, j).paragraphs[0]
                c.paragraph_format.space_after = Pt(0)
                u = c.add_run(str(x))
                u.font.size, u.bold = Pt(11), i == 0
        hang = b.rows[0]._tr.get_or_add_trPr()
        hang.append(hang.makeelement(qn("w:tblHeader"), {qn("w:val"): "true"}))
        d.add_paragraph()
    with open(p, encoding="utf-8") as f:
        dong = f.read().splitlines()
    md = []
    for n, t in enumerate([*dong, ""], 1):
        if t.startswith("|"):
            o = [dien(x.strip(), n) for x in t.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", x) for x in o):
                md.append(o)
            continue
        if md:
            bang([r + [""] * (len(md[0]) - len(r)) for r in md])
            md = []
        if not t.strip():
            continue
        m = re.fullmatch(r"\s*\{\{([^{}]+)\}\}\s*", t)
        if m:
            try:
                r = ng.bang(m[1])
            except KeyError as e:
                loi.append(f"dòng {n}: {e}")
                continue
            if r:
                bang(r)
                continue
        # số hiệu văn bản, điều khoản không tính là số gõ tay
        tay += [f"dòng {n}: “{x}”" for x in SO_TAY.findall(O.sub("", t))]
        x = dien(t, n)
        m = re.match(r"(#{1,4})\s+(.*)", x)
        if m:
            if len(m[1]) == 1:
                d.add_paragraph(m[2], style="Title").alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                d.add_heading(m[2], len(m[1]) - 1)
        elif re.match(r"\s*[-*] ", x):
            doan(re.sub(r"^\s*[-*] ", "", x), "List Bullet")
        else:
            doan(x).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    ra = os.path.join(k.goc, "ra")
    os.makedirs(ra, exist_ok=True)
    d.core_properties.title, d.core_properties.author = "Thuyết minh thiết kế PCCC: " + k.d["du_an"], ""
    d.save(os.path.join(ra, "thuyet-minh.docx"))
    thieu = [h for h, v in k.d["pccc"].get("he", {}).items() if (v.get("phai_co") or v.get("van_lam")) and f":{h}}}}}" not in "\n".join(dong)]
    for x in loi:
        print("LOI | " + x)
    for x in tay:
        print("XEM | số gõ tay, nên thay bằng ô {{...}}: " + x)
    for x in sorted(noi_bo):
        print(f"XEM | mã AI lọt vào thuyết minh, sửa lời trong bản khai: {x}")
    if "{{can-quyet}}" in "\n".join(dong):
        print("XEM | còn mục {{can-quyet}}: bản nội bộ, bỏ trước khi nộp")
    for h in thieu:
        print(f"XEM | thuyết minh chưa có bảng của hệ {h}")
    print(f"thuyet-minh.docx: {len(loi)} LOI, {len(tay)} số gõ tay, {len(thieu)} hệ thiếu bảng")
    return bool(loi)
