"""Tính thuỷ lực hệ nước, ghi BT-01 (công thức sống), đối chiếu với lời giải độc lập, ghi kq-nuoc.json.
Chạy: python3 tinh_nuoc.py   (cần LibreOffice để tính lại giá trị lưu sẵn)."""
import json, math, os, re, subprocess, sys, tempfile, shutil
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter as CL
from thuy_luc import *
from thuy_luc import _khop, _pk_van
HS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "HO_SO_MAU_NX_NK"))
XLSX = os.path.join(HS, "03_BANG_TINH", "BT-01_TINH_TOAN_HE_THONG_NUOC.xlsx"); KQ = os.path.join(HS, "00_QUY_TRINH", "kq-nuoc.json")
DAU = {d["ma"]: d for d in B.DAU}; DONG0 = [v["ma"] for v in B.VAN if v["thuong"] == "đóng"] + ["V-ĐA3"]
PA = B._nut("TB", (6.4, 5.7, -1.6)); PBm = B._nut("TB", (9.3, 5.7, -1.6)); TRU = {t["ma"]: B._nut("TMB", (t["x"], t["y"], -.15)) for t in B.TRU}
# van đóng khi tính (bất lợi): ngắt tuyến cấp 1, mạng họng chỉ cấp một phía
D_NK = DONG0 + ["V-RA1", "V-GX1", "V-GX2", "V-GK1", "V-HK1", "V-HKC1", "V-HK4", "V-HK7"]
D_NX = DONG0 + ["V-RA1", "V-GX1", "V-GK1", "V-GK2", "V-HX1", "V-HXC1", "V-HX5", "V-HX8"]
K80, K115 = B.K80, B.K115; I_GIA, I_GIA_D, I_MAI, I_NX, QMIN_NX = .50, .36, .16, .13, 35.0
H_NX, P_NX, H_NK, P_NK = 2.6, .210, 3.2, .328                 # Bảng H.7: lưu lượng lăng, áp suất họng
KH_NX, KH_NK = H_NX / (10 * P_NX ** .5), H_NK / (10 * P_NK ** .5)
P_GIA = .1 * (I_GIA / .40) ** 2; P_MAI = (I_MAI * 9 / 10 / K80) ** 2; N_NX = len(B.KHU["NX"]["dau"]); P_XUONG = (QMIN_NX / N_NX / 10 / K115) ** 2
QN_A, HN_A, QN_B, HN_B = 80.0, 52.0, 40.0, 25.0              # thông số danh định chọn: l/s, m
NGAN, TCC, TNG, Q_NG = 2, 1, 3, 40.0
def phun(mas, tu, Kh): r = {B._nut(DAU[m]["ht"], DAU[m]["treo"]): (m, DAU[m]["K"], DAU[m]["z"]) for m in mas}; r.update({B._nut(t["ht"], (t["x"], t["y"], t["z"])): (t["ma"], Kh, t["z"]) for t in B.TU if t["ma"] in tu}); return r
MAI_K5 = B._o_dau("NK-MAI", 21, 15, 27, 33); G8, G5 = B.KHU["NK-GIA"]["dau"], B.KHU["NK-GIA-K5"]["dau"]; M8 = B.KHU["NK-MAI"]["dau"]
CAT_NK = [B._nut("NK", (x, 71.5, .8)) for x in (5.2, 6.5, 7.7)]; CAT_NX = [B._nut("NX", (x, 47.5, .8)) for x in (11.0, 11.6)]
CA = {}
for ten, dv, mv, tu, Kh, Ph, D, cat in (("K8", G8, M8, B.TU_TINH["NK"], KH_NK, P_NK, D_NK, CAT_NK), ("K5", G5, MAI_K5, B.TU_TINH["NK"], KH_NK, P_NK, D_NK, CAT_NK), ("NX", B.KHU["NX"]["dau"], [], B.TU_TINH["NX"], KH_NX, P_NX, D_NX, CAT_NX)):
    ph = phun(dv + mv, tu, Kh); p0 = {m: P_GIA if m[0] == "K" else P_MAI if m[0] == "M" else P_XUONG for m in dv + mv}; p0.update({t: Ph for t in tu})
    b, kh = cay(PA, ph, D, p0, cat); Pk, ck, qk = mang_kin(D, ph, {PA: b["P"]}); CA[ten] = dict(ph=ph, p0=p0, b=b, kh=kh, D=D, kin=dict(Q=sum(qk.values()), q=qk, c=ck))

# ================================================================= GHI EXCEL
wb = openpyxl.Workbook(); wb.remove(wb.active)
F = "Times New Roman"; mong = Side(style="thin", color="808080"); VIEN = Border(left=mong, right=mong, top=mong, bottom=mong); NDAU = PatternFill("solid", fgColor="D9E2F3"); NNHAP = PatternFill("solid", fgColor="FFF9E5"); NKQ = PatternFill("solid", fgColor="E2EFDA"); NKH = PatternFill("solid", fgColor="EDEDED")
def so_v(x, n=1, k=False): s = f"{x:,.{n}f}" if k else f"{x:.{n}f}"; return s.replace(",", " ").replace(".", ",")
class Trang:
    def __init__(s, ten, tieu_de, rong, kho=8, ngang=True):
        s.ws = wb.create_sheet(ten); s.ten = ten; s.r = 1; s.n = len(rong); w = s.ws
        for i, x in enumerate(rong): w.column_dimensions[CL(i + 1)].width = x
        w.page_setup.orientation = "landscape" if ngang else "portrait"; w.page_setup.paperSize = kho; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
        w.page_margins = openpyxl.worksheet.page.PageMargins(.6, .4, .5, .5, .2, .2); w.oddFooter.left.text = "BT-01 Tính toán hệ thống nước chữa cháy"; w.oddFooter.right.text = "Trang &P / &N"; w.sheet_view.showGridLines = False
        s.gop("NHÀ XƯỞNG LẮP RÁP VÀ NHÀ KHO KỆ CAO TẦNG (HỒ SƠ MẪU)", 9, False); s.gop(tieu_de, 14, True); s.r += 1
    def gop(s, t, co=11, dam=True, nen=None, cao=None, can="left"):
        w = s.ws; w.merge_cells(start_row=s.r, start_column=1, end_row=s.r, end_column=s.n); c = w.cell(s.r, 1, t); c.font = Font(name=F, size=co, bold=dam); c.alignment = Alignment(wrap_text=True, vertical="center", horizontal=can)
        if nen: c.fill = nen
        tong = sum(w.column_dimensions[CL(i + 1)].width for i in range(s.n)); dong = max(1, math.ceil(len(str(t)) * co / 10.5 / tong)); w.row_dimensions[s.r].height = cao or dong * (co * 1.45); s.r += 1; return s.r - 1
    def hang(s, v, dam=False, nen=None, fmt=None, cao=None, can=None, co=10):
        w = s.ws; lo = 1
        for i, x in enumerate(v):
            c = w.cell(s.r, i + 1, x); c.font = Font(name=F, size=co, bold=dam); c.border = VIEN; num = isinstance(x, (int, float)) or (isinstance(x, str) and x.startswith("="))
            c.alignment = Alignment(wrap_text=True, vertical="center", horizontal=(can[i] if can else None) or ("center" if num or dam and nen == NDAU else "left"))
            if nen: c.fill = nen
            if fmt and fmt[i] and num: c.number_format = fmt[i]
            if isinstance(x, str) and not x.startswith("="): lo = max(lo, math.ceil(len(x) * co / 10 * 1.08 / w.column_dimensions[CL(i + 1)].width))
        w.row_dimensions[s.r].height = cao or max(15, lo * 13.2 * co / 10); s.r += 1; return s.r - 1
    def ref(s, cot, r): return f"'{s.ten}'!${cot}${r}"
def sosanh(a, b, n, lon=True): return f'=SUBSTITUTE(FIXED({a},{n},TRUE),".",",")&IF({a}>={b}," ≥ "," < ")&SUBSTITUTE(FIXED({b},{n},TRUE),".",",")' if lon else f'=SUBSTITUTE(FIXED({a},{n},TRUE),".",",")&IF({a}<={b}," ≤ "," > ")&SUBSTITUTE(FIXED({b},{n},TRUE),".",",")'
# ---- bảng thông số: TT | Đại lượng | Ký hiệu | Giá trị | Đơn vị | Căn cứ
RTS = [6, 62, 14, 16, 12, 78]; DTS = ["TT", "ĐẠI LƯỢNG", "KÝ HIỆU", "GIÁ TRỊ", "ĐƠN VỊ", "CĂN CỨ, CÁCH TÍNH"]
def ts(t, tt, ten, kh, gt, dv, cc, fmt="0.00", nhap=None, kq=False):
    r = t.hang([tt, ten, kh, gt, dv, cc], fmt=[None, None, None, fmt, None, None], can=["center", "left", "center", "center", "center", "left"]); c = t.ws.cell(r, 4)
    if nhap if nhap is not None else not (isinstance(gt, str) and gt.startswith("=")): c.fill = NNHAP
    if kq: c.fill = NKQ; c.font = Font(name=F, size=10, bold=True)
    return t.ref("D", r)

# ---------------------------------------------------------------- BÌA
bia = Trang("BIA-MUC LUC", "BT-01. TÍNH TOÁN HỆ THỐNG NƯỚC CHỮA CHÁY", [8, 30, 90, 30], 9); bia_r = bia.r
# ---------------------------------------------------------------- ĐẦU VÀO
dv = Trang("DAU VAO", "SỐ LIỆU ĐẦU VÀO", RTS, 9); V = {}
def dvao(nhom, ds):
    dv.gop(nhom, 11, True, NKH); dv.hang(DTS, True, NDAU)
    for i, (k, ten, kh, gt, d, cc, *f) in enumerate(ds, 1): V[k] = ts(dv, i, ten, kh, gt, d, cc, f[0] if f else "General")
dvao("1. Nhà xưởng (NX)", [
    ("i_nx", "Cường độ phun, nhóm nguy cơ cháy 2, phòng cao trên 10 m đến 12 m", "i", I_NX, "l/s.m²", "TCVN 7336:2021, Bảng 3"), ("F_nx", "Diện tích để tính lưu lượng", "F", 132, "m²", "TCVN 7336:2021, Bảng 3"), ("Q_nx", "Lưu lượng tối thiểu", "Qmin", QMIN_NX, "l/s", "TCVN 7336:2021, Bảng 3"),
    ("T_nx", "Thời gian cấp nước", "t", 1, "h", "TCVN 7336:2021, Bảng 3"), ("Smax_nx", "Diện tích bảo vệ lớn nhất của một đầu phun", "Smax", 12, "m²", "TCVN 7336:2021, Bảng 1"), ("bx_nx", "Bước đầu phun theo phương dọc nhà", "a", 3.0, "m", "Mặt bằng sprinkler NX"), ("by_nx", "Bước đầu phun theo phương ngang nhà, lớn nhất", "b", 3.6, "m", "Mặt bằng sprinkler NX (hai hàng kề đỉnh mái)"),
    ("K_nx", "Hệ số lưu lượng đầu phun (K = 115 l/min.bar^0,5), q = 10.K.√P", "K", K115, "l/(s·MPa^½·10)", "TCVN 7336:2021, Phụ lục B", "0.0000"), ("n_nx", "Số đầu phun trong khu tính toán 12,0 x 13,7 m", "n", N_NX, "đầu", "Mặt bằng sprinkler NX, góc Đông - Nam")])
dvao("2. Nhà kho (NK), đầu phun trong giá đỡ", [
    ("i_gt", "Cường độ phun dưới tấm chắn bước trên 3,0 m đến 4,5 m, vật liệu rắn cháy", "i", I_GIA, "l/s.m²", "TCVN 14496:2025, Bảng 6; lấy chung cho hai tầng"), ("i_gd", "Cường độ phun dưới tấm chắn bước trên 2,0 m đến 3,0 m, vật liệu rắn cháy", "i", I_GIA_D, "l/s.m²", "TCVN 14496:2025, Bảng 6"),
    ("A_g", "Chiều dài đoạn giá đỡ tính toán, pallet phẳng", "A", B.L_TINH, "m", "TCVN 14496:2025, 6.10"), ("B_g", "Bề rộng giá đỡ ghép đôi lớn nhất (kệ K5 tại trục B)", "B", 2.8, "m", "TCVN 14496:2025, 6.10; bản vẽ KT-05"), ("B_8", "Bề rộng kệ đôi K8", "B8", 2.4, "m", "Bản vẽ KT-05"), ("n_g", "Số tầng tấm chắn ngang", "n", 2, "tầng", "Tấm chắn tại +3,0 và +7,5"),
    ("S_g", "Diện tích bảo vệ lớn nhất của một đầu phun trong giá", "Smax", 3.0, "m²", "TCVN 14496:2025, Bảng 4"), ("b_g", "Bước đầu phun trên một hàng", "b", 2.025, "m", "Mặt bằng sprinkler trong giá", "0.000"), ("i01", "Cường độ của đầu phun trong giá ở áp suất 0,1 MPa", "i0,1", .40, "l/s.m²", "TCVN 14496:2025, Bảng 4"), ("K_g", "Hệ số lưu lượng đầu phun trong giá (K = 80 l/min.bar^0,5), q = 10.K.√P", "K", K80, "l/(s·MPa^½·10)", "TCVN 7336:2021, Phụ lục B", "0.0000"),
    ("n_gd", "Số đầu phun trong đoạn 15 m, hai hàng, hai tầng", "n", len(G8), "đầu", "Mặt bằng sprinkler trong giá")])
