# stock-analysis

A Claude Code skill that picks the top 3 Indian stocks per sector. Five independent analyst agents each rank stocks, the skill scores them with sector-specific weights, and a governance agent vetoes risky names.

> Not SEBI-registered investment advice. For research and learning only.

## What it does

- **Phase 0, data:** fetches live sector and stock lists from [Zerodha's sector pages](https://zerodha.com/markets/sector/), including ticker, market cap and PE. Each sector's universe is the top 15 by market cap plus up to 10 mid/small caps.
- **Phase 1, diverge:** runs 5 scoring subagents in parallel. Each sees only the raw data, none sees another's output, and each ranks its top 5 per sector.

  | Agent | Lens |
  |---|---|
  | SA1 | Macro & policy (RBI, budget, PLI, PSU policy, commodity cycles, FII flows) |
  | SA2 | Competitive moat (size alone doesn't count) |
  | SA3 | Quality (ROE/ROCE, growth, debt, cash conversion), ignoring price |
  | SA4 | Valuation (PE vs own history and peers, PEG, value traps) |
  | SA5 | Market signal (news, analyst moves, price momentum) |

- **Phase 2, converge:**
  - Rank points (5 for #1 down to 1 for #5) times a lens weight that depends on the sector group (cyclical, policy-driven, compounders, financials & networks), giving a 0–100 score
  - Picks backed only by training data score at half points
  - Stocks with PE above 200 or no earnings are excluded as speculative
  - SA6 (governance) checks the top 6 per sector for promoter pledging, auditor flags, enforcement action, related-party deals, group contagion and PSU policy risk, and vetoes or flags them
- **Output:**
  - A final table: sector, rank, ticker, score, each lens's rank, governance status and reasoning
  - Weights used, vetoed stocks, low-conviction picks, runners-up, a large-cap bias check and data limitations
- Marks every claim `[LIVE: source]` or `[TRAINING DATA]`. It never makes up numbers.

## Install

```bash
git clone https://github.com/afrin-zeba/claude-skills.git
cd claude-skills
cp -r stock-analysis ~/.claude/skills/
```

## How to run

- `/stock-analysis`
- Or ask, for example: "top 3 stocks per sector India" or "sector-wise stock recommendations"
- Takes about 10–15 minutes. It needs web fetch and subagents, so run it in Claude Code.
- At the end it offers to save the results as a `.md` file.

## Files

- `SKILL.md`: the skill's instructions, scoring weights and the 6 agents' prompts
