"""Dựng BT-02 (công thức sống), tính lại bằng LibreOffice, ghi 00_QUY_TRINH/kq-khac.json.
Chạy: python3 bang_tinh_khac.py   (cần soffice). Công suất bơm đọc từ 00_QUY_TRINH/kq-nuoc.json nếu đã có, xem hàm bom()."""
import json, math, os, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.worksheet.page import PageMargins
import bo_tri_khac as b, kiem_bo_tri_khac as kb, ket_cau
from ve import DA, GOC
HM = DA["hang_muc"]; NX, NK = HM["NX"], HM["NK"]; KE = NK["ke"]
RA = os.path.join(GOC, "03_BANG_TINH", "BT-02_TINH_TOAN_THOAT_NAN_HUT_KHOI_BAO_CHAY_DIEN.xlsx"); KQ_J = os.path.join(GOC, "00_QUY_TRINH", "kq-khac.json"); KQ_N = os.path.join(GOC, "00_QUY_TRINH", "kq-nuoc.json")
K, LOI = kb.kiem(False)
if LOI: sys.exit("Hình học còn lỗi: " + "; ".join(LOI))
F = "Times New Roman"; M = Side(style="thin", color="000000"); m_ = Side(style="hair", color="555555"); VIEN = Border(left=M, right=M, top=m_, bottom=m_); VIEN_D = Border(left=M, right=M, top=M, bottom=M)
T_DAU = PatternFill("solid", fgColor="D9E2EF"); T_MUC = PatternFill("solid", fgColor="EFEFE6"); T_VAO = PatternFill("solid", fgColor="FFFBE0")
Q6 = " QCVN 06:2022/BXD"; Q10 = " QCVN 10:2025/BCA"; T14 = "TCVN 7568-14:2025"; T13 = "TCVN 13456:2022"; T56 = "Phụ lục H TCVN 5687:2024"; T74 = "TCVN 7435-1:2004"; TN = "Thông số kỹ thuật yêu cầu của thiết bị"; BV = "Kích thước theo bản vẽ"
wb = Workbook(); wb.remove(wb.active); R = {}            # R[khoá] = (sheet, ô)
def so(a, n): return f'SUBSTITUTE(FIXED({a},{n},TRUE),".",",")'
def ss(x, y, n=1, dau="<=", n2=None):
    """Chuỗi so sánh sống: 30,4 ≤ 211,1. Dấu lật khi số đổi."""
    if dau == "=": return f'={so(x, n)}&IF(ROUND({x}-({y}),6)=0," = "," ≠ ")&{so(y, n)}'
    a, c = ("≤", ">") if dau == "<=" else ("≥", "<"); return f'={so(x, n)}&IF(ROUND({x}-({y}),6){dau}0," {a} "," {c} ")&{so(y, n if n2 is None else n2)}'
class Sh:
    COT = [6, 47, 10, 42, 14, 11, 21, 44]
    def __init__(s, ten, tieu_de, cot=None, ngang=True):
        s.w = wb.create_sheet(ten); s.ten = ten; s.n = 1; s.tt = 0; w = s.w; s.cot = cot or s.COT; s.C = len(s.cot)
        for i, c in enumerate(s.cot): w.column_dimensions[chr(65 + i)].width = c
        s._gop(tieu_de, 14, True, 24, "center"); s._gop(DA["ten"], 10, False, 16, "center"); s.n += 1
        w.page_setup.orientation = "landscape" if ngang else "portrait"; w.page_setup.paperSize = 9; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
        w.page_margins = PageMargins(.5, .4, .55, .55); w.oddFooter.center.text = "&\"Times New Roman\"&9" + ten + " - trang &P/&N"; w.sheet_view.showGridLines = False; w.print_options.horizontalCentered = True
    def _gop(s, t, co, dam, cao, ngang="left", nen=None, vien=False):
        w = s.w; w.merge_cells(start_row=s.n, start_column=1, end_row=s.n, end_column=s.C); c = w.cell(s.n, 1, t); c.font = Font(name=F, size=co, bold=dam); c.alignment = Alignment(horizontal=ngang, vertical="center", wrap_text=True); w.row_dimensions[s.n].height = cao
        for i in range(1, s.C + 1):
            if nen: w.cell(s.n, i).fill = nen
            if vien: w.cell(s.n, i).border = VIEN_D
        s.n += 1
    def _cao(s, r, ds, cot):
        h = 1
        for t, c in zip(ds, cot):
            if isinstance(t, str) and not t.startswith("="): h = max(h, sum(math.ceil(max(len(d), 1) * .95 / c) for d in t.split("\n")))
        s.w.row_dimensions[r].height = max(15.5, 13.2 * h + 3)
    def dau(s, ds=("TT", "Nội dung", "Ký hiệu", "Công thức, diễn giải", "Giá trị", "Đơn vị", "So sánh", "Căn cứ")):
        for i, t in enumerate(ds): c = s.w.cell(s.n, i + 1, t); c.font = Font(name=F, size=10, bold=True); c.fill = T_DAU; c.border = VIEN_D; c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        s._cao(s.n, ds, s.cot); s.n += 1
    def muc(s, t): s._gop(t, 11, True, 18, nen=T_MUC, vien=True)
    def ghi(s, t, cao=None): n = math.ceil(len(t) * 1.02 / sum(s.cot)); s._gop(t, 10, False, cao or 14 * n + 3)
    def trong(s): s.n += 1
    def d(s, ten, kh, dg, v, dv, cc, so_=None, khoa=None, dd=None, vao=None):
        """Một dòng. v: số (đầu vào) hoặc công thức '=...'. so_: chuỗi công thức so sánh. Trả về địa chỉ ô giá trị."""
        s.tt += 1; r = s.n; o = f"E{r}"
        if so_ and "@" in so_: so_ = so_.replace("@", o)
        ds = [s.tt, ten, kh, dg, v, dv, so_ or "", cc]
        for i, t in enumerate(ds): s._o(r, i + 1, t, "left" if i in (1, 3, 7) else "center")
        c = s.w[o]; laso = not isinstance(v, str) or v.startswith("="); c.number_format = dd or ("#,##0" if isinstance(v, int) and not isinstance(v, bool) else "#,##0.00"); c.font = Font(name=F, size=10, bold=True)
        if vao or (vao is None and laso and not (isinstance(v, str))): c.fill = T_VAO
        s._cao(r, [t if i != 6 or not str(t).startswith("=") else "x" * 14 for i, t in enumerate(ds)], s.cot); s.n += 1
        if khoa: R[khoa] = (s.ten, o)
        return o
    def _o(s, r, c, t, can="center", dd=None, dam=False):
        x = s.w.cell(r, c, t); x.font = Font(name=F, size=10, bold=dam); x.border = VIEN; x.alignment = Alignment(horizontal=can, vertical="center", wrap_text=True)
        if dd: x.number_format = dd
        return x
    def bang(s, dau, hang, dd=None, can=None, vao=()):
        """Bảng tự do. hang: list hàng; công thức dùng {r} = số dòng hiện tại. Trả về (dòng đầu, dòng cuối)."""
        s.dau(dau + [""] * 0); r0 = s.n
        for h in hang:
            r = s.n
            for i, t in enumerate(h):
                if isinstance(t, str) and t.startswith("="): t = t.replace("{r}", str(r))
                x = s._o(r, i + 1, t, (can[i] if can else ("left" if i == 1 else "center")), (dd or {}).get(i, "#,##0.00" if isinstance(t, float) else None) if not (isinstance(t, str) and not t.startswith("=")) else None)
                if i in vao and not isinstance(t, str): x.fill = T_VAO
            s._cao(r, h, s.cot); s.n += 1
        return r0, s.n - 1
def X(khoa): sh, o = R[khoa]; return f"'{sh}'!{o}"
TIM = lambda v: f"{v:g}".replace(".", ",")

# ======================================================================= BÌA
bia = Sh("BIA-MUC LUC", "BẢNG TÍNH THOÁT NẠN, HÚT KHÓI, BÁO CHÁY, CHIẾU SÁNG SỰ CỐ, ĐIỆN PHÒNG CHÁY", [8, 34, 84, 26])
for t, v in (("Chủ đầu tư", DA["chu_dau_tu"]), ("Địa điểm", DA["dia_diem"]), ("Đơn vị tư vấn thiết kế", DA["tu_van"]), ("Bước thiết kế", DA["buoc"]), ("Ngày", DA["ngay"])): bia._gop(f"{t}: {v}", 11, False, 17)
bia.trong()

