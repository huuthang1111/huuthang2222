"""Sổ lỗi và cổng nộp của một hồ sơ PCCC. Chỉ dùng thư viện chuẩn, Python 3.8+.
Sổ nằm ở HOSO/00_QUY_TRINH/so.json. Mọi lệnh cần --goc HOSO.

  so_cong.py them  --goc HOSO --ai AGENT --muc CHAN|SUA|HOI|GOIY --vi-tri "tờ/file, vị trí" --noi-dung "..." [--can-cu "..."]
  so_cong.py them-nhieu --goc HOSO --ai AGENT --tep ds.json    [{"muc","vi_tri","noi_dung","can_cu"}, ...]
  so_cong.py sua   --goc HOSO --ai AGENT --ma L001 --cach "đã sửa gì, ở đâu"
  so_cong.py dong  --goc HOSO --ai AGENT_SOAT --ma L001 --cach "đã kiểm thế nào"     (khác người đã sửa)
  so_cong.py mo-lai --goc HOSO --ai AGENT_SOAT --ma L001 --cach "còn sai gì"
  so_cong.py rut    --goc HOSO --ai AGENT_SOAT --ma L001 --cach "vì sao ghi nhầm"      (chỉ người đã ghi)
  so_cong.py trung  --goc HOSO --ai AGENT_SOAT --ma L009 --voi L001     gộp L009 vào L001, giữ mức nặng hơn
  so_cong.py chap-nhan --goc HOSO --ma L001 --cach "nguyên văn quyết định của người dùng"
  so_cong.py bat-dau --goc HOSO --ai AGENT_SOAT       chụp dấu vân tay hồ sơ, liệt kê file đổi từ lượt trước
  so_cong.py xong    --goc HOSO --ai AGENT_SOAT --pham-vi "đã kiểm gì" [--chua-kiem "phần chưa kiểm"]
                    --chua-kiem tự mở một mục HOI để người dùng quyết
  so_cong.py xem   --goc HOSO [--mo]                  in sổ (chỉ mục chưa đóng nếu có --mo)
  so_cong.py cong  --goc HOSO                         mã thoát 0: được nộp; 1: chưa, kèm lý do

Mức: CHAN sai căn cứ hoặc sai kỹ thuật, SUA phải sửa, HOI chờ người dùng quyết hoặc cấp số liệu, GOIY nên làm.
CHAN, SUA, HOI chưa đóng thì cổng không mở.
"""
import argparse, contextlib, datetime, hashlib, json, os, sys, time

SOAT = ("pccc-phap-ly", "pccc-soat-loi", "pccc-tham-dinh-vien")
CHUYEN_NGANH = ("pccc-td-kien-truc", "pccc-td-nuoc", "pccc-td-dien-khoi", "pccc-td-cong-nghiep")  # không bắt buộc, nhưng đã bắt đầu thì phải xong
MUC = ("CHAN", "SUA", "HOI", "GOIY")  # nặng đến nhẹ
CHUA_XONG = ("mở", "đã sửa")
THU_MUC = "00_QUY_TRINH"
BO_THU_MUC = {THU_MUC, "00_BACKUP_GOC", "06_KIEM_TRA", ".git"}
BO_DUOI = (".bak", ".dwl", ".dwl2", ".tmp", ".sv$")


def gio():
    return datetime.datetime.now().isoformat(timespec="seconds")


def van_tay(goc):
    """{đường dẫn tương đối: sha256} của mọi file thuộc hồ sơ."""
    def loi(e):
        raise e  # thư mục không đọc được mà bỏ qua thì cổng sẽ mở sai
    kq = {}
    for d, ds, fs in os.walk(goc, onerror=loi):
        ds[:] = [x for x in ds if x not in BO_THU_MUC]
        for f in fs:
            if f.startswith("~$") or f.startswith(".") or f.lower().endswith(BO_DUOI):
                continue
            p = os.path.join(d, f)
            h = hashlib.sha256()
            with open(p, "rb") as fh:
                for b in iter(lambda: fh.read(1 << 22), b""):
                    h.update(b)
            kq[os.path.relpath(p, goc).replace("\\", "/")] = h.hexdigest()
    return kq