dvao("3. Nhà kho (NK), đầu phun dưới mái", [
    ("i_m", "Cường độ phun dưới mái khi tầng hàng trên cùng do đầu phun dưới mái bảo vệ", "i", I_MAI, "l/s.m²", "TCVN 14496:2025, 6.14"), ("F_m", "Diện tích để tính lưu lượng tối thiểu", "F", 90, "m²", "TCVN 14496:2025, 6.14"), ("S_m", "Diện tích bảo vệ của một đầu phun, lưới 3,0 x 3,0 m", "S", 9, "m²", "Mặt bằng sprinkler mái NK"), ("n_m", "Số đầu phun trong khu tính toán 18,0 x 6,0 m", "n", len(M8), "đầu", "Mặt bằng sprinkler mái NK, trùm đoạn giá đỡ tính toán"),
    ("K_m", "Hệ số lưu lượng đầu phun (K = 80 l/min.bar^0,5)", "K", K80, "l/(s·MPa^½·10)", "TCVN 7336:2021, Phụ lục B", "0.0000"), ("T_nk", "Thời gian cấp nước hệ chữa cháy tự động", "t", TCC, "h", "TCVN 14496:2025, 4.8")])
dvao("4. Họng nước chữa cháy trong nhà", [
    ("nt", "Số tia phun đồng thời, nhà bậc IV, hạng C, cấp S0, đến 150 000 m³", "n", 2, "tia", "QCVN 10:2025/BCA, Bảng H.6"), ("qt", "Lưu lượng tối thiểu một tia", "q", 2.5, "l/s", "QCVN 10:2025/BCA, Bảng H.6"), ("h_nx", "Chiều cao từ sàn đến điểm cao nhất của mái NX", "H", 11.7, "m", "QCVN 10:2025/BCA, H.2.7"), ("h_nk", "Chiều cao từ sàn đến điểm cao nhất của mái NK", "H", 14.4, "m", "QCVN 10:2025/BCA, H.2.7"),
    ("tia_nx", "Chiều cao tia nước đặc chọn cho NX, lăng 13 mm, họng DN50, vòi 20 m", "Rđ", 12, "m", "QCVN 10:2025/BCA, Bảng H.7"), ("q_nx", "Lưu lượng lăng, NX", "q", H_NX, "l/s", "QCVN 10:2025/BCA, Bảng H.7"), ("p_nx", "Áp suất tại họng, NX", "P", P_NX, "MPa", "QCVN 10:2025/BCA, Bảng H.7", "0.000"),
    ("tia_nk", "Chiều cao tia nước đặc chọn cho NK, lăng 13 mm, họng DN50, vòi 20 m", "Rđ", 16, "m", "QCVN 10:2025/BCA, Bảng H.7"), ("q_nk", "Lưu lượng lăng, NK", "q", H_NK, "l/s", "QCVN 10:2025/BCA, Bảng H.7"), ("p_nk", "Áp suất tại họng, NK", "P", P_NK, "MPa", "QCVN 10:2025/BCA, Bảng H.7", "0.000"), ("zh", "Cao độ miệng họng so với sàn", "z", 1.2, "m", "QCVN 10:2025/BCA, H.2.12 (1,20 ± 0,15 m)"), ("vn", "Chiều dài vòi", "l", 20, "m", "QCVN 10:2025/BCA, H.2.7")])
dvao("5. Cấp nước ngoài nhà, bể, trạm bơm", [
    ("q_ng", "Lưu lượng ngoài nhà, nhà F5 bậc IV, S0, hạng C, trên 20 000 đến 50 000 m³", "Qn", Q_NG, "l/s", "QCVN 10:2025/BCA, Bảng H.3"), ("nd", "Số đám cháy tính toán đồng thời, khu đất 2,418 ha", "n", 1, "đám", "QCVN 10:2025/BCA, H.1.3.1"), ("t_ng", "Thời gian chữa cháy ngoài nhà", "t", TNG, "h", "QCVN 10:2025/BCA, H.1.3.3"), ("htd", "Áp suất tự do tối thiểu tại mặt đất", "Htd", 10, "m", "QCVN 10:2025/BCA, H.1.1.2"), ("tph", "Thời gian phục hồi lượng nước chữa cháy", "T", 24, "h", "QCVN 10:2025/BCA, H.1.3.4"),
    ("zs", "Cao độ mặt đường", "zđ", -.15, "m", "Bản vẽ KT-01", "0.00"), ("zc", "Mực nước cao nhất trong bể", "", -.95, "m", "Bản vẽ KT-10", "0.00"), ("zt", "Mực nước thấp nhất trong bể", "", -4.25, "m", "Bản vẽ KT-10", "0.00"), ("zb", "Cao độ trục bơm", "", -1.9, "m", "Bản vẽ KT-10; sàn đặt bơm -2,500", "0.00"), ("zd", "Cao độ miệng đẩy bơm", "", -1.6, "m", "Mặt bằng, mặt cắt trạm bơm", "0.00"),
    ("lx", "Chiều dài lòng mỗi ngăn bể", "a", 11.55, "m", "Bản vẽ KC-09"), ("ly", "Chiều rộng lòng mỗi ngăn bể", "b", 9.4, "m", "Bản vẽ KC-09"), ("Fc", "Diện tích cột đỡ nắp trong mỗi ngăn (2 cột 0,3 x 0,3 m)", "Fc", .18, "m²", "Bản vẽ KC-09"), ("ng", "Số ngăn bể", "", NGAN, "ngăn", "QCVN 10:2025/BCA, H.1.5.6")])
dvao("6. Hằng số thuỷ lực", [
    ("C", "Hệ số Hazen - Williams, ống thép", "C", C, "", "Công thức Hazen - Williams"), ("g", "Trọng lượng riêng của nước", "ρg", G, "MPa/m", "1 m cột nước = 0,00981 MPa", "0.00000"), ("e100", "Hệ số tổn thất van báo động DN100, h = ε.Q²", "ε", EPS[100], "m/(l/s)²", "TCVN 7336:2021, Phụ lục B", "0.000000"), ("e150", "Hệ số tổn thất van báo động DN150, h = ε.Q²", "ε", EPS[150], "m/(l/s)²", "TCVN 7336:2021, Phụ lục B", "0.000000"),
    ("kro", "Hệ số tổn thất cục bộ rọ hút có van một chiều", "ζ", KRO, "", "h = ζ.v²/2g"), ("pa", "Áp suất khí quyển", "pa/ρg", 10.33, "m", "0,1013 MPa"), ("ph", "Áp suất hơi bão hoà của nước ở 30 °C", "ph/ρg", .43, "m", "0,0042 MPa"), ("vmax", "Vận tốc lớn nhất trong ống", "v", 10, "m/s", "TCVN 7336:2021, Phụ lục B")])
dv.gop("7. Ống thép và chiều dài tương đương của phụ kiện (m), C = 120, NFPA 13", 11, True, NKH); rb0 = dv.r + 1
# bảng tra đặt ở cột H trở đi của sheet để không vỡ cột chính: dùng chính 6 cột A-F
dv.hang(["DN", "ĐƯỜNG KÍNH TRONG (mm)", "CÚT 90° (m)", "TÊ RẼ NHÁNH (m)", "VAN CHẶN (m)", "VAN MỘT CHIỀU (m)"], True, NDAU)
for d in sorted(D_TRONG): dv.hang([d, D_TRONG[d]] + [x for x in LTD[d]], fmt=[None, "0.0", "0.0", "0.0", "0.0", "0.0"], can=["center"] * 6)
TB = f"'DAU VAO'!$A${rb0}:$F${dv.r - 1}"; dv.r += 1
dv.gop("Công thức: ΔP = i.(L + Ltđ);  i = 6,05·10⁴·(60.Q)^1,85 / (C^1,85 · d^4,87), MPa/m, Q tính l/s, d tính mm.  Lưu lượng đầu phun q = 10.K.√P.  Tại nút, áp suất lấy theo nhánh yêu cầu lớn nhất; lưu lượng nhánh còn lại nhân √[(Pnút - ρg.Δz)/(Pnhánh - ρg.Δz)].  Ô nền vàng nhạt là số nhập, các ô còn lại là công thức.", 10, False)

# ---------------------------------------------------------------- bảng thuỷ lực
COT = ["TT", "TỪ NÚT", "ĐẾN NÚT", "z từ (m)", "z đến (m)", "ĐẦU PHUN, HỌNG", "K", "z đầu phun (m)", "P tại nút đầu (MPa)", "q đầu phun (l/s)", "HỆ SỐ CÂN BẰNG", "Q NHẬP (l/s)", "Q ĐOẠN (l/s)", "DN", "d trong (mm)", "L (m)", "SỐ CÚT", "SỐ TÊ", "SỐ VAN CHẶN", "SỐ VAN 1 CHIỀU", "Ltđ (m)", "v (m/s)", "i (MPa/m)", "ΔP ỐNG (MPa)", "ΔP VAN BÁO ĐỘNG, RỌ HÚT (MPa)", "ρg.Δz (MPa)", "P NÚT CUỐI (MPa)", "z đầu phun TB (m)", "CĂN CỨ"]
RTL = [5, 11, 11, 7.5, 7.5, 11, 8, 8, 9, 8, 8.5, 8.5, 8.5, 6, 8, 8, 6, 6, 6.5, 7, 7.5, 7, 9.5, 9, 11, 9, 9.5, 8.5, 24]
FTL = [None, None, None, "0.00", "0.00", None, "0.0000", "0.00", "0.0000", "0.000", "0.000", "0.000", "0.000", "0", "0.0", "0.00", "0", "0", "0", "0", "0.0", "0.00", "0.000000", "0.0000", "0.0000", "0.0000", "0.0000", "0.00", None]
TEN, DEM = {}, {}
def nhan(n, pre, ph):
    if n in ph: return ph[n][0]
    if n not in TEN: DEM[pre] = DEM.get(pre, 0) + 1; TEN[n] = f"{pre}{DEM[pre]}"
    return TEN[n]
TEN[PA] = "BƠM A1"
for n, x in zip(CAT_NK, ("G-VB", "G-VC", "G-HK")): TEN[n] = x
for n, x in zip(CAT_NX, ("G-VX", "G-HX")): TEN[n] = x
def dau_bang(t): t.hang(COT, True, NDAU, cao=66, co=8)
BANG_JS = {}
def khoi(t, b, ph, pre, p0ref, tieu, ma, eq=None):
    """Ghi một khối; gắn b['o'] = (P, Q, z) địa chỉ ô kết quả."""
    t.gop(tieu, 10.5, True, NKH); P = Q = Z = None; js = []; g = V["g"]; i = 0; cho = None; nut = None; A = lambda c, r: f"{c}{r}"
    def ghi(v, nen=None): return t.hang(v, fmt=FTL, can=["center"] * 28 + ["left"], co=9, nen=nen)
    def loc(x): return x.split("!")[1].replace("$", "") if x.startswith(f"'{t.ten}'!") else x
    for k, e in b["chuoi"]:
        r = t.r
        if k == "phun":
            cho = e; continue
        i += 1; v = [None] * 29; v[0] = i
        if k == "nhap":
            n = nut or e["ket"]; v[1] = nhan(n, pre, ph); v[2] = f"nhập khối {e['ma']}"; v[3] = round(n[2], 3); pb, qb, zb_ = e["o"]; z = A("D", r)
            if P is None: v[8] = f"={pb}"; v[10] = 1; v[11] = f"={qb}"; v[12] = f"=L{r}"; v[27] = f"={zb_}"
            else:
                v[8] = f"=MAX({P},{pb})"; v[10] = f"=SQRT((I{r}-{g}*({Z}-{z}))/({P}-{g}*({Z}-{z})))"; v[11] = f"={qb}*SQRT((I{r}-{g}*({zb_}-{z}))/({pb}-{g}*({zb_}-{z})))"; v[12] = f"={Q}*K{r}+L{r}"; v[27] = f"=({Z}*{Q}*K{r}+{zb_}*L{r})/M{r}"
            v[28] = "Cân bằng áp suất tại nút"; ghi(v, NKQ); P, Q, Z = A("I", r), A("M", r), A("AB", r); nut = n; continue
        pk = e["pk"]; v[1], v[2], v[3], v[4] = nhan(e["tu"], pre, ph), nhan(e["den"], pre, ph), round(e["tu"][2], 3), round(e["den"][2], 3)
        if cho is not None:
            ma_d, K_, zd = ph[cho]; v[5] = ma_d; v[6] = f"={p0ref(ma_d)[1]}"; v[7] = zd; v[9] = f"=10*G{r}*SQRT(I{r}+{g}*(D{r}-H{r}))"
            if P is None: v[8] = f"={p0ref(ma_d)[0]}-{g}*(D{r}-H{r})"; v[12] = f"=J{r}"; v[27] = f"=H{r}"
            else: v[8] = f"={P}"; v[12] = f"={Q}+J{r}"; v[27] = f"=({Z}*{Q}+H{r}*J{r})/M{r}"
            cho = None
        else: v[8] = f"={P}"; v[12] = f"={Q}"; v[27] = f"={Z}"
        v[13] = e["DN"]; v[14] = f"=VLOOKUP(N{r},{TB},2,FALSE)"; v[15] = round(e["L"], 2)
        for c, q in zip((16, 17, 18, 19), ("cut", "te", "chan", "mc")): v[c] = pk[q]
        v[20] = f"=Q{r}*VLOOKUP(N{r},{TB},3,FALSE)+R{r}*VLOOKUP(N{r},{TB},4,FALSE)+S{r}*VLOOKUP(N{r},{TB},5,FALSE)+T{r}*VLOOKUP(N{r},{TB},6,FALSE)"
        v[21] = f"=4*M{r}/1000/(PI()*(O{r}/1000)^2)"; v[22] = f"=6.05E4*(M{r}*60)^1.85/({V['C']}^1.85*O{r}^4.87)"; v[23] = f"=W{r}*(P{r}+U{r})"
        v[24] = f"={V['e%d' % e['DN']]}*M{r}^2*{g}" if pk["bd"] else f"={V['kro']}*V{r}^2/19.62*{g}" if pk["ro"] else 0
        v[25] = f"={g}*(D{r}-E{r})"; v[26] = f"=I{r}+X{r}+Y{r}+Z{r}"; v[28] = "TCVN 7336:2021, Phụ lục B" + ("; qua van báo động" if pk["bd"] else ""); ghi(v); P, Q, Z = A("AA", r), A("M", r), A("AB", r); nut = e["den"]
        js.append((r, e))
    b["o"] = tuple(t.ref(re.match(r"[A-Z]+", x)[0], re.search(r"\d+", x)[0]) for x in (P, Q, Z)); b["ma"] = ma; BANG_JS[ma] = (t.ten, js); t.r += 1
