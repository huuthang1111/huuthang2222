"""Nhóm A bộ PC: PC-02 giao thông chữa cháy; PC-05, PC-06 nhà xưởng; PC-07, PC-08 nhà kho.
Số lấy từ du-an.json, ket_cau.py, bo_tri_khac.py, kq-khac.json; số tra bảng QCVN ghi kèm điều khoản."""
import sys, os, math, json
import ve
from ve import *
# lớp riêng của nhóm (phải khai trước khi tạo tờ)
ve.LOP.update({
    "GT-BAI": (1, (.85, 0, 0), .5, ""), "GT-HUONG": (5, (0, .25, .85), .5, ""), "GT-TIEP": (30, (.9, .4, 0), .5, ""),
    "NC-KHOANG": (6, (.75, 0, .75), .9, "TRUC"), "NC-30": (40, (.75, .45, 0), .8, ""), "TN-CUA": (3, (0, .45, 0), 1.0, ""), "HK-LOP": (8, (.55, .55, .55), .18, "KHUAT")})
import nen, ket_cau
from kt import f0, f1, cd, _cat_ngang, _ke_cat
dn_kh("BIEN-CC", "GT-BAI", "Biển báo bãi đỗ xe chữa cháy: nền trắng, chữ đỏ cao 50 mm trở lên, mép dưới biển cách mặt đất 1,0 đến 1,5 m", ("k", [(-2, 0), (2, 0), (2, 2.4), (-2, 2.4)]), ("d", [(0, 0), (0, -1.4)]), ("t", 0, .6, "CC", 1.3))
dn_kh("THANG-P1", "KC-THEP", "Thang chữa cháy loại P1 hở ngoài nhà, lên mái", ("k", [(-1.2, -1.4), (1.2, -1.4), (1.2, 1.4), (-1.2, 1.4)]), ("d", [(-1.2, -.7), (1.2, -.7)]), ("d", [(-1.2, 0), (1.2, 0)]), ("d", [(-1.2, .7), (1.2, .7)]))
HM = DA["hang_muc"]; NX, NK, C = HM["NX"], HM["NK"], DA["cua"]; KE = NK["ke"]; B = "PCCC"; CD_DUONG = DA["cot"]["san_duong"]

# bãi đỗ xe chữa cháy, toạ độ tổng mặt bằng: (tên, x1, y1, x2, y2, nhà, mặt, khoảng biển)
BAI = [("BÃI ĐỖ SỐ 1", 20, 26, 66, 32, "NX", "S", 4), ("BÃI ĐỖ SỐ 2", 122, 36, 128, 56, "NK", "W", 2), ("BÃI ĐỖ SỐ 3", 122, 88, 128, 108, "NK", "W", 2)]


def KQK():
    """Kết quả tính báo cháy, khói, thoát nạn, kết cấu (BT-02)."""
    return json.load(open(os.path.join(GOC, "00_QUY_TRINH", "kq-khac.json"), encoding="utf-8"))


def hcn(k): h = HM[k]; return h["x"], h["y"], h["x"] + h["dai_x"], h["y"] + h["dai_y"]


def kc(a, b):
    """Khoảng cách thông thuỷ giữa hai nhà."""
    p, q = hcn(a), hcn(b); return math.hypot(max(0, q[0] - p[2], p[0] - q[2]), max(0, q[1] - p[3], p[1] - q[3]))


def xa_duong(k):
    """Điểm xa nhất trên hình chiếu bằng của nhà tới mép đường gần nhất (lưới 0,25 m)."""
    x1, y1, x2, y2 = hcn(k); m = 0
    for i in range(int((x2 - x1) * 4) + 1):
        for j in range(int((y2 - y1) * 4) + 1):
            x, y = x1 + i / 4, y1 + j / 4; m = max(m, min(math.hypot(max(0, a - x, x - c), max(0, b - y, y - d)) for a, b, c, d, _ in DA["duong"]))
    return m


def cao_pccc(k):
    """1.4.9 QCVN 06: nửa tổng khoảng cách từ mặt đường đến sàn và đến trần (lấy đỉnh mái)."""
    return ((0 - CD_DUONG) + (HM[k]["H_dinh"] - CD_DUONG)) / 2


def cua_trong_bai(b):
    """Cửa trên mặt tường đối diện bãi: (toạ độ nội bộ, loại)."""
    _, x1, y1, x2, y2, k, m, _ = b; a, c = (x1 - HM[k]["x"], x2 - HM[k]["x"]) if m == "S" else (y1 - HM[k]["y"], y2 - HM[k]["y"])
    return sorted((w[1], l) for l in ("TN", "CC") for w in C[k][l] if w[0] == m and a <= w[1] <= c)


def xe(v, x, y, doc=False):
    """Xe chữa cháy 8,0 x 2,5 m đúng tỷ lệ."""
    f = (lambda a, b: (x + b, y + a)) if doc else (lambda a, b: (x + a, y + b))
    def r(a1, b1, a2, b2, **k): v.duong([f(a1, b1), f(a2, b1), f(a2, b2), f(a1, b2)], "GT-BAI", True, **k)
    v.to_mau([f(-4, -1.25), f(4, -1.25), f(4, 1.25), f(-4, 1.25)], "GT-BAI", (1, 1, 1)); r(-4, -1.25, 4, 1.25, net=.35); r(2.2, -1.25, 3.4, 1.25, net=.18); r(-3.6, -.35, 2, .35, net=.18)


