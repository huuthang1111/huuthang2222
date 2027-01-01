"""Bộ bản vẽ kết cấu KC-01 đến KC-09. Số liệu nội lực lấy từ ket_cau.py."""
from ve import *; import nen, ket_cau as kc
from kt import TEN, _cat_ngang, _ke_cat, cd, f0, f1, HM, KE
B = "KET_CAU"; KQ = kc.KQ
MONG = {"NX": {"M1": (2.8, 4.0, "móng cột biên"), "M2": (2.8, 2.8, "móng cột giữa")}, "NK": {"M3": (3.0, 4.4, "móng cột biên"), "M4": (3.0, 3.0, "móng cột giữa")}}

def kc01():
    t = To(B, "KC-01", TEN["KC-01"])
    y = t.ghi_chu(30, 560, "GHI CHÚ CHUNG", [
        "**1. Tiêu chuẩn: TCVN 2737:2023 Tải trọng và tác động; TCVN 5575:2024 Thiết kế kết cấu thép; TCVN 5574:2018 Kết cấu bê tông và bê tông cốt thép; TCVN 9362:2012 Nền nhà và công trình; TCVN 9386-1:2025, TCVN 9386-5:2025 Thiết kế kết cấu chịu động đất.",
        "2. Vật liệu: thép khung chính mác có giới hạn chảy từ 355 MPa; xà gồ thép mạ kẽm thành mỏng giới hạn chảy từ 450 MPa; bu lông liên kết khung cấp bền 8.8; bu lông neo cấp bền 5.6.",
        "3. Bê tông móng, nền kho B25 (M350); bể nước B30, cấp chống thấm B8; bê tông lót B7,5. Cốt thép CB300-T (D ≤ 10), CB400-V (D > 10).",
        "4. Kích thước móng ứng với sức chịu tải tính toán của đất nền từ 150 kPa tại cao độ đáy móng -1,650. Khi báo cáo khảo sát địa chất cho giá trị khác thì tính lại móng.",
        "5. Kết cấu kệ hàng do đơn vị chế tạo kệ tính riêng, truyền tải xuống nền theo bản vẽ KC-09.",
        "**6. Chịu lửa: nhà bậc IV, cấu kiện chịu lực chính yêu cầu R 15 (Bảng 4 QCVN 06:2022/BXD). Kết cấu thép không bọc bảo vệ khi hệ số tiết diện Am/V không lớn hơn 250 1/m (mục 2.6 QCVN 06:2022/BXD). Giá trị từng tiết diện ở bảng bên."], 335, 2.3)
    y = t.bang(30, y - 14, [150, 60, 60, 60], [["TẢI TRỌNG TIÊU CHUẨN", "NHÀ XƯỞNG", "NHÀ KHO", "HỆ SỐ ĐỘ TIN CẬY"], ["Tĩnh tải mái, xà gồ, ống chữa cháy, máng điện (kPa)", "0,35", "0,35", "1,1 (0,9)"], ["Trọng lượng bản thân khung", "theo tiết diện", "theo tiết diện", "1,1 (0,9)"], ["Hoạt tải sửa chữa mái (kPa)", "0,30", "0,30", "1,3"], ["Áp lực gió cơ sở vùng II, W₀ (kPa)", "0,95", "0,95", "2,1"], ["Áp lực gió tính ở cao độ mái, chưa kể hệ số khí động (kPa)", f1(KQ["NX"]["w"], 3), f1(KQ["NK"]["w"], 3), ""], ["Hệ số khí động: tường đón gió / khuất gió", "+0,8 / -0,5", "+0,8 / -0,5", ""], ["Hệ số khí động: mái phía đón gió / khuất gió", "-0,8 / -0,5", "-0,8 / -0,5", ""]], 2.1, "TẢI TRỌNG", can=["trai", "giua", "giua", "giua"])
    y = t.bang(30, y - 16, [90, 60, 60, 60, 60], [["CHUYỂN VỊ (mm)", "NHÀ XƯỞNG", "GIỚI HẠN", "NHÀ KHO", "GIỚI HẠN"], ["Chuyển vị ngang đỉnh cột do gió tiêu chuẩn", f1(KQ["NX"]["chuyen_vi"]), f1(KQ["NX"]["gioi_han_cv"]) + " (h/150)", f1(KQ["NK"]["chuyen_vi"]), f1(KQ["NK"]["gioi_han_cv"]) + " (h/150)"], ["Độ võng xà mái", f1(KQ["NX"]["vong"]), "96,0 (L/250)", f1(KQ["NK"]["vong"]), "96,0 (L/250)"]], 2.1, "KIỂM TRA TRẠNG THÁI GIỚI HẠN 2", can=["trai"] + ["giua"] * 4)
    H = [["CẤU KIỆN", "TIẾT DIỆN", "TỔ HỢP", "N (kN)", "M (kNm)", "V (kN)", "λ", "φ", "TỶ SỐ ỨNG SUẤT / CƯỜNG ĐỘ ≤ 1", "Am/V (1/m) ≤ 250"]]
    for hm, n in (("NX", "NHÀ XƯỞNG"), ("NK", "NHÀ KHO")):
        H.append([n]); H += [[kc.TEN[c], r["ten"].replace("I", "I "), r["to_hop"], f1(r["N"]), f1(r["M"]), f1(r["V"]), str(r["lam"]), f1(r["phi"], 2), f1(r["ty_so"], 2), str(r["AmV"])] for c, r in KQ[hm]["td"].items()]
    y = t.bang(385, 548, [58, 44, 54, 26, 28, 26, 16, 18, 54, 42], H, 2.1, "NỘI LỰC, KIỂM TRA TIẾT DIỆN KHUNG", can=["trai"] + ["giua"] * 9)
    H = [["TỔ HỢP", "CHÂN CỘT TRỤC BIÊN 1: N / V (kN)", "CHÂN CỘT TRỤC BIÊN 2: N / V (kN)", "CHÂN CỘT GIỮA: N / V (kN)"]]
    for hm, n in (("NX", "NHÀ XƯỞNG"), ("NK", "NHÀ KHO")):
        H.append([n]); H += [[a] + [f"{f1(b[k][0])} / {f1(abs(b[k][1]))}" for k in ("bien", "bien2", "giua")] for a, b in KQ[hm]["phan_luc"].items()]
    y = t.bang(385, y - 16, [90, 92, 92, 92], H, 2.1, "PHẢN LỰC CHÂN CỘT (N > 0: NÉN)", can=["trai"] + ["giua"] * 3)
    t.bang(385, y - 16, [70, 60, 70, 166], [["CẤU KIỆN PHỤ", "TIẾT DIỆN", "Am/V (1/m)", "YÊU CẦU CHỊU LỬA"], ["Giằng mái, giằng cột", "thép tròn D25", "160", "R 15, không bọc bảo vệ"], ["Thanh chống dọc", "ống D140x5", "200", "R 15, không bọc bảo vệ"], ["Xà gồ", "Z 200x65x20x2,0", "-", "Không quy định: CHÚ THÍCH 2 Bảng 4; đáy xà gồ từ +10,150 (xưởng), +11,650 (kho), phụ tải treo không quá 10 kg/m²"]], 2.1, can=["trai", "giua", "giua", "trai"])
    t.ghi_chu(385, 150, None, ["Sơ đồ tính: khung phẳng ba cột, chân cột khớp, nút khung biên cứng, bước khung 9,0 m, nhịp 2 x 24,0 m. Mô men và lực dọc lấy tổ hợp bất lợi nhất cho từng nhóm tiết diện.", "Ống chữa cháy DN100 trở lên treo vào xà mái, không treo vào xà gồ."], 360, 2.2)
    t.luu()

