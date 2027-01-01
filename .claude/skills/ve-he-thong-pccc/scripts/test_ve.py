"""python -m unittest discover -s <thư mục này>"""
import contextlib, io, json, math, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ve as V

N = iter(range(1, 10 ** 6))


def bb(P): return {"min": [min(p[0] for p in P), min(p[1] for p in P), 0], "max": [max(p[0] for p in P), max(p[1] for p in P), 0]}
def dt(t, l, P, **k): return {"type": t, "handle": f"{next(N):X}", "layer": l, "bbox": bb(P), **k}
def line(l, a, b): return dt("Line", l, [a, b], start=[*a, 0], end=[*b, 0], length=math.dist(a, b))
def khoi(l, p, b="DP"): return dt("BlockReference", l, [p], blockName=b, position=[*p, 0], rotation=0)
def poly(l, P): return dt("Polyline", l, P, vertices=P, closed=True, length=sum(math.dist(a, b) for a, b in zip(P, P[1:] + P[:1])))
def chu(l, p, t, r=1000): return dt("DBText", l, [p, (p[0] + r, p[1] + 250)], text=t, position=[*p, 0], height=250)
def xuat(E): return {"units": {"insUnits": "Millimeters"}, "spaces": [{"name": "*Paper_Space", "entities": []}, {"name": "*Model_Space", "entities": E}]}


PHONG = [[0, 0], [12000, 0], [12000, 8000], [0, 8000]]
CHU_L = [[0, 0], [12000, 0], [12000, 4000], [4000, 4000], [4000, 12000], [0, 12000]]
PC = {"khu": {"T1": [0, 0, 12000, 8000]},
      "viec": {"SPK": {"agent": "pccc-ve-sprinkler", "lop": ["PC-SPK-*"], "khu": ["T1"]}},
      "luat": {"noi": [{"thiet_bi": "PC-SPK-DAU", "ong": ["PC-SPK-ONG"], "sai_so": 10}],
               "lien_thong": [{"ong": ["PC-SPK-ONG"], "nguon": "PC-SPK-VAN", "sai_so": 10}]}}


