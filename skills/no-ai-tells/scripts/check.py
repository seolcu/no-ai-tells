#!/usr/bin/env python3
"""Checks text for AI-tell patterns a script can catch. Usage: check.py <file>... (txt, md, html or other text files)

For HTML it checks only the visible text, without tags, <style> or <script>, and for Markdown it skips code, comments, link URLs and table delimiter rows. It prints each matching line with the pattern name.
Not every match needs fixing: decide with "Keep in mind" in SKILL.md.
"""
import bisect, html, re, sys

# Start of a sentence: after ". ", or at the start of a line, past indentation and list, quote or heading marks.
START = r"(?:^[\s>#*+\-]*(?:\d+[.)]\s+)?|(?<=[.!?]\s))"

P = [
    ("dash", r"[—–]|(?<=\s)--(?=\s)"),
    ("arrow", r"[→⇒⟶➔➜←↔]"),
    ("decorative symbol", r"[·✓✔✅★☆≈•▶►◆]"),
    ("emoji", r"(?![✓✔✅★☆➔➜])[\U0001F300-\U0001FAFF☀-➿⭐]"),
    ("curly quote", r"[“”‘’]"),
    ("negative contrast (ko)", r"(이|가)\s*아니라(?!서|면|도|고|는)|(이|가)\s*아닌(?=\s)(?!\s*(?:가|지|한|이상)(?![가-힣]))(?!\s*(?:경우|듯|때|것\s*같))|단순히\s*\S+\s*(이|가)?\s*아니|라기보다|뿐만?\s*아니라"),
    ("negative contrast (en)", r"(?i)\bnot (only|just|merely|simply)\b|\bnot \w+(?: \w+)?, but\b|\bit'?s not\b.{0,40}\bit'?s\b|\b(?:is|was)n'?t\b.{0,40}[,.;:—–-]\s*it(?:'?s| was)\b|\brather than\b"),
    ("X and Y are different (ko)", r"것과\s.{0,60}?것(은|이)\s*(?:다[르를릅름]|달[라랐])"),
    ("counted set", r"(?i)(한|두|세|네|다섯)\s*가지\s*(원칙|교훈|이유|포인트|깨달음)|\b(two|three|four|five) (key )?(takeaways|lessons|principles)\b"),
    ("spoken register (ko)", START + r"(그런데|근데|그래서|암튼|아무튼)(?=[\s,])"),
    ("informal wording (ko)", r"되게|엄청|사람\s*손(?!상|실|님|해)|에서\s*뺌|뺀\s*방법|뺐(?=기|다|습|고)|같이\s*틀[리린릴림립려렸]|집어넣|정확도(?:를|도)?\s*(?:재(?:다|는|서|고|며|면|야|어|지)|잰|잴|잼|잽니|쟀)|떼어\s*(?:주|줘)|로\s*셉니다"),
    ("figurative idiom (ko)", r"한쪽으로\s*틀[리린릴림립려렸]|발목을\s*잡|벽에\s*부딪|숨통을\s*트|(?<![가-힣])(?:길을|새\s*장을)\s*(?:열(?!심)|여(?=는|니)|연(?:(?=다)|(?![가-힣])(?!\s*\d))|엽(?=니))"),
    ("translationese (ko)", r"(을|를)\s*통(?:해|하여)|에\s*있어(?:서(?:는|도|의)?)?(?![가-힣])|(?:되어|보여|여겨)[지진질짐집져졌]|하는 것이 중요|결론적으로|주목할 만|라고 할 수 있|(?<![가-힣])것으로\s*보(?:이(?:다|는|고|며|면|지|니|기|나)|인다|일(?:(?![가-힣])|(?=[까지수만]))|입(?=니)|임(?![가-힣])|였|여(?!\s*(?:[주준줄줌줍줘줬]|드[리린릴림립려렸]|달[라랐])))"),
    ("calque (ko)", r"사람\s*라벨|사람의\s*시간|오류\s*라벨"),
    ("nominalization (ko)", r"[가-힣A-Za-z0-9]+의\s+[가-힣A-Za-z0-9]+\s+(?:학습|전송|삭제|제거|업로드|다운로드|배포|수집|변환)(?:을|를)(?=[\s.,]|$)"),
    ("inanimate passive (ko)", r"(?:오류|오답|노이즈|편향)(?:이|가)\s*학습(?:되|된|될|됨|됩|돼|됐)"),
    ("abstract noun ending (ko)", r"(?:다|라)는\s*의미가\s*있|에\s*(?:주는|미치는)\s*영향(?:입니다|이다)"),
    ("stock phrase (ko)", r"패러다임|새로운 지평|이정표|혁신적|획기적|다양한|효과적으로|핵심적인|자리매김|시사하는 바"),
    ("stock phrase (en)", r"(?i)\b(delv(?:e|es|ed|ing)|tapestry|testament|pivotal|crucial|robust|seamless(ly)?|leverag\w*|empower\w*|foster\w*|enhanc\w*|showcas\w*|underscor\w*|intricate|meticulous\w*|vibrant|landscape|realm|multifaceted|unlock\w*|elevat\w*|game[- ]chang\w*|serves as|stands as|boasts|plays an? \w+ role|cutting[- ]edge|the only)\b"),
    ("connector (en)", START + r"(Additionally|Moreover|Furthermore|In conclusion|In summary|Overall|Ultimately),"),
    ("-ing tail", r"(?i),\s+(highlighting|underscoring|reflecting|emphasizing|showcasing|fostering|ensuring|enabling|making it)\b"),
    ("talking to the reader", r"(?i)hope (this|it) helps|let me know|도움이 되(셨|었)?길|궁금한 점"),
    ("hedge", r"(?i)it'?s (important|worth) (to note|noting)|based on (the )?available information|일반적으로|어느 정도"),
    ("vague attribution", r"(?i)\b(experts|studies|research(ers)?) (say|says|argue|agree|suggest|show|shows|believe)\b|전문가들은|연구에 따르면"),
]