def mong(so, hm):
    nx = hm == "NX"; t = To(B, so, TEN[so], "NHÀ XƯỞNG" if nx else "NHÀ KHO", "1:150"); v = t.nhin(*((30, 130, 715, 430, 150, -11.5, -9.5) if nx else (28, 24, 420, 552, 150, -10.5, -9)))
    X, Y = (nen.NX_X, nen.NX_Y) if nx else (nen.NK_X, nen.NK_Y); so_t = [str(i + 1) for i in range(len(X if nx else Y))]
    nen.luoi(v, X, Y, so_t if nx else "ABC", "ABC" if nx else so_t); m = list(MONG[hm]); cot = nen.cot_nx() if nx else nen.cot_nk(); dem = {a: 0 for a in m}
    for x, y, h in cot:
        giua = abs((y if nx else x) - 24) < .1; k = m[1] if giua else m[0]; a, b, _ = MONG[hm][k]; w, d = (a, b) if nx else (b, a); dem[k] += 1
        v.chu_nhat(x - w / 2, y - d / 2, x + w / 2, y + d / 2, "KC-MONG"); v.chu_nhat(x - .35, y - .55, x + .35, y + .55, "KC-BT", net=.25) if nx else v.chu_nhat(x - .55, y - .35, x + .55, y + .35, "KC-BT", net=.25)
        nen._cot(v, lambda q: q, x, y, not nx, h=h); v.chu(x + w / 2 + .15, y + d / 2 - .6, k, 2, dam=True)
    for a, b in ([((0, y), (90, y)) for y in (0.55, 47.45)] + [((x, 1), (x, 47)) for x in (0.15, 89.85)] if nx else [((x, 0), (x, 72)) for x in (.6, 47.4)] + [((1, y), (47, y)) for y in (.15, 71.85)]):
        for d in (-.15, .15): v.duong([(a[0] + (d if a[0] == b[0] else 0), a[1] + (d if a[1] == b[1] else 0)), (b[0] + (d if a[0] == b[0] else 0), b[1] + (d if a[1] == b[1] else 0))], "KC-BT", net=.2)
    for g in range(1, 10 if nx else 8):
        (v.duong([(9 * g - 4.5, .3), (9 * g - 4.5, 47.7)], "KT-KHUAT") if nx else v.duong([(.3, 9 * g - 4.5), (47.7, 9 * g - 4.5)], "KT-KHUAT"))
    ks = "KT-KHUAT"; H = [["MÓNG", "B x L (mm)", "CAO (mm)", "SỐ LƯỢNG", "CỐT THÉP ĐÁY", "CỘT"]] + [[k, f"{f0(MONG[hm][k][0] * 1e3)} x {f0(MONG[hm][k][1] * 1e3)}", "500", str(dem[k]), "D14 a150 hai phương", MONG[hm][k][2]] for k in m]
    gc = ["1. Đáy móng -1,650; lót bê tông B7,5 dày 100 mm. Chi tiết móng, chân cột xem KC-08.", "2. Giằng móng GM1 300x500 theo chu vi nhà, đỡ tường gạch.", "3. Nét khuất trong nhà: khe co giãn nền, cắt sâu 1/4 chiều dày, bước 4,5 m xen kẽ trục cột; khe chèn vật liệu đàn hồi.", "4. Nền: " + ("bê tông B25 dày 200 mm, lưới thép D10 a200." if nx else "bê tông B25 dày 250 mm, hai lớp lưới D12 a200, xem KC-09.")]
    if nx: v.tieu_de("MẶT BẰNG MÓNG, CỘT NHÀ XƯỞNG", y=120); t.bang(34, 104, [20, 40, 26, 26, 50, 44], H, 2.1, can=["giua"] * 6); t.ghi_chu(300, 102, "GHI CHÚ", gc, 400)
    else: v.tieu_de("MẶT BẰNG MÓNG, CỘT NHÀ KHO", x=590, y=560); y = t.bang(470, 540, [20, 40, 26, 26, 60, 70], H, 2.1, can=["giua"] * 6); t.ghi_chu(470, y - 14, "GHI CHÚ", gc, 250)
    t.luu()