def pc02():
    t = To(B, "PC-02", "TỔNG MẶT BẰNG GIAO THÔNG CHỮA CHÁY, KHOẢNG CÁCH PCCC", ty_le="1:300"); v = t.nhin(28, 124, 716, 452, 300, -12, -9)
    nen.tong_mat_bang(v, mo=True); P = lambda x, y: (28 + (x + 12) / .3, 124 + (y + 9) / .3)
    for x in list(range(20, 96, 8)) + list(range(132, 192, 8)): v.tron(x, 17.5, 1.2, "KT-CAY")
    for b in BAI:
        ten, x1, y1, x2, y2, k, m, n = b; Q = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        v.to_mau(Q, "GT-BAI", (1, .88, .88)); v.gach(Q, "GT-BAI", 5); v.duong(Q, "GT-BAI", True)
        ngang = m == "S"; L = x2 - x1 if ngang else y2 - y1; s = math.ceil(L / 5)
        for i in range(s + 1):   # dải sơn phản quang hai phía, bước không quá 5 m
            for e in ((y1, y2) if ngang else (x1, x2)):
                p = x1 + L * i / s if ngang else y1 + L * i / s
                v.duong([(p, e - .45), (p, e + .45)] if ngang else [(e - .45, p), (e + .45, p)], "GT-BAI", net=.7)
        for i in range(n + 1): p = L * i / n; v.kh("BIEN-CC", *((x1 + p, y2 + 1.3) if ngang else (x2 + 1.3, y1 + p)))
        for i in range(max(1, round(L / 20))):
            p = (L / max(1, round(L / 20))) * (i + .5); xe(v, *((x1 + p, 29) if ngang else ((x1 + x2) / 2, y1 + p)), doc=not ngang)
        for c, l in cua_trong_bai(b):
            h = HM[k]
            v.mui([(h["x"] + c, y2 + .1), (h["x"] + c, h["y"] + 2)] if ngang else [(x2 + .1, h["y"] + c), (h["x"] + 2, h["y"] + c)], "GT-TIEP")
            ma = ("Cửa cuốn " if l == "CC" else "Cửa đi ") + f1(c); v.chu(h["x"] + c, h["y"] + 2.6, ma, 1.8, "giua", "GT-TIEP") if ngang else v.chu(h["x"] + 2.4, h["y"] + c - .25, ma, 1.8, "trai", "GT-TIEP")
    v.chu(43, 23.6, f"BÃI ĐỖ SỐ 1: 46,0 x 6,0 m", 2.4, "giua", "GT-BAI", dam=True, nen=True)
    v.chu(120.8, 46, "BÃI ĐỖ SỐ 2: 20,0 x 6,0 m", 2.4, "giua", "GT-BAI", goc=90, dam=True, nen=True); v.chu(120.8, 98, "BÃI ĐỖ SỐ 3: 20,0 x 6,0 m", 2.4, "giua", "GT-BAI", goc=90, dam=True, nen=True)
    # hướng di chuyển xe chữa cháy
    for d in ([(119, 3.6), (119, 29), (69, 29)], [(119, 32), (119, 62)], [(119, 72), (119, 90.2), (64, 90.2)], [(60, 90.2), (13.4, 90.2), (13.4, 68)], [(13.4, 64), (13.4, 31.5)], [(13.4, 29), (19, 29)], [(119, 93), (119, 117.4), (150, 117.4)], [(154, 117.4), (185.8, 117.4), (185.8, 76)], [(185.8, 72), (185.8, 27), (158, 27)], [(154, 27), (130, 27)], [(13.4, 3.6), (13.4, 26)]): v.mui(d, "GT-HUONG", 4)
    v.chu_nhat(0, 0, 195, 124, "KT-RANH")
    for a, b_, _ in DA["cong"]: v.to_cn(a, -.6, b_, .6, "KT-MANH", (1, 1, 1)); [v.duong([(x, -.8), (x, .8)], "KT-TUONG") for x in (a, b_)]
    # cửa đi, cửa cuốn các mặt còn lại; thang lên mái
    for k in ("NX", "NK"):
        h = HM[k]
        for l in ("TN", "CC"):
            for m, c, r, _ in C[k][l]:
                a, b_ = {"S": ((c - r / 2, 0), (c + r / 2, 0)), "N": ((c - r / 2, h["dai_y"]), (c + r / 2, h["dai_y"])), "W": ((0, c - r / 2), (0, c + r / 2)), "E": ((h["dai_x"], c - r / 2), (h["dai_x"], c + r / 2))}[m]
                v.duong([(a[0] + h["x"], a[1] + h["y"]), (b_[0] + h["x"], b_[1] + h["y"])], "TN-MUI" if l == "TN" else "KT-CUA", net=1)
    tx, ty = NX["x"] + NX["thang_mai"]["vi_tri"], NX["y"] + 48 + .5; v.kh("THANG-P1", tx, ty); v.dan(tx, ty + .3, tx + 1.6, 86.4, "Thang P1 lên mái", 1.8)
    tx, ty = NK["x"] - .5, NK["y"] + NK["thang_mai"]["vi_tri"]; v.kh("THANG-P1", tx, ty, 90)
    v.dan(tx, ty, 134.5, ty + 2.2, "Thang P1 lên mái", 1.8)
    # tên nhà
    v.chu(65, 80.5, "NHÀ XƯỞNG LẮP RÁP (NX)", 3.2, "giua", dam=True); v.chu(65, 78.3, f"F5.1; hạng C; bậc IV; S0; S = {f0(NX['S'])} m²; V = {f0(NX['V'])} m³; cao {f1(NX['H_ranh_thu'])} / {f1(NX['H_dinh'])} m", 2, "giua")
    v.chu(156, 104, "NHÀ KHO KỆ CAO TẦNG (NK)", 3.2, "giua", dam=True); v.chu(156, 101.8, f"F5.2; hạng C; bậc IV; S0\nS = {f0(NK['S'])} m²; V = {f0(NK['V'])} m³\ncao {f1(NK['H_ranh_thu'])} / {f1(NK['H_dinh'])} m", 2, "giua")
    for k, n in (("TB", "TRẠM BƠM (TB)"), ("BN", "BỂ NƯỚC NGẦM (BN)\n2 ngăn"), ("ND", "TRẠM ĐIỆN (ND)"), ("NS", "NHÀ SẠC (NS)")):
        h = HM[k]; v.chu(h["x"] + h["dai_x"] / 2, h["y"] + 5, n + (f"\nF5.1; {h['hang']}; {h['bac']}; {h['cap']}" if "hang" in h else ""), 1.8, "giua", dam=False)
    v.chu(102, 10.8, "BẢO VỆ,\nTRỰC (BV)\nF4.3; II; S0", 1.8, "giua")
    # cổng, đường
    v.chu(121, 1.7, "CỔNG CHÍNH 12 m", 2.2, "giua", dam=True, nen=True); v.chu(12.5, 1.7, "CỔNG PHỤ 7 m", 1.9, "giua", dam=True, nen=True); v.chu(66, -8.2, "ĐƯỜNG GIAO THÔNG KHU CÔNG NGHIỆP", 2.5, "giua", dam=True)
    for x, y, g_, a in ((86, 24.6, 0, "ĐƯỜNG XE CHỮA CHÁY RỘNG 10 m"), (168, 29, 0, "ĐƯỜNG XE CHỮA CHÁY RỘNG 10 m"), (47, 92.4, 0, "ĐƯỜNG XE CHỮA CHÁY RỘNG 7 m"), (164, 113.6, 0, "ĐƯỜNG XE CHỮA CHÁY RỘNG 7 m"), (115.8, 80, 90, "ĐƯỜNG XE CHỮA CHÁY RỘNG 14 m"), (10.6, 44, 90, "ĐƯỜNG XE CHỮA CHÁY RỘNG 7 m"), (189.9, 50, 90, "ĐƯỜNG XE CHỮA CHÁY RỘNG 7 m")): v.chu(x, y, a, 2, "giua", goc=g_, mau=(.2, .2, .2), nen=True)
    v.ktd([95, 119], 14.6, 15.8); v.chu(12.2, 107, "Đoạn cụt 24 m", 1.8, "giua", goc=90, nen=True)
    # kích thước
    v.ktn([0, 9, 16, 20, 110, 114, 128, 132, 180, 184, 191, 195], -4.2, -.8); v.ktn([0, 195], -6.4, -.8)
    v.ktd([0, 22, 32, 36, 84, 88, 95, 101, 109, 124], -4, -.5); v.ktd([0, 124], -6.5, -.5); v.ktd([0, 22, 32, 36, 108, 112, 119, 124], 198.5, 195.5)
    v.ktn([110, 132], 67); v.ktd([84, 101], 27); v.ktd([84, 101], 78); v.ktd([84, 101], 94); v.ktn([36, 68], 110.8, 109.3); v.ktn([80, 90], 110.8, 109.3); v.ktn([102, 132], 104.5)
    v.ktd([13, 36], 103.5); v.ktn([0, 20], 66); v.ktn([180, 195], 64); v.ktd([0, 36], 72); v.ktd([0, 36], 176); v.ktd([108, 124], 176); v.ktd([0, 8], 104); v.ktn([105, 114], 12); v.ktn([0, 24], 103)
    for x in (30, 74): v.ktd([109, 124], x)
    v.ktd([108, 124], 96); v.ktd([32, 36], 23, txt="4000"); v.ktn([128, 132], 62.6, txt="4000"); v.ktn([16, 20], 50, txt="4000"); v.ktn([110, 114], 50, txt="4000"); v.ktn([180, 184], 50, txt="4000"); v.ktd([84, 88], 50); v.ktd([108, 112], 150)
    v.duong([(105, 13), (132, 36)], "KT-KT"); g = math.degrees(math.atan2(23, 27)); v.chu(112, 20, f"{f1(kc('BV', 'NK'))} m", 1.9, "giua", goc=g, nen=True)
    t.g.mui([(741, 548), (741, 570)], "KH-KHUNG", 7); t.g.chu(741, 572, "BẮC", 3, "giua", dam=True)
    # chú thích, phương án trong lòng nhà xưởng
    x0, y0 = P(21.5, 75); t.chu_thich(x0, y0, 138, [("GT-BAI", "Viền bãi đỗ xe chữa cháy; vạch ngắn hai phía là dải sơn phản quang bước không quá 5 m"), ("GT-HUONG", "Hướng di chuyển của xe chữa cháy"), ("GT-TIEP", "Lối tiếp cận vào nhà đối diện bãi đỗ, ghi toạ độ tim cửa tính từ góc Tây - Nam của nhà (m)"), ("TN-MUI", "Cửa đi thoát nạn"), ("KT-CUA", "Cửa cuốn"), ("KT-RANH", "Ranh giới khu đất (nét chấm gạch)")], 1.9, 5.6)
    x1, _ = P(66.5, 0); t.ghi_chu(x1, y0, "PHƯƠNG ÁN TIẾP CẬN CHỮA CHÁY", [
        "1. NX, NK là nhà 1 tầng. Lực lượng chữa cháy vào qua cửa đi, cửa cuốn ở ngang mặt đất đối diện bãi đỗ (CHÚ THÍCH 6.3.5 QCVN 06:2022/BXD); không bố trí lối vào từ trên cao.",
        f"2. Bãi số 1 phục vụ 3 cửa của NX; bãi số 2 phục vụ 2 cửa, bãi số 3 phục vụ 1 cửa của NK. Không đặt bãi trước mặt Nam NK vì xe hàng đỗ tại 4 cửa xuất nhập (6.2.7).",
        "3. Xe vào bằng cổng chính, cổng phụ; đường vòng khép kín quanh NX và quanh NK. Chiều mũi tên là hướng ưu tiên, đường đi được hai chiều.",
        "4. Hai phía đường xe chữa cháy, các góc đường kẻ dải sơn phản quang bước không quá 5 m; biển báo đặt ở đầu, cuối đường và dọc đường, cách mép đường không quá 3 m, mọi điểm trên đường cách biển gần nhất không quá 15 m (6.2.8).",
        "5. Không trồng cây, đặt vật cố định giữa bãi đỗ và nhà; không đỗ xe khác trên bãi (6.2.7).",
        "6. Trụ nước, họng tiếp nước, bến lấy nước: xem PC-03.",
        "7. TB, ND, NS, BV: xe tiếp cận từ đường nội bộ, không yêu cầu bãi đỗ (6.2.2.1; 6.2.2.3 c)."], 142, 1.9)
    v.tieu_de("TỔNG MẶT BẰNG GIAO THÔNG CHỮA CHÁY", x=386, y=117.5)
    # bảng chứng minh
    cv = {k: 2 * (HM[k]["dai_x"] + HM[k]["dai_y"]) for k in ("NX", "NK")}
    def so(k): h = HM[k]; return f"{h['nhom']}" + (f", {h['hang']}" if "hang" in h else "") + f", {h['bac']}, {h['cap']}"
    H = [["CẶP NHÀ", "NHÓM, HẠNG, BẬC, CẤP", "CĂN CỨ", "YÊU CẦU (m)", "THIẾT KẾ (m)"]]
    for a, b, c, y in (("NX", "NK", "Bảng E.2", 9), ("NX", "TB", "Bảng E.2", 9), ("NX", "ND", "Bảng E.2", 9), ("NX", "NS", "Bảng E.2", 9), ("TB", "ND", "Bảng E.2", 9), ("ND", "NS", "Bảng E.2", 9), ("NS", "NK", "Bảng E.2", 9), ("BV", "NX", "Bảng E.1", 12), ("BV", "NK", "Bảng E.1", 12)): H.append([f"{a} - {b}", f"{so(a)} / {so(b)}", c, f"≥ {y},0", f"{f1(kc(a, b))} ≥ {y},0"])
    t.bang(26, 101, [20, 66, 20, 22, 30], H, 1.8, "1. KHOẢNG CÁCH GIỮA CÁC NHÀ", can=["trai", "trai", "giua", "giua", "giua"])
    KD = DA["khu_dat"]; e3 = lambda d: "> 9" if d > 9 else "> 3 đến ≤ 9"; H = [["NHÀ", "MẶT ĐO", "KHOẢNG CÁCH (m)", "CỘT TRONG BẢNG E.3 (m)", "GIỚI HẠN CHỊU LỬA TƯỜNG NGOÀI"]]
    R = [("NX", "Tây, ranh đất", NX["x"]), ("NX", "Nam, ranh đất", NX["y"]), ("NX", "Đông, đường quy ước NX - NK", kc("NX", "NK") / 2), ("NX", "Bắc, đường quy ước với TB, ND, NS", kc("NX", "TB") / 2), ("NK", "Đông, ranh đất", KD["x"] - hcn("NK")[2]), ("NK", "Bắc, ranh đất", KD["y"] - hcn("NK")[3]), ("NK", "Nam, ranh đất", NK["y"]), ("NK", "Tây, đường quy ước NX - NK", kc("NX", "NK") / 2), ("TB", "Bắc / Tây, ranh đất", (KD["y"] - hcn("TB")[3], HM["TB"]["x"])), ("ND", "Bắc, ranh đất", KD["y"] - hcn("ND")[3]), ("NS", "Bắc, ranh đất", KD["y"] - hcn("NS")[3]), ("ND, NS", "Đường quy ước ND - NS", kc("ND", "NS") / 2), ("BV", "Nam, ranh đất", HM["BV"]["y"])]
    for a, b, d in R: H.append([a, b, f1(d) if not isinstance(d, tuple) else " / ".join(f1(e) for e in d), e3(min(d) if isinstance(d, tuple) else d), "0 (không yêu cầu)"])
    t.bang(192, 101, [17, 58, 27, 32, 42], H, 1.8, "2. KHOẢNG CÁCH THEO ĐƯỜNG RANH GIỚI, BẢNG E.3", can=["trai", "trai", "giua", "giua", "giua"])
    cn = [f1(c) for c, _ in cua_trong_bai(BAI[0])]; ck = [f1(c) for b in BAI[1:] for c, _ in cua_trong_bai(b)]
    H = [["NỘI DUNG", "CĂN CỨ QCVN 06", "YÊU CẦU", "THIẾT KẾ"],
         ["Chiều cao PCCC", "1.4.9", "-", f"NX {f1(cao_pccc('NX'), 2)} m; NK {f1(cao_pccc('NK'), 2)} m; mặt đường {cd(CD_DUONG)}"],
         ["Chiều rộng đường; tĩnh không", "6.2.1.1; 6.2.1.3", "≥ 3,5 m; ≥ 4,5 m", "7; 10; 14 m; phía trên đường không có kết cấu chắn"],
         ["Độ dốc đường; độ dốc bãi đỗ", "6.2.4", "≤ 1:8,3; ≤ 1:15", f"Mặt đường, bãi đỗ cùng cao độ {cd(CD_DUONG)}"],
         ["Chiều dài đoạn cụt không có bãi quay", "6.2.5", "≤ 46 m", "24,0 m (đường phía Tây, phía Bắc y = 95)"],
         ["Mép đường đến tường NX, NK", "6.2.2.3 c", "≤ 5 m", "4,0 m ở cả bốn mặt của mỗi nhà"],
         ["Chiều dài bãi đỗ cho NX", "Bảng 16, mục > 28 400 đến ≤ 56 800 m³", f"≥ {cv['NX']}/6 = {f1(cv['NX'] / 6)} m; ≥ 15 m", "46,0 m (bãi số 1)"],
         ["Chiều dài bãi đỗ cho NK", "Bảng 16, như trên", f"≥ {cv['NK']}/6 = {f1(cv['NK'] / 6)} m; ≥ 15 m", "20,0 + 20,0 = 40,0 m (bãi số 2, số 3)"],
         ["Mép bãi đến lối vào nhà", "6.2.3", "2 đến 10 m", "4,0 m"],
         ["Lối tiếp cận của NX", "6.3.5", "≥ 1 vị trí/20 m; bước ≤ 20 m", f"3 cửa x = {'; '.join(cn)} m; bước 13,5 m"],
         ["Lối tiếp cận của NK", "6.3.5", "≥ 1 vị trí/20 m; bước ≤ 20 m", f"3 cửa y = {'; '.join(ck)} m; bước 6,5 m trong bãi số 2"],
         ["Điểm xa nhất của nhà phụ tới đường", "6.2.2.1; 6.2.2.3 c", "≤ 60 m", "; ".join(f"{k} {f1(xa_duong(k))}" for k in ("TB", "ND", "NS", "BV")) + " m"],
         ["Kết cấu mặt đường, bãi đỗ", "6.2.9", "Chịu tải xe chữa cháy", "Bê tông xi măng dày 220 mm"],
         ["Dải phản quang; biển báo bãi đỗ", "6.2.8", "Bước ≤ 5 m; cách biển ≤ 15 m", "Bước ≤ 5 m; biển bước 11,5 m (bãi 1), 10,0 m (bãi 2, 3)"],
         ["Lối lên mái NX, NK", "A.1.3.1; 6.11", "≥ 1 lối/40 000 m² mái", "Mỗi nhà 1 thang P1 hở ngoài nhà, xem PC-06, PC-08"]]
    t.bang(376, 101, [60, 72, 70, 168], H, 1.8, "3. ĐƯỜNG, BÃI ĐỖ XE CHỮA CHÁY, LỐI TIẾP CẬN", can=["trai"] * 4)
    t.luu()