# One term spelled two ways in one file. Reported once per file, not per line.
SAME_TERM = [
    ("Blue Team", "블루팀"), ("Red Team", "레드팀"), ("Purple Team", "퍼플팀"),
    ("웹셸", "웹쉘"), ("메시지", "메세지"), ("디렉터리", "디렉토리"),
]

def mixed_terms(text, path):
    found = 0
    for a, b in SAME_TERM:
        if re.search(re.escape(a), text, re.I) and re.search(re.escape(b), text, re.I):
            found += 1
            print(f"{path}: [one term, two spellings] {a!r} and {b!r} both appear; pick one")
    return found

# A Markdown list item ending in "~다" (notes and summaries read better in 개조식: ~함, ~음, ~임).
LIST_DA = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+.*?(\S*다)\.?\s*$")

def list_endings(text, path):
    found = 0
    for no, line in enumerate(text.splitlines(), 1):
        m = LIST_DA.match(line)
        if m:
            found += 1
            print(f"{path}:{no}: [prose ending in list (ko)] {m.group(1)!r}  {line.strip()[:120]}")
    return found

# Numbered labels ("원인 2", "Option B") that no line introduces. Reported once per label.
LABEL = re.compile(r"(원인|문제|한계|방법|방안|대안|기준|가정|가설|요인|유형|조건|쟁점)\s?(\d{1,2})(?![\d-]|\.\d)(?![\d.,]*\s?(?:개|가지|건|명|번|장|초|분|시간|일|년|배|%|월))"
                   r"|\b(Problem|Issue|Cause|Option|Phase|Approach|Assumption|Hypothesis|Finding|Criterion)\s(\d{1,2}|[A-D])\b")
LEAD = r"(?:^|\s{3,}|\t|\|)[\s#>*|+\-\d.()]*"   # start of a line, or of a column in text from a PDF or table
NAME = r"(?:\s*(?:[:|\t]|\*\*|\s{2,})\s*\S|[\s.,()\-]+(?=\S*[^\W\d_]{2}))"   # the label, a separator, then a name

