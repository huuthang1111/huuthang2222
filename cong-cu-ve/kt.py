"""Bộ bản vẽ kiến trúc KT-00 đến KT-10."""
from ve import *; import nen, sys
HM = DA["hang_muc"]; B = "KIEN_TRUC"; NX, NK = HM["NX"], HM["NK"]; KE = NK["ke"]
DS = [("KT-00", "DANH MỤC BẢN VẼ, GHI CHÚ CHUNG, BẢNG QUY MÔ"), ("KT-01", "TỔNG MẶT BẰNG"), ("KT-02", "MẶT BẰNG NHÀ XƯỞNG"), ("KT-03", "MẶT ĐỨNG NHÀ XƯỞNG"), ("KT-04", "MẶT CẮT NHÀ XƯỞNG"), ("KT-05", "MẶT BẰNG NHÀ KHO, BỐ TRÍ KỆ HÀNG"), ("KT-06", "MẶT ĐỨNG NHÀ KHO"), ("KT-07", "MẶT CẮT NHÀ KHO"), ("KT-08", "CHI TIẾT KỆ HÀNG CAO TẦNG"), ("KT-09", "MẶT BẰNG MÁI NHÀ XƯỞNG, NHÀ KHO"), ("KT-10", "NHÀ PHỤ TRỢ: TRẠM BƠM, TRẠM ĐIỆN, NHÀ SẠC XE NÂNG, NHÀ BẢO VỆ"),
      ("KC-01", "GHI CHÚ KẾT CẤU, TẢI TRỌNG, KẾT QUẢ TÍNH KHUNG"), ("KC-02", "MẶT BẰNG MÓNG, CỘT NHÀ XƯỞNG"), ("KC-03", "MẶT BẰNG MÓNG, CỘT NHÀ KHO"), ("KC-04", "KHUNG NGANG NHÀ XƯỞNG"), ("KC-05", "KHUNG NGANG NHÀ KHO"), ("KC-06", "MẶT BẰNG XÀ GỒ, GIẰNG MÁI NHÀ XƯỞNG"), ("KC-07", "MẶT BẰNG XÀ GỒ, GIẰNG MÁI NHÀ KHO"), ("KC-08", "CHI TIẾT MÓNG, CHÂN CỘT, NÚT KHUNG"), ("KC-09", "KẾT CẤU BỂ NƯỚC NGẦM, NỀN KHO KỆ CAO TẦNG")]
TEN = dict(DS)
f0 = lambda v: f"{v:,.0f}".replace(",", " ")
f1 = lambda v, n=1: f"{v:,.{n}f}".replace(",", " ").replace(".", ",")
def cd(v): return ("±" if v == 0 else "+" if v > 0 else "-") + f"{abs(v):.3f}".replace(".", ",")
K = DA["khu_dat"]; Sxd = sum(h.get("S", 0) for h in HM.values())

def kt00():
    t = To(B, "KT-00", TEN["KT-00"]); g = t.g
    g.chu(388, 566, "HỒ SƠ THIẾT KẾ KIẾN TRÚC - KẾT CẤU", 6, "giua", dam=True); g.chu(388, 556, DA["ten"], 4, "giua", dam=True)
    t.bang(28, 540, [14, 24, 140], [["TT", "SỐ BẢN VẼ", "TÊN BẢN VẼ"], ["A. KIẾN TRÚC"]] + [[str(i + 1), a, b] for i, (a, b) in enumerate(DS[:11])] + [["B. KẾT CẤU"]] + [[str(i + 12), a, b] for i, (a, b) in enumerate(DS[11:])], 2.2, "DANH MỤC BẢN VẼ", can=["giua", "giua", "trai"])
    H = [["TT", "HẠNG MỤC", "KÍCH THƯỚC TRỤC (m)", "DIỆN TÍCH SÀN (m²)", "SỐ TẦNG", "CAO RÃNH THU / ĐỈNH MÁI (m)", "KHỐI TÍCH (m³)", "NHÓM NGUY HIỂM CHÁY", "HẠNG", "BẬC CHỊU LỬA / CẤP KẾT CẤU", "SỐ NGƯỜI CA ĐÔNG NHẤT"]]
    for i, (k, h) in enumerate(HM.items()):
        H.append([str(i + 1), h["ten"] + f" ({k})", f"{h['dai_x']} x {h['dai_y']}", f0(h["S"]) if "S" in h else "-", str(h.get("tang", 1)) if "S" in h else "-", f"{f1(h['H_ranh_thu'])} / {f1(h['H_dinh'])}" if "H_dinh" in h else (f1(h["H"]) if "H" in h else "-"), f0(h["V"]) if "V" in h else (f0(h["S"] * h["H"]) if "H" in h else "-"), h.get("nhom", "-"), h.get("hang", "-"), f"{h['bac']} / {h['cap']}" if "bac" in h else "-", str(h.get("nguoi", "-"))])
    y = t.bang(222, 540, [10, 92, 38, 34, 20, 48, 30, 38, 20, 48, 40 + 110 - 0], H, 2.1, "BẢNG QUY MÔ HẠNG MỤC", can=["giua", "trai"] + ["giua"] * 9) if False else t.bang(222, 540, [10, 110, 44, 40, 24, 58, 40, 46, 26, 60, 62], H, 2.2, "BẢNG QUY MÔ HẠNG MỤC", can=["giua", "trai"] + ["giua"] * 9)
    y = t.bang(222, y - 16, [150, 60], [["CHỈ TIÊU", "GIÁ TRỊ"], ["Diện tích khu đất", f0(K["dien_tich"]) + " m²"], ["Diện tích xây dựng (không kể bể ngầm)", f0(Sxd) + " m²"], ["Mật độ xây dựng", f1(Sxd / K["dien_tich"] * 100) + " %"], ["Diện tích đường, sân bãi", f0(sum((a[2] - a[0]) * (a[3] - a[1]) for a in DA["duong"])) + " m²"]], 2.2, "CHỈ TIÊU KHU ĐẤT", can=["trai", "phai"])
    t.ghi_chu(222, y - 14, "GHI CHÚ CHUNG", [
        "1. Cao độ ±0,000 là mặt nền hoàn thiện trong nhà, cao hơn mặt đường nội bộ 0,15 m.",
        "2. Khối tích tính theo kích thước ngoài, từ ±0,000 đến mặt mái trung bình: điểm A.1.2.2 QCVN 06:2022/BXD.",
        "3. Nhà xưởng: " + NX["cong_nghe"],
        "4. Nhà kho: " + NK["cong_nghe"],
        f"5. Kệ hàng: chiều cao xếp hàng lớn nhất {f1(KE['cao_xep_hang'])} m, {KE['so_muc']} mức, {f0(KE['so_pallet'])} vị trí pallet. Kho một tầng, bậc chịu lửa IV, cấp nguy hiểm cháy kết cấu S0: điểm A.1.3.10 QCVN 06:2022/BXD.",
        "6. Bao che, mái: tôn thép, lõi bông khoáng không cháy dày 50 mm; tường gạch dày 200 mm từ nền đến +1,200. Không có tấm lấy sáng, cửa trời trên mái.",
        "7. Đáy xà gồ nhà xưởng, nhà kho cách sàn từ 10 m trở lên, nhà có chữa cháy tự động toàn nhà: CHÚ THÍCH 2 Bảng 4 QCVN 06:2022/BXD.",
        "8. Cửa thoát nạn mở ra ngoài theo chiều thoát, không có ngưỡng, khóa mở được từ bên trong không cần chìa.",
        "9. Phần PCCC xem bộ bản vẽ PC."], 500)
    t.luu()