# ======================================================================= T1 TẢI TRỌNG CHÁY
s = Sh("TAI TRONG CHAY", "TẢI TRỌNG CHÁY RIÊNG VÀ HẠNG NGUY HIỂM CHÁY CỦA CÁC GIAN PHÒNG"); s.dau()
s.muc("1. Nhiệt lượng cháy thấp của vật liệu"); E3 = "Bảng E.3 EN 1991-1-2; tài liệu [3], [4] Thư mục tham khảo" + Q6
Hg = s.d("Gỗ, gỗ công nghiệp", "Hg", "", 17.5, "MJ/kg", E3); Hb = s.d("Giấy, bìa các tông", "Hb", "", 20.0, "MJ/kg", E3); Hn = s.d("Nhựa màng bọc, chi tiết nhựa (PE, PP, PS)", "Hn", "", 40.0, "MJ/kg", E3); Hv = s.d("Vỏ nhựa thiết bị (ABS)", "Ha", "", 35.0, "MJ/kg", E3); Hp = s.d("Cách điện, vỏ cáp (PVC)", "Hp", "", 20.0, "MJ/kg", E3); Hd = s.d("Dầu diesel, dầu bôi trơn", "Hd", "", 45.0, "MJ/kg", E3); Hl = s.d("Lốp cao su xe nâng", "Hc", "", 30.0, "MJ/kg", E3)
s.muc("2. Một pallet hàng (kể cả pallet)"); P = KE["vat_lieu_pallet_kg"]; cc = "Yêu cầu công nghệ nhà kho"
p = [s.d(t, k, "", v, "kg", cc) for t, k, v in (("Gỗ công nghiệp", "m1", P["gỗ công nghiệp"]), ("Pallet gỗ", "m2", P["gỗ pallet"]), ("Bìa các tông", "m3", P["bìa các tông"]), ("Nhựa", "m4", P["nhựa (màng bọc, chi tiết)"]), ("Kim loại, phụ kiện không cháy", "m5", P["kim loại, phụ kiện không cháy"]))]
mp = s.d("Khối lượng một pallet", "M", "m1 + m2 + m3 + m4 + m5", f"=SUM({p[0]}:{p[4]})", "kg", cc, ss("@", str(KE["kg_pallet"]), 0, "="), dd="#,##0"); qp = s.d("Nhiệt lượng cháy một pallet", "Qp", "(m1 + m2) x Hg + m3 x Hb + m4 x Hn", f"=({p[0]}+{p[1]})*{Hg}+{p[2]}*{Hb}+{p[3]}*{Hn}", "MJ", "", khoa="Q_pallet", dd="#,##0")
s.muc("3. Nhà kho, gian chứa hàng"); np_ = s.d("Số vị trí pallet", "N", "16 kệ x 19 khoang x 2 x 6 mức, trừ 2 mức dưới của khoang 10", "=16*19*2*6-16*2*2", "pallet", "Bản vẽ KT-05", ss("@", str(KE["so_pallet"]), 0, "="), dd="#,##0", khoa="so_pallet")
Qk = s.d("Nhiệt lượng cháy toàn gian", "Q", "N x Qp", f"={np_}*{qp}", "MJ", "", dd="#,##0"); Sk = s.d("Diện tích sàn gian kho", "S", "48,0 x 72,0", "=48*72", "m²", BV); gk = s.d("Tải trọng cháy riêng tính trên toàn sàn", "q", "Q / S", f"={Qk}/{Sk}", "MJ/m²", "Bảng C.1" + Q6, ss("@", "2200", 0, ">="), "q_NK", "#,##0")
Ske = s.d("Diện tích chiếm chỗ của kệ", "Sk", "51,3 x (6 x 2,4 + 2,8 + 2 x 1,1)", "=51.3*(6*2.4+2.8+2*1.1)", "m²", BV); s.d("Tải trọng cháy riêng tính trên diện tích đặt kệ", "qk", "Q / Sk", f"={Qk}/{Ske}", "MJ/m²", "Tài liệu [8] Thư mục tham khảo" + Q6, ss("@", "2200", 0, ">="), "q_NK_ke", "#,##0")
s.muc("4. Nhà xưởng, gian lắp ráp: tải trọng cháy theo từng khu đặt vật liệu"); cx = "Giới hạn công nghệ, ghi trên bản vẽ và biển báo tại chỗ"
a1 = s.d("Một khu dây chuyền: dải 18,0 x 6,0 m (bàn lắp 2,0 m, mỗi bên 2,0 m)", "S1", "18,0 x 6,0", "=18*6", "m²", BV); a2 = s.d("Gỗ công nghiệp đang lắp trên bàn", "g1", "", 1000, "kg", cx); a3 = s.d("Bìa các tông trên bàn đóng gói", "g2", "", 100, "kg", cx); a4 = s.d("Nhựa, băng tải, dụng cụ", "g3", "", 50, "kg", cx); a5 = s.d("Pallet đặt cạnh dây chuyền, một lớp", "n1", "", 7, "pallet", cx)
Q1 = s.d("Nhiệt lượng cháy một khu dây chuyền", "Q1", "g1 x Hg + g2 x Hb + g3 x Hn + n1 x Qp", f"={a2}*{Hg}+{a3}*{Hb}+{a4}*{Hn}+{a5}*{qp}", "MJ", "", dd="#,##0"); q1 = s.d("Tải trọng cháy riêng khu dây chuyền", "q1", "Q1 / S1", f"={Q1}/{a1}", "MJ/m²", "", dd="#,##0.0")
b1 = s.d("Khu tập kết thành phẩm 4,5 x 15,0 m", "S2", "4,5 x 15,0", "=4.5*15", "m²", BV); b2 = s.d("Số pallet, xếp một lớp", "n2", "", 12, "pallet", cx); q2 = s.d("Tải trọng cháy riêng khu tập kết thành phẩm", "q2", "n2 x Qp / S2", f"={b2}*{qp}/{b1}", "MJ/m²", "", dd="#,##0.0")
c1 = s.d("Khu tập kết vật tư 4,5 x 12,0 m", "S3", "4,5 x 12,0", "=4.5*12", "m²", BV); c2 = s.d("Số pallet, xếp một lớp", "n3", "", 9, "pallet", cx); q3 = s.d("Tải trọng cháy riêng khu tập kết vật tư", "q3", "n3 x Qp / S3", f"={c2}*{qp}/{c1}", "MJ/m²", "", dd="#,##0.0")
qx = s.d("Trị số lớn nhất trong các khu", "q", "max(q1; q2; q3)", f"=MAX({q1},{q2},{q3})", "MJ/m²", "Bảng C.1" + Q6 + "; tài liệu [8] Thư mục tham khảo", ss("@", "1400", 1, "<=", 0), "q_NX", "#,##0.0"); s.d("Mức khống chế dùng để thiết kế", "qtk", "giới hạn vật liệu trong mọi khu của xưởng", NX["tai_trong_chay"], "MJ/m²", "Bảng quy mô hạng mục", f'={so(qx, 1)}&IF({qx}<=@," ≤ "," > ")&{so("@", 0)}', "q_NX_khong_che")
Sx = s.d("Diện tích gian lắp ráp", "S", "90,0 x 48,0 - 9,0 x 24,0", "=90*48-9*24", "m²", BV, khoa="S_NX_gian"); s.d("Trị số trung bình trên toàn gian", "qtb", "(12 x Q1 + (n2 + n3) x Qp) / S", f"=(12*{Q1}+({b2}+{c2})*{qp})/{Sx}", "MJ/m²", "", khoa="q_NX_tb", dd="#,##0.0")
s.muc("5. Các phòng và nhà phụ")
def ph(ten, S_ct, ds, gh_duoi, gh_tren, khoa):
    o = s.d(ten + ": diện tích", "S", S_ct[1:].replace("*", " x ").replace(".", ","), S_ct, "m²", BV); q = []
    for t, v, H in ds: q.append((s.d("   " + t, "m", "", v, "kg", "Giới hạn sử dụng phòng"), H))
    return s.d(ten + ": tải trọng cháy riêng", "q", "Σ(m x H) / S", "=(" + "+".join(f"{a}*{h}" for a, h in q) + f")/{o}", "MJ/m²", "Bảng C.1" + Q6, f'="{gh_duoi} ≤ "&{so("@", 0)}&IF(@<={gh_tren}," ≤ "," > ")&"{gh_tren:,}"'.replace(",}", "}").replace("1,400", "1 400"), khoa, "#,##0.0")
qd = ph("Phòng kỹ thuật điện nhà xưởng", "=9*5", [("Cáp điện", 400, Hp), ("Vỏ nhựa thiết bị đóng cắt", 100, Hv)], 181, 1400, "q_dien"); qv = ph("Văn phòng xưởng", "=9*8", [("Hồ sơ, giấy", 250, Hb), ("Bàn ghế gỗ", 350, Hg), ("Máy tính, thiết bị", 30, Hv)], 1, 180, "q_vp")
qt = ph("ND, phòng tủ điện", "=5.5*8", [("Cáp điện", 600, Hp), ("Vỏ nhựa thiết bị đóng cắt", 150, Hv)], 181, 1400, "q_ND_tu"); qm = ph("ND, phòng máy phát", "=6.5*8", [("Dầu diesel trong thùng ngày 500 lít", 420, Hd), ("Dầu bôi trơn", 40, Hd), ("Cáp điện", 100, Hp)], 181, 1400, "q_ND_mf"); qn = ph("NS, nhà sạc xe nâng (6 vị trí)", "=12*7", [("Lốp 6 xe", 480, Hl), ("Nhựa vỏ xe, khối pin 6 xe", 540, Hn), ("Cáp sạc", 60, Hp)], 181, 1400, "q_NS")
s.muc("6. Hạng của gian phòng và của nhà"); hg = lambda q: f'=IF({q}>2200,"C1",IF({q}>1400,"C2",IF({q}>180,"C3","C4")))'
for t, q, k in (("Gian chứa hàng nhà kho", gk, "hang_NK"), ("Gian lắp ráp nhà xưởng", qx, "hang_NX"), ("Phòng kỹ thuật điện nhà xưởng", qd, "hang_dien"), ("Văn phòng xưởng", qv, "hang_vp"), ("ND, phòng tủ điện", qt, "hang_ND1"), ("ND, phòng máy phát", qm, "hang_ND2"), ("Nhà sạc xe nâng", qn, "hang_NS")): s.d(t, "", "theo trị số q ở trên", hg(q), "hạng", "Bảng C.1" + Q6, khoa=k)
tl = s.d("Nhà xưởng: tỷ lệ diện tích các gian C1 đến C3", "", "(S gian lắp ráp + S phòng điện) / 4 320", f"=({Sx}+45)/4320*100", "%", "C.2.3.1" + Q6, ss("@", "10", 1, ">=", 0)); s.d("Nhà xưởng", "", "không có gian hạng A, B; tỷ lệ C1 đến C3 trên 10 %", f'=IF({tl}>10,"C","D")', "hạng nhà", "C.2.3" + Q6, khoa="hang_nha_NX"); s.d("Nhà kho", "", "một gian hạng C1 chiếm toàn bộ diện tích", f'=IF({gk}>180,"C","D")', "hạng nhà", "C.2.3" + Q6, khoa="hang_nha_NK"); s.d("Nhà trạm bơm", "", "dầu diesel dùng làm nhiên liệu cho động cơ bơm", "D", "hạng nhà", "Bảng C.1" + Q6)
s.ghi("Nhóm nguy cơ cháy nhà xưởng: nhóm 2, tải trọng cháy khống chế 900 MJ/m² không lớn hơn 1 400 MJ/m² nên không nhân hệ số tăng cường độ phun (TCVN 7336:2021). Nhà kho tính theo mục 6 TCVN 14496:2025, loại hàng vật liệu rắn cháy.")

# ======================================================================= T2 THOÁT NẠN
s = Sh("THOAT NAN", "TÍNH TOÁN THOÁT NẠN NHÀ XƯỞNG, NHÀ KHO"); s.dau()
for he, h, ten, r0, V, cap in (("NX", NX, "Nhà xưởng", 1.4, "(10,5 + 11,7) / 2", ("S13,5", "N76,5", 13.5, 76.5, 90, 48)), ("NK", NK, "Nhà kho", 1.2, "(12,0 + 14,4) / 2", ("S3", "N36", 3, 36, 48, 72))):
    i = 1 if he == "NX" else 2; s.muc(f"{i}. {ten}"); n = len(DA["cua"][he]["TN"]); L, W = h["dai_x"], h["dai_y"]
    N = s.d("Số người có mặt lớn nhất", "N", "", h["nguoi"], "người", "Công nghệ", khoa=f"N_{he}"); v = s.d("Khối tích gian phòng", "V", f"{L},0 x {W},0 x {V}", f"={L}*{W}*({h['H_ranh_thu']}+{h['H_dinh']})/2/1000", "1000 m³", BV, dd="#,##0.000")
    hp = s.d("Chiều cao PCCC", "Hp", "nửa tổng khoảng cách từ mặt đường -0,150 đến sàn và đến trần", f"=(0.15+0.15+({h['H_ranh_thu']}+{h['H_dinh']})/2)/2" if False else f"=(0.15+0.15+{h['H_dinh']})/2", "m", "1.4.9" + Q6, ss("@", "12", 2, "<=", 0), f"Hpccc_{he}")
    cu = s.d("Số lối ra thoát nạn", "n", "đếm trên mặt bằng", n, "lối", "3.2.5" + Q6, ss("@", "2", 0, ">="), f"so_cua_{he}"); b_ = s.d("Chiều rộng mỗi cửa, hai cánh cùng mở", "b", "", r0, "m", "3.2.9" + Q6, ss("@", "1.2" if he == "NX" else "0.8", 1, ">="), f"rong_cua_{he}"); s.d("Chiều cao thông thủy cửa", "h", "", 2.2, "m", "3.2.9" + Q6, ss("@", "1.9", 1, ">="))
    dm = s.d("Số người trên 1 m chiều rộng lối ra", "k", "nội suy: 40 nghìn m³: 175; 50 nghìn m³: 195", f"=175+(195-175)*({v}-40)/(50-40)", "người/m", "Bảng G.7, hạng C1 đến C3, bậc IV, S0" + Q6, khoa=f"G7_{he}", dd="#,##0.0")
    cd_ = s.d("Chiều rộng cần thiết", "Bct", "N / k, không nhỏ hơn 0,9 m", f"=MAX({N}/{dm},0.9)", "m", "G.2.2.1" + Q6, khoa=f"Bct_{he}"); s.d("Chiều rộng còn lại khi một cửa bị chặn", "B", "(n - 1) x b", f"=({cu}-1)*{b_}", "m", "3.2.8" + Q6, ss("@", cd_, 2, ">="), f"Bcon_{he}", "#,##0.0"); s.d("Số người một cửa phải cho qua khi một cửa bị chặn", "", "N / (n - 1), so với k x b", f"={N}/({cu}-1)", "người", "G.2.2.1" + Q6, ss("@", f"{dm}*{b_}", 1), dd="#,##0.0")
    dc = s.d("Đường chéo mặt bằng", "D", f"({L},0² + {W},0²)^0,5", f"=SQRT({L}^2+{W}^2)", "m", BV, dd="#,##0.0"); x1, x2 = cap[2], cap[3]; s.d(f"Khoảng cách giữa hai cửa {cap[0]} và {cap[1]}", "a", f"(({TIM(x2)} - {TIM(x1)})² + {W},0²)^0,5", f"=SQRT(({x2}-{x1})^2+{W}^2)", "m", "3.2.8" + Q6 + ", nhà có chữa cháy tự động toàn nhà: từ 1/3 D", ss("@", f"{dc}/3", 1, ">="), f"phan_tan_{he}", "#,##0.0")
    g3 = s.d("Khoảng cách giới hạn", "L0", "nội suy: 40 nghìn m³: 160 m; 50 nghìn m³: 180 m", f"=160+(180-160)*({v}-40)/(50-40)", "m", "Bảng G.3, hạng C1 đến C3, bậc IV, S0, mật độ ≤ 1 người/m²; G.1.3.2" + Q6, dd="#,##0.0", khoa=f"G3_{he}"); t = 20 if he == "NX" else 30
    tg = s.d(f"Mức tăng khi gian phòng cao {TIM(h['H_dinh'])} m", "", f"cao đến {12 if t == 20 else 18} m", t, "%", "G.1.3.3" + Q6); gh = s.d("Khoảng cách giới hạn sau khi tăng", "Lgh", "L0 x (1 + mức tăng), không quá 240 m", f"=MIN({g3}*(1+{tg}/100),240)", "m", "G.1.3.3" + Q6, khoa=f"Lgh_{he}", dd="#,##0.0")
    r1 = s.n
    for d in [d for d in b.DUONG_THOAT_NAN if d["he"] == he]:
        sg = [abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(d["ds"], d["ds"][1:])]; x, y = d["ds"][0]
        s.d((f"{d['phong']}, góc xa" if "phong" in d else f"Điểm xa nhất của phần sàn gần cửa") + f" ({TIM(x)}; {TIM(y)}) đến cửa {d['cua'].replace('.', ',')}", "L", " + ".join(TIM(round(a, 2)) for a in sg), "=" + "+".join(f"{a:g}" for a in sg), "m", "3.3.2, G.1.3.1" + Q6, ss("@", gh, 1))
    mx = s.d("Đường thoát nạn dài nhất", "Lmax", "lớn nhất các dòng trên", f"=MAX(E{r1}:E{s.n - 1})", "m", "G.1.3.1" + Q6, ss("@", gh, 1), f"Lmax_{he}", "#,##0.0")
    Sd = s.d("Diện tích lối đi", "Sl", "gian lắp ráp trừ dây chuyền và khu tập kết: 4 104 - 12 x 18 x 2 - 4,5 x 27" if he == "NX" else "sàn trừ kệ: 3 456 - 51,3 x 19,4", "=4104-12*18*2-4.5*27" if he == "NX" else "=3456-51.3*19.4", "m²", BV, dd="#,##0.0"); s.d("Mật độ dòng người trên lối đi chung", "δ", "N / Sl", f"={N}/{Sd}", "người/m²", "Chú thích Bảng G.3" + Q6, ss("@", "1", 3, "<=", 0), dd="0.000")
    if he == "NX": s.d("Bề rộng lối đi giữa hai dây chuyền", "", "14,0 - 10,0", "=14-10", "m", "3.3.6" + Q6, ss("@", "1", 1, ">=")); s.d("Bề rộng cửa phòng trong nhà, ra qua gian lắp ráp", "", "", 1.0, "m", "3.2.1 c, 3.2.9" + Q6, ss("@", "0.8", 1, ">="))
    else: s.d("Bề rộng lối đi giữa hai dãy kệ", "", "11,2 - 7,9", "=11.2-7.9", "m", "3.3.6" + Q6, ss("@", "1", 1, ">=")); s.d("Lối đi ngang tại khoang 10: bề rộng", "", "43,4 - 40,7", "=43.4-40.7", "m", "3.3.6" + Q6, ss("@", "1", 1, ">=")); s.d("Lối đi ngang tại khoang 10: chiều cao thông thủy", "", "đầu phun trong giá +2,75; khống chế +2,50", KE["cao_loi_di_ngang"], "m", "3.3.6" + Q6, ss("@", "2", 1, ">="))