def undefined_labels(text, path):
    seen = {}
    for no, line in enumerate(text.splitlines(), 1):
        for m in LABEL.finditer(line):
            key = " ".join(g for g in m.groups() if g)
            first, ok = seen.get(key, ((no, line.strip()), False))
            intro = re.search(LEAD + re.escape(m.group(0)) + NAME, line)
            seen[key] = (first, ok or bool(intro))
    found = 0
    for key, ((no, line), ok) in seen.items():
        if not ok:
            found += 1
            print(f"{path}:{no}: [label never introduced] {key!r}  {line[:120]}")
    return found

# Acronyms with no expansion or gloss in parentheses. A list to look through, not counted as matches.
COMMON = set("""AI ML IT OS PC TV ID OK US UK EU UN CEO CPU GPU RAM SSD HDD USB API URL HTTP HTTPS HTML CSS JSON XML YAML CSV PDF PNG JPG SVG
SQL SSH SSL TLS DNS IP TCP UDP VPN LAN CLI GUI UI UX SDK IDE FAQ QR README TODO MIT AND OR NOT AM PM KST UTC""".split())

def acronyms(text, path):
    count = {}
    for m in re.finditer(r"(?<![A-Za-z0-9_/.-])[A-Z][A-Z0-9]{1,6}(?![A-Za-z0-9_/-])", text):
        w = m.group(0)
        if w not in COMMON and not re.fullmatch(r"[A-Z]\d+", w):
            count[w] = count.get(w, 0) + 1
    left = [w for w in count if not re.search(rf"\b{w}\s?\(|\(\s?{w}\b", text)]
    if left:
        print(f"{path}: [look through] acronyms with no explanation in parentheses: "
              + ", ".join(f"{w} ({count[w]})" for w in sorted(left, key=lambda w: count[w])))

# The URL of a Markdown link: [text](url), [label]: url. Readers don't see it, like an href in HTML. An <url> autolink is shown, so it is checked.
LINK_URL = re.compile(r"""\]\((<[^<>\n]*>|(?:[^\s()]|\([^\s()]*\))+)(?=(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?[ \t]*\))""")
LABEL_URL = re.compile(
    r"""(^[ ]{0,3}\[(?!\^)[^\]\n]+\]:[ \t]*)(?:<[^<>\n]*>|[^\s</]*/\S*|#\S+|[A-Za-z0-9_.%-]+\.[A-Za-z]{2,5})(?=[ \t]*(?:["'(].*)?$)""", re.M)

# Markdown blocks, as far as needed to tell code from prose. When in doubt, a line counts as prose.
QUOTE = re.compile(r" {0,3}> ?")
# A list item, or another block whose indented lines are text: a footnote, a definition, an MkDocs admonition or tab.
ITEM = re.compile(r""" {0,3}(?:(?P<marker>[-*+]|(?P<num>\d{1,9})[.)])(?= |$)|(?P<note>\[\^[^\]\n]+\]:|(?::|!!!|\?\?\?\+?|===[!+]?(?= +"))(?= )))""")
FENCE = re.compile(r" {0,3}(`{3,}(?=[^`]*$)|~{3,})")
BREAK = re.compile(r" {0,3}([-*_])(?: *\1){2,} *$")
HEADING = re.compile(r" {0,3}#{1,6}(?: |$)")
# HTML blocks that may hold blank lines: nothing in them opens a fence or an indented block.
RAW_HTML = re.compile(r" {0,3}<(?:(!--)|(?:pre|script|style|textarea)(?=[ >]|$))", re.I)
RAW_END = re.compile(r"</(?:pre|script|style|textarea)>", re.I)
MAX_DEPTH = 50  # of nested quotes and lists, so a line of thousands of markers stays fast
# For code spans and comments that run over lines of a paragraph. These lines may not be paragraph text:
UNSURE = re.compile(r" {0,3}(?:<|\[[^\]]*\]:.*`)")  # HTML, a reference definition
DELIMITER = re.compile(r"[ |:]*-[ |:-]*$")  # of a table
ESCAPE_OR_TICKS = re.compile(r"\\[!-/:-@\[-`{-~]|`+")
# One line's code spans, not looking at backslashes.
LINE_CODE = re.compile(r"(?<!`)(`+)(?!`)[^\n]+?(?<!`)\1(?!`)")
# What can start a code span or a comment, or hold a backtick or "<!--" that starts neither.
INLINE = re.compile(r"""\\[!-/:-@\[-`{-~]|`+|<!--|<(?=[A-Za-z/!?])|\]\(|(?:https?://|www\.)[^\s<]*""")
BANG_END = re.compile("--!?>")
# A whole tag or <autolink> with no backtick or "<" in it.
TAG = re.compile(r"""<(?:/?[A-Za-z][A-Za-z0-9-]*(?:\s+[^\s"'=<>`/]+(?:\s*=\s*(?:"[^"<`]*"|'[^'<`]*'|[^\s"'=<>`]+))?)*\s*/?|[A-Za-z][A-Za-z0-9+.-]+:[^\s<>`]*)>""")

