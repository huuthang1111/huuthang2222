"""python -m unittest discover -s .claude/skills/to-doi-ve-cad/scripts"""
import copy, json, os, subprocess, sys, tempfile, unittest

DAY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DAY)
import ezdxf
import ghep
from but import KHOI, But
from khung import Khung

NHA = {
    "du_an": "Nhà thử </script>", "ty_le": 100,
    "truc": {"x": [["1", 0], ["2", 8000]], "y": [["A", 0], ["B", 6000]]},
    "cot": {"rong": 300, "cao": 300, "bo": ["2-B"]},
    "tang": [{"ma": "T1", "cot_san": 0, "cao": 3600, "san_day": 100,
              "tuong": [{"ma": "S", "tu": [0, 0], "den": [8000, 0], "day": 200}, {"ma": "E", "tu": [8000, 0], "den": [8000, 6000], "day": 200},
                        {"ma": "N", "tu": [8000, 6000], "den": [0, 6000], "day": 200}, {"ma": "W", "tu": [0, 6000], "den": [0, 0], "day": 200}],
              "cua": [{"ma": "D1", "loai": "di", "tuong": "S", "cach": 1000, "rong": 1000, "cao": 2200},
                      {"ma": "S1", "loai": "so", "tuong": "N", "cach": 1000, "rong": 2000, "cao": 1500, "be": 900}],
              "phong": [{"ma": "101", "ten": "KHÁCH", "bien": [[0, 0], [8000, 0], [8000, 6000], [0, 6000]], "nhan": [6000, 3000]}]},
             {"ma": "T2", "nhu": "T1", "cot_san": 3600, "trong": [{"tam": [4000, 3000], "r": 1000}]}],
    "mai": {"day": 100},
    "hinh": {"MB": {"loai": "mat-bang", "tang": "T1", "ten": "MẶT BẰNG", "goc": [0, 0], "khung_nhin": [-3000, -4000, 11000, 9000]},
             "CT": {"loai": "chi-tiet", "ten": "CHI TIẾT", "goc": [20000, 0], "khung_nhin": [-100, -500, 1000, 1000], "phong_to": 5},
             "3D": {"loai": "3d", "ten": "", "goc": [50000, 0], "khung_nhin": [-9000, -1000, 9000, 20000]}},
    "doi": [{"ma": "AI-01", "vai": "x", "giao": [{"hinh": "MB", "lop": ["A-WALL", "A-DOOR", "A-GLAZ"]}, {"hinh": "3D", "lop": ["A-MODL"]}]},
            {"ma": "AI-02", "vai": "x", "giao": [{"hinh": "MB", "lop": ["A-FURN"], "vung": [0, 0, 8000, 6000]}]},
            {"ma": "AI-03", "vai": "x", "giao": [{"hinh": "MB", "lop": ["A-TEXT", "A-DIMS"]}, {"hinh": "CT", "lop": ["A-TEXT", "A-DIMS"]}]}]}


