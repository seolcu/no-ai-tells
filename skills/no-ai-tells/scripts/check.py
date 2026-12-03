#!/usr/bin/env python3
"""Checks text for AI-tell patterns a script can catch. Usage: check.py <file>... (txt, md, html or other text files)

For HTML it checks only the visible text, without tags, <style> or <script>. It prints each matching line with the pattern name.
Not every match needs fixing: decide with "Keep in mind" in SKILL.md.
"""
import html, re, sys

P = [
    ("dash", r"[—–]|(?<=\s)--(?=\s)"),
    ("arrow", r"[→⇒⟶➔➜←↔]"),
    ("decorative symbol", r"[✓✔✅★☆≈•▶►◆]"),
    ("emoji", r"[\U0001F300-\U0001FAFF☀-➿]"),
    ("curly quote", r"[“”‘’]"),
    ("negative contrast (ko)", r"(이|가)\s*아니라|단순히\s*\S+\s*(이|가)?\s*아니|라기보다|뿐만?\s*아니라"),
    ("negative contrast (en)", r"(?i)\bnot (only|just|merely|simply)\b|\bnot \w+(?: \w+)?, but\b|\bit'?s not\b.{0,40}\bit'?s\b|\brather than\b"),
    ("translationese (ko)", r"(을|를)\s*통해|에\s*있어서?|되어지|보여지|여겨지|하는 것이 중요|결론적으로|주목할 만|라고 할 수 있|것으로 보인다"),
    ("stock phrase (ko)", r"패러다임|새로운 지평|이정표|혁신적|획기적|다양한|효과적으로|핵심적인|자리매김|시사하는 바"),
    ("stock phrase (en)", r"(?i)\b(delve|tapestry|testament|pivotal|crucial|robust|seamless(ly)?|leverag\w*|empower\w*|foster\w*|enhanc\w*|showcas\w*|underscor\w*|intricate|meticulous\w*|vibrant|landscape|realm|multifaceted|unlock\w*|elevat\w*|game[- ]chang\w*|cutting[- ]edge|the only)\b"),
    ("connector (en)", r"(?m)^\s*(Additionally|Moreover|Furthermore|In conclusion|Overall|Ultimately),"),
    ("-ing tail", r"(?i),\s+(highlighting|underscoring|reflecting|emphasizing|showcasing|fostering|ensuring|enabling|making it)\b"),
    ("talking to the reader", r"(?i)hope (this|it) helps|let me know|도움이 되(셨|었)?길|궁금한 점"),
    ("hedge", r"(?i)it'?s (important|worth) (to note|noting)|based on (the )?available information|일반적으로|어느 정도"),
    ("vague attribution", r"(?i)\b(experts|studies|research(ers)?) (say|says|argue|agree|suggest|show|shows|believe)\b|전문가들은|연구에 따르면"),
]

def visible(text, name):
    if name.lower().endswith((".html", ".htm")):
        text = re.sub(r"(?is)<(style|script)\b.*?</\1>", "", text)
        text = re.sub(r"(?s)<!--.*?-->", "", text)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)
    return text

def main(paths):
    total = 0
    for path in paths:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = visible(f.read(), path)
        for no, line in enumerate(text.splitlines(), 1):
            for name, rx in P:
                for m in re.finditer(rx, line):
                    total += 1
                    s = line.strip()
                    print(f"{path}:{no}: [{name}] {m.group(0)!r}  {s[:120]}")
    print(f"\n{total} matches" if total else "No matches")
    print("Read for what a script can't catch: groups of three, sentence headings, metaphors, oversized numbers, small grey text, one thing called by many names.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
