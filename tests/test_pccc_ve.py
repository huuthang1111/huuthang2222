import json
import math
import pathlib
import sys

import ezdxf
import pytest

GOC = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(GOC), str(GOC / "mau")]
import ve_bao_chay  # noqa: E402
import ve_chua_chay  # noqa: E402
from pccc_ve import bo_tri, kiem_tra, xuat  # noqa: E402
from pccc_ve.ban_ve import BanVe  # noqa: E402
from pccc_ve.ky_hieu import KY_HIEU  # noqa: E402
from pccc_ve.tieu_chuan import ThieuTriSo, TieuChuan, so_vn  # noqa: E402

DU_AN = GOC / "mau" / "du-an.json"


def cn(a, b, c, d):
    return {"ma": "P", "ten": "P", "da_giac": [[a, b], [c, b], [c, d], [a, d]]}


def loi(kq):
    return [k for k in kq if k[0] == "LOI"]


@pytest.mark.parametrize("w,h", [(3000, 2000), (12000, 5600), (24000, 10000), (36000, 2400), (47300, 31100)])
def test_luoi_phu_kin_va_dung_khoang_cach(w, h):
    p = cn(0, 0, w, h)
    ds = bo_tri.luoi(p, 10200, 5100, 7200, 500)
    assert bo_tri.vung_ho(p, ds, 7200) < .02
    xs = sorted({x for x, _ in ds})
    assert xs[0] <= 5100 and all(b - a <= 10200 for a, b in zip(xs, xs[1:]))


def test_luoi_phong_chu_l_khong_dat_ngoai_phong():
    p = {"ma": "L", "ten": "L", "da_giac": [[0, 0], [20000, 0], [20000, 6000], [6000, 6000], [6000, 20000], [0, 20000]]}
    ds = bo_tri.luoi(p, 7200, 3600, 5100, 300)
    P = bo_tri.da_giac(p)
    assert all(P.contains(bo_tri.Point(q)) for q in ds)
    assert bo_tri.vung_ho(p, ds, 5100) < .02


def test_mang_nhanh_dem_dau_tu_diem_cap():
    ds = [(x, y) for x in (0, 3000, 6000, 9000) for y in (0, 3000)]
    ong = bo_tri.mang_nhanh(ds, "x", 1500, 4500, [[2, 25], [4, 32], [8, 50]])
    chinh = {(a[0], b[0]): d for a, b, d, v in ong if v == "chinh"}
    assert chinh == {(4500, 6000): 32, (6000, 9000): 25, (4500, 3000): 32, (3000, 0): 25}
    with pytest.raises(ValueError):
        bo_tri.mang_nhanh(ds, "x", 1500, -500, [[2, 25]])


def test_quang_duong_phai_vong_qua_cua():
    tang = {"phong": [cn(0, 0, 10000, 4000), cn(0, 4000, 10000, 8000)],
            "tuong": [{"tu": [0, 4000], "den": [10000, 4000], "day": 200}],
            "cua": [{"tam": [9000, 4000], "rong": 1000, "goc": 0}]}
    L = bo_tri.LuoiDi(tang)
    D = L.tu([(500, 3500)])
    i, _ = L._o_gan((500, 4600))
    thang = math.dist((500, 3500), (9000, 4000)) + math.dist((9000, 4000), (500, 4600))
    assert thang * .97 <= D[i] <= thang * 1.1
    kin = bo_tri.LuoiDi({**tang, "cua": []})
    assert kin.xa_nhat(tang["phong"][1], kin.tu([(500, 3500)]))[0] == math.inf  # không cửa thì không tới được