s.muc("3. Nhà phụ"); 
for d in [d for d in b.DUONG_THOAT_NAN if d["he"] not in ("NX", "NK")]: s.d(f"{HM[d['he']]['ten']}: điểm xa nhất đến cửa {d['cua'].replace('.', ',')}", "L", d.get("ghi", "đo theo đường đi vuông góc"), {"TB": "=3.35+6.2+3*2.5+1+4.05"}.get(d["he"], "=" + "+".join(f"{abs(p[0] - q[0]) + abs(p[1] - q[1]):g}" for p, q in zip(d["ds"], d["ds"][1:]))), "m", "3.2.5, 3.2.6.2" + Q6 + ": một lối ra trực tiếp ra ngoài", dd="#,##0.0", khoa=f"L_{d['he']}_{d['cua']}")
s.ghi("Chiều dài đo dọc theo đường đi vuông góc: nhà xưởng đi giữa các dây chuyền theo bản vẽ KT-02; nhà kho đi theo lối đi giữa kệ và lối ngang khoang 10. Khe 1,1 m giữa kệ đơn và tường bị cột chiếm chỗ, không tính là đường thoát nạn.")

# ======================================================================= T11 HÚT KHÓI
def hut_khoi(he):
    nx = he == "NX"; qs = [q for q in b.QUAT if q["he"] == he]; cs = [c for c in b.CUA_CAP_BU if c["he"] == he]; q0 = qs[0]
    s = Sh(f"HUT KHOI {he}", f"TÍNH TOÁN HÚT KHÓI, CẤP KHÔNG KHÍ BÙ {'NHÀ XƯỞNG' if nx else 'NHÀ KHO'}"); s.dau(); s.muc("1. Vùng khói")
    Sv = s.d("Diện tích một vùng khói", "Sv", "45,0 x 48,0" if nx else "48,0 x 36,0", "=45*48" if nx else "=48*36", "m²", "D.4, D.7" + Q6, ss("@", "3000", 0), f"S_vung_{he}", "#,##0"); nv = s.d("Số vùng khói", "nv", "ngăn bằng màn cố định tại trục 6, x = 45,0 m" if nx else "chia theo diện tích, ranh tại y = 36,0 m, không treo màn", 2, "vùng", "D.7" + Q6)
    nd = s.d("Số vùng hút khói chạy đồng thời", "nc", "có màn ngăn khói: chỉ vùng có cháy" if nx else "không có màn: bật toàn bộ các vùng", 1 if nx else 2, "vùng", "D.7" + Q6); y = s.d("Cao độ biên dưới lớp khói", "y", "mép dưới màn ngăn khói" if nx else "", b.MAN_KHOI["z_duoi"] if nx else 2.5, "m", "D.1.2" + Q6, ss("@", "2", 1, ">=", 0), f"y_{he}")
    if nx: s.d("Chiều cao màn tại đỉnh mái", "hm", "11,70 - 4,00", f"={NX['H_dinh']}-{y}", "m", "D.7" + Q6, khoa="cao_man"); s.d("Diện tích màn ngăn khói", "Am", "48,0 x ((10,5 + 11,7) / 2 - 4,0)", f"=48*((10.5+11.7)/2-{y})", "m²", "Vật liệu không cháy; Chú thích D.7" + Q6, khoa="S_man", dd="#,##0.0")
    s.muc("2. Lưu lượng khói"); Pf = s.d("Chu vi đám cháy, nhà có chữa cháy tự động", "Pf", "", 12, "m", T56, ss("@", "12", 0), f"Pf_{he}"); Ks = s.d("Hệ số, hút khói bằng quạt", "Ks", "", 1.0, "-", T56)
    G = s.d("Lưu lượng khối lượng khói một vùng", "G", "678,8 x Pf x y^1,5 x Ks", f"=678.8*{Pf}*{y}^1.5*{Ks}", "kg/h", T56, khoa=f"G_{he}", dd="#,##0"); gm = s.d("Trọng lượng riêng của khói", "γ", "", 5, "N/m³", T56); ro = s.d("Khối lượng riêng của khói", "ρk", "γ / 9,81", f"={gm}/9.81", "kg/m³", "", dd="0.000"); s.d("Nhiệt độ khói tương ứng", "tk", "353 / ρk - 273", f"=353/{ro}-273", "°C", "", ss("@", "600", 0), dd="#,##0")
    Lv = s.d("Lưu lượng thể tích một vùng", "L", "G / ρk", f"={G}/{ro}", "m³/h", T56, khoa=f"L_{he}", dd="#,##0"); nq = s.d("Số quạt mỗi vùng", "nq", "đếm trên mặt bằng", len([q for q in qs if q["vung"] == qs[0]["vung"]]), "quạt", ""); s.d("Diện tích lớn nhất một miệng hút phục vụ", "S1", "phần sàn gần từng quạt nhất, đo trên mặt bằng", max(K["quat_S"][q["ma"]] for q in qs), "m²", "D.7" + Q6, ss("@", "1000", 0), f"S_quat_{he}", "#,##0")
    L1 = s.d("Lưu lượng cần của một quạt", "Lq", "L / nq", f"={Lv}/{nq}", "m³/h", "", dd="#,##0", khoa=f"Lq_can_{he}"); Lc = s.d("Lưu lượng chọn của một quạt", "Lc", "", q0["Q"], "m³/h", TN, ss("@", L1, 0, ">="), f"Lq_{he}"); s.d("Tổng lưu lượng quạt chạy đồng thời", "ΣL", "nc x nq x Lc", f"={nd}*{nq}*{Lc}", "m³/h", "", khoa=f"L_tong_{he}", dd="#,##0"); SL = R[f"L_tong_{he}"][1]
    s.muc("3. Cột áp và công suất quạt"); lo = s.d("Lỗ mở mái, lưới và van của quạt", "f0", "1,4 x 1,4", f"={b.LO_QUAT}^2", "m²", "Bản vẽ KC-06, KC-07"); v0 = s.d("Vận tốc qua lỗ mở", "v0", "Lc / 3600 / f0", f"={Lc}/3600/{lo}", "m/s", ""); D = s.d("Đường kính cánh quạt", "D", "", q0["D"] / 1000, "m", TN); v1 = s.d("Vận tốc tại miệng xả đứng", "v1", "Lc / 3600 / (π x D² / 4)", f"={Lc}/3600/(PI()*{D}^2/4)", "m/s", "D.9 d" + Q6)
    z0 = s.d("Hệ số cản cục bộ: lưới, van tự mở", "ζ0", "", 3.0, "-", "Sổ tay thủy lực thông gió"); z1 = s.d("Hệ số cản cục bộ: miệng xả", "ζ1", "", 1.0, "-", "Sổ tay thủy lực thông gió"); dp = s.d("Tổn thất áp suất với khói nóng", "ΔPk", "ζ0 x ρk x v0² / 2 + ζ1 x ρk x v1² / 2", f"={z0}*{ro}*{v0}^2/2+{z1}*{ro}*{v1}^2/2", "Pa", "", dd="#,##0.0"); dl = s.d("Quy về không khí 20 °C, 1,2 kg/m³", "ΔP20", "ΔPk x 1,2 / ρk", f"={dp}*1.2/{ro}", "Pa", "", dd="#,##0.0"); pc = s.d("Áp suất toàn phần chọn ở 20 °C", "P20", "", q0["P20"], "Pa", TN, ss("@", dl, 0, ">="), f"P20_{he}")
    et = s.d("Hiệu suất quạt", "η", "", .6, "-", TN); kdt = s.d("Hệ số dự trữ động cơ", "k", "", 1.15, "-", "Sổ tay thông gió"); Nt = s.d("Công suất trục yêu cầu, không khí 20 °C", "Nt", "Lc x P20 / (3600 x 1000 x η) x k", f"={Lc}*{pc}/(3600*1000*{et})*{kdt}", "kW", "khởi động và thử ở nhiệt độ thường"); Nq = s.d("Công suất động cơ chọn", "N", "", q0["kW"], "kW", TN, ss("@", Nt, 1, ">="), f"N_quat_{he}", "#,##0.0"); s.d("Tổng công suất quạt chạy đồng thời", "ΣN", "nc x nq x N", f"={nd}*{nq}*{Nq}", "kW", "", khoa=f"N_quat_tong_{he}", dd="#,##0.0"); s.d("Khả năng chịu nhiệt của quạt", "", "600 °C trong 1 h", 600, "°C", "D.9 a" + Q6)
    s.muc("4. Cấp không khí bù qua cửa cuốn tự mở"); ro_ = 1.2
    Gq = s.d("Lưu lượng khối lượng quạt hút khi khói nóng", "Gq", "ΣL x ρk", f"={SL}*{ro}", "kg/h", "", dd="#,##0"); s.d("Diện tích cửa tối thiểu", "Fmin", "Gq / (3600 x 1,2 x 6)", f"={Gq}/(3600*1.2*6)", "m²", "D.14.5 a" + Q6 + ", vận tốc không quá 6 m/s", khoa=f"Fmin_{he}"); Fm = R[f"Fmin_{he}"][1]
    fs = []
    for c in [c for c in cs if c["vung"] == cs[0]["vung"]]:
        h = min(c["cao"], c["cao_duoi_khoi"]); fs.append(s.d(f"Cửa {c['ma'][3:]}: phần nằm dưới lớp khói", "F", f"{TIM(c['rong'])} x {TIM(h)}", f"={c['rong']}*{h}", "m²", BV))
    Fb = s.d("Tổng diện tích các cửa" + (", mỗi vùng hai cửa" if nx else ""), "ΣF", "", f"=SUM({fs[0]}:{fs[-1]})", "m²", "D.14.5 a" + Q6, ss("@", Fm, 1, ">=", 2), f"F_cap_{he}"); s.d("Vận tốc qua cửa khi khói nóng", "v", "Gq / (3600 x 1,2 x ΣF)", f"={Gq}/(3600*1.2*{Fb})", "m/s", "D.14.5 a" + Q6, ss("@", "6", 2, "<=", 0), f"v_cap_{he}")
    s.d("Vận tốc khi mới khởi động, hút không khí lạnh", "v'", "ΣL / 3600 / ΣF", f"={SL}/3600/{Fb}", "m/s", "D.14.5 a" + Q6, ss("@", "6", 2, "<=", 0)); v2 = s.d("Như trên, chỉ một cửa mở được" + ("" if nx else " (W7)"), "v''", "ΣL / 3600 / F", f"={SL}/3600/{fs[0]}", "m/s", "D.14.5 a" + Q6, ss("@", "6", 2, "<=", 0), f"v_cap_1_{he}"); dpc = s.d("Chênh áp trên cửa thoát nạn khi chỉ một cửa cấp bù mở", "Δp", "2,5 x 1,2 x v''² / 2", f"=2.5*1.2*{v2}^2/2", "Pa", "D.1.6; trị số so sánh 50 Pa theo D.12 d" + Q6, ss("@", "50", 1, "<=", 0), f"dP_cua_{he}", "#,##0.0")
    s.d("Lực kéo cửa do chênh áp, cánh " + ("0,7" if nx else "0,6") + " x 2,2 m", "Fc", "Δp x b x h / 2", f"={dpc}*{.7 if nx else .6}*2.2/2", "N", "D.1.6" + Q6, dd="#,##0.0"); zq = (NX["H_ranh_thu"] + .05 * 20.5) if nx else (NK["H_ranh_thu"] + .1 * 21); s.d("Khoảng cách đứng miệng hút - đỉnh phần cấp gió", "", f"{TIM(round(zq, 2))} - {TIM(cs[0]['cao_duoi_khoi'])}", f"={round(zq, 3)}-{cs[0]['cao_duoi_khoi']}", "m", "D.13 f" + Q6, ss("@", "1.5", 1, ">=")); s.d("Khoảng cách ngang từ quạt đến cửa cấp bù gần nhất", "", "đo trên mặt bằng", round(min(math.hypot(q["x"] - c["x"], q["y"] - c["y"]) for q in qs for c in cs), 1), "m", "D.13 c" + Q6, ss("@", "5", 1, ">=", 0))
    s.muc("5. Vị trí quạt"); s.trong(); s.n -= 1
    s.bang(["TT", "Quạt", "Vùng", "Tủ điều khiển", "x (m)", "y (m)", "S phục vụ (m²)", "Lưu lượng; áp suất; công suất"], [[i + 1, q["ma"], q["vung"][3:], q["tu"], float(q["x"]), float(q["y"]), K["quat_S"][q["ma"]], f"{q['Q']:,} m³/h; {q['P20']} Pa (20 °C); {TIM(q['kW'])} kW".replace(",", " ", 1)] for i, q in enumerate(qs)], {4: "0.0", 5: "0.0", 6: "#,##0"}, can=["center"] * 8)
    s.ghi("Tác động: " + ("hai đầu báo cháy khói cùng vùng khói, hoặc công tắc dòng chảy, hoặc nút bấm tay tại BV và tại tủ quạt. Quạt chạy ở vùng có cháy, hai cửa cuốn của vùng đó mở cùng lúc." if nx else "tín hiệu công tắc dòng chảy, công tắc áp lực của các cụm van VA, VB, VC, trễ 4 ± 1 min để đầu phun mở trước (mục 8.7 TCVN 14496:2025); hoặc nút bấm tay tại BV và tại tủ quạt. Bốn quạt và ba cửa W7, S18, S30 hoạt động cùng lúc.") + " Thông gió chung tắt trước khi quạt khói chạy (D.1.4" + Q6 + ").")