def noi_suy(v, bang):
    """Nội suy tuyến tính theo khối tích (nghìn m³)."""
    for (a, p), (b, q) in zip(bang, bang[1:]):
        if a <= v <= b: return p + (q - p) * (v - a) / (b - a)
G3 = [(15, 100), (30, 145), (40, 160), (50, 180), (60, 200), (80, 240)]; G7 = [(15, 110), (30, 155), (40, 175), (50, 195), (60, 220), (80, 260)]   # hạng C1 - C3, bậc I - IV, S0


def thoat(he):
    """Số liệu thoát nạn của nhà: dict."""
    h = HM[he]; V = h["V"] / 1e3; W, H = h["dai_x"], h["dai_y"]; tn = C[he]["TN"]
    p = [{"S": (c, 0), "N": (c, H), "W": (0, c), "E": (W, c)}[m] for m, c, *_ in tn]; i, j = {"NX": (0, 5), "NK": (0, 3)}[he]; xa = (math.dist(p[i], p[j]), i, j)
    k = 1.2 if h["H_dinh"] <= 12 else 1.3; g7 = noi_suy(V, G7); g3 = noi_suy(V, G3)
    return dict(V=V, cheo=math.hypot(W, H), xa=xa[0], cap=[f"{tn[i][0]}{f1(tn[i][1]).replace(',0', '')}" for i in xa[1:]], g3=g3, tang=k, gh=g3 * k, g7=g7, can=h["nguoi"] / g7, n=len(tn), r=tn[0][2], con=(len(tn) - 1) * tn[0][2], duong=duong_chinh(he))


def duong_chinh(he):
    """Đường dài nhất của từng cửa, thêm phòng chưa có điểm xa nhất nào nằm trong."""
    import bo_tri_khac as bk
    ds = [d for d in bk.DUONG_THOAT_NAN if d["he"] == he]; o = [d for d in ds if "phong" not in d]
    if he == "NX":
        ph = {p[0]: p for p in DA["NX_phong"]["khoi_phu"]["phong"]}; tr = lambda d, p: p[1] <= d["ds"][0][0] <= p[3] and p[2] <= d["ds"][0][1] <= p[4]
        o += [d for d in ds if "phong" in d and not any(tr(e, ph[d["phong"]]) for e in o)]
    return o


ten_cua = lambda c: str(c).replace(".", ",")


def ve_thoat(v, ds):
    """Đường thoát nạn có mũi tên, điểm xa nhất, chiều dài đo thật; nhãn đặt dọc đoạn dài nhất, hoặc tại điểm đầu nếu xuất phát trong phòng."""
    for d in ds:
        q = d["ds"]; v.mui(q, "TN-MUI", 3); x, y = q[0]; v.tron(x, y, .8 * v.ts / v.k, "TN-CHU", True); n = f"{ten_cua(d['cua'])}: L = {f1(d['dai'], 2)} m"
        if d["he"] == "NX" and x < 9 and 12 < y < 36:
            v.chu(max(p[0] for p in q[:3] if p[0] < 4) + .5, y - .15, n, 2, "trai", "TN-CHU", dam=True, nen=True); continue
        a, b = max(zip(q, q[1:]), key=lambda e: math.dist(*e))
        if d["he"] == "NX" and a[0] < 11: a, b = q[-2], q[-1]   # hành lang cạnh khối phụ: đặt nhãn trên đoạn ra cửa
        if abs(a[1] - b[1]) < .01: v.chu((a[0] + b[0]) / 2, a[1] + .45, n, 2, "giua", "TN-CHU", dam=True, nen=True)
        else: v.chu(a[0] - .45 if a[0] > 20 or d['he'] == 'NK' else a[0] + .8, (a[1] + b[1]) / 2, n, 2, "giua", "TN-CHU", goc=90, dam=True, nen=True)


def ve_cua_tn(v, he, dx):
    """Cửa thoát nạn: nét xanh đậm, tên mặt + toạ độ tim, chiều rộng."""
    W, H = HM[he]["dai_x"], HM[he]["dai_y"]
    for m, c, r, h in C[he]["TN"]:
        p, q = {"S": ((c - r / 2, 0), (c + r / 2, 0)), "N": ((c - r / 2, H), (c + r / 2, H)), "W": ((0, c - r / 2), (0, c + r / 2)), "E": ((W, c - r / 2), (W, c + r / 2))}[m]; v.duong([p, q], "TN-CUA")
        x, y, g = {"S": (c, -2.6, 0), "N": (c, H + dx, 0), "W": (-1.9, c, 90), "E": (W + 2.2, c, 90)}[m]; v.chu(x, y, f"{m}{f1(c).replace(',0', '')}: {f1(r)} m", 2, "giua", "TN-CUA", goc=g, dam=True, nen=True)


def may_moc(v):
    """Dây chuyền, khu tập kết theo KT-02."""
    for x in (20, 42, 64):
        for y in (8, 14, 29, 40): v.chu_nhat(x, y, x + 18, y + 2, "NEN"); v.chu(x + 9, y + .7, "Dây chuyền lắp ráp", 1.8, "giua", "NEN-CHU")
    for y1, y2, n in ((5, 20, "Tập kết thành phẩm"), (28, 40, "Tập kết vật tư")): v.chu_nhat(84, y1, 88.5, y2, "NEN", kieu="KHUAT"); v.chu(87.9, (y1 + y2) / 2, n, 1.8, "giua", "NEN-CHU", goc=90)


def bang_chiu_lua(t, he, x, y, cot):
    """Giới hạn chịu lửa cấu kiện theo Bảng 4, tiết diện và Am/V lấy từ ket_cau.KQ."""
    td = ket_cau.KQ[he]["td"]; day = f1(HM[he]["H_ranh_thu"] - .35, 2)
    H = [["CẤU KIỆN", "TIẾT DIỆN, VẬT LIỆU", "YÊU CẦU", "CĂN CỨ QCVN 06", "THIẾT KẾ"]]
    for c in ("CB", "CG", "XN", "XG"): H.append([ket_cau.TEN[c], "Thép " + td[c]["ten"].replace("I", "I "), "R 15", "Bảng 4, bậc IV; 2.5.3.3", f"Không bọc; Am/V = {td[c]['AmV']} ≤ 250 1/m"])
    H += [["Giằng mái, giằng cột", "Thép tròn D25", "R 15", "Như trên", "Không bọc; Am/V = 160 ≤ 250 1/m"], ["Thanh chống dọc", "Thép ống D140x5", "R 15", "Như trên", f"Không bọc; Am/V = {f0(KQK()['so']['AmV_D140'])} ≤ 250 1/m"],
          ["Xà gồ mái", "Thép Z 200x65x20x2,0", "Không quy định", "CHÚ THÍCH 2 Bảng 4", f"Mặt dưới từ +{day} ≥ 10 m; có chữa cháy tự động; phụ tải treo {f1(KQK()['so']['p_xa_go'])} ≤ 10 kg/m²"],
          ["Tấm lợp mái", "Tôn - bông khoáng 50 mm - tôn, không cháy", "Không quy định", "CHÚ THÍCH 2 Bảng 4", "Vật liệu không cháy"],
          ["Tường ngoài không chịu lực", "Gạch 200 mm đến +1,200; tôn - bông khoáng - tôn phía trên", "Không quy định", "CHÚ THÍCH 6 Bảng 4; Bảng E.3", "Không có đai ngăn cháy; khoảng cách đến ranh giới ở PC-02"]]
    return H


