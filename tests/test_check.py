"""Run with: python3 -m unittest discover -s tests"""
import subprocess, sys, tempfile, unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "skills" / "no-ai-tells" / "scripts" / "check.py"


def run(content, name="t.md"):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / name
        p.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        r = subprocess.run([sys.executable, str(CHECK), str(p)], capture_output=True, text=True, encoding="utf-8")
        body = r.stdout.split("Read for what a script can't catch:")[0]
        return r.returncode, body.replace(str(p), name), r.stderr


class Check(unittest.TestCase):
    def assertFinds(self, text, pattern, name="t.md"):
        self.assertIn(f"[{pattern}]", run(text, name)[1])

    def assertClean(self, text, name="t.md"):
        self.assertIn("No matches", run(text, name)[1])

    def test_html_line_numbers_match_the_file(self):
        out = run('<style>\na{}\nb{}\n</style>\n<!-- x\ny -->\n<div\n class="x">효과적으로</div>\n', "t.html")[1]
        self.assertIn("t.html:8: [stock phrase (ko)]", out)

    def test_file_that_cannot_be_read_is_not_reported_clean(self):
        for content in (b"PK\x03\x04\x00\x00", b"%PDF-1.7\n"):
            code, out, err = run(content, "t.docx")
            self.assertEqual((code, out), (1, ""))
            self.assertIn("not checked", err)
        r = subprocess.run([sys.executable, str(CHECK), "/nonexistent.md"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("Traceback", r.stderr)

    def test_other_encodings(self):
        for enc in ("cp949", "utf-16", "utf-8-sig"):
            self.assertFinds("이를 통해 성과를 냈다.".encode(enc), "translationese (ko)", "t.txt")

    def test_curly_apostrophes_match_like_straight_ones(self):
        for text in ("It’s not talent, it’s luck.", "This isn't a tool. It's a mindset.", "This isn’t a tool. It’s a mindset."):
            self.assertFinds(text, "negative contrast (en)")
        self.assertFinds("It’s important to note this.", "hedge")

    def test_sentence_openers_anywhere_in_a_line(self):
        for text in ("We grew. Moreover, sales rose.", "- Overall, fine.", "Additionally, x."):
            self.assertFinds(text, "connector (en)")
        for text in ("- 그래서 일정을 미룸", "> 그런데 비용이 늘었다.", "1. 근데 늦음", "끝났다. 그래서 쉰다."):
            self.assertFinds(text, "spoken register (ko)")
        self.assertFinds("<p>그래서 늦었다.</p>", "spoken register (ko)", "t.html")

