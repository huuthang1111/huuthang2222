"""python -m unittest discover -s .claude/skills/to-doi-pccc/scripts"""
import json, math, os, subprocess, sys, tempfile, unittest

DAY = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [DAY, os.path.join(DAY, "..", "..", "to-doi-ve-cad", "scripts")]
from shapely.geometry import Point, box
import ghep, kiem_pccc, tra
from but import But
from khung import Khung
from test_doi_ve import NHA
from tinh import Tinh

CC = {"can_cu": "QCVN 10:2025/BCA H.2.9", "trich": "thời gian làm việc của họng nước là 1 h"}


def yc(**o):
    return {"muc": "thời gian", **CC, "yeu_cau": "1 h", "thiet_ke": "1 h", "dat": True, **o}


class Tra(unittest.TestCase):
    def test_so_hieu(self):
        self.assertEqual([tra.so_hieu(x) for x in ("QCVN 10:2025/BCA, H.2", "TCVN 7568-14:2025", "QCVN-06-2022-BXD-SD1-2023.txt", "TCVN 7336:2021 Bảng 1")],
                         ["qcvn10bca", "tcvn756814", "qcvn06bxd", "tcvn7336"])
        self.assertEqual([tra.so_hieu(x) for x in ("QCVN 06, 3.2.5", "QCVN 01:2020/BCT", "QCVN 01:2019/BCA 2.3.1")], ["qcvn06", "qcvn01bct", "qcvn01bca"])

    def test_trich(self):
        self.assertTrue(tra.kiem_trich(CC["can_cu"], CC["trich"]))
        self.assertTrue(tra.kiem_trich("QCVN 10:2025/BCA H.2.9", "chỉ trang bị hệ thống họng nước chữa cháy trong nhà thì thời gian"))  # vắt dòng
        self.assertIs(tra.kiem_trich(CC["can_cu"], "thời gian làm việc của họng nước là 2 h"), False)
        self.assertIsNone(tra.kiem_trich("TCVN 9999:2099", "gì cũng được"))
        c = "Tổng dung tích cho phép các bồn chứa của kho khi bảo quản hỗn hợp"
        self.assertEqual([tra.kiem_trich(x, c) for x in ("QCVN 01:2019/BCA", "QCVN 01", "QCVN 01:2020/BCT")], [True, True, False])


    def tra(self, *a):
        r = subprocess.run([sys.executable, os.path.join(DAY, "tra.py"), *a], capture_output=True, encoding="utf-8")
        return r.stdout.split("\n") if r.returncode == 0 else []

    def test_pham_vi_mot_dieu(self):
        for dieu, vb, co, khong in (("H.2.9", "10", "thời gian làm việc của họng nước là 1 h", "H.2.10"), ("D.2", "06", "Việc thoát khói", "D.3 "),
                                    ("2.6", "10", "25 m tại nơi dễ thấy", "2.7.1"), ("3.2.5", "06", "từ 50 người trở lên", "3.2.6.1")):
            t = self.tra("--dieu", dieu, "--vb", vb)
            self.assertTrue(any(co in d for d in t), dieu)
            self.assertFalse(any(d.strip().startswith(khong) for d in t), dieu)
            self.assertLess(len(t), 165, dieu)

    def test_cau_vat_dong_bat_dau_bang_so_dieu(self):
        self.assertEqual([tra._so_dieu(d) for d in ("5.9.1.1.7 đến 5.9.1.1.9 thì", "   5.9.1.1.7 Đầu báo", "H.2.9 Đối với", "1.4.9", "D.2 Việc", "12,5 m")],
                         [None, "5.9.1.1.7", "H.2.9", "1.4.9", "D.2", None])

    def test_bang(self):
        t = self.tra("--bang", "H.5", "--vb", "10")
        self.assertTrue(any("≤ 10 tầng và khối tích ≤ 25 000 m3" in d for d in t))
        self.assertFalse(any("Hạng nguy" in d for d in t))  # không lẫn sang Bảng H.6


