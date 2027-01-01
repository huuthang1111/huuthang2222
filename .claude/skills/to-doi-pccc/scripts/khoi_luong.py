"""Bảng khối lượng từ chính nét đã vẽ: đếm khối, cộng chiều dài tuyến. Không nhập số tay."""
import math, os

TEN = {
    "bc-khoi": "Đầu báo cháy khói", "bc-nhiet": "Đầu báo cháy nhiệt", "bc-tia": "Đầu báo cháy khói tia chiếu", "bc-nut": "Nút ấn báo cháy",
    "bc-chuong": "Chuông báo cháy", "bc-den": "Đèn báo cháy", "bc-modun": "Mô đun giám sát, điều khiển", "bc-tu": "Trung tâm báo cháy",
    "loa": "Loa gắn tường", "loa-tran": "Loa âm trần", "loa-coi": "Loa còi", "dau-phun": "Đầu phun sprinkler", "dau-phun-tuong": "Đầu phun sprinkler gắn tường",
    "hong-nuoc": "Họng nước chữa cháy trong nhà", "tru-nuoc": "Trụ nước chữa cháy ngoài nhà", "hong-tiep": "Họng tiếp nước cho xe chữa cháy",
    "bom": "Máy bơm chữa cháy", "van-chan": "Van chặn", "van-1-chieu": "Van một chiều", "van-dien": "Van điện", "cong-tac-dong": "Công tắc dòng chảy",
    "ap-ke": "Áp kế", "binh-bot": "Bình chữa cháy bột", "binh-khi": "Bình chữa cháy khí CO2", "binh-xe": "Bình chữa cháy có bánh xe",
    "dung-cu": "Bộ dụng cụ phá dỡ", "mat-na": "Mặt nạ lọc độc", "den-exit": "Đèn chỉ dẫn thoát nạn", "den-su-co": "Đèn chiếu sáng sự cố",
    "mieng-hut": "Miệng hút khói", "mieng-cap": "Miệng cấp không khí", "quat": "Quạt", "van-ngan-chay": "Van ngăn cháy", "cum-binh-khi": "Cụm bình khí chữa cháy",
    "dau-phun-khi": "Đầu phun khí", "van-tran": "Van tràn", "dau-ho": "Đầu phun hở", "dau-phun-suong": "Đầu phun sương", "lang-gia": "Lăng giá",
    "lang-bot": "Lăng bọt", "buong-bot": "Buồng bọt", "bon-bot": "Bồn chất tạo bọt", "tron-bot": "Bộ trộn bọt", "tru-noi": "Trụ nước nổi",
    "bc-khi": "Đầu báo nồng độ khí", "bc-lua": "Đầu báo lửa", "bc-day": "Cáp báo nhiệt", "van-esd": "Van ngắt khẩn cấp", "van-xa-ap": "Van xả áp",
    "tu-dien": "Tủ điện", "may-phat": "Máy phát điện", "coi-gio": "Cờ gió"}
TUYEN = {"F-PIPE": "Ống nước chữa cháy", "F-WIRE": "Dây, cáp báo cháy", "F-SMOK": "Ống gió", "F-ELEC": "Cáp điện cho PCCC", "F-GASS": "Ống khí chữa cháy",
         "F-FOAM": "Ống dung dịch bọt", "F-COOL": "Ống phun sương, drencher"}


