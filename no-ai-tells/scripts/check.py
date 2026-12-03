#!/usr/bin/env python3
"""AI 티 패턴 기계 검사. 사용: check.py <파일>... (txt, md, html 등 텍스트 파일)

HTML은 태그·<style>·<script>를 빼고 보이는 글만 검사한다. 걸린 줄을 패턴 이름과 함께 출력한다.
걸렸다고 다 고칠 필요는 없다. SKILL.md의 "지킬 것"을 보고 판단한다.
"""
import html, re, sys

P = [
    ("줄표", r"[—–]|(?<=\s)--(?=\s)"),
    ("화살표", r"[→⇒⟶➔➜←↔]"),
    ("장식 특수문자", r"[✓✔✅★☆≈•▶►◆]"),
    ("이모지", r"[\U0001F300-\U0001FAFF☀-➿]"),
    ("둥근 따옴표", r"[“”‘’]"),
    ("부정 대비(한)", r"(이|가)\s*아니라|단순히\s*\S+\s*(이|가)?\s*아니|라기보다|뿐만?\s*아니라"),
    ("부정 대비(영)", r"(?i)\bnot (only|just|merely|simply)\b|\bnot \w+(?: \w+)?, but\b|\bit'?s not\b.{0,40}\bit'?s\b|\brather than\b"),
    ("번역투", r"(을|를)\s*통해|에\s*있어서?|되어지|보여지|여겨지|하는 것이 중요|결론적으로|주목할 만|라고 할 수 있|것으로 보인다"),
    ("상투어(한)", r"패러다임|새로운 지평|이정표|혁신적|획기적|다양한|효과적으로|핵심적인|자리매김|시사하는 바"),
    ("상투어(영)", r"(?i)\b(delve|tapestry|testament|pivotal|crucial|robust|seamless(ly)?|leverag\w*|empower\w*|foster\w*|showcas\w*|underscor\w*|intricate|meticulous\w*|vibrant|landscape|realm|multifaceted|unlock\w*|elevat\w*|game[- ]chang\w*|cutting[- ]edge|the only)\b"),
    ("연결어(영)", r"(?m)^\s*(Additionally|Moreover|Furthermore|In conclusion|Overall|Ultimately),"),
    ("-ing 꼬리", r"(?i),\s+(highlighting|underscoring|reflecting|emphasizing|showcasing|fostering|ensuring|enabling|making it)\b"),
    ("듣는 사람에게", r"(?i)hope (this|it) helps|let me know|도움이 되(셨|었)?길|궁금한 점"),
    ("얼버무림", r"(?i)it'?s (important|worth) (to note|noting)|일반적으로|어느 정도"),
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
    print(f"\n{total}곳" if total else "걸린 곳 없음")
    print("기계로 못 잡는 것(세 개 나열, 제목 문장, 비유, 숫자 크게, 회색 작은 글씨, 같은 대상 바꿔 부르기)은 직접 읽고 본다.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
