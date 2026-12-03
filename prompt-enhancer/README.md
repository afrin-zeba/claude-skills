# prompt-enhancer

A Claude Code skill that scores your prompt against a rubric, improves it one change at a time, and recommends the cheapest model that can handle it.

## What it does

- Scores your prompt on **PERFECT**:
  - **P**ersona
  - **E**xplicit task
  - **R**easoning cue
  - **F**ormat
  - **E**xamples
  - **C**onstraints
  - **T**one / audience
- Shows a scorecard: present, partial or missing for each dimension.
- Suggests improvements one at a time, highest impact first, with the exact text to add. You answer **y/n** to each.
- Builds the improved prompt from the changes you accept and lists what was applied and what was skipped.
- Recommends the **cheapest model that handles the task at 90%+ quality** (Including open source models)
- Includes a runner-up, a ceiling option, a cost estimate and a reasoning-effort level where the model supports one.
- Uses **live model prices** from OpenRouter's public model list, so new releases show up automatically. If the fetch fails, it falls back to a dated snapshot.
- Keeps your intent and wording. It sharpens the prompt rather than rewriting it.

## Install

```bash
git clone https://github.com/afrin-zeba/claude-skills.git
cd claude-skills
cp -r prompt-enhancer ~/.claude/skills/
```

## How to run

- `/prompt-enhancer`, then paste your prompt
- Or ask, for example: "improve my prompt: …", "evaluate this prompt" or "which model should I use for this prompt?"
- Answer `y` or `n` to each suggestion. You can also type your own version of a change.
- Say "show all improvements at once" to skip the one-by-one loop.

## Files

- `SKILL.md`: the skill's instructions
- `references/model-tiers.md`: capability classes, the decision tree by task type, and a dated fallback snapshot of models
- `scripts/live_models.py`: fetches current models and prices (no API key, Python standard library only)

## Keeping models current

- Nothing to maintain: the skill looks up live models and prices on every run.
- The snapshot in `model-tiers.md` (Part 3) is only a backup for when the lookup fails (offline, OpenRouter down, or scripts can't run). If it's older than 3 months, the skill warns the user.
- Optional: to refresh it, run `python3 scripts/live_models.py --sort new --since <last verified date>`, then update Part 3 and its date.
