"""Run with: python3 -m unittest discover -s tests"""
import re, subprocess, sys, tempfile, time, unittest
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

    def test_korean_conjugated_verbs_are_caught(self):
        for text in ("그렇게 되어진다.", "잘 보여진다.", "핵심으로 여겨진다.",
                     "그렇게 되어집니다.", "오류가 보여졌다.", "잘못 되어진 설정이다.", "핵심으로 여겨짐.",
                     "효과가 큰 것으로 보입니다.", "비용이 줄어든 것으로 보임.", "원인이 다른 것으로 보였다.",
                     "오류가 큰 것으로 보이는 구간이다.", "문제가 없는 것으로 보일 수 있다."):
            self.assertFinds(text, "translationese (ko)")
        self.assertIn("\n1 matches", run("원인이 있는 것으로 보여집니다.")[1])
        for text in ("A를 아는 것과 B를 아는 것은 다릅니다.", "이론을 아는 것과 쓰는 것은 다름.",
                     "보는 것과 하는 것은 다를 수 있다.", "보는 것과 직접 하는 것은 달랐다."):
            self.assertFinds(text, "X and Y are different (ko)")
        for text in ("두 모델이 같이 틀립니다.", "두 모델이 같이 틀림.", "정확도를 잽니다.", "정확도를 재는 과정이다.",
                     "정확도를 재야 한다.", "정확도를 재어 본다.", "정확도를 재지 않는다."):
            self.assertFinds(text, "informal wording (ko)")
        for text in ("한쪽으로 틀립니다.", "한쪽으로 틀렸다.", "새로운 길을 연다.", "새로운 길을 엽니다.",
                     "새로운 길을 여는 기술이다.", '"새로운 길을 연" 기술이다.',
                     "새 장을 연다.", "새 장을 엽니다.", "새 장을 연(2025) 논문이다."):
            self.assertFinds(text, "figurative idiom (ko)")
        for text in ("오류가 학습됨.", "오류가 학습돼서 남는다."):
            self.assertFinds(text, "inanimate passive (ko)")
        for text in ("이것으로 보여준다.", "그것으로 보여 주었다.", "그렇게 된다. 잘 보인다.",
                     "이것으로 보여드리겠습니다.", "그것으로 보여 드립니다.", "미리 준비한 것으로 보여드리겠습니다.",
                     "이것으로 보여 달라고 했다.", "미리 준비한 것으로 보여 달라고 했다.",
                     "이것으로 보이스피싱을 막는다.", "이것으로 보일러를 제어한다.", "새것으로 보일러를 교체했다.",
                     "좋은 것으로 보일러를 교체했다.", "그가 이것으로 보인 태도는 인상적이었다.",
                     "코드를 읽는 것과 테스트를 쓰는 것이 다른 팀의 업무를 줄인다.",
                     "문서를 작성하는 것과 리뷰를 하는 것은 다른 사람에게 도움이 된다.",
                     "정확도를 재현했다. 정확도를 재평가했다.", "두 길을 연결했다. 길을 연장했다.",
                     "물길을 연다.", "숨길을 여는 응급 처치다.",
                     "이 길을 연 100만 명이 이용한다.", "그 길을 연 2회 보수한다."):
            self.assertClean(text)

    def test_markdown_link_urls_are_skipped(self):
        url = "https://example.com/how-we-leverage--robust\u2013tools"
        for text in (f"[guide]({url})", f'[guide]({url} "Guide")', f"[guide](<{url}>)", f"[1]: <{url}>",
                     f"[1]: {url}", f'[1]: {url} "Guide"', "![chart](img/landscape.png)",
                     "[wiki](https://en.wikipedia.org/wiki/Realm_(band))", "[top](#crucial)"):
            self.assertClean(text + "\n")

    def test_text_around_a_link_url_is_still_checked(self):  # passes without the URL skipping too
        for text in ("[a robust guide](https://example.com)", '[guide](https://example.com "A robust guide")',
                     "[1]: https://example.com \"A robust guide\"", "[^1]: robust.", "[Note]: robust.",
                     "[guide](a robust one)", "See https://example.com, a robust one.", "<https://example.com/robust>"):
            self.assertFinds(text, "stock phrase (en)")
        self.assertFinds("[guide](https://example.com)를 통해 배웠다.", "translationese (ko)")

    def test_unclosed_fence_in_a_quote_ends_with_the_quote(self):
        out = run("> ```\n> a \u2192 b\n\nc \u2192 d\n")[1]
        self.assertIn("t.md:4: [arrow]", out)
        self.assertIn("\n1 matches", out)
        self.assertFinds("> > ~~~\n> > x\n> a robust one\n", "stock phrase (en)")
        out = run("> ```\n> x\n```\na \u2192 b\n```\n")[1]
        self.assertIn("No matches", out)

    def test_quoted_fence_line_does_not_close_an_unquoted_fence(self):
        self.assertClean("```\n> ```\n> ```\na \u2192 b\n")
        out = run("```\n> ```\nx\n```\nc \u2192 d\n")[1]
        self.assertIn("t.md:5: [arrow]", out)

    def test_long_reference_destination_is_fast(self):
        start = time.monotonic()
        self.assertClean("[i]: " + "/" * 50000 + " x\n")
        self.assertLess(time.monotonic() - start, 10)

    def assertLines(self, text, *numbers):
        """The lines where "robust" is reported, out of all the lines that have it."""
        out = run(text)[1]
        found = [int(n) for n in re.findall(r"t\.md:(\d+): \[stock phrase \(en\)\]", out)]
        self.assertEqual(found, list(numbers), f"{text!r}\n{out}")

    def test_unclosed_fence_in_a_list_ends_with_the_list_item(self):
        self.assertLines("- ```\n  robust\n\nrobust\n", 4)
        self.assertLines("1. item\n\n   ```\n   robust\nrobust\n", 5)
        self.assertLines("- ```\n  robust\n- robust\n", 3)
        self.assertLines("- a\n  - ~~~\n    robust\n  robust\n", 4)
        self.assertLines("> - ```\n>   robust\n> robust\n", 3)
        # The fence lines after it open and close a fence of their own.
        self.assertLines("- ```\n  x\n\n> ```\n> robust\n> ```\n\nrobust\n", 8)
        self.assertLines("- ```\n  x\n```\nrobust\n```\nrobust\n", 6)

    def test_closed_fence_in_a_list_is_code(self):
        self.assertLines("- a\n\n  ```\n  robust\n\n  robust\n  ```\n\n  robust\n", 9)
        self.assertLines("10. ```\n    robust\n    ```\nrobust\n", 4)

    def test_indented_code_block_is_skipped(self):
        self.assertLines("x\n\n    robust\n\n    robust\nrobust\n", 6)
        self.assertLines("# t\n    robust\n")
        self.assertLines("\trobust\n")
        self.assertLines("- a\n\n      robust\n\n  robust\n", 5)
        self.assertLines("> a\n>\n>     robust\n")
        self.assertLines(">     robust\n")
        self.assertLines("-\n\n    robust\n")
        # An indented line of backticks is code, not the start of a fence.
        self.assertLines("x\n\n    ```\nrobust\n", 4)

    def test_indented_prose_is_still_checked(self):
        self.assertLines("a\n    robust\n", 2)
        self.assertLines("- a\n\n    robust\n\n  robust\n", 3, 5)
        self.assertLines("1. a\n\n   robust\n", 3)
        self.assertLines("- a\n    - b\n\n        robust\n    - robust\n", 4, 5)
        self.assertLines("-\ta\n\n\trobust\n", 3)
        self.assertLines("- a\nb\n    robust\n", 3)
        self.assertLines("> a\n    robust\n", 2)
        self.assertLines("- > a\n\n  robust\n", 3)
        self.assertLines("a\n2) b\n    robust\n", 3)
        self.assertLines("| h |\n|---|\n    robust\n", 3)

    def test_indented_text_in_extensions_and_html_is_still_checked(self):
        for head in ("[^1]: a", "Term\n: a", '!!! note', '??? note "t"', '=== "Tab"', "<!--", "<pre>"):
            self.assertFinds(f"{head}\n\n    a robust one\n", "stock phrase (en)")
        self.assertFinds("---\nd: |\n\n    a robust one\n---\n", "stock phrase (en)")
        self.assertLines("<!--\n```\n-->\nrobust\n", 4)
        self.assertLines("<!--\n-->\n===\n    - robust\n", 4)

    def test_table_delimiter_row_is_not_a_dash(self):
        self.assertClean("| a | b |\n| -- | :--: |\n| 1 | 2 |\n")
        self.assertClean("- a\n\n  a | b\n  -- | --\n")
        self.assertClean("> | a |\n> | -- |\n")

    def test_table_cells_are_still_checked(self):
        for text in ("| h |\n|---|\n| -- |\n", "| h |\n| -- |\n| -- |\n", "| -- |\n", "a\n\n| -- |\n", "| a | b |\n| -- |\n"):
            self.assertFinds(text, "dash")
        self.assertLines("| robust |\n| -- |\n| robust |\n", 1, 3)

    def test_prose_endings_in_lists_are_still_caught(self):
        for text in ("- 확인했다\n", "a\n    - 확인했다\n", "- a\n    - 확인했다\n", "- a\n\n    - 확인했다\n"):
            self.assertFinds(text, "prose ending in list (ko)")

    def test_many_nested_markers_are_fast(self):
        start = time.monotonic()
        run("- " * 50000 + "x\n" + " " * 100000 + "y\n" + ">" * 100000 + "\n")
        run(("- " * 49 + "x\n" + " " * 98 + "y\n") * 2000)
        self.assertLess(time.monotonic() - start, 10)

    def test_table_code_runs_on_python_3_8(self):
        self.assertNotRegex(CHECK.read_text(encoding="utf-8"), r"\.remove(prefix|suffix)\(")  # added in 3.9
        self.assertFinds("| a | b |\n|---|---|\n| robust | c |\n", "stock phrase (en)")

    def test_list_item_under_a_table_like_line_is_not_a_delimiter_row(self):
        for text in ("a | b\n- | -- |\n", "a | b\n   -\t| -- |\n", "a | b\n    - | -- |\n"):
            self.assertFinds(text, "dash")
        for text in ("a | b\n-| -- |\n", "a | b\n|--|--|\n", "- a | b\n  --|--\n"):
            self.assertClean(text)

    def test_front_matter_closed_with_trailing_spaces(self):
        for end in ("--- ", "---\t", "...  "):
            self.assertFinds(f"---\nk:\n\n    a \u2192 b\n{end}\n", "arrow")

    def test_inline_code_over_two_lines_is_skipped(self):
        for text in ("`a\nrobust` x\n", "- ``a `\n  robust`` x\n", "> `a\n> robust` x\n", "> `a\nrobust` x\n"):
            self.assertClean(text)
        out = run("`a\nrobust` b \u2192 c `d\ne` f\n")[1]
        self.assertIn("t.md:2: [arrow]", out)
        self.assertIn("\n1 matches", out)

    def test_backticks_that_are_not_code_hide_nothing(self):
        for text in ("`a\nrobust\n", "`a\n\nrobust`\n", "``a\nrobust`\n", "\\`a\nrobust`\n", "`a\n# robust`\n",
                     "`a\n- robust`\n", "`a\n> robust`\n", "`a\n<div>\nrobust`\n", "<div>\n`a\nrobust`\n</div>\n",
                     "`a\n<br>\nrobust`\n", "</div>\n- `a\n  robust`\n", "a | `b\n--|--\nrobust` | c\n",
                     '<a title="`">\nrobust `x`\n', "[a](`)\nrobust `x`\n", "http://a.b/`\nrobust `x`\n"):
            self.assertFinds(text, "stock phrase (en)")

    def test_html_comments_are_skipped(self):
        for text in ("<!-- robust -->\n", "<!--\nrobust\n\n```\nrobust\n-->\n", "- <!--\n  robust\n  -->\n",
                     "> <!--\n> robust\n> -->\n", "x <!-- robust --> y\n", "x <!-- a\nrobust --> y\n",
                     "# x <!-- robust -->\n", "<!-- `a` robust -->\n", "x <!-- a -- robust --> y\n"):
            self.assertClean(text)
        out = run("<!--\nrobust\n--> a \u2192 b <!-- robust -->\n")[1]
        self.assertIn("t.md:3: [arrow]", out)
        self.assertIn("\n1 matches", out)

    def test_text_that_is_not_in_a_comment_is_still_checked(self):
        for text in ("<!--\nrobust\n", "> <!--\nrobust -->\n", "x <!-- a\n\nrobust --> y\n", "`<!--` robust -->\n",
                     "`a\n<!-- b` --> robust\n", "`a\nb <!--` robust -->\n", "```\n<!--\n```\nrobust -->\n",
                     "    <!--\n\nrobust -->\n", "\\<!-- robust -->\n", "x <!--> robust -->\n", "x <!-- robust --->\n",
                     "| a <!-- | robust --> |\n|---|---|\n", '[a](b "<!--") robust -->\n',
                     "---\na: <!-- robust -->\n---\n"):
            self.assertFinds(text, "stock phrase (en)")

    def test_comment_closed_with_bang_ends_there(self):
        for text in ("x <!-- a --!> robust -->\n", "x <!-- a\n--!> robust -->\n", "# <!-- a --!> robust -->\n"):
            self.assertFinds(text, "stock phrase (en)")
        self.assertClean("x <!-- robust --!> y -->\n")

    def test_unclosed_comment_openers_after_a_closed_one_stay_fast(self):
        openers = "<!-- " * 30000
        for text in ("<!-- a --> " + openers, "<!-- a --!> " + openers, "<!--\n--> " + openers):
            start = time.time()
            run(text + "\n")
            self.assertLess(time.time() - start, 5, text[:20])

    def test_many_backticks_and_comment_openers_stay_fast(self):
        for text in ("a <!--\n", "<!-- a -- \n", "` `` ```\n", "a](\n", "<a x=\n", "http://a`\n"):
            start = time.time()
            run("x\n" + text * 20000)
            self.assertLess(time.time() - start, 10, text)

    def test_escaped_backticks_hide_nothing(self):
        for text in (r"x \`robust\` y", r"# \`robust\`", r"x \`` robust `` y", r"x \\\`robust\` y",
                     r"use the \`-g,--global\` flag, a robust one", "| \\`robust\\` |\n|---|\n", "`a\n\\`robust\\` b\n"):
            self.assertFinds(text + "\n", "stock phrase (en)")

    def test_code_next_to_escaped_backslashes_and_backticks_is_still_skipped(self):
        # A backslash is text inside code, so "\`" closes it, and "\\" does not escape the backtick after it.
        for text in (r"x \\`robust` y", r"`robust\` y", r"``robust \`` y", "`a\\`\n`robust` \\`\n"):
            self.assertClean(text + "\n")

    def test_comment_on_a_line_with_an_escaped_backtick_is_skipped(self):
        self.assertClean("\\`<!-- robust -->\\`\n")

    def test_backticks_after_a_bang_closed_comment_start_no_code(self):
        # GitHub reads on to "-->", and a browser shows what follows "--!>".
        for text in ("x <!-- a --!> `b -->\nrobust` c\n", "x <!-- a --!> `b --> robust` c\n",
                     "x <!-- ` --!> `b --> robust` c\n", "x <!-- a --!> `b\nrobust` --> c\n"):
            self.assertFinds(text, "stock phrase (en)")
        self.assertClean("x <!-- a --!> <!-- robust --> y\n")
        self.assertClean("x <!-- a --!> b --> `robust` c\n")

    def test_url_in_a_bang_closed_comment_ends_at_the_arrow(self):
        for url in ("http://x", "www.x.y/"):
            self.assertFinds(f"x <!-- a --!> {url}-->`a b`\nrobust `c y\n", "stock phrase (en)")

    def test_bang_closed_comment_does_not_shift_other_backticks_into_hiding_text(self):
        for text in ("x<!----!>`--><!--`-->robust`\n",):
            self.assertFinds(text, "stock phrase (en)")
        self.assertClean("x <!-- a --!> <!-- b --!> --> `robust` c\n")

    def test_comment_with_escaped_backticks_is_skipped(self):
        self.assertClean("a <!-- \\`robust\\` --> b\n")
        # The backtick can close a code span from the line above, and then what follows is shown.
        self.assertFinds("x `a\ny <!-- \\` robust -->\n", "stock phrase (en)")
        self.assertFinds("a <!-- \\` --> robust `\n", "stock phrase (en)")

    def test_many_bang_closed_comments_stay_fast(self):
        # The text before the first comment keeps the line from being an HTML block.
        for text in ("x " + "a <!-- --!> --> " * 100000, "x\n" + "a <!-- --!> -->\n" * 30000):
            start = time.time()
            run(text + "\n")
            self.assertLess(time.time() - start, 10, text[:20])

    def test_many_escaped_backticks_stay_fast(self):
        for text in ("\\`a` ", "\\``a ", "<!-- --!> ` --> "):
            for joint in ("", "\n"):
                start = time.time()
                run((text + joint) * 20000 + "\n")
                self.assertLess(time.time() - start, 10, text)

    def test_destination_after_a_bracket_that_closes_no_link_is_checked(self):
        for text in ("x](robust) y", "\\`](`robust)", "\\[a](robust)", "[a\\](robust)", "[a]](robust)", "[a\n\nb](robust)",
                     "> [a\n>\n> b](robust)", "[a [b](c)](robust)", "[a `[b](c)` [d](e)](robust)", "`[`](robust)",
                     "[a <http://b](robust)>", "x](a[b](/c)robust)", "| [a | b](robust) |\n|---|---|"):
            self.assertFinds(text + "\n", "stock phrase (en)")

    def test_urls_of_links_with_brackets_in_their_text_are_skipped(self):
        for text in ("[a [b] c](robust)", "[a `]` b](robust)", "[`a`](robust)", "[![a](robust)](robust)", "![a [b](robust)](robust)",
                     "[a \\] b](robust)", "[a \\[ b](robust)", "[a\nb](robust)", "> [a\n> b](robust)", "[a](<robust>)",
                     '[a](robust "b")', "x] [a](robust)", "[ [a](robust)", "\\\\[a](robust)", "[[a]](robust)", "[a <!-- ] --> b](robust)",
                     '[a <b c="]"> d](robust)', "[a](b) [c](robust)", "| [ | [a](robust) |\n|---|---|", "- [ ] [a](robust)",
                     "[\\`]:`/robust"):
            self.assertClean(text + "\n")

    def test_backticks_in_two_table_cells_are_not_code(self):
        for text in ("| ` | robust ` |\n|---|---|\n", "| a | b |\n|---|---|\n| ` | robust ` |\n", "a | b\n---|---\n` | robust `\n",
                     "> | a | b |\n> |---|---|\n> | c | d |\n> | ` | robust ` |\n", "| a | b |\n|---|---|\n| \\`` | robust ` |\n"):
            self.assertFinds(text, "stock phrase (en)")

    def test_code_in_one_table_cell_is_skipped(self):
        for row in ("| `robust` | `robust` |", "| `a \\| robust` | b |", "| ``a ` robust`` | b |"):
            self.assertClean(f"{row}\n|---|---|\n{row}\n")
        self.assertClean("a `b | robust` c\n")  # not a table

    def test_code_after_a_bang_closed_comment_pairs_over_lines(self):
        self.assertFinds("x <!-- a --!> `--> \\``\n`robust` \\`\n", "stock phrase (en)")
        self.assertClean("x <!-- a --!> --> \\`\n`robust` b\n")

    def test_many_brackets_and_pipes_stay_fast(self):
        table = "| a | b |\n|---|---|\n"
        for text in ("[" * 200000, "](" * 100000, "[" * 100000 + "](a)" * 100000, "[a](b" * 50000, "![" * 100000 + "](a)" * 50000,
                     "[a\n" * 50000, "](a\n" * 50000, "|" * 200000, table + "|" * 200000, table + "| ` " * 50000, table + "| ` | b ` |\n" * 30000):
            start = time.time()
            run(text + "\n")
            self.assertLess(time.time() - start, 10, text[:40])


if __name__ == "__main__":
    unittest.main()
