# no-ai-tells

An [agent skill](https://agentskills.io) that finds and fixes the patterns that make Korean and English writing, slides and posters read as AI-written.

It covers negative contrast ("not X but Y", "A가 아니라 B"), dashes, Korean translationese, words AI overuses (delve, robust...), references only the writer understands, oversized numbers and more. The full list is in [`SKILL.md`](skills/no-ai-tells/SKILL.md).

## Install

```bash
npx skills add seolcu/no-ai-tells -g
```

It installs into the agents you pick from those on your machine (Claude Code, Codex, Cursor, Gemini CLI, Copilot and others). It needs Node.js 22.20 or later. Without `-g` it installs into the current project only. If you install another agent later, run the command again.

Update with `npx skills update -g`, remove with `npx skills remove -g no-ai-tells`.

To install by hand:

```bash
git clone https://github.com/seolcu/no-ai-tells ~/no-ai-tells
mkdir -p ~/.claude/skills
ln -s ~/no-ai-tells/skills/no-ai-tells ~/.claude/skills/no-ai-tells
```

For agents other than Claude Code, replace `~/.claude/skills` with that agent's skills folder. On claude.ai, zip the `skills/no-ai-tells` folder and upload it under Skills in Settings.

## Usage

Ask the agent to "remove AI tells", or run `/no-ai-tells` in Claude Code. You can also run the check script on its own:

```bash
python3 skills/no-ai-tells/scripts/check.py draft.md poster.html
```

The script finds only what a string match can catch, such as dashes and translationese. It reads text files (txt, Markdown, HTML), so export .pptx, .docx and .pdf files to text first. In Markdown it skips code (fenced, indented and inline), HTML comments, link URLs and table delimiter rows.

Run its tests with `python3 -m unittest discover -s tests`.

## Sources

The Wikipedia "Signs of AI writing" list (WikiProject AI Cleanup), examples of Korean AI writing, and corrections I've received myself.

## License

MIT, see [LICENSE](LICENSE).