# What tells whether a "](" ends the text of a link.
BRACKET = re.compile(r"""\\[!-/:-@\[-`{-~]|!?\[|\]|<|\||\n(?P<blank>[ \t>]*(?=\n))?""")

def cells(row):
    return re.split(r"(?<!\\)\|", re.sub(r"^\||\|$", "", row.strip()))  # no str.removeprefix in Python 3.8

def front_matter_end(lines):
    """Number of the line that closes the front matter, or -1."""
    if lines[0] != "---":
        return -1
    return next((i for i in range(1, len(lines)) if lines[i].rstrip(" \t") in ("---", "...")), -1)

def code_and_table_rules(lines, paragraphs, comments, rows):
    """Numbers of the lines that are code inside a fenced or indented block, or the |---| line of a table.

    Adds to paragraphs the line numbers of each run of plain paragraph text, to comments those of each closed HTML comment block, and to rows those of the other table lines."""
    stack = []      # open containers, outermost first: None for a quote, the content indent for a list item
    fence = None    # the backticks or tildes that opened the current fence
    para = False    # a paragraph is open, so an indented line continues it
    empty = False   # the innermost list item has no content yet
    header = None   # number of cells in the previous line, if it can be a table header
    table = False
    html_end = None  # what closes the current HTML block
    block = []       # lines of the current paragraph
    comment = []     # lines of the current HTML comment block
    unsure = False   # until a blank line: in what may be HTML or a table, so no paragraph is collected

    def end_paragraph():
        if len(block) > 1:
            paragraphs.append(block[:])
        block.clear()

    def add_to_paragraph(no, text):
        nonlocal unsure
        if table or UNSURE.match(text) or DELIMITER.match(text):
            block.clear()
            unsure = True
        elif not unsure and no > front:
            block.append(no)
    # Front matter is shown as data, so its indented lines are not code.
    front = front_matter_end(lines)
    for no, raw in enumerate(lines):
        line = raw.expandtabs(4)
        pos = depth = 0
        for width in stack:  # the containers this line continues
            if width is None:
                m = QUOTE.match(line, pos)
                if not m:
                    break
                pos = m.end()
            elif not line[pos:pos + width].strip(" "):
                pos = min(pos + width, len(line))
            elif line[pos:].strip(" "):
                break
            depth += 1
        matched = depth == len(stack)
        if fence and matched:
            m = FENCE.match(line, pos)
            if m and m[1].startswith(fence) and not line[m.end():].strip(" "):
                fence = None
            yield no
            continue
        if html_end and matched:
            if comment:
                comment.append(no)
            if html_end.search(line, pos):
                if comment:
                    comments.append(comment)
                html_end, comment = None, []
            continue
        html_end, comment = None, []  # a comment block that was never closed is left as text
        fence = None  # a fence ends with its quote or list item, closed or not
        rest = line[pos:]
        # "- |--|" is a list item, and a line indented by 4 spaces continues the paragraph.
        if matched and header and "|" in rest and not re.match(r"    | {0,3}- ", rest) and all(re.fullmatch(r" *:?-+:? *", c) for c in cells(rest)) and len(cells(rest)) == header:
            header, table, para = None, True, True
            rows.add(no - 1)
            block.clear()  # it holds the table header
            unsure = True
            yield no
            continue
        opened = []
        while depth + len(opened) < MAX_DEPTH and not BREAK.match(line, pos):
            interrupts = para and matched and not opened
            if m := QUOTE.match(line, pos):
                opened.append(None)
                pos = m.end()
                continue
            m = ITEM.match(line, pos)
            if not m:
                break
            after = line[m.end():]
            spaces = len(after) - len(after.lstrip(" "))
            blank = spaces == len(after)
            # Only a list with text, starting at 1 if numbered, can cut into a paragraph.
            if interrupts and not m["note"] and (blank or m["num"] not in (None, "1")):
                break
            gap = 1 if m["note"] or blank or spaces > 4 else spaces
            opened.append(4 if m["note"] else m.end() - pos + gap)
            # Text after a footnote or admonition marker is never indented code.
            pos = min(m.end() + (spaces if m["note"] else gap), len(line))
        rest = line[pos:]
        blank = not rest.strip(" ")
        indented = rest.startswith("    ") and not blank
        starts = bool(opened) or bool(FENCE.match(rest) or RAW_HTML.match(rest) or HEADING.match(rest) or BREAK.match(rest))
        if not matched and para and not blank and not starts:
            header, table = None, False  # a lazy line: the paragraph and its containers go on
            add_to_paragraph(no, rest)
            continue
        if not matched or opened:
            end_paragraph()
            del stack[depth:]
            stack += opened
            para = table = False
            header = None
        if opened:
            empty = opened[-1] is not None and blank
        elif blank:
            if empty and matched and stack and stack[-1] is not None:
                stack.pop()  # an item can start with only one blank line
            empty = False
        else:
            empty = False
        if blank:
            end_paragraph()
            para = table = False
            unsure = unsure and bool(opened)  # "> " or "- " alone may be text in an HTML block
            header = None
        elif indented and not para and no > front:
            header = None
            end_paragraph()
            yield no
        elif m := FENCE.match(rest):
            end_paragraph()
            fence, para, table, header = m[1], False, False, None
        elif m := RAW_HTML.match(rest):
            end = re.compile("-->") if m[1] else RAW_END
            html_end = None if end.search(rest) else end
            end_paragraph()
            unsure = unsure or not m[1]
            if m[1] and no > front:
                if html_end:
                    comment = [no]
                else:
                    comments.append([no])
            para, table, header = False, False, None  # not a paragraph
        elif HEADING.match(rest) or BREAK.match(rest) or (para and re.match(r" {0,3}(?:=+|-+) *$", rest)):
            end_paragraph()
            para = table = False
            header = None
        else:
            table = table and "|" in rest
            if table:
                rows.add(no)
            header = len(cells(rest)) if "|" in rest and not table and not indented else None
            para = True
            add_to_paragraph(no, rest)
    end_paragraph()

