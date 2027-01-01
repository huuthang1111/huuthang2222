"""Kiểm bộ agent: tên khớp file, agent được nhắc tới phải có, trị số chưa mở bản gốc không được ghi là đã đối chiếu."""
import glob, json, os, re, unittest

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 4))
AGENT = {os.path.basename(f)[:-3]: f for f in glob.glob(os.path.join(GOC, ".claude", "agents", "*.md"))}


def doc(f):
    with open(f, encoding="utf-8") as h: return h.read()


class T(unittest.TestCase):
    def test_ten_khop_file(self):
        for t, f in AGENT.items():
            self.assertEqual(re.search(r"^name: (.+)$", doc(f), re.M).group(1).strip(), t)

    def test_agent_duoc_nhac_deu_co(self):
        F = list(AGENT.values()) + [os.path.join(GOC, "README.md")] + glob.glob(os.path.join(GOC, ".claude", "skills", "**", "*.*"), recursive=True)
        for f in F:
            if f.endswith((".md", ".json")):
                for t in re.findall(r"`(pccc-[a-z-]+[a-z])`|\"agent\": \"(pccc-[a-z-]+)\"", doc(f)):
                    self.assertIn(t[0] or t[1], AGENT, f)

    def test_tri_so(self):
        p = os.path.join(GOC, ".claude", "skills", "quy-trinh-tham-dinh-pccc", "references", "tri-so-tieu-chuan.json")
        for ma, m in json.loads(doc(p)).items():
            if ma.startswith("_"): continue
            self.assertIn(m["trang_thai"], ("da_doi_chieu", "thu_cap", "chua_co"), ma)
            self.assertEqual(m["gia_tri"] is None, m["trang_thai"] == "chua_co", ma)
            if m["trang_thai"] == "da_doi_chieu":
                self.assertTrue(all(m.get("doi_chieu", {}).get(k) for k in ("ngay", "trang", "trich")), ma)


if __name__ == "__main__": unittest.main()
