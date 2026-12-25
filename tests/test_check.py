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

    def test_location_is_not_translationese(self):
        self.assertClean("설정 파일은 폴더에 있어야 하고, 집에 있어도 접속됩니다.")
        self.assertFinds("운영에 있어서 비용이 문제다.", "translationese (ko)")
        self.assertFinds("운영에 있어 비용이 문제다.", "translationese (ko)")

    def test_dates_and_decimals_are_not_labels(self):
        self.assertClean("매출은 기준 2026-10-02 환율로 계산했고 기준 2.5점 이상만 남겼다.")
        self.assertFinds("먼저 원인 2를 고쳤다.", "label never introduced")
        self.assertClean("원인 2: 라벨 오류\n먼저 원인 2를 고쳤다.")

    def test_one_symbol_is_counted_once(self):
        self.assertIn("\n3 matches", run("✅ 완료 ★ 중요 ➜ 다음")[1])
        self.assertFinds("🚀 출시", "emoji")

    def test_markdown_code_is_skipped(self):
        self.assertClean("Run `git checkout -- a.txt`.\n\n```bash\ngit checkout -- a.txt  # a → b\n```\n")
        self.assertClean("- 원인 1: `teacher` 라벨\n\n원인 1을 고침\n")
        out = run("```\na → b\n```\n끝 → 시작\n")[1]
        self.assertIn("t.md:4: [arrow]", out)
        self.assertIn("\n1 matches", out)

    def test_ordinary_sentences_are_clean(self):
        for text in ("흔한 도구가 아니라서 부품이 드물다.", "주말이 아니라면 문을 연다.", "이 길을 열심히 걸었다.",
                     "사람 손상 여부는 모른다.", "The office isn't far and it's open late."):
            self.assertClean(text)
        self.assertFinds("도구가 아니라 습관이다.", "negative contrast (ko)")
        self.assertFinds("새로운 길을 열었다.", "figurative idiom (ko)")
        self.assertFinds("사람 손을 거친다.", "informal wording (ko)")

    def test_english_phrases_listed_in_skill_md(self):
        for text in ("It serves as a hub.", "It stands as proof.", "The app boasts speed.", "It plays a vital role."):
            self.assertFinds(text, "stock phrase (en)")
        self.assertFinds("In summary, it works.", "connector (en)")

    def test_korean_variants(self):
        self.assertFinds("단순한 도구가 아닌 동반자입니다.", "negative contrast (ko)")
        self.assertFinds("이를 통하여 비용을 줄였다.", "translationese (ko)")
        self.assertClean("비가 아닌 한 진행한다. 문제가 아닌 이상 넘어간다. 오류가 아닌지 본다.")
        self.assertClean("본인이 아닌 경우 위임장을 낸다. 문제가 아닌 듯하다. 잘못이 아닌 것 같다.")

    def test_fence_in_a_list_does_not_hide_the_prose_after_it(self):
        out = run("- ```bash\n  a → b\n  ```\n\n끝 → 시작\n\n```bash\nc → d\n```\n")[1]
        self.assertIn("t.md:5: [arrow]", out)
        self.assertIn("\n1 matches", out)