def test_tri_so_chua_co_thi_khong_tu_dien():
    tc = TieuChuan()
    with pytest.raises(ThieuTriSo):
        tc.lay("cc.spk.khoang_cach")
    rieng = {"cc.spk.khoang_cach": {**tc.bang["cc.spk.khoang_cach"], "gia_tri": 4000, "trang_thai": "da_doi_chieu"}}
    t2 = TieuChuan(rieng)
    t2.lay("cc.spk.khoang_cach")
    assert t2.can_xac_minh  # thiếu trang trích thì vẫn là chưa đối chiếu
    rieng["cc.spk.khoang_cach"]["doi_chieu"] = {"ngay": "x", "trang": 1, "trich": "x"}
    t3 = TieuChuan(rieng)
    assert t3.lay("cc.spk.khoang_cach") == 4000 and not t3.can_xac_minh


def test_so_vn():
    assert so_vn(10200) == "10.200" and so_vn(.08) == "0,08" and so_vn(1234.5, 1) == "1.234,5"


def test_moi_ky_hieu_ve_duoc():
    bv = BanVe(DU_AN, "BC")
    v = bv.ve_tu_do("X", 500, 400)
    for i, k in enumerate(KY_HIEU):
        v.thiet_bi(k, 20 + 40 * (i % 12), 20 + 40 * (i // 12), nhan=k[:6])
    assert not bv.doc.audit().has_errors


@pytest.mark.parametrize("mo_dun,tep", [(ve_bao_chay, "BC"), (ve_chua_chay, "CC")])
def test_ban_ve_mau_khong_loi(mo_dun, tep, tmp_path):
    kq = mo_dun.ve(DU_AN, tmp_path)
    assert not kq["canh_bao"]
    assert not loi(kiem_tra.soat(DU_AN, tmp_path / f"{tep}.dxf"))
    assert xuat.pdf(tmp_path / f"{tep}.dxf", tmp_path).stat().st_size > 5000


@pytest.fixture
def ban_bc(tmp_path):
    ve_bao_chay.ve(DU_AN, tmp_path)
    return tmp_path / "BC.dxf"


def pha(tep, f):
    d = ezdxf.readfile(tep)
    f(d)
    d.saveas(tep)
    return " / ".join(k[3] for k in loi(kiem_tra.soat(DU_AN, tep)))


def test_bat_thieu_dau_bao(ban_bc):
    def f(d):
        m = d.modelspace()
        m.delete_entity(m.query("INSERT[name=='BC_DAU_NHIET']").first)
    assert "ngoài bán kính" in pha(ban_bc, f)


def test_bat_dut_day(ban_bc):
    def f(d):
        for e in list(d.modelspace().query("LWPOLYLINE[layer=='BC_CAP']"))[:3]:
            d.modelspace().delete_entity(e)
    assert "tuyến" in pha(ban_bc, f) or "tách rời" in pha(ban_bc, lambda d: None)


def test_bat_tu_cam_va_can_cu_cu(ban_bc):
    s = pha(ban_bc, lambda d: d.layouts.get("BC-201").add_text("KIỂM TRA: ĐẠT THEO TCVN 5738:2021", height=2))
    assert "kết luận" in s and "hết hiệu lực" in s


def test_bat_thiet_bi_trung(ban_bc):
    def f(d):
        e = d.modelspace().query("INSERT[name=='BC_DAU_KHOI']").first
        d.modelspace().add_blockref("BC_NUT_AN", e.dxf.insert, dxfattribs={"xscale": 75, "yscale": 75})
    assert "chồng nhau" in pha(ban_bc, f)


def test_nen_kien_truc_tu_dxf(tmp_path):
    k = ezdxf.new(setup=True)
    k.layers.add("A-WALL", color=2)
    b = k.blocks.new("CUA")
    b.add_line((0, 0), (900, 0), dxfattribs={"color": 3})
    k.modelspace().add_lwpolyline([(0, 0), (36000, 0), (36000, 18000), (0, 18000)], close=True, dxfattribs={"layer": "A-WALL"})
    k.modelspace().add_blockref("CUA", (6000, 0))
    k.saveas(tmp_path / "kt.dxf")
    da = json.loads(DU_AN.read_text("utf-8"))
    da["tang"][0]["nen_dxf"] = "kt.dxf"
    (tmp_path / "du-an.json").write_text(json.dumps(da), "utf-8")
    bv = BanVe(tmp_path / "du-an.json", "BC")
    mb = bv.mat_bang("T1")
    bv.to_giay("X-1", "X", mb)
    bv.luu(tmp_path / "x.dxf")
    d = ezdxf.readfile(tmp_path / "x.dxf")
    nen = d.blocks.get("NEN_T1")
    assert len(nen.query("LWPOLYLINE")) == 1 and len(nen.query("INSERT")) == 1
    assert all(e.dxf.color == 8 for e in nen) and all(e.dxf.color == 8 for e in d.blocks.get(nen.query("INSERT").first.dxf.name))


def test_vung_da_len_to_thi_khoa():
    bv = BanVe(DU_AN, "BC")
    mb = bv.mat_bang("T1")
    bv.to_giay("X-1", "X", mb)
    with pytest.raises(RuntimeError):
        mb.thiet_bi("BC_DAU_KHOI", 1, 1)


def test_cot_chan_cua(tmp_path):
    da = json.loads(DU_AN.read_text("utf-8"))
    t = da["tang"][0]
    next(c for c in t["cua"] if c["tam"] == [27400, 8000])["tam"] = [30000, 8000]
    (tmp_path / "du-an.json").write_text(json.dumps(da), "utf-8")
    ve_bao_chay.ve(tmp_path / "du-an.json", tmp_path)
    assert any("chắn 400 mm" in k[3] for k in loi(kiem_tra.soat(tmp_path / "du-an.json", tmp_path / "BC.dxf")))
    assert not bo_tri.LuoiDi(t).di_duoc[tuple(int(round(v)) for v in ((30000 - bo_tri.LuoiDi(t).x0) / 200, (8000 - bo_tri.LuoiDi(t).y0) / 200))]


def test_cheo_he_va_binh_co2(tmp_path):
    def ve(he, ten, *ds):
        bv = BanVe(DU_AN, he)
        mb = bv.mat_bang("T1")
        for t in ds:
            mb.thiet_bi(*t)
        bv.to_giay(f"{he}-201", "X", mb)
        bv.luu(tmp_path / ten)
        return tmp_path / ten
    a = ve("TN", "TN.dxf", ("BD_BINH_BOT", 2000, 7700))
    b = ve("HK", "HK.dxf", ("HK_MIENG_HUT", 2000, 7700))
    kq = kiem_tra.soat(DU_AN, a, b)
    assert any("cùng chỗ" in k[3] for k in kq)
    assert any("không có bình CO2" in k[3] for k in kq)


def test_net_dut_hien_trong_pdf(tmp_path):
    "Tuyến thoát nạn dài 20 m ở 1:75 phải ra nhiều đoạn nét, không phải một nét liền"
    import pymupdf
    bv = BanVe(DU_AN, "TN")
    mb = bv.mat_bang("T1")
    mb.tuyen_thoat_nan([(23000, 17000), (3000, 12000)], "101")
    bv.to_giay("TN-201", "X", mb)
    bv.luu(tmp_path / "t.dxf")
    p = pymupdf.open("pdf", xuat.trang(ezdxf.readfile(tmp_path / "t.dxf"), "TN-201"))[0]
    xanh = sum(len(d["items"]) for d in p.get_drawings() if d.get("color") and d["color"][1] > .9 and d["color"][0] < .1)
    assert xanh > 30


def test_khung_gom_ca_canh_cua():
    bv = BanVe(DU_AN, "BC")
    mb = bv.mat_bang("T1")
    assert mb.khung[2] >= 36000 + 1800 and mb.khung[0] <= -1800


def test_hai_he_mau_khong_trung_cho(tmp_path):
    ve_bao_chay.ve(DU_AN, tmp_path)
    ve_chua_chay.ve(DU_AN, tmp_path)
    kq = kiem_tra.soat(DU_AN, tmp_path / "BC.dxf", tmp_path / "CC.dxf")
    assert not loi(kq) and not any("cùng chỗ" in k[3] for k in kq)