def ten_khoi(b, ca):
    s = b["chuoi"]
    if s[0][0] == "nhap": return None
    m = CA[ca]["ph"][s[0][1]][0]
    lap = f" (dùng chung cho {len(b['lap'])} nhánh giống nhau)" if len(b["lap"]) > 1 else ""
    if m[0] == "K": n = f"Trong giá, kệ {m[:2]}, {'tầng trên' if m[2] == 'T' else 'tầng dưới'}, hàng {m[3]}"; return n + (" và toàn bộ tuyến về ống góp" if any(k == "doan" and e["pk"]["bd"] for k, e in s) else " đến ống đứng") + lap
    if m[0] == "M": return "Dưới mái, nhánh " + m[:3] + (", ống chính và tuyến về ống góp" if any(k == "doan" and e["pk"]["bd"] for k, e in s) else "") + lap
    if m[0] == "X": return "Nhánh " + m[:3] + (", ống chính và tuyến về ống góp" if any(k == "doan" and e["pk"]["bd"] for k, e in s) else "") + lap
    return "Họng " + m + (" và tuyến về ống góp" if any(k == "nhap" for k, _ in s) else "") + lap
def p0ref(m): return (P0R["K"], V["K_g"]) if m[0] == "K" else (P0R["M"], V["K_m"]) if m[0] == "M" else (P0R["X"], V["K_nx"]) if m[0] == "X" else (V["p_nx"], P0R["HX"]) if m[:2] == "NX" else (V["p_nk"], P0R["HK"])
P0R = {}
# thứ tự sheet
S_G = Trang("NK-TRONG GIA", "NHÀ KHO: ĐẦU PHUN TRONG GIÁ ĐỠ, TCVN 14496:2025 mục 6", RTL); S_M = Trang("NK-MAI", "NHÀ KHO: ĐẦU PHUN DƯỚI MÁI, TCVN 14496:2025 mục 6.13, 6.14", RTL); S_T = Trang("NK-TONG HOP", "NHÀ KHO: CÂN BẰNG TẠI ỐNG GÓP CỤM VAN, TUYẾN VỀ TRẠM BƠM", RTL)
S_X = Trang("NX", "NHÀ XƯỞNG: SPRINKLER DƯỚI MÁI, TCVN 7336:2021", RTL); S_H = Trang("HONG NUOC", "HỌNG NƯỚC CHỮA CHÁY TRONG NHÀ, QCVN 10:2025/BCA PHỤ LỤC H.2", RTL); S_N = Trang("NGOAI NHA", "MẠNG CẤP NƯỚC CHỮA CHÁY NGOÀI NHÀ, QCVN 10:2025/BCA PHỤ LỤC H.1", [7, 22, 12, 12, 12, 9, 9, 9, 9, 11, 13, 12, 12, 12, 12, 12, 40])
# bảng nhỏ trên sheet có cột hẹp: gộp cột
def dong_gop(t, v, rong, dam=False, nen=None, fmt=None, kq=None, co=10, nhap=None):
    w = t.ws; c0 = 1; lo = 1; ra = []
    for i, (x, n) in enumerate(zip(v, rong)):
        for c in range(c0, c0 + n): w.cell(t.r, c).border = VIEN
        if n > 1: w.merge_cells(start_row=t.r, start_column=c0, end_row=t.r, end_column=c0 + n - 1)
        c = w.cell(t.r, c0, x); num = isinstance(x, (int, float)) or isinstance(x, str) and x.startswith("="); c.font = Font(name=F, size=co, bold=dam or i == kq); c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center" if num or dam and nen == NDAU or len(str(x or "")) < 14 and i != 1 else "left")
        if nen: c.fill = nen
        if kq == i: c.fill = NKQ
        if nhap == i: c.fill = NNHAP
        if fmt and num: c.number_format = fmt
        wd = sum(w.column_dimensions[CL(k)].width for k in range(c0, c0 + n))
        if isinstance(x, str) and not num: lo = max(lo, math.ceil(len(x) * 1.08 / wd))
        ra.append(CL(c0)); c0 += n
    w.row_dimensions[t.r].height = max(15, 13.2 * lo); t.r += 1; return t.r - 1, ra
RG = [1, 9, 2, 3, 2, 12]
def bang_ts(t, ds, tieu):
    t.gop(tieu, 11, True, NKH); dong_gop(t, DTS, RG, True, NDAU); ra = {}
    for i, (k, ten, kh, gt, d, cc, *f) in enumerate(ds, 1):
        gt = gt(ra) if callable(gt) else gt; r, c = dong_gop(t, [i, ten, kh, gt, d, cc], RG, fmt=f[0] if f else "0.00", kq=3 if len(f) > 1 and f[1] else None); ra[k] = t.ref(c[3], r)
    t.r += 1; return ra
# ---- NK trong giá
g1 = bang_ts(S_G, [
    ("Q", "Lưu lượng tối thiểu của đầu phun trong giá, Q = A.B.n.i", "Qg", f"={V['A_g']}*{V['B_g']}*{V['n_g']}*{V['i_gt']}", "l/s", "TCVN 14496:2025, 6.10; i của bước tấm chắn lớn nhất"), ("Qr", "Lưu lượng nếu lấy i riêng từng tầng", "", f"={V['A_g']}*{V['B_g']}*({V['i_gt']}+{V['i_gd']})", "l/s", "TCVN 14496:2025, 6.10, Bảng 6"),
    ("S5", "Diện tích bảo vệ một đầu phun, kệ K5, S = b.B/2", "S", f"={V['b_g']}*{V['B_g']}/2", "m²", "Hai hàng đầu phun so le nửa bước"), ("S5s", "So với diện tích lớn nhất", "", lambda a: sosanh(a["S5"], V["S_g"], 2, False), "m²", "TCVN 14496:2025, Bảng 4"), ("S8", "Diện tích bảo vệ một đầu phun, kệ đôi 2,4 m", "S", f"={V['b_g']}*{V['B_8']}/2", "m²", "Hai hàng đầu phun so le nửa bước"),
    ("P0", "Áp suất tại đầu phun bất lợi, P = 0,1.(i/i0,1)²", "P1", f"=MAX(0.1,0.1*({V['i_gt']}/{V['i01']})^2)", "MPa", "TCVN 14496:2025, Bảng 4, Bảng 6; không nhỏ hơn 0,1 MPa", "0.0000", 1), ("q1", "Lưu lượng đầu phun bất lợi, q = 10.K.√P", "q1", lambda a: f"=10*{V['K_g']}*SQRT({a['P0']})", "l/s", "TCVN 7336:2021, Phụ lục B", "0.000"),
    ("i5", "Cường độ trung bình tại đầu phun bất lợi kệ K5, q1/S", "i", lambda a: f"={a['q1']}/{a['S5']}", "l/s.m²", "Kiểm tra", "0.000"), ("i5s", "So với cường độ yêu cầu", "", lambda a: sosanh(a["i5"], V["i_gt"], 2), "l/s.m²", "TCVN 14496:2025, Bảng 6")], "1. Thông số tính toán")
P0R["K"] = g1["P0"]
g2 = bang_ts(S_M, [
    ("Q", "Lưu lượng tối thiểu dưới mái, Q = i.F", "Qm", f"={V['i_m']}*{V['F_m']}", "l/s", "TCVN 14496:2025, 6.14"), ("F", "Diện tích khu tính toán, n.S", "F", f"={V['n_m']}*{V['S_m']}", "m²", "Mặt bằng, trùm đoạn giá đỡ 15 m"), ("Fs", "So với diện tích tối thiểu", "", lambda a: sosanh(a["F"], V["F_m"], 0), "m²", "TCVN 14496:2025, 6.14"),
    ("q1", "Lưu lượng đầu phun bất lợi, q = i.S", "q1", f"={V['i_m']}*{V['S_m']}", "l/s", "TCVN 14496:2025, 6.14", "0.000"), ("P0", "Áp suất tại đầu phun bất lợi, P = (q/10K)²", "P1", lambda a: f"=MAX(0.1,({a['q1']}/(10*{V['K_m']}))^2)", "MPa", "TCVN 7336:2021, Phụ lục B; không nhỏ hơn 0,1 MPa", "0.0000", 1)], "1. Thông số tính toán")
P0R["M"] = g2["P0"]
g3 = bang_ts(S_X, [
    ("S", "Diện tích bảo vệ lớn nhất của một đầu phun, a.b", "S", f"={V['bx_nx']}*{V['by_nx']}", "m²", "Mặt bằng sprinkler NX"), ("Ss", "So với diện tích lớn nhất", "", lambda a: sosanh(a["S"], V["Smax_nx"], 1, False), "m²", "TCVN 7336:2021, Bảng 1"), ("F", "Diện tích khu tính toán 12,0 x 13,7 m", "F", "=12*13.7", "m²", "Mặt bằng sprinkler NX"), ("Fs", "So với diện tích tính", "", lambda a: sosanh(a["F"], V["F_nx"], 1), "m²", "TCVN 7336:2021, Bảng 3"),
    ("qi", "Lưu lượng một đầu phun theo cường độ, i.S", "", lambda a: f"={V['i_nx']}*{a['S']}", "l/s", "TCVN 7336:2021, Bảng 3", "0.000"), ("qQ", "Lưu lượng một đầu phun để tổng không nhỏ hơn Qmin, Qmin/n", "", f"={V['Q_nx']}/{V['n_nx']}", "l/s", "TCVN 7336:2021, Bảng 3", "0.000"), ("q1", "Lưu lượng đầu phun bất lợi", "q1", lambda a: f"=MAX({a['qi']},{a['qQ']})", "l/s", "Trị số lớn hơn", "0.000"),
    ("P0", "Áp suất tại đầu phun bất lợi, P = (q/10K)²", "P1", lambda a: f"=MAX(0.1,({a['q1']}/(10*{V['K_nx']}))^2)", "MPa", "TCVN 7336:2021, Phụ lục B; không nhỏ hơn 0,1 MPa", "0.0000", 1), ("i", "Cường độ tại đầu phun bất lợi, q1/S", "i", lambda a: f"={a['q1']}/{a['S']}", "l/s.m²", "Kiểm tra", "0.000"), ("is", "So với cường độ yêu cầu", "", lambda a: sosanh(a["i"], V["i_nx"], 2), "l/s.m²", "TCVN 7336:2021, Bảng 3")], "1. Thông số tính toán")
P0R["X"] = g3["P0"]
g4 = bang_ts(S_H, [
    ("tx", "NX: chiều cao tia nước đặc chọn so với chiều cao mái", "", sosanh(V["tia_nx"], V["h_nx"], 1), "m", "QCVN 10:2025/BCA, H.2.7"), ("tk", "NK: chiều cao tia nước đặc chọn so với chiều cao mái", "", sosanh(V["tia_nk"], V["h_nk"], 1), "m", "QCVN 10:2025/BCA, H.2.7"), ("qx", "NX: lưu lượng một tia so với tối thiểu", "", sosanh(V["q_nx"], V["qt"], 1), "l/s", "QCVN 10:2025/BCA, Bảng H.6, H.7"), ("qk", "NK: lưu lượng một tia so với tối thiểu", "", sosanh(V["q_nk"], V["qt"], 1), "l/s", "QCVN 10:2025/BCA, Bảng H.6, H.7"),
    ("KX", "Hệ số lưu lượng quy đổi của họng kèm vòi, lăng, NX: K = q/(10√P)", "K", f"={V['q_nx']}/(10*SQRT({V['p_nx']}))", "l/(s·MPa^½·10)", "Bảng H.7", "0.0000"), ("KK", "Hệ số lưu lượng quy đổi của họng kèm vòi, lăng, NK", "K", f"={V['q_nk']}/(10*SQRT({V['p_nk']}))", "l/(s·MPa^½·10)", "Bảng H.7", "0.0000"),
    ("rx", "NX: bán kính phục vụ = 0,9.vòi + √[Rđ² - (H - 1,35)²]", "R", f"=0.9*{V['vn']}+SQRT({V['tia_nx']}^2-({V['h_nx']}-1.35)^2)", "m", "QCVN 10:2025/BCA, H.2.7", "0.0"), ("rk", "NK: bán kính phục vụ = 0,9.vòi + √[Rđ² - (H - 1,35)²]", "R", f"=0.9*{V['vn']}+SQRT({V['tia_nk']}^2-({V['h_nk']}-1.35)^2)", "m", "QCVN 10:2025/BCA, H.2.7", "0.0")], "1. Chọn họng, tia nước đặc, bán kính phục vụ")