def kt01():
    t = To(B, "KT-01", TEN["KT-01"], ty_le="1:300"); v = t.nhin(28, 88, 716, 452, 300, -12, -9); nen.tong_mat_bang(v)
    for k, h in HM.items():
        cx, cy = h["x"] + h["dai_x"] / 2, h["y"] + h["dai_y"] / 2; lon = k in ("NX", "NK")
        if k == "BV": v.dan(cx, cy, 92, 15, h["ten"], 2); continue
        v.chu(cx, cy + (2.5 if lon else 1.2), h["ten"].split(" (")[0].upper() + (f"\nS = {f0(h['S'])} m²" + (f"; V = {f0(h['V'])} m³\nHạng {h['hang']}; bậc {h['bac']}; cấp {h['cap']}" if lon else "") if "S" in h else ""), 3.2 if lon else 1.8, "giua", dam=lon, w=150 if lon else h["dai_x"] / .3 - 4)
    # kích thước khoảng cách
    v.ktn([0, 9, 16, 20, 110, 114, 128, 132, 180, 184, 191, 195], -4.2, -.8); v.ktn([0, 195], -6.6, -.8)
    v.ktd([0, 22, 32, 36, 84, 88, 95, 101, 109, 124], -4, -.5); v.ktd([0, 124], -6.5, -.5)
    v.ktd([32, 36, 108, 112, 119, 124], 198.5, 191.5); v.ktn([110, 132], 60); v.ktn([24, 36, 38, 62, 68, 80, 90, 102], 113, 109.5); v.ktd([84, 101], 50)
    for x, y, g_, a in ((60, 26.5, 0, "ĐƯỜNG NỘI BỘ RỘNG 10 m"), (65, 91, 0, "ĐƯỜNG NỘI BỘ RỘNG 7 m"), (121, 50, 90, "ĐƯỜNG NỘI BỘ RỘNG 14 m"), (160, 115, 0, "ĐƯỜNG NỘI BỘ RỘNG 7 m"), (13, 70, 90, "ĐƯỜNG NỘI BỘ RỘNG 7 m"), (188, 75, 90, "ĐƯỜNG NỘI BỘ RỘNG 7 m")): v.chu(x, y, a, 2, "giua", goc=g_, mau=(.35, .35, .35))
    v.chu(120, 2.5, "CỔNG CHÍNH", 2.2, "giua", dam=True); v.chu(12.5, 2.5, "CỔNG PHỤ", 2, "giua", dam=True); v.chu(60, -8.3, "ĐƯỜNG GIAO THÔNG KHU CÔNG NGHIỆP", 2.5, "giua", dam=True)
    for x in range(20, 96, 8): v.tron(x, 15, 1.2, "KT-CAY")
    for x in range(132, 192, 8): v.tron(x, 15, 1.2, "KT-CAY")
    v.chu(55, 9, "CÂY XANH", 2, "giua", "KT-CAY"); v.chu(165, 9, "CÂY XANH", 2, "giua", "KT-CAY")
    t.g.mui([(735, 545), (735, 568)], "KH-KHUNG", 7); t.g.chu(735, 570, "BẮC", 3, "giua", dam=True)
    v.tieu_de("TỔNG MẶT BẰNG", x=330, y=80)
    t.bang(440, 82, [70, 50, 80, 50, 52], [["KHOẢNG CÁCH GIỮA CÁC NHÀ", "THIẾT KẾ (m)", "GIỚI HẠN NHỎ NHẤT (m), BẢNG E.2 QCVN 06", "RANH GIỚI GẦN NHẤT", "KHOẢNG CÁCH (m)"], ["Nhà xưởng - nhà kho", "22,0", "9", "Nhà xưởng - ranh phía Tây", "20,0"], ["Nhà xưởng - trạm bơm, trạm điện, nhà sạc", "17,0", "9", "Nhà kho - ranh phía Đông", "15,0"], ["Nhà kho - nhà sạc xe nâng", "30,0", "9", "Nhà kho - ranh phía Bắc", "16,0"]], 2, can=["trai", "giua", "giua", "trai", "giua"])
    t.ghi_chu(28, 74, None, ["Đường nội bộ: bê tông xi măng dày 220 mm, mép đường cách tường nhà 4,0 m, không có dây dẫn, mái che phía trên.", "Toạ độ gốc ở góc Tây - Nam khu đất. Ranh giới: nét chấm gạch màu tím."], 180)
    t.luu()