def pc05():
    import bo_tri_khac as bk
    t = To(B, "PC-05", "NHÀ XƯỞNG: KHOANG CHÁY, GIỚI HẠN CHỊU LỬA, THOÁT NẠN", "NHÀ XƯỞNG", "1:150"); v = t.nhin(30, 150, 715, 426, 150, -11.5, -9.5); nen.nx(v, mo=True, chu=False); T = thoat("NX"); may_moc(v)
    # khoang cháy
    v.chu_nhat(-1.4, -1.4, 91.4, 49.4, "NC-KHOANG"); v.chu(45, 51.6, f"RANH GIỚI KHOANG CHÁY NX: 1 KHOANG, S = {f0(NX['S'])} m² ≤ 5 200 m²", 2.8, "giua", "NC-KHOANG", dam=True)
    # vách, cửa phòng
    ph = DA["NX_phong"]["khoi_phu"]["phong"]; cua = [14.5, 21, 27.75, 33.25]; e = .22
    for y in (12, 17): v.to_cn(.2, y - .1, 9, y + .1, "NC-45")
    for y in (25, 30.5, 36): v.to_cn(.2, y - .1, 9, y + .1, "NC-15")
    for i, p in enumerate(ph):
        l = "NC-45" if i == 0 else "NC-15"; a, b = p[2] + (.1 if i else -.1), p[4] + (.1 if i != 1 else .1)
        for q, r in ((a, cua[i] - .5), (cua[i] + .5, b)): v.to_cn(8.8, q, 9, r, l)
        v.duong([(8.9, cua[i] - .5), (8.9, cua[i] + .5)], "NC-30" if i == 0 else "NC-15", net=1)
    v.dan(4, 12, 3, 9.6, "Vách EI 45", 2, lop="NC-45"); v.dan(8.9, 14.2, 10.7, 12.4, "Cửa EI 30", 2, lop="NC-30"); v.dan(6, 36, 3, 37.2, "Vách EI 15", 2, lop="NC-15"); v.dan(8.9, 33.5, 10.7, 35, "Cửa EI 15", 2, lop="NC-15")
    # cột R 15
    for x, y, h in nen.cot_nx(): v.chu_nhat(x - .3, y - h / 2 - .1, x + .3, y + h / 2 + .1, "NC-15", net=.35)
    v.dan(36, 24, 34.4, 26, "Cột thép R 15, không bọc", 2, lop="NC-15")
    for n in ph:   # tên phòng đặt ở nửa phòng không có điểm xuất phát
        m = (n[2] + n[4]) / 2; tren = not any(d["ds"][0][0] < 9 and m < d["ds"][0][1] < n[4] for d in T["duong"]); v.chu(5.4, (n[4] - 1.1) if tren else (n[2] + 1.3), n[0].replace(", kiểm tra chất lượng", "") + (f" (hạng {n[5]})" if n[5] else ""), 1.8, "giua", w=44, nen=True)
    ve_thoat(v, T["duong"])
    ve_cua_tn(v, "NX", 1.9)
    v.chu(51.3, 35.8, f"GIAN LẮP RÁP, KIỂM TRA, ĐÓNG GÓI\nhạng C3, {NX['nguoi']} người/ca", 2.4, "giua", dam=True, nen=True)
    v.tieu_de("MẶT BẰNG KHOANG CHÁY, THOÁT NẠN NHÀ XƯỞNG", x=386, y=144)
    y0 = 130
    t.bang(24, y0, [38, 54, 24, 46, 78], bang_chiu_lua(t, "NX", 0, 0, 0) + [["Phòng kỹ thuật điện (C3)", "Tường gạch 200 mm; cửa thép chống cháy", "≥ EI 15", "4.5", "Vách EI 45; cửa EI 30 tự đóng"], ["Văn phòng (C4), thay đồ nam, nữ", "Tường gạch 200 mm; cửa thép chống cháy", "≥ EI 15", "4.5", "Vách EI 15; cửa EI 15 tự đóng"], ["Trần khối phòng phụ", "Bê tông cốt thép tại +3,600, không cháy", "≥ EI 15", "4.5", "EI 15"]], 2, "1. GIỚI HẠN CHỊU LỬA CẤU KIỆN (BẬC IV, CẤP S0)")
    xa = max(d["dai"] for d in T["duong"])
    y = t.bang(268, y0, [44, 38, 66], [["KHOANG CHÁY", "CĂN CỨ QCVN 06", "TRỊ SỐ"], ["Nhà sản xuất hạng C, bậc IV, S0, 1 tầng", "Bảng H.9", f"{f0(NX['S'])} m² ≤ 10 400 m²"], ["Mục chế biến gỗ, như trên", "Bảng H.9, chú thích 3", f"{f0(NX['S'])} m² ≤ 5 200 m²"], ["Số khoang cháy", "-", "1; không tăng diện tích theo chữa cháy tự động"], ["Chiều cao PCCC", "1.4.9", f"{f1(cao_pccc('NX'), 2)} m"]], 2, "2. KHOANG CHÁY")
    t.bang(268, y - 10, [44, 38, 66], [["THOÁT NẠN", "CĂN CỨ QCVN 06", "YÊU CẦU VÀ THIẾT KẾ"],
        ["Số lối ra", "3.2.5 c, f", f"{T['n']} ≥ 2"], ["Phân tán, có sprinkler toàn nhà", "3.2.8", f"Cửa {T['cap'][0]} và {T['cap'][1]} cách nhau {f1(T['xa'])} m ≥ {f1(T['cheo'])}/3 = {f1(T['cheo'] / 3)} m"],
        ["Khoảng cách xa nhất", "Bảng G.3; G.1.3.2; G.1.3.3", f"{f1(xa, 2)} m ≤ {f1(T['g3'])} x 1,2 = {f1(T['gh'])} m"],
        ["Số người trên 1 m rộng", "Bảng G.7, V = " + f0(NX["V"]) + " m³", f"{f1(T['g7'])} người/m"],
        ["Tổng chiều rộng khi 1 cửa bị chặn", "3.2.8; G.2.2.1", f"{T['n'] - 1} x {f1(T['r'])} = {f1(T['con'])} m ≥ {NX['nguoi']}/{f1(T['g7'])} = {f1(T['can'], 2)} m"],
        ["Chiều rộng, cao mỗi cửa", "3.2.9", "1,4 m ≥ 1,2 m; 2,2 m ≥ 1,9 m"], ["Cửa phòng trong nhà", "3.2.1 c; 3.2.9", "Ra gian lắp ráp; rộng 1,0 m ≥ 0,8 m"]], 2, "3. THOÁT NẠN")
    t.bang(422, y0, [22, 24, 34, 34, 34], [["CỬA", "RỘNG (m)", "ĐƯỜNG DÀI NHẤT (m)", "GIỚI HẠN (m)", "NGƯỜI QUA 1 CỬA (*)"]] + [[ten_cua(d["cua"]) + (" (**)" if "phong" in d else ""), f1(T["r"]), f1(d["dai"], 2), f"≤ {f1(T['gh'])}", f"{math.ceil(NX['nguoi'] / (T['n'] - 1))} ≤ {int(T['g7'] * T['r'])}"] for d in T["duong"]], 2, "4. ĐƯỜNG THOÁT NẠN TỚI TỪNG CỬA", can=["giua"] * 5)
    t.ghi_chu(582, 80, "GHI CHÚ", ["(*) Chia đều 150 người cho 9 cửa còn lại khi 1 cửa bị chặn. (**) Từ điểm xa nhất trong các phòng của khối phụ.", "Mỗi đường vẽ là đường dài nhất trong phần diện tích gần cửa đó nhất, đo theo lối đi vuông góc giữa dây chuyền, khu tập kết, tường phòng.", "Cửa thoát nạn: thép đặc, hai cánh cùng mở ra ngoài bằng thanh đẩy, không chốt, không khoá phía trong, tự đóng, khe cửa chèn kín (3.2.9 đến 3.2.11).", "Văn phòng, thay đồ: trần, tường ốp vật liệu không cháy.", "Ống, cáp, ống gió qua vách EI: chèn bịt kín bằng vật liệu có giới hạn chịu lửa không thấp hơn vách (4.12), chi tiết ở PC-29."], 166, 2)
    t.chu_thich(582, 133, 168, [("NC-KHOANG", "Ranh giới khoang cháy"), ("NC-45", "Vách ngăn cháy EI 45"), ("NC-30", "Cửa ngăn cháy EI 30"), ("NC-15", "Vách, cửa EI 15; cấu kiện thép R 15 không bọc"), ("TN-MUI", "Đường thoát nạn, mũi tên chỉ hướng ra; chấm đỏ là điểm xa nhất, L là chiều dài đo thật"), ("TN-CUA", "Cửa thoát nạn mở ra ngoài; ghi mặt tường, toạ độ tim, chiều rộng"), ("NEN", "Kiến trúc, dây chuyền")], 1.9, 6)
    t.luu()


def nguoi(v, x, y):
    """Hình người cao 1,7 m làm thước so."""
    v.tron(x, y + 1.58, .12, "TN-MUI"); [v.duong(q, "TN-MUI", net=.3) for q in ([(x, y + 1.46), (x, y + .85)], [(x - .2, y), (x, y + .85), (x + .2, y)], [(x - .3, y + 1), (x, y + 1.35), (x + .3, y + 1)])]


