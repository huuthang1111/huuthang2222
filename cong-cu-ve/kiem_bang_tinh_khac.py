"""Tính lại độc lập các số chốt của BT-02 rồi so với giá trị trong file; quét từ không dùng; đếm lại thiết bị. Chạy sau bang_tinh_khac.py."""
import json, math, os, re, sys
sys.dont_write_bytecode = True
from openpyxl import load_workbook
import bo_tri_khac as b, kiem_bo_tri_khac as kb, ket_cau; from ve import GOC, DA
F = os.path.join(GOC, "03_BANG_TINH", "BT-02_TINH_TOAN_THOAT_NAN_HUT_KHOI_BAO_CHAY_DIEN.xlsx"); J = json.load(open(os.path.join(GOC, "00_QUY_TRINH", "kq-khac.json"), encoding="utf-8")); S = J["so"]; g = load_workbook(F, data_only=True); K, loi = kb.kiem(False); D = {}
P = DA["hang_muc"]["NK"]["ke"]["vat_lieu_pallet_kg"]; m = list(P.values()); qp = (m[0] + m[1]) * 17.5 + m[2] * 20 + m[3] * 40; D["Q_pallet"] = qp; D["q_NK"] = qp * 3584 / 3456; D["q_NX"] = max(12 * qp / 67.5, 9 * qp / 54, (17500 + 2000 + 2000 + 7 * qp) / 108)
for h, V, t in (("NX", 47.952, 1.2), ("NK", 45.6192, 1.3)):
    D["G3_" + h] = 160 + 2 * (V - 40); D["Lgh_" + h] = D["G3_" + h] * t; D["G7_" + h] = 175 + 2 * (V - 40); D["Lmax_" + h] = max(kb.dai(d["ds"]) for d in b.DUONG_THOAT_NAN if d["he"] == h)
ro = 5 / 9.81
for h, y, nq, nc, Q, A1, AS, P20 in (("NX", 4, 3, 1, 45000, 20, 40, 350), ("NK", 2.5, 2, 2, 34000, 10, 27.5, 300)):
    G = 678.8 * 12 * y * math.sqrt(y); D["G_" + h] = G; D["L_" + h] = G / ro; D["L_tong_" + h] = nq * nc * Q; assert Q * nq >= G / ro; v = nq * nc * Q / 3600 / A1; D["v_cap_1_" + h] = v; D["dP_cua_" + h] = 1.5 * v * v; D["v_cap_" + h] = nq * nc * Q * ro / 1.2 / 3600 / AS; kw = Q / 3600 * P20 / 600 * 1.15; assert kw <= S["N_quat_" + h] <= 1.5 * kw, kw
D["E_min_NX"], D["E_min_NK"], D["E_duong_NX"], D["E_duong_NK"], D["E_max_NX"], D["E_max_NK"] = K["NX_E_min"], K["NK_E_min"], K["NX_E_duong_min"][0], K["NK_E_duong_min"][0], K["NX_E_max"], K["NK_E_max"]
D["am_NX"], D["am_NK"] = K["NX_am_min"], K["NK_am_min"]
n = lambda k: sum(1 for d in b.THIET_BI_VONG if d["kh"] == k); I1 = 250 + 60 + .35 * (n("KHOI") + n("NHIET") + n("NUT")) + 5 * n("TIA-P") + .5 * (n("MD-GS") + n("MD-DK")) + .1 * n("MD-CL"); I2 = 400 + 150 + .35 * (n("KHOI") + n("NHIET") + n("NUT")) + 8 * n("TIA-P") + .5 * n("MD-GS") + 2 * n("MD-DK") + .1 * n("MD-CL") + 100 + 100 * len(b.CHUONG_DEN); D["I_thuong_truc"], D["I_bao_dong"] = I1 / 1e3, I2 / 1e3; D["C_ac_quy_can"] = 1.25 * (I1 * 24 + I2) / 1e3; D["n_tong"] = len(b.THIET_BI_VONG)
for v in (1, 2, 3, 4):
    ds = b.VONG[v]; I = sum({"KHOI": .35, "NHIET": .35, "TIA-P": 8, "NUT": .35, "MD-GS": .5, "MD-DK": 2, "MD-CL": .1}[d["kh"]] for d in ds) + 100; D[f"dU_vong_{v}"] = 2 * .0189 * S[f"l_vong_{v}"] * I / 1e3 / 1.5
N = json.load(open(os.path.join(GOC, "00_QUY_TRINH", "kq-nuoc.json"), encoding="utf-8"))["bom"]; pa, pb, pj = (N[k]["kW"] for k in ("A1", "B1", "A3")); S1 = ((pa + pb + pj + max(34.5, 31.65)) / .92 + 6) / .85; Sk = 3 * pa / .92 / .85; D["S_chay"] = S1; D["S_mf_can"] = 1.1 * max(S1, Sk, (S1 - Sk / 3 + Sk) / 1.5); D["dU_kd"] = Sk * .25 / (S["S_mf"] + Sk * .25) * 100
for h in ("NX", "NK"):
    for k, t in ket_cau.KQ[h]["td"].items(): D[f"AmV_{h}_{k}"] = t["AmV"]
D["p_xa_go"] = 1.15 * (8.47 + math.pi * .0808**2 / 4 * 1000) / 3 + 1.5
x = 0
for k, v in D.items():
    s = abs(v - S[k]) / max(abs(v), 1e-9); tol = .03 if k.startswith("am_") else .004; f = s > tol; x += f; print(f"{'LỆCH ' if f else '     '}{k:16} độc lập {v:12.3f} | bảng {S[k]:12.3f}")
TU = r"ĐẠT|KẾT LUẬN|\bOK\b|giả thiết|giả định|tạm tính|catalogue|thẩm duyệt|chưa đối chiếu|\[T\]|\bQ\d{1,2}\b(?=\))"; fo = set(); nl = 0
for w in g:
    for r in w.iter_rows():
        for c in r:
            if c.value is not None: fo.add(c.font.name)
            if isinstance(c.value, str) and re.search(TU, c.value, re.I if "đạt" not in c.value.lower() else 0): print("TỪ", w.title, c.coordinate, c.value); nl += 1
            if isinstance(c.value, str) and c.value.startswith(("#", "Err:")): print("Ô LỖI", w.title, c.coordinate); nl += 1
for a, e in (("KHOI", [d for d in b.DAU_BAO if d["kh"] == "KHOI"]), ("NUT", b.NUT_AN), ("CHUONG", b.CHUONG_DEN), ("SC", b.SC), ("EXIT", b.EXIT), ("HUONG", b.HUONG), ("QUAT", b.QUAT)): x += J["so_luong"][a]["tong"] != len(e)
x += sum(b_["sl"] for b_ in b.BINH if b_["kh"] == "BINH-BOT") != S["sl_BINH-BOT"]
print("lệch:", x, "| từ, ô lỗi:", nl, "| phông:", fo, "| lỗi hình học:", len(loi), "| kW bơm khớp kq-nuoc:", (pa, pb, pj) == (S["P_bom_A"], S["P_bom_B"], S["P_bom_J"])); sys.exit(1 if x or nl or loi else 0)