def inline(text, escapes=False):
    """Spans of the code and of the comments in a paragraph or a line, whether a run of backticks has no partner,
    and the spans from "<!--" to "-->" of the comments that a "--!>" ends earlier: backticks there start no code.
    None if it is not clear where the spans are. With escapes, an escaped backtick does not make it unclear."""
    runs = {}  # length of a run of backticks: where such runs start, last one first
    for m in reversed(list(re.finditer("`+", text))):
        runs.setdefault(len(m[0]), []).append(m.start())
    code, comments, pos, unpaired = [], [], 0, False
    raw, raw_end = [], 0
    last = text.rfind("-->")  # so that many unclosed "<!--" are not each searched to the end
    arrow = -1  # the next "-->", kept so that many comments closed with "--!>" do not each search for it
    while m := INLINE.search(text, pos):
        token, start, pos = m[0], m.start(), m.end()
        if start < raw_end and token != "<!--":  # a browser still reads a comment there
            pos = min(pos, raw_end)  # a URL may run past the "-->"
            continue
        if token[0] == "`":
            later = runs.get(len(token), [])
            while later and later[-1] < pos:
                later.pop()
            if later:
                code.append((start, later[-1] + len(token)))
                pos = later[-1] + len(token)
            else:
                unpaired = True
        elif token == "<!--":
            if text.startswith((">", "->"), pos):  # "<!-->" is a whole comment
                end = text.index(">", pos) + 1
            elif pos <= last:  # GitHub needs a "-->" to read a comment
                if arrow < pos:
                    arrow = text.index("-->", pos)
                if arrow > pos and text[arrow - 1] == "-":  # GitHub may show one that ends in "--->"
                    return None
                end = BANG_END.search(text, pos).end()  # a browser also ends it at "--!>"
                if arrow >= end and start >= raw_end:  # one inside another such comment is covered already
                    raw.append((start, arrow))  # no backtick in any of it is code to GitHub
                    raw_end = arrow + 3
            else:
                continue
            # After a lone backtick it may be the end of a code span from an earlier line.
            if unpaired and "`" in text[start:end]:
                return None
            comments.append((start, end))
            pos = end
        elif token == "<":
            t = TAG.match(text, start)
            if not t:
                return None
            pos = t.end()
        elif token == "](":  # a link destination or title
            stop = re.compile(r"[)`<]").search(text, pos)
            if stop and stop[0] != ")":
                return None
            pos = stop.end() if stop else len(text)
        elif "`" in token and not (escapes and token[0] == "\\"):  # GitHub takes a bare URL with the backticks in it
            return None
    return code, comments, unpaired, raw

