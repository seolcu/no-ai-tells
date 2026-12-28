#!/usr/bin/env python3
"""Checks text for AI-tell patterns a script can catch. Usage: check.py <file>... (txt, md, html or other text files)

For HTML it checks only the visible text, without tags, <style> or <script>, and for Markdown it skips code, link URLs and table delimiter rows. It prints each matching line with the pattern name.
Not every match needs fixing: decide with "Keep in mind" in SKILL.md.
"""
import html, re, sys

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
LINK_URL = re.compile(
    r"""(?<=\]\()(?:<[^<>\n]*>|(?:[^\s()]|\([^\s()]*\))+)(?=(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?[ \t]*\))"""
    r"""|(^[ ]{0,3}\[(?!\^)[^\]\n]+\]:[ \t]*)(?:<[^<>\n]*>|[^\s</]*/\S*|#\S+|[A-Za-z0-9_.%-]+\.[A-Za-z]{2,5})(?=[ \t]*(?:["'(].*)?$)""", re.M)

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

def cells(row):
    return re.split(r"(?<!\\)\|", row.strip().removeprefix("|").removesuffix("|"))

def code_and_table_rules(lines):
    """Numbers of the lines that are code inside a fenced or indented block, or the |---| line of a table."""
    stack = []      # open containers, outermost first: None for a quote, the content indent for a list item
    fence = None    # the backticks or tildes that opened the current fence
    para = False    # a paragraph is open, so an indented line continues it
    empty = False   # the innermost list item has no content yet
    header = None   # number of cells in the previous line, if it can be a table header
    table = False
    html_end = None  # what closes the current HTML block
    # Front matter is shown as data, so its indented lines are not code.
    front = next((i for i in range(1, len(lines)) if lines[i] in ("---", "...")), -1) if lines[0] == "---" else -1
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
            if html_end.search(line, pos):
                html_end = None
            continue
        html_end = None
        fence = None  # a fence ends with its quote or list item, closed or not
        rest = line[pos:]
        if matched and header and "|" in rest and all(re.fullmatch(r" *:?-+:? *", c) for c in cells(rest)) and len(cells(rest)) == header:
            header, table, para = None, True, True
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
            continue
        if not matched or opened:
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
            para = table = False
            header = None
        elif indented and not para and no > front:
            header = None
            yield no
        elif m := FENCE.match(rest):
            fence, para, table, header = m[1], False, False, None
        elif m := RAW_HTML.match(rest):
            end = re.compile("-->") if m[1] else RAW_END
            html_end = None if end.search(rest) else end
            para, table, header = False, False, None  # not a paragraph
        elif HEADING.match(rest) or BREAK.match(rest) or (para and re.match(r" {0,3}(?:=+|-+) *$", rest)):
            para = table = False
            header = None
        else:
            table = table and "|" in rest
            header = len(cells(rest)) if "|" in rest and not table and not indented else None
            para = True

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
        for i in code_and_table_rules(lines):
            lines[i] = fill(re.match(r".*", lines[i]))
        text = "\n".join(lines)
        text = re.sub(r"(?<!`)(`+)(?!`)[^\n]+?(?<!`)\1(?!`)", fill, text)
        # The reference-definition form keeps its [label]: only what follows is filled.
        text = LINK_URL.sub(lambda m: (m[1] or "") + re.sub(r"\S", "x", m[0][len(m[1] or ""):]), text)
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