def tinh(k, phan):
    """(thiết bị, tuyến, lưu ý). thiết bị: {(hệ, tên khối): {hình: số}}; tuyến: {(lớp, cỡ): mét}."""
    tb, tuyen, khong_co = {}, {}, {}
    for ai, d in phan.items():
        he = ", ".join(x["he"] for x in d.get("khai", [])) or ", ".join(k.doi[ai].get("he", [])) or ai
        for o in d["net"]:
            v = k.hinh[o["h"]]
            if v["loai"] != "pccc":
                continue
            if o["k"] == "khoi" and not o.get("ct"):
                t = o["ten"].split(ai + "-", 1)[-1]
                r = tb.setdefault((he, t), {})
                r[o["h"]] = r.get(o["h"], 0) + 1
            elif o["k"] == "net" and "dn" in o:
                p = o["p"] + (o["p"][:1] if o["kin"] else [])
                L = sum(math.dist(a, b) for a, b in zip(p, p[1:])) / v.get("phong_to", 1) / 1000
                tuyen[o["l"], o["dn"]] = tuyen.get((o["l"], o["dn"]), 0) + L
            elif o["k"] == "net" and o["l"] in ("F-PIPE", "F-FOAM", "F-GASS", "F-COOL"):
                khong_co[ai, o["l"]] = khong_co.get((ai, o["l"]), 0) + 1
    chu_y = [f"{ai}: {n} nét lớp {l} vẽ bằng h.net nên không tính chiều dài; tuyến ống phải vẽ bằng h.ong(..., dn)" for (ai, l), n in khong_co.items()]
    return tb, tuyen, chu_y


def chay(k, phan):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, Side
    tb, tuyen, chu_y = tinh(k, phan)
    if not tb and not tuyen:
        print("LOI | không có thiết bị hay tuyến nào trên hình loại pccc")
        return 1
    w, vien = Workbook(), Border(*[Side(style="thin")] * 4)

    def trang(s, tua, cot, hang, rong):
        s["A1"] = f"{tua}: {k.d['du_an']}"
        s["A1"].font = Font(bold=True, size=13)
        for i, r in enumerate([cot, *hang]):
            for j, x in enumerate(r):
                c = s.cell(3 + i, 1 + j, x)
                c.border, c.font = vien, Font(bold=i == 0)
                c.alignment = Alignment(horizontal="left" if j in (1, 2) and i else "center", vertical="center", wrap_text=True)
        for j, r in enumerate(rong):
            s.column_dimensions["ABCDEFGHIJKLMNOPQRSTUVWXYZ"[j]].width = r
        s.freeze_panes = "A4"
    hs = sorted({h for r in tb.values() for h in r}, key=list(k.hinh).index)
    s = w.active
    s.title = "Thiet bi"
    cuoi = lambda i: f"=SUM(E{i}:{chr(68 + len(hs))}{i})"
    hang = [[i + 1, he, TEN.get(t, t), cuoi(4 + i)] + [r.get(h, 0) for h in hs] for i, ((he, t), r) in enumerate(sorted(tb.items()))]
    if len(hs) > 22:  # quá nhiều hình cho một trang ngang: chỉ ghi tổng
        hang = [[i + 1, he, TEN.get(t, t), sum(r.values())] for i, ((he, t), r) in enumerate(sorted(tb.items()))]
        hs = []
    trang(s, "BẢNG THIẾT BỊ PCCC", ["TT", "Hệ", "Thiết bị", "Tổng (cái)", *hs], hang, [6, 20, 38, 12] + [12] * len(hs))
    s = w.create_sheet("Tuyen ong, cap")
    hang = [[i + 1, TUYEN.get(l, l), dn, round(L, 1)] for i, ((l, dn), L) in enumerate(sorted(tuyen.items()))]
    trang(s, "TUYẾN ỐNG, CÁP TRÊN MẶT BẰNG", ["TT", "Loại", "Cỡ", "Chiều dài (m)"], hang, [6, 34, 16, 16])
    s.cell(5 + len(hang), 2, "Chiều dài đo trên mặt bằng, chưa gồm ống đứng, đoạn xuống thiết bị, phụ kiện và hao hụt.")
    for i, x in enumerate(chu_y):
        s.cell(6 + len(hang) + i, 2, "Chưa tính: " + x)
    ra = os.path.join(k.goc, "ra")
    os.makedirs(ra, exist_ok=True)
    w.save(os.path.join(ra, "khoi-luong.xlsx"))
    for x in chu_y:
        print("XEM | " + x)
    print(f"khoi-luong.xlsx: {len(tb)} loại thiết bị, {sum(sum(r.values()) for r in tb.values())} cái; {len(tuyen)} loại tuyến, {sum(tuyen.values()):.0f} m")
    return 0