def code_spans(line):
    """Spans of the code in one line, where a backslash outside code escapes a backtick."""
    runs = {}
    for m in reversed(list(re.finditer("`+", line))):
        runs.setdefault(len(m[0]), []).append(m.start())
    spans, pos = [], 0
    while m := ESCAPE_OR_TICKS.search(line, pos):
        pos = m.end()
        if m[0][0] == "`":
            later = runs.get(len(m[0]), [])
            while later and later[-1] < pos:
                later.pop()
            if later:
                pos = later[-1] + len(m[0])
                spans.append((m.start(), pos))
    return spans

def cell_code_spans(row):
    """Spans of the code in a table row, where no code runs over cells."""
    spans, start = [], 0
    for cell in re.split(r"(?<!\\)\|", row):
        spans += [(start + a, start + b) for a, b in code_spans(cell)]
        start += len(cell) + 1
    return spans

def by_line(text, spans):
    """For each line of the text, the parts of the spans that are in it."""
    starts = [0] + [m.end() for m in re.finditer("\n", text)]
    parts = [[] for _ in starts]
    for a, b in spans:
        i = bisect.bisect_right(starts, a) - 1
        while i < len(starts) and starts[i] < b:
            end = starts[i + 1] - 1 if i + 1 < len(starts) else len(text)
            parts[i].append((max(a - starts[i], 0), min(b, end) - starts[i]))
            i += 1
    return parts

def link_urls(text, rows):
    """Spans of the URLs in [text](url), where the "]" has a "[" to close in the same run of lines or table cell.

    Code and comments in the text must be filled already, so no bracket in them counts."""
    spans, pos, no = [], 0, 0
    images = []  # for each open bracket, whether it is "!["
    dead = 0     # how many of them are before a link: a link can't hold another, only an image can
    while m := BRACKET.search(text, pos):
        token, pos = m[0], m.end()
        if token[0] == "\n":
            if m["blank"] is not None or no in rows or no + 1 in rows:
                images, dead = [], 0
            no += 1
        elif token == "|":
            if no in rows and text[m.start() - 1:m.start()] != "\\":
                images, dead = [], 0
        elif token == "<":  # brackets in a tag or an <autolink> are not the link's
            t = TAG.match(text, m.start())
            if t and "\n" not in t[0]:
                pos = t.end()
        elif token[-1] == "[" and token[0] != "\\":
            images.append(token[0] == "!")
        elif token == "]" and images:
            image = images.pop()
            live = image or len(images) >= dead
            dead = min(dead, len(images))
            if live and (url := LINK_URL.match(text, m.start())):
                spans.append(url.span(1))
                pos = url.end()
                if not image:
                    dead = len(images)
    return spans