def kt02():
    t = To(B, "KT-02", TEN["KT-02"], "NHÀ XƯỞNG", "1:150"); v = t.nhin(30, 130, 715, 430, 150, -11.5, -9.5); nen.nx(v)
    v.chu(50, 36, "KHU LẮP RÁP, KIỂM TRA, ĐÓNG GÓI\nS = 4 104 m², hạng C3, 150 người/ca", 3, "giua", dam=True)
    for i, x in enumerate((20, 42, 64)):
        for y in (8, 14, 34 - 5, 40):
            v.chu_nhat(x, y, x + 18, y + 2, "KT-MANH"); v.chu(x + 9, y + .7, "Dây chuyền lắp ráp", 1.6, "giua", mau=(.4, .4, .4))
    v.chu_nhat(84, 5, 88.5, 20, "KT-KHUAT"); v.chu(86.2, 12.5, "Tập kết thành phẩm", 1.6, "giua", goc=90); v.chu_nhat(84, 28, 88.5, 40, "KT-KHUAT"); v.chu(86.2, 34, "Tập kết vật tư", 1.6, "giua", goc=90)
    n = 0; C = DA["cua"]["NX"]
    for loai, ma in (("TN", "D1"), ("CC", "D2")):
        for m, c, r, h in C[loai]:
            x, y = {"S": (c, -2.4), "N": (c, 50), "W": (-2.6, c), "E": (92.4, c)}[m]; v.chu(x, y, ma, 2, "giua", dam=True, mau=(0, .35, .5))
    v.duong([(36, -3), (36, -1.2)], "KT-TUONG"); v.chu(37, -2.6, "A", 3, dam=True); v.duong([(36, 49.2), (36, 51)], "KT-TUONG"); v.chu(37, 49.8, "A", 3, dam=True)
    v.tieu_de("MẶT BẰNG NHÀ XƯỞNG", y=120)
    t.bang(34, 104, [16, 90, 46, 24, 60], [["KÝ HIỆU", "LOẠI CỬA", "RỘNG x CAO (mm)", "SỐ LƯỢNG", "CÔNG DỤNG"], ["D1", "Cửa đi hai cánh thép đặc, tự đóng, cả hai cánh mở ra ngoài bằng thanh đẩy", "1 400 x 2 200", str(len(C["TN"])), "Lối ra thoát nạn"], ["D2", "Cửa cuốn thép chạy điện, có thiết bị mở tay", "5 000 x 5 000", str(len(C["CC"])), "Xuất nhập hàng"], ["D3", "Cửa đi một cánh tự đóng; EI 30 tại phòng điện, EI 15 tại các phòng khác", "1 000 x 2 200", "4", "Cửa phòng trong nhà"]], 2.1, can=["giua", "trai", "giua", "giua", "trai"])
    P = DA["NX_phong"]["khoi_phu"]["phong"]
    t.bang(300, 104, [90, 30, 26], [["PHÒNG", "DIỆN TÍCH (m²)", "HẠNG"]] + [[p[0], f1((p[3] - p[1]) * (p[4] - p[2])), p[5] or "-"] for p in P], 2.1, can=["trai", "giua", "giua"])
    t.ghi_chu(480, 100, "GHI CHÚ", ["Khối phòng phụ: tường gạch dày 200 mm, trần bê tông cốt thép tại +3,600; vách phòng kỹ thuật điện EI 45, các phòng khác EI 15.", "Cửa D2 tại trục 4 và 8 (x = 27,0; 63,0 m) có động cơ tự mở khi có cháy để cấp không khí bù, cấp từ hai nguồn điện.", "Lối đi chính trong xưởng rộng từ 3,0 m, kẻ vạch sơn."], 250)
    t.luu()

def _mat_dung(v, L, h1, h2, cua, mai_doc, truc, cot=(), nguoc=False):
    """Mặt đứng dài L. mai_doc: thấy mái dốc (đầu hồi) hay mặt dọc."""
    fx = (lambda x: L - x) if nguoc else (lambda x: x)
    if mai_doc: v.duong([(0, 0), (L, 0), (L, h1), (L / 2, h2), (0, h1)], "KT-TUONG", True)
    else: v.chu_nhat(0, 0, L, h1, "KT-TUONG"); v.duong([(0, h1), (0, h2), (L, h2), (L, h1)], "KT-MANH")
    v.duong([(0, 1.2), (L, 1.2)], "KT-NET"); n = int(L / 1.0)
    for i in range(1, n): x = i * L / n; top = h1 + (h2 - h1) * (1 - abs(x - L / 2) / (L / 2)) if mai_doc else h1; v.duong([(x, 1.2), (x, top)], "KT-MANH", net=.07, mau=(.7, .7, .7))
    for c, r, h, loai in cua:
        c = fx(c); v.to_cn(c - r / 2, 0, c + r / 2, h, "KT-CUA", (1, 1, 1)); v.chu_nhat(c - r / 2, 0, c + r / 2, h, "KT-CUA")
        if loai == "TN": v.duong([(c, 0), (c, h)], "KT-CUA")
        else: [v.duong([(c - r / 2, i * .5), (c + r / 2, i * .5)], "KT-CUA", net=.1) for i in range(1, int(h / .5))]
    u = v.tl / 1000
    for ten, x in truc: x = fx(x); v.duong([(x, -.3), (x, -6 * u)], "KT-TRUC"); v.truc(ten, x, -10 * u)
    v.duong([(-3, 0), (L + 3, 0)], "KT-TUONG")
    for h in (0, 1.2, h1, h2): v.cao_do(L + 2.5 + (0 if h != h1 else 2.2), h, cd(h))

def _thang(v, x, h):
    """Thang P1 rộng 0,7 m, lồng bảo hiểm từ +10."""
    for d in (-.35, .35): v.duong([(x + d, .8), (x + d, h + 1)], "KC-THEP", net=.25)
    for i in range(int((h - .8) / .35)): v.duong([(x - .35, .9 + i * .35), (x + .35, .9 + i * .35)], "KC-THEP", net=.1)

def mat_dung(so, hm, L1, L2, ten1, ten2, tl):
    H = HM[hm]; C = DA["cua"][hm]; t = To(B, so, TEN[so], H["ten"].upper() if hm == "NK" else "NHÀ XƯỞNG", f"1:{tl}"); h1, h2 = H["H_ranh_thu"], H["H_dinh"]
    def cua(m): return [(c, r, h, l) for l in ("TN", "CC") for mm, c, r, h in C[l] if mm == m]
    nx = hm == "NX"; tx = [(str(i + 1), 9 * i) for i in range(11)] if nx else list(zip("ABC", (0, 24, 48))); ty = list(zip("ABC", (0, 24, 48))) if nx else [(str(i + 1), 9 * i) for i in range(9)]
    o = []
    for i, (m, L, tr, hoi, ng, ten) in enumerate([("S", H["dai_x"], tx, not nx, False, "MẶT ĐỨNG PHÍA NAM"), ("N", H["dai_x"], tx, not nx, True, "MẶT ĐỨNG PHÍA BẮC"), ("W", H["dai_y"], ty, nx, True, "MẶT ĐỨNG PHÍA TÂY"), ("E", H["dai_y"], ty, nx, False, "MẶT ĐỨNG PHÍA ĐÔNG")]):
        w = (L + 14) * 1000 / tl; hh = (h2 + 6.5) * 1000 / tl; o.append((m, L, tr, hoi, ng, ten, w, hh))
    if nx: vt = [(40, 440), (40, 300), (40, 160), (380, 160)]
    else: vt = [(40, 400), (400, 400), (40, 180), (40 + 86 * 1000 / tl - 60, 180)] if False else [(36, 410), (380, 410), (36, 240), (36, 70)]
    for (m, L, tr, hoi, ng, ten, w, hh), (x, y) in zip(o, vt):
        v = t.nhin(x, y, w, hh, tl, -5, -3.6); _mat_dung(v, L, h1, h2, cua(m), hoi, tr, nguoc=ng)
        if (nx and m == "N") or (not nx and m == "W"): _thang(v, L - H["thang_mai"]["vi_tri"], h1)
        v.tieu_de(ten)
    t.ghi_chu(40 if nx else 500, 110 if nx else 200, "GHI CHÚ", ["Tường gạch dày 200 mm đến +1,200; phía trên là tấm tôn - bông khoáng - tôn dày 50 mm, vật liệu không cháy.", "Thang thép P1 hở ngoài nhà lên mái, rộng 0,7 m, lồng bảo hiểm từ cao độ +10,000, chiếu tới có lan can: điểm A.1.3.1, 6.11, 6.14 QCVN 06:2022/BXD.", "Vị trí cửa theo mặt bằng " + ("KT-02." if nx else "KT-05.")], 230)
    t.luu()

