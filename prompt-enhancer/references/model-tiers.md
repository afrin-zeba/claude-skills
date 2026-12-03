# Model Tiers — Cost vs. Capability Decision Tree

Goal: pick the **cheapest model that handles the task at 90%+ quality**.

This file has three parts:
1. **Stable rules** — capability classes + decision tree. Written in classes, not model names, so they survive new releases.
2. **Live lookup** — how to get current models and prices at runtime (preferred source of truth).
3. **Snapshot** — fallback list of concrete models, with a "last verified" date.

---

## Part 1 — Capability Classes (stable)

| Class | What it is | Typical price (in/out per 1M) | Good for |
|---|---|---|---|
| **C0 — Local / tiny open** | Open-weights ≤ ~35B (dense or small MoE), runs on a laptop/single GPU via Ollama, LM Studio, vLLM | Free self-hosted; ~$0.02–0.30 hosted | Q&A, classification, extraction, short summaries, translation, simple code, RAG over supplied context |
| **C1 — Budget API** | Vendor "flash / mini / lite / haiku" models and cheap large open MoEs | ~$0.02–0.50 / $0.10–2 | High-volume general work, structured output, tool calls, long-context summarization, chat |
| **C2 — Mid API** | Vendor "sonnet / pro / mid" models and strong open flagships | ~$0.50–2 / $2–10 | Hard code, multi-step analysis, nuanced writing, multi-doc synthesis, agentic workflows |
| **C3 — Frontier** | Each vendor's top model | ~$2–10+ / $10–50+ | Novel/hard reasoning, large architectural code, high-stakes output, long autonomous agent runs |

Rules of thumb:
- Open-weights models in C1/C2 (DeepSeek, Qwen, GLM, Kimi, Mistral Large, Nemotron) are often **3–10× cheaper** than closed peers at similar quality. Always check them first.
- Prefer models from established providers. Very new or obscure models may be cheap but untested — mention them only as an "also worth trying".
- Batch APIs are usually ~50% cheaper. Mention when the task is offline/bulk.
- Price is a proxy for capability, not proof. For close calls, point the user to a public leaderboard (Artificial Analysis, LMArena) rather than guessing.

---

## Reasoning Effort — Low / Medium / High

Orthogonal to class. Applies only to models with a reasoning/thinking knob (Claude effort levels low/medium/high/xhigh/max, OpenAI `reasoning_effort`, Gemini thinking budget, DeepSeek/Qwen/GLM thinking modes). In live lookup output these have flag **R**.

| Effort | Use when | Cost/latency |
|---|---|---|
| **Low** | Mechanical or single-step: lookup, extraction, formatting, classification, translation, chat | Fastest, cheapest |
| **Medium** | Well-scoped multi-step: standard code gen, RAG synthesis, long-doc summary, light-branching structured data | Default for most real tasks |
| **High** (or above) | Genuinely hard: complex/architectural code, hard math, novel problems, multi-step agent planning, ambiguous specs | Slowest, most expensive — only when needed |

No effort knob on the model → skip the field. Never pick High "to be safe".

---

## Decision Tree by Task Type

Each entry: **Recommend → Runner-up → Ceiling** by class, then effort. Fill in concrete models from the live lookup (Part 2) or the snapshot (Part 3).

### Simple factual Q&A / short answers
C0 → C1 → C2. **Effort:** Low.

### Summarization / extraction (< 16k tokens)
C0 → C1 → C2. **Effort:** Low.

### Summarization / extraction (16k–200k+ tokens)
C1 with ≥ 256k context → C2 long-context → C3. **Effort:** Medium.

### Creative writing / storytelling
C1 → C2 → C3. **Effort:** Low–Medium (Medium for long-form structure/consistency).

### Code generation — simple (< 50 lines, single function, clear spec)
C0 coder-tuned or C1 → C2 → C3. **Effort:** Low–Medium.

### Code generation — complex (architecture, multi-file, debugging, performance)
C2 open-weights coder/flagship → C2 closed → C3. **Effort:** High.

### Complex reasoning / multi-step analysis
C2 open reasoning model (best value) → C2 closed → C3. **Effort:** High.

### Math / formal reasoning
C1/C2 reasoning model (flag R) → C2 → C3. **Effort:** High.

### Structured data generation (JSON, SQL, tables)
C1 with structured-output support → C2 → C2/C3 for complex schemas. **Effort:** Low (Medium if schema needs derivation).

### Multimodal (images + text)
C0/C1 with vision (flag V) → C2 vision → C3. **Effort:** Medium.

### Conversational / chatbot (multi-turn)
C0/C1 → C1 → C2. **Effort:** Low.

### Retrieval-augmented / document Q&A
C0/C1 → C1 → C2 for complex multi-doc synthesis. **Effort:** Low–Medium.

### Long-context processing (> 100k tokens)
C1 with ≥ 1M context → C2 long-context → C3. **Effort:** Medium.

### Translation
C0/C1 (or translation-specialised model) → C1 → C2 for rare languages / technical text. **Effort:** Low.

### Agentic / tool-use / function calling
C1 with tools → C2 → C3 for long multi-step autonomous runs. **Effort:** Medium–High.

---

## When to go open source vs. API

**Open-weights / self-hosted (C0, or open C1/C2 via a host):**
- Simple, high-volume tasks (big savings)
- Data can't leave your infrastructure
- Zero budget, or you already have GPUs

