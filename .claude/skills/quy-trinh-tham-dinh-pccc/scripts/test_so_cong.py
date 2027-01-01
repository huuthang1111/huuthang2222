"""python -m unittest discover -s <thư mục này>"""
import contextlib, io, os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import so_cong as S


class T(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.g = os.path.join(t.name, "HỒ SƠ có dấu"); os.mkdir(self.g); self.viet("a.txt", "1")

    def viet(self, f, s):
        with open(os.path.join(self.g, f), "w", encoding="utf-8") as h: h.write(s)

    def r(self, lenh, *a):
        b = io.StringIO()
        with contextlib.redirect_stdout(b): m = S.main([lenh, "--goc", self.g, *a])
        return m, b.getvalue()

    def soat(self, *them):
        for a in S.SOAT:
            self.r("bat-dau", "--ai", a); self.r("xong", "--ai", a, "--pham-vi", "tất cả", *them)

    def loi(self, muc="SUA"):
        return self.r("them", "--ai", S.SOAT[1], "--muc", muc, "--vi-tri", "tờ 1", "--noi-dung", "sai số")[1].strip()

    def test_chua_soat_thi_dong(self): self.assertEqual(self.r("cong")[0], 1)

    def test_soat_du_thi_mo(self): self.soat(); self.assertEqual(self.r("cong")[0], 0)

    def test_thieu_mot_agent(self):
        a = S.SOAT[0]; self.r("bat-dau", "--ai", a); self.r("xong", "--ai", a, "--pham-vi", "x")
        self.assertEqual(self.r("cong")[0], 1)

    def test_chuyen_nganh_da_bat_dau_thi_phai_xong(self):
        self.soat(); a = S.CHUYEN_NGANH[1]
        self.r("bat-dau", "--ai", a); self.assertEqual(self.r("cong")[0], 1)
        self.r("xong", "--ai", a, "--pham-vi", "nước"); self.assertEqual(self.r("cong")[0], 0)

    def test_sua_file_sau_soat(self):
        self.soat(); self.viet("a.txt", "2"); m, o = self.r("cong")
        self.assertEqual(m, 1); self.assertIn("a.txt", o)

    def test_them_xoa_file_sau_soat(self):
        self.soat(); self.viet("b.txt", ""); self.assertEqual(self.r("cong")[0], 1)
        os.remove(os.path.join(self.g, "b.txt")); self.assertEqual(self.r("cong")[0], 0)
        os.remove(os.path.join(self.g, "a.txt")); self.assertEqual(self.r("cong")[0], 1)

    def test_ho_so_rong(self):
        os.remove(os.path.join(self.g, "a.txt")); self.soat(); self.assertEqual(self.r("cong")[0], 1)

    def test_doi_trong_luc_soat(self):
        self.r("bat-dau", "--ai", S.SOAT[0]); self.viet("a.txt", "2")
        with self.assertRaises(SystemExit): self.r("xong", "--ai", S.SOAT[0], "--pham-vi", "x")

    def test_vong_loi(self):
        self.soat(); m = self.loi(); self.assertEqual(self.r("cong")[0], 1)
        with self.assertRaises(SystemExit): self.r("dong", "--ai", S.SOAT[1], "--ma", m, "--cach", "x")
        self.r("sua", "--ai", "pccc-ban-ve", "--ma", m, "--cach", "x"); self.assertEqual(self.r("cong")[0], 1)
        with self.assertRaises(SystemExit): self.r("dong", "--ai", "pccc-ban-ve", "--ma", m, "--cach", "x")
        self.r("dong", "--ai", S.SOAT[1], "--ma", m, "--cach", "x"); self.assertEqual(self.r("cong")[0], 0)
        self.r("mo-lai", "--ai", S.SOAT[2], "--ma", m, "--cach", "x"); self.assertEqual(self.r("cong")[0], 1)

    def test_tu_sua_tu_dong(self):
        m = self.loi(); self.r("sua", "--ai", S.SOAT[1], "--ma", m, "--cach", "x")
        with self.assertRaises(SystemExit): self.r("dong", "--ai", S.SOAT[1], "--ma", m, "--cach", "x")

    def test_hoi_chan_goi_y_khong_chan(self):
        self.soat(); self.loi("GOIY"); self.assertEqual(self.r("cong")[0], 0)
        m = self.loi("HOI"); self.assertEqual(self.r("cong")[0], 1)
        self.r("chap-nhan", "--ma", m, "--cach", "giữ nguyên"); k, o = self.r("cong")
        self.assertEqual(k, 0); self.assertIn("giữ nguyên", o)

    def test_chua_kiem_cho_nguoi_dung_quyet(self):
        self.soat(); a = S.SOAT[1]
        self.r("bat-dau", "--ai", a); self.r("xong", "--ai", a, "--pham-vi", "x", "--chua-kiem", "bảng nhúng")
        self.assertEqual(self.r("cong")[0], 1)
        self.r("chap-nhan", "--ma", "L001", "--cach", "đồng ý"); self.assertEqual(self.r("cong")[0], 0)

    def test_chua_kiem_lap_lai_khong_mo_muc_moi(self):
        self.soat("--chua-kiem", "bảng nhúng"); self.soat("--chua-kiem", "bảng nhúng, xref")
        ds = S.doc(self.g)["loi"]; self.assertEqual(len(ds), len(S.SOAT)); self.assertIn("xref", ds[0]["noi_dung"])

    def test_gop_vao_muc_da_sua_van_cam_tu_dong(self):
        a, b = self.loi(), self.loi()
        self.r("sua", "--ai", S.SOAT[1], "--ma", a, "--cach", "x"); self.r("sua", "--ai", "y", "--ma", b, "--cach", "x")
        self.r("trung", "--ai", S.SOAT[2], "--ma", b, "--voi", a)
        with self.assertRaises(SystemExit): self.r("dong", "--ai", S.SOAT[1], "--ma", a, "--cach", "x")
        self.r("dong", "--ai", S.SOAT[2], "--ma", a, "--cach", "x")

    def test_rut(self):
        self.soat(); m = self.loi()
        with self.assertRaises(SystemExit): self.r("rut", "--ai", S.SOAT[2], "--ma", m, "--cach", "x")
        self.r("rut", "--ai", S.SOAT[1], "--ma", m, "--cach", "nhầm"); self.assertEqual(self.r("cong")[0], 0)

    def test_trung_giu_muc_nang_va_van_chan(self):
        self.soat(); a, b = self.loi("GOIY"), self.loi("CHAN")
        self.r("trung", "--ai", S.SOAT[1], "--ma", b, "--voi", a); m, o = self.r("cong")
        self.assertEqual(m, 1); self.assertIn("L001 [CHAN]", o)
        with self.assertRaises(SystemExit): self.r("rut", "--ai", S.SOAT[1], "--ma", a, "--cach", "x")
        with self.assertRaises(SystemExit): self.r("trung", "--ai", S.SOAT[1], "--ma", a, "--voi", b)

    def test_khong_gop_vao_muc_da_dong_hoac_da_sua(self):
        a, b = self.loi(), self.loi(); self.r("sua", "--ai", "x", "--ma", a, "--cach", "x")
        with self.assertRaises(SystemExit): self.r("trung", "--ai", S.SOAT[1], "--ma", b, "--voi", a)
        self.r("dong", "--ai", S.SOAT[1], "--ma", a, "--cach", "x")
        with self.assertRaises(SystemExit): self.r("trung", "--ai", S.SOAT[1], "--ma", b, "--voi", a)

    def test_them_nhieu_sai_thi_khong_ghi_gi(self):
        import json
        f = os.path.join(self.g, "..", "ds.json"); tot = {"muc": "SUA", "vi_tri": "a", "noi_dung": "b"}
        for ds, n in (([tot, {"muc": "X"}], 0), ([tot, tot], 2)):
            with open(f, "w", encoding="utf-8") as h: json.dump(ds, h)
            if n: self.r("them-nhieu", "--ai", "x", "--tep", f)
            else:
                with self.assertRaises(SystemExit): self.r("them-nhieu", "--ai", "x", "--tep", f)
            self.assertEqual(len(S.doc(self.g)["loi"]), n)

    def test_song_song_khong_mat_loi(self):
        P = [subprocess.Popen([sys.executable, S.__file__, "them", "--goc", self.g, "--ai", "x", "--muc", "SUA",
             "--vi-tri", str(i), "--noi-dung", "n"], stdout=subprocess.DEVNULL) for i in range(20)]
        self.assertEqual([p.wait() for p in P], [0] * 20)
        self.assertEqual({x["ma"] for x in S.doc(self.g)["loi"]}, {f"L{i:03d}" for i in range(1, 21)})


if __name__ == "__main__": unittest.main()