hut_khoi("NX"); hut_khoi("NK")

# ======================================================================= T13 BÁO CHÁY
s = Sh("BAO CHAY", "TÍNH TOÁN, BỐ TRÍ HỆ THỐNG BÁO CHÁY TỰ ĐỘNG"); s.dau(); dem = lambda f: sum(1 for d in b.THIET_BI_VONG if f(d))
s.muc("1. Khoảng cách đầu báo, tia chiếu, nút ấn"); s.d("Nhà xưởng: cao nhất của gian phòng", "H", "", NX["H_dinh"], "m", "1.5.6" + Q10 + ": trên 10 m phải có đầu báo", ss("@", "10", 1, ">=", 0))
bx = s.d("Đầu báo khói kiểu điểm: bước theo x", "a", "", 9.0, "m", T14, ss("@", "10.2", 1)); by = s.d("Đầu báo khói kiểu điểm: bước theo y", "b", "48,0 / 5", "=48/5", "m", T14, ss("@", "10.2", 1)); s.d("Điểm xa đầu báo nhất", "R", "(a² + b²)^0,5 / 2", f"=SQRT({bx}^2+{by}^2)/2", "m", T14, ss("@", "7.2", 2, "<=", 1), "R_khoi_NX"); s.d("Khoảng cách đến tường", "", "b / 2", f"={by}/2", "m", T14, ss("@", "5.1", 1)); s.d("Khoảng cách đầu báo đến mái", "", "", .45, "m", T14, ss("@", "0.6", 2)); s.d("Số đầu báo khói gian lắp ráp", "", "10 x 5", "=10*5", "đầu", T14, khoa="so_khoi_NX_gian", dd="0")
for t, v, g in [(p[0], K["phong " + p[0]], 7.2 if "Thay" not in p[0] else 5.1) for p in DA["NX_phong"]["khoi_phu"]["phong"]]: s.d(f"{t}: điểm xa đầu báo nhất", "R", "hai đầu báo " + ("khói" if g == 7.2 else "nhiệt") + ", đo trên mặt bằng", round(v, 2), "m", T14, ss("@", str(g), 2, "<=", 1))
s.d("Nhà kho, tia chiếu: bước lớn nhất", "", "19 - 6", "=19-6", "m", T14, ss("@", "14.4", 1), "tia_buoc"); s.d("Nhà kho, tia chiếu: cách tường song song lớn nhất", "", "", 6.0, "m", T14, ss("@", "7.2", 1)); s.d("Chiều dài tia", "l", "((23,7 - 0,3)² + (23,4 x 0,1)²)^0,5", "=SQRT((23.7-0.3)^2+(23.4*0.1)^2)", "m", T14, ss("@", "100", 1, "<=", 0), "tia_dai"); s.d("Tia cách mái", "", "", .5, "m", T14, ss("@", "0.6", 1)); s.d("Tia cách đỉnh hàng cao nhất", "", "12,03 - 0,5 - 8,5", f"=12.03-0.5-{KE['cao_xep_hang']}", "m", "Bản vẽ KT-07"); s.d("Tia cách mép xà mái gần nhất", "", "19,0 - 18,0 - 0,125", "=19-18-0.125", "m", "Bản vẽ KC-07")
for he in ("NX", "NK"): s.d(f"{'Nhà xưởng' if he == 'NX' else 'Nhà kho'}: quãng đường xa nhất đến nút ấn", "", f"điểm ({TIM(K[he + '_nut_diem'][0])}; {TIM(K[he + '_nut_diem'][1])}), đo theo lối đi", round(K[he + "_nut_xa"], 1), "m", T14, ss("@", "30", 1, "<=", 0), f"nut_xa_{he}", "0.0")
s.muc("2. Vùng phát hiện cháy"); dm = lambda v, k: dem(lambda d: d.get("vung") == v and d["kh"] in k); hh = []
for v, (t, S) in b.VUNG_BAO_CHAY.items(): hh.append([len(hh) + 1, t, v, "", float(S) if S else "-", dm(v, ("KHOI", "TIA-P")), dm(v, ("NHIET",)), "; ".join(x for x in (f"{dm(v, ('NUT',))} nút ấn" if dm(v, ("NUT",)) else "", f"{dm(v, ('MD-GS',))} tín hiệu từ cụm van" if dm(v, ("MD-GS",)) else "") if x)])
r0, r1 = s.bang(["TT", "Vùng", "Ký hiệu", "", "Diện tích (m²)", "Khói, tia", "Nhiệt", "Thiết bị khác"], hh, {4: "#,##0"})
s.w.cell(s.n, 1); s.dau(); s.d("Vùng có đầu báo lớn nhất", "", "trừ vùng tính theo cụm van chữa cháy", "=MAX(" + ",".join(f"E{r0 + i}" for i, v in enumerate(b.VUNG_BAO_CHAY) if not v in ("NX-6", "NK-5", "NK-3", "NK-4")) + ")", "m²", T14, ss("@", "2000", 0), "vung_lon_nhat", "#,##0")
s.muc("3. Số địa chỉ, chiều dài cáp từng vòng")
def dai_dung(v, z0):
    ds = b.VONG[v]; t = 0
    for p, q in zip(ds, ds[1:]):
        zt = z0 if p["he"] in ("NX", "NK") else 3.0; d = math.hypot(p["x"] - q["x"], p["y"] - q["y"]) if p["he"] == q["he"] else 9
        t += abs(p["z"] - q["z"]) if d < 1 or max(p["z"], q["z"]) >= zt else abs(zt - p["z"]) + abs(zt - q["z"])
    return round(t, 1)
GH = 125; LV = {}
for v in b.VONG:
    n = {k: dem(lambda d: d["vong"] == v and d["kh"] == k) for k in ("KHOI", "NHIET", "TIA-P", "NUT", "MD-GS", "MD-DK", "MD-CL")}; ng, du = b.dai_cap(b.CAP_VONG[v]), dai_dung(v, 5.4)
    s.d(f"Vòng {v}: số địa chỉ", f"n{v}", "khói + nhiệt + tia + nút ấn + mô đun vào + mô đun ra + cách ly", "=" + "+".join(str(x) for x in n.values()), "địa chỉ", TN + f": mỗi vòng không quá {GH} địa chỉ, để dự phòng 20 %", ss("@", f"{GH}*0.8", 0), f"n_vong_{v}", "0"); LV[v] = s.d(f"Vòng {v}: chiều dài cáp", f"l{v}", f"({TIM(ng)} theo mặt bằng + {TIM(du)} đoạn đứng) x 1,1", f"=({ng}+{du})*1.1", "m", "Mặt bằng tuyến cáp", khoa=f"l_vong_{v}", dd="#,##0")
s.d("Tổng số địa chỉ", "Σn", "", "=" + "+".join(R[f"n_vong_{v}"][1] for v in b.VONG), "địa chỉ", "", khoa="n_tong", dd="0"); s.d("Số địa chỉ nhiều nhất giữa hai mô đun cách ly", "", "đếm theo thứ tự đi cáp", K["max_giua_CL"], "địa chỉ", T14, ss("@", "32", 0), "max_giua_CL")
s.muc("4. Mức âm báo động tại điểm bất lợi"); La = s.d("Mức âm của chuông báo cháy tại 1 m", "L1", "", b.MUC_AM_COI, "dB(A)", TN, ss("@", "120", 0), "L1_chuong"); nen = {"NX": s.d("Tiếng ồn nền nhà xưởng khi sản xuất", "Ln", "", 75, "dB(A)", "Công nghệ"), "NK": s.d("Tiếng ồn nền nhà kho", "Ln", "", 70, "dB(A)", "Công nghệ")}
for he, t in (("NX", "Nhà xưởng"), ("NK", "Nhà kho")):
    x0, y0 = K[he + "_am_diem"]; cs = []
    if he == "NX":
        for d in b.CHUONG_DEN:
            if d["he"] == "NX" and not d.get("voi", "").startswith("thay"): cs.append((max(1, math.hypot(d["x"] - x0, d["y"] - y0)), f"SQRT(({d['x']:g}-{x0:g})^2+({d['y']:g}-{y0:g})^2)"))
        cs.sort(); fx = "+".join(f"10^(({La}-20*LOG10({c[1]}))/10)" for c in cs[:8]); gt = f"điểm ({TIM(x0)}; {TIM(y0)}), cộng năng lượng 8 chuông gần nhất, khoảng cách đường thẳng"
    else:
        f = kb.luoi("NK"); o, _ = kb.gan(f, x0, y0); D = kb.dij(f, [(o, 0)], True)[0]
        for d in b.CHUONG_DEN:
            if d["he"] == "NK": p, e = kb.gan(f, d["x"], d["y"]); cs.append((round(float(D[p]) + max(e, 1), 1),))
        cs.sort(); fx = "+".join(f"10^(({La}-20*LOG10({c[0]:g}))/10)" for c in cs[:8]); gt = f"điểm ({TIM(x0)}; {TIM(y0)}), 8 chuông gần nhất, khoảng cách theo lối đi giữa kệ: " + "; ".join(TIM(c[0]) for c in cs[:8]) + " m"
    s.d(f"{t}: mức âm nhỏ nhất", "L", gt, f"=10*LOG10({fx})", "dB(A)", T14 + ": từ 65 dB(A) và cao hơn nền 5 dB(A)", ss("@", f"MAX(65,{nen[he]}+5)", 1, ">=", 0), f"am_{he}", "0.0")
