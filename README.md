# no-ai-tells

한국어·영어 글과 슬라이드, 포스터에서 AI 티가 나는 패턴을 찾아 고치는 [에이전트 스킬](https://agentskills.io).

부정 대비("A가 아니라 B", "not X but Y"), 줄표, 번역투, AI 단골 단어(delve, robust...), 크게 키운 숫자 같은 것을 다룬다. 전체 목록은 [`SKILL.md`](skills/no-ai-tells/SKILL.md).

## 설치

```bash
npx skills add seolcu/no-ai-tells -g
```

설치된 에이전트(Claude Code, Codex, Cursor, Gemini CLI, Copilot 등) 중 고른 곳에 넣는다. Node.js 22.20 이상이 필요하다. `-g`를 빼면 지금 프로젝트에만 설치된다. 에이전트를 새로 설치했으면 이 명령을 다시 실행한다.

업데이트는 `npx skills update -g`, 삭제는 `npx skills remove -g no-ai-tells`.

직접 넣으려면:

```bash
git clone https://github.com/seolcu/no-ai-tells ~/no-ai-tells
mkdir -p ~/.claude/skills
ln -s ~/no-ai-tells/skills/no-ai-tells ~/.claude/skills/no-ai-tells
```

Claude Code가 아니면 `~/.claude/skills`를 그 에이전트의 스킬 폴더로 바꾼다. claude.ai에서는 `skills/no-ai-tells` 폴더를 zip으로 묶어 설정의 Skills에 올린다.

## 쓰기

"AI 티 없애줘"라고 하거나 Claude Code에서 `/no-ai-tells`를 입력한다. 검사 스크립트만 따로 돌릴 수도 있다.

```bash
python3 skills/no-ai-tells/scripts/check.py 글.md 포스터.html
```

스크립트는 줄표, 번역투처럼 문자열로 잡히는 것만 찾는다.

## 출처

Wikipedia "Signs of AI writing"(WikiProject AI Cleanup) 목록, 한국어 AI 글 사례, 직접 겪은 지적.