P0R["HX"], P0R["HK"] = g4["KX"], g4["KK"]
# ---- các khối thuỷ lực
def chon(b, ca):
    s = b["chuoi"]; m = CA[ca]["ph"][s[0][1]][0] if s[0][0] == "phun" else ""
    return S_T if not m and ca != "NX" else S_X if not m else S_G if m[0] == "K" else S_M if m[0] == "M" else S_X if m[0] == "X" else S_H
TIEU = {"K8": "TRƯỜNG HỢP 1: CHÁY TẠI KỆ K8 (kệ đôi xa cụm van nhất)", "K5": "TRƯỜNG HỢP 2: CHÁY TẠI KỆ K5 (kệ rộng nhất, B = 2,8 m)", "NX": "CHÁY TẠI GÓC ĐÔNG - NAM NHÀ XƯỞNG"}
for ca in ("K8", "K5", "NX"):
    da = set(); dem_k = {}
    for b in CA[ca]["kh"]:
        t = chon(b, ca)
        if t is S_H and ca == "K5": b["o"], b["ma"] = next((x["o"], x["ma"]) for x in CA["K8"]["kh"] if ten_khoi(x, "K8") == ten_khoi(b, "K5")); continue
        if t not in da: da.add(t); t.gop(f"{TIEU[ca]}. BẢNG THUỶ LỰC", 11.5, True); dau_bang(t)
        pre = {S_G.ten: "G", S_M.ten: "M", S_T.ten: "C", S_X.ten: "X", S_H.ten: "H"}[t.ten]; dem_k[t.ten] = dem_k.get(t.ten, 0) + 1; ma = f"{ca}-{pre}{dem_k[t.ten]}"
        khoi(t, b, CA[ca]["ph"], pre, p0ref, f"Khối {ma}. " + (ten_khoi(b, ca) or ("Ống góp cụm van, tuyến cấp 2 (tuyến cấp 1 ngắt), đến miệng đẩy bơm A1" if ca != "NX" else "Ống góp NX, tuyến cấp 2 (tuyến cấp 1 ngắt), đến miệng đẩy bơm A1")), ma)
def khoi_he(ca, c0):   # khối chốt tại ống góp của hệ có ký tự đầu c0
    return next(b for b in CA[ca]["kh"] if b["ket"] in CAT_NK + CAT_NX and b["chuoi"][0][0] == "phun" and (CA[ca]["ph"][b["chuoi"][0][1]][0][0] == c0))
def o_nhap(ca, c0):
    """Ô lưu lượng nhập của hệ c0 ở khối cuối, đã nhân các hệ số cân bằng phía sau."""
    b = CA[ca]["b"]; t = wb[S_T.ten if ca != "NX" else S_X.ten]; ma = khoi_he(ca, c0)["ma"]; rs = [r for r in range(1, t.max_row + 1) if t.cell(r, 3).value == f"nhập khối {ma}"]; r = rs[-1]; he = []
    k = r + 1
    while t.cell(k, 1).value is not None:
        if str(t.cell(k, 3).value).startswith("nhập khối"): he.append(f"'{t.title}'!$K${k}")
        k += 1
    return f"'{t.title}'!$L${r}" + "".join("*" + h for h in he)
QC = {ca: CA[ca]["b"]["o"][1] for ca in CA}; PC = {ca: CA[ca]["b"]["o"][0] for ca in CA}
def tong_nk(ca): return [("g" + ca, f"Lưu lượng đầu phun trong giá, trường hợp {ca}", "Q", "=" + o_nhap(ca, "K"), "l/s", "Sau cân bằng tại ống góp", "0.00"), ("gs" + ca, "So với lưu lượng tối thiểu A.B.n.i", "", lambda a: sosanh(a["g" + ca], g1["Q"], 1), "l/s", "TCVN 14496:2025, 6.10"), ("m" + ca, f"Lưu lượng đầu phun dưới mái, trường hợp {ca}", "Q", "=" + o_nhap(ca, "M"), "l/s", "Sau cân bằng tại ống góp", "0.00"), ("ms" + ca, "So với lưu lượng tối thiểu i.F", "", lambda a: sosanh(a["m" + ca], g2["Q"], 1), "l/s", "TCVN 14496:2025, 6.14"),
    ("h" + ca, f"Lưu lượng hai họng nước, trường hợp {ca}", "Q", "=" + o_nhap(ca, "N"), "l/s", "Sau cân bằng tại ống góp", "0.00"), ("t" + ca, f"Tổng lưu lượng cụm bơm A, trường hợp {ca}", "Q", "=" + QC[ca], "l/s", "TCVN 14496:2025, 6.13; QCVN 10:2025/BCA, H.2.1", "0.00", 1), ("p" + ca, f"Áp suất tại miệng đẩy bơm A1, trường hợp {ca}", "P", "=" + PC[ca], "MPa", "Khối cuối của trường hợp", "0.0000", 1), ("d" + ca, "Chênh lệch tổng các nhánh so với lưu lượng về bơm", "", lambda a: f"=ABS({a['g' + ca]}+{a['m' + ca]}+{a['h' + ca]}-{a['t' + ca]})", "l/s", "Cân bằng lưu lượng tại nút", "0.000")]
g5 = bang_ts(S_T, tong_nk("K8") + tong_nk("K5"), "TỔNG HỢP LƯU LƯỢNG, ÁP SUẤT NHÀ KHO")
g6 = bang_ts(S_X, [("s", "Lưu lượng sprinkler", "Q", "=" + o_nhap("NX", "X"), "l/s", "Sau cân bằng tại ống góp", "0.00"), ("ss", "So với lưu lượng tối thiểu", "", lambda a: sosanh(a["s"], V["Q_nx"], 1), "l/s", "TCVN 7336:2021, Bảng 3"), ("h", "Lưu lượng hai họng nước", "Q", "=" + o_nhap("NX", "N"), "l/s", "Sau cân bằng tại ống góp", "0.00"), ("t", "Tổng lưu lượng cụm bơm A khi cháy nhà xưởng", "Q", "=" + QC["NX"], "l/s", "Khối cuối", "0.00", 1), ("p", "Áp suất tại miệng đẩy bơm A1", "P", "=" + PC["NX"], "MPa", "Khối cuối", "0.0000", 1)], "TỔNG HỢP LƯU LƯỢNG, ÁP SUẤT NHÀ XƯỞNG")

# ---------------------------------------------------------------- NGOÀI NHÀ: Hardy - Cross
LEN = lambda *p: round(sum(math.dist(a, b) for a, b in zip(p, p[1:])), 2); VG = B.VONG; T4, T5, T3 = (182.8, 64), (156, 111.2), (130.4, 33.2)
# đoạn: tên, từ, đến, L, cút, tê, van chặn, vòng I (+1/-1), vòng II, Q ban đầu
NH = [("N1", "A", "H", LEN(VG["A1"], VG["H"]), 0, 1, 3, 1, 0, 24.0), ("N2", "A", "D", LEN(VG["A1"], VG["B"], VG["C"], VG["D"]), 2, 1, 5, -1, 0, 16.0), ("N3", "H", "D", LEN(VG["H"], VG["D"]), 0, 1, 2, 1, -1, 7.0), ("N4", "D", "T3", LEN(VG["D"], T3), 0, 0, 0, 0, -1, 23.0), ("N5", "T3", "T4", LEN(T3, VG["E"], T4), 1, 0, 1, 0, -1, 9.666667), ("N6", "T5", "T4", LEN(T4, VG["F"], T5), 1, 0, 1, 0, 1, 3.666666), ("N7", "H", "T5", LEN(T5, VG["G"], VG["H"]), 1, 1, 2, 0, 1, 17.0)]
t = S_N
RN = [1, 4, 1, 2, 2, 7]
t.gop("1. Lưu lượng, sơ đồ tính", 11, True, NKH); dong_gop(t, DTS, RN, True, NDAU)
def tn(tt, ten, kh, gt, d, cc, f="0.00", kq=False): r, c = dong_gop(t, [tt, ten, kh, gt, d, cc], RN, fmt=f, kq=3 if kq else None); return t.ref(c[3], r)
q_tru = tn(1, "Lưu lượng một trụ, ba trụ T3, T4, T5 xa trạm bơm nhất hoạt động đồng thời", "q", f"={V['q_ng']}/3", "l/s", "QCVN 10:2025/BCA, Bảng H.3; tổng 40 l/s", "0.000")
DNV = tn(2, "Đường kính mạng vòng", "DN", B.DN_VONG, "mm", "QCVN 10:2025/BCA, H.1.4.5: không nhỏ hơn 100 mm", "0")
dtr = tn(3, "Đường kính trong", "d", f"=VLOOKUP({DNV},{TB},2,FALSE)", "mm", "Sheet ĐẦU VÀO, mục 7", "0.0"); ht = tn(4, "Tổn thất trong trụ DN100 và ống nhánh đến mặt đất, ở lưu lượng một trụ", "ht", 1.5, "m", "Trị số thiết kế cho trụ nổi DN100")
t.gop("Nút: A - điểm nối hai ống đẩy bơm B (33,2; 96,8); H (129,8; 96,8); D (129,8; 33,2); T3, T4, T5 - điểm nối trụ trên vòng. Vòng I: A - H - D - A. Vòng II: H - T5 - T4 - T3 - D - H. Chiều dương theo kim đồng hồ.", 10, False); t.r += 1
t.gop("2. Trường hợp 1: mạng làm việc đủ. Cân bằng vòng theo Hardy - Cross, h = S.Q^1,85; ΔQ = -Σh / Σ(1,85.|h/Q|)", 11, True, NKH)
t.hang(["TT", "ĐOẠN", "TỪ", "ĐẾN", "L (m)", "CÚT", "TÊ", "VAN", "VÒNG I", "VÒNG II", "Ltđ (m)", "S (m/(l/s)^1,85)", "Q BAN ĐẦU (l/s)", "", "", "", "CĂN CỨ"], True, NDAU, cao=42, co=9); r0 = t.r
for i, (n, a, b_, L, cu, te, va, v1, v2, q0) in enumerate(NH, 1):
    r = t.r; t.hang([i, n, a, b_, round(L, 2), cu, te, va, v1, v2, f"=F{r}*VLOOKUP({DNV},{TB},3,FALSE)+G{r}*VLOOKUP({DNV},{TB},4,FALSE)+H{r}*VLOOKUP({DNV},{TB},5,FALSE)", f"=6.05E4*60^1.85/({V['C']}^1.85*{dtr}^4.87)*(E{r}+K{r})/{V['g']}", round(q0, 6), None, None, None, "Hazen - Williams"], fmt=[None] * 4 + ["0.00"] + [None] * 5 + ["0.0", "0.000000", "0.000"] + [None] * 4, can=["center"] * 16 + ["left"], co=9.5)
r1 = t.r - 1; t.r += 1; qcot = f"M{r0}:M{r1}"; SL = 10; dau_q = [f"$M${r}" for r in range(r0, r1 + 1)]
t.gop("Các bước lặp (lưu lượng từng đoạn, l/s; dấu dương theo chiều TỪ - ĐẾN)", 10, True)
t.hang(["BƯỚC"] + [x[0] for x in NH] + ["", "Σh VÒNG I", "Σh VÒNG II", "ΔQ I", "ΔQ II", "", "", "", "GHI CHÚ"], True, NDAU, cao=28, co=9); q = dau_q
for k in range(SL):
    r = t.r; h = lambda i, r_: f"$L${r0 + i}*ABS({CL(2 + i)}{r_})^0.85*{CL(2 + i)}{r_}"; m = lambda i, r_: f"1.85*$L${r0 + i}*ABS({CL(2 + i)}{r_})^0.85"
    v = [k] + [f"={x}" if k == 0 else f"={CL(2 + i)}{r - 1}+$I${r0 + i}*L{r - 1}+$J${r0 + i}*M{r - 1}" for i, x in enumerate(q)] + [None, "=" + "+".join(f"$I${r0 + i}*{h(i, r)}" for i in range(7)), "=" + "+".join(f"$J${r0 + i}*{h(i, r)}" for i in range(7)), f"=-J{r}/(" + "+".join(f"ABS($I${r0 + i})*{m(i, r)}" for i in range(7)) + ")", f"=-K{r}/(" + "+".join(f"ABS($J${r0 + i})*{m(i, r)}" for i in range(7)) + ")", None, None, None, "" if k else "Lưu lượng ban đầu, thoả cân bằng tại nút"]
    t.hang(v, fmt=["0"] + ["0.000"] * 7 + [None] + ["0.00000"] * 4 + [None] * 4, can=["center"] * 16 + ["left"], co=9.5)