def mai(v, he):
    """Mặt bằng mái: viền, đỉnh, hướng dốc, lối đi trên mái từ thang tới quạt, quạt hút khói, thang P1."""
    import bo_tri_khac as bk
    W, H = HM[he]["dai_x"], HM[he]["dai_y"]; nx = he == "NX"; d = f1(HM[he]["doc_mai"] * 100, 0); u = v.ts / v.k
    nen.luoi(v, nen.NX_X if nx else nen.NK_X, nen.NX_Y if nx else nen.NK_Y, [str(i + 1) for i in range(11)] if nx else "ABC", "ABC" if nx else [str(i + 1) for i in range(9)])
    v.chu_nhat(-.5, -.5, W + .5, H + .5, "NEN-DAM", net=.5); v.duong([(-.5, 24), (W + .5, 24)] if nx else [(24, -.5), (24, H + .5)], "NEN-DAM", net=.5)
    for s_ in (-1, 1):
        for p in ((30, 74) if nx else (21.5, 50)):
            a, b = ((p, 24 + s_ * 8), (p, 24 + s_ * 18)) if nx else ((24 + s_ * 11, p), (24 + s_ * 20, p)); v.mui([a, b], "NEN-DAM", 3); v.chu(*((p + .7, 24 + s_ * 13) if nx else (24 + s_ * 15.5, p + .6)), f"i = {d} %", 2, "trai" if nx else "giua", "NEN-CHU", mau=(.3, .3, .3))
    Q = [q for q in bk.QUAT if q["he"] == he]; tm = HM[he]["thang_mai"]["vi_tri"]
    yq = Q[0]["y"] if nx else Q[0]["x"]; qs = [q["x"] if nx else q["y"] for q in Q]; g = 1.6   # lối đi cách tim quạt 1,6 m để không đè lên quạt
    tr = [(tm, H + .3), (tm, yq + g), (min(qs), yq + g)] if nx else [(-.3, tm), (yq - g, tm), (yq - g, min(qs))]
    v.duong(tr, "KT-NET", net=2.0, mau=(.8, .8, .8)); v.duong(tr, "KT-NET", net=.18, kieu="KHUAT")
    if not nx and max(qs) > tm: v.duong([(yq - g, tm), (yq - g, max(qs))], "KT-NET", net=2.0, mau=(.8, .8, .8)); v.duong([(yq - g, tm), (yq - g, max(qs))], "KT-NET", net=.18, kieu="KHUAT")
    L = bk.LO_QUAT / 2
    for q in Q: v.chu_nhat(q["x"] - L, q["y"] - L, q["x"] + L, q["y"] + L, "HK-TB", net=.2); v.kh("QUAT", q["x"], q["y"], k=.8); v.chu(q["x"] if nx else q["x"] + 1.4, q["y"] - 1.9 if nx else q["y"] - .3, q["ma"], 2, "giua" if nx else "trai", "HK-TB", dam=True, nen=True)
    for e in ((-1.6, 1.6) if nx else (-1.6, 1.6)):   # lan can hai bên đầu thang
        v.duong([(tm + e * .5, H + .4), (tm + e * .5, H - 1.8)] if nx else [(-.4, tm + e * .5), (1.8, tm + e * .5)], "GT-BAI", net=.5); v.duong([(tm + e * .5, H + .4), (tm + e * 1.8, H + .4)] if nx else [(-.4, tm + e * .5), (-.4, tm + e * 1.8)], "GT-BAI", net=.5)
    # lan can dọc lối đi, phía không có quạt
    v.duong([(tm - .8, H - 1.8), (tm - .8, yq + g + .8), (min(qs), yq + g + .8)] if nx else [(1.8, tm - .8), (yq - g - .8, tm - .8), (yq - g - .8, min(qs))], "GT-BAI", net=.4)
    v.kh("THANG-P1", *((tm, H + 1) if nx else (-1, tm)), goc=0 if nx else 90)
    return Q, yq


def quat_cat(v, x, z, ma="", r=.75, h=1.1):
    """Quạt hút khói trên mái, mặt cắt: xả đứng."""
    v.chu_nhat(x - r, z, x + r, z + .35, "HK-TB", net=.3); v.chu_nhat(x - r * .8, z + .35, x + r * .8, z + h, "HK-TB", net=.3); v.mui([(x, z + .4), (x, z + h + 1.1)], "HK-TB", 2.5); v.duong([(x - r * .8, z + h), (x - r, z + h + .3)], "HK-TB"); v.duong([(x + r * .8, z + h), (x + r, z + h + .3)], "HK-TB")
    if ma: v.chu(x + 1, z + h, ma, 1.9, "trai", "HK-TB", dam=True)


def thang_p1(t, x, y, h1, tl, ten):
    """Chi tiết thang P1, tỷ lệ 1:tl: mặt bên (trái) và mặt trước (phải). h1: cao độ diềm mái."""
    k = 1000 / tl; hh = (h1 + 2.9) * k; v = t.nhin(x, y, 4.6 * k, hh, tl, -1.6, -1.0); g = CD_DUONG; xl = -.55
    v.duong([(-1.6, g), (0, g)], "KT-TUONG"); v.duong([(0, 0), (3, 0)], "KT-TUONG"); v.to_cn(0, g, .2, 1.2, "KT-TUONG", (.7, .7, .7)); v.chu_nhat(0, g, .2, 1.2, "KT-NET"); v.chu_nhat(.05, 1.2, .15, h1 - .1, "KT-NET"); v.duong([(-.5, h1), (3, h1 + .15)], "KT-TUONG"); v.chu_nhat(-.45, h1 - .3, 0, h1, "KT-NET")
    top = h1 + 1.0; v.duong([(xl, .65), (xl, top)], "KC-THEP", net=.6)
    for i in range(int((h1 - 1) / 3) + 1): z = 1 + 3 * i; v.duong([(xl, z), (.05, z)], "KC-THEP", net=.25)
    v.duong([(xl, h1 + .05), (.9, h1 + .05)], "KC-THEP", net=.7); [v.duong([(p, h1 + .05), (p, h1 + 1)], "GT-BAI", net=.35) for p in (-.5, .2, .9)]; [v.duong([(-.5, h1 + q), (.9, h1 + q)], "GT-BAI", net=.35) for q in (.55, 1)]
    z = 10.0; zs = []
    while z <= top + .01: zs.append(z); z += .7
    for z in zs: v.duong([(xl, z), (xl - .8, z)], "KC-GIANG", net=.35)
    v.duong([(xl - .8, zs[0]), (xl - .8, zs[-1])], "KC-GIANG", net=.25); v.duong([(xl - .45, zs[0]), (xl - .45, zs[-1])], "KC-GIANG", net=.15)
    v.ktd([g, 10.0], 1.0, .25, txt="Đến cao độ 10,0 m: không lồng bảo hiểm"); v.ktd([10.0, h1], 1.0, .25); v.ktn([xl - .8, xl], zs[0] - .35, zs[0])
    v.cao_do(1.9, h1 + .15, cd(h1)); v.dan(.9, h1 + .55, 1.3, h1 + 1.2, "Lan can ≥ 0,6 m", 1.8); v.chu(-1.55, g - .5, cd(g), 1.8)
    t.g.chu(x + 2.1 * k, y - 6, "MẶT BÊN", 2.3, "giua", dam=True); t.g.chu(x + 2.1 * k, y - 10, f"TỶ LỆ 1:{tl}", 1.9, "giua")
    v = t.nhin(x + 4.8 * k, y, 2.9 * k, hh, tl, -1.3, -1.0); v.duong([(-1.2, g), (1.2, g)], "KT-TUONG"); v.duong([(-1.2, h1), (1.2, h1)], "KT-TUONG")
    for e in (-.35, .35): v.duong([(e, .65), (e, top)], "KC-THEP", net=.6)
    for i in range(int((h1 - .7) / .35) + 1): v.duong([(-.35, .75 + .35 * i), (.35, .75 + .35 * i)], "KC-THEP", net=.2)
    for z in zs: v.duong([(-.35, z), (-.35, z - .07), (.35, z - .07), (.35, z)], "KC-GIANG", net=.35)
    for e in (-.35, 0, .35): v.duong([(e, zs[0]), (e, zs[-1])], "KC-GIANG", net=.2)
    [v.duong([(a, h1 + q), (b, h1 + q)], "GT-BAI", net=.35) for q in (.55, 1) for a, b in ((-1.1, -.35), (.35, 1.1))]; [v.duong([(p, h1), (p, h1 + 1)], "GT-BAI", net=.35) for p in (-1.1, 1.1)]
    v.ktn([-.35, .35], .2, .6); v.ktd(zs[:3], .95, .4)
    t.g.chu(x + 6.1 * k, y - 6, "MẶT TRƯỚC", 2.3, "giua", dam=True); t.g.chu(x + 6.1 * k, y - 10, f"TỶ LỆ 1:{tl}", 1.9, "giua"); t.g.chu(x + 4 * k, y - 17, ten, 3.2, "giua", dam=True)


def cach_cua(he):
    """Khoảng cách từ mép thang P1 tới mép cửa gần nhất trên cùng mặt tường."""
    m = HM[he]["thang_mai"]; return min(abs(w[1] - m["vi_tri"]) - w[2] / 2 - .35 for l in ("TN", "CC") for w in C[he][l] if w[0] == m["mat"])


def bang_thang(he):
    h = HM[he]; return [["LỐI LÊN MÁI", "CĂN CỨ QCVN 06", "YÊU CẦU", "THIẾT KẾ"], ["Số lối lên mái", "A.1.3.1", f"Cao ≥ 10 m: 1 lối/40 000 m²", f"Cao {f1(h['H_ranh_thu'] - CD_DUONG, 2)} m từ mặt đường; mái {f0(h['S'])} m²: 1 thang hở ngoài nhà"],
        ["Loại thang, chiều rộng", "6.11", "P1 khi lên đến 20 m; rộng 0,7 m", f"P1, thép, rộng 0,7 m, lên +{f1(h['H_ranh_thu'])} m"], ["Cung tròn bảo hiểm", "6.11", "Từ 10 m; bán kính 0,35 m; tâm cách thang 0,45 m; bước 0,7 m", "Từ +10,000; bán kính 0,35 m; tâm cách thang 0,45 m; bước 0,7 m"],
        ["Chiếu tới ở nơi ra mái", "6.11", "Lan can ≥ 0,6 m", "Chiếu tới có lan can ≥ 0,6 m"], ["Cách cửa sổ", "6.11", "≥ 1,0 m", f"Tường không có cửa sổ; cửa đi gần nhất cách {f1(cach_cua(he), 2)} m"], ["Lan can trên mái", "6.14", "Dốc ≤ 12 %, diềm mái cao > 10 m", "Lan can tại đầu thang và dọc lối đi tới quạt, phía không có quạt"]]


def bang_khoi(he):
    import bo_tri_khac as bk
    V = [v for v in bk.VUNG_KHOI if v["he"] == he]; Q = [q for q in bk.QUAT if q["he"] == he]; n = [sum(q["vung"] == v["ma"] for q in Q) for v in V]
    return [["HÚT KHÓI QUA MÁI", "CĂN CỨ QCVN 06", "YÊU CẦU", "THIẾT KẾ"], ["Diện tích vùng khói", "D.7", "≤ 3 000 m²", "; ".join(f"{v['ma']}: {f0(v['S'])} m²" for v in V)],
        ["Ngăn chia vùng khói", "D.7", "Màn ngăn khói hoặc giải pháp tính toán", "Màn cố định không cháy tại trục 6, x = 45, mép dưới +4,000; bật quạt vùng cháy" if he == "NX" else "Chia theo tính toán tại y = 36, không màn; bật đồng thời toàn bộ quạt"],
        ["Diện tích mỗi cửa thu khói", "D.7", "≤ 1 000 m²", f"Lớn nhất {f0(max(q['S'] for q in KQK()['quat'] if q['he'] == he))} m²"], ["Quạt hút khói", "D.9 a, d", "Chịu nhiệt theo nhiệt độ khói; xả trên mái", f"{' + '.join(map(str, n))} quạt mái xả đứng, {f0(Q[0]['Q'])} m³/h mỗi quạt, 600 °C trong 1 giờ"]]


