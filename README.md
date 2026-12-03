# claude-skills

Custom [Claude Code](https://claude.com/claude-code) skills for interview prep, prompt engineering, stock research and agent-ready repos.

## Skills

| Skill | What it does | Run with |
|---|---|---|
| [role-based-interview-coach](role-based-interview-coach/) | Turns a LinkedIn job description into an interview prep kit: technical, scenario and behavioral questions with model answers, plus a cheat sheet | `/role-based-interview-coach <linkedin-job-url>` |
| [prompt-enhancer](prompt-enhancer/) | Scores a prompt against the PERFECT framework, improves it one change at a time, and recommends the cheapest capable model using live prices | `/prompt-enhancer` |
| [stock-analysis](stock-analysis/) | Picks the top 3 Indian stocks per sector using 5 independent analyst agents (macro, moat, fundamentals, sentiment, momentum) and combines them by vote | `/stock-analysis` |
| [harness](harness/) | Makes any repo ready for AI coding agents: AGENTS.md (rules, ask-first, gotchas), docs/ARCHITECTURE.md, README setup/run/test, and CI that runs the checks and scans for secrets | `/harness` (run inside your project) |

Each skill's folder has its own README with details.

## Install

**All skills:**

```bash
git clone https://github.com/afrin-zeba/claude-skills.git
cp -r claude-skills/*/ ~/.claude/skills/
```

**One skill:**

```bash
git clone https://github.com/afrin-zeba/claude-skills.git
cp -r claude-skills/prompt-enhancer ~/.claude/skills/
```

**Stay up to date (symlink instead of copy):**

```bash
git clone https://github.com/afrin-zeba/claude-skills.git ~/claude-skills
for s in ~/claude-skills/*/; do ln -s "$s" ~/.claude/skills/; done
# later: cd ~/claude-skills && git pull
```

Restart Claude Code after installing. Then type `/` and the skill name, or ask in plain words. For example, "improve my prompt" triggers `prompt-enhancer`.

## Requirements

- Claude Code
- Python 3 for `prompt-enhancer`'s helper script. Standard library only, nothing to install.
- Internet access for skills that fetch web pages (`role-based-interview-coach`, `stock-analysis`, `prompt-enhancer`'s live price lookup)

## Disclaimer

`stock-analysis` is for research and learning. It is not SEBI-registered investment advice.