rc = t.r - 1; t.r += 1; Q_ = [f"{CL(2 + i)}{rc}" for i in range(7)]; h_ = [f"$L${r0 + i}*ABS({Q_[i]})^0.85*{Q_[i]}" for i in range(7)]
t.gop("Tổn thất từ điểm A đến các trụ, cân bằng nút", 10.5, True, NKH); dong_gop(t, DTS, RN, True, NDAU)
h3 = tn(1, "Tổn thất A - D - T3", "h", f"={h_[1]}+{h_[3]}", "m", "Đoạn N2, N4", "0.000"); h4 = tn(2, "Tổn thất A - H - T5 - T4", "h", f"={h_[0]}+{h_[6]}+{h_[5]}", "m", "Đoạn N1, N7, N6", "0.000"); h5 = tn(3, "Tổn thất A - H - T5", "h", f"={h_[0]}+{h_[6]}", "m", "Đoạn N1, N7", "0.000"); hm1 = tn(4, "Tổn thất lớn nhất, trường hợp 1", "h1", f"=MAX({h3},{h4},{h5})", "m", "", "0.000", True)
nA = tn(5, "Cân bằng nút A: N1 + N2", "", f"={Q_[0]}+{Q_[1]}", "l/s", "Bằng 40 l/s", "0.000"); tn(6, "Lưu lượng đến trụ T4: N5 + N6", "", f"={Q_[4]}+{Q_[5]}", "l/s", "Bằng lưu lượng một trụ", "0.000"); tn(7, "Vận tốc lớn nhất", "v", f"=4*MAX({','.join('ABS(' + x + ')' for x in Q_)})/1000/(PI()*({dtr}/1000)^2)", "m/s", "", "0.00"); t.r += 1
t.gop("3. Trường hợp 2: ngắt đoạn quanh nút H (đóng van V-N11, V-N12, V-N13), toàn bộ lưu lượng đi theo nhánh Tây - Nam", 11, True, NKH)
t.hang(["TT", "ĐOẠN", "TỪ", "ĐẾN", "L (m)", "CÚT", "TÊ", "VAN", "", "", "Ltđ (m)", "Q (l/s)", "v (m/s)", "h (m)", "", "", "CĂN CỨ"], True, NDAU, cao=28, co=9); r2 = t.r
for i, (n, a, b_, L, cu, te, va, qf) in enumerate([("N2", "A", "D", NH[1][3], 2, 1, 5, f"={V['q_ng']}"), ("N4", "D", "T3", NH[3][3], 0, 0, 0, f"={V['q_ng']}"), ("N5", "T3", "T4", NH[4][3], 1, 0, 1, f"=2*{q_tru}"), ("N6", "T4", "T5", NH[5][3], 1, 0, 1, f"={q_tru}")], 1):
    r = t.r; t.hang([i, n, a, b_, round(L, 2), cu, te, va, None, None, f"=F{r}*VLOOKUP({DNV},{TB},3,FALSE)+G{r}*VLOOKUP({DNV},{TB},4,FALSE)+H{r}*VLOOKUP({DNV},{TB},5,FALSE)", qf, f"=4*L{r}/1000/(PI()*({dtr}/1000)^2)", f"=6.05E4*(60*L{r})^1.85/({V['C']}^1.85*{dtr}^4.87)*(E{r}+K{r})/{V['g']}", None, None, "QCVN 10:2025/BCA, H.1.4.5"], fmt=[None] * 4 + ["0.00"] + [None] * 5 + ["0.0", "0.000", "0.00", "0.000"] + [None] * 3, can=["center"] * 16 + ["left"], co=9.5)
r3 = t.r - 1; dong_gop(t, DTS, RN, True, NDAU); hm2 = tn(1, "Tổn thất từ A đến trụ T5, trường hợp 2", "h2", f"=SUM(N{r2}:N{r3})", "m", "", "0.000", True); hmx = tn(2, "Tổn thất tính toán của mạng, trị số lớn hơn", "hm", f"=MAX({hm1},{hm2})", "m", "QCVN 10:2025/BCA, H.1.4.5", "0.000", True); HA = tn(3, "Cột áp yêu cầu tại điểm A, tính tới cao độ mặt đường", "HA", f"={V['htd']}+{ht}+{hmx}", "m", "Htd + ht + hm", "0.00", True)

# ---------------------------------------------------------------- BƠM
def duong(u, v, he, dong):   # đường đi trong trạm bơm, gộp theo DN
    from collections import deque
    canh, _ = B.mang(DONG0 + dong); ke = defaultdict(list)
    for c in canh:
        if c["he"] in he and not c.get("bom"): ke[c["u"]].append((c["v"], c)); ke[c["v"]].append((c["u"], c))
    cha = {u: None}; q = deque([u])
    while q:
        n = q.popleft()
        for m, c in ke[n]:
            if m not in cha: cha[m] = (n, c); q.append(m)
    p = []; n = v
    while cha[n]: p.append((cha[n][0], n, cha[n][1])); n = cha[n][0]
    return p[::-1], ke
def rows_duong(p, ke, doi=None):   # theo chiều nước chảy; doi: nút nơi lưu lượng đổi
    ra = []; truoc = None
    for a, b_, c in p:
        pk = _pk_van(c)
        if truoc: 
            k = _khop(len(ke[a]), huong(*truoc), huong(a, b_))
            if k: pk[k] += 1
        if ra and ra[-1]["DN"] == c["DN"] and a != doi:
            e = ra[-1]; e["L"] += c["L"]; e["b"] = b_
            for k in pk: e["pk"][k] += pk[k]
        else: ra.append(dict(DN=c["DN"], L=c["L"], a=a, b=b_, pk=pk))
        truoc = (a, b_)
    return ra
NUT_GH = B._nut("TB", (8.55, 7.1, -1.9)); RH2 = B._nut("TB", (27.0, 8.0, -4.65)); HA1 = B._nut("TB", (6.4, 6.0, -1.9)); HB1 = B._nut("TB", (9.3, 6.0, -1.9)); NA_ = B._nut("TMB", (33.2, 96.8, B.ZN))
RB = [6, 24, 9, 9, 9, 8, 8, 8, 9, 9, 10, 10, 11, 11, 44]; DB = ["TT", "ĐOẠN", "Q (l/s)", "DN", "d trong (mm)", "L (m)", "CÚT", "TÊ", "VAN CHẶN", "VAN 1 CHIỀU", "Ltđ (m)", "v (m/s)", "h ỐNG (m)", "h RỌ HÚT (m)", "CĂN CỨ"]
def bang_hut(t, rs, ten, qs):
    t.hang(DB, True, NDAU, cao=30, co=9); r0 = t.r
    for i, (e, n, q) in enumerate(zip(rs, ten, qs), 1):
        r = t.r; pk = e["pk"]; t.hang([i, n, q, e["DN"], f"=VLOOKUP(D{r},{TB},2,FALSE)", round(e["L"], 2), pk["cut"], pk["te"], pk["chan"], pk["mc"], f"=G{r}*VLOOKUP(D{r},{TB},3,FALSE)+H{r}*VLOOKUP(D{r},{TB},4,FALSE)+I{r}*VLOOKUP(D{r},{TB},5,FALSE)+J{r}*VLOOKUP(D{r},{TB},6,FALSE)", f"=4*C{r}/1000/(PI()*(E{r}/1000)^2)", f"=6.05E4*(60*C{r})^1.85/({V['C']}^1.85*E{r}^4.87)*(F{r}+K{r})/{V['g']}", f"={V['kro']}*L{r}^2/19.62" if pk["ro"] else 0, "Hazen - Williams; h = ζ.v²/2g"], fmt=[None, None, "0.00", "0", "0.0", "0.00", "0", "0", "0", "0", "0.0", "0.00", "0.000", "0.000", None], can=["center", "left"] + ["center"] * 12 + ["left"])
    return f"SUM(M{r0}:N{t.r - 1})", t.r - 1
RBG = [1, 5, 1, 2, 1, 5]
def bom(ten, tieu, ma):
    t = Trang(ten, tieu, RB); ra = {}
    def d(k, tt, tn_, kh, gt, dv_, cc, f="0.00", kq=False, nhap=False): r, c = dong_gop(t, [tt, tn_, kh, gt, dv_, cc], RBG, fmt=f, kq=3 if kq else None, nhap=3 if nhap else None); ra[k] = t.ref(c[3], r); return ra[k]
    return t, d, ra
def dac_tinh(t, d, Q, H, Hb, Qb):
    t.gop("Đường đặc tính yêu cầu của bơm, H = H0 - k.Q²", 11, True, NKH); t.hang(["TT", "ĐIỂM LÀM VIỆC", "Q (l/s)", "Q (m³/h)", "H (m)", "", "", "", "", "", "", "", "", "", "CĂN CỨ"], True, NDAU, co=9); r = t.r
    t.hang([1, "Không tải, Q = 0", 0, f"=C{r}*3.6", f"=1.2*{H}"] + [None] * 9 + ["Cột áp không tải không lớn hơn 1,2 lần danh định"], fmt=[None, None, "0.0", "0.0", "0.0"] + [None] * 10); t.hang([2, "Danh định, 100 % Q", f"={Q}", f"=C{r + 1}*3.6", f"={H}"] + [None] * 9 + ["Thông số chọn"], fmt=[None, None, "0.0", "0.0", "0.0"] + [None] * 10); t.hang([3, "Quá tải, 150 % Q", f"=1.5*{Q}", f"=C{r + 2}*3.6", f"=E{r}-(E{r}-E{r + 1})*(C{r + 2}/C{r + 1})^2"] + [None] * 9 + ["Cột áp không nhỏ hơn 65 % danh định"], fmt=[None, None, "0.0", "0.0", "0.0"] + [None] * 10)
    t.r += 1; return t.ref("E", r), t.ref("E", r + 2)