def khung(so, hm):
    t = To(B, so, TEN[so], "NHÀ XƯỞNG" if hm == "NX" else "NHÀ KHO", "1:100"); T = KQ[hm]["td"]; v = t.nhin(60, 300, 640, 240, 100, -8, -5.5); _cat_ngang(v, hm); H = HM[hm]; h1, h2 = H["H_ranh_thu"], H["H_dinh"]
    for ten, x in zip("ABC", (0, 24, 48)): v.duong([(x, -2.3), (x, -3.9)], "KT-TRUC"); v.truc(ten, x, -4.4)
    for x, k in ((.6, 0), (24, 1), (47.4, 0)): b = list(MONG[hm].values())[k][1]; v.chu_nhat(x - b / 2, -1.65, x + b / 2, -1.15, "KC-BT"); v.chu_nhat(x - .55, -1.15, x + .55, -.1, "KC-BT")
    v.ktn([0, 24, 48], -2.6, -1.8); v.ktn([0, 48], -3.4, -1.8); v.ktn([.25, 5.5, 18.5, 24, 29.5, 42.5, 47.75], h2 + 1, h1 - .2)
    for h, dx in ((-1.65, 0), (0, 0), (h1 - .35, 0), (h1, 1.8), (h2, 0)): v.cao_do(50.8 + dx, h, cd(round(h, 3)))
    a = lambda k: T[k]["ten"].replace("I", "I "); d = H["doc_mai"]
    v.dan(.7, 5, 5, 6, "Cột biên " + a("CB"), 2.2); v.dan(24, 4, 28, 5, "Cột giữa " + a("CG"), 2.2); v.dan(3, h1 + 3 * d - .7, 5, h1 - 3, "Xà mái đoạn nút " + a("XN"), 2.2); v.dan(13, h1 + 13 * d - .6, 11, h1 - 1.8, "Xà mái đoạn giữa " + a("XG"), 2.2); v.dan(27, h1 + 21 * d - .8, 31, h1 - 1.6, "Xà mái đoạn nút " + a("XN"), 2.2)
    v.tieu_de(f"KHUNG NGANG ĐIỂN HÌNH, {'11' if hm == 'NX' else '9'} KHUNG, BƯỚC 9 000", y=286)
    # biểu đồ tiết diện
    def td(x, k):
        s = kc.TD[hm][k]; v = t.nhin(x, 150, 90, 90, 15, -.68, -.68); b, h, tw, tf = s["b"] / 2, s["h"] / 2, s["tw"] / 2, s["tf"]
        for q in ((-b, h - tf, b, h), (-b, -h, b, -h + tf), (-tw, -h + tf, tw, h - tf)): v.to_cn(*q, "KC-THEP"); v.chu_nhat(*q, "KC-THEP", net=.2)
        v.ktn([-b, b], -h - .1, -h - .01); v.ktd([-h, h], -b - .1, -b - .01); t.g.chu(x + 45, 142, kc.TEN[k].upper(), 2.3, "giua", dam=True); t.g.chu(x + 45, 137, f"{a(k)}; tỷ lệ 1:15", 2, "giua"); t.g.chu(x + 45, 132.5, f"A = {f1(T[k]['A'])} cm²; W = {f0(T[k]['W'])} cm³; Am/V = {T[k]['AmV']} 1/m", 1.8, "giua")
    for i, k in enumerate(T): td(60 + i * 110, k)
    t.ghi_chu(510, 235, "GHI CHÚ", ["1. Hàn góc hai phía bản bụng - cánh, chiều cao đường hàn 6 mm.", "2. Nút xà - cột dùng bản mã dày 20 mm, bu lông M24 cấp bền 8.8, xem KC-08.", "3. Sườn cứng bản bụng dày 8 mm, bước không quá 1,5 m tại đoạn nút.", "4. Thanh chống cánh dưới xà mái L63x5 cách một xà gồ một thanh.", "5. Am/V các tiết diện không lớn hơn 250 1/m, không bọc bảo vệ chống cháy: mục 2.6 QCVN 06:2022/BXD."], 235)
    t.luu()