def _cat_ngang(v, hm, ke=False):
    import ket_cau as kc
    H = HM[hm]; h1, h2 = H["H_ranh_thu"], H["H_dinh"]; T = kc.TD[hm]; d = H["doc_mai"]
    def top(x): return h1 + d * min(x, 48 - x)
    for x in (0, 47.8): v.to_cn(x, 0, x + .2, 1.2, "KT-TUONG", (.5, .5, .5)); v.chu_nhat(x, 1.2, x + .2, h1, "KT-NET")
    hb = T["CB"]["h"]; hg = T["CG"]["h"]
    for a, b, t in ((.25, .25 + hb, h1 - .35), (47.75 - hb, 47.75, h1 - .35), (24 - hg / 2, 24 + hg / 2, h2 - .9)): v.chu_nhat(a, 0, b, t, "KC-THEP", net=.3)
    D = lambda x: T["XN"]["h"] if min(x, abs(x - 24), 48 - x) < 5.5 else T["XG"]["h"]
    xs = [.25, 5, 6.5, 17.5, 19, 24, 29, 30.5, 41.5, 43, 47.75]; duoi = [(x, top(x) - .35 - h) for x, h in zip(xs, [T["XN"]["h"]] * 2 + [T["XG"]["h"]] * 2 + [T["XN"]["h"]] * 3 + [T["XG"]["h"]] * 2 + [T["XN"]["h"]] * 2)]
    v.duong([(.25, h1 - .35), (24, h2 - .35), (47.75, h1 - .35)], "KC-THEP", net=.3); v.duong(duoi, "KC-THEP", net=.3)
    v.duong([(-.5, h1 - .03), (24, h2), (48.5, h1 - .03)], "KT-TUONG"); v.duong([(-.5, h1 - .1), (24, h2 - .07), (48.5, h1 - .1)], "KT-NET")
    for i in range(33): x = .5 + i * 47 / 32; v.chu_nhat(x - .04, top(x) - .32, x + .04, top(x) - .1, "KC-XAGO")
    v.duong([(-3, 0), (51, 0)], "KT-TUONG"); v.to_cn(0, -.25, 48, 0, "KT-MANH", (.85, .85, .85)); v.chu_nhat(0, -.25, 48, 0, "KT-NET"); v.duong([(-3, -.15), (0, -.15)], "KT-TUONG"); v.duong([(48, -.15), (51, -.15)], "KT-TUONG")
    return top

def kt04():
    t = To(B, "KT-04", TEN["KT-04"], "NHÀ XƯỞNG", "1:100; 1:200"); v = t.nhin(60, 340, 640, 200, 100, -8, -5); top = _cat_ngang(v, "NX")
    for ten, x in zip("ABC", (0, 24, 48)): v.duong([(x, -.3), (x, -3.3)], "KT-TRUC"); v.truc(ten, x, -3.7)
    v.ktn([0, 24, 48], -2.1, -.4); v.ktn([0, 48], -2.9, -.4)
    for h, dx in ((0, 0), (1.2, 0), (10.15, 0), (10.5, 1.7), (11.7, 0)): v.cao_do(50.6 + dx, h, cd(h))
    v.ktd([0, 10.15], -2, -.2); v.dan(12, top(12) - .2, 8, 13, "Mái tôn - bông khoáng 50 mm, dốc 5 %", 2); v.dan(13.5, 10.72, 17, 8.2, "Xà gồ Z 200x65x20x2,0; đáy xà gồ tại rãnh thu +10,150", 2); v.dan(.6, 6, 4, 6.5, "Cột biên I 700x250x8x14", 2); v.dan(24, 5, 27, 5.5, "Cột giữa I 400x300x8x14", 2)
    v.chu(36, 3, "KHU LẮP RÁP, KIỂM TRA, ĐÓNG GÓI", 2.5, "giua", dam=True); v.tieu_de("MẶT CẮT A-A", y=326)
    v = t.nhin(60, 130, 560, 130, 200, -8, -6); h1, h2 = 10.5, 11.7
    v.duong([(-3, 0), (93, 0)], "KT-TUONG"); v.chu_nhat(0, 0, .2, h2, "KT-NET"); v.chu_nhat(89.8, 0, 90, h2, "KT-NET"); v.duong([(-.4, h2), (90.4, h2)], "KT-TUONG"); v.duong([(0, h2 - .35), (90, h2 - .35)], "KC-XAGO"); v.to_cn(0, -.25, 90, 0, "KT-MANH", (.85, .85, .85))
    for i in range(11): x = min(max(9 * i, .35), 89.65); v.chu_nhat(x - .15, 0, x + .15, h2 - 1.1, "KC-THEP", net=.25); v.chu_nhat(x - .12, h2 - 1.1, x + .12, h2 - .35, "KC-THEP", net=.25); v.duong([(9 * i, -.3), (9 * i, -4)], "KT-TRUC"); v.truc(str(i + 1), 9 * i, -4.8)
    v.chu_nhat(.2, 0, 9, 3.6, "KT-NET"); v.to_cn(.2, 3.45, 9, 3.6, "KT-TUONG", (.5, .5, .5)); v.chu(4.6, 1.5, "Khối phòng phụ", 1.8, "giua")
    for a, b in ((9, 18), (72, 81)): v.duong([(a, .3), (b, 10.4)], "KC-GIANG"); v.duong([(b, .3), (a, 10.4)], "KC-GIANG")
    v.ktn([9 * i for i in range(11)], -2.2, -.4); v.ktn([0, 90], -3.4, -.4)
    for h in (0, 3.6, 11.7): v.cao_do(92.5, h, cd(h))
    v.tieu_de("MẶT CẮT DỌC QUA TRỤC B (ĐỈNH MÁI)", y=118); t.luu()