def pc06():
    import bo_tri_khac as bk
    t = To(B, "PC-06", "NHÀ XƯỞNG: MẶT BẰNG MÁI, MẶT CẮT, THANG LÊN MÁI, MÀN NGĂN KHÓI", "NHÀ XƯỞNG", "THEO HÌNH"); M = bk.MAN_KHOI; zm = M["z_duoi"]; xm = M["ds"][0][0]
    v = t.nhin(24, 332, 425, 244, 250, -10.5, -9.2); Q, yq = mai(v, "NX")
    v.duong([(xm, 0), (xm, 48)], "HK-MAN"); v.chu(xm + .7, 30.5, "Màn ngăn khói trục 6\nmép dưới +4,000", 2, "trai", "HK-MAN", dam=True, nen=True)
    v.chu(13.5, 43, f"VÙNG KHÓI NX-V1, {f0(2160)} m²", 2.3, "giua", "HK-TB", dam=True); v.chu(58, 43, f"VÙNG KHÓI NX-V2, {f0(2160)} m²", 2.3, "giua", "HK-TB", dam=True)
    v.chu(10, 24.6, "Đỉnh mái +11,700", 2); v.chu(13, .8, "Máng xối +10,500", 2, "giua"); tm = NX["thang_mai"]["vi_tri"]; v.dan(tm, 49, tm - 5, 51, "Thang P1, x = 86,0", 2); v.dan(tm, 36, tm - 6.5, 33.5, "Lối đi trên mái", 2)
    v.ktn([0] + [q["x"] for q in Q][:3] + [xm] + [q["x"] for q in Q][3:] + [90], 3.6); v.ktd([0, yq], 11)
    for x in (xm, ): v.duong([(-3.4, yq), (-1, yq)], "KT-TUONG"); v.chu(-3.2, yq + .5, "2", 3, dam=True); v.duong([(91, yq), (93, yq)], "KT-TUONG"); v.chu(91.5, yq + .5, "2", 3, dam=True)
    xc = Q[2]["x"]; v.duong([(xc, -2.6), (xc, -.9)], "KT-TUONG"); v.chu(xc - 1.8, -2.5, "1", 3, dam=True); v.duong([(xc, 48.9), (xc, 50.6)], "KT-TUONG"); v.chu(xc + .6, 49.3, "1", 3, dam=True); v.tieu_de("MẶT BẰNG MÁI NHÀ XƯỞNG", y=325)
    # mặt cắt 1-1
    v = t.nhin(24, 196, 440, 121, 150, -6, -3.6); top = _cat_ngang(v, "NX"); z = lambda y: top(y) - .1
    v.to_mau([(.25, zm), (47.75, zm), (47.75, z(47.75)), (24, z(24)), (.25, z(.25))], "HK-MAN", (.72, .9, .76), .45); v.duong([(.25, zm), (47.75, zm)], "HK-MAN")
    v.chu(36, 6.2, "Màn ngăn khói cố định, vật liệu không cháy\ntại trục 6, từ mái xuống +4,000", 2.2, "giua", "HK-MAN", dam=True, nen=True); quat_cat(v, yq, top(yq), Q[2]["ma"])
    for n, x in zip("ABC", (0, 24, 48)): v.duong([(x, -.3), (x, -2.5)], "KT-TRUC"); v.truc(n, x, -3)
    v.ktn([0, yq, 48], -1.3, -.35); v.ktd([0, zm, 10.15], -1.6, -.3); v.ktd([0, 10.15], -2.9, -.3); [v.cao_do(50.3 + e, h, cd(h)) for h, e in ((0, 0), (zm, 0), (10.15, 0), (10.5, 2.6), (11.7, 0))]
    k = ket_cau.KQ["NX"]["td"]; v.dan(.6, 4.8, 2.2, 5.4, f"Cột biên {k['CB']['ten']}: R 15, Am/V = {k['CB']['AmV']}", 1.9, lop="NC-15"); v.dan(24.1, 2.4, 25.6, 3, f"Cột giữa {k['CG']['ten']}: R 15, Am/V = {k['CG']['AmV']}", 1.9, lop="NC-15"); v.dan(13, top(13) - .6, 11.5, 13.2, f"Xà mái đoạn giữa nhịp {k['XG']['ten']}: R 15, Am/V = {k['XG']['AmV']}", 1.9, lop="NC-15"); v.dan(44.5, top(44.5) - .7, 41, 13.2, f"Xà mái đoạn nút khung {k['XN']['ten']}: R 15, Am/V = {k['XN']['AmV']}", 1.9, lop="NC-15")
    v.dan(3.45, top(3.45) - .3, 5.6, 7.1, "Đáy xà gồ tại rãnh thu +10,150 ≥ 10 m: không quy định giới hạn chịu lửa", 1.9); v.tieu_de("MẶT CẮT 1-1, NHÌN VỀ TRỤC 6", y=189)
    # mặt cắt 2-2
    v = t.nhin(24, 84, 500, 97, 200, -5, -5.2); zz = top(yq)
    v.duong([(-3, CD_DUONG), (0, CD_DUONG)], "KT-TUONG"); v.duong([(90, CD_DUONG), (93, CD_DUONG)], "KT-TUONG"); v.to_cn(0, -.25, 90, 0, "KT-MANH", (.85, .85, .85)); [v.chu_nhat(x, 0, x + .2, zz, "KT-NET") for x in (0, 89.8)]; v.duong([(-.4, zz), (90.4, zz)], "KT-TUONG"); v.duong([(0, zz - .33), (90, zz - .33)], "KC-XAGO")
    v.to_cn(.2, zm, 89.8, zz - .35, "HK-LOP", (.9, .9, .9), .6); v.duong([(.2, zm), (89.8, zm)], "HK-LOP")
    for i in range(11): x = min(max(9 * i, .35), 89.65); v.chu_nhat(x - .15, 0, x + .15, zz - 1.1, "KC-THEP", net=.2); v.chu_nhat(x - .12, zz - 1.1, x + .12, zz - .35, "KC-THEP", net=.25); v.duong([(9 * i, -.3), (9 * i, -3.6)], "KT-TRUC"); v.truc(str(i + 1), 9 * i, -4.4)
    v.chu_nhat(.2, 0, 9, 3.6, "KT-NET"); v.to_cn(.2, 3.45, 9, 3.6, "NC-15"); v.chu(4.6, 1.5, "Khối phòng phụ", 1.8, "giua", nen=True)
    for c in bk.CUA_CAP_BU:
        if c["he"] == "NX" and c["mat"] == "N": v.chu_nhat(c["x"] - c["rong"] / 2, 0, c["x"] + c["rong"] / 2, c["cao"], "HK-CAP", kieu="KHUAT"); v.chu(c["x"], 1.9, "Cửa cuốn\ncấp bù", 1.8, "giua", "HK-CAP", nen=True)
    v.to_cn(xm - .12, zm, xm + .12, zz - .35, "HK-MAN"); v.dan(xm, 5.2, xm + 3, 6.3, "Màn ngăn khói trục 6", 2, lop="HK-MAN"); [v.chu(x, 8, n, 2.2, "giua", "HK-TB", dam=True) for x, n in ((22.5, "NX-V1"), (67.5, "NX-V2"))]; v.chu(14.5, 4.4, "Mép dưới lớp khói +4,000", 1.8, "giua", "KH-CHU")
    for q in Q: quat_cat(v, q["x"], zz, q["ma"])
    v.ktn([0] + [q["x"] for q in Q][:3] + [xm] + [q["x"] for q in Q][3:] + [90], -1.5, -.3); v.ktn([9 * i for i in range(11)], -2.7, -2.1); [v.cao_do(91.5, h, cd(h)) for h in (0, zm)]; v.cao_do(91.5, zz, cd(round(zz, 3))); v.ktd([0, zm, zz], -1.6, -.3); v.tieu_de(f"MẶT CẮT 2-2 QUA HÀNG QUẠT, y = {f1(yq)}", y=77)
    thang_p1(t, 575, 304, NX["H_ranh_thu"], 50, "THANG LÊN MÁI P1, TƯỜNG BẮC, x = 86,0")
    y = t.bang(540, 268, [38, 28, 56, 88], bang_thang("NX"), 1.9, "1. LỐI LÊN MÁI"); y = t.bang(540, y - 10, [38, 28, 56, 88], bang_khoi("NX"), 1.9, "2. VÙNG KHÓI, QUẠT MÁI")
    H = [["CẤU KIỆN", "TIẾT DIỆN", "Am/V (1/m)", "YÊU CẦU, BẢNG 4 BẬC IV"]] + [[ket_cau.TEN[c], "Thép " + k[c]["ten"].replace("I", "I "), f"{k[c]['AmV']} ≤ 250", "R 15, không bọc"] for c in k] + [["Xà gồ", "Z 200x65x20x2,0", "-", f"Không quy định: CHÚ THÍCH 2 Bảng 4, mặt dưới từ +10,15 ≥ 10 m; phụ tải treo {f1(KQK()['so']['p_xa_go'])} ≤ 10 kg/m²"]]
    y = t.bang(540, y - 10, [44, 46, 26, 92], H, 1.9, "3. BẬC CHỊU LỬA IV, CẤP S0")
    t.chu_thich(28, 63, 150, [("HK-MAN", "Màn ngăn khói cố định"), ("HK-LOP", "Lớp khói, mép dưới +4,000"), ("HK-CAP", "Cửa cuốn cấp không khí bù"), ("GT-BAI", "Lan can"), ("KC-GIANG", "Cung tròn bảo hiểm của thang")], 1.8, 5.2)
    t.ghi_chu(190, 63, "GHI CHÚ", ["Màn treo vào xà mái trục 6, khép kín với tấm lợp và tường dọc; chỗ ống, cáp đi qua bịt kín bằng vật liệu không cháy.", "Quạt, màn ngăn khói, ống DN100 trở lên treo vào xà mái, không treo vào xà gồ.", "Quanh lỗ quạt 1,4 x 1,4 m có khung phụ, xem KC-06.", "Hút khói, cấp bù: PC-23, PC-25."], 330, 2)
    t.luu()