def mai(so, hm):
    nx = hm == "NX"; t = To(B, so, TEN[so], "NHÀ XƯỞNG" if nx else "NHÀ KHO", "1:150"); v = t.nhin(*((30, 130, 715, 430, 150, -11.5, -9.5) if nx else (28, 24, 420, 552, 150, -10.5, -9)))
    X, Y = (nen.NX_X, nen.NX_Y) if nx else (nen.NK_X, nen.NK_Y); so_t = [str(i + 1) for i in range(len(X if nx else Y))]; nen.luoi(v, X, Y, so_t if nx else "ABC", "ABC" if nx else so_t)
    D = lambda a, b: (a, b) if nx else (b, a); L = 90 if nx else 72; n = 11 if nx else 9
    for i in range(33): y = .5 + i * 47 / 32; v.duong([D(0, y), D(L, y)], "KC-XAGO")
    for i in range(n): x = min(max(9 * i, .15), L - .15); v.duong([D(x, .3), D(x, 47.7)], "KC-THEP", net=.6)
    kh = (1, n - 3) if not nx else (1, 4, n - 3)
    for g in kh:
        for a, b in ((.5, 6), (6, 12), (12, 18), (18, 24), (24, 30), (30, 36), (36, 42), (42, 47.5)): v.duong([D(9 * g, a), D(9 * g + 9, b)], "KC-GIANG"); v.duong([D(9 * g, b), D(9 * g + 9, a)], "KC-GIANG")
    for y in (.5, 12, 24, 36, 47.5): v.duong([D(0, y), D(L, y)], "KC-COT-THEP", net=.3)
    for g in range(n - 1):
        for s in (3, 6): v.duong([D(9 * g + s, .5), D(9 * g + s, 47.5)], "KT-KHUAT", net=.1)
    H = [["KÝ HIỆU", "CẤU KIỆN", "TIẾT DIỆN"], ["XG", "Xà gồ mái, 33 cây mỗi khung, bước 1 469 mm", "Z 200x65x20x2,0"], ["KN", f"Khung ngang, {n} khung", "xem " + ("KC-04" if nx else "KC-05")], ["GM", "Giằng chéo mái, " + str(len(kh)) + " khoang", "thép tròn D25, có tăng đơ"], ["CD", "Thanh chống dọc", "ống D140x5"], ["TX", "Ty xà gồ, chia ba nhịp", "thép tròn D12"]]
    gc = ["1. Giằng cột đặt cùng khoang với giằng mái, thép tròn D25.", "2. Chừa lỗ mở quạt hút khói 1,4 x 1,4 m theo bản vẽ PC; quanh lỗ có khung phụ C 200x75x20x2,5 nối vào hai xà gồ, tải quạt truyền về khung ngang qua dầm đỡ I 200x100x5,5x8.", "3. Ống chữa cháy DN100 trở lên treo vào xà mái."]
    th = (("KC-THEP", "Khung ngang"), ("KC-XAGO", "Xà gồ"), ("KC-GIANG", "Giằng chéo mái"), ("KC-COT-THEP", "Thanh chống dọc"), ("KT-KHUAT", "Ty xà gồ"))
    if nx: v.tieu_de("MẶT BẰNG XÀ GỒ, GIẰNG MÁI NHÀ XƯỞNG", y=120); t.bang(34, 104, [22, 80, 60], H, 2.1, can=["giua", "trai", "trai"]); t.ghi_chu(220, 102, "GHI CHÚ", gc, 300); t.chu_thich(560, 102, 120, th)
    else: v.tieu_de("MẶT BẰNG XÀ GỒ, GIẰNG MÁI NHÀ KHO", x=590, y=560); y = t.bang(470, 540, [22, 110, 90], H, 2.1, can=["giua", "trai", "trai"]); y = t.ghi_chu(470, y - 14, "GHI CHÚ", gc, 250); t.chu_thich(470, y - 12, 120, th)
    t.luu()