def kt05():
    t = To(B, "KT-05", TEN["KT-05"], "NHÀ KHO", "1:150"); v = t.nhin(28, 24, 420, 552, 150, -10.5, -9); nen.nk(v)
    v.chu(24, 9, "KHU XUẤT NHẬP, KIỂM ĐẾM\n(không lưu hàng qua ca)", 2.5, "giua", dam=True); v.chu(24, 69.5, "LỐI ĐI ĐẦU KỆ RỘNG 4,1 m", 2, "giua")
    for i, (a, b) in enumerate(KE["day_x"]): v.chu((a + b) / 2, 15.2, f"K{i + 1}", 2.2, "giua", dam=True, mau=(.55, .35, .1))
    for a, b in zip(KE["day_x"], KE["day_x"][1:]): v.chu((a[1] + b[0]) / 2, 30, "Lối đi xe nâng 3,3 m", 1.8, "giua", goc=90)
    v.chu(3.85, 42.0, "Lối đi ngang", 1.8, "giua"); ks = sorted({x for d in KE["day_x"] for x in d}); v.ktn([0] + ks + [48], 73.5, 72.3); v.ktd([0, KE["y_dau"], 40.7, 43.4, KE["y_cuoi"], 72], 50, 48.3)
    C = DA["cua"]["NK"]
    for loai, ma in (("TN", "D4"), ("CC", "D5")):
        for m, c, r, h in C[loai]:
            x, y = {"S": (c, -2.2), "N": (c, 74.5 + 1), "W": (-2.2, c - .4), "E": (49.9 - 1.0, c + 1.2)}[m]
            if m == "N": x, y = c + 2, 72.4
            v.chu(x, y, "D6" if m == "W" and loai == "CC" else ma, 2, "giua", dam=True, mau=(0, .35, .5))
    v.duong([(-3, 30), (-1.3, 30)], "KT-TUONG"); v.chu(-3, 30.5, "B", 3, dam=True); v.duong([(49, 30), (52, 30)], "KT-TUONG"); v.chu(51, 30.5, "B", 3, dam=True)
    v.tieu_de("MẶT BẰNG NHÀ KHO", x=590, y=560)
    y = t.bang(470, 540, [22, 62, 40, 24, 100], [["KÝ HIỆU", "DÃY KỆ", "RỘNG (m)", "SỐ KHOANG", "GHI CHÚ"]] + [[f"K{i + 1}", "Kệ đơn" if b - a < 2 else "Kệ đôi", f1(b - a), "19", "Khe giữa hai kệ 0,6 m, cột trục B nằm trong khe" if i == 4 else ("Khe giữa hai kệ 0,2 m" if b - a > 2 else "Sát tường bao")] for i, (a, b) in enumerate(KE["day_x"])], 2.1, can=["giua", "trai", "giua", "giua", "trai"], tieu_de="BẢNG DÃY KỆ")
    y = t.bang(470, y - 16, [148, 100], [["THÔNG SỐ KỆ HÀNG", "GIÁ TRỊ"], ["Chiều cao xếp hàng lớn nhất", "8,5 m"], ["Chiều cao kiện hàng kể cả pallet", "không quá 1,00 m"], ["Số mức pallet, bước mức", "6 mức, 1,5 m"], ["Chiều dài dãy kệ", "51,3 m (19 khoang x 2,7 m)"], ["Lối đi ngang qua kệ (khoang 10)", "rộng 2,7 m, cao thông thủy từ 2,5 m"], ["Số vị trí pallet", f0(KE["so_pallet"])], ["Khối lượng hàng kể cả pallet", f"{KE['kg_pallet']} kg/pallet"], ["Pallet", KE["pallet"]]], 2.1, can=["trai", "giua"])
    y = t.bang(470, y - 16, [22, 110, 50, 24, 42], [["KÝ HIỆU", "LOẠI CỬA", "RỘNG x CAO (mm)", "SỐ LƯỢNG", "CÔNG DỤNG"], ["D4", "Cửa đi hai cánh thép đặc, tự đóng, cả hai cánh mở ra ngoài bằng thanh đẩy", "1 200 x 2 200", str(len(C["TN"])), "Lối ra thoát nạn"], ["D5", "Cửa cuốn thép chạy điện, có thiết bị mở tay", "3 500 x 4 000", "4", "Xuất nhập hàng"], ["D6", "Cửa cuốn thép chạy điện, có thiết bị mở tay", "4 000 x 4 500", "1", "Nối nhà xưởng"]], 2.1, can=["giua", "trai", "giua", "giua", "trai"])
    t.ghi_chu(470, y - 14, "GHI CHÚ", ["1. Kho một tầng, chứa hàng hạng C trên giá đỡ cao trên 5,5 m: điểm A.1.3.10 QCVN 06:2022/BXD.", "2. Trong kho không có phòng làm việc thường xuyên, không sạc xe nâng, không đóng gói lại hàng.", "3. Ô nền xanh nhạt là khoang để trống làm lối đi ngang, có biển báo cấm để hàng.", "4. Kiện hàng kể cả pallet cao không quá 1,00 m; đỉnh hàng cao nhất +8,500, sơn vạch trên trụ kệ.", "5. Cửa D6 và hai cửa D5 tại x = 18,0; 30,0 m có động cơ tự mở khi có cháy để cấp không khí bù, cấp từ hai nguồn điện."], 250)
    t.luu()

def _ke_cat(v, a, b, nhan=False):
    doi = b - a > 2
    for p, q in ([(a, a + 1.1), (b - 1.1, b)] if doi else [(a, b)]):
        for x in (p, q - .1): v.chu_nhat(x, 0, x + .1, 8.6, "KT-KE")
        for i in range(6):
            z = i * 1.5
            if i: v.chu_nhat(p, z - .12, q, z, "KT-KE")
            v.to_cn(p + .05, z + .01, q - .05, z + .15, "KT-KE", (.8, .65, .45)); v.chu_nhat(p + .05, z + .15, q - .05, z + 1, "KT-KE", net=.1)
    for z in KE["tam_chan"]: v.to_cn(a - .02, z - .015, b + .02, z + .015, "KC-THEP", (.1, .3, .8))