s.muc("5. Khối lượng thiết bị báo cháy"); dv = {"KHOI": "Đầu báo cháy khói kiểu điểm, địa chỉ", "NHIET": "Đầu báo cháy nhiệt kiểu điểm, địa chỉ", "TIA-P": "Đầu báo cháy khói tia chiếu (kèm tấm phản xạ)", "NUT": "Nút ấn báo cháy địa chỉ", "MD-GS": "Mô đun giám sát đầu vào", "MD-DK": "Mô đun điều khiển đầu ra", "MD-CL": "Mô đun cách ly ngắn mạch"}; nha = ["NX", "NK", "TB", "ND", "NS", "BV"]
hh = [[i + 1, t, *[dem(lambda d: d["kh"] == k and d["he"] == h) for h in nha[:2]], None, None, None, None] for i, (k, t) in enumerate(dv.items())]
hh = []
for i, (k, t) in enumerate(list(dv.items()) + [("CHUONG", "Chuông kèm đèn chớp báo cháy")]):
    L_ = b.CHUONG_DEN if k == "CHUONG" else b.THIET_BI_VONG; c = [sum(1 for d in L_ if d["kh"] == k and d["he"] == h) for h in nha]; hh.append([i + 1, t, c[0], f"TB: {c[2]}; ND: {c[3]}; NS: {c[4]}; BV: {c[5]}", "=C{r}+F{r}+" + "+".join(str(x) for x in c[2:]), c[1], "bộ" if k in ("CHUONG", "TIA-P") else "cái", "Trung tâm 4 vòng, 1 bộ, đặt tại BV" if i == 0 else ""])
r0, r1 = s.bang(["TT", "Thiết bị", "NX", "Nhà phụ", "Tổng", "NK", "Đơn vị", "Ghi chú"], hh, {4: "0"})
for i, k in enumerate(list(dv) + ["CHUONG"]): R[f"sl_{k}"] = (s.ten, f"E{r0 + i}")

# ======================================================================= ẮC QUY, SỤT ÁP
s = Sh("AC QUY-SUT AP", "DUNG LƯỢNG ẮC QUY TRUNG TÂM BÁO CHÁY, SỤT ÁP CÁP TÍN HIỆU"); s.muc("1. Dòng điện tiêu thụ (24 V một chiều)"); S_ = lambda k: "=" + X(f"sl_{k}")
hh = [["Trung tâm báo cháy 4 vòng, màn hình", 1, 250.0, 400.0], ["Bảng theo dõi, điều khiển bơm, quạt", 1, 60.0, 150.0], ["Đầu báo cháy khói kiểu điểm", S_("KHOI"), .35, .35], ["Đầu báo cháy nhiệt", S_("NHIET"), .35, .35], ["Đầu báo khói tia chiếu", S_("TIA-P"), 5.0, 8.0], ["Nút ấn báo cháy", S_("NUT"), .35, .35], ["Mô đun giám sát đầu vào", S_("MD-GS"), .5, .5], ["Mô đun điều khiển đầu ra", S_("MD-DK"), .5, 2.0], ["Mô đun cách ly", S_("MD-CL"), .1, .1], ["Đèn chỉ thị thiết bị khi báo động (20 cái sáng)", 20, 0.0, 5.0], ["Chuông báo cháy 105 dB(A)", S_("CHUONG"), 0.0, 60.0], ["Đèn chớp báo cháy", S_("CHUONG"), 0.0, 40.0]]
r0, r1 = s.bang(["TT", "Thiết bị", "Số lượng", "", "Dòng thường trực (mA/cái)", "Dòng báo động (mA/cái)", "Cộng thường trực (mA)", "Cộng báo động (mA)"], [[i + 1, h[0], h[1], "", h[2], h[3], "=C{r}*E{r}", "=C{r}*F{r}"] for i, h in enumerate(hh)], {2: "0", 4: "0.00", 5: "0.00", 6: "#,##0.0", 7: "#,##0.0"}, vao=(4, 5))
s.trong(); s.dau(); s.muc("2. Dung lượng ắc quy"); I1 = s.d("Tổng dòng thường trực", "I1", "", f"=SUM(G{r0}:G{r1})/1000", "A", TN, khoa="I_thuong_truc", dd="0.000"); I2 = s.d("Tổng dòng báo động, toàn bộ chuông và đèn", "I2", "", f"=SUM(H{r0}:H{r1})/1000", "A", TN, khoa="I_bao_dong", dd="0.000"); t1 = s.d("Thời gian thường trực", "t1", "", 24, "h", T14); t2 = s.d("Thời gian báo động", "t2", "", 1, "h", T14); kk = s.d("Hệ số lão hóa, nhiệt độ", "k", "", 1.25, "-", T14); C_ = s.d("Dung lượng cần", "C", "k x (I1 x t1 + I2 x t2)", f"={kk}*({I1}*{t1}+{I2}*{t2})", "Ah", T14, khoa="C_ac_quy_can", dd="0.0"); s.d("Dung lượng chọn: 2 bình 12 V nối tiếp", "Cc", "", 40, "Ah", TN, ss("@", C_, 1, ">="), "C_ac_quy"); s.d("Dòng định mức bộ nguồn", "", "", 8, "A", TN, ss("@", I2, 1, ">="), "I_nguon")
s.muc("3. Sụt áp vòng tín hiệu: đứt cáp sát trung tâm, toàn bộ tải cấp từ một đầu"); rho = s.d("Điện trở suất đồng", "ρ", "", .0189, "Ω.mm²/m", "Dây ở 40 °C", dd="0.0000"); Av = s.d("Tiết diện cáp vòng", "A", "cáp chống cháy 2 x 1,5 mm²", 1.5, "mm²", "TCVN 7568-14:2025; 3.1.10" + Q6, khoa="A_vong")
Ud = s.d("Điện áp nhỏ nhất đầu vòng", "Ud", "", 24, "V", TN); Um = s.d("Điện áp làm việc nhỏ nhất của thiết bị", "Um", "", 17, "V", TN)
Ia = {"KHOI": .35, "NHIET": .35, "TIA-P": 8, "NUT": .35, "MD-GS": .5, "MD-DK": 2, "MD-CL": .1}
for v in b.VONG:
    n = {k: dem(lambda d: d["vong"] == v and d["kh"] == k) for k in Ia}; i_ = s.d(f"Vòng {v}: dòng khi báo động", "I", " + ".join(f"{n[k]} x {TIM(Ia[k])}" for k in Ia if n[k]) + " + 20 x 5", "=(" + "+".join(f"{n[k]}*{Ia[k]}" for k in Ia if n[k]) + "+20*5)/1000", "A", TN, dd="0.000"); s.d(f"Vòng {v}: sụt áp", "ΔU", "2 x ρ x l x I / A", f"=2*{rho}*{X(f'l_vong_{v}')}*{i_}/{Av}", "V", "", ss("@", f"{Ud}-{Um}", 2, "<=", 1), f"dU_vong_{v}")
s.muc("4. Sụt áp mạch chuông, đèn: toàn bộ tải đặt ở cuối mạch"); Ua = s.d("Điện áp cuối kỳ xả của ắc quy", "Ua", "", 21.6, "V", TN)
for m, ds in b.CAP_TIN_HIEU.items():
    n = [d for d in b.CHUONG_DEN if d["nac"] == m]; td = 4.0 if m == "X1" else 2.5; An = s.d(f"Mạch {m}: tiết diện cáp chống cháy 2 lõi", "A", "", td, "mm²", "3.1.10" + Q6, khoa=f"A_nac_{m}", dd="0.0"); i_ = s.d(f"Mạch {m}: dòng {len(n)} bộ chuông, đèn", "I", f"{len(n)} x (60 + 40) / 1000", f"={len(n)}*(60+40)/1000", "A", TN, dd="0.0"); l_ = s.d(f"Mạch {m}: chiều dài", "l", f"({TIM(b.dai_cap(ds))} + {len(n)} x 2,9) x 1,1", f"=({b.dai_cap(ds)}+{len(n)}*2.9)*1.1", "m", "Mặt bằng tuyến cáp", khoa=f"l_mach_{m}", dd="#,##0"); s.d(f"Mạch {m}: sụt áp", "ΔU", "2 x ρ x l x I / A", f"=2*{rho}*{l_}*{i_}/{An}", "V", "", ss("@", f"{Ua}-{Um}", 2, "<=", 1), f"dU_mach_{m}")

# ======================================================================= T14 CHIẾU SÁNG
s = Sh("CHIEU SANG", "ĐỘ RỌI CHIẾU SÁNG SỰ CỐ, KHOẢNG CÁCH NHÌN BIỂN CHỈ DẪN THOÁT NẠN"); s.dau(); s.muc("1. Thông số đèn")
ma_ = s.d("Đèn SC-A (nhà xưởng): cường độ sáng ở chế độ sự cố", "I", "đều trong góc 0 đến 80° so với phương thẳng đứng; khoảng 1 000 lm", 160, "cd", TN, khoa="I_SCA"); mb_ = s.d("Đèn SC-B (nhà kho, phòng, nhà phụ): cường độ sáng", "I", "như trên; khoảng 630 lm", 100, "cd", TN, khoa="I_SCB"); md_ = s.d("Hệ số duy trì", "k", "", .8, "-", T13); s.d("Thời gian làm việc của ắc quy trong đèn", "t", "", 120, "min", T13, ss("@", "120", 0, ">="), "t_den")
diem = {}; he_vat = {"NX": [(0, 12, 9, 36)], "NK": kb.KE_O}
def gop_den(he, x, y):
    o = []
    for d in b.SC:
        if d["he"] != he or "phong" in d: continue
        r = math.hypot(d["x"] - x, d["y"] - y)
        if r > d["z"] * math.tan(math.radians(80)) or any(kb.cat((d["x"], d["y"]), (x, y), c) for c in he_vat[he]): continue
        o.append((d["cd"] * .8 * d["z"] / (d["z"]**2 + r * r)**1.5, d))
    return sorted(o, key=lambda q: -q[0])
s.ghi("E = k x Σ I x h / (h² + d²)^1,5; h: chiều cao treo đèn; d: khoảng cách ngang từ đèn đến điểm tính. Đèn bị kệ, vách che và đèn ngoài góc 80° không tính.")
for he, t in (("NX", "Nhà xưởng"), ("NK", "Nhà kho")):
    s.muc(f"{2 if he == 'NX' else 3}. {t}"); a = K[he + "_E_diem"]; p = K[he + "_E_duong_min"][1:]; f = kb.luoi(he, no=.0); import numpy as np
    for nhan, (x, y), yc, kh in (("điểm tối nhất của khoảng trống", a, .5, "min"), ("điểm tối nhất trên tim đường thoát nạn", p, 1, "duong"), ("điểm sáng nhất", K[he + "_E_max_diem"], None, "max")):
        gd = gop_den(he, float(x), float(y)); gd = gd[:12]
        s.d(f"{t}: {nhan} ({TIM(round(float(x), 2))}; {TIM(round(float(y), 2))})", "E", f"{len(gd)} đèn; (h; d): " + "; ".join(f"({TIM(d['z'])}; {TIM(round(math.hypot(d['x'] - x, d['y'] - y), 1))})" for _, d in gd[:6]) + ("..." if len(gd) > 6 else ""), f"={md_}*(" + "+".join(f"{ma_ if d['cd'] == 160 else mb_}*{d['z']:g}/({d['z']:g}^2+({d['x']:g}-{float(x):g})^2+({d['y']:g}-{float(y):g})^2)^1.5" for _, d in gd) + ")", "lx", T13, ss("@", str(yc), 2, ">=", 1) if yc else None, f"E_{kh}_{he}")
    s.d(f"{t}: tỷ số độ rọi lớn nhất / nhỏ nhất", "", "", f"={R['E_max_' + he][1]}/{R['E_min_' + he][1]}", "-", T13, ss("@", "40", 1, "<=", 0), f"E_ty_{he}", "0.0")
    s.d(f"{t}: khoảng cách xa nhất nhìn thấy một biển chỉ dẫn", "", "đo trên mặt bằng, không bị kệ, vách che", round(K[he + "_bien_xa"], 1), "m", T13, ss("@", "30", 1, "<=", 0), f"bien_xa_{he}", "0.0")
