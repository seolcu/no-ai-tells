---
name: no-ai-tells
description: Finds and fixes the patterns that make writing, slides, posters and documents read as AI-written, in Korean and English. Use when asked to "remove AI tells", "make this not sound like AI", "de-slop", "AI 티 없애줘", "AI 패턴 빼줘" or "사람이 쓴 것처럼", and when writing or polishing anything that goes to other people (messages, submissions, presentation material). Apply the same rules to new writing from the start.
---

# No AI tells

Avoid the patterns below when writing or editing. One of them alone doesn't make a text AI-written, but several together give it away at once.
Most fixes are the same: **replace it with a concrete fact (a name, number, date or source), or delete it.**

## Steps

1. Read the whole target (text, HTML, Markdown, slide source).
2. Find what to fix with the lists below. Run `python3 <skill folder>/scripts/check.py <file>` first for what a script can catch. The skill folder is the one this SKILL.md is in, not the user's project. The script reads text files (txt, Markdown, HTML), so export the text of a .pptx, .docx or .pdf to a temporary file first. If the script can't run, use the lists alone and say so in step 8.
3. Treat one complaint as a whole class. When the user points out a single sentence, search the entire document and everything paired with it (slides, script, Q&A, report) for the same problem and fix all of it.
4. Fix it. Keep the meaning and the facts. Don't invent facts to fill a gap (if there is no concrete example, shorten the sentence).
5. Read it once more from the top as a first-time reader (section 6). List every label, name, symbol and number, and check that each is explained where it first appears.
6. Check the new text against what was already settled: agreed terms, register, things the user had removed. Rewriting for clarity tends to bring back casual wording and translations the user rejected.
7. Run `check.py` again and confirm that whatever remains is intended.
8. Say briefly what you changed and why.

## 1. Sentence structure

- **Negative contrast (the most common)**: "not X but Y", "It's not just X, it's Y", "not only... but also", "Y rather than X", and in Korean "A가 아니라 B", "A가 아닌 B", "단순히 A가 아니라 B", "A라기보다 B", "A일 뿐 아니라 B도", and the "X and Y are different" form ("A를 아는 것과 B를 아는 것은 다르다"). Write only what you mean (Y): "A는 B까지 알아야 쓸 수 있다".
- **Repeated negation, then the punchline**: "It's not talent. It's not luck. It's consistency." Write only the conclusion.
- **Mechanical groups of three**: three adjectives, nouns or verbs lined up for rhythm ("fast, safe and easy", "explains, fixes and protects"). A list of facts that really has three items is fine. If it's there for rhythm, cut it to two or make one item concrete. Be suspicious when every bullet list has three items.
- **"-ing" tails**: "..., highlighting its importance", "..., reflecting broader trends", "underscoring", "fostering", "showcasing". Delete them.
- **Asking and answering yourself**: "So why does this happen? Because..." Give the answer directly.
- **One sentence per line**: a line break after every sentence for dramatic rhythm. Join them into paragraphs.
- **Missing transitions (choppy sentences)**: consecutive sentences stacked with no connectors, so each one cuts off before the next. Link them with plain connectors ("so", "but", "though", "because", and in Korean connective endings like "~해서", "~는데", or "다만", "이에", "하지만" in formal writing and "그래서", "그런데" in casual writing). Skip stiff ones like "Moreover" or "결론적으로".
- **Uniform sentence length**: every sentence 15 to 20 words, every bullet the same length and shape. Vary them.
- **Chained clauses**: three or more clauses strung together with commas ("~하고, ~하고, ~했고, ~했습니다"). Split it where the subject or the time changes.
- **Announcing a counted set**: "이 경험으로 두 가지 원칙을 갖게 되었습니다", "세 가지 교훈", "three key takeaways". The count and a label like "원칙" make it sound staged. State the lessons themselves.
- **Avoiding "is" and "has"**: "serves as", "stands as", "boasts", "features" where "is" or "has" would do. In Korean, "~의 역할을 한다" or "~로 자리매김했다" where "~다" would do.
- **Prose endings in Korean notes**: in notes, summaries, minutes and bullet lists, a run of sentences ending in "~한다", "~이다" or "~했다" reads as AI-written. Write them in 개조식: end with "~함", "~음", "~임", or a noun ("teacher 라벨 일부를 현장 담당자가 확인함", "추가 GPU 없음"). Keep "~다" in running prose such as a report body, an essay or a cover letter.

## 2. Words and phrases