def kt07():
    t = To(B, "KT-07", TEN["KT-07"], "NHÀ KHO", "1:100; 1:150"); v = t.nhin(60, 330, 640, 225, 100, -8, -5); top = _cat_ngang(v, "NK")
    for a, b in KE["day_x"]: _ke_cat(v, a, b)
    for ten, x in zip("ABC", (0, 24, 48)): v.duong([(x, -.3), (x, -3.3)], "KT-TRUC"); v.truc(ten, x, -3.7)
    v.ktn([0, 24, 48], -2.1, -.4); v.ktn([0] + sorted({x for d in KE["day_x"] for x in d}) + [48], -1.2, -.35); v.ktn([0, 48], -2.9, -.4)
    for h, dx in ((0, 0), (3.0, 0), (7.5, 0), (8.5, 1.8), (11.65, 0), (12.0, 1.8), (14.4, 0)): v.cao_do(50.6 + dx, h, cd(h))
    v.duong([(.3, 8.5), (47.7, 8.5)], "KT-KT", kieu="KHUAT", mau=(.8, 0, 0)); v.ktd([0, 3, 7.5, 8.5, 11.65], -2, -.2); v.dan(7.9, 3, 9.2, 4.2, "Tấm chắn ngang", 1.8, mau=(.1, .3, .8)); v.dan(12, 8.5, 9, 10, "Giới hạn xếp hàng +8,500", 2, mau=(.8, 0, 0)); v.dan(33, top(33) - .05, 37, 14.5, "Mái tôn - bông khoáng 50 mm, dốc 10 %", 2); v.dan(13, top(13) - .2, 2, 14.6, "Xà gồ Z 200x65x20x2,0; đáy xà gồ tại rãnh thu +11,650", 2)
    v.tieu_de("MẶT CẮT B-B", y=316)
    v = t.nhin(60, 90, 600, 155, 150, -8, -6); L = 72; z2 = 14.4
    v.duong([(-3, 0), (75, 0)], "KT-TUONG"); v.chu_nhat(0, 0, .2, z2, "KT-NET"); v.chu_nhat(71.8, 0, 72, z2, "KT-NET"); v.duong([(-.4, z2), (72.4, z2)], "KT-TUONG"); v.to_cn(0, -.25, 72, 0, "KT-MANH", (.85, .85, .85))
    for i in range(9): x = min(max(9 * i, .35), 71.65); v.chu_nhat(x - .15, 0, x + .15, z2 - 1.2, "KC-THEP", net=.25); v.chu_nhat(x - .12, z2 - 1.2, x + .12, z2 - .35, "KC-THEP", net=.25); v.duong([(9 * i, -.3), (9 * i, -4)], "KT-TRUC"); v.truc(str(i + 1), 9 * i, -4.6)
    y0 = KE["y_dau"]
    for i in range(20): v.duong([(y0 + 2.7 * i, 0), (y0 + 2.7 * i, 8.6)], "KT-KE")
    for z in range(6): zz = z * 1.5; [v.chu_nhat(y0 + 2.7 * i + .15 + j * 1.25, zz, y0 + 2.7 * i + .15 + j * 1.25 + 1.15, zz + 1, "KT-KE", net=.1) for i in range(19) for j in (0, 1) if not (i == 9 and z < 2)]; z and v.duong([(y0, zz), (y0 + 51.3, zz)], "KT-KE")
    [v.to_cn(y0, z - .03, y0 + 51.3, z + .03, "KC-THEP", (.1, .3, .8)) for z in KE["tam_chan"]]; v.to_cn(y0 + 24.35, .05, y0 + 26.95, 2.85, "KT-KE", (.88, .96, .88)); v.chu(y0 + 25.65, 1.3, "Lối đi\nngang", 1.6, "giua"); v.chu(8, 4, "KHU XUẤT NHẬP", 2, "giua")
    v.ktn([0, y0, y0 + 24.3, y0 + 27, y0 + 51.3, 72], -1.3, -.35); v.ktn([9 * i for i in range(9)], -2.4, -.35); v.ktn([0, 72], -3.4, -.35)
    for h in (0, 3, 7.5, 8.5, 14.4): v.cao_do(74.5 + (2.6 if h == 8.5 else 0), h, cd(h))
    v.tieu_de("MẶT CẮT DỌC QUA DÃY KỆ", y=76); t.luu()

def kt08():
    t = To(B, "KT-08", TEN["KT-08"], "NHÀ KHO", "1:50"); v = t.nhin(50, 300, 260, 250, 50, -2, -1.8)
    v.duong([(-1.5, 0), (10, 0)], "KT-TUONG")
    for i in range(4): v.chu_nhat(i * 2.7 - .05, 0, i * 2.7 + .05, 8.6, "KT-KE")
    for z in range(6):
        zz = z * 1.5
        for i in range(3):
            if z: v.chu_nhat(i * 2.7 + .05, zz - .12, i * 2.7 + 2.65, zz, "KT-KE")
            for j in (0, 1):
                x = i * 2.7 + .12 + j * 1.25; z0 = zz; v.chu_nhat(x, z0, x + 1.2, z0 + .15, "KT-KE"); v.chu_nhat(x + .03, z0 + .15, x + 1.17, z0 + 1, "KT-MANH"); v.duong([(x + .03, z0 + .15), (x + 1.17, z0 + 1)], "KT-MANH", net=.08)
    for z in KE["tam_chan"]: v.to_cn(-.05, z - .02, 8.15, z + .02, "KC-THEP", (.1, .3, .8))
    v.ktn([0, 2.7, 5.4, 8.1], -.8, -.1); v.ktd([0, 1.5, 3, 4.5, 6, 7.5, 8.5], -.9, -.1); v.ktd([0, 8.5], -1.5, -.1)
    v.dan(8.1, 3, 8.6, 3.9, "Tấm chắn ngang\n+3,000", 2); v.dan(8.1, 7.5, 8.6, 8.2, "Tấm chắn ngang\n+7,500", 2); v.tieu_de("MẶT TRƯỚC KỆ (3 KHOANG ĐIỂN HÌNH)", y=288)
    v = t.nhin(330, 300, 130, 250, 50, -2, -1.8); v.duong([(-1.5, 0), (4, 0)], "KT-TUONG"); _ke_cat(v, 0, 2.4)
    v.ktn([0, 1.1, 1.3, 2.4], -.8, -.1); v.ktd([0, 3, 7.5, 8.5], 3.2, 2.5); v.tieu_de("MẶT BÊN KỆ ĐÔI", y=288)
    v = t.nhin(480, 300, 140, 250, 50, -2, -1.8); v.duong([(-1.5, 0), (4.5, 0)], "KT-TUONG"); _ke_cat(v, 0, 2.8); v.chu_nhat(1.15, 0, 1.65, 11, "KC-THEP")
    v.ktn([0, 1.1, 1.7, 2.8], -.8, -.1); v.dan(1.4, 9.6, 2.3, 10.2, "Cột trục B", 2); v.tieu_de("KỆ ĐÔI K5 TẠI TRỤC B", y=288)
    v = t.nhin(50, 120, 260, 110, 50, -2, -1.8)
    for p in (0, 1.3): 
        v.chu_nhat(0, p, 8.1, p + 1.1, "KT-KE")
        for i in range(4): v.to_cn(i * 2.7 - .05, p, i * 2.7 + .05, p + .1, "KT-KE"); v.to_cn(i * 2.7 - .05, p + 1, i * 2.7 + .05, p + 1.1, "KT-KE")
        for i in range(3):
            for j in (0, 1): v.chu_nhat(i * 2.7 + .12 + j * 1.25, p + .05, i * 2.7 + 1.32 + j * 1.25, p + 1.05, "KT-MANH")
    v.ktn([0, 2.7, 5.4, 8.1], -.8, -.1); v.ktd([0, 1.1, 1.3, 2.4], -.9, -.1); v.tieu_de("MẶT BẰNG KỆ ĐÔI", y=108)
    t.ghi_chu(335, 255, "GHI CHÚ", ["1. Kệ thép lắp ghép, vật liệu không cháy, neo vào nền bê tông, giằng hai phương theo thiết kế của đơn vị chế tạo.", "2. Tấm chắn ngang đặc bằng thép tấm dày 0,8 mm tại +3,000 và +7,500, che kín toàn bộ mặt cắt ngang kệ kể cả khe giữa hai kệ ghép đôi; chỗ xuyên trụ kệ, cột trục B chèn thép tấm hở không quá 10 mm.", "3. Kiện hàng kể cả pallet cao không quá 1,00 m. Đỉnh hàng ngay dưới tấm chắn: +2,500 và +7,000; đỉnh hàng cao nhất +8,500. Khoảng hở dưới tấm chắn là chỗ đặt đầu phun trong giá.", "4. Tấm chắn đặt trên mặt dầm kệ mức +3,000 và +7,500, có thanh đỡ bước không quá 0,9 m; pallet đặt trên tấm chắn.", "5. Khoang 10 của mọi dãy không có mức 1 và mức 2, chừa lối đi ngang rộng 2,7 m, cao thông thủy từ 2,5 m; hai tấm chắn đi liên tục qua khoang này."], 380, 2.3)
    t.luu()