def khac(cu, moi):
    return sorted(k for k in set(cu) | set(moi) if cu.get(k) != moi.get(k))


def doc(goc):
    p = os.path.join(goc, THU_MUC, "so.json")
    if not os.path.exists(p):
        return {"loi": [], "soat": {}}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


@contextlib.contextmanager
def ghi(goc, cho=30):
    """Khóa sổ khi ghi, vì ba agent soát chạy song song."""
    d = os.path.join(goc, THU_MUC)
    os.makedirs(d, exist_ok=True)
    khoa, het = os.path.join(d, "so.lock"), time.time() + cho
    while True:
        try:
            os.close(os.open(khoa, os.O_CREAT | os.O_EXCL))
            break
        except (FileExistsError, PermissionError):
            if time.time() > het:
                sys.exit(f"Sổ đang bị khóa. Nếu không còn agent nào chạy thì xóa {khoa}")
            time.sleep(0.05)
    try:
        so = doc(goc)
        yield so
        tam = os.path.join(d, "so.json.tmp")
        with open(tam, "w", encoding="utf-8") as f:
            json.dump(so, f, ensure_ascii=False, indent=1)
        os.replace(tam, os.path.join(d, "so.json"))
    finally:
        os.remove(khoa)


def tim(so, ma):
    for x in so["loi"]:
        if x["ma"] == ma:
            return x
    sys.exit(f"Không có mã {ma}")


def them(so, ai, muc, vi_tri, noi_dung, can_cu=""):
    if muc not in MUC or not str(vi_tri).strip() or not str(noi_dung).strip():
        sys.exit(f"Mục không hợp lệ (mức {muc}, vị trí {vi_tri!r}): chưa ghi gì")
    ma = f"L{len(so['loi']) + 1:03d}"
    so["loi"].append({"ma": ma, "muc": muc, "vi_tri": vi_tri, "noi_dung": noi_dung, "can_cu": can_cu,
                      "trang_thai": "mở", "lich_su": [{"luc": gio(), "ai": ai, "viec": "mở", "cach": ""}]})
    return ma


def phai_la_soat(ai):
    if ai not in SOAT + CHUYEN_NGANH:
        sys.exit(f"{ai} không phải agent soát ({', '.join(SOAT + CHUYEN_NGANH)})")


def buoc(x, tt, ai, cach):
    x["trang_thai"] = tt
    x["lich_su"].append({"luc": gio(), "ai": ai, "viec": tt, "cach": cach})