DTB = DTS
pa_, ka = duong(RH2, HA1, ("TB-HUT",), ["V-S1"]); pb_, kb = duong(RH2, HB1, ("TB-HUT",), ["V-S1"]); ra_h = rows_duong(pa_, ka, NUT_GH); rb_h = rows_duong(pb_, kb, NUT_GH)
def ten_hut(rs, b): return [("Rọ hút ngăn 2 - ống góp hút" if i == 0 else f"Ống góp hút - nhánh {b}" if r["DN"] == 300 else f"Nhánh hút {b}") for i, r in enumerate(rs)]
tA, dA, A_ = bom("BOM A", "CỤM BƠM A: CẤP SPRINKLER VÀ HỌNG NƯỚC TRONG NHÀ", "A")
tA.gop("1. Yêu cầu", 11, True, NKH); dong_gop(tA, DTB, RBG, True, NDAU)
dA("Q8", 1, "Lưu lượng khi cháy nhà kho, kệ K8", "Q", "=" + QC["K8"], "l/s", "Sheet NK-TONG HOP"); dA("Q5", 2, "Lưu lượng khi cháy nhà kho, kệ K5", "Q", "=" + QC["K5"], "l/s", "Sheet NK-TONG HOP"); dA("QX", 3, "Lưu lượng khi cháy nhà xưởng", "Q", "=" + QC["NX"], "l/s", "Sheet NX"); dA("Qyc", 4, "Lưu lượng yêu cầu của bơm", "Qyc", f"=MAX({A_['Q8']},{A_['Q5']},{A_['QX']})", "l/s", "Trị số lớn nhất", kq=True)
dA("P8", 5, "Áp suất tại miệng đẩy, kệ K8", "P", "=" + PC["K8"], "MPa", "Sheet NK-TONG HOP, tuyến cấp 1 ngắt", "0.0000"); dA("P5", 6, "Áp suất tại miệng đẩy, kệ K5", "P", "=" + PC["K5"], "MPa", "Sheet NK-TONG HOP, tuyến cấp 1 ngắt", "0.0000"); dA("PX", 7, "Áp suất tại miệng đẩy, nhà xưởng", "P", "=" + PC["NX"], "MPa", "Sheet NX, tuyến cấp 1 ngắt", "0.0000"); dA("QH", 8, "Lưu lượng trên một ống hút khi hai cụm bơm A, B cùng chạy", "Q", f"={A_['Qyc']}+{V['q_ng']}", "l/s", "QCVN 10:2025/BCA, H.3.1: mỗi ống hút đủ lưu lượng lớn nhất"); tA.r += 1
tA.gop("2. Tổn thất ống hút, ngăn 1 ngừng, hút từ ngăn 2", 11, True, NKH); hs, _ = bang_hut(tA, ra_h, ten_hut(ra_h, "bơm A1"), [f"={A_['QH']}"] + [f"={A_['Qyc']}"] * (len(ra_h) - 1)); tA.r += 1
tA.gop("3. Cột áp, NPSH, chọn bơm", 11, True, NKH); dong_gop(tA, DTB, RBG, True, NDAU)
dA("hh", 1, "Tổng tổn thất ống hút", "hh", "=" + hs, "m", "Bảng mục 2", "0.000"); dA("pv", 2, "Cột áp tại miệng hút, mực nước thấp nhất", "Hh", f"={V['zt']}-{V['zb']}-{A_['hh']}", "m", "z mực nước - z trục bơm - hh")
for k, n, tt in (("8", "kệ K8", 3), ("5", "kệ K5", 4), ("X", "nhà xưởng", 5)): dA("H" + k, tt, f"Cột áp yêu cầu, {n}", "H", f"={A_['P' + k]}/{V['g']}+({V['zd']}-{V['zb']})-{A_['pv']}", "m", "Pđẩy/ρg + chênh cao - Hh")
dA("Hyc", 6, "Cột áp yêu cầu của bơm", "Hyc", f"=MAX({A_['H8']},{A_['H5']},{A_['HX']})", "m", "Trị số lớn nhất", kq=True); dA("Qn", 7, "Lưu lượng danh định chọn", "Qn", QN_A, "l/s", "Bằng 288 m³/h", nhap=True); dA("Hn", 8, "Cột áp danh định chọn", "Hn", HN_A, "m", "", nhap=True)
dA("sq", 9, "So sánh lưu lượng", "", sosanh(A_["Qn"], A_["Qyc"], 1), "l/s", "QCVN 10:2025/BCA, H.3.1"); dA("sh", 10, "So sánh cột áp", "", sosanh(A_["Hn"], A_["Hyc"], 1), "m", "QCVN 10:2025/BCA, H.3.1")
dA("np", 11, "NPSH sẵn có ở mực nước thấp nhất", "NPSHa", f"={V['pa']}-{V['ph']}+{A_['pv']}", "m", "pa/ρg - ph/ρg + Hh", kq=True); dA("nr", 12, "NPSH yêu cầu của bơm không lớn hơn", "NPSHr", 5.0, "m", "Yêu cầu đối với bơm", nhap=True); dA("ns", 13, "So sánh NPSH", "", sosanh(A_["np"], A_["nr"], 1), "m", "Không xâm thực")
dA("eta", 14, "Hiệu suất bơm tại điểm danh định", "η", .75, "", "Yêu cầu đối với bơm", nhap=True); dA("N", 15, "Công suất trục tại điểm danh định, N = ρg.Q.H/η", "N", f"=9.81*{A_['Qn']}*{A_['Hn']}/1000/{A_['eta']}", "kW", "", "0.0"); dA("N15", 16, "Công suất trục tại 150 % Q, η = 0,70", "N150", f"=9.81*1.5*{A_['Qn']}*(1.2*{A_['Hn']}-0.2*{A_['Hn']}*2.25)/1000/0.70", "kW", "", "0.0"); dA("Nd", 17, "Động cơ điện bơm A1 chọn", "Nđc", 75, "kW", "Không nhỏ hơn 1,1 lần công suất trục lớn nhất", "0", nhap=True); dA("Ns", 18, "So sánh công suất", "", sosanh(A_["Nd"], f"(1.1*MAX({A_['N']},{A_['N15']}))", 1), "kW", ""); dA("Ndi", 19, "Động cơ diesel bơm A2 chọn", "Nđc", 90, "kW", "Cùng Q, H với bơm A1; dự phòng theo QCVN 10:2025/BCA, H.3.1", "0", nhap=True); tA.r += 1
H0a, H15a = dac_tinh(tA, dA, A_["Qn"], A_["Hn"], None, None)
tA.gop("4. Bơm bù áp A3, áp suất khởi động, áp suất tĩnh", 11, True, NKH); dong_gop(tA, DTB, RBG, True, NDAU)
dA("Q3", 1, "Lưu lượng bơm bù áp", "Q", 1.0, "l/s", "Bằng 3,6 m³/h", nhap=True); dA("H3", 2, "Cột áp bơm bù áp", "H", 62, "m", "", "0", nhap=True); dA("N3", 3, "Công suất trục, η = 0,50", "N", f"=9.81*{A_['Q3']}*{A_['H3']}/1000/0.5", "kW", ""); dA("Nd3", 4, "Động cơ bơm bù áp chọn", "Nđc", 2.2, "kW", "", "0.0", nhap=True)
dA("pd", 5, "Áp suất dừng bơm bù áp, đo tại ống góp đẩy (+0,40)", "P", .54, "MPa", "Công tắc áp suất", "0.00", nhap=True); dA("pk", 6, "Áp suất khởi động bơm bù áp", "P", .48, "MPa", "Công tắc áp suất", "0.00", nhap=True); dA("p1", 7, "Áp suất khởi động bơm A1", "P", .42, "MPa", "Công tắc áp suất", "0.00", nhap=True); dA("p2", 8, "Áp suất khởi động bơm A2, trễ 10 s", "P", .36, "MPa", "Công tắc áp suất", "0.00", nhap=True)
dA("h3s", 9, "Cột áp bơm bù áp so với yêu cầu ở mực nước thấp nhất", "", sosanh(A_["H3"], f"({A_['pd']}/{V['g']}+0.4-{V['zt']})", 1), "m", "Pdừng/ρg + chênh cao")
dA("pt", 10, "Áp suất thuỷ tĩnh tại họng thấp nhất khi trực, z = +1,2", "P", f"={A_['pd']}-{V['g']}*({V['zh']}-0.4)", "MPa", "", "0.000"); dA("pts", 11, "So với giới hạn", "", sosanh(A_["pt"], "0.6", 2, False), "MPa", "QCVN 10:2025/BCA, H.2.6")
dA("p0", 12, "Áp suất tại họng khi bơm A1 chạy không tải, mực nước cao nhất", "P", f"=({H0a}+{V['zc']}-{V['zh']})*{V['g']}", "MPa", "", "0.000"); dA("p0s", 13, "So với giới hạn", "", sosanh(A_["p0"], "0.6", 2, False), "MPa", "QCVN 10:2025/BCA, H.2.6"); dA("px", 14, "Áp suất mở van xả áp an toàn tại ống góp đẩy", "P", .60, "MPa", "Nước xả về bể", "0.00", nhap=True); dA("pg", 15, "Áp suất làm việc lớn nhất của ống, phụ kiện", "P", f"={H0a}*{V['g']}+({V['zc']}-{V['zb']})*{V['g']}", "MPa", "Ống, van, phụ kiện cấp áp suất 1,6 MPa", "0.000"); dA("pgs", 16, "So với cấp áp suất của ống", "", sosanh(A_["pg"], "1.6", 2, False), "MPa", "")
tA.gop("Van góc DN50 tại 28 tủ họng là loại có bộ giảm áp, đặt 0,42 MPa ở phía sau van, để áp suất giữa van và đầu nối không lớn hơn 0,45 MPa: QCVN 10:2025/BCA, H.2.6.", 10, False); tA.r += 1
tA.gop("5. Điểm làm việc thực của bơm A1 (giao đường đặc tính bơm và đường ống)", 11, True, NKH); dong_gop(tA, DTB, RBG, True, NDAU)
zb5 = CA["K5"]["b"]["o"][2]; dA("Ht", 1, "Cột áp tĩnh: cao độ đầu phun trung bình - mực nước thấp nhất", "Ht", f"={zb5}-{V['zt']}", "m", "Trường hợp kệ K5"); dA("So", 2, "Hệ số sức cản hệ thống", "S", f"=({A_['H5']}-{A_['Ht']})/{A_['Q5']}^2", "m/(l/s)²", "(H - Ht)/Q²", "0.000000"); dA("kb", 3, "Hệ số đường đặc tính bơm", "k", f"=0.2*{A_['Hn']}/{A_['Qn']}^2", "m/(l/s)²", "(H0 - Hn)/Qn²", "0.000000"); dA("Ql", 4, "Lưu lượng tại điểm làm việc", "Q", f"=SQRT((1.2*{A_['Hn']}-{A_['Ht']})/({A_['So']}+{A_['kb']}))", "l/s", "H0 - k.Q² = Ht + S.Q²", kq=True); dA("Hl", 5, "Cột áp tại điểm làm việc", "H", f"=1.2*{A_['Hn']}-{A_['kb']}*{A_['Ql']}^2", "m", "")

tB, dB, B_ = bom("BOM B", "CỤM BƠM B: CẤP NƯỚC CHỮA CHÁY NGOÀI NHÀ", "B"); pdB, kdB = duong(PBm, NA_, ("TB-B", "NGOAI"), ["V-RB2"]); rdB = rows_duong(pdB, kdB)
tB.gop("1. Tổn thất ống hút, ngăn 1 ngừng, hút từ ngăn 2; cụm bơm A cùng chạy", 11, True, NKH); hs, _ = bang_hut(tB, rb_h, ten_hut(rb_h, "bơm B1"), [f"={A_['QH']}"] + [f"={V['q_ng']}"] * (len(rb_h) - 1)); tB.r += 1
tB.gop("2. Tổn thất ống đẩy từ bơm B1 đến điểm A trên mạng vòng, một ống ra ngừng", 11, True, NKH); hd, _ = bang_hut(tB, rdB, [f"Ống đẩy DN{r['DN']}" + (" đến điểm A" if i == len(rdB) - 1 else " trong trạm") for i, r in enumerate(rdB)], [f"={V['q_ng']}"] * len(rdB)); tB.r += 1
tB.gop("3. Cột áp, NPSH, chọn bơm", 11, True, NKH); dong_gop(tB, DTB, RBG, True, NDAU)
dB("HA", 1, "Cột áp yêu cầu tại điểm A, so với mặt đường", "HA", "=" + HA, "m", "Sheet NGOAI NHA"); dB("hd", 2, "Tổn thất ống đẩy", "hđ", "=" + hd, "m", "Bảng mục 2", "0.000"); dB("hh", 3, "Tổn thất ống hút", "hh", "=" + hs, "m", "Bảng mục 1", "0.000"); dB("Hyc", 4, "Cột áp yêu cầu, H = HA + hđ + hh + (z mặt đường - z mực nước thấp nhất)", "Hyc", f"={B_['HA']}+{B_['hd']}+{B_['hh']}+{V['zs']}-{V['zt']}", "m", "QCVN 10:2025/BCA, H.1.1.2", kq=True)
dB("Qn", 5, "Lưu lượng danh định chọn", "Qn", QN_B, "l/s", "Bằng 144 m³/h", nhap=True); dB("Hn", 6, "Cột áp danh định chọn", "Hn", HN_B, "m", "", nhap=True); dB("sq", 7, "So sánh lưu lượng", "", sosanh(B_["Qn"], V["q_ng"], 1), "l/s", "QCVN 10:2025/BCA, Bảng H.3"); dB("sh", 8, "So sánh cột áp", "", sosanh(B_["Hn"], B_["Hyc"], 1), "m", ""); dB("htd", 9, "Áp suất tự do tại trụ bất lợi với bơm chọn", "Htd", f"={V['htd']}+{B_['Hn']}-{B_['Hyc']}", "m", "", kq=True); dB("hs", 10, "So với tối thiểu", "", sosanh(B_["htd"], V["htd"], 1), "m", "QCVN 10:2025/BCA, H.1.1.2")
dB("np", 11, "NPSH sẵn có ở mực nước thấp nhất", "NPSHa", f"={V['pa']}-{V['ph']}+{V['zt']}-{V['zb']}-{B_['hh']}", "m", "", kq=True); dB("nr", 12, "NPSH yêu cầu của bơm không lớn hơn", "NPSHr", 4.5, "m", "Yêu cầu đối với bơm", nhap=True); dB("ns", 13, "So sánh NPSH", "", sosanh(B_["np"], B_["nr"], 1), "m", "")
dB("eta", 14, "Hiệu suất bơm tại điểm danh định", "η", .72, "", "Yêu cầu đối với bơm", nhap=True); dB("N", 15, "Công suất trục tại điểm danh định", "N", f"=9.81*{B_['Qn']}*{B_['Hn']}/1000/{B_['eta']}", "kW", "", "0.0"); dB("N15", 16, "Công suất trục tại 150 % Q, η = 0,68", "N150", f"=9.81*1.5*{B_['Qn']}*(1.2*{B_['Hn']}-0.2*{B_['Hn']}*2.25)/1000/0.68", "kW", "", "0.0"); dB("Nd", 17, "Động cơ điện bơm B1 chọn", "Nđc", 18.5, "kW", "Không nhỏ hơn 1,1 lần công suất trục lớn nhất", "0.0", nhap=True); dB("Ns", 18, "So sánh công suất", "", sosanh(B_["Nd"], f"(1.1*MAX({B_['N']},{B_['N15']}))", 1), "kW", ""); dB("Ndi", 19, "Động cơ diesel bơm B2 chọn", "Nđc", 22, "kW", "Cùng Q, H với bơm B1; dự phòng theo QCVN 10:2025/BCA, H.3.1", "0", nhap=True); tB.r += 1
H0b, H15b = dac_tinh(tB, dB, B_["Qn"], B_["Hn"], None, None)