def kt09():
    t = To(B, "KT-09", TEN["KT-09"], ty_le="1:250")
    def mai(v, W, H, doc_x, d):
        v.chu_nhat(-.5, -.5, W + .5, H + .5, "KT-TUONG")
        if doc_x: v.duong([(W / 2, -.5), (W / 2, H + .5)], "KT-TUONG"); [v.mui([(W / 2 + s * 4, H * k), (W / 2 + s * 14, H * k)], "KT-NET") or v.chu(W / 2 + s * 9, H * k + .6, f"i = {d} %", 2.2, "giua") for s in (-1, 1) for k in (.25, .78)]
        else: v.duong([(-.5, H / 2), (W + .5, H / 2)], "KT-TUONG"); [v.mui([(W * k, H / 2 + s * 4), (W * k, H / 2 + s * 14)], "KT-NET") or v.chu(W * k + .7, H / 2 + s * 9, f"i = {d} %", 2.2) for s in (-1, 1) for k in (.25, .75)]
    v = t.nhin(26, 200, 425, 262, 250, -10.5, -9.5); nen.luoi(v, nen.NX_X, nen.NX_Y, [str(i + 1) for i in range(11)], "ABC"); mai(v, 90, 48, False, 5)
    v.chu(36, 25, "Đỉnh mái +11,700", 2.2); v.chu(50, 1, "Máng xối +10,500", 2.2, "giua"); v.chu(50, 45.8, "Máng xối +10,500", 2.2, "giua"); v.chu_nhat(85.6, 48.5, 86.4, 49.3, "KC-THEP"); v.dan(86, 48.9, 80, 43.5, "Thang thép P1 lên mái", 2); v.tieu_de("MẶT BẰNG MÁI NHÀ XƯỞNG", y=190)
    v = t.nhin(470, 200, 262, 355, 250, -10.5, -9.5); nen.luoi(v, nen.NK_X, nen.NK_Y, "ABC", [str(i + 1) for i in range(9)]); mai(v, 48, 72, True, 10)
    v.chu(23.3, 30, "Đỉnh mái +14,400", 2.2, goc=90); v.chu(1.5, 40, "Máng xối +12,000", 2, goc=90, can="giua"); v.chu(47.3, 40, "Máng xối +12,000", 2, goc=90, can="giua"); v.chu_nhat(-1.3, 59.6, -.5, 60.4, "KC-THEP"); v.dan(-.9, 60, 4, 62.5, "Thang thép P1 lên mái", 2); v.tieu_de("MẶT BẰNG MÁI NHÀ KHO", y=190)
    t.ghi_chu(40, 160, "GHI CHÚ", ["1. Chiều cao đến diềm mái của hai nhà từ 10 m; diện tích mái mỗi nhà dưới 40 000 m², mỗi nhà có một lối lên mái bằng thang thép hở ngoài nhà: điểm A.1.3.1 QCVN 06:2022/BXD.", "2. Mái không có tấm lấy sáng, nóc gió, cửa trời.", "3. Vị trí thiết bị hút khói trên mái xem bộ bản vẽ PC.", "4. Lối đi trên mái tới thiết bị bằng tấm sàn lưới thép rộng 0,6 m, có dây neo an toàn."], 380, 2.4)
    t.luu()

