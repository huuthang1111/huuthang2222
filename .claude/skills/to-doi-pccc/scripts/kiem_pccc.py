"""Kiểm chéo bản khai của các hệ thống PCCC: thiếu hệ, trích dẫn sai, số đếm lệch bản vẽ, bơm/bể/điện/liên động không khớp.
Máy chỉ bắt được mâu thuẫn; giải pháp có hợp quy chuẩn không do các agent thẩm định xét."""
import tra

HE = {"bao-chay": "báo cháy", "sprinkler": "sprinkler", "drencher": "drencher, màn nước ngăn cháy", "phun-suong": "phun sương, phun nước làm mát (water spray)",
      "bot": "chữa cháy bằng bọt", "khi": "chữa cháy bằng khí, sol-khí, bột", "hong-nuoc": "họng nước trong nhà",
      "nuoc-ngoai": "cấp nước ngoài nhà", "bom-be": "trạm bơm, bể", "khoi": "hút, thoát khói", "tang-ap": "tăng áp buồng thang, giếng thang, khoang đệm",
      "cap-bu": "cấp không khí bù", "thoat-nan": "thoát nạn, chỉ dẫn, sự cố", "loa": "loa thông báo và hướng dẫn thoát nạn",
      "ngan-chay": "khoảng cách, ngăn cháy, bậc chịu lửa", "dien": "điện và liên động", "binh": "bình và phương tiện ban đầu"}
# chỉ xét khi pccc.cong_nghiep = true
HE_CN = {"kich-ban": "kịch bản cháy, nhu cầu nước, bức xạ nhiệt", "mang-nuoc": "mạng vòng, trụ, lăng giá ngoài trời",
         "do-khi-lua": "phát hiện khí, lửa và dừng khẩn cấp", "bon-be": "khu bồn bể: khoảng cách, đê, thoát chất lỏng",
         "boc-chiu-lua": "bọc chịu lửa kết cấu thép, thiết bị", "phong-no": "vùng nguy hiểm nổ, thoát nổ"}
VAO = ("báo cháy", "công tắc dòng chảy", "nút ấn", "tụt áp đường ống", "mất điện lưới", "báo nồng độ khí", "báo lửa", "nhiệt độ, áp suất cao")
RA = ("bơm chữa cháy", "quạt hút khói", "quạt tăng áp", "quạt cấp bù", "van ngăn cháy", "thông gió, điều hòa", "thang máy",
      "cửa từ, khóa điện", "cửa cuốn ngăn cháy", "màn ngăn khói", "cửa cấp bù tự nhiên", "loa, chuông, đèn", "xả khí", "máy phát", "truyền tin báo cháy",
      "van tràn", "hệ thống bọt", "van khẩn cấp ESD", "dừng bơm, máy nén công nghệ", "xả áp ra đuốc")


def danh_muc(k):
    return {**HE, **(HE_CN if k.d["pccc"].get("cong_nghiep") else {})}


def kich_ban_nuoc(nuoc):
    """{tên kịch bản: {hệ: nhu cầu}}. Hệ không ghi kich_ban thì tính vào mọi kịch bản; dong_thoi=False thì đứng riêng."""
    ten = sorted({s for g in nuoc.values() for s in g.get("kich_ban", [])}) or ["chung"]
    kq = {s: {h: g for h, g in nuoc.items() if g.get("dong_thoi", True) and (s in g["kich_ban"] if g.get("kich_ban") else True)} for s in ten}
    kq.update({f"riêng {h}": {h: g} for h, g in nuoc.items() if not g.get("dong_thoi", True)})
    return {s: g for s, g in kq.items() if g}