# ---------------------------------------------------------------- BỂ
be = Trang("BE NUOC", "BỂ NƯỚC CHỮA CHÁY", RTS, 9); E = {}
def d(k, tt, ten, kh, gt, dv_, cc, f="0.0", kq=False, nhap=None): E[k] = ts(be, tt, ten, kh, gt, dv_, cc, f, nhap, kq)
be.gop("1. Lượng nước yêu cầu", 11, True, NKH); be.hang(DTS, True, NDAU)
d("q", 1, "Lưu lượng trong nhà và tự động, cháy nhà kho", "Q1", "=" + A_["Qyc"], "l/s", "Sheet BOM A, trị số lớn nhất", "0.00"); d("W1", 2, "Lượng nước trong nhà và tự động, 1 h", "W1", f"={E['q']}*3.6*{V['T_nk']}", "m³", "TCVN 14496:2025, 4.8; QCVN 10:2025/BCA, H.2.9"); d("W2", 3, "Lượng nước ngoài nhà, 3 h", "W2", f"={V['nd']}*{V['q_ng']}*3.6*{V['t_ng']}", "m³", "QCVN 10:2025/BCA, Bảng H.3, H.1.3.3"); d("W", 4, "Dung tích nước yêu cầu", "W", f"={E['W1']}+{E['W2']}", "m³", "QCVN 10:2025/BCA, H.1.5.3, H.1.5.7", kq=True); d("WX", 5, "Đối chiếu: cháy nhà xưởng", "", f"={A_['QX']}*3.6*{V['T_nx']}+{E['W2']}", "m³", "Nhỏ hơn trường hợp nhà kho"); be.r += 1
be.gop("2. Dung tích bể", 11, True, NKH); be.hang(DTS, True, NDAU)
d("h", 1, "Chiều sâu nước hữu ích", "h", f"={V['zc']}-({V['zt']})", "m", "Mực nước -0,950 đến -4,250", "0.00"); d("V1", 2, "Dung tích hữu ích mỗi ngăn", "V1", f"=({V['lx']}*{V['ly']}-{V['Fc']})*{E['h']}", "m³", "(a.b - Fcột).h"); d("V", 3, "Dung tích hữu ích hai ngăn", "V", f"={V['ng']}*{E['V1']}", "m³", "", kq=True); d("s", 4, "So sánh dung tích", "", sosanh(E["V"], E["W"], 1), "m³", "QCVN 10:2025/BCA, H.1.5.2"); d("s2", 5, "Một ngăn ngừng, ngăn còn lại so với 50 % lượng nước yêu cầu", "", sosanh(E["V1"], f"(0.5*{E['W']})", 1), "m³", "QCVN 10:2025/BCA, H.1.5.6"); be.r += 1
be.gop("3. Phục hồi nước, ống cấp bù", 11, True, NKH); be.hang(DTS, True, NDAU)
d("qp", 1, "Lưu lượng cấp bù tối thiểu, W/24", "q", f"={E['W']}/{V['tph']}", "m³/h", "QCVN 10:2025/BCA, H.1.3.4"); d("qc", 2, "Lưu lượng cấp bù chọn từ mạng khu công nghiệp", "qc", 30, "m³/h", "Một đường ống dài 155 m, không quá 500 m, lưu lượng ngoài nhà không quá 40 l/s: H.1.5.5", nhap=True); d("sp", 3, "So sánh lưu lượng cấp bù", "", sosanh(E["qc"], E["qp"], 1), "m³/h", ""); d("tp", 4, "Thời gian phục hồi lượng nước yêu cầu", "T", f"={E['W']}/{E['qc']}", "h", ""); d("st", 5, "So sánh thời gian", "", sosanh(E["tp"], V["tph"], 1, False), "h", "QCVN 10:2025/BCA, H.1.3.4"); d("dn", 6, "Ống cấp bù chọn", "DN", 100, "mm", "", "0", nhap=True); d("vc", 7, "Vận tốc trong ống cấp bù", "v", f"=4*{E['qc']}/3600/(PI()*(VLOOKUP({E['dn']},{TB},2,FALSE)/1000)^2)", "m/s", "", "0.00"); d("pc", 8, "Áp suất cần tại điểm đấu nối", "P", f"=6.05E4*({E['qc']}/0.06)^1.85/({V['C']}^1.85*VLOOKUP({E['dn']},{TB},2,FALSE)^4.87)*(155+25)+0.05", "MPa", "Tổn thất 155 m ống, 25 m tương đương và 5 m cột nước tại van phao", "0.000"); be.r += 1
be.gop("4. Kiểm theo điểm làm việc thực của bơm A1", 11, True, NKH); be.hang(DTS, True, NDAU)
d("ql", 1, "Lưu lượng cụm A tại điểm làm việc", "Q", "=" + A_["Ql"], "l/s", "Sheet BOM A, mục 5", "0.00"); d("Wl", 2, "Lượng nước tiêu thụ: 1 h cụm A, 3 h cụm B", "", f"={E['ql']}*3.6*{V['T_nk']}+{E['W2']}", "m³", ""); d("Wb", 3, "Nước cấp bù chảy vào bể trong 3 h chữa cháy", "", f"={E['qc']}*{V['t_ng']}", "m³", "Lưu lượng cấp bù chọn"); d("sl", 4, "Dung tích bể cộng nước cấp bù so với lượng tiêu thụ", "", sosanh(f"({E['V']}+{E['Wb']})", E["Wl"], 1), "m³", "")

# ---------------------------------------------------------------- HỌNG NƯỚC: áp dư; TỔNG HỢP
n_ = B.dem()
g7 = bang_ts(S_H, [("ak", "NK: áp suất tại họng bất lợi sau cân bằng, (q/10K)² với q = Q/2", "P", f"=({g5['hK8']}/2/(10*{g4['KK']}))^2", "MPa", "Sheet NK-TONG HOP, trường hợp K8", "0.000"), ("aks", "So với áp suất yêu cầu", "", lambda a: sosanh(a["ak"], V["p_nk"], 3), "MPa", "QCVN 10:2025/BCA, Bảng H.7"), ("ax", "NX: áp suất tại họng bất lợi sau cân bằng", "P", f"=({g6['h']}/2/(10*{g4['KX']}))^2", "MPa", "Sheet NX", "0.000"), ("axs", "So với áp suất yêu cầu", "", lambda a: sosanh(a["ax"], V["p_nx"], 3), "MPa", "QCVN 10:2025/BCA, Bảng H.7"),
    ("gh", "Áp suất đặt của bộ giảm áp tại van họng", "P", .42, "MPa", "", "0.00"), ("ghs", "So với giới hạn áp suất giữa van và đầu nối", "", lambda a: sosanh(a["gh"], "0.45", 2, False), "MPa", "QCVN 10:2025/BCA, H.2.6"), ("nx", "Số tủ họng nhà xưởng", "", n_["tu"]["NX"], "tủ", "Mặt bằng họng nước NX; mọi điểm có 2 tia", "0"), ("nk", "Số tủ họng nhà kho", "", n_["tu"]["NK"], "tủ", "Mặt bằng họng nước NK; mọi điểm có 2 tia", "0")], "3. Áp suất tại họng khi làm việc, số lượng")
TH = Trang("TONG HOP", "TỔNG HỢP KẾT QUẢ TÍNH TOÁN HỆ THỐNG NƯỚC", [6, 66, 16, 20, 44, 52], 9)
def th(nh, ds):
    TH.gop(nh, 11, True, NKH); TH.hang(["TT", "THÔNG SỐ", "ĐƠN VỊ", "THIẾT KẾ", "SO VỚI YÊU CẦU", "CĂN CỨ"], True, NDAU)
    for i, (a, b_, c, e, f, *fm) in enumerate(ds, 1): TH.hang([i, a, b_, c, e, f], fmt=[None, None, None, fm[0] if fm else "0.00", None, None], can=["center", "left", "center", "center", "center", "left"])
eq = lambda x: "=" + x
th("1. Nhà kho", [("Lưu lượng đầu phun trong giá, kệ K8", "l/s", eq(g5["gK8"]), eq(g5["gsK8"]), "TCVN 14496:2025, 6.10"), ("Lưu lượng đầu phun dưới mái, kệ K8", "l/s", eq(g5["mK8"]), eq(g5["msK8"]), "TCVN 14496:2025, 6.14"), ("Lưu lượng đầu phun trong giá, kệ K5", "l/s", eq(g5["gK5"]), eq(g5["gsK5"]), "TCVN 14496:2025, 6.10"), ("Lưu lượng đầu phun dưới mái, kệ K5", "l/s", eq(g5["mK5"]), eq(g5["msK5"]), "TCVN 14496:2025, 6.14"), ("Lưu lượng hai họng nước", "l/s", eq(g5["hK5"]), sosanh(g5["hK5"], f"({V['nt']}*{V['qt']})", 1), "QCVN 10:2025/BCA, Bảng H.6"), ("Tổng lưu lượng cụm bơm A, kệ K8", "l/s", eq(g5["tK8"]), "", ""), ("Tổng lưu lượng cụm bơm A, kệ K5", "l/s", eq(g5["tK5"]), "", "")])
th("2. Nhà xưởng", [("Lưu lượng sprinkler", "l/s", eq(g6["s"]), eq(g6["ss"]), "TCVN 7336:2021, Bảng 3"), ("Lưu lượng hai họng nước", "l/s", eq(g6["h"]), sosanh(g6["h"], f"({V['nt']}*{V['qt']})", 1), "QCVN 10:2025/BCA, Bảng H.6"), ("Tổng lưu lượng cụm bơm A", "l/s", eq(g6["t"]), sosanh(A_["Qn"], g6["t"], 1), "")])
th("3. Trạm bơm", [("Bơm A1 (điện), A2 (diesel, dự phòng): lưu lượng", "l/s", eq(A_["Qn"]), eq(A_["sq"]), "QCVN 10:2025/BCA, H.3.1"), ("Bơm A1, A2: lưu lượng", "m³/h", f"={A_['Qn']}*3.6", "", ""), ("Bơm A1, A2: cột áp", "m", eq(A_["Hn"]), eq(A_["sh"]), ""), ("Động cơ A1 / A2", "kW", f'={A_["Nd"]}&" / "&{A_["Ndi"]}', eq(A_["Ns"]), ""), ("Bơm bù áp A3: lưu lượng", "l/s", eq(A_["Q3"]), "", ""), ("Bơm bù áp A3: cột áp", "m", eq(A_["H3"]), eq(A_["h3s"]), ""), ("Bơm B1 (điện), B2 (diesel, dự phòng): lưu lượng", "l/s", eq(B_["Qn"]), eq(B_["sq"]), "QCVN 10:2025/BCA, Bảng H.3"), ("Bơm B1, B2: lưu lượng", "m³/h", f"={B_['Qn']}*3.6", "", ""), ("Bơm B1, B2: cột áp", "m", eq(B_["Hn"]), eq(B_["sh"]), ""), ("Động cơ B1 / B2", "kW", f'=SUBSTITUTE(FIXED({B_["Nd"]},1,TRUE),".",",")&" / "&{B_["Ndi"]}', eq(B_["Ns"]), ""), ("Áp suất tự do tại trụ bất lợi", "m", eq(B_["htd"]), eq(B_["hs"]), "QCVN 10:2025/BCA, H.1.1.2"), ("NPSH sẵn có cụm A", "m", eq(A_["np"]), eq(A_["ns"]), ""), ("NPSH sẵn có cụm B", "m", eq(B_["np"]), eq(B_["ns"]), ""), ("Áp suất thuỷ tĩnh tại họng khi trực", "MPa", eq(A_["pt"]), eq(A_["pts"]), "QCVN 10:2025/BCA, H.2.6", "0.000"), ("Áp suất tại họng khi bơm chạy không tải", "MPa", eq(A_["p0"]), eq(A_["p0s"]), "QCVN 10:2025/BCA, H.2.6", "0.000")])
th("4. Bể nước", [("Dung tích hữu ích hai ngăn", "m³", eq(E["V"]), eq(E["s"]), "QCVN 10:2025/BCA, H.1.5.3, H.1.5.7", "0.0"), ("Dung tích mỗi ngăn", "m³", eq(E["V1"]), eq(E["s2"]), "QCVN 10:2025/BCA, H.1.5.6", "0.0"), ("Lưu lượng cấp bù", "m³/h", eq(E["qc"]), eq(E["sp"]), "QCVN 10:2025/BCA, H.1.3.4", "0.0"), ("Thời gian phục hồi", "h", eq(E["tp"]), eq(E["st"]), "QCVN 10:2025/BCA, H.1.3.4", "0.0")])
th("5. Số lượng thiết bị chính (theo mặt bằng)", [("Đầu phun dưới mái nhà xưởng, K = 115, 93 °C", "đầu", n_["dau"]["NX-MAI"], "", "TCVN 7336:2021", "0"), ("Đầu phun phòng phụ nhà xưởng, K = 80, 68 °C", "đầu", n_["dau"]["NX-PHONG"], "", "", "0"), ("Đầu phun trong giá, tầng dưới (tán +2,75), K = 80, 68 °C", "đầu", n_["dau"]["NK-GIA-D"], "", "TCVN 14496:2025", "0"), ("Đầu phun trong giá, tầng trên (tán +7,25), K = 80, 68 °C", "đầu", n_["dau"]["NK-GIA-T"], "", "TCVN 14496:2025", "0"), ("Đầu phun dưới mái nhà kho, K = 80, 93 °C", "đầu", n_["dau"]["NK-MAI"], "", "TCVN 14496:2025", "0")] + [(f"Số đầu phun sau cụm van {k}", "đầu", v, sosanh(str(v), "800", 0, False), "TCVN 7336:2021, 5.2.3", "0") for k, v in n_["dau_cum"].items()] + [("Tủ họng nước nhà xưởng / nhà kho", "tủ", f'="{n_["tu"]["NX"]} / {n_["tu"]["NK"]}"', "", ""), ("Trụ nước ngoài nhà", "trụ", n_["tru"], "", "QCVN 10:2025/BCA, H.1.4.6, H.1.4.7", "0")])
# ---- bìa
bia.hang(["SỐ", "SHEET", "NỘI DUNG", "KHỔ IN"], True, NDAU)
for i, (a, b_) in enumerate([("DAU VAO", "Số liệu đầu vào, ống, phụ kiện, hằng số thuỷ lực"), ("NK-TRONG GIA", "Nhà kho: đầu phun trong giá đỡ hai tầng, kệ K8 và K5"), ("NK-MAI", "Nhà kho: đầu phun dưới mái"), ("NK-TONG HOP", "Nhà kho: cân bằng tại ống góp cụm van, tuyến về trạm bơm"), ("NX", "Nhà xưởng: sprinkler dưới mái, ống góp, tuyến về trạm bơm"), ("HONG NUOC", "Họng nước chữa cháy trong nhà, áp suất tại họng"), ("NGOAI NHA", "Mạng vòng ngoài nhà, làm việc đủ và ngắt một đoạn"), ("BOM A", "Cụm bơm trong nhà và tự động, bơm bù áp, NPSH, điểm làm việc"), ("BOM B", "Cụm bơm ngoài nhà, NPSH"), ("BE NUOC", "Dung tích bể, phục hồi, ống cấp bù"), ("TONG HOP", "Tổng hợp thông số, số lượng thiết bị")], 1):
    r = bia.hang([i, a, b_, "A3 ngang" if wb[a].page_setup.paperSize == 8 or str(wb[a].page_setup.paperSize) == "8" else "A4 ngang"], can=["center", "left", "left", "center"]); bia.ws.cell(r, 2).hyperlink = f"#'{a}'!A1"