def pc07():
    t = To(B, "PC-07", "NHÀ KHO: KHOANG CHÁY, GIỚI HẠN CHỊU LỬA, THOÁT NẠN", "NHÀ KHO", "1:150; 1:100"); v = t.nhin(28, 24, 420, 552, 150, -10.5, -7.6); nen.nk(v, mo=True); T = thoat("NK")
    v.chu_nhat(-1.3, -1.3, 49.3, 73.3, "NC-KHOANG"); v.chu(24, -2.6, f"RANH GIỚI KHOANG CHÁY NK: 1 KHOANG, S = {f0(NK['S'])} m² ≤ 4 800 m²", 2.6, "giua", "NC-KHOANG", dam=True, nen=True)
    for x, y, h in nen.cot_nk(): v.chu_nhat(x - h / 2 - .1, y - .3, x + h / 2 + .1, y + .3, "NC-15", net=.35)
    v.dan(24, 9, 26, 10.2, "Cột thép R 15, không bọc", 2, lop="NC-15")
    v.chu(13, 11, "KHU XUẤT NHẬP, KIỂM ĐẾM", 2.4, "giua", dam=True)
    for i, (a, b) in enumerate(KE["day_x"]): v.chu((a + b) / 2, 15.3, f"K{i + 1}", 2, "giua", dam=True, mau=(.5, .5, .5))
    for a, b in [e for i, e in enumerate(zip(KE["day_x"], KE["day_x"][1:])) if i not in (3, 4)]: v.chu((a[1] + b[0]) / 2 + .15, 32.5, "Lối đi 3,3 m", 1.8, "giua", goc=90)
    v.chu(1.05 - .35, 33, "Lối 1,1 m", 1.8, "giua", goc=90); v.chu(47.6, 33, "Lối 1,1 m", 1.8, "giua", goc=90)
    ve_thoat(v, T["duong"])
    ve_cua_tn(v, "NK", 1.75); v.chu(11, 40.95, "LỐI ĐI NGANG 2,7 m, cao thông thuỷ 2,5 m", 1.8, "giua", nen=True)
    ks = sorted({x for d in KE["day_x"] for x in d}); v.ktn([0] + ks + [48], 74.45, 74.35); v.ktd([0, KE["y_dau"], Y1, Y2, KE["y_cuoi"], 72], 51.1, 49.6)
    X = 466; W = [42, 62, 28, 56, 94]
    y = t.bang(X, 566, W, bang_chiu_lua(t, "NK", 0, 0, 0) + [["Kệ hàng, tấm chắn ngang", "Thép, không cháy", "Không quy định", "Bảng 4: không là kết cấu chịu lực của nhà", "Độc lập với khung nhà"]], 2.2, "1. GIỚI HẠN CHỊU LỬA CẤU KIỆN (BẬC IV, CẤP S0)")
    y = t.bang(X, y - 12, [84, 76, 122], [["KHOANG CHÁY", "CĂN CỨ QCVN 06", "TRỊ SỐ"], ["Nhà kho hạng C, bậc IV, S0, 1 tầng", "Bảng H.11", f"{f0(NK['S'])} m² ≤ 7 800 m²"], ["Nhà kho chứa gỗ thành phẩm, bậc IV, S0", "H.5.6; Bảng H.12", f"{f0(NK['S'])} m² ≤ 4 800 m²"], ["Số khoang cháy", "H.5.3", "1; không tăng diện tích theo chữa cháy tự động"],
        ["Chiều cao đến mép dưới kết cấu mái tại gối đỡ", "Bảng H.11, chú thích 1", f"{f1(NK['H_ranh_thu'] - .35 - ket_cau.TD['NK']['XN']['h'], 2)} m ≤ 25 m"], ["Kho hạng C trên giá đỡ cao tầng", "A.1.3.10", "Nhà 1 tầng, bậc IV, cấp S0"], ["Chiều cao PCCC", "1.4.9", f"{f1(cao_pccc('NK'), 2)} m"]], 2.2, "2. KHOANG CHÁY")
    xa = max(d["dai"] for d in T["duong"])
    y = t.bang(X, y - 12, [84, 76, 122], [["THOÁT NẠN", "CĂN CỨ QCVN 06", "YÊU CẦU VÀ THIẾT KẾ"], ["Số lối ra", "3.2.5 f", f"{T['n']} ≥ 2"], ["Phân tán, có sprinkler toàn nhà", "3.2.8", f"Cửa {T['cap'][0]} và {T['cap'][1]} cách nhau {f1(T['xa'])} m ≥ {f1(T['cheo'])}/3 = {f1(T['cheo'] / 3)} m"],
        ["Khoảng cách xa nhất, mật độ ≤ 1 người/m²", "Bảng G.3; G.1.3.2; G.1.3.3", f"{f1(xa, 2)} m ≤ {f1(T['g3'])} x 1,3 = {f1(T['gh'])} m"], ["Số người trên 1 m rộng", "Bảng G.7, V = " + f0(NK["V"]) + " m³", f"{f1(T['g7'])} người/m"],
        ["Tổng chiều rộng khi 1 cửa bị chặn", "3.2.8; G.2.2.1", f"{T['n'] - 1} x {f1(T['r'])} = {f1(T['con'])} m ≥ {NK['nguoi']}/{f1(T['g7'])} = {f1(T['can'], 2)} m"], ["Chiều rộng, cao mỗi cửa", "3.2.9; G.2.2.1", "1,2 m ≥ 0,9 m; 2,2 m ≥ 1,9 m"],
        ["Chiều rộng lối đi giữa kệ; lối ngang; lối sát tường", "3.3.6", "3,3; 2,7; 1,1 m ≥ 1,0 m"], ["Chiều cao thông thuỷ lối đi ngang", "3.3.6", "2,5 m ≥ 2,0 m (dưới tấm chắn, ống, đầu phun)"]], 2.2, "3. THOÁT NẠN")
    D = T["duong"]; yb = t.bang(X, y - 12, [18, 20, 32, 30], [["CỬA", "RỘNG (m)", "ĐƯỜNG DÀI NHẤT (m)", "GIỚI HẠN (m)"]] + [[ten_cua(d["cua"]), f1(T["r"]), f1(d["dai"], 2), f"≤ {f1(T['gh'])}"] for d in D], 2.2, "4. ĐƯỜNG THOÁT NẠN TỚI TỪNG CỬA", can=["giua"] * 4)
    yc = t.chu_thich(X + 110, y - 12, 172, [("NC-KHOANG", "Ranh giới khoang cháy"), ("NC-15", "Cột thép R 15 không bọc"), ("TN-MUI", "Đường thoát nạn, mũi tên chỉ hướng ra; chấm đỏ là điểm xa nhất, L là chiều dài đo thật"), ("TN-CUA", "Cửa thoát nạn mở ra ngoài; ghi mặt tường, toạ độ tim, chiều rộng"), ("NEN", "Kiến trúc, kệ hàng; ô nền xanh là khoang 10 làm lối đi ngang")], 1.9, 6)
    t.ghi_chu(X, min(yb, yc) - 8, "GHI CHÚ", ["1. Mỗi đường vẽ là đường dài nhất trong phần diện tích gần cửa đó nhất, đo theo lối đi giữa các dãy kệ.", "2. Cửa thoát nạn: thép đặc, hai cánh cùng mở ra ngoài bằng thanh đẩy, không chốt, không khoá phía trong, tự đóng, khe cửa chèn kín (3.2.9 đến 3.2.11).", "3. Khoang 10 của mọi dãy không có mức 1, mức 2, có biển cấm để hàng; cửa, lối đi luôn thông thoáng.", "4. Trong kho không có phòng làm việc thường xuyên, không sạc xe nâng.", "5. Ống, đầu phun, cáp qua lối đi ngang đặt từ cao độ 2,5 m trở lên."], 280, 2.2)
    # lối đi giữa kệ, lối đi ngang
    w = t.nhin(470, 78, 130, 118, 100, -2.6, -1.9); w.duong([(-2, 0), (10, 0)], "KT-TUONG"); [_ke_cat(w, a, a + 2.4) for a in (0, 5.7)]; nguoi(w, 4.05, 0)
    w.ktn([0, 2.4, 5.7, 8.1], -.9, -.15); w.ktd([0, 3, 7.5, 8.5], -.9, -.1); w.cao_do(8.9, 3, "+3,000"); w.cao_do(8.9, 7.5, "+7,500"); w.cao_do(8.9, 8.5, "+8,500"); w.chu(4.05, 5, "Lối đi\n3,3 m", 2, "giua"); w.tieu_de("LỐI ĐI GIỮA HAI DÃY KỆ ĐÔI", y=71)
    w = t.nhin(612, 78, 136, 118, 100, -2.6, -1.9); w.duong([(-2, 0), (10, 0)], "KT-TUONG"); w.to_cn(2.75, 0, 5.35, 2.5, "KT-KE", (.88, .96, .88))
    for i in range(4): w.chu_nhat(i * 2.7 - .05, 0, i * 2.7 + .05, 8.6, "KT-KE")
    for z in range(6):
        for i in range(3):
            if i == 1 and z < 2: continue
            if z: w.chu_nhat(i * 2.7 + .05, z * 1.5 - .12, i * 2.7 + 2.65, z * 1.5, "KT-KE")
            for j in (0, 1): x = i * 2.7 + .12 + j * 1.25; w.to_cn(x, z * 1.5, x + 1.2, z * 1.5 + .15, "KT-KE", (.8, .65, .45)); w.chu_nhat(x + .03, z * 1.5 + .15, x + 1.17, z * 1.5 + 1, "KT-KE", net=.1)
    for z in KE["tam_chan"]: w.to_cn(-.05, z - .02, 8.15, z + .02, "KC-THEP", (.1, .3, .8))
    nguoi(w, 3.5, 0); w.ktn([0, 2.7, 5.4, 8.1], -.9, -.15); w.ktd([0, 2.5], 4.9); w.ktd([0, 3, 7.5, 8.5], -.9, -.1); w.duong([(2.75, 2.5), (5.35, 2.5)], "TN-MUI"); w.dan(5.0, 3, 8.5, 4.4, "Tấm chắn\nngang +3,000", 1.9, mau=(.1, .3, .8)); w.dan(5.2, 2.5, 8.5, 1.2, "Cao thông\nthuỷ 2,5 m", 1.9, mau=(0, .5, .1))
    w.chu(1.35, 9, "Khoang 9", 1.9, "giua"); w.chu(4.05, 9, "Khoang 10", 1.9, "giua"); w.chu(6.75, 9, "Khoang 11", 1.9, "giua"); w.tieu_de("LỐI ĐI NGANG QUA KỆ", y=71)
    v.tieu_de("MẶT BẰNG KHOANG CHÁY, THOÁT NẠN NHÀ KHO", x=245, y=23); t.luu()


