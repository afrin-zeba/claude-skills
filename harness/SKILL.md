---
name: harness
description: Make a repo agent-ready with a small, real harness — AGENTS.md (rules, ask-first boundaries, gotchas any coding agent reads), docs/ARCHITECTURE.md (how the app fits together), a README with setup/run/test, a CI workflow that runs the checks and scans for secrets, and optional docs/plans/ — so Claude Code, Codex, Cursor, Copilot or any other agent can work in it reliably. Works on existing code or an empty folder. Use when the user types /harness, or says "harness this repo", "make this repo agent-ready", "set up AGENTS.md", or asks to structure a repo so AI coding agents work well in it.
---

# Harness

Give coding agents four things: **rules** (AGENTS.md), a **map** (ARCHITECTURE.md), **one command that says "done"** (AGENTS.md + README), and **enforcement** (CI runs that command and a secret scan). Nothing else.

When an agent later makes a mistake, add one line to AGENTS.md (Rules or Gotchas) so no agent repeats it.

## Rules for you

- Never invent commands. Use only what the repo actually has (package.json scripts, Makefile, pyproject, CI). Missing → write `TODO: add <lint|test> command`.
- Never overwrite user files. Existing file → add only missing sections, between `<!-- harness:start -->` and `<!-- harness:end -->` so re-runs replace in place.
- Keep AGENTS.md under 60 lines. Link to ARCHITECTURE.md instead of explaining there.
- Don't commit, push or install anything unless asked.

## Steps

1. **Check the folder.** Refuse to run in the home directory or `/`. Uncommitted changes → mention it, don't block.
2. **Read the repo.** Stack, package manager (from the lockfile), main folders, run/test/lint commands, env vars used, any existing AGENTS.md / CLAUDE.md / README / docs. Empty folder → ask the stack and use its standard commands.
3. **Show the plan and ask once:** files to create or update, the rules and gotchas you'll put in AGENTS.md (inferred from the code), whether they want `docs/plans/` (suggest yes for bigger apps or multi-session work), and which agents they use if CLAUDE.md or GEMINI.md would be needed.
4. **Write the files** (templates below).
5. **Verify:** run the check command once and report the real result. Failing checks are findings — list them, don't fix product code unasked.
6. **Summary:** files written, TODOs left, and two tips:
   - Turn on GitHub branch protection ("require status checks to pass") so CI actually blocks bad merges.
   - Agent got something wrong → add a line to AGENTS.md Rules or Gotchas.

## Files

| File | When |
|---|---|
| `AGENTS.md` | Always. Codex, Cursor, Copilot, Windsurf and most agents read it natively. |
| `docs/ARCHITECTURE.md` | Always for existing code. Empty folder → skip until there's code. |
| `README.md` | Always. Create, or add missing Setup / Run / Test / Structure sections. |
| `.github/workflows/ci.yml` | Repo is on GitHub (or `.github/` exists). If CI already exists, add only the missing check / secret-scan steps, with approval. |
| `docs/plans/README.md` | Only if the user said yes in step 3. |
| `.env.example` | Only if code reads env vars and none exists. Names only, never values. |
| `CLAUDE.md` → `@AGENTS.md` | Only if they use Claude Code. If it already has rules, offer to move them into AGENTS.md. |
| `GEMINI.md` → `@./AGENTS.md` | Only if they use Gemini CLI. |

Also make sure `.env` is in `.gitignore` (append if missing).

### AGENTS.md

```markdown
<!-- harness:start -->
# {{Project}}

{{One sentence: what the app does.}} See docs/ARCHITECTURE.md for how it fits together.

## Commands
- Setup: `{{install command}}`
- Run: `{{dev command}}`
- Sample data: `{{seed command}}`  ← only if the repo has one; else `TODO: add a seed command so the app can be tried end to end`
- Check (must pass before you say you're done): `{{lint && typecheck && test, chained with &&}}`

## Rules
- {{Inferred, e.g. "UI never imports from src/db. Go through src/api."}}
- {{e.g. "Every new API route gets a test in tests/api/."}}
- {{e.g. "Never edit old migrations. Add a new one."}}
- New code follows the pattern in {{path/to/good/example}}.
- Never read or commit `.env`. New env vars go in `.env.example`.
- Multi-step task? Write a plan in docs/plans/ first and tick steps as you go.  ← only if docs/plans/ was added

## Ask first
Stop and ask before you:
- add, remove or upgrade a dependency
- change the database schema or write a migration
- touch auth, payments or permissions code
- delete files or change CI / deploy config

## Gotchas
- {{Known traps found in the repo, e.g. "Uses pnpm, not npm." / "Restart the dev server after editing .env." / "Tests need Docker running."}}

When the user corrects you, propose a one-line addition to Rules or Gotchas so the next agent doesn't repeat it.
<!-- harness:end -->
```

### docs/ARCHITECTURE.md

```markdown
# Architecture

## Folders
- `{{dir}}/` — {{what lives here}}
- `{{dir}}/` — {{…}}

## How a request flows
{{e.g. Page (src/app) → API route (src/api) → service (src/lib) → database (src/db)}}

## Rules
- Imports go one way: {{ui → api → db}}.
- Data: {{main entities/tables, one line each}}.
```

### .github/workflows/ci.yml

```yaml
name: CI
on: [push, pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0   # full history for the secret scan
      # Secret scan: fails if an API key or password was committed.
      - uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      - {{setup step for the stack, e.g. uses: actions/setup-node@v4 with node-version from the repo}}
      - run: {{install command}}
      - run: {{check command}}
```
GitHub organisation repos need a free gitleaks licence key (`GITLEAKS_LICENSE` secret); personal repos don't. Mention this in the summary if the repo belongs to an organisation.

### docs/plans/README.md

```markdown
# Plans

One file per multi-step task, e.g. `docs/plans/add-mock-interview-timer.md`. Agents read it to pick up where the last session stopped. Delete or move it to `done/` when finished.

## Template

# {{Task}}
Goal: {{what the user can do when this ships}}

## Steps
- [ ] {{step}}

## Done when
- Check command passes
- {{test that proves it}}

## Notes
- {{date}}: {{decision and why}}
```

### README.md sections

```markdown
## Setup
{{install command}}
cp .env.example .env   # if it exists

## Run
{{dev command}}

## Test
{{check command}}

## Structure
See docs/ARCHITECTURE.md. Rules for AI coding agents are in AGENTS.md.
```