def overlaps(a, b):
    """The parts that are in both lists of sorted spans."""
    both, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        start, end = max(a[i][0], b[j][0]), min(a[i][1], b[j][1])
        if start < end:
            both.append((start, end))
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return both

def unquote(text, spans):
    """text with the backticks in the spans made into quotes, so they don't pair as code."""
    parts, last = [], 0
    for a, b in spans:
        parts += [text[last:a], text[a:b].replace("`", "'")]
        last = b
    return "".join(parts) + text[last:]

def fill_spans(text, spans, pattern):
    """text with each span filled with "x", leaving line breaks and the quote marks and indent after them."""
    parts, last = [], 0
    for a, b in spans:
        parts += [text[last:a], re.sub(r"(\n[ \t>]*)|" + pattern, lambda m: m[1] or "x", text[a:b])]
        last = b
    return "".join(parts) + text[last:]

def visible(text, name):
    if name.lower().endswith((".html", ".htm")):
        # Keep the line breaks inside what is removed, so line numbers still match the file.
        gone = lambda m: " " + "\n" * m.group(0).count("\n")
        text = re.sub(r"(?is)<(style|script)\b.*?</\1>", gone, text)
        text = re.sub(r"(?s)<!--.*?-->", gone, text)
        text = re.sub(r"<[^>]+>", gone, text)
        text = html.unescape(text)
    elif name.lower().endswith((".md", ".markdown")):
        # Fill code and link URLs with "x" so commands, arrows, flags and words in them don't match. Line breaks and backticks stay.
        fill = lambda m: re.sub(r"[^\s`]", "x", m.group(0))
        lines = text.split("\n")
        paragraphs, comments, rows = [], [], set()
        for i in code_and_table_rules(lines, paragraphs, comments, rows):
            lines[i] = fill(re.match(r".*", lines[i]))
        for block in comments:
            part = "\n".join(lines[i] for i in block)
            # The last alternative takes an unclosed "<!--" with all after it, so the rest is not searched again for each.
            spans = [m.span() for m in re.finditer(r"(?s)<!--(?:-?>|.*?--!?>|.*(\Z))", part) if m[1] is None]
            # Backticks stay, so the ones outside the comment pair as they did.
            lines[block[0]:block[-1] + 1] = fill_spans(part, spans, r"[^\s`]").split("\n")
        done = set()  # lines whose code spans are filled already
        scanned = set(range(front_matter_end(lines) + 1))  # lines not to search for a comment again
        quoted = {}  # lines with the backticks in a "--!>" comment made into quotes
        escaped = {}  # lines of a paragraph with a "--!>" comment and an escaped backtick: the code and comments in them
        for block in paragraphs:
            part = "\n".join(lines[i] for i in block)
            if "--!>" in part and "\\`" in part and (found := inline(part, escapes=True)) and found[3]:
                escaped.update(zip(block, by_line(part, sorted(found[0] + found[1]))))
            if ("`" in part or "<!--" in part) and (found := inline(part)):
                code, hidden, unpaired, raw = found
                part = fill_spans(part, hidden, r"[^\s`]")
                scanned.update(block)
                if raw:
                    quoted.update(zip(block, unquote(part, raw).split("\n")))
                # Next to an unpaired run, GitHub does not always pair the others.
                if not unpaired and any("\n" in part[a:b] for a, b in code):
                    part = fill_spans(part, code, r"[^\s`]")
                    done.update(block)
                lines[block[0]:block[-1] + 1] = part.split("\n")
        ticked = False  # a backtick above, since the last blank line: a code span may still be open
        for i, line in enumerate(lines):
            # A comment within one line. In a table row, one can't run over cells, and with a backtick in it, it may be code.
            # An escaped backtick in it is text, unless it closes a code span from above.
            if "<!--" in line and i not in scanned and (found := inline(line, escapes=True)):
                _, hidden, _, raw = found
                keeps = r"\||`" if ticked else r"\||(?<!\\)`"
                # The backslash of "\`" stays, so the backtick does not start to pair as code.
                line = fill_spans(line, [(a, b) for a, b in hidden if not re.search(keeps, line[a:b])], r"(?!\\`)[^\s`]")
                if raw:
                    quoted[i] = unquote(line, raw)
            ticked = bool(line.strip()) and (ticked or "`" in line)
            if i not in done:
                spans = [m.span() for m in LINE_CODE.finditer(line)]
                # Here the paragraph is not known, so with an escaped backtick only what both readings call code is skipped.
                if "\\`" in line:
                    spans = overlaps(spans, code_spans(line))
                # Likewise after a "--!>": the line as it is and without the backticks GitHub reads as HTML.
                if i in quoted:
                    spans = overlaps(spans, [m.span() for m in LINE_CODE.finditer(quoted[i])])
                if i in escaped:
                    spans = overlaps(spans, escaped[i])
                if i in rows:
                    spans = overlaps(spans, cell_code_spans(line))
                line = fill_spans(line, spans, r"[^\s`]")
            lines[i] = line
        text = "\n".join(lines)
        # The reference-definition form keeps its [label]: only what follows is filled.
        text = LABEL_URL.sub(lambda m: m[1] + re.sub(r"\S", "x", m[0][len(m[1]):]), text)
        text = fill_spans(text, link_urls(text, rows), r"\S")
    return text

