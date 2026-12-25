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