def kt10():
    t = To(B, "KT-10", TEN["KT-10"], "NHÀ PHỤ TRỢ", "1:100"); D = .22
    def nha(v, W, H, ten, cua, trong=()):
        v.chu_nhat(0, 0, W, H, "KT-TUONG", net=.4); v.chu_nhat(D, D, W - D, H - D, "KT-TUONG", net=.3); [v.gach(p, "KT-MANH", 1.5) for p in ([(0, 0), (W, 0), (W, D), (0, D)], [(0, H - D), (W, H - D), (W, H), (0, H)], [(0, D), (D, D), (D, H - D), (0, H - D)], [(W - D, D), (W, D), (W, H - D), (W - D, H - D)])]
        for m, c, r, nh in cua:
            if m == "S": q = (c - r / 2, -.02, c + r / 2, D + .02)
            elif m == "N": q = (c - r / 2, H - D - .02, c + r / 2, H + .02)
            elif m == "E": q = (W - D - .02, c - r / 2, W + .02, c + r / 2)
            else: q = (-.02, c - r / 2, D + .02, c + r / 2)
            v.to_cn(*q, "KT-CUA", (1, 1, 1)); v.chu_nhat(*q, "KT-CUA")
            if nh.startswith("Đ"):
                if m == "S": v.cung(c - r / 2, 0, r, 270, 360, "KT-CUA"); v.duong([(c - r / 2, 0), (c - r / 2, -r)], "KT-CUA")
                if m == "N": v.cung(c - r / 2, H, r, 0, 90, "KT-CUA"); v.duong([(c - r / 2, H), (c - r / 2, H + r)], "KT-CUA")
                if m == "E": v.cung(W, c - r / 2, r, 0, 90, "KT-CUA"); v.duong([(W, c - r / 2), (W + r, c - r / 2)], "KT-CUA")
                if m == "W": v.cung(0, c - r / 2, r, 90, 180, "KT-CUA"); v.duong([(0, c - r / 2), (-r, c - r / 2)], "KT-CUA")
        v.ktn([0, W], -2.3, -.1); v.ktd([0, H], -1.8, -.1)
    v = t.nhin(40, 400, 160, 140, 100, -2.8, -3.2); nha(v, 12, 8, "", [("S", 2, 1.6, "Đ1"), ("S", 9, 1.2, "S"), ("N", 6, 1.2, "S")]); v.duong([(3, D), (3, 8 - D)], "KT-NET"); v.chu(1.6, 5, "Sàn tủ điện\n±0,000", 1.8, "giua"); [v.duong([(3 + .28 * i, 3.6), (3 + .28 * i, 4.5)], "KT-MANH") for i in range(9)]; v.chu(7.6, 5.6, "GIAN MÁY BƠM CHỮA CHÁY\nsàn -2,500", 2.5, "giua", dam=True); v.tieu_de("TRẠM BƠM CHỮA CHÁY (TB)", y=392)
    v = t.nhin(220, 400, 160, 140, 100, -2.8, -3.2); nha(v, 12, 8, "", [("S", 2.5, 1.6, "Đ1"), ("S", 9, 1.6, "Đ1"), ("N", 2.5, 1.2, "S"), ("N", 9, 2.4, "S")]); v.to_cn(5.4, D, 5.62, 8 - D, "KT-TUONG", (.5, .5, .5)); v.chu(2.8, 4, "PHÒNG TỦ ĐIỆN\nHẠ THẾ", 2.2, "giua", dam=True); v.chu(8.8, 4, "PHÒNG MÁY PHÁT\nĐIỆN DIESEL", 2.2, "giua", dam=True); v.ktn([0, 5.5, 12], -1.6, -.1); v.tieu_de("TRẠM ĐIỆN, MÁY PHÁT (ND)", y=392)
    v = t.nhin(400, 400, 160, 140, 100, -2.8, -3.2); v.chu_nhat(0, 0, 12, 7, "KT-KHUAT"); [v.to_cn(x - .1, y - .1, x + .1, y + .1, "KT-COT") for x in (.2, 6, 11.8) for y in (.2, 6.8)]; v.chu(6, 3.5, "NHÀ SẠC XE NÂNG ĐIỆN\nmái che, hở bốn phía, S = 84 m²", 2.2, "giua", dam=True); v.ktn([0, 6, 12], -1.8, -.1); v.ktd([0, 7], -1.8, -.1); v.tieu_de("NHÀ SẠC XE NÂNG (NS)", y=392)
    v = t.nhin(590, 400, 130, 140, 100, -2.8, -3.2); nha(v, 6, 5, "", [("E", 2.5, 1, "Đ2"), ("S", 3, 1.5, "S"), ("W", 2.5, 1.2, "S")]); v.chu(3, 2.5, "PHÒNG TRỰC ĐIỀU KHIỂN\nCHỐNG CHÁY, BẢO VỆ\nS = 30 m²", 2, "giua", dam=True); v.tieu_de("NHÀ BẢO VỆ (BV)", y=392)
    # cắt trạm bơm - bể
    v = t.nhin(40, 120, 500, 200, 100, -2, -7); v.duong([(-2, -.15), (0, -.15)], "KT-TUONG"); v.duong([(12, -.15), (48, -.15)], "KT-TUONG"); v.chu_nhat(0, -2.5, 12, 4.5, "KT-NET"); W = (.55, .55, .55)
    [v.to_cn(x, 0, x + D, 4.2, "KT-TUONG", W) for x in (0, 12 - D)]; [v.to_cn(x, -2.5, x + .25, 0, "KC-BT", W) for x in (0, 11.75)]; v.to_cn(-.4, 4.2, 12.4, 4.5, "KT-TUONG", W); v.to_cn(-.2, -2.8, 12.2, -2.5, "KC-BT", W); v.to_cn(0, -.15, 3, 0, "KC-BT", W)
    v.chu_nhat(10.6, -3.3, 11.4, -2.5, "KC-BT"); v.chu(8.6, -3.25, "Hố thu", 1.8); v.duong([(3, 0), (3, 1)], "KC-THEP", net=.25); v.duong([(0.3, 1), (3, 1)], "KC-THEP", net=.25); v.duong([(3, 0), (5.2, -2.5)], "KC-THEP"); v.duong([(3, 1), (5.2, -1.5)], "KC-THEP", net=.2)
    x0 = 14; v.to_cn(x0 - .3, -4.85, x0 + 24.3, -4.5, "KC-BT", (.6, .6, .6)); v.to_cn(x0, -.45, x0 + 24, -.2, "KC-BT", (.6, .6, .6)); [v.to_cn(x, -4.5, x + .3, -.45, "KC-BT", (.6, .6, .6)) for x in (x0, x0 + 11.85, x0 + 23.7)]
    for p, q in ((x0 + .3, x0 + 11.85), (x0 + 12.15, x0 + 23.7)): v.to_cn(p, -4.25, q, -.95, "CC-NGAM", (.85, .93, 1)); v.to_cn(p, -4.5, q, -4.25, "CC-NGAM", (.93, .96, 1))
    v.duong([(x0 + .3, -.95), (x0 + 23.7, -.95)], "CC-NGAM"); v.duong([(x0 + .3, -4.25), (x0 + 23.7, -4.25)], "CC-NGAM"); v.chu(x0 + 6, -2.6, "NGĂN 1", 2.5, "giua", dam=True); v.chu(x0 + 18, -2.6, "NGĂN 2", 2.5, "giua", dam=True); v.chu(7.5, 2, "GIAN MÁY BƠM", 2.5, "giua", dam=True); v.chu(1.5, 1.6, "Sàn tủ điện", 1.8, "giua")
    for h, xx in ((0, 40), (4.5, 40), (-.95, 40), (-4.25, 40), (-4.5, 43), (-2.5, 12.15)): v.cao_do(xx, h, cd(h))
    v.ktn([0, 12, 14, 26, 38], -5.8, -5.1); v.tieu_de("MẶT CẮT TRẠM BƠM - BỂ NƯỚC NGẦM", y=110)
    t.ghi_chu(560, 320, "GHI CHÚ", ["1. Trạm bơm, trạm điện, nhà bảo vệ: khung, sàn mái bê tông cốt thép, tường gạch dày 220 mm; bậc chịu lửa II.", "2. Nhà trạm bơm nằm riêng, có cửa ra thẳng bên ngoài; sàn đặt bơm -2,500 thấp hơn mực nước đầy của bể, thang thép rộng 0,9 m, hố thu có bơm thoát nước.", "3. Phòng máy phát ngăn với phòng tủ điện bằng tường gạch 220 mm (EI 45 trở lên) không có lỗ cửa; cửa hai phòng EI 30 mở thẳng ra ngoài; ngưỡng chặn dầu cao 150 mm; chỗ xuyên cáp chèn bịt kín bằng vật liệu có giới hạn chịu lửa bằng giới hạn của tường.", "4. Bể ngầm bê tông cốt thép hai ngăn, mỗi ngăn có nắp thăm 0,8 x 0,8 m, thang thép, ống thông hơi, ống tràn. Mực nước cao nhất -0,950, thấp nhất -4,250; dung tích hữu ích hai ngăn 715 m³.", "5. Nhà sạc xe nâng cách nhà kho 30 m, cách nhà xưởng 17 m; chỉ sạc xe pin lithium sắt phốt phát, không sạc ắc quy axit - chì."], 185, 2.3)
    t.luu()
if __name__ == "__main__":
    kt00(); kt01(); kt02(); mat_dung("KT-03", "NX", 0, 0, "", "", 200); kt04(); kt05(); mat_dung("KT-06", "NK", 0, 0, "", "", 200); kt07(); kt08(); kt09(); kt10()
