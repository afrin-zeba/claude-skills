# harness

An agent skill that makes any repo ready for AI coding agents with the smallest useful setup. Works with any agent: Claude Code, Codex, Cursor, Copilot, Gemini CLI and others.

## What it does

- Reads your repo: stack, folders, real run/test/lint commands, env vars.
- Writes these files:
  - **`AGENTS.md`**: the file most agents read automatically. It covers:
    - what the app is
    - the commands: setup, run, sample data, and the check that must pass before "done"
    - the rules agents must follow
    - an **Ask first** list: dependencies, database schema, auth or payments, deleting files, CI
    - **Gotchas**: known traps in the repo
  - **`docs/ARCHITECTURE.md`**: the folders, how a request flows and which way imports go.
  - **`README.md`**: Setup, Run, Test and Structure sections, added to yours if it exists.
  - **`.github/workflows/ci.yml`**: runs the check command on every push and pull request, and scans for leaked secrets with gitleaks. This makes the rules enforced, not just written down.
  - **`docs/plans/`** (optional; it asks): one plan file per multi-step task, so work can continue across sessions or agents.
- Adds only if needed: `.env.example`, plus `CLAUDE.md` or `GEMINI.md` as one-line pointers to `AGENTS.md` if you use those agents.
- Shows the plan and asks once before writing. It never overwrites your text and never invents commands (it writes `TODO` instead).
- Runs your check command once and reports the result.

## Example

An interview-prep web app (Next.js) after running the skill. `+` = added, `~` = updated.

```
interview-prep-app/
├── src/
│   ├── app/              # pages: question bank, mock session, results
│   ├── lib/              # questions.ts, scoring.ts
│   └── db/migrations/
├── tests/
├── package.json
├── AGENTS.md             + commands, rules, ask-first, gotchas for any agent
├── docs/
│   ├── ARCHITECTURE.md   + folders, request flow, import rules
│   └── plans/README.md   + plan template (optional)
├── .github/workflows/
│   └── ci.yml            + runs the checks + secret scan on every push
├── README.md             ~ adds Setup / Run / Test / Structure
├── .env.example          + DATABASE_URL, OPENAI_API_KEY (names only)
└── CLAUDE.md             + one line: @AGENTS.md (only if you use Claude Code)
```

## Install

```bash
npx skills add afrin-zeba/claude-skills   # pick "harness"; installs for most agents
```

Or copy the folder into your agent's skills folder, for example `~/.claude/skills/` for Claude Code.

## How to run

- Go into your project folder, then run `/harness` or ask your agent to "make this repo agent-ready".
- Approve the plan.
- Afterwards:
  - Turn on branch protection in GitHub ("require status checks to pass") so CI blocks bad merges.
  - Whenever an agent gets something wrong, add a line to the Rules or Gotchas in `AGENTS.md`. Agents are also told to suggest these lines themselves.