def read(path):
    """The file as text, or None with a message on stderr. Never a silent "No matches" for a file that wasn't read."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as e:
        print(f"{path}: not checked, {e.strerror}", file=sys.stderr)
        return None
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        encodings = ["utf-16"]
    elif b"\0" in data or data.startswith(b"%PDF"):
        encodings = []
    else:
        encodings = ["utf-8-sig", "cp949"]
    for enc in encodings:
        try:
            return data.decode(enc).replace("\r\n", "\n")
        except UnicodeDecodeError:
            pass
    print(f"{path}: not checked, not a text file (export .pptx, .docx or .pdf to text first)", file=sys.stderr)
    return None

def main(paths):
    total = unread = 0
    for path in paths:
        text = read(path)
        if text is None:
            unread += 1
            continue
        text = visible(text, path)
        for no, line in enumerate(text.splitlines(), 1):
            for name, rx in P:
                # AI text often has curly apostrophes, and the patterns are written with straight ones.
                for m in re.finditer(rx, line if name == "curly quote" else line.replace("’", "'")):
                    total += 1
                    s = line.strip()
                    print(f"{path}:{no}: [{name}] {m.group(0)!r}  {s[:120]}")
        total += mixed_terms(text, path)
        total += undefined_labels(text, path)
        acronyms(text, path)
        if not path.lower().endswith((".html", ".htm")):
            total += list_endings(text, path)
    if unread == len(paths):
        return 1
    print(f"\n{total} matches" if total else "No matches")
    print("Read for what a script can't catch: insider references a first-time reader can't follow (undefined names and shorthand, use before introduction, hidden assumptions), topic-dump slides with no single message, parts that contradict each other, highlights on something other than the main point, groups of three, missing transitions, sentence headings, informal verbs in formal text, metaphors and figurative phrasing, literal or ad-hoc term translations, Korean translationese (calqued noun pairs, 의 nominalizations, inanimate passive subjects, abstract noun endings), oversized numbers, stacked counts, small grey text, one thing called by many names, the same word in neighboring sentences, claims the source doesn't back.")
    return 1 if unread else 0

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