def _so(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def khai(phan):
    """{hệ: (ai, bản khai)}; khai trùng thì giữ bản đầu và báo ở kiem()."""
    kq = {}
    for ai, d in phan.items():
        for x in d.get("khai", []):
            kq.setdefault(x["he"], (ai, x))
    return kq


def _can_cu(kq, ai, noi, r):
    if not r.get("can_cu"):
        kq.append(("LOI", ai, noi, "thiếu căn cứ"))
        return
    if not r.get("trich"):
        kq.append(("LOI", ai, noi, f"{r['can_cu']}: thiếu câu trích nguyên văn"))
        return
    d = tra.kiem_trich(r["can_cu"], r["trich"])
    if d is False:
        kq.append(("LOI", ai, noi, f"câu trích không có trong {r['can_cu']}: “{r['trich'][:80]}”"))
    elif d is None:
        kq.append(("XEM", ai, noi, f"{r['can_cu']}: kho chưa có văn bản này, chưa đối chiếu bản gốc"))


def kiem(k, phan):
    kq, ds = [], khai(phan)
    he = k.d["pccc"].get("he", {})
    dem_khai = {}
    for ai, d in phan.items():
        for x in d.get("khai", []):
            dem_khai.setdefault(x["he"], []).append(ai)
            if x["he"] not in HE and x["he"] not in HE_CN:
                kq.append(("LOI", ai, x["he"], f"hệ lạ; tên hợp lệ: {', '.join((*HE, *HE_CN))}"))
    kq += [("LOI", a[-1], h, f"hệ bị khai hai lần bởi {', '.join(a)}") for h, a in dem_khai.items() if len(a) > 1]
    giao_cho = {h: ma for ma, a in k.doi.items() for h in a.get("he", [])}
    # 1. có phải trang bị không: quyết định ở khung, phải có căn cứ
    for h, ten in danh_muc(k).items():
        r = he.get(h)
        if r is None or "phai_co" not in r:
            kq.append(("LOI", "", h, f"khung chưa xác định có phải trang bị {ten} không"))
            continue
        _can_cu(kq, "", f"khung/{h}", r)
        if (r["phai_co"] or r.get("van_lam")) and h not in ds:
            ai = giao_cho.get(h, "")
            kq.append(("LOI", ai, h, f"phải có {ten} nhưng chưa AI nào khai"))
        if h in ds and not r["phai_co"] and not r.get("van_lam"):
            kq.append(("XEM", ds[h][0], h, f"{ten} không bắt buộc mà vẫn thiết kế; nếu chủ đầu tư muốn thì ghi van_lam"))
    # 2. từng bản khai
    for h, (ai, x) in ds.items():
        if not x["yeu_cau"]:
            kq.append(("LOI", ai, h, "không khai yêu cầu nào"))
        for r in x["yeu_cau"]:
            noi = f"{h}/{r.get('muc', '?')}"
            _can_cu(kq, ai, noi, r)
            for c in ("yeu_cau", "thiet_ke"):
                if r.get(c) in (None, ""):
                    kq.append(("LOI", ai, noi, f"thiếu '{c}'"))
            if r.get("dat") is False:
                kq.append(("KT" if r.get("sua_kt") else "LOI", ai, noi, f"không đạt: cần {r.get('yeu_cau')}, thiết kế {r.get('thiet_ke')}"))
            elif r.get("dat") is None:
                kq.append(("XEM", ai, noi, "chưa kết luận đạt hay không"))
        ve = {}
        for o in phan[ai]["net"]:
            if o["k"] == "khoi" and not o.get("ct") and k.hinh[o["h"]]["loai"] == "pccc":
                t = o["ten"].split(ai + "-", 1)[-1]
                ve[t] = ve.get(t, 0) + 1
        for t, n in x["thong_so"].get("dem", {}).items():
            if ve.get(t, 0) != n:
                kq.append(("LOI", ai, h, f"khai {n} '{t}', trên bản vẽ có {ve.get(t, 0)}"))
        kq += [("XEM", ai, h, f"cần quyết: {q}") for q in x["can_quyet"]]
    # 3. nhu cầu hệ này giao cho hệ kia
    nuoc = {h: x["giao"]["bom-be"] for h, (_, x) in ds.items() if "bom-be" in x["giao"]}
    for h, g in nuoc.items():
        thieu = [c for c in ("Q_Ls", "H_m", "t_ph") if not _so(g.get(c))]
        if thieu:
            kq.append(("LOI", ds[h][0], h, f"giao cho bom-be thiếu số {', '.join(thieu)}"))
    nuoc = {h: g for h, g in nuoc.items() if all(_so(g.get(c)) for c in ("Q_Ls", "H_m", "t_ph"))}
    if nuoc and "bom-be" not in ds:
        kq.append(("LOI", giao_cho.get("bom-be", ""), "bom-be", f"{', '.join(nuoc)} cần nước nhưng chưa có trạm bơm, bể"))
    if nuoc and "bom-be" in ds:
        ai, x = ds["bom-be"]
        ts = x["thong_so"]
        kb = kich_ban_nuoc(nuoc)
        Q, sQ = max((sum(g["Q_Ls"] for g in ds_.values()), s) for s, ds_ in kb.items())
        V, sV = max((sum(g["Q_Ls"] * g["t_ph"] * .06 for g in ds_.values()), s) for s, ds_ in kb.items())
        for c, can, dv in (("Q_Ls", Q, "L/s"), ("H_m", max(g["H_m"] for g in nuoc.values()), "m")):
            if not _so(ts.get(c)):
                kq.append(("LOI", ai, "bom-be", f"chưa khai {c} của bơm"))
            elif ts[c] < can - .05:
                kq.append(("LOI", ai, "bom-be", f"bơm {c} = {ts[c]} {dv}, các hệ cần {can:.2f} ({', '.join(nuoc)}; kịch bản {sQ})"))
        if not _so(ts.get("V_m3")):
            kq.append(("LOI", ai, "bom-be", "chưa khai V_m3 của bể"))
        elif ts["V_m3"] + ts.get("bu_m3", 0) < V - .05:
            kq.append(("LOI", ai, "bom-be", f"bể {ts['V_m3']} m³ + bù {ts.get('bu_m3', 0)} m³, các hệ cần {V:.1f} m³ (kịch bản {sV})"))
    tai = {h: x["giao"]["dien"]["P_kW"] for h, (_, x) in ds.items() if "dien" in x["giao"]}
    lien = [(h, tuple(c)) for h, (_, x) in ds.items() for c in x["giao"].get("lien_dong", [])]
    for h, c in lien:
        if len(c) != 2 or c[0] not in VAO or c[1] not in RA:
            kq.append(("LOI", ds[h][0], h, f"liên động {c} không đúng từ vựng; vào: {', '.join(VAO)}; ra: {', '.join(RA)}"))
    if (tai or lien) and "dien" not in ds:
        kq.append(("LOI", giao_cho.get("dien", ""), "dien", f"{', '.join(dict.fromkeys([*tai, *(h for h, _ in lien)]))} cần điện hoặc liên động nhưng chưa ai khai hệ 'dien'"))
    if "dien" in ds:
        ai, x = ds["dien"]
        P = sum(v for v in tai.values() if _so(v))
        if tai and (not _so(x["thong_so"].get("P_kW")) or x["thong_so"]["P_kW"] < P - .05):
            kq.append(("LOI", ai, "dien", f"tải PCCC khai {x['thong_so'].get('P_kW')} kW, các hệ cần {P:.1f} kW ({', '.join(tai)})"))
        co = {tuple(c) for c in x["thong_so"].get("lien_dong", [])}
        for h, c in lien:
            if c not in co:
                kq.append(("LOI", ai, "dien", f"ma trận liên động thiếu {c[0]} → {c[1]} mà {h} cần"))
    return kq


def bang(k, phan):
    """Bảng yêu cầu - giải pháp - căn cứ của mọi hệ, dạng Markdown."""
    o = lambda x: str(x if x not in (None, "") else "-").replace("|", "/").replace("\n", " ")
    ds, he = khai(phan), k.d["pccc"].get("he", {})
    r = [f"# Bảng giải pháp PCCC: {k.d['du_an']}", "", "Máy lập từ bản khai của từng AI. Chưa thay cho kiểm tra của người có chứng chỉ hành nghề.", "",
         "## Hệ thống phải trang bị", "", "| Hệ | Phải có | Căn cứ | Trích | AI |", "|---|---|---|---|---|"]
    for h, ten in danh_muc(k).items():
        v = he.get(h, {})
        c = "chưa xác định" if "phai_co" not in v else "có" if v["phai_co"] else "không" + (", vẫn làm" if v.get("van_lam") else "")
        r.append(f"| {ten} | {c} | {o(v.get('can_cu'))} | {o(v.get('trich'))} | {ds[h][0] if h in ds else '-'} |")
    for h, (ai, x) in ds.items():
        r += ["", f"## {danh_muc(k).get(h, h)} ({ai})", "", "| Mục | Yêu cầu | Thiết kế | Đạt | Căn cứ | Đối chiếu |", "|---|---|---|---|---|---|"]
        for y in x["yeu_cau"]:
            d = tra.kiem_trich(y.get("can_cu", ""), y.get("trich", "") or "\0")
            r.append(f"| {o(y.get('muc'))} | {o(y.get('yeu_cau'))} | {o(y.get('thiet_ke'))} | "
                     f"{ {True: 'đạt', False: 'KHÔNG'}.get(y.get('dat'), 'chưa rõ')} | {o(y.get('can_cu'))} | "
                     f"{ {True: 'khớp bản gốc', False: 'TRÍCH SAI'}.get(d, 'chưa có bản gốc')} |")
        ts = {a: b for a, b in x["thong_so"].items() if a not in ("dem", "lien_dong")}
        if ts:
            r += ["", "Thông số: " + "; ".join(f"{a} = {o(b)}" for a, b in ts.items())]
        if x["thong_so"].get("dem"):
            r += ["", "Số lượng trên bản vẽ: " + "; ".join(f"{a} {b}" for a, b in x["thong_so"]["dem"].items())]
        if x["thong_so"].get("lien_dong"):
            r += ["", "Liên động: " + "; ".join(f"{a} → {b}" for a, b in x["thong_so"]["lien_dong"])]
        if x["can_quyet"]:
            r += ["", "Cần quyết:", *[f"- {o(q)}" for q in x["can_quyet"]]]
    return "\n".join(r) + "\n"