class CongCu(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        with open(os.path.join(t.name, "khung.json"), "w", encoding="utf-8") as f:
            json.dump(NHA, f)
        self.p = Tinh(Khung(t.name))

    def test_luoi_va_phu(self):
        v = box(0, 0, 20000, 10000)
        ds = self.p.luoi(v, 10.2, 5.1, .5)
        self.assertEqual(ds, [(5000, 5000), (15000, 5000)])
        r = self.p.phu(v, ds, 7.2)
        self.assertEqual((r["ho_pt"], r["xa_nhat_m"]), (0, 7.07))
        r = self.p.phu(v, ds[:1], 7.2)
        self.assertGreater(r["ho_pt"], 40)
        self.assertAlmostEqual(r["xa_nhat_m"], math.dist((5, 5), (20, 10)), places=1)
        self.assertEqual(self.p.phu(v, [(30000, 0)], 7.2)["ho_pt"], 100)  # đầu ở phòng khác không tính

    def test_duong_di_vong_qua_tuong(self):
        r = self.p.duong_di("T1", [(1500, -800)])
        self.assertAlmostEqual(r.dai((1500, 3000)), 3.8, delta=.1)
        # ngoài nhà phía Bắc, sau tường: chỉ ra được qua cửa D1 rồi vòng quanh nhà
        self.assertGreater(r.dai((1500, 7000)), 8)
        m, q = r.xa_nhat(self.p.phong("T1", "101"))
        self.assertAlmostEqual(m, math.dist((1.5, 0), (7.6, 5.6)) + .8, delta=.5)

    def test_duong_di_vat_can_va_bi_nhot(self):
        t = Tinh(self.p.k, {"T1": [box(100, 2000, 7000, 2600)]})
        thang = self.p.duong_di("T1", [(1500, -800)]).dai((1500, 5000))
        self.assertGreater(t.duong_di("T1", [(1500, -800)]).dai((1500, 5000)), thang + 4)
        t = Tinh(self.p.k, {"T1": [box(0, 2000, 8000, 2600)]})
        self.assertEqual(t.duong_di("T1", [(1500, -800)]).xa_nhat(t.phong("T1", "101"))[0], math.inf)

    def test_khong_lach_khe_hep(self):
        # hai kệ chắn ngang, khe giữa 500: phải vòng; khe 700 thì đi thẳng
        for khe, thang in ((500, False), (700, True)):
            t = Tinh(self.p.k, {"T1": [box(100, 2000, 1500 - khe / 2, 2600), box(1500 + khe / 2, 2000, 7000, 2600)]})
            self.assertEqual(t.duong_di("T1", [(1500, -800)]).dai((1500, 5000)) < 6, thang, khe)

    def test_thuy_luc(self):
        # Hazen-Williams: 2,5 L/s, DN50, C=120: khoảng 0,0495 m/m
        self.assertAlmostEqual(self.p.ton_that(2.5, 50, 100), 4.95, delta=.02)
        r = self.p.mang_cay("B", [("B", "1", 80, 20), ("1", "2", 50, 10), ("1", "3", 50, 30)],
                            {"1": {"z": 3}, "2": {"z": 3, "K": 80, "Hmin": 5}, "3": {"z": 3, "K": 80, "Hmin": 5}})
        H = {n: v["H"] for n, v in r["nut"].items()}
        self.assertAlmostEqual(H["3"], 5, delta=.02)          # nút bất lợi vừa đủ
        self.assertGreater(H["2"], H["3"])
        q3 = 80 * math.sqrt(5 / 10.197) / 60
        self.assertAlmostEqual(r["nut"]["3"]["q"], q3, delta=.005)
        self.assertAlmostEqual(r["Q_Ls"], sum(v["q"] for v in r["nut"].values()), delta=.005)
        o = {x["den"]: x for x in r["ong"]}
        self.assertAlmostEqual(r["H_m"], 3 + H["1"] + o["1"]["h"], delta=.02)  # cân bằng năng lượng
        with self.assertRaises(ValueError):
            self.p.mang_cay("B", [("B", "1", 80, 1), ("B", "1", 80, 1)], {})

    def test_mang_vong(self):
        p = self.p
        # hai ống song song giống nhau: chia đôi lưu lượng, tổn thất bằng một ống nửa lưu lượng
        r = p.mang_vong([("N", "A", 150, 100, "1"), ("N", "A", 150, 100, "2")], {"A": {"z": 2, "Q": 40, "Hmin": 30}}, {"N": 60})
        self.assertAlmostEqual(r["ong"][0]["Q"], 20, delta=.01)
        self.assertAlmostEqual(r["nut"]["A"], 60 - 2 - p.ton_that(20, 150, 100), delta=.02)
        # mạng nhánh phải khớp mang_cay
        ong = [("N", "A", 100, 50), ("A", "B", 80, 40), ("A", "C", 65, 30)]
        nut = {"A": {"z": 1}, "B": {"z": 3, "Q": 5}, "C": {"z": 2, "Q": 3}}
        cay = p.mang_cay("N", ong, {**nut, "B": {**nut["B"], "Hmin": 20}})
        vong = p.mang_vong(ong, nut, {"N": cay["H_m"]})
        for n in "ABC":
            self.assertAlmostEqual(vong["nut"][n], cay["nut"][n]["H"], delta=.03)
        # mạng vòng: cân bằng nút, tổng tổn thất quanh vòng bằng 0, hỏng một đoạn vẫn cấp được
        ong = [("N", "A", 200, 100), ("A", "B", 200, 120), ("B", "C", 200, 80), ("C", "N", 200, 150)]
        nut = {"A": {"Q": 30}, "B": {"Q": 40, "Hmin": 50}, "C": {"Q": 20}}
        r = p.mang_vong(ong, nut, {"N": 70})
        self.assertAlmostEqual(sum(o["h"] for o in r["ong"]), 0, delta=.01)
        self.assertAlmostEqual(r["nguon"]["N"], 90, delta=.01)
        x = p.mang_vong(ong, nut, {"N": 70}, cat=[("N", "A")])
        self.assertLess(x["nut"]["A"], r["nut"]["A"])
        self.assertEqual(x["thieu"], [])
        self.assertEqual(p.mang_vong(ong, nut, {"N": 70}, cat=[("N", "A"), ("C", "N")])["thieu"], ["B"])  # bị cắt rời

    def test_vong_sprinkler_hai_duong_cap(self):
        p = self.p
        # mạng nhánh có K: phải khớp mang_cay
        ong = [("N", "1", 80, 20), ("1", "2", 50, 10), ("1", "3", 50, 30)]
        nut = {"1": {"z": 3}, "2": {"z": 3, "K": 80, "Hmin": 5}, "3": {"z": 3, "K": 80, "Hmin": 5}}
        a, b = p.mang_cay("N", ong, nut), p.ap_can_vong(ong, nut, ["N"])
        self.assertAlmostEqual(a["H_m"], b["H_m"], delta=.03)
        self.assertAlmostEqual(a["Q_Ls"], b["Q_Ls"], delta=.01)
        # vòng chữ nhật, hai đường cấp N1, N2 ở hai góc đối diện, hai đầu phun giữa hai cạnh xa
        vong = [("N1", "A", 100, 5), ("N2", "C", 100, 5), ("A", "B", 65, 30), ("B", "C", 65, 30), ("C", "D", 65, 30), ("D", "A", 65, 30)]
        nut = {n: {"z": 3} for n in "AC"} | {n: {"z": 3, "K": 115, "Hmin": 10} for n in "BD"}
        du = p.ap_can_vong(vong, nut, ["N1", "N2"])
        self.assertAlmostEqual(du["nguon"]["N1"], du["nguon"]["N2"], delta=.02)   # đối xứng: hai đường chia đôi
        for cat in (["N1-A"], ["A-B"], ["C-D"]):                                  # hỏng một đường cấp hoặc một đoạn vòng
            r = p.ap_can_vong(vong, nut, ["N1", "N2"], cat=cat)
            self.assertEqual(r["thieu"], [])
            self.assertGreater(r["H_m"], du["H_m"])
        with self.assertRaises(ValueError):
            p.ap_can_vong(vong, nut, ["N1", "N2"], cat=["A-B", "B-C"])            # cắt hai đầu: nút B mất nước

    def test_bot_khi_buc_xa(self):
        p = self.p
        self.assertEqual(p.bot(100, 4.1, 55, 3), {"Q_Lph": 410, "Q_Ls": 6.83, "dd_m3": 22.55, "chat_bot_L": 676, "nuoc_m3": 21.87})
        self.assertEqual(p.mat_bon("cau", 10, 0), 314.2)
        # FK-5-1-12 ở 20 °C: s = 0,0664 + 0,0002741·20 = 0,0719 m³/kg; C 5,3 %, 100 m³ → 77,9 kg
        self.assertAlmostEqual(p.khi_sach(100, 5.3, .0664, .0002741, 20), 77.85, delta=.1)
        self.assertAlmostEqual(p.khi_tro(100, 40, 20), 51.08, delta=.01)
        self.assertAlmostEqual(p.ro_ap(.02, 50), .1174, delta=.0001)
        self.assertAlmostEqual(p.luc_mo_cua(50, 1, 2), 30 + 50 * 2 / (2 * .93), delta=.01)
        r = p.tam_buc_xa(20, .055, 43700, 12.5)
        self.assertAlmostEqual(p.buc_xa(20, .055, 43700, r), 12.5, delta=.01)
        self.assertAlmostEqual(p.chay_ho(20, .055, 43700)["Q_MW"], 755.1, delta=.1)
        self.assertAlmostEqual(p.cong_am(80, 80), 83.01, delta=.01)
        self.assertAlmostEqual(p.am(100, 10), 80)

    def test_dien(self):
        self.assertAlmostEqual(self.p.ac_quy(.35, 1.2), 12)   # 1,25·(0,35·24 + 2·1,2·0,5)
        self.assertEqual(self.p.sut_ap(.5, 100, 1.5), (1.5, 6.25))


class KiemCheo(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = t.name
        os.makedirs(os.path.join(self.d, "kt"))
        with open(os.path.join(self.d, "kt", "khung.json"), "w", encoding="utf-8") as f:
            json.dump(NHA, f)
        k = Khung(os.path.join(self.d, "kt"))
        b = But(k, "AI-01")
        h = b.hinh("MB")
        h.da_giac("A-WALL", k.tuong_lien("T1"))
        b.luu()
        b = But(k, "AI-02")
        b.hinh("MB").khoi("A-FURN", "ban-tra", (3000, 4500))
        b.luu()

    def khung(self, **he):
        mac_dinh = {h: {"phai_co": False, **CC} for h in kiem_pccc.HE}
        n = {"ke_thua": "../kt", "du_an": "PCCC", "pccc": {"he": {**mac_dinh, **{a.replace("_", "-"): b for a, b in he.items()}}},
             "hinh": {"P": {"loai": "pccc", "tang": "T1", "nen": "MB", "ten": "", "goc": [0, 50000], "khung_nhin": [-3000, -4000, 11000, 9000]}},
             "doi": [{"ma": "AI-01", "vai": "x", "he": ["hong-nuoc"], "giao": [{"hinh": "P", "lop": ["F-HYDR"]}]},
                     {"ma": "AI-02", "vai": "x", "he": ["bom-be", "dien"], "giao": [{"hinh": "P", "lop": ["F-PUMP"]}]}]}
        d = os.path.join(self.d, "pc")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "khung.json"), "w", encoding="utf-8") as f:
            json.dump(n, f)
        return Khung(d)

    def loi(self, k, *but):
        for b in but:
            b.luu()
        return " ".join(x[3] for x in kiem_pccc.kiem(k, ghep.doc_phan(k)) if x[0] == "LOI")

    def test_nen_va_do_dac(self):
        k = self.khung()
        self.assertEqual(k.kiem(), [])
        net = ghep.quy_doi(k, {})
        self.assertTrue(net and all(ai == "NEN" for ai, _ in net))
        self.assertTrue(all(q[1] > 46000 for _, o in net if o["k"] == "net" for q in o["p"]))  # đã dời theo gốc mới
        self.assertTrue(ghep.do_dac(k)["T1"][0].contains(Point(3000, 4500)))
        self.assertEqual(len(ghep.dung_dxf(k, {}).audit().errors), 0)

    def test_dau_trong_tuong(self):
        k = self.khung()
        k.d["doi"][0]["giao"][0]["lop"].append("F-DETC")
        b = But(k, "AI-01")
        h = b.hinh("P")
        h.khoi("F-DETC", "bc-khoi", (0, 3000))
        h.khoi("F-DETC", "bc-khoi", (2000, 3000))
        b.luu()
        ds = [x[3] for x in ghep.kiem(k, ghep.doc_phan(k)) if "trong tường" in x[3]]
        self.assertEqual(len(ds), 1)

    def test_khoi_luong_va_thuyet_minh(self):
        import khoi_luong, thuyet_minh
        from docx import Document
        from openpyxl import load_workbook
        k = self.khung(hong_nuoc={"phai_co": True, **CC})
        k.d["doi"][0]["giao"][0]["lop"].append("F-PIPE")
        b = But(k, "AI-01")
        h = b.hinh("P")
        h.khoi("F-HYDR", "hong-nuoc", (2000, 1000))
        h.khoi("F-HYDR", "hong-nuoc", (2000, -2000), chu_thich=True)
        h.ong("F-PIPE", [(0, 1000), (2000, 1000), (2000, 4000)], "DN50")
        h.net("F-PIPE", (0, 0), (1000, 0))
        b.khai("hong-nuoc", [yc()], thong_so={"dem": {"hong-nuoc": 1}, "L_m3h": 12500, "ap": 0.35})
        b.luu()
        ph = ghep.doc_phan(k)
        tb, tuyen, chu_y = khoi_luong.tinh(k, ph)
        self.assertEqual(tb, {("hong-nuoc", "hong-nuoc"): {"P": 1}})  # ký hiệu chú thích không tính
        self.assertEqual(tuyen, {("F-PIPE", "DN50"): 5})
        self.assertEqual(len(chu_y), 1)
        self.assertEqual(khoi_luong.chay(k, ph), 0)
        self.assertEqual(load_workbook(os.path.join(k.goc, "ra", "khoi-luong.xlsx")).worksheets[1]["D4"].value, 5)
        md = os.path.join(k.goc, "thuyet-minh.md")
        with open(md, "w", encoding="utf-8") as f:
            f.write("# A\n## B\nLưu lượng {{hong-nuoc.L_m3h}} và {{hong-nuoc.ap}}.\n{{bang:hong-nuoc}}\n{{dem:hong-nuoc}}\n")
        self.assertFalse(thuyet_minh.chay(k, ph))
        d = Document(os.path.join(k.goc, "ra", "thuyet-minh.docx"))
        self.assertIn("Lưu lượng 12.500 và 0,35.", [p.text for p in d.paragraphs])
        self.assertEqual([len(t.rows) for t in d.tables], [2, 2])
        with open(md, "a", encoding="utf-8") as f:
            f.write("Thiếu {{hong-nuoc.khong_co}}\n")
        self.assertTrue(thuyet_minh.chay(k, ph))
        self.assertEqual(thuyet_minh.SO_TAY.findall("bể 15,3 m³, QCVN 10:2025 điều 5.1, cao 3 m"), ["15,3 m³", "3 m"])

    def test_thieu_he(self):
        loi = self.loi(self.khung(hong_nuoc={"phai_co": True, **CC}))
        self.assertIn("phải có họng nước trong nhà nhưng chưa AI nào khai", loi)
        k = self.khung()
        del k.d["pccc"]["he"]["khoi"]
        self.assertIn("chưa xác định có phải trang bị hút, thoát khói", self.loi(k))

    def test_khai_dung_thi_sach(self):
        k = self.khung(hong_nuoc={"phai_co": True, **CC}, bom_be={"phai_co": True, **CC}, dien={"phai_co": True, **CC})
        a, b = But(k, "AI-01"), But(k, "AI-02")
        a.hinh("P").khoi("F-HYDR", "hong-nuoc", (2000, 300))
        a.hinh("P").khoi("F-HYDR", "hong-nuoc", (2000, -2000), chu_thich=True)  # không tính vào số lượng
        a.khai("hong-nuoc", [yc()], {"dem": {"hong-nuoc": 1}},
               {"bom-be": {"Q_Ls": 2.5, "H_m": 30, "t_ph": 60}, "lien_dong": [["nút ấn", "bơm chữa cháy"]]})
        b.khai("bom-be", [yc()], {"Q_Ls": 2.5, "H_m": 35, "V_m3": 9}, {"dien": {"P_kW": 5.5}})
        b.khai("dien", [yc()], {"P_kW": 5.5, "lien_dong": [["nút ấn", "bơm chữa cháy"]]})
        self.assertEqual(self.loi(k, a, b), "")
        self.assertIn("| khớp bản gốc |", kiem_pccc.bang(k, ghep.doc_phan(k)))

    def test_khai_sai_bi_bat(self):
        k = self.khung(hong_nuoc={"phai_co": True, **CC}, bom_be={"phai_co": True, **CC}, dien={"phai_co": True, **CC})
        a, b = But(k, "AI-01"), But(k, "AI-02")
        a.khai("hong-nuoc", [yc(trich="họng nước chạy 5 h"), yc(dat=False), yc(can_cu=""), yc(muc="cửa", dat=False, sua_kt=True)], {"dem": {"hong-nuoc": 3}},
               {"bom-be": {"Q_Ls": 5, "H_m": 40, "t_ph": 60}, "lien_dong": [["nút ấn", "bơm chữa cháy"], ["ma", "quỷ"]]})
        b.khai("bom-be", [yc()], {"Q_Ls": 2.5, "H_m": 35, "V_m3": 9}, {"dien": {"P_kW": 5.5}})
        b.khai("dien", [yc()], {"P_kW": 3, "lien_dong": []})
        loi = self.loi(k, a, b)
        for chua in ("câu trích không có trong", "không đạt", "thiếu căn cứ", "khai 3 'hong-nuoc', trên bản vẽ có 0", "bơm Q_Ls = 2.5", "bơm H_m = 35",
                     "các hệ cần 18.0 m³", "cần 5.5 kW", "thiếu nút ấn → bơm chữa cháy", "không đúng từ vựng"):
            self.assertIn(chua, loi)
        self.assertEqual([x[2] for x in kiem_pccc.kiem(k, ghep.doc_phan(k)) if x[0] == "KT"], ["hong-nuoc/cửa"])

    def test_kich_ban_nuoc(self):
        f = lambda Q, t, **o: {"Q_Ls": Q, "H_m": 50, "t_ph": t, **o}
        kb = kiem_pccc.kich_ban_nuoc({"bot": f(20, 60, kich_ban=["KB1"]), "phun-suong": f(50, 240, kich_ban=["KB1", "KB2"]),
                                      "mang-nuoc": f(30, 240), "sprinkler": f(10, 60, dong_thoi=False)})
        self.assertEqual({s: sum(g["Q_Ls"] for g in d.values()) for s, d in kb.items()}, {"KB1": 100, "KB2": 80, "riêng sprinkler": 10})

    def test_cong_nghiep(self):
        d = os.path.join(self.d, "cn")
        os.makedirs(d)
        he = {h: {"phai_co": False, **CC} for h in kiem_pccc.HE}
        n = {"du_an": "Kho", "pccc": {"cong_nghiep": True, "he": {**he, "kich-ban": {"phai_co": True, **CC}}},
             "thiet_bi": [{"ma": "TK-1", "loai": "bon-dung", "tam": [0, 0], "D": 20000, "H": 15000}, {"ma": "DE", "loai": "de", "bien": [[-20000, -20000], [20000, -20000], [20000, 20000], [-20000, 20000]], "nhan": [0, 18000]}],
             "hinh": {"TMB": {"loai": "pccc", "nen_thiet_bi": True, "ten": "", "goc": [0, 0], "khung_nhin": [-30000, -30000, 30000, 30000], "phong_to": .5}},
             "doi": [{"ma": "AI-01", "vai": "x", "he": ["kich-ban"], "giao": [{"hinh": "TMB", "lop": ["F-HAZA"]}]}]}
        with open(os.path.join(d, "khung.json"), "w", encoding="utf-8") as f:
            json.dump(n, f)
        k = Khung(d)
        self.assertEqual(k.kiem(), [])
        self.assertAlmostEqual(k.thiet_bi["TK-1"]["hinh"].area / 1e6, 314, delta=1)
        self.assertEqual(sorted(o["t"] for _, o in ghep.net_nen(k) if o["k"] == "chu"), ["DE", "TK-1"])
        loi = self.loi(k)
        self.assertIn("phải có kịch bản cháy", loi)
        self.assertIn("chưa xác định có phải trang bị bọc chịu lửa", loi)
        self.assertEqual(len(ghep.dung_dxf(k, {}).audit().errors), 0)

    def test_chua_co_van_ban_thi_chi_nhac(self):
        k = self.khung(hong_nuoc={"phai_co": True, "can_cu": "TCVN 9999:2099", "trich": "x"})
        kq = [x for x in kiem_pccc.kiem(k, {}) if "chưa đối chiếu" in x[3]]
        self.assertEqual([x[0] for x in kq], ["XEM"])


if __name__ == "__main__":
    unittest.main()