- **Inflated significance**: "pivotal moment", "testament to", "plays a vital role", "reshaping the landscape", and in Korean "중요한 이정표", "새로운 지평", "패러다임 전환". Say what changed and by how much, with numbers, or delete it.
- **Words AI overuses in English**: delve, tapestry, testament, pivotal, crucial, robust, seamless, leverage, empower, foster, enhance, showcase, underscore, highlight, intricate, meticulous, vibrant, landscape, realm, multifaceted, navigate, unlock, elevate, game-changing, cutting-edge, "the only", "Additionally,", "Moreover,", "Furthermore,", "In conclusion,", "Overall,", "Ultimately,".
- **Korean translationese and stock phrases**: "~를 통해" (use "~로"), "~에 있어서" (use "~에서" or "~할 때"), "~에 대해" (drop it when it adds nothing), "~되어진다/보여진다" (double passive; use "~된다/보인다"), "~하는 것이 중요하다", "결론적으로", "주목할 만하다", "다양한", "효과적으로", "혁신적인", "획기적인", "핵심적인", "시사하는 바", "~라고 할 수 있다", "~것으로 보인다" (hedging without evidence).
- **Calqued Korean noun pairs**: word-for-word renderings of English noun+noun or possessive phrases ("사람 라벨" for human label, "사람의 시간" for human time, "오류 라벨" for error label). Unpack them with a modifier or verb ("잘못된 라벨", "담당자가 시간을 들여야 하고"), or use the term the field uses and gloss it once at first use ("사람이 직접 단 라벨, 즉 휴먼 라벨"). Established Korean compounds are fine.
- **Stacked nominalizations with "의"**: packing an action into a noun phrase joined by "의" ("오류 라벨의 학습과", "영상의 클라우드 전송을"). Rewrite as a verb clause with an object ("잘못된 라벨을 학습하는 일과", "영상을 클라우드로 보내는 것을"). Ordinary "의" between nouns ("데이터의 분포", "정확도의 평균") is fine.
- **Inanimate subjects with passive verbs**: English-style sentences where an error, concept or problem takes a passive or abstract verb ("이 오류가 학습되고, 측정되지 않고", "Golden model 의존은 후속 연구에도 남아 있습니다"). Name who acts and use an active verb ("엣지 모델이 이 오류까지 학습하는데 평가에서는 드러나지 않고", "후속 연구도 golden model에 의존하는 문제는 그대로입니다"). Ordinary passives where the actor does not matter ("모델이 학습된 뒤") are fine.
- **Abstract noun endings**: ending a clause on a vague noun like "~다는 의미가 있습니다" or "~에 주는 영향입니다" when a specific noun or verb says what you mean (replace "운영한다는 의미가 있습니다" with "운영할 수 있다는 장점이 있습니다", and "이 문제들이 논문의 결론에 주는 영향입니다" with "이 문제들을 고려해 논문의 결론을 다시 살펴봤습니다"). Read the sentence aloud: if it sounds like translated English rather than how you would explain it directly, rebuild it around the actor and the verb.
- **Spoken register in formal Korean**: in a submission, report, cover letter, slide deck or technical presentation, sentence-opening "그런데", "근데", "그래서" and casual words ("~를 잘 아는", "되게", "엄청") read as spoken. Avoiding stiff translationese can also swing too far into casual everyday verbs and phrasing: use "제외하다" instead of "빼다/뺌/뺀", "동일한 오답을 내다" instead of "같이 틀리다", "포함하다" instead of "집어넣다", "측정하다" instead of "재다", "집계하다" instead of "세다", "누락되다" instead of "빠지다", and "다만", "이에", "따라서" instead of "그런데", "그래서". Keep one ending style too: don't mix "~하였고" with "~했고".
- **Hedges and disclaimers**: "it's important to note", "based on available information", and in Korean "일반적으로", "어느 정도". If you are sure, state it; if you don't know, say so.
- **Volunteered shortcomings**: "아직 실험은 하지 않았습니다", "(실험 전)", "we did not implement this" when nobody required or expected it. It presents a normal scope as a defect. State what the work does and what comes next ("~로 평가할 계획입니다"). The wording must still make clear that a plan is a plan and an estimate is an estimate, and a limit that changes how a result should be read stays in.
- **Vague attribution**: "Experts argue", "Studies show", and in Korean "전문가들은", "연구에 따르면". Name the actual source or delete it.
- **Calling one thing by many names**: don't switch between "Hostveil", "the tool", "the solution" and "the platform", or between "엣지 모델" and "작은 모델". Pick one term per concept and use it consistently across the whole document and any paired materials (slides, script, Q&A, report). The same goes for one term in two scripts ("Blue Team" in one paragraph, "블루팀" in the next) or two near-synonyms for one thing ("LLM" and "AI").
- **The same word in neighboring sentences**: "하나의 흐름으로 ... 하나의 문서로 ... 하나의 기준으로". Drop it where it adds nothing ("한 흐름으로", "문서로").
- **Metaphors and figurative phrasing**: avoid both grand metaphors ("data is the new oil", "a security shield", "a digital compass") and subtle figurative or idiomatic expressions in formal and technical Korean (replace "사람 손 없이" with "사람의 개입 없이", "한쪽으로 틀리는" with "반복적으로 틀리는", and drop idioms like "발목을 잡다" or "벽에 부딪히다"). State the literal behavior or mechanism directly. Keep a metaphor only when the source material itself uses it, and explain it right away.
- **Translating or paraphrasing domain terms**: keep original names (terms from papers, product feature names, words the industry uses in English). Translate only where a domain translation is already in wide use, and use that established term instead of a literal or casual paraphrase (use "엣지 모델" instead of "작은 모델", "사람의 개입" instead of "사람 손"). A word-for-word rendering can also sound odd outside its field: "추론과 재학습의 GPU 경쟁" (GPU contention) reads better as "추론과 재학습의 GPU 배분".
- **Talking to the reader**: "I hope this helps", "Let me know", and in Korean "도움이 되셨길 바랍니다", "궁금한 점이 있으면". Delete them.
- **Closing summary**: restating the text at the end with "In summary" or "What matters in the end is", or in Korean a last sentence that repeats the opening goal ("...를 바탕으로 ... 전문가로 성장하겠습니다"). Delete it and end on the last concrete point.

