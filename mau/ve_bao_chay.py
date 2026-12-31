"""Ví dụ: mặt bằng báo cháy một tầng. Chạy: python mau/ve_bao_chay.py du-an.json thu-muc-ra"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from pccc_ve import bo_tri  # noqa: E402
from pccc_ve.ban_ve import BanVe  # noqa: E402


def ve(du_an, ra):
    bv = BanVe(du_an, "BC", kho="A1")
    tc = bv.tc
    mb = bv.mat_bang("T1")
    loai = {k: dict(r=tc.lay(f"bc.{k}.ban_kinh"), s=tc.lay(f"bc.{k}.khoang_cach"),
                    t=tc.lay(f"bc.{k}.tuong_max"), m=tc.lay(f"bc.{k}.tuong_min")) for k in ("khoi", "nhiet")}
    ten = {"khoi": "BC_DAU_KHOI", "nhiet": "BC_DAU_NHIET"}
    diem, n = {}, 0
    for p in mb.tang["phong"]:
        k = p.get("dau_bao")
        if not k:
            continue
        d = loai[k]
        ds = bo_tri.luoi(p, d["s"], d["t"], d["r"], d["m"])
        if p["ma"] == "103":  # lệch khỏi hàng đầu phun của CC-201; kiem_tra soát lại vùng phủ
            ds = [(x + 750, y) for x, y in ds]
        for x, y in ds:
            n += 1
            mb.thiet_bi(ten[k], x, y, nhan=f"1/{n:03d}")
            mb.vong_bao_ve(x, y, d["r"])
        diem[p["ma"]] = ds
    # Nút ấn và còi đèn cạnh các lối ra ngoài, cao 1,4 m
    nut = [(500, 7650), (35500, 7650), (500, 14500), (35500, 14500)]
    for x, y in nut:
        n += 1
        mb.thiet_bi("BC_NUT_AN", x, y, nhan=f"1/{n:03d}")
    coi = [(1300, 7650), (34700, 7650), (500, 15300), (35500, 15300)]
    for i, (x, y) in enumerate(coi, 1):
        mb.thiet_bi("BC_COI_DEN", x, y, nhan=f"C{i}")
    tt = (12700, 1200)
    mb.thiet_bi("BC_TRUNG_TAM", *tt)
    # Một mạch vòng qua mọi thiết bị địa chỉ, đi và về trung tâm
    def theo_x(ma, nguoc=False):
        return sorted(diem[ma], key=lambda p: (round(p[1]), p[0]), reverse=nguoc)
    ran = lambda ma: [q for i, y in enumerate(sorted({round(p[1]) for p in diem[ma]}))
                      for q in sorted([p for p in diem[ma] if round(p[1]) == y], reverse=bool(i % 2))]
    vong = [tt, *theo_x("104", True), nut[0], *ran("101")[:1], nut[2], *ran("101")[1:], *ran("102"), nut[3], nut[1],
            *theo_x("108"), *theo_x("103", True), *theo_x("106"), *theo_x("105"), tt]
    mb.cap_chuoi(vong, "TIN_HIEU")
    mb.cap([tt, (tt[0], 7350), (1300, 7350), (1300, 7650)], "AM_THANH")
    mb.cap([(tt[0], 7350), (34700, 7350), (34700, 7650)], "AM_THANH")
    mb.cap([(1300, 7350), (700, 7350), (700, 15300), (500, 15300)], "AM_THANH")
    mb.cap([(34700, 7350), (35300, 7350), (35300, 15300), (35500, 15300)], "AM_THANH")
    cc = []
    for k, t in (("khoi", "khói"), ("nhiet", "nhiệt")):
        cc.append(tc.can_cu(f"bc.{k}.ban_kinh", f"Vòng bảo vệ đầu báo {t} R = {loai[k]['r'] / 1000:g} m".replace(".", ",")))
        cc.append(tc.can_cu(f"bc.{k}.khoang_cach", "Theo lưới trên mặt bằng"))
    cc.append(tc.can_cu("bc.nut_an.cao", "1.400 mm"))
    bv.to_giay("BC-201", "MẶT BẰNG BỐ TRÍ BÁO CHÁY TẦNG 1", mb, can_cu=cc, ghi_chu=[
        "Kích thước tính bằng mm, cao độ tính bằng m.",
        "Đầu báo cháy, nút ấn nối trên một mạch vòng địa chỉ, dây chống cháy luồn trong ống bảo vệ.",
        "Còi đèn cấp nguồn 24 VDC từ tủ trung tâm báo cháy."])
    return bv.luu(pathlib.Path(ra) / "BC.dxf")


if __name__ == "__main__":
    print(ve(sys.argv[1], sys.argv[2])["canh_bao"])