**Closed vendor API (C1–C2):**
- Need SLAs, uptime, zero infra setup
- Need dependable structured output / tool calling out of the box

**Frontier (C3):**
- Task genuinely needs top reasoning
- Errors are costly downstream
- You tested C1–C2 and quality was measurably short

---

## Part 2 — Live Lookup (preferred)

Run the helper script (stdlib Python, no API key):

```bash
python3 ~/.claude/skills/prompt-enhancer/scripts/live_models.py [filters]
```

| Filter | Meaning |
|---|---|
| `--max-in 0.5` / `--max-out 2` | Max $ per 1M tokens (in/out) |
| `--min-ctx 200000` | Min context window |
| `--reasoning` | Only models with an effort knob |
| `--vision` | Only image-capable models |
| `--open` | Only open-weights models |
| `--search claude` | Name/id contains text |
| `--since 2026-06-01` | Only recently added models |
| `--sort new` | Newest first (default: cheapest first) |
| `--include-free` | Include rate-limited `:free` variants |

Map class → filter:
- C0/C1: `--max-in 0.5`  (add `--open` for self-hostable)
- C2: `--max-in 2 --sort price` then drop anything under $0.5 input
- C3: `--search <vendor> --sort new` for each major vendor

Source: OpenRouter's public model list (`https://openrouter.ai/api/v1/models`). Prices are OpenRouter's — usually equal to the vendor's direct price, occasionally a small markup. If the script prints `FETCH_FAILED`, use Part 3.

---

## Part 3 — Snapshot (fallback)

**Last verified: 2026-12-03** (from OpenRouter). Prices are $ per 1M tokens, input / output.
**If today is more than 3 months after this date, tell the user the snapshot may be stale and suggest running the live lookup.**

### C0 — Local / small open-weights
| Model | Price (hosted) | Context | Notes |
|---|---|---|---|
| Gemma 4 26B-A4B | 0.09 / 0.30 | 262k | Small MoE, fast locally |
| Gemma 4 31B | 0.20 / 0.40 | 262k | Dense, strong all-round for size |
| Qwen3.8 27B | 0.06 / 1.96 | 1M | Vision + video input |
| Qwen3.6 35B-A3B | 0.11 / 0.80 | 262k | Small MoE |
| Nemotron 3.5 Lightning 30B-A3B | 0.05 / 0.16 | 1M | Reasoning, long context |
| gpt-oss-20b | 0.17 / 0.36 | 131k | OpenAI open-weights |
| Ministral 3B / 8B / 14B | 0.10–0.20 | 131–262k | Tiny/edge |
| Granite 4.2 8B | 0.06 / 0.15 | 131k | IBM, enterprise-friendly |

### C1 — Budget API
| Model | Price | Context | Open? |
|---|---|---|---|
| Claude Haiku 5.5 | 0.10 / 0.50 | 1M | No |
| GPT-6 Luna | 0.10 / 0.50 | 1.05M | No |
| Gemini 3.1 Flash-Lite | 0.25 / 1.50 | 1M | No |
| DeepSeek V4.1 Flash | 0.05 / 0.48 | 1M | Yes |
| Qwen3.7 Flash | 0.03 / 0.13 | 1M | No |
| Qwen3.8 Flash | 0.15 / 0.47 | 1M | Yes |
| GLM-5.3 Flash | 0.15 / 0.50 | 1M | Yes |
| MiniMax M3.1 Flash | 0.15 / 0.60 | 1M | Yes |
| gpt-oss-120b | 0.03 / 0.19 | 131k | Yes |

### C2 — Mid API
| Model | Price | Context | Open? |
|---|---|---|---|
| Claude Sonnet 5.5 | 2.00 / 10.00 | 1M | No |
| GPT-6.1 Terra | 1.00 / 5.00 | 1.05M | No |
| Gemini 4 Hydrogen | 1.50 / 7.50 | 1M | No |
| Gemini 3.8 Flash | 0.83 / 4.12 | 1M | No |
| DeepSeek V4 Pro | 0.89 / 1.51 | 1M | Yes |
| Mistral Large 4 | 0.70 / 2.10 | 1M | Yes |
| Qwen4 Max | 1.42 / 4.27 | 1M | No |
| GLM-5.4 | 1.40 / 4.40 | 1M | Yes |
| Kimi K3.1 Pro | 0.25 / 8.80 | 1M | Yes |

### C3 — Frontier
| Model | Price | Context | Open? |
|---|---|---|---|
| Claude Opus 5.5 | 4.00 / 20.00 | 1M | No |
| Claude Fable 5.2 | 8.00 / 40.00 | 1M | No |
| GPT-6.2 Sol | 2.00 / 10.00 | 1.05M | No |
| GPT-6.2 Astra | 8.00 / 40.00 | 1.05M | No |
| Gemini 4 Carbon | 4.00 / 20.00 | 1M | No |
| Gemini 4 Neon | 3.00 / 15.00 | 1M | No |
| Grok 4.7 | 2.00 / 6.00 | 500k | No |

Class placement is by price and vendor tiering, not benchmarks. Within a class, check a leaderboard before calling one model "best".

### How to refresh this snapshot (optional)
Only needed so the fallback stays useful. Normal runs use the live lookup.
1. Run `live_models.py --sort new --since <last verified date>`.
2. Add notable new models from major vendors to the right class; remove superseded ones.
3. Update the **Last verified** date.