s.muc("4. Các phòng, nhà phụ (một đèn SC-B ở giữa phòng)")
for t, h, dx, dy in (("Phòng kỹ thuật điện nhà xưởng", 3.2, 4, 2), ("Văn phòng xưởng", 3.2, 4, 3.5), ("Phòng thay đồ", 3.2, 4, 2.25), ("ND, phòng tủ điện", 3.5, 2.25, 3.5), ("ND, phòng máy phát", 3.5, 2.75, 3.5), ("BV, phòng trực", 3.0, 2.5, 2.9)): s.d(f"{t}: góc phòng, trừ viền 0,5 m", "E", f"h = {TIM(h)}; d = ({TIM(dx)}² + {TIM(dy)}²)^0,5", f"={md_}*{mb_}*{h}/({h}^2+{dx}^2+{dy}^2)^1.5", "lx", T13, ss("@", "0.5", 2, ">=", 1))
s.d("TB, gian máy bơm sàn -2,500: điểm giữa hai đèn", "E", "h = 5,5; d = 2,25 và 4,5 m ngang", f"=2*{md_}*{mb_}*5.5/(5.5^2+2.25^2+4.5^2)^1.5", "lx", T13, ss("@", "0.5", 2, ">=", 1))
s.muc("5. Kích thước chữ, số lượng đèn"); s.d("Chiều cao chữ, ký hiệu trên biển có đèn bên trong", "hb", "khoảng cách nhìn 30 m / 200", "=30/200*1000", "mm", T13, khoa="cao_bien", dd="0")
for t, v, k in (("Đèn chiếu sáng sự cố nhà xưởng", sum(1 for d in b.SC if d["he"] == "NX"), "sl_SC_NX"), ("Đèn chiếu sáng sự cố nhà kho", sum(1 for d in b.SC if d["he"] == "NK"), "sl_SC_NK"), ("Đèn chiếu sáng sự cố nhà phụ", sum(1 for d in b.SC if d["he"] not in ("NX", "NK")), "sl_SC_P"), ("Đèn LỐI RA", len(b.EXIT), "sl_EXIT"), ("Đèn chỉ hướng hai mặt", len(b.HUONG), "sl_HUONG")): s.d(t, "", "đếm trên mặt bằng", v, "bộ", "2.2.1, 2.2.2" + Q10 + "; " + T13, khoa=k)

# ======================================================================= T15 BÌNH
s = Sh("BINH CHUA CHAY", "TÍNH TOÁN TRANG BỊ BÌNH CHỮA CHÁY, DỤNG CỤ PHÁ DỠ"); s.dau(); nb = lambda he, kh, noi="": sum(x["sl"] for x in b.BINH if x["he"] == he and x["kh"] == kh and x["noi"] == noi)
for i, (he, t, S, m1, ca, gh, lo) in enumerate((("NX", "Nhà xưởng", 4320, 150, "3-A", 20, "trung bình"), ("NK", "Nhà kho", 3456, 100, "4-A", 15, "cao"))):
    s.muc(f"{i + 1}. {t}: mức nguy hiểm {lo}, đám cháy chất rắn (loại A)"); S1 = s.d("Diện tích cần bảo vệ", "S", "", S, "m²", "2.6.1" + Q10); s1 = s.d(f"Diện tích bảo vệ của một bình từ {ca}", "s", "", m1, "m²", "Điểm 7 " + T74); nc = s.d("Số bình cần", "nc", "S / s, làm tròn lên", f"=ROUNDUP({S1}/{s1},0)", "bình", "Điểm 7 " + T74, khoa=f"binh_can_{he}", dd="0"); s.d("Số bình bột ABC 8 kg, từ 4-A, bố trí", "n", f"{len([x for x in b.BINH if x['he'] == he and x['kh'] == 'BINH-BOT' and not x['noi']])} vị trí", nb(he, "BINH-BOT"), "bình", "Điểm 7 " + T74, ss("@", nc, 0, ">="), f"binh_{he}"); s.d("Quãng đường di chuyển xa nhất đến bình", "L", f"điểm ({TIM(K[he + '_binh_diem'][0])}; {TIM(K[he + '_binh_diem'][1])}), đo theo lối đi", round(K[he + "_binh_xa"], 1), "m", "2.6.2" + Q10 + "; điểm 7 " + T74, ss("@", "15", 1, "<=", 0), f"binh_xa_{he}", "0.0")
s.muc("3. Phòng và nhà phụ")
for x in [x for x in b.BINH if x["noi"]]: s.d(f"{x['noi']} ({x['he']})", "", {"BINH-BOT": "bình bột ABC xách tay 8 kg", "BINH-CO2": "bình khí CO₂ xách tay 5 kg", "BINH-XE": "bình bột ABC có bánh xe 35 kg"}[x["kh"]], x["sl"], "bình", "1.5.5 Bảng 2, 2.6.1, 2.6.3" + Q10)
s.muc("4. Tổng hợp")
for t, k in (("Bình bột ABC xách tay 8 kg", "BINH-BOT"), ("Bình khí CO₂ xách tay 5 kg", "BINH-CO2"), ("Bình bột ABC có bánh xe 35 kg", "BINH-XE")): s.d(t, "", "NX + NK + TB + ND + NS + BV", "=" + "+".join(str(sum(x["sl"] for x in b.BINH if x["he"] == h and x["kh"] == k)) for h in nha), "bình", "2.6" + Q10, khoa=f"sl_{k}", dd="0")
s.d("Bộ dụng cụ phá dỡ thô sơ", "", "mỗi nhà sản xuất, nhà kho độc lập 01 bộ; đặt tại BV nơi có người trực", len(b.TU_PHA_DO), "bộ", "2.7.1, mục 1, 2 Bảng E.1" + Q10, khoa="sl_PD"); s.ghi("Mỗi bộ: rìu từ 2 kg, xà beng dài từ 100 cm, búa từ 5 kg, kìm cộng lực tải cắt từ 60 kg. Bình đặt nơi dễ thấy, không cản lối thoát nạn; bình trên giá đỡ sàn tại đầu dây chuyền có biển chỉ vị trí.")

# ======================================================================= T12 MÁY PHÁT, CÁP
def bom():
    """Công suất động cơ bơm (kW): cụm A điện, cụm B điện, bù áp. Đọc kq-nuoc.json nếu có."""
    if not os.path.exists(KQ_N): return None
    d = json.load(open(KQ_N, encoding="utf-8")); o = {}
    def tim(x, duong=""):
        if isinstance(x, dict):
            for k, v in x.items(): tim(v, duong + "/" + str(k))
        elif isinstance(x, (int, float)): o[duong] = x
    tim(d); return d, o
def bom_kw(d): x = d["bom"]; return float(x["A1"]["kW"]), float(x["B1"]["kW"]), float(x["A3"]["kW"])
_bn = bom(); BOM = None
if _bn:
    d, _ = _bn
    try: BOM = bom_kw(d)
    except (KeyError, TypeError): BOM = None
CO_BOM = BOM is not None; PA, PB, PJ = BOM or (75.0, 22.0, 2.2)
s = Sh("MAY PHAT-CAP DIEN", "PHỤ TẢI ĐIỆN PHÒNG CHÁY, MÁY PHÁT DỰ PHÒNG, CÁP ĐIỆN"); s.dau(); s.muc("1. Phụ tải điện phòng cháy chạy đồng thời, một đám cháy"); cb = "3.1.10" + Q6 + "; H.3.2" + Q10
pA = s.d("Bơm điện cụm A (trong nhà, chữa cháy tự động)", "PA", "công suất động cơ theo bảng tính BT-01", float(PA), "kW", cb, khoa="P_bom_A", dd="0.0"); pB = s.d("Bơm điện cụm B (ngoài nhà)", "PB", "công suất động cơ theo bảng tính BT-01", float(PB), "kW", cb, khoa="P_bom_B", dd="0.0"); pJ = s.d("Bơm bù áp", "PJ", "công suất động cơ theo bảng tính BT-01", float(PJ), "kW", cb, khoa="P_bom_J", dd="0.0")
nXc = sum(c["kW"] for c in b.CUA_CAP_BU if c["he"] == "NX") / 2; nKc = sum(c["kW"] for c in b.CUA_CAP_BU if c["he"] == "NK")
fx = s.d("Quạt khói và cửa cấp bù nhà xưởng, một vùng", "P1", "3 x 11 + 2 x 0,75", f"={X('N_quat_tong_NX')}+2*0.75", "kW", "D.7" + Q6, dd="0.0"); fk = s.d("Quạt khói và cửa cấp bù nhà kho", "P2", "4 x 7,5 + 3 x 0,55", f"={X('N_quat_tong_NK')}+3*0.55", "kW", "D.7" + Q6, dd="0.0"); pF = s.d("Lấy nhà có tải lớn hơn", "PF", "max(P1; P2)", f"=MAX({fx},{fk})", "kW", "một đám cháy trong khu đất", dd="0.0"); pC = s.d("Trung tâm báo cháy, chiếu sáng sự cố, chiếu sáng trạm bơm, bộ nạp bơm diesel", "PC", "1 + 2 + 1 + 2", "=1+2+1+2", "kW", cb, dd="0.0")
s.muc("2. Chọn máy phát"); co = s.d("Hệ số công suất", "cosφ", "", .85, "-", TN); ef = s.d("Hiệu suất động cơ", "η", "", .92, "-", TN); S1 = s.d("Công suất biểu kiến khi chạy ổn định", "S1", "((PA + PB + PJ + PF) / η + PC) / cosφ", f"=(({pA}+{pB}+{pJ}+{pF})/{ef}+{pC})/{co}", "kVA", "", khoa="S_chay", dd="0.0")
km = s.d("Bội số dòng khởi động của bơm cụm A, khởi động mềm", "km", "", 3.0, "-", TN); Sk_ = s.d("Công suất khởi động bơm cụm A", "Sk", "km x PA / (η x cosφ)", f"={km}*{pA}/({ef}*{co})", "kVA", "", dd="0.0"); S2 = s.d("Công suất lúc khởi động bơm A sau cùng", "S2", "S1 - PA / (η x cosφ) + Sk", f"={S1}-{pA}/({ef}*{co})+{Sk_}", "kVA", "quạt khói chạy trước, trễ 10 s giữa các bước", dd="0.0")
xd = s.d("Điện kháng quá độ máy phát", "x'd", "", .25, "-", TN); Sg1 = s.d("Theo sụt áp 20 % khi khởi động bơm A", "Sa", "Sk x x'd x (1 / 0,2 - 1)", f"={Sk_}*{xd}*(1/0.2-1)", "kVA", "TCVN 7447", dd="0.0"); Sg2 = s.d("Theo quá tải ngắn hạn 1,5 lần", "Sb", "S2 / 1,5", f"={S2}/1.5", "kVA", TN, dd="0.0"); Sc = s.d("Công suất yêu cầu, dự phòng 10 %", "Syc", "1,1 x max(S1; Sa; Sb)", f"=1.1*MAX({S1},{Sg1},{Sg2})", "kVA", "", khoa="S_mf_can", dd="0.0")
cap_mf = [100, 125, 150, 180, 200, 250, 300, 350, 400, 500, 630]; Sm = s.d("Công suất dự phòng chọn", "Sm", "cấp công suất kế tiếp: 100; 125; 150; 180; 200; 250; 300; 350; 400; 500; 630", "=" + "".join(f"IF({Sc}<={c},{c}," for c in cap_mf) + "800" + ")" * len(cap_mf), "kVA", TN, ss("@", Sc, 0, ">=", 1), "S_mf", "0"); s.d("Sụt áp thực khi khởi động bơm A", "ΔU", "Sk x x'd / (Sm + Sk x x'd)", f"={Sk_}*{xd}/({Sm}+{Sk_}*{xd})*100", "%", "TCVN 7447", ss("@", "20", 1, "<=", 0), "dU_kd", "0.0")
tg = s.d("Thời gian chạy máy", "t", "bằng thời gian chữa cháy ngoài nhà", 3, "h", "H.1.3.3" + Q10); gd = s.d("Suất tiêu hao dầu ở tải 75 đến 100 %", "ge", "", .23, "lít/kVA.h", TN); s.d("Dầu cần cho thời gian chạy máy", "V", "ge x S1 x t", f"={gd}*{S1}*{tg}", "lít", "", ss("@", "500", 0), "V_dau", "0")
s.muc("3. Cáp điện: tiết diện theo dòng, sụt áp khi chạy và khi khởi động"); r2 = s.d("Điện trở suất đồng ở nhiệt độ làm việc", "ρ", "", .0225, "Ω.mm²/m", "TCVN 9207:2012", dd="0.0000"); kg = s.d("Hệ số hiệu chỉnh đặt cáp trong ống ngầm, nhóm mạch", "kn", "", .8, "-", "TCVN 9207:2012"); U = s.d("Điện áp dây", "U", "", 380, "V", "")
IZ = {1.5: 21, 2.5: 28, 4: 36, 6: 44, 10: 58, 16: 75, 25: 96, 35: 115, 50: 135, 70: 167, 95: 197, 120: 223, 150: 251, 185: 281, 240: 324}
def tron(p_kW, L_, kd, gh):     # tiết diện nhỏ nhất thoả dòng, sụt áp chạy 3 %, khởi động 10 %
    I = p_kW * 1000 / (3**.5 * 380 * .85 * .92)
    for a, z in IZ.items():
        if a >= 2.5 and z * .8 >= I * 1.1 and 3**.5 * .0225 * L_ * I * .85 / a / 380 * 100 <= gh and 3**.5 * .0225 * L_ * I * kd * .4 / a / 380 * 100 <= 10: return a
    return 300