def kc08():
    t = To(B, "KC-08", TEN["KC-08"], ty_le="1:25")
    def m(x, k, bl, ten):
        bb, L = bl; v = t.nhin(x, 330, 192, 200, 25, -2.55, -2.3); v.duong([(-2.1, -.05 - .15), (-.55, -.2)], "KT-TUONG"); v.to_cn(-L / 2 - .1, -1.75, L / 2 + .1, -1.65, "KC-BT", (.85, .85, .85)); v.chu_nhat(-L / 2, -1.65, L / 2, -1.15, "KC-BT"); v.chu_nhat(-.55, -1.15, .55, -.05, "KC-BT"); v.duong([(-L / 2 + .04, -1.45), (-L / 2 + .04, -1.6), (L / 2 - .04, -1.6), (L / 2 - .04, -1.45)], "KC-COT-THEP"); [v.tron(-L / 2 + .1 + i * .15, -1.575, .012, "KC-COT-THEP", True) for i in range(int((L - .1) / .15))]
        for s in (-.5, .5): v.duong([(s, -1.57), (s, -.1)], "KC-COT-THEP"); v.duong([(s, -1.57), (s - .2 * (1 if s > 0 else -1), -1.57)], "KC-COT-THEP")
        for i in range(6): v.duong([(-.5, -1.05 + i * .18), (.5, -1.05 + i * .18)], "KC-COT-THEP", net=.18)
        v.to_cn(-.45, -.05, .45, 0, "KC-THEP", (.7, .7, .7)); v.chu_nhat(-.45, .0, .45, .025, "KC-THEP"); h = .35 if k in ("M1", "M3") else .22; v.chu_nhat(-h, .025, h, .9, "KC-THEP"); v.duong([(-h + .014, .025), (-h + .014, .9)], "KC-THEP", net=.2); v.duong([(h - .014, .025), (h - .014, .9)], "KC-THEP", net=.2)
        for s in (-.15, .15): v.duong([(s, .1), (s, -.8), (s + .08, -.8)], "KC-COT-THEP", net=.5)
        v.ktn([-L / 2, -.55, .55, L / 2], -1.95, -1.8); v.ktn([-L / 2, L / 2], -2.15, -1.8); v.ktd([-1.65, -1.15, -.05], -L / 2 - .2, -L / 2); v.cao_do(1.2, 0, "±0,000"); v.cao_do(2.1 if L > 3 else 1.55, -1.65, "-1,650", phai=L < 3)
        v.dan(.3, -1.6, .9, -.9, "D14 a150", 2); v.dan(.5, -.6, .9, -.55, "12D20, đai D8 a150", 2); v.dan(.15, .1, .7, .55, "4 bu lông neo M27,\nsâu 800", 2); v.tieu_de(ten, y=320)
    m(28, "M1", MONG["NX"]["M1"][:2], "MÓNG M1 (M3: 3 000 x 4 400)"); m(222, "M2", MONG["NX"]["M2"][:2], "MÓNG M2 (M4: 3 000 x 3 000)")
    # nút khung
    v = t.nhin(420, 330, 160, 200, 25, -.6, -2.6); d = .05; v.chu_nhat(.25, -2.5, .95, 0, "KC-THEP"); v.duong([(.95, -.72), (3.3, -.6)], "KC-THEP"); v.duong([(.25, .03), (3.3, .18)], "KC-THEP"); v.to_cn(.95, -.95, .99, .25, "KC-THEP", (.3, .3, .3)); v.to_cn(.99, -.95, 1.03, .25, "KC-THEP", (.6, .6, .6)); [v.duong([(.88, y), (1.1, y)], "KC-COT-THEP", net=.6) for y in (-.85, -.6, -.4, -.2, 0, .17)]; v.duong([(.99, -.95), (1.8, -.68)], "KC-THEP"); v.duong([(.25, -.72), (.95, -.72)], "KC-THEP"); v.ktd([-.95, .25], .1 - .25, .2); v.dan(1.05, -.6, 1.7, -1.3, "Bu lông M24 - 8.8,\n2 hàng x 6", 2); v.dan(.97, -.3, 1.7, -1.8, "Bản mã dày 20 mm", 2); v.dan(.6, -2, 1.5, -2.2, "Cột biên", 2); v.dan(2.5, -.2, 2.2, .7, "Xà mái đoạn nút", 2); v.tieu_de("NÚT CỘT BIÊN - XÀ MÁI", y=320)
    v = t.nhin(590, 330, 160, 200, 25, -2, -2.6); v.chu_nhat(-.2, -2.5, .2, -.8, "KC-THEP"); v.duong([(-1.9, -.14), (0, 0), (1.9, -.14)], "KC-THEP"); v.duong([(-1.9, -.9), (0, -.78), (1.9, -.9)], "KC-THEP"); v.to_cn(-.3, -.83, .3, -.79, "KC-THEP", (.3, .3, .3)); v.to_cn(-.02, -.85, .02, .08, "KC-THEP", (.3, .3, .3)); [v.duong([(-.1, y), (.1, y)], "KC-COT-THEP", net=.6) for y in (-.65, -.45, -.25, -.1)]; v.dan(0, -.4, .6, .5, "Bản mã đỉnh mái 20 mm", 2); v.dan(.1, -.8, .6, -1.4, "Bản đỡ 20 mm, 4M24", 2); v.dan(0, -2, .6, -2.1, "Cột giữa", 2); v.tieu_de("NÚT CỘT GIỮA - ĐỈNH MÁI", y=320)
    # kiểm tra móng
    H = [["MÓNG", "TỔ HỢP NHỔ: N (kN)", "TRỌNG LƯỢNG MÓNG VÀ ĐẤT ĐẮP, HỆ SỐ 0,9 (kN)", "TỔNG LỰC NÉN ĐÁY MÓNG (kN)", "MÔ MEN ĐÁY MÓNG V x 1,65 (kNm)", "ĐỘ LỆCH TÂM e (m)", "L/3 (m)", "ÁP LỰC LỚN NHẤT KHI NÉN (kPa)"]]
    for hm, k, c in (("NX", "M1", "bien"), ("NX", "M2", "giua"), ("NK", "M3", "bien"), ("NK", "M4", "giua")):
        bb, L, _ = MONG[hm][k]; G = bb * L * .5 * 25 + (bb * L - .77) * 1.0 * 18; N, V = KQ[hm]["phan_luc"]["0,9TT + 2,1G"][c]; R = .9 * G + N; M = abs(V) * 1.65; Nn = KQ[hm]["phan_luc"]["1,1TT + 1,3HT"][c]; p = (1.1 * G + Nn[0]) / (bb * L) + abs(Nn[1]) * 1.65 * 6 / (bb * L * L); e = M / R
        H.append([k, f1(N), f1(.9 * G), f1(R), f1(M), f1(e, 2), f1(L / 3, 2), f1(p)]); assert R > 0 and e < L / 3 and p < 150, (k, R, e, p)
    t.bang(40, 290, [24, 44, 78, 60, 66, 46, 30, 66], H, 2.1, "KIỂM TRA MÓNG", can=["giua"] * 8)
    t.ghi_chu(40, 225, "GHI CHÚ", ["1. Khe giữa bản đế và cổ móng chèn vữa không co ngót dày 50 mm.", "2. Lớp bê tông bảo vệ: đáy móng 50 mm, cổ móng 40 mm.", "3. Thép bản đế dày 25 mm; sườn đế dày 12 mm."], 400)
    t.luu()