## 3. Punctuation and symbols

- **Dashes (—, –)**: use a comma, period, parentheses or colon instead. Two sentences joined by a dash can usually be split into two sentences.
- **Arrows (→, ⇒)**: in running text, use words such as "so" or "if". Use them only when a diagram shows an actual flow (drawing lines beats arrow characters).
- **Unneeded symbols**: ·, ≈, ✓, ✔, ★, • used as decoration, and emoji (especially before headings and bullets). Delete them.
- **Too much bold**: bold in every sentence, every bullet in "**Title**: description" form. Keep it for the one or two places nobody may miss.
- **Curly quotes (“ ” ’)**: match them to the straight quotes used elsewhere.

## 4. Headings and structure

- **Topic-dump slides and sections (no single message)**: piling every related fact onto one slide or section to "cover the topic" leaves the audience guessing what the point is (often called information dumping, as opposed to the one-message-per-slide or governing-thought principle). Before writing each slide or section, decide its one governing message as a design constraint, then keep, reorder, split, add or cut content so every element on the page serves that single point. Don't paste a "핵심 요약" or "Key takeaway" banner onto an unfocused list; when every item points to the same message, the audience understands it without being told.
- **Flat comparison tables**: six rows of equal weight when one difference is the point. Put the deciding rows first and set them apart, and cut rows nobody will use.
- **One comparison split in two**: rows with the same columns divided into two tables or boxes with no stated reason, so readers look for a difference that isn't there. Keep one table, and split only when the parts have names that explain the split.
- **Headings as sentences**: "Why Security Matters More Than Ever", "보안은 더 이상 선택이 아니다". Use short nouns ("Problem", "Market", "문제", "해결 방법").
- **Title Case in English headings**: "Core technical concept", not "Core Technical Concept" (unless the document has its own rule).
- **Template structure**: an opening summary, "The importance of ...", "Challenges and opportunities", "Future outlook" sections. Don't make a section that has nothing in it.

## 5. Design (slides, posters, web pages)

- **Oversized numbers for emphasis**: 60 to 80 pt number cards, a giant "3x faster". Put figures in body-size sentences, tables or charts.
- **Small grey text everywhere**: every description, caption and subtitle in light grey small type. Text people need to read gets the body color and size.
- **Boxes and cards everywhere**: every piece of content in a rounded card with a shadow or a colored background, a colored bar beside each text box. Separate content with thin lines and whitespace.
- **Emphasis with no reason**: the accent color or a filled box on one of several equal items, or on something other than the page's main point. Highlight at most one thing per page, its conclusion or starting point. If nothing qualifies, highlight nothing. When a result gets lost in its box, set that one phrase in bold within the body text; coloring every box or turning the titles into slogans ("정확도 최대 29% 향상") makes it worse.
- **Uneven spacing and sizes**: padding, gaps, title sizes, icon sizes and row heights that differ from box to box or page to page. Set one value for each and measure the rendered result instead of judging by eye.
- **A source line on every slide**: when the references are listed at the end, keep a source only on a borrowed figure or table.
- **Common decoration**: purple-blue gradient backgrounds, italic serif ornaments on a cream background, an icon or emoji before every heading, illustrations that mean nothing.
- **Every bullet the same length and shape**: let each be as long as its content.