ND_ = {"N1": ("Tủ bơm TĐ-B, trạm bơm", f"={pA}+{pB}+{pJ}", PA + PB + PJ), "N2": ("Tủ quạt TQ-X1 nhà xưởng", f"={fx}", 34.5), "N3": ("Tủ quạt TQ-X2 nhà xưởng", f"={fx}", 34.5), "N4": ("Tủ quạt TQ-K nhà kho và tủ TC-K", f"={fk}+1", 32.65), "N5": ("Tủ chiếu sáng sự cố TC-X", "=2", 2), "N6": ("Trung tâm báo cháy, phòng trực BV", "=2", 2)}
CAP = {}
def cap_dien(hang, gh):
    """hang: (mã, tên, công thức P, P số, L, hệ số khởi động, ghi chú)."""
    w = s.w; dau = ["TT", "Tuyến", "P (kW)", "L (m)", "I (A)", "A (mm²)", "So sánh I và Icp (A)", f"Sụt áp khi chạy, giới hạn {gh} %; khi khởi động, giới hạn 10 %"]; s.dau(dau)
    for stt, (ma, t, ct, P0, L_, kd, gc) in enumerate(hang, 1):
        r = s.n; a = tron(P0, L_, kd, gh); I = f"E{r}"; s._o(r, 1, stt); s._o(r, 2, t, "left"); s._o(r, 3, ct, dd="0.0"); s._o(r, 4, L_, dd="0.0"); s._o(r, 5, f"=C{r}*1000/(SQRT(3)*{U}*{co}*{ef})", dd="0.0"); s._o(r, 6, a, dd="0.0", dam=True); s._o(r, 7, f'={so(I, 1)}&IF({I}<={IZ[a]}*{kg}," ≤ "," > ")&{so(f"{IZ[a]}*{kg}", 1)}')
        du = f"SQRT(3)*{r2}*D{r}*{I}*{co}/F{r}/{U}*100"; dk = f"SQRT(3)*{r2}*D{r}*{I}*{kd}*0.4/F{r}/{U}*100"; s._o(r, 8, f'={so(du, 2)}&IF({du}<={gh}," ≤ "," > ")&"{gh}; "&{so(dk, 2)}&IF({dk}<=10," ≤ "," > ")&"10"'); w.row_dimensions[r].height = 15.5 if len(t) < 44 else 29; s.n += 1; CAP[ma] = (a, L_); R[f"A_{ma}"] = (s.ten, f"F{r}"); R[f"I_{ma}"] = (s.ten, I)
cap_dien([(k, f"{k}: TĐ-PC - {t}", ct, P0, round((b.dai_cap(b.CAP_DIEN[k]["doan"]) + 6) * 1.05, 1), 3 if k == "N1" else 2.5 if k in ("N2", "N3", "N4") else 1, "") for k, (t, ct, P0) in ND_.items()], 3)
qh = [(q["ma"], f"{q['tu']} - quạt {q['ma']}", f"={X('N_quat_' + q['he'])}", q["kW"], round((b.dai_cap(b.CAP_QUAT[q["ma"]]) + 12) * 1.05, 1), 6, "") for q in b.QUAT] + [(c["ma"], f"{'TQ-K' if c['he'] == 'NK' else 'TQ-X1' if c['vung'] == 'NX-V1' else 'TQ-X2'} - cửa cấp bù {c['ma']}", f"={c['kW']}", c["kW"], round((b.dai_cap(b.CAP_QUAT[c["ma"]]) + 8) * 1.05, 1), 6, "") for c in b.CUA_CAP_BU]
s.muc("Tuyến từ tủ quạt đến quạt và cửa cấp bù (khởi động trực tiếp)"); cap_dien(qh, 2)
s.muc("Mạch chiếu sáng sự cố, chỉ dẫn, 220 V một pha, tải phân bố đều dọc mạch (nạp ắc quy trong đèn)"); s.dau(["TT", "Mạch", "P (kW)", "L (m)", "I (A)", "A (mm²)", "Số đèn", "Sụt áp cuối mạch, giới hạn 3 %"]); dx_ = lambda d, v: any(abs(p[0] - d["x"]) < .02 and abs(p[1] - d["y"]) < .02 for p in v[0]["ds"])
for i, (k, v) in enumerate(b.CAP_DEN.items()):
    he = v[0]["he"]; n1 = sum(1 for d in b.SC if d["he"] == he and dx_(d, v)); n2 = sum(1 for d in b.EXIT + b.HUONG if d["he"] == he and dx_(d, v)); l_ = round(b.dai_cap(v) * 1.1, 1); rr = s.n; td = next(a for a in (2.5, 4.0, 6.0) if 2 * .0225 * l_ / 2 * (n1 * 15 + n2 * 5) / 220 / a / 220 * 100 <= 3)
    s._o(rr, 1, i + 1); s._o(rr, 2, f"{k}: {'TC-X' if he == 'NX' else 'TC-K'} - đèn {'nhà xưởng' if he == 'NX' else 'nhà kho'}", "left"); s._o(rr, 3, f"=({n1}*15+{n2}*5)/1000", dd="0.00"); s._o(rr, 4, l_, dd="0.0"); s._o(rr, 5, f"=C{rr}*1000/(220*0.9)", dd="0.0"); s._o(rr, 6, td, dd="0.0", dam=True); s._o(rr, 7, f"{n1} đèn sự cố, {n2} biển"); du = f"2*{r2}*(D{rr}/2)*E{rr}*0.9/F{rr}/220*100"; s._o(rr, 8, f'={so(du, 2)}&IF({du}<=3," ≤ "," > ")&"3"'); s.n += 1; CAP[k] = (td, l_)
s.ghi("L đã kể đoạn đứng và dự phòng 5 %. Sụt áp cộng dồn từ tủ điện phòng cháy đến động cơ không quá 3 + 2 = 5 %. Cáp đồng chống cháy, làm việc từ 120 min khi cháy, đặt tách khỏi cáp thường. Cáp ngoài nhà đặt trong ống luồn ngầm; cáp tới quạt đi trên mái, trong ống thép. Icp theo TCVN 9207:2012, cáp đồng cách điện XLPE, ba lõi mang tải, đặt trong ống ngầm. Bơm dự phòng là bơm diesel có ắc quy khởi động riêng, không tính vào máy phát (chú thích 3.1.10" + Q6 + ").")

# ======================================================================= T16 KẾT CẤU
s = Sh("KET CAU-CHIU LUA", "HỆ SỐ TIẾT DIỆN Am/V VÀ PHỤ TẢI TREO LÊN XÀ GỒ"); s.dau(); s.muc("1. Kết cấu thép không bọc: yêu cầu R 15, hệ số tiết diện không quá 250 1/m"); ccA = "Bảng 4, 2.5.3.3" + Q6 + "; ISO 834-10"
for he, t in (("NX", "Nhà xưởng"), ("NK", "Nhà kho")):
    for k, x in ket_cau.TD[he].items(): h, B, tw, tf = (round(x[q] * 1000, 1) for q in ("h", "b", "tw", "tf")); s.d(f"{t}: {ket_cau.TEN[k].lower()}, I {h:.0f}x{B:.0f}x{tw:.0f}x{tf:.0f}", "Am/V", "(4b - 2tw + 2h) / (2b x tf + (h - 2tf) x tw)", f"=(4*{B:g}-2*{tw:g}+2*{h:g})/(2*{B:g}*{tf:g}+({h:g}-2*{tf:g})*{tw:g})*1000", "1/m", ccA, ss("@", "250", 0), f"AmV_{he}_{k}", "0")
s.d("Giằng mái, giằng cột thép tròn D25", "Am/V", "4 / d", "=4/25*1000", "1/m", ccA, ss("@", "250", 0), "AmV_D25", "0"); s.d("Thanh chống dọc, ống D140x5", "Am/V", "D / ((D - t) x t)", "=140/((140-5)*5)*1000", "1/m", ccA, ss("@", "250", 0), "AmV_D140", "0")
s.muc("2. Xà gồ: điều kiện không quy định giới hạn chịu lửa"); c2_ = "CHÚ THÍCH 2 Bảng 4" + Q6
s.d("Nhà xưởng: mặt dưới xà gồ thấp nhất", "", "10,50 - 0,35", "=10.5-0.35", "m", c2_, ss("@", "10", 2, ">=", 0), "day_xg_NX"); s.d("Nhà kho: mặt dưới xà gồ thấp nhất", "", "12,00 - 0,35", "=12-0.35", "m", c2_, ss("@", "10", 2, ">=", 0), "day_xg_NK")
o1 = s.d("Ống nhánh chữa cháy lớn nhất treo vào xà gồ: DN80, thép", "g1", "", 8.47, "kg/m", "Khối lượng đơn vị ống thép 88,9 x 4,05"); o2 = s.d("Nước đầy trong ống DN80", "g2", "π x 0,0808² / 4 x 1000", "=PI()*0.0808^2/4*1000", "kg/m", ""); o3 = s.d("Hệ số kể đầu phun, phụ kiện, giá treo", "k", "", 1.15, "-", ""); o4 = s.d("Khoảng cách các ống nhánh", "a", "", 3.0, "m", "Bản vẽ đầu phun dưới mái"); o5 = s.d("Ống nhánh, tính trên diện tích mái", "p1", "k x (g1 + g2) / a", f"={o3}*({o1}+{o2})/{o4}", "kg/m²", ""); o6 = s.d("Máng cáp, cáp báo cháy, đèn, đầu báo", "p2", "", 1.5, "kg/m²", "Giới hạn lắp đặt"); s.d("Tổng phụ tải treo lên xà gồ", "p", "p1 + p2", f"={o5}+{o6}", "kg/m²", c2_, ss("@", "10", 1, "<=", 0), "p_xa_go", "0.0")
s.muc("3. Tĩnh tải mái đã dùng khi tính khung: 0,35 kPa"); r = s.n; s.d("Tấm tôn - bông khoáng 50 mm - tôn", "", "", 14.0, "kg/m²", "Bảng tính kết cấu"); s.d("Xà gồ Z 200x65x20x2,0, bước 1,469 m", "", "5,65 / 1,469", "=5.65/1.469", "kg/m²", "Bản vẽ KC-06, KC-07"); s.d("Phụ tải treo lên xà gồ", "", "", f"={R['p_xa_go'][1]}", "kg/m²", "", dd="0.0"); s.d("Ống chính DN150 đầy nước treo vào xà mái, phân bố đều", "", "(19,3 + 19,1) / 24", "=(19.3+19.1)/24", "kg/m²", "Bản vẽ hệ thống chữa cháy"); s.d("Quạt khói 350 kg trên một ô khung 9 x 24 m", "", "350 / (9 x 24)", "=350/(9*24)", "kg/m²", TN); s.d("Màn ngăn khói 1,0 kg/m² trên khung trục 6, quy về bề rộng 9 m", "", "1,0 x 7,1 / 9", "=1*7.1/9", "kg/m²", "Chỉ có ở nhà xưởng"); s.d("Tổng tĩnh tải", "g", "", f"=SUM(E{r}:E{s.n - 1})*9.81/1000", "kPa", "Bảng tải trọng KC-01", ss("@", "0.35", 2), "tinh_tai", "0.00")