def pc08():
    import bo_tri_khac as bk
    t = To(B, "PC-08", "NHÀ KHO: MẶT BẰNG MÁI, MẶT CẮT, THANG LÊN MÁI, TẤM CHẮN NGANG", "NHÀ KHO", "THEO HÌNH")
    v = t.nhin(24, 226, 262, 345, 250, -10.5, -9.5); Q, xq = mai(v, "NK"); V = [e for e in bk.VUNG_KHOI if e["he"] == "NK"]; yr = V[0]["y2"]
    v.duong([(0, yr), (48, yr)], "HK-TB", kieu="KHUAT"); v.chu(40.3, yr + .6, f"Ranh vùng khói, y = {f1(yr)}", 1.9, "giua", "HK-TB", nen=True)
    for e, y in zip(V, (4, 67.5)): v.chu(40.5, y, f"VÙNG KHÓI {e['ma']}\n{f0(e['S'])} m²", 2.2, "giua", "HK-TB", dam=True, nen=True)
    v.chu(23.6, 4, "Đỉnh mái +14,400", 2, "giua", goc=90)
    v.chu(1.4, 27, "Máng xối +12,000", 2, "giua", goc=90); v.chu(47.6, 27, "Máng xối +12,000", 2, "giua", goc=90); tm = NK["thang_mai"]["vi_tri"]
    v.dan(-.9, tm, 2.5, tm + 4, f"Thang P1, y = {f1(tm)}", 2); v.dan(8, tm, 5, tm - 4.5, "Lối đi trên mái", 2)
    v.ktd([0] + [q["y"] for q in Q][:2] + [yr] + [q["y"] for q in Q][2:] + [72], xq + 6.3); v.ktn([0, xq], 8.5)
    yc = Q[1]["y"]; [v.duong(d, "KT-TUONG") for d in ([(-2.8, yc), (-1, yc)], [(49, yc), (50.8, yc)], [(xq, -2.6), (xq, -.9)], [(xq, 72.9), (xq, 74.6)])]; v.chu(-2.6, yc + .5, "1", 3, dam=True); v.chu(49.3, yc + .5, "1", 3, dam=True); v.chu(xq - 1.8, -2.5, "2", 3, dam=True); v.chu(xq - 1.8, 73.3, "2", 3, dam=True)
    v.tieu_de("MẶT BẰNG MÁI NHÀ KHO", y=219)
    # mặt cắt 1-1
    v = t.nhin(296, 434, 452, 142, 150, -6.5, -3.8); top = _cat_ngang(v, "NK")
    for a, b in KE["day_x"]: _ke_cat(v, a, b)
    for n, x in zip("ABC", (0, 24, 48)): v.duong([(x, -.3), (x, -2.7)], "KT-TRUC"); v.truc(n, x, -3.2)
    ks = sorted({x for d in KE["day_x"] for x in d}); v.ktn([0] + ks + [48], -1.1, -.35); v.ktn(sorted({0, xq, 24, 48}), -2, -1.5); v.ktd([0, 3, 7.5, 8.5, 11.65], -1.4, -.3); v.ktd([0, 11.65], -2.8, -.3)
    [v.cao_do(50.3 + e, h, cd(h)) for h, e in ((0, 0), (3, 0), (7.5, 0), (8.5, 2.5), (11.65, 0), (12, 2.5), (14.4, 0))]
    v.duong([(.3, 8.5), (47.7, 8.5)], "TN-CHU", kieu="KHUAT"); v.chu(9.55, 8.7, "Đỉnh hàng +8,500", 1.9, "giua", "TN-CHU", nen=True); v.ktd([8.5, top(38.4) - .1], 38.4); quat_cat(v, xq, top(xq), Q[1]["ma"])
    v.dan(13.6, 7.5, 14, 9.4, "Tấm chắn +7,500", 1.9, mau=(.1, .3, .8)); v.dan(30.9, 3, 31.6, 4, "+3,000", 1.9, mau=(.1, .3, .8))
    k = ket_cau.KQ["NK"]["td"]; v.dan(.7, 9.6, 2, 10.3, f"Cột biên: Am/V = {k['CB']['AmV']}", 1.9, lop="NC-15"); v.dan(24.1, 10.4, 25.2, 10.9, f"Cột giữa: Am/V = {k['CG']['AmV']}", 1.9, lop="NC-15"); v.dan(12, top(12) - .7, 10.5, 15.1, f"Xà mái đoạn giữa nhịp: Am/V = {k['XG']['AmV']}", 1.9, lop="NC-15"); v.dan(44.6, top(44.6) - .8, 41.5, 14.9, f"Xà mái đoạn nút khung: Am/V = {k['XN']['AmV']}", 1.9, lop="NC-15")
    v.tieu_de(f"MẶT CẮT 1-1, y = {f1(yc)}", y=427)
    # mặt cắt 2-2
    v = t.nhin(296, 306, 452, 108, 200, -8, -5); z2 = top(xq); y0 = KE["y_dau"]
    v.duong([(-3, CD_DUONG), (0, CD_DUONG)], "KT-TUONG"); v.duong([(72, CD_DUONG), (75, CD_DUONG)], "KT-TUONG"); [v.chu_nhat(x, 0, x + .2, z2, "KT-NET") for x in (0, 71.8)]; v.duong([(-.4, z2), (72.4, z2)], "KT-TUONG"); v.duong([(0, z2 - .33), (72, z2 - .33)], "KC-XAGO"); v.to_cn(0, -.25, 72, 0, "KT-MANH", (.85, .85, .85))
    for i in range(9): x = min(max(9 * i, .35), 71.65); v.chu_nhat(x - .12, z2 - 1.1, x + .12, z2 - .35, "KC-THEP", net=.25); v.duong([(9 * i, -.3), (9 * i, -3.4)], "KT-TRUC"); v.truc(str(i + 1), 9 * i, -4.2)
    for i in range(20): v.duong([(y0 + 2.7 * i, 0), (y0 + 2.7 * i, 8.6)], "KT-KE")
    for z in range(6): zz = z * 1.5; [v.chu_nhat(y0 + 2.7 * i + .15 + j * 1.25, zz, y0 + 2.7 * i + 1.3 + j * 1.25, zz + 1, "KT-KE", net=.1) for i in range(19) for j in (0, 1) if not (i == 9 and z < 2)]; z and v.duong([(y0, zz), (y0 + 51.3, zz)], "KT-KE")
    [v.to_cn(y0, z - .04, y0 + 51.3, z + .04, "KC-THEP", (.1, .3, .8)) for z in KE["tam_chan"]]; v.to_cn(Y1 + .05, .03, Y2 - .05, 2.5, "KT-KE", (.88, .96, .88)); v.chu((Y1 + Y2) / 2, 1.1, "Lối đi\nngang", 1.8, "giua"); v.chu(8, 3, "KHU XUẤT NHẬP", 2, "giua")
    for q in Q: quat_cat(v, q["y"], z2, q["ma"])
    v.duong([(yr, 8.9), (yr, z2 - .4)], "HK-TB", kieu="KHUAT"); v.chu(yr + .6, 10.2, "Ranh vùng khói tính toán, không màn", 1.9, "trai", "HK-TB", nen=True); v.chu(18, 10.2, "NK-V1", 2.2, "giua", "HK-TB", dam=True); v.chu(63, 10.2, "NK-V2", 2.2, "giua", "HK-TB", dam=True)
    v.ktn([0, y0, Y1, Y2, KE["y_cuoi"], 72], -1.3, -.35); v.ktn([0] + [q["y"] for q in Q][:2] + [yr] + [q["y"] for q in Q][2:] + [72], -2.5, -1.9); v.ktd([0, 3, 7.5, 8.5, z2], -1.6, -.3); [v.cao_do(73.6 + e, h, cd(round(h, 3))) for h, e in ((0, 0), (3, 0), (7.5, 0), (8.5, 3.2), (z2, 0))]
    v.tieu_de(f"MẶT CẮT 2-2 QUA HÀNG QUẠT, x = {f1(xq)}", y=299)
    thang_p1(t, 300, 62, NK["H_ranh_thu"], 75, f"THANG LÊN MÁI P1, TƯỜNG TÂY, y = {f1(tm)}")
    X = 430; W = [56, 34, 92, 136]; y = t.bang(X, 276, W, bang_thang("NK"), 2, "1. LỐI LÊN MÁI"); y = t.bang(X, y - 11, W, bang_khoi("NK"), 2, "2. VÙNG KHÓI, QUẠT MÁI")
    H = [["CẤU KIỆN", "TIẾT DIỆN", "Am/V (1/m)", "YÊU CẦU, BẢNG 4 BẬC IV"]] + [[ket_cau.TEN[c], "Thép " + k[c]["ten"].replace("I", "I "), f"{k[c]['AmV']} ≤ 250", "R 15, không bọc"] for c in k] + [["Xà gồ", "Z 200x65x20x2,0", "-", f"Không quy định: CHÚ THÍCH 2 Bảng 4, mặt dưới từ +11,65 ≥ 10 m; phụ tải treo {f1(KQK()['so']['p_xa_go'])} ≤ 10 kg/m²"]]
    y = t.bang(X, y - 11, [56, 54, 40, 168], H, 2, "3. BẬC CHỊU LỬA IV, CẤP S0")
    H = [["XẾP HÀNG, TẤM CHẮN NGANG", "CAO ĐỘ (m)", "GHI CHÚ"], ["Tấm chắn ngang đặc, thép", "; ".join("+" + f1(z) for z in KE["tam_chan"]), "Che kín toàn bộ mặt cắt ngang kệ kể cả khe giữa hai kệ; bước 3,0 và 4,5 m"], ["Đỉnh hàng dưới tấm chắn", "+2,5; +7,0", "Kiện hàng kể cả pallet cao không quá 1,00 m"], ["Đỉnh hàng cao nhất", f"+{f1(KE['cao_xep_hang'])}", f"Cách đỉnh mái {f1(NK['H_dinh'] - KE['cao_xep_hang'])} m"], ["Lối đi ngang, khoang 10", "0 đến +2,5", "Hai tấm chắn đi liên tục qua khoang này"]]
    t.bang(X, y - 11, [84, 54, 180], H, 2, "4. KỆ HÀNG")
    y = t.chu_thich(30, 198, 240, [("HK-TB", "Ranh vùng khói tính toán (nét khuất), viền lỗ quạt"), ("KC-THEP", "Tấm chắn ngang trong kệ (màu xanh dương), khung thép"), ("TN-CHU", "Giới hạn xếp hàng"), ("GT-BAI", "Lan can"), ("KC-GIANG", "Cung tròn bảo hiểm của thang")], 2, 6)
    t.ghi_chu(30, y - 8, "GHI CHÚ", ["1. Kho không dùng màn ngăn khói vì kệ hàng cản màn hạ xuống; chia vùng khói bằng tính toán và bật đồng thời toàn bộ quạt của hai vùng (D.7 QCVN 06:2022/BXD).", "2. Mái không có tấm lấy sáng, cửa trời; quạt đặt trên khung phụ quanh lỗ 1,4 x 1,4 m, tải truyền về xà mái, xem KC-07.", "3. Tấm chắn ngang, đầu phun trong giá đỡ: PC-11, PC-12, PC-14. Hút khói, cấp bù: PC-24, PC-25.", "4. Cột, xà, giằng thép không bọc: yêu cầu R 15, hệ số tiết diện Am/V không quá 250 1/m (2.5.3.3 QCVN 06:2022/BXD)."], 245, 2.1)
    t.luu()


Y1, Y2 = KE["y_dau"] + 9 * KE["buoc_khoang"], KE["y_dau"] + 10 * KE["buoc_khoang"]
TO = {"02": pc02, "05": pc05, "06": pc06, "07": pc07, "08": pc08}
if __name__ == "__main__":
    for k in (sys.argv[1:] or TO): TO[k]()