## 6. Reader context (insider references)

AI writes from everything it read and decided while working, and forgets that the reader saw none of it. The text is correct and still can't be followed. Read it as someone who has only this document, in order, and fix every place where they would ask "what is that?".

- **Labels nobody defined**: "원인 1", "Option B", "Phase 2", "the second issue" used as if known, because the numbering came from a memo, a chat or an earlier draft. Introduce the whole set once with a name for each item, then repeat the name with the number ("문제 3 GPU 배분이 왜곡됨"). If the number does no work, use only the name.
- **Invented shorthand**: phrases coined while working, such as "사람 기준", "the strict path" or "약한 카메라". Write out what it stands for ("사람이 단 라벨로 평가한 정확도", "golden model이 자주 틀리는 카메라").
- **Names, acronyms and symbols without an introduction**: a system, dataset, metric or variable that appears once with no hint of what it is. Add a few words at first use ("맑은 주간 영상인 Cityscapes"), and keep the detail: deleting a name because readers may not know it also deletes the condition behind a number ("V100 한 장의 41%" became "GPU 한 장의 41%"). Say what it is instead ("Ekya 실험에 사용한 서버용 GPU V100"). Drop a name only when it carries no information. Define a variable again when it returns several slides later.
- **Use before introduction**: slide 10 relies on something slide 11 introduces. Reordering and editing cause this, so check again after moving things.
- **Compressed to the point of code**: noun strings only the author can unpack ("정오 구간별 일치율 동일, 우연한 정답 제외"). Write it as a plain statement, even if it takes one more line.
- **Hidden assumptions and bare numbers**: a figure with no unit, baseline, dataset or condition, or an estimate whose inputs the writer chose and didn't say so. State what it is compared with and which inputs are assumed.
- **A result told from the other side**: "uniform scheduler는 GPU 4배 필요" on a page about the new system's strengths. Someone half listening can't tell whether it is a strength or a weakness, or which system is the old one. Make the system being presented the subject and say what the baseline is ("기존 균등 배분 방식의 GPU 4분의 1로 같은 정확도").
- **Leftovers from the work**: "as discussed", "수정된 버전", "기존 안과 달리", answers to feedback the reader never saw, or an opening that assumes the audience heard an earlier talk. Check what they have actually seen, and describe the current state only.

Explain for the actual audience. Terms they use every day need no gloss, and a definition on every noun is its own AI tell. The same rules apply to your reply to the user: don't report with file nicknames, labels or finding numbers they haven't seen.

## 7. Content

- **Turning specifics into generalities**: "many users", "across various fields" instead of the actual numbers and names. Don't delete a specific fact that's in the original.
- **Filling in**: numbers without a source, made-up examples, placeholders like "[Name]". Don't write what you don't have.
- **Stacking counts**: "3일간 30팀 90명 중", "12개 항목", "15단계 시나리오", "40쪽 분량의 보고서" piled up to sound concrete. A number stays only when it changes how the reader judges the claim (a result, a scale that matters). Otherwise keep the fact and drop the count.
- **Claims the source doesn't back**: polishing tends to sharpen claims. When the text describes a real event (a report, a case, a project), check each factual claim against the source document, and soften or delete what it doesn't support.
- **Parts that contradict each other**: one page says a number can't be trusted and the next treats it as settled, or the text names a problem and the plan never covers it. Compare claims, limits and plans across the whole document.

## Keep in mind

- A word on these lists stays if it's right in context (for example a feature set that really has three items, arrows in code or formulas, quotations).
- Terms and formatting rules set by the user or the document come first.
- "Replace it with a number" doesn't mean "add numbers". One number that matters beats several that don't.
- If a fix comes out longer than the original, look at it again. It should usually get shorter.

## References

- Wikipedia: Signs of AI writing (WikiProject AI Cleanup), https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- Korean translationese examples: double passive, "~를 통해", "~에 있어서", one sentence per line, calling one thing by many names (elegant variation)