# ======================================================================= TỔNG HỢP
s = Sh("TONG HOP", "TỔNG HỢP THÔNG SỐ THIẾT KẾ"); s.dau(["TT", "Thông số", "Nhà", "Sheet nguồn", "Giá trị", "Đơn vị", "So sánh", "Căn cứ"])
def th(t, nha_, k, dv, sosanh, cc, dd="#,##0.0"): s.d(t, nha_, R[k][0], "=" + X(k), dv, cc, sosanh, dd=dd)
s.muc("Tải trọng cháy, thoát nạn"); th("Tải trọng cháy riêng lớn nhất theo khu", "NX", "q_NX", "MJ/m²", ss("@", "1400", 1, "<=", 0), "Bảng C.1" + Q6); th("Tải trọng cháy riêng", "NK", "q_NK", "MJ/m²", ss("@", "2200", 0, ">="), "Bảng C.1" + Q6, "#,##0")
for h in ("NX", "NK"): th("Đường thoát nạn dài nhất", h, f"Lmax_{h}", "m", ss("@", X(f"Lgh_{h}"), 1), "Bảng G.3, G.1.3.3" + Q6); th("Chiều rộng lối ra còn lại khi một cửa bị chặn", h, f"Bcon_{h}", "m", ss("@", X(f"Bct_{h}"), 2, ">="), "Bảng G.7, G.2.2.1, 3.2.8" + Q6)
s.muc("Hút khói, cấp không khí bù")
for h in ("NX", "NK"): th("Lưu lượng quạt chạy đồng thời", h, f"L_tong_{h}", "m³/h", ss("@", f"{X(f'L_{h}')}*{1 if h == 'NX' else 2}", 0, ">="), "D.4, D.7" + Q6, "#,##0"); th("Vận tốc qua cửa cấp bù khi chỉ một cửa mở", h, f"v_cap_1_{h}", "m/s", ss("@", "6", 2, "<=", 0), "D.14.5 a" + Q6, "0.00"); th("Chênh áp trên cửa thoát nạn", h, f"dP_cua_{h}", "Pa", ss("@", "50", 1, "<=", 0), "D.1.6, D.12 d" + Q6)
s.muc("Báo cháy"); th("Tổng số địa chỉ", "chung", "n_tong", "địa chỉ", ss("@", "4*125*0.8", 0), TN, "0"); th("Dung lượng ắc quy", "BV", "C_ac_quy", "Ah", ss("@", X("C_ac_quy_can"), 1, ">="), T14, "0")
for h, v in (("NX", 80), ("NK", 75)): th("Mức âm báo động nhỏ nhất", h, f"am_{h}", "dB(A)", ss("@", str(v), 1, ">=", 0), T14); th("Quãng đường đến nút ấn", h, f"nut_xa_{h}", "m", ss("@", "30", 1, "<=", 0), T14)
mxv = max(b.VONG, key=lambda v: b.dai_cap(b.CAP_VONG[v])); th(f"Sụt áp vòng dài nhất (vòng {mxv})", "chung", f"dU_vong_{mxv}", "V", ss("@", "7", 2, "<=", 0), TN, "0.00")
s.muc("Chiếu sáng sự cố, chỉ dẫn")
for h in ("NX", "NK"): th("Độ rọi nhỏ nhất trên tim đường thoát nạn", h, f"E_duong_{h}", "lx", ss("@", "1", 2, ">=", 0), T13, "0.00"); th("Độ rọi nhỏ nhất của khoảng trống", h, f"E_min_{h}", "lx", ss("@", "0.5", 2, ">=", 1), T13, "0.00"); th("Khoảng cách nhìn biển chỉ dẫn", h, f"bien_xa_{h}", "m", ss("@", "30", 1, "<=", 0), T13)
s.muc("Bình chữa cháy")
for h in ("NX", "NK"): th("Số bình bột trong gian chính", h, f"binh_{h}", "bình", ss("@", X(f"binh_can_{h}"), 0, ">="), "2.6.1" + Q10 + "; " + T74, "0"); th("Quãng đường đến bình", h, f"binh_xa_{h}", "m", ss("@", "15", 1, "<=", 0), "2.6.2" + Q10 + "; " + T74)
s.muc("Điện phòng cháy, kết cấu"); th("Công suất máy phát", "ND", "S_mf", "kVA", ss("@", X("S_mf_can"), 0, ">=", 1), "3.1.10" + Q6, "0"); th("Sụt áp khi khởi động bơm cụm A", "ND", "dU_kd", "%", ss("@", "20", 1, "<=", 0), "TCVN 7447"); amv = [k for k in R if k.startswith("AmV_")]
s.d("Hệ số tiết diện lớn nhất", "NX, NK", "KET CAU-CHIU LUA", "=MAX(" + ",".join(X(k) for k in amv) + ")", "1/m", "2.5.3.3" + Q6, ss("@", "250", 0), "AmV_max", "0"); th("Phụ tải treo lên xà gồ", "NX, NK", "p_xa_go", "kg/m²", ss("@", "10", 1, "<=", 0), "CHÚ THÍCH 2 Bảng 4" + Q6)

# ----- mục lục
MT = {"TAI TRONG CHAY": "Tải trọng cháy riêng, hạng nguy hiểm cháy từng gian phòng và nhà", "THOAT NAN": "Số lối ra, chiều rộng, phân tán, chiều dài đường thoát nạn", "HUT KHOI NX": "Lưu lượng, cột áp, công suất quạt, cấp không khí bù nhà xưởng", "HUT KHOI NK": "Lưu lượng, cột áp, công suất quạt, cấp không khí bù nhà kho", "BAO CHAY": "Bố trí đầu báo, vùng, địa chỉ, chiều dài vòng, mức âm, khối lượng", "AC QUY-SUT AP": "Dung lượng ắc quy, sụt áp vòng tín hiệu và mạch chuông đèn", "CHIEU SANG": "Độ rọi chiếu sáng sự cố, khoảng cách nhìn biển chỉ dẫn", "BINH CHUA CHAY": "Số lượng, quãng đường đến bình chữa cháy; dụng cụ phá dỡ", "MAY PHAT-CAP DIEN": "Phụ tải, máy phát dự phòng, tiết diện cáp, sụt áp", "KET CAU-CHIU LUA": "Hệ số tiết diện kết cấu thép, phụ tải treo xà gồ", "TONG HOP": "Bảng tổng hợp thông số và so sánh"}
bia.dau(["TT", "Tên sheet", "Nội dung", "Nguồn hình học"])
for i, (k, t) in enumerate(MT.items()):
    r = bia.n; bia._o(r, 1, i + 1); c = bia._o(r, 2, k, "left"); c.hyperlink = f"#'{k}'!A1"; bia._o(r, 3, t, "left"); bia._o(r, 4, "Bản vẽ KT, KC, PC"); bia.w.row_dimensions[r].height = 18; bia.n += 1
bia.trong(); bia._gop("Văn bản áp dụng", 11, True, 18)
for t in ("QCVN 06:2022/BXD và Sửa đổi 1:2023 về an toàn cháy cho nhà và công trình (văn bản hợp nhất 92/2026/VBHN-TT-BXD).", "QCVN 10:2025/BCA về trang bị, bố trí phương tiện, hệ thống phòng cháy, chữa cháy (Thông tư 103/2025/TT-BCA).", "TCVN 5687:2024; TCVN 7568-14:2025; TCVN 13456:2022; TCVN 7435-1:2004; TCVN 14496:2025; TCVN 7336:2021; TCVN 9207:2012; TCVN 7447."): bia._gop("- " + t, 10, False, 16)
bia.trong(); bia._gop("Cách đọc: ô nền vàng nhạt là số đầu vào; các ô còn lại là công thức. Cột So sánh tự đổi dấu khi số thay đổi. Toạ độ trong ngoặc là toạ độ nội bộ của nhà, gốc trục 1-A (nhà xưởng), A-1 (nhà kho), đơn vị m.", 10, False, 30)
for w in wb: w.print_title_rows = None; w.freeze_panes = None
for w in wb:
    if w.title != "BIA-MUC LUC": w.print_title_rows = "1:4" if w.cell(4, 1).value == "TT" else "1:2"
wb.move_sheet("BIA-MUC LUC", -0); os.makedirs(os.path.dirname(RA), exist_ok=True)

def tinh_lai(f):
    """LibreOffice tính lại và lưu xlsx để giá trị hiện ngay khi mở."""
    t = tempfile.mkdtemp(); subprocess.run(["soffice", f"-env:UserInstallation=file://{t}/h", "--headless", "--calc", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", t, f], check=True, capture_output=True, timeout=180); return os.path.join(t, os.path.basename(f))
def chay():
    tam = os.path.join(tempfile.mkdtemp(), os.path.basename(RA)); wb.save(tam); m = tinh_lai(tam); g = load_workbook(m, data_only=True)
    for w in wb:
        for row in w.iter_rows():
            for c in row:
                v = g[w.title][c.coordinate].value
                if isinstance(v, (int, float)) and not isinstance(v, bool) and ("#" in c.number_format or c.number_format == "General"):
                    f_ = c.number_format.replace("#,##", "") if "#" in c.number_format else ("0" if isinstance(v, int) else "0.00"); c.number_format = r"#\ ###\ ##0" if abs(v) >= 1e6 else r"#\ ##0" if abs(v) >= 1000 else f_
    wb.save(tam); m = tinh_lai(tam); g = load_workbook(m, data_only=True); loi = []; nct = 0
    for w in load_workbook(m):
        for row in w.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="): nct += 1; v = g[w.title][c.coordinate].value; (v is None or (isinstance(v, str) and v.startswith(("#", "Err")))) and loi.append((w.title, c.coordinate, v, c.value[:80]))
    lat = [(w.title, c.coordinate, c.value) for w in g for row in w.iter_rows() for c in row if isinstance(c.value, str) and c.column == 7 and ((" > " in c.value) or (" < " in c.value))] + [(w.title, c.coordinate, c.value) for w in g if w.title.startswith("MAY") for row in w.iter_rows() for c in row if isinstance(c.value, str) and c.column == 8 and " > " in c.value]
    shutil.copy(m, RA); print("công thức:", nct, "| ô lỗi:", len(loi), loi[:5], "| so sánh lật dấu:", lat)
    V = {k: g[sh][o].value for k, (sh, o) in R.items()}; V = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in V.items()}
    dm = lambda L, **q: sum(1 for d in L if all(d.get(a) == c for a, c in q.items())); nha = ["NX", "NK", "TB", "ND", "NS", "BV"]
    SL = {k: {h: dm(b.THIET_BI_VONG, kh=k, he=h) for h in nha if dm(b.THIET_BI_VONG, kh=k, he=h)} for k in ("KHOI", "NHIET", "TIA-P", "NUT", "MD-GS", "MD-DK", "MD-CL")} | {"CHUONG": {h: dm(b.CHUONG_DEN, he=h) for h in nha if dm(b.CHUONG_DEN, he=h)}} | {k: {h: dm(L, he=h) for h in nha if dm(L, he=h)} for k, L in (("SC", b.SC), ("EXIT", b.EXIT), ("HUONG", b.HUONG), ("QUAT", b.QUAT), ("TU-QUAT", b.TU_QUAT), ("CAP-GIO", b.CUA_CAP_BU), ("TU-PD", b.TU_PHA_DO))} | {k: {h: sum(x["sl"] for x in b.BINH if x["kh"] == k and x["he"] == h) for h in nha if sum(x["sl"] for x in b.BINH if x["kh"] == k and x["he"] == h)} for k in ("BINH-BOT", "BINH-CO2", "BINH-XE")}
    for v in SL.values(): v["tong"] = sum(v.values())
    json.dump({"_ghi": "Sinh bởi bang_tinh_khac.py từ BT-02 đã tính lại. Không sửa tay. 'so': số chốt; 'o': ô nguồn trong BT-02; 'so_luong': đếm từ bo_tri_khac.py; 'cap': tiết diện (mm2), chiều dài (m).", "bang_tinh": os.path.basename(RA), "cong_suat_bom_da_chot": CO_BOM, "so": V, "o": {k: f"{a}!{c}" for k, (a, c) in R.items()}, "so_luong": SL, "cap": {k: {"A": a, "L": l} for k, (a, l) in CAP.items()}, "quat": [dict(ma=q["ma"], he=q["he"], x=q["x"], y=q["y"], Q=q["Q"], P20=q["P20"], kW=q["kW"], tu=q["tu"], S=K["quat_S"][q["ma"]]) for q in b.QUAT], "duong_thoat_nan": [{k: d[k] for k in ("he", "cua", "dai")} | ({"phong": d["phong"]} if "phong" in d else {}) for d in b.DUONG_THOAT_NAN], "kiem_hinh_hoc": {k: v for k, v in K.items() if not isinstance(v, tuple)}}, open(KQ_J, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    return len(loi), lat
if __name__ == "__main__":
    n, lat = chay(); sys.exit(1 if n or lat else 0)