bia.r += 1; bia.gop("CĂN CỨ TÍNH TOÁN", 11, True, NKH)
for x in ("QCVN 10:2025/BCA Trang bị, bố trí phương tiện phòng cháy, chữa cháy cho nhà và công trình, Phụ lục H.", "QCVN 06:2022/BXD và Sửa đổi 1:2023 An toàn cháy cho nhà và công trình.", "TCVN 7336:2021 Phòng cháy chữa cháy - Hệ thống chữa cháy tự động bằng nước, bọt - Yêu cầu thiết kế.", "TCVN 14496:2025 Hệ thống chữa cháy tự động cho kho hàng trên giá đỡ cao trên 5,5 m.", "Bản vẽ kiến trúc KT-01 đến KT-10, kết cấu KC-09; bản vẽ PC hệ thống nước."): bia.gop("- " + x, 10.5, False)
bia.r += 1; bia.gop("QUY ƯỚC", 11, True, NKH)
for x in ("Ô nền vàng nhạt: số nhập. Ô nền xanh: kết quả hoặc cân bằng tại nút. Các ô số khác là công thức.", "Tính từ đầu phun bất lợi ngược về bơm; tuyến cấp 1 từ trạm bơm ngắt, toàn bộ lưu lượng đi tuyến cấp 2; mạng họng nước cấp từ một phía.", "Cao độ ±0,000 là nền nhà xưởng, nhà kho; mặt đường -0,150."): bia.gop("- " + x, 10.5, False)
for w in wb.worksheets:
    w.print_title_rows = "1:3"; w.print_area = f"A1:{CL(max(c.column for r in w.iter_rows() for c in r if c.value is not None))}{w.max_row}"
wb.properties.creator = ""; wb.properties.title = "BT-01 Tính toán hệ thống nước chữa cháy"; wb.save(XLSX)
# ---- tính lại bằng LibreOffice, lưu giá trị
tam = tempfile.mkdtemp(); subprocess.run(["soffice", "--headless", f"-env:UserInstallation=file://{tam}/p", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", tam, XLSX], check=True, capture_output=True); shutil.copy(os.path.join(tam, os.path.basename(XLSX)), XLSX); shutil.rmtree(tam)
gt = openpyxl.load_workbook(XLSX, data_only=True); ct = openpyxl.load_workbook(XLSX)
loi = [(w.title, c.coordinate, c.value) for w in gt for r in w.iter_rows() for c in r if isinstance(c.value, str) and c.value.startswith(("#", "Err"))]; ncc = sum(1 for w in ct for r in w.iter_rows() for c in r if isinstance(c.value, str) and c.value.startswith("=")); rong = [(w.title, c.coordinate) for w in ct for r in w.iter_rows() for c in r if isinstance(c.value, str) and c.value.startswith("=") and gt[w.title][c.coordinate].value is None]
def o(a): s, c = re.match(r"'(.+)'!(.+)", a).groups(); return gt[s][c.replace("$", "")].value
print("công thức:", ncc, "ô lỗi:", len(loi), loi[:5], "ô không có giá trị:", len(rong))

# ================================================================= ĐỐI CHIẾU ĐỘC LẬP
ss = {}
for ca in CA: ss[ca] = dict(Q_excel=o(QC[ca]), Q_cay=CA[ca]["b"]["Q"], Q_mang=float(CA[ca]["kin"]["Q"]), P_excel=o(PC[ca]), P_cay=CA[ca]["b"]["P"])
LOC = lambda c: c["he"] in ("NGOAI", "TB-B"); hn = {}
for ten, dg in (("du", []), ("ngat_H", ["V-N11", "V-N12", "V-N13"])):
    P, c, _ = mang_kin(DONG0 + ["V-RB2", "V-HB1", "V-ĐB2"] + dg, {}, {PBm: .3}, {TRU[x]: Q_NG / 3 for x in B.TRU_TINH}, LOC); Ng = lambda xy: P[B._nut("TMB", xy + (B.ZN,))]
    hn[ten] = max((Ng(VG["A1"]) - Ng(x)) / G for x in (T3, T4, T5)); hn["q_" + ten] = {x["ten"]: round(x["q"], 2) for x in c if x["L"] > 10}
ss["NGOAI"] = dict(h1_excel=o(hm1), h1_mang=float(hn["du"]), h2_excel=o(hm2), h2_mang=float(hn["ngat_H"]))
def kin_bom(ca, dong, H0=1.2 * HN_A, Qn=QN_A, Hn=HN_A, zn=-4.25):
    hh = o(A_["hh"]); lo, hi = .2, .8
    for _ in range(18):
        p = (lo + hi) / 2; _, c, q = mang_kin(dong, CA[ca]["ph"], {PA: p}); Q = sum(q.values()); H = p / G + .3 - (zn + 1.9 - hh); (lo, hi) = (p, hi) if H0 - (H0 - Hn) * (Q / Qn) ** 2 > H else (lo, p)
    return Q, H, q, max(x["v"] for x in c)
TLV = {}
for ca, ten, dg in (("K8", "một tuyến", CA["K8"]["D"]), ("K5", "một tuyến", CA["K5"]["D"]), ("K8", "hai tuyến, mở hết van", DONG0), ("K5", "hai tuyến, mở hết van", DONG0), ("NX", "một tuyến", CA["NX"]["D"]), ("NX", "hai tuyến, mở hết van", DONG0)):
    Q, H, q, vm = kin_bom(ca, dg); TLV[f"{ca}, {ten}"] = dict(Q=round(float(Q), 2), H=round(float(H), 2), v_max=round(float(vm), 2), P_hong=round(max((x / (10 * (KH_NX if "NX" in m else KH_NK))) ** 2 for m, x in q.items() if "-T" in m), 3))
# ================================================================= JSON
def bang_thuy_luc(ca):
    ra = []
    for b in CA[ca]["kh"]:
        ten, js = BANG_JS[b["ma"]]; w = gt[ten]
        for r, e in js: ra.append(dict(khoi=b["ma"], sheet=ten, dong=r, tu=w[f"B{r}"].value, den=w[f"C{r}"].value, tu_xyz=e["tu"], den_xyz=e["den"], dau_phun=w[f"F{r}"].value, DN=e["DN"], L=round(w[f"P{r}"].value, 2), Ltd=round(w[f"U{r}"].value, 2), Q=round(w[f"M{r}"].value, 3), v=round(w[f"V{r}"].value, 2), dP=round(w[f"X{r}"].value + w[f"Y{r}"].value, 4), P_dau=round(w[f"I{r}"].value, 4), P_cuoi=round(w[f"AA{r}"].value, 4)))
    return ra
R = lambda a, n=2: round(o(a), n); tl = {ca: bang_thuy_luc(ca) for ca in CA}
js = dict(_ghi_chu="Số chốt hệ nước. Nguồn: BT-01_TINH_TOAN_HE_THONG_NUOC.xlsx (công thức) và bo_tri_nuoc.py (hình học). Toạ độ nút trong bảng thuỷ lực: tổng mặt bằng (m). Q l/s, P MPa, H m, v m/s.",
    NK=dict(Q_gia_toi_thieu=R(g1["Q"]), Q_mai_toi_thieu=R(g2["Q"]), P_dau_phun_gia=R(g1["P0"], 4), q_dau_phun_gia=R(g1["q1"], 3), P_dau_phun_mai=R(g2["P0"], 4), K8={k: R(g5[c + "K8"], n) for k, c, n in (("Q_gia", "g", 2), ("Q_mai", "m", 2), ("Q_hong", "h", 2), ("Q", "t", 2), ("P_bom", "p", 4))}, K5={k: R(g5[c + "K5"], n) for k, c, n in (("Q_gia", "g", 2), ("Q_mai", "m", 2), ("Q_hong", "h", 2), ("Q", "t", 2), ("P_bom", "p", 4))}, khu={k: {x: B.KHU[k][x] for x in ("da_giac", "S", "ghi")} | {"so_dau": len(B.KHU[k]["dau"])} for k in ("NK-GIA", "NK-GIA-K5", "NK-MAI")}),
    NX=dict(Q_toi_thieu=QMIN_NX, Q_sprinkler=R(g6["s"]), Q_hong=R(g6["h"]), Q=R(g6["t"]), P_bom=R(g6["p"], 4), P_dau_phun=R(g3["P0"], 4), q_dau_phun=R(g3["q1"], 3), khu={"da_giac": B.KHU["NX"]["da_giac"], "S": 164.4, "so_dau": N_NX}),
    hong=dict(NX=dict(tia=12, q=H_NX, P=P_NX, ban_kinh=R(g4["rx"], 1)), NK=dict(tia=16, q=H_NK, P=P_NK, ban_kinh=R(g4["rk"], 1)), lang_mm=13, voi_m=20, DN=50, P_giam_ap=.42, P_tinh_truc=R(A_["pt"], 3), P_khong_tai=R(A_["p0"], 3)),
    ngoai_nha=dict(Q=Q_NG, DN=B.DN_VONG, h_mang_du=R(hm1, 2), h_ngat=R(hm2, 2), H_diem_A=R(HA, 2), ngat="đóng V-N11, V-N12, V-N13", tru_tinh=B.TRU_TINH, Q_doan_du=hn["q_du"], Q_doan_ngat=hn["q_ngat_H"], ap_tu_do_tru=R(B_["htd"], 1)),
    bom=dict(A1=dict(loai="điện", Q_ls=QN_A, Q_m3h=QN_A * 3.6, H=HN_A, kW_truc=R(A_["N"], 1), kW=R(A_["Nd"], 0), Q_yc=R(A_["Qyc"]), H_yc=R(A_["Hyc"])), A2=dict(loai="diesel", Q_ls=QN_A, Q_m3h=QN_A * 3.6, H=HN_A, kW=R(A_["Ndi"], 0)), A3=dict(loai="điện, bù áp", Q_ls=R(A_["Q3"]), Q_m3h=R(A_["Q3"]) * 3.6, H=R(A_["H3"]), kW=R(A_["Nd3"], 1)), B1=dict(loai="điện", Q_ls=QN_B, Q_m3h=QN_B * 3.6, H=HN_B, kW_truc=R(B_["N"], 1), kW=R(B_["Nd"], 1), Q_yc=Q_NG, H_yc=R(B_["Hyc"])), B2=dict(loai="diesel", Q_ls=QN_B, Q_m3h=QN_B * 3.6, H=HN_B, kW=R(B_["Ndi"], 0)),
        dac_tinh_A=[[0, R(H0a, 1)], [QN_A * 3.6, HN_A], [QN_A * 5.4, R(H15a, 1)]], dac_tinh_B=[[0, R(H0b, 1)], [QN_B * 3.6, HN_B], [QN_B * 5.4, R(H15b, 1)]], dac_tinh_don_vi="[m3/h, m]", NPSHa_A=R(A_["np"]), NPSHa_B=R(B_["np"]), NPSHr_A_toi_da=5.0, NPSHr_B_toi_da=4.5, binh_tich_ap_lit=200,
        cai_dat_MPa=dict(bu_ap_dung=.54, bu_ap_chay=.48, A1_chay=.42, A2_chay=.36, van_xa_ap=.60, tai="ống góp đẩy A, z = +0,40"), diem_lam_viec=dict(Q=R(A_["Ql"]), H=R(A_["Hl"]))),
    be=dict(W_trong_nha=R(E["W1"], 1), W_ngoai_nha=R(E["W2"], 1), W_yeu_cau=R(E["W"], 1), V_huu_ich=R(E["V"], 1), V_moi_ngan=R(E["V1"], 1), cap_bu_m3h=R(E["qc"]), cap_bu_toi_thieu=R(E["qp"], 1), phuc_hoi_h=R(E["tp"], 1), DN_cap_bu=100, P_dau_noi=R(E["pc"], 3), DN_lien_thong=300), so_luong=n_, bang_thuy_luc=tl, doi_chieu=ss, diem_lam_viec_giai_mang=TLV)
json.dump(js, open(KQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
print(json.dumps({k: js[k] for k in ("NK", "NX", "hong", "ngoai_nha", "bom", "be", "doi_chieu", "diem_lam_viec_giai_mang")}, ensure_ascii=False, indent=0, default=float))
vm = max((x["v"], x["tu"], x["den"], x["DN"], ca) for ca in tl for x in tl[ca]); print("v lớn nhất", vm)