class Thu(unittest.TestCase):
    def setUp(self):
        self.tam = tempfile.TemporaryDirectory()
        self.addCleanup(self.tam.cleanup)
        self.d = self.tam.name

    def khung(self, sua=None):
        n = copy.deepcopy(NHA)
        if sua:
            sua(n)
        with open(os.path.join(self.d, "khung.json"), "w", encoding="utf-8") as f:
            json.dump(n, f)
        return Khung(self.d)

    def loi(self, k, *but):
        for b in but:
            b.luu()
        return [x[3] for x in ghep.kiem(k, ghep.doc_phan(k)) if x[0] == "LOI"]

    def test_khung_dung(self):
        k = self.khung()
        self.assertEqual(k.kiem(), [])
        # 7.8 x 5.8 lọt lòng, trừ phần cột nhô vào phòng (3 cột, mỗi cột 50x50)
        self.assertAlmostEqual(k.phong("T1")[0]["dt"], 7.8 * 5.8 - 3 * .0025, places=3)

    def test_khung_sai_bi_bat(self):
        for sua, chua in ((lambda n: n["tang"][0]["cua"][0].update(cach=7500), "vượt ra ngoài tường"),
                          (lambda n: n["tang"][0]["cua"][0].update(cach=0), "đè cột"),
                          (lambda n: n["tang"][0]["tuong"].append({"ma": "V", "tu": [1500, 0], "den": [1500, 6000], "day": 100}), "cắt ngang cửa D1"),
                          (lambda n: n["hinh"]["CT"].update(goc=[5000, 0]), "chồng hình"),
                          (lambda n: n["doi"][1]["giao"][0]["lop"].append("A-WALL"), "cùng giữ"),
                          (lambda n: n["doi"].pop(1) and n["doi"].pop(1), "chưa giao")):
            self.assertIn(chua, " ".join(self.khung(sua).kiem()))

    def test_mat_dung_khop_mat_bang(self):
        k = self.khung()
        nam = [c for c in k.mat_dung("NAM") if c["tang"] == "T1"]
        self.assertEqual([(c["ma"], c["u0"], c["u1"]) for c in nam], [("D1", 1000, 2000)])
        bac = [c for c in k.mat_dung("BAC") if c["tang"] == "T2"]  # cửa x = 5000..7000, nhìn từ phía Bắc bị đảo
        self.assertEqual([(c["u0"], c["u1"], c["z0"], c["z1"]) for c in bac], [(-7000, -5000, 4500, 6000)])

    def test_mat_cat(self):
        c = self.khung().mat_cat("x", 1500)
        self.assertEqual([(q["z0"], q["z1"]) for q in c["cua"] if q["tang"] == "T1"], [(0, 2200)])
        self.assertIn((-100, 100, 2200, 3500), [(q["u0"], q["u1"], q["z0"], q["z1"]) for q in c["tuong"]])
        san = [q for q in self.khung().mat_cat("x", 4000)["san"] if q["tang"] == "T2"]
        self.assertEqual([(q["u0"], q["u1"]) for q in san], [(-100, 2000), (4000, 6100)])  # sàn đứt ở ô thông tầng

    def test_khong_ve_ngoai_phan_minh(self):
        k = self.khung()
        h = But(k, "AI-02").hinh("MB")
        with self.assertRaisesRegex(ValueError, "không giữ lớp"):
            h.net("A-WALL", (0, 0), (1, 1))
        with self.assertRaisesRegex(ValueError, "ra ngoài vùng"):
            h.khoi("A-FURN", "ban-doc-6", (7500, 3000))
        with self.assertRaisesRegex(ValueError, "không được giao hình"):
            But(k, "AI-02").hinh("CT")

    def test_va_cham(self):
        k = self.khung()
        b = But(k, "AI-02")
        h = b.hinh("MB")
        h.khoi("A-FURN", "ban-tra", (1500, 600))    # trước cửa D1
        h.khoi("A-FURN", "ban-tra", (6000, 3000))   # lên nhãn phòng
        h.khoi("A-FURN", "ban-tra", (3000, 4500))
        h.khoi("A-FURN", "ban-tra", (3300, 4500))   # chồng nhau
        h.khoi("A-FURN", "ban-tra", (3000, 2000))   # đúng chỗ
        loi = [x for x in self.loi(k, b) if x.startswith("ban-tra")]
        self.assertEqual(len(loi), 3, loi)
        for chua in ("lối cửa D1", "nhãn phòng 101", "đè ban-tra tại (3300,4500)"):
            self.assertIn(chua, " ".join(loi))

    def test_hoi_truoc_khi_dat(self):
        h = But(self.khung(), "AI-02").hinh("MB")
        self.assertEqual(h.vuong("ban-tra", (1500, 600)), ["lối cửa D1"])
        self.assertEqual(h.vuong("ban-tra", (3000, 4500)), [])
        h.khoi("A-FURN", "ban-tra", (3000, 4500))
        self.assertEqual(h.vuong("ban-tra", (4300, 4500)), [])
        self.assertEqual(h.vuong("ban-tra", (4300, 4500), ho=300), ["ban-tra"])

    def test_net_khuat(self):
        from shapely.geometry import box
        b = But(self.khung(), "AI-01")
        b.hinh("MB").net("A-WALL", (0, 0), (1000, 0), che=[box(400, -10, 600, 10)])
        self.assertEqual([o["p"] for o in b.net], [[[0, 0], [400, 0]], [[600, 0], [1000, 0]]])

    def test_loi_di_bi_chan(self):
        k = self.khung(lambda n: (n["tang"][0]["tuong"].append({"ma": "V", "tu": [4000, 0], "den": [4000, 6000], "day": 100}),
                                  n["tang"][0]["cua"].append({"ma": "D2", "loai": "di", "tuong": "V", "cach": 2500, "rong": 900, "cao": 2200})))
        from shapely.geometry import box
        self.assertEqual(ghep.loi_di(k, "T1", []), [])
        self.assertEqual(ghep.loi_di(k, "T1", [box(2500, 0, 2800, 5000)]), [])       # còn lối 900 ở đầu Bắc
        self.assertEqual([c[0] for c in ghep.loi_di(k, "T1", [box(2500, 0, 2800, 5400)])], ["D1"])  # chỉ còn 500

    def test_chu_chong_va_thieu_ma(self):
        k = self.khung()
        b = But(k, "AI-03")
        h = b.hinh("MB")
        h.chu("A-TEXT", (6000, 3000), "KHÁCH")
        h.chu("A-TEXT", (6100, 3050), "D1")
        loi = " ".join(self.loi(k, b))
        self.assertIn("chồng chữ", loi)
        self.assertIn("thiếu mã cửa: S1", loi)
        self.assertIn("thiếu trục: 1, 2, A, B", loi)
        self.assertNotIn("thiếu tên phòng", loi)

    def test_kich_thuoc_that_trong_hinh_phong_to(self):
        k = self.khung()
        b = But(k, "AI-03")
        b.hinh("CT").kt_ngang([0, 200, 850], -100, 0)
        b.luu()
        doc = ghep.dung_dxf(k, ghep.doc_phan(k))
        so = []
        for d in doc.modelspace().query("DIMENSION"):
            so += [e.dxf.text if e.dxftype() == "TEXT" else e.text for e in d.get_geometry_block() if e.dxftype() in ("TEXT", "MTEXT")]
        self.assertEqual(sorted(so), ["200", "650"])
        self.assertEqual(len(doc.audit().errors), 0)

    def test_3d_che_khuat(self):
        k = self.khung()
        b = But(k, "AI-01")
        h = b.hinh("3D")
        h.hop(0, 0, 1000, 1000, 0, 1000, "#ff0000")        # gần
        h.hop(0, 1000, 1000, 2000, 0, 3000, "#00ff00")     # xa hơn theo y
        h.hop(0, 0, 1000, 1000, 1000, 1100, "#0000ff")     # nằm trên khối gần
        b.luu()
        mat = [o["rgb"] for _, o in ghep.quy_doi(k, ghep.doc_phan(k))]
        self.assertEqual([m for m in mat if m in ("#ff0000", "#00ff00", "#0000ff")], ["#00ff00", "#ff0000", "#0000ff"])
        self.assertEqual(len(ghep.dung_3d(k, ghep.doc_phan(k)).modelspace()), 3)

    def test_khoi_xuyen_va_day_lom(self):
        b = But(self.khung(), "AI-01")
        h = b.hinh("3D")
        h.hop(0, 0, 1000, 1000, 0, 1000)
        h.hop(1000, 0, 2000, 1000, 0, 1000)      # chạm mặt: được
        h.hop(500, 0, 1500, 1000, 900, 1500)     # xuyên cả hai
        h.dun([(5000, 0), (7000, 0), (7000, 2000), (6000, 500)], 0, 100)
        self.assertEqual(sorted(x.split()[-1] if "xuyên" not in x else "xuyên" for _, x in ghep.khoi_sai([("AI-01", o) for o in b.net])), ["cắt", "xuyên", "xuyên"])

    def test_khoi_dung_kich_thuoc_tai_lieu(self):
        for ten, r, s in (("ban-doc-6", 2400, 1950), ("ban-tron-6", 2200, 2200), ("ban-tron-4", 1900, 1900), ("ban-hop-10", 4950, 2150),
                          ("ban-may", 1200, 1075), ("quay", 3600, 1225), ("ke-doi", 5400, 600), ("sofa-3", 2100, 850), ("chau", 600, 500)):
            q = ghep.bao_khoi(KHOI[ten])
            self.assertAlmostEqual(q[2][0] - q[0][0], r, delta=30, msg=ten)
            self.assertAlmostEqual(q[2][1] - q[0][1], s, delta=100, msg=ten)

    def test_dong_lenh_tron_vong(self):
        self.khung(lambda n: n.update(doi=[{**n["doi"][0], "giao": n["doi"][0]["giao"][:1]}], hinh={"MB": {**n["hinh"]["MB"], "loai": "khac", "ten": ""}}))
        os.mkdir(os.path.join(self.d, "ve"))
        p = os.path.join(self.d, "ve", "AI-01.py")
        chay = lambda *a: subprocess.run([sys.executable, os.path.join(DAY, "doi_ve.py"), *a, "--goc", self.d], capture_output=True, encoding="utf-8")
        with open(p, "w", encoding="utf-8") as f:
            f.write("h = b.hinh('MB')\nh.da_giac('A-WALL', k.tuong_lien('T1'))\nfor c in k.cua('T1'):\n    h.ve_cua(c)\n")
        self.assertEqual(chay("ve", "AI-01").returncode, 0)
        with open(p, "a", encoding="utf-8") as f:
            f.write("h.net('A-DIMS', (0, 0), (1, 1))\n")
        r = chay("ve", "AI-01")  # script hỏng: báo lỗi, giữ phần cũ
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("không giữ lớp A-DIMS", r.stderr)
        r = chay("ghep")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        doc = ezdxf.readfile(os.path.join(self.d, "ra", "ban-ve.dxf"))
        self.assertEqual({e.get_xdata("TO_DOI_VE")[0].value for e in doc.modelspace()}, {"AI-01"})
        with open(os.path.join(self.d, "ra", "xem.html"), encoding="utf-8") as f:
            self.assertEqual(f.read().count("</script>"), 1)  # tên công trình chứa </script> không phá trang


if __name__ == "__main__":
    unittest.main()