def ly_do_chan(so, vt):
    r = [f"{x['ma']} [{x['muc']}] {x['trang_thai']}: {x['vi_tri']} - {x['noi_dung']}"
         for x in so["loi"] if x["muc"] != "GOIY" and x["trang_thai"] in CHUA_XONG]
    if not vt:
        r.append("Hồ sơ không có file nào")
    for a in SOAT + tuple(x for x in CHUYEN_NGANH if x in so["soat"]):
        s = so["soat"].get(a, {}).get("xong")
        if not s:
            r.append(f"{a} chưa soát xong lượt nào")
            continue
        k = khac(s["van_tay"], vt)
        if k:
            r.append(f"{a} soát trước khi {len(k)} file thay đổi: {', '.join(k[:5])}{' ...' if len(k) > 5 else ''}")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="lenh", required=True)
    can = {"them": ("ai", "muc", "vi-tri", "noi-dung"), "sua": ("ai", "ma", "cach"), "dong": ("ai", "ma", "cach"),
           "mo-lai": ("ai", "ma", "cach"), "them-nhieu": ("ai", "tep"),
           "rut": ("ai", "ma", "cach"), "trung": ("ai", "ma", "voi"), "chap-nhan": ("ma", "cach"), "bat-dau": ("ai",),
           "xong": ("ai", "pham-vi"), "xem": (), "cong": ()}
    for ten, ds in can.items():
        q = s.add_parser(ten)
        q.add_argument("--goc", required=True)
        for c in ds:
            q.add_argument("--" + c, required=True, **({"choices": MUC} if c == "muc" else {}))
        if ten == "them":
            q.add_argument("--can-cu", default="")
        if ten == "xong":
            q.add_argument("--chua-kiem", default="")
        if ten == "xem":
            q.add_argument("--mo", action="store_true")
    a = p.parse_args(argv)
    if not os.path.isdir(a.goc):
        sys.exit(f"Không thấy thư mục hồ sơ: {a.goc}")

    if a.lenh == "them":
        with ghi(a.goc) as so:
            ma = them(so, a.ai, a.muc, a.vi_tri, a.noi_dung, a.can_cu)
        print(ma)
    elif a.lenh == "them-nhieu":
        with open(a.tep, encoding="utf-8-sig") as f:
            ds = json.load(f)
        with ghi(a.goc) as so:
            ma = [them(so, a.ai, x.get("muc"), x.get("vi_tri", ""), x.get("noi_dung", ""), x.get("can_cu", "")) for x in ds]
        print(*ma)
    elif a.lenh == "sua":
        with ghi(a.goc) as so:
            x = tim(so, a.ma)
            if x["trang_thai"] != "mở":
                sys.exit(f"{a.ma} đang ở trạng thái '{x['trang_thai']}', chỉ sửa được mục đang mở")
            buoc(x, "đã sửa", a.ai, a.cach)
    elif a.lenh == "dong":
        phai_la_soat(a.ai)
        with ghi(a.goc) as so:
            x = tim(so, a.ma)
            if x["trang_thai"] != "đã sửa":
                sys.exit(f"{a.ma} đang ở trạng thái '{x['trang_thai']}', phải 'đã sửa' mới đóng được")
            if [h["ai"] for h in x["lich_su"] if h["viec"] == "đã sửa"][-1] == a.ai:
                sys.exit("Người sửa không được tự đóng lỗi")
            buoc(x, "đóng", a.ai, a.cach)
    elif a.lenh == "mo-lai":
        phai_la_soat(a.ai)
        with ghi(a.goc) as so:
            buoc(tim(so, a.ma), "mở", a.ai, a.cach)
    elif a.lenh == "rut":
        phai_la_soat(a.ai)
        with ghi(a.goc) as so:
            x = tim(so, a.ma)
            if x["lich_su"][0]["ai"] != a.ai:
                sys.exit(f"{a.ma} do {x['lich_su'][0]['ai']} ghi, chỉ họ rút được")
            if x["trang_thai"] not in CHUA_XONG:
                sys.exit(f"{a.ma} đang ở trạng thái '{x['trang_thai']}', không cần rút")
            if any(y.get("trung") == a.ma and y["trang_thai"] == "trùng" for y in so["loi"]):
                sys.exit(f"Có mục khác đã gộp vào {a.ma}, không rút được")
            buoc(x, "rút", a.ai, a.cach)
    elif a.lenh == "trung":
        phai_la_soat(a.ai)
        with ghi(a.goc) as so:
            x, y = tim(so, a.ma), tim(so, a.voi)
            if x is y or x["trang_thai"] not in CHUA_XONG or y["trang_thai"] not in CHUA_XONG:
                sys.exit("Chỉ gộp được hai mục khác nhau, cả hai chưa đóng")
            if x["trang_thai"] == "mở" and y["trang_thai"] == "đã sửa":
                sys.exit(f"{a.voi} đã báo sửa còn {a.ma} thì chưa: kiểm rồi đóng hoặc mở lại {a.voi} trước")
            x["trung"] = a.voi
            y["muc"] = min(x["muc"], y["muc"], key=MUC.index)
            buoc(x, "trùng", a.ai, f"gộp vào {a.voi}")
            y["lich_su"].append({"luc": gio(), "ai": a.ai, "viec": f"nhận {a.ma}", "cach": f"{x['vi_tri']} - {x['noi_dung']}"})
    elif a.lenh == "chap-nhan":
        with ghi(a.goc) as so:
            buoc(tim(so, a.ma), "người dùng chấp nhận", "nguoi-dung", a.cach)
    elif a.lenh == "bat-dau":
        phai_la_soat(a.ai)
        vt = van_tay(a.goc)
        with ghi(a.goc) as so:
            t = so["soat"].setdefault(a.ai, {})
            t["bat_dau"] = {"luc": gio(), "van_tay": vt}
            cu = t.get("xong")
        if cu:
            k = khac(cu["van_tay"], vt)
            print(f"{len(k)} file đổi từ lượt {cu['luc']}:", *k, sep="\n  ")
        else:
            print(f"Lượt đầu: soát toàn bộ {len(vt)} file")
    elif a.lenh == "xong":
        phai_la_soat(a.ai)
        vt = van_tay(a.goc)
        with ghi(a.goc) as so:
            b = so["soat"].get(a.ai, {}).get("bat_dau")
            if not b:
                sys.exit("Chưa chạy bat-dau cho lượt này")
            k = khac(b["van_tay"], vt)
            if k:
                sys.exit("Hồ sơ đổi trong lúc soát, phải soát lại: " + ", ".join(k[:10]))
            so["soat"][a.ai] = {"xong": {"luc": gio(), "van_tay": vt, "pham_vi": a.pham_vi}}
            if a.chua_kiem.strip():
                cu = [x for x in so["loi"] if x["vi_tri"] == "Phần chưa kiểm" and x["trang_thai"] in CHUA_XONG
                      and x["lich_su"][0]["ai"] == a.ai]
                if cu:  # lượt trước đã hỏi mà chưa có trả lời: cập nhật, không mở mục mới
                    ma, cu[0]["noi_dung"] = cu[0]["ma"], a.chua_kiem
                    buoc(cu[0], "mở", a.ai, "cập nhật phần chưa kiểm")
                else:
                    ma = them(so, a.ai, "HOI", "Phần chưa kiểm", a.chua_kiem)
                print("Phần chưa kiểm chờ người dùng quyết:", ma)
        print(f"Đã ghi lượt soát của {a.ai} trên {len(vt)} file")
    elif a.lenh == "xem":
        ds = doc(a.goc)["loi"]
        if not any(x["trang_thai"] in CHUA_XONG for x in ds):
            print("Sổ không có mục nào chưa xong")
        for x in ds:
            if a.mo and x["trang_thai"] not in CHUA_XONG:
                continue
            c = f" | căn cứ: {x['can_cu']}" if x["can_cu"] else ""
            print(f"{x['ma']} [{x['muc']}] {x['trang_thai']} | {x['vi_tri']} | {x['noi_dung']}{c}")
            print(*(f"    {h['luc']} {h['ai']}: {h['viec']} {h['cach']}" for h in x["lich_su"]), sep="\n")
    elif a.lenh == "cong":
        so = doc(a.goc)
        r = ly_do_chan(so, van_tay(a.goc))
        for x in so["loi"]:
            if x["trang_thai"] == "người dùng chấp nhận":
                print(f"Lưu ý, người dùng đã chấp nhận {x['ma']} [{x['muc']}] {x['noi_dung']}: {x['lich_su'][-1]['cach']}")
            elif x["muc"] == "GOIY" and x["trang_thai"] == "mở":
                print(f"Góp ý chưa làm {x['ma']}: {x['vi_tri']} - {x['noi_dung']}")
        if r:
            print("CỔNG ĐÓNG", *r, sep="\n  - ")
            return 1
        print("CỔNG MỞ: không còn lỗi mở, ba agent đã soát đúng phiên bản file hiện tại")
    return 0


if __name__ == "__main__":
    for f in (sys.stdout, sys.stderr):
        f.reconfigure(encoding="utf-8")
    sys.exit(main())
