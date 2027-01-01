"""Tra văn bản gốc trong van-ban/. Chỉ dùng thư viện chuẩn; tệp PDF cần lệnh pdftotext.

  tra.py                                 liệt kê văn bản đang có
  tra.py "họng nước" "thời gian" --vb 10  dòng có ĐỦ các từ (không phân biệt hoa thường), kèm ngữ cảnh
  tra.py --dieu H.2.9 --vb 10             toàn văn một điều
  tra.py --bang H.5 --vb 10               một bảng, đến bảng kế tiếp
"""
import argparse, functools, glob, os, re, signal, subprocess, sys, unicodedata

KHO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "van-ban")


# số điều đứng đầu dòng: "H.2.9 Đối với", "3.2.5 Các", "D.2 Việc", "1.4.9"; loại "3.1 (tiếp" và số liệu trong bảng
SO_DIEU = re.compile(r"^\s*((?:[A-Z]\.\d+|\d+\.\d+)(?:\.\d+)*)\.?(?:\s+\d{1,3})?(?:\s+([^\W\d_])|\s*$)")
PHU_LUC = re.compile(r"^\s*(PHỤ LỤC|Phụ lục [A-Z]\s*$)")


def _so_dieu(d):
    m = SO_DIEU.match(d)
    # chữ thường sau số: câu vắt dòng bắt đầu bằng số điều, vd "5.7.1.1.2 đến 5.7.1.1.4", không phải điều mới
    return m[1] if m and (not m[2] or m[2].isupper()) else None


def so_hieu(t):
    """'QCVN 01:2019/BCA' → 'qcvn01bca'; 'QCVN 06' → 'qcvn06'; 'TCVN 7568-14:2025' → 'tcvn756814'.
    Quy chuẩn trùng số giữa các bộ (QCVN 01 của BCA và BCT) nên phải kèm tên bộ."""
    m = re.search(r"(QCVN|TCVN|NFPA|NĐ|TT)[\s-]*(\d+)(?:-(\d{1,2})(?=\D|$))?", unicodedata.normalize("NFC", t), re.I)
    if not m:
        return ""
    bo = re.match(r"[\s:-]*(?:\d{4})?[\s/-]*(BCA|BCT|BXD|BTC|BLĐTBXH|BGTVT)", t[m.end():], re.I) if m[1].upper() == "QCVN" else None
    return "".join(x for x in (*m.groups(), bo and bo[1]) if x).lower()


def gon(t):
    return re.sub(r"[^\w%,.]+", " ", unicodedata.normalize("NFC", t)).lower().strip()


@functools.lru_cache(None)
def doc(p):
    if p.lower().endswith(".pdf"):
        r = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True)
        if r.returncode:
            raise SystemExit(f"không đọc được {p}: cần pdftotext (poppler)")
        return unicodedata.normalize("NFC", r.stdout.decode("utf-8", "replace"))
    with open(p, encoding="utf-8") as f:
        return unicodedata.normalize("NFC", f.read())


def kho():
    """{số hiệu: đường dẫn}"""
    kq = {}
    for p in sorted(glob.glob(os.path.join(KHO, "*.txt")) + glob.glob(os.path.join(KHO, "rieng", "*.*"))):
        h = so_hieu(os.path.basename(p))
        if h and p.lower().endswith((".txt", ".pdf")):
            kq.setdefault(h, p)
    return kq


@functools.lru_cache(None)
def _phang(p):
    # bỏ số trang và tiêu đề chạy giữa trang để câu vắt qua trang vẫn tìm được
    t = re.sub(r"\f", "\n", doc(p))
    t = re.sub(r"(?m)^\s*(\d{1,3}|Q?CVN \d+:\d+/\w+|T?CVN \d+-\d+:\d+)\s*$", "", t)
    return gon(t)


def kiem_trich(can_cu, trich):
    """True: trích có trong văn bản; False: văn bản có mà không thấy câu trích; None: kho chưa có văn bản này."""
    h = so_hieu(can_cu)
    ds = [p for x, p in kho().items() if h and (x == h or (h.startswith("qcvn") and x.startswith(h)))]
    return None if not ds else any(gon(trich) in _phang(p) for p in ds)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # "| head" không báo lỗi
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("tu", nargs="*")
    a.add_argument("--vb", help="một phần số hiệu, vd 10, 06, 7568, 01bca, 02bct")
    a.add_argument("--dieu")
    a.add_argument("--bang")
    a.add_argument("--dong", type=int, default=2, help="số dòng ngữ cảnh")
    a = a.parse_args()
    ds = {h: p for h, p in kho().items() if not a.vb or a.vb.lower().replace("-", "") in h}
    if not ds:
        sys.exit(f"kho không có văn bản khớp '{a.vb}'; đang có: {', '.join(kho())}")
    if not (a.tu or a.dieu or a.bang):
        for h, p in ds.items():
            print(h, os.path.relpath(p, KHO))
        return
    thay = 0
    for h, p in ds.items():
        trang, ds_dong = 1, []
        for d in doc(p).split("\n"):
            trang += d.count("\f")
            ds_dong.append((trang, d.replace("\f", "").rstrip()))
        if a.dieu or a.bang:
            if a.dieu:
                so = _so_dieu
                dau = lambda d: so(d) == a.dieu
                het = lambda d: PHU_LUC.match(d) or (so(d) and so(d) != a.dieu and not so(d).startswith(a.dieu + "."))
            else:
                ten = r"[a-z]?\.?\s*\d{0,3}\s*([–−-]|\((tiếp|kết))"  # có thể kèm số chú thích chân trang
                dau = re.compile(rf"^\s*Bảng {re.escape(a.bang)}{ten}|^\s*Bảng {re.escape(a.bang)}\.? [A-ZĐ]")
                het = re.compile(rf"^\s*(Bảng (?!{re.escape(a.bang)}\b)[A-Z]?\.?\d+{ten}|([A-Z]\.)\d+(\.\d+)+\s|PHỤ LỤC)")
                dau, het = dau.match, het.match
            i = 0
            while i < len(ds_dong):
                if dau(ds_dong[i][1]):
                    j = i + 1
                    while j < len(ds_dong) and not het(ds_dong[j][1]):
                        j += 1
                    print(f"== {h} trang {ds_dong[i][0]}")
                    print("\n".join(d for _, d in ds_dong[i:min(j, i + 160)]))
                    if j > i + 160:
                        print(f"... còn {j - i - 160} dòng: tra tiếp từng điều con")
                    thay += 1
                    i = j
                else:
                    i += 1
            continue
        can, truoc = [gon(t) for t in a.tu], -99
        for i in range(len(ds_dong)):
            # một câu thường vắt qua hai dòng
            doan = gon(" ".join(d for _, d in ds_dong[i:i + 2]))
            if i - truoc > a.dong and all(c in doan for c in can):
                truoc, thay = i, thay + 1
                print(f"== {h} trang {ds_dong[i][0]}")
                print("\n".join(d for _, d in ds_dong[max(0, i - a.dong):i + 2 + a.dong]))
                if thay >= 40:
                    sys.exit("... còn nữa, thêm từ để lọc")
    if not thay:
        sys.exit("không thấy")


if __name__ == "__main__":
    main()