def kc09():
    t = To(B, "KC-09", TEN["KC-09"], "BỂ NƯỚC, NHÀ KHO", "1:100; 1:25"); BN = HM["BN"]; W, D = BN["dai_x"], BN["dai_y"]; v = t.nhin(40, 400, 290, 150, 100, -2.5, -2.5); v.chu_nhat(0, 0, W, D, "KC-BT")
    for a, b in ((.3, W / 2 - .15), (W / 2 + .15, W - .3)): v.chu_nhat(a, .3, b, D - .3, "KC-BT")
    for x in (5, 19): v.chu_nhat(x - .4, 8.5, x + .4, 9.3, "KT-NET"); v.chu(x, 7.4, "Nắp thăm 800 x 800", 2, "giua")
    for x in (4, 8, 16, 20): v.to_cn(x - .15, D / 2 - .15, x + .15, D / 2 + .15, "KC-BT", (.5, .5, .5))
    v.chu(6, 3, "NGĂN 1", 3, "giua", dam=True); v.chu(18, 3, "NGĂN 2", 3, "giua", dam=True); v.ktn([0, .3, 11.85, 12.15, 23.7, 24], -1.1, -.1); v.ktn([0, 24], -1.9, -.1); v.ktd([0, .3, 9.7, 10], -1.1, -.1); v.tieu_de("MẶT BẰNG BỂ NƯỚC NGẦM", y=390)
    v = t.nhin(380, 400, 290, 150, 100, -2.5, -5.5); [v.to_cn(*q, "KC-BT", (.7, .7, .7)) or v.chu_nhat(*q, "KC-BT", net=.25) for q in ((-.3, -4.85, 24.3, -4.5), (0, -4.5, .3, -.45), (11.85, -4.5, 12.15, -.45), (23.7, -4.5, 24, -.45), (0, -.45, 24, -.2))]; v.duong([(-2.5, -.15), (26.5, -.15)], "KT-TUONG"); v.to_cn(-.4, -4.95, 24.4, -4.85, "KC-BT", (.9, .9, .9)); [v.chu_nhat(x - .15, -4.5, x + .15, -.45, "KC-BT", net=.2) for x in (4, 8, 16, 20)]
    for h in (-.45, -4.5): v.cao_do(25, h, cd(h))
    v.ktd([-4.85, -4.5, -.45, -.2], -1.2, -.4); v.tieu_de("MẶT CẮT BỂ NƯỚC NGẦM", y=390)
    V = (11.55 * 9.4 * 2); t.bang(40, 365, [110, 90], [["KẾT CẤU BỂ", "THÔNG SỐ"], ["Đáy bể", "dày 350 mm, D14 a150 hai lớp"], ["Thành, vách ngăn", "dày 300 mm, D14 a150 hai lớp"], ["Nắp bể", "dày 250 mm, D12 a150 hai lớp"], ["Cột đỡ nắp", "300 x 300, 4D18, đai D8 a150"], ["Bê tông, chống thấm", "B30, B8; quét chống thấm mặt trong"], ["Diện tích lòng hai ngăn", f1(V) + " m²"], ["Chiều sâu lòng bể", "4,05 m"]], 2.1, can=["trai", "giua"])
    v = t.nhin(290, 150, 300, 190, 25, -.75, -1.2); v.to_cn(-.7, -.25, 6.7, 0, "KC-BT", (.9, .9, .9)); v.chu_nhat(-.7, -.25, 6.7, 0, "KC-BT"); v.to_cn(-.7, -.45, 6.7, -.25, "KC-MONG", (.95, .88, .75)); v.chu_nhat(-.7, -.45, 6.7, -.25, "KC-MONG"); v.duong([(-.7, -.05), (6.7, -.05)], "KC-COT-THEP"); v.duong([(-.7, -.2), (6.7, -.2)], "KC-COT-THEP"); [v.tron(x * .2 - .6, y, .012, "KC-COT-THEP", True) for x in range(37) for y in (-.065, -.185)]
    for a in (.3, 3.4):
        for q in (0, 1.3):
            for s in (0, 1.0): x = a + q + s; v.chu_nhat(x, .015, x + .1, 3.2, "KT-KE"); v.to_cn(x - .05, 0, x + .15, .015, "KC-THEP", (.3, .3, .3)); v.duong([(x + .01, .05), (x + .01, -.12)], "KC-COT-THEP", net=.35)
            v.to_cn(a + q, 1.5, a + q + 1.1, 1.62, "KT-KE", (.85, .7, .5)); v.to_cn(a + q, 2.97, a + q + 1.1, 3.0, "KC-THEP", (.1, .3, .8))
    v.dan(5, -.05, 5.6, -.75, "D12 a200, hai lớp", 2); v.dan(3, -.15, 2.5, -.75, "Bê tông B25 dày 250 mm", 2); v.dan(1, -.35, 1.3, -1.05, "Cấp phối đá dăm đầm chặt K98 dày 200 mm", 2); v.dan(5.75, 0.01, 6, .7, "Bản đế kệ\n200x150x15,\n2 bu lông M16", 2); v.tieu_de("NỀN KHO DƯỚI CHÂN KỆ", y=140)
    P = 6 * 2 * KE["kg_pallet"] * 9.81 / 1000; t.bang(610, 330, [80, 50], [["TẢI KỆ XUỐNG NỀN", "GIÁ TRỊ"], ["Khối lượng mỗi khoang (12 pallet)", f0(12 * KE["kg_pallet"]) + " kg"], ["Tải đứng mỗi khoang", f1(P) + " kN"], ["Tải đứng một trụ kệ giữa dãy", f1(P / 2) + " kN"], ["Tải phân bố trên diện tích kệ", f1(P / (2.7 * 1.1)) + " kPa"]], 2.1, can=["trai", "giua"])
    t.ghi_chu(610, 270, "GHI CHÚ", ["Lớp chống ẩm dưới nền bằng màng PE 0,2 mm.", "Mặt nền kho xoa phẳng, không phát sinh bụi: điểm A.1.3.8 QCVN 06:2022/BXD."], 130)
    t.luu()
if __name__ == "__main__":
    kc01(); mong("KC-02", "NX"); mong("KC-03", "NK"); khung("KC-04", "NX"); khung("KC-05", "NK"); mai("KC-06", "NX"); mai("KC-07", "NK"); kc08(); kc09()
