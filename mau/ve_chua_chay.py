"""Ví dụ: mặt bằng sprinkler, họng nước một tầng và sơ đồ nguyên lý. Chạy: python mau/ve_chua_chay.py du-an.json thu-muc-ra"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from pccc_ve import bo_tri  # noqa: E402
from pccc_ve.ban_ve import BanVe  # noqa: E402


def ve(du_an, ra):
    bv = BanVe(du_an, "CC", kho="A1")
    mb = bv.mat_bang("T1")
    tk = bv.da["thiet_ke"]["sprinkler"]
    s, t, dn = tk["khoang_cach"], tk["tuong_max"], tk["dn_theo_so_dau"]
    truc = (24600, 7000)
    chinh = {"101": 13900, "102": 13900, "103": 6300, "104": 2500, "105": 2500, "106": 2500}
    dau = {p["ma"]: bo_tri.luoi(p, s, t) for p in mb.tang["phong"] if p.get("chua_chay") == "sprinkler"}
    for ds in dau.values():
        for x, y in ds:
            mb.thiet_bi("CC_SPK_XUONG", x, y)
    # điểm ống cấp nối vào ống chính của từng phòng
    nguon = {"101": 23000, "102": 25200, "103": 24000, "104": 11300, "105": 17300, "106": 25200}
    y = 7600
    for ma, ds in dau.items():
        for a, b, d, vai in bo_tri.mang_nhanh(ds, "x", chinh[ma], nguon[ma], dn):
            mb.ong([a, b], d, nhan=vai == "chinh")
        nhanh = next(d for n, d in dn if len(ds) <= n)
        mb.ong([(nguon[ma], y), (nguon[ma], chinh[ma])], nhanh)
    mb.ong([truc, (truc[0], y)], 100, nhan=False)
    mb.ong([(truc[0], y), (nguon["104"], y)], 100)  # ống cấp chính dọc hành lang
    mb.ong([(truc[0], y), (nguon["106"], y)], 100, nhan=False)
    mb.thiet_bi("CC_ONG_DUNG", *truc, nhan="OĐ-1")
    hong = [(500, 9000), (23500, 9000), (35500, 9000)]
    for i, (x, yy) in enumerate(hong, 1):
        mb.thiet_bi("CC_HONG_NUOC", x, yy, nhan=f"HN-{i}", goc=90)
        mb.ong([(x, yy), (x, 7350), (truc[0], 7350)] if x != 23500 else [(x, yy), (x, 7350)], 65, "HONG_NUOC")
        mb.vong_bao_ve(x, yy, bv.da["thiet_ke"]["hong_nuoc"]["ban_kinh"], "CC")
    n = sum(map(len, dau.values()))
    bv.to_giay("CC-201", "MẶT BẰNG CẤP NƯỚC CHỮA CHÁY TẦNG 1", mb, can_cu=[
        bv.tc.can_cu("cc.spk.khoang_cach", f"Lưới tối đa {s} mm, cách tường tối đa {t} mm")],
        ghi_chu=["Kích thước tính bằng mm.", f"Tổng số đầu phun trên mặt bằng: {n}.",
                 "Đường kính ống ghi trên mặt bằng lấy từ bảng DN theo số đầu phun của dự án, đối chiếu với bảng tính thủy lực."])
    so_do(bv)
    return bv.luu(pathlib.Path(ra) / "CC.dxf")


def so_do(bv):
    "Sơ đồ nguyên lý: bể, trạm bơm, ống góp, van báo động, tầng. Đơn vị mm giấy (tỷ lệ 1)."
    v = bv.ve_tu_do("SO_DO", 560, 470)
    v.ten = "SƠ ĐỒ NGUYÊN LÝ CẤP NƯỚC CHỮA CHÁY"
    v.thiet_bi("CC_BE_NUOC", 60, 90, nhan="BỂ NƯỚC CHỮA CHÁY", ti_le=3, h=2.5)
    v.ong([(84, 80), (110, 80)], 200, "TRAM_BOM")
    v.ong([(110, 60), (110, 140)], 200, "TRAM_BOM", nhan=False)
    for i, (y, ten) in enumerate(((60, "BƠM CHÍNH"), (100, "BƠM DỰ PHÒNG"), (140, "BƠM BÙ ÁP"))):
        d = 150 if i < 2 else 40
        v.ong([(110, y), (230, y)], d, "TRAM_BOM", nhan=False)
        v.thiet_bi("CC_VAN_CHAN", 125, y)
        v.thiet_bi("CC_BOM", 155, y, nhan=ten, ti_le=1.8, h=2.5)
        v.thiet_bi("CC_DONG_HO", 175, y)
        v.thiet_bi("CC_VAN_1C", 195, y)
        v.thiet_bi("CC_VAN_CHAN", 212, y)
        v.chu(f"DN{d}", 184, y - 4, h=2, lop="CC_CHU")
    v.ong([(230, 60), (230, 200)], 200, "TRAM_BOM")
    v.thiet_bi("CC_CT_AP_SUAT", 236, 170)
    v.net_ve([(230, 170), (234, 170)], "CC_THIET_BI")
    v.ong([(230, 200), (330, 200)], 150, "SPRINKLER", nhan=False)
    v.chu("DN150", 262, 204, h=2, lop="CC_CHU")
    v.thiet_bi("CC_VAN_CHAN", 280, 200)
    v.thiet_bi("CC_VAN_BAO_DONG", 300, 200, ti_le=1.5)
    v.ong([(330, 200), (330, 330), (520, 330)], 100, "SPRINKLER")
    v.thiet_bi("CC_VAN_CHAN", 350, 330)
    v.thiet_bi("CC_CT_DONG_CHAY", 365, 334)
    v.net_ve([(365, 330), (365, 332)], "CC_THIET_BI")
    for x in range(385, 511, 25):
        v.net_ve([(x, 330), (x, 324)], "CC_THIET_BI")
        v.thiet_bi("CC_SPK_XUONG", x, 323)
    v.thiet_bi("CC_DONG_HO", 375, 330)
    v.thiet_bi("CC_VAN_XA", 520, 330)
    v.ong([(230, 150), (430, 150), (430, 260), (520, 260)], 100, "HONG_NUOC")
    for x in (450, 485, 518):
        v.net_ve([(x, 260), (x, 266.5)], "CC_THIET_BI")
        v.thiet_bi("CC_HONG_NUOC", x, 268)
    v.thiet_bi("CC_XA_KHI", 330, 330)
    v.ong([(230, 120), (303, 120)], 100, "NGOAI_NHA", nhan=False)
    v.chu("DN100", 262, 124, h=2, lop="CC_CHU")
    v.thiet_bi("CC_VAN_1C", 280, 120)
    v.thiet_bi("CC_TIEP_NUOC", 303, 120, nhan="HỌNG TIẾP NƯỚC", h=2.2)
    for y, s in ((230, "±0,000"), (380, "+4,500")):
        v.net_ve([(310, y), (550, y)], "KT_TRUC")
        v.chu(s, 540, y + 3, h=2.5, lop="KT_CHU")
    v.chu("TẦNG 1", 545, 300, h=3, lop="KT_CHU")
    bv.to_giay("CC-101", "SƠ ĐỒ NGUYÊN LÝ CẤP NƯỚC CHỮA CHÁY", v,
               ghi_chu=["Lưu lượng, cột áp bơm và dung tích bể lấy theo bảng tính thủy lực."])


if __name__ == "__main__":
    print(ve(sys.argv[1], sys.argv[2])["canh_bao"])