class T(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.g = t.name
        self.nen0 = [poly("A-ROOM", PHONG), poly("A-COL", [[5000, 3000], [5500, 3000], [5500, 3500], [5000, 3500]]), chu("A-TEXT", (1000, 1000), "KHO")]
        self.tot = [khoi("PC-SPK-VAN", (0, 4000), "VAN"), line("PC-SPK-ONG", (0, 4000), (10000, 4000)),
                    line("PC-SPK-ONG", (4000, 4000), (4000, 6000)), khoi("PC-SPK-DAU", (4000, 6000)), khoi("PC-SPK-DAU", (8000, 4000))]

    def tep(self, f, o):
        p = os.path.join(self.g, f)
        with open(p, "w", encoding="utf-8") as h: json.dump(o, h)
        return p

    def r(self, *a):
        b = io.StringIO()
        with contextlib.redirect_stdout(b): m = V.main([str(x) for x in a])
        return m, b.getvalue()

    def k(self, them=(), bo=(), pc=PC, nen=None, truoc=None):
        truoc = self.nen0 if truoc is None else truoc
        return V.kiem([e for e in self.nen0 + self.tot if e not in bo] + list(them), truoc, pc, nen)

    def lam_nen(self, d=PHONG, *a):
        n = os.path.join(self.g, "nen.json")
        E = [poly("A-ROOM", d)] + self.nen0[1:]
        return n, self.r("nen", self.tep("x.json", xuat(E)), "--ra", n, "--lop-phong", "a-room", "--lop-cot", "A-COL*", *a)

    # --- nền
    def test_nen(self):
        n, (m, _) = self.lam_nen(); o = V.doc(n)
        self.assertEqual((m, o["phong"][0]["chu"], o["phong"][0]["dien_tich"], len(o["vat_can"])), (0, ["KHO"], 96e6, 1))

    def test_nen_vi_tri_xref(self):
        n, _ = self.lam_nen(PHONG, "--dich", "100,200", "--xoay", "90", "--ti-le", "2")
        self.assertEqual(V.doc(n)["phong"][0]["dinh"][1], [100, 24200])

    def test_nen_khong_co_phong_thi_noi_ra(self):
        _, s = self.r("nen", self.tep("x.json", xuat(self.nen0)), "--ra", os.path.join(self.g, "n"), "--lop-phong", "SAI")
        self.assertIn("CẢNH BÁO", s); self.assertIn("A-ROOM (1)", s)

    def test_nen_bao_xref(self):
        _, s = self.r("nen", self.tep("x.json", {**xuat(self.nen0), "xrefs": [{"name": "KT-T1"}]}), "--ra", os.path.join(self.g, "n"))
        self.assertIn("KT-T1", s)

    # --- rải
    def test_luoi_khong_vuot_nhip_va_tuong(self):
        for L, B, s, w in ((12000, 8000, 4000, 2000), (12001, 8000, 4000, 2000), (900, 700, 4000, 2000), (12000, 8000, 4000, 1500)):
            h, a, b = V.luoi([[0, 0], [L, 0], [L, B], [0, B]], s, w)
            self.assertTrue(max(a, b) <= s and max(a, b) / 2 <= w and sum(map(len, h)), (L, B, s, w))

    def test_luoi_dien_tich_toi_da(self):
        _, a, b = V.luoi(PHONG, 4000, 2000, 9e6); self.assertLessEqual(a * b, 9e6)

    def test_rai_ra_lo_lenh(self):
        n, _ = self.lam_nen(); f = os.path.join(self.g, "l.json")
        m, s = self.r("rai", n, "--phong", "P001", "--s-max", 4000, "--tuong-max", 2000, "--khoi", "DP", "--lop", "PC-SPK-DAU", "--lop-nhanh", "PC-SPK-ONG", "--lo", 4, "--ra", f)
        L = V.doc(f)["lo"]; tat = [e for l in L for e in l]
        self.assertEqual((m, len([e for e in tat if e["type"] == "insert"]), len([e for e in tat if e["type"] == "line"]), max(map(len, L))), (0, 6, 4, 4), s)

    def test_rai_bao_vat_can(self):
        n, _ = self.lam_nen()
        m, s = self.r("rai", n, "--phong", "P001", "--s-max", 4000, "--tuong-max", 2000, "--cach-vat-can", 2000)
        self.assertEqual(m, 1); self.assertIn("vật cản", s)

    def test_rai_phong_chu_L(self):
        """Điểm chỉ nằm trong phòng, và hở vùng phủ thì phải báo."""
        n, _ = self.lam_nen(CHU_L); f = os.path.join(self.g, "l.json")
        self.r("rai", n, "--phong", "P001", "--s-max", 5000, "--tuong-max", 2500, "--ra", f)
        self.assertTrue(all(V.trong(p, CHU_L) for p in V.doc(f)["diem"]))
        xa, _ = V.ho_phu(CHU_L, V.doc(f)["diem"], 5000 / 2 ** .5)
        self.assertEqual(xa > 5000 / 2 ** .5 * 1.001, any("hở" in t for t in V.doc(f)["loi"]))
        self.assertGreater(V.ho_phu(CHU_L, [[2000, 2000]], 3500)[0], 9000)

    def test_nhanh_khong_xuyen_tuong(self):
        U = [[0, 0], [12000, 0], [12000, 8000], [8000, 8000], [8000, 4000], [4000, 4000], [4000, 8000], [0, 8000]]
        n, _ = self.lam_nen(U); f = os.path.join(self.g, "l.json")
        m, s = self.r("rai", n, "--phong", "P001", "--s-max", 4000, "--tuong-max", 2000, "--lop-nhanh", "O", "--ra", f)
        self.assertIn("xuyên tường", s); self.assertEqual(sum(map(len, V.doc(f)["lo"])), 2)

    def test_nhanh_khong_xuyen_cot(self):
        n, _ = self.lam_nen(); a = ("rai", n, "--phong", "P001", "--s-max", 3000, "--tuong-max", 1500, "--lop-nhanh", "O")
        self.nen0[1]["vertices"] = [[5800, 3800], [6200, 3800], [6200, 4200], [5800, 4200]]; self.lam_nen()
        self.assertIn("xuyên vật cản", self.r(*a)[1]); self.assertEqual(self.r(*a, "--goc", 90)[0], 0)

    # --- kiểm
    def test_ban_ve_tot(self): self.assertEqual(self.k(), ([], []))

    def co(self, chuoi, **k):
        loi, _ = self.k(**k); self.assertTrue(any(chuoi in t for t in loi), loi)

    def test_sua_nen(self):
        doi = [{**self.nen0[0], "color": "1"}] + self.nen0[1:]
        self.co("bị đổi", truoc=doi)
        self.co("mất", bo=[self.nen0[1]])

    def test_sai_lop(self): self.co("ngoài các lớp", them=[line("0", (1, 1), (2, 2))])
    def test_sai_khu(self): self.co("ngoài khu", them=[khoi("PC-SPK-DAU", (99999, 0))])
    def test_mot_he_nhieu_khu(self):
        """Hai agent cùng lớp, khác tầng."""
        pc = json.loads(json.dumps(PC)); pc["khu"]["T2"] = [20000, 0, 32000, 8000]
        pc["viec"]["SPK-T2"] = {"lop": ["PC-SPK-*"], "khu": ["T2"]}
        self.assertIn("SPK-T2", " ".join(self.k(pc=pc)[1]))
        self.assertFalse([t for t in self.k([khoi("PC-SPK-DAU", (25000, 100))], pc=pc)[0] if "khu" in t])
        self.co("ngoài khu", them=[khoi("PC-SPK-DAU", (15000, 0))], pc=pc)

    def test_chi_viec_cua_dot(self):
        pc = json.loads(json.dumps(PC)); pc["viec"]["DEN"] = {"lop": ["PC-DEN"]}
        E = self.nen0 + self.tot
        self.assertEqual(V.kiem(E, self.nen0, pc, None, ["SPK"]), ([], []))
        self.assertEqual(len([t for t in V.kiem(E, self.nen0, pc, None, ["DEN"])[0] if "ngoài các lớp" in t]), 5)

    def test_trung(self): self.co("trùng", them=[khoi("PC-SPK-DAU", (4000, 6000))])
    def test_trung_dao_chieu(self): self.co("trùng", them=[line("PC-SPK-ONG", (10000, 4000), (0, 4000))])
    def test_thieu_ong(self): self.co("chưa có ống", them=[khoi("PC-SPK-DAU", (2000, 2000))])
    def test_ong_roi(self): self.co("không liền về", them=[line("PC-SPK-ONG", (1000, 1000), (3000, 1000))])

    def test_cat_ngang_khong_phai_noi(self):
        """Hai ống chỉ cắt nhau ở giữa thì không coi là nối."""
        self.co("không liền về", them=[line("PC-SPK-ONG", (6000, 2000), (6000, 6000))])

    def test_van_giua_ong_la_cho_noi(self):
        pc = json.loads(json.dumps(PC)); pc["luat"]["lien_thong"][0].update(sai_so=150, qua=["PC-SPK-VC"])
        them = [line("PC-SPK-ONG", (10200, 4000), (11000, 4000)), khoi("PC-SPK-VC", (10100, 4000), "VC")]
        self.assertEqual(self.k(them, pc=pc)[0], [])

    def test_khoang_cach(self):
        pc = json.loads(json.dumps(PC)); pc["luat"]["cach"] = [{"a": "PC-SPK-DAU", "b": "PC-DEN", "min": 500}]
        pc["viec"]["DEN"] = {"lop": ["PC-DEN"]}
        self.co("cách 300 < 500", them=[khoi("PC-DEN", (4300, 6000))], pc=pc)
        self.assertEqual(self.k([khoi("PC-DEN", (4600, 6000))], pc=pc)[0], [])

    def test_luat_trong_thi_khai_chua_kiem(self):
        pc = json.loads(json.dumps(PC)); pc["luat"]["cach"] = [{"a": "PC-SPK-DAU", "b": "PC-DEN", "min": None}]
        self.assertEqual(self.k(pc=pc), ([], ["khoảng cách PC-SPK-DAU - PC-DEN: chưa có min"]))

    def test_trong_cot(self):
        pc = json.loads(json.dumps(PC)); pc["luat"] = {"khong_nam_trong": [{"thiet_bi": "PC-SPK-DAU"}]}
        nen = {"vat_can": [{"dinh": [[3900, 5900], [4100, 5900], [4100, 6100], [3900, 6100]]}]}
        self.co("nằm trong cột", pc=pc, nen=nen)
        self.assertTrue(self.k(pc=pc)[1])

    def test_chu_de(self): self.co("chữ đè", them=[chu("PC-SPK-CHU", (1200, 1100), "DN25")])

    def test_lenh_kiem_ma_thoat(self):
        t, p = self.tep("t.json", xuat(self.nen0)), self.tep("p.json", PC)
        for E, m in ((self.nen0 + self.tot, 0), (self.nen0 + self.tot + [line("0", (1, 1), (2, 2))], 1), (self.nen0, 2)):
            self.assertEqual(self.r("kiem", self.tep("x.json", xuat(E)), "--phan-cong", p, "--truoc", t)[0], m)

    def test_dem_va_moi(self):
        t, x = self.tep("t.json", xuat(self.nen0)), self.tep("x.json", xuat(self.nen0 + self.tot))
        s = self.r("dem", x, "--lop", "PC-*")[1]
        self.assertIn("PC-SPK-DAU\tDP\t2", s); self.assertIn("PC-SPK-ONG\tchiều dài\t12000", s)
        self.assertEqual(self.r("moi", x, "--truoc", t, "--lop", "PC-SPK-DAU")[1].strip(), ",".join(e["handle"] for e in self.tot[3:]))

    def test_nhieu_doi_tuong(self):
        """Bản vẽ lớn vẫn chạy nhanh."""
        E = []
        for i in range(60):
            y = 10 * i + 10000
            E += [line("PC-SPK-ONG", (0, y * 10), (300000, y * 10)), line("PC-SPK-ONG", (0, 4000), (0, y * 10))]
            E += [khoi("PC-SPK-DAU", (3000 * j, y * 10)) for j in range(100)]
        pc = {**PC, "khu": {"T1": [0, 0, 1e6, 1e6]}}
        self.assertEqual([t for t in self.k(E, pc=pc)[0] if "trùng" not in t], [])


if __name__ == "__main__":
    unittest.main()
