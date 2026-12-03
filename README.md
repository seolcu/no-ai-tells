# no-ai-tells

글, 슬라이드, 포스터에서 AI가 쓴 티가 나는 패턴을 찾아 고치는 Claude Code 스킬. 한국어와 영어.

부정 대비("A가 아니라 B", "not X but Y"), 줄표, 화살표, 기계적인 세 개 나열, 번역투("~를 통해", "~에 있어서"), AI 단골 단어(delve, robust, seamless...),
문장으로 된 제목, 크게 키운 숫자, 비유, 불필요한 특수문자·이모지, 전문 용어의 불필요한 번역, 회색 작은 글씨 남용 등을 다룬다. 전체 목록은 `skills/no-ai-tells/SKILL.md`.

## 설치

[Agent Skills](https://agentskills.io) 표준 형식(`SKILL.md`)이라 Claude Code 말고도 Codex, Cursor, Gemini CLI, GitHub Copilot 같은 에이전트에서 쓸 수 있다.

### npx skills (권장)

```bash
npx skills add seolcu/no-ai-tells -g
```

[vercel-labs/skills](https://github.com/vercel-labs/skills) CLI가 지금 설치된 에이전트를 찾아 보여 주고, 고른 곳에 넣어 준다(Node.js 22.20 이상). `-g`는 모든 프로젝트에서 쓰는 사용자 설치이고, 빼면 지금 프로젝트에만 설치된다.

- 원본은 `~/.agents/skills/no-ai-tells/` 한 곳에 받고, 에이전트마다 링크를 건다(Claude Code는 `~/.claude/skills/no-ai-tells`).
- 나중에 다른 에이전트(Codex CLI 등)를 설치하면 같은 명령을 한 번 더 실행해 그 에이전트도 고른다. 새로 설치한 에이전트에 자동으로 들어가지는 않는다.
- 확인 `npx skills ls -g`, 업데이트 `npx skills update -g`, 삭제 `npx skills remove -g no-ai-tells`.

### 직접 넣기

```bash
git clone https://github.com/seolcu/no-ai-tells ~/no-ai-tells
mkdir -p ~/.claude/skills
ln -s ~/no-ai-tells/skills/no-ai-tells ~/.claude/skills/no-ai-tells
```

`~/.claude/skills` 자리에 쓰는 에이전트의 스킬 폴더를 넣는다(예: Codex `~/.codex/skills`, Copilot `~/.copilot/skills`, Gemini CLI `~/.gemini/skills`. 경로는 각 도구 문서에서 확인).

### claude.ai

`skills/no-ai-tells` 폴더를 zip으로 묶어 설정의 Skills에 올린다.

설치 뒤 "AI 티 없애줘"라고 하거나 Claude Code에서 `/no-ai-tells`로 부른다.

## 기계 검사만 따로

```bash
python3 skills/no-ai-tells/scripts/check.py 글.md 포스터.html
```

줄표, 화살표, 특수문자, 부정 대비, 번역투, 상투어처럼 문자열로 잡히는 것만 찾는다. 세 개 나열, 제목 문장, 비유, 디자인 문제는 직접 읽고 본다.

## 출처

Wikipedia "Signs of AI writing"(WikiProject AI Cleanup) 목록과 한국어 AI 글 사례 글, 직접 겪은 지적을 모았다.
