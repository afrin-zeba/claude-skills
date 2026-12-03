#!/usr/bin/env python3
"""Print a compact, filtered table of current LLMs and prices from OpenRouter's public model list.

No API key needed. Standard library only.

Examples:
  python3 live_models.py --max-in 0.5 --reasoning
  python3 live_models.py --open --min-ctx 200000
  python3 live_models.py --search claude --limit 10
"""
import argparse
import datetime
import json
import sys
import urllib.request

URL = "https://openrouter.ai/api/v1/models"


def price(v):
    try:
        return float(v) * 1e6  # per-token -> per 1M tokens
    except (TypeError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-in", type=float, help="max input $ per 1M tokens")
    ap.add_argument("--max-out", type=float, help="max output $ per 1M tokens")
    ap.add_argument("--min-ctx", type=int, help="min context window (tokens)")
    ap.add_argument("--reasoning", action="store_true", help="only models with a reasoning/effort knob")
    ap.add_argument("--vision", action="store_true", help="only models that accept images")
    ap.add_argument("--open", action="store_true", help="only open-weights models (have a Hugging Face id)")
    ap.add_argument("--search", help="substring match on id or name")
    ap.add_argument("--since", help="only models added on/after YYYY-MM-DD")
    ap.add_argument("--sort", choices=["price", "new"], default="price")
    ap.add_argument("--limit", type=int, default=25)
    ap.add_argument("--include-free", action="store_true", help="include rate-limited ':free' variants")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "prompt-enhancer-skill"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)["data"]
    except Exception as e:  # network down, blocked, schema change
        print(f"FETCH_FAILED: {e}", file=sys.stderr)
        sys.exit(2)

    since = datetime.date.fromisoformat(a.since) if a.since else None
    rows = []
    for m in data:
        mid = m.get("id", "")
        if ":batch" in mid or (":free" in mid and not a.include_free) or mid.startswith("~") or mid.startswith("openrouter/"):
            continue
        p = m.get("pricing", {})
        pin, pout = price(p.get("prompt")), price(p.get("completion"))
        if pin is None or pout is None or pin < 0 or pout < 0:
            continue
        ctx = m.get("context_length") or 0
        mods = m.get("architecture", {}).get("input_modalities", [])
        reasoning = "reasoning" in m.get("supported_parameters", [])
        is_open = bool(m.get("hugging_face_id"))
        created = datetime.date.fromtimestamp(m.get("created", 0))

        if a.max_in is not None and pin > a.max_in: continue
        if a.max_out is not None and pout > a.max_out: continue
        if a.min_ctx and ctx < a.min_ctx: continue
        if a.reasoning and not reasoning: continue
        if a.vision and "image" not in mods: continue
        if a.open and not is_open: continue
        if a.search and a.search.lower() not in (mid + " " + m.get("name", "")).lower(): continue
        if since and created < since: continue

        rows.append({
            "id": mid, "in": round(pin, 4), "out": round(pout, 4), "ctx": ctx,
            "reasoning": reasoning, "vision": "image" in mods, "open": is_open,
            "added": created.isoformat(),
        })

    rows.sort(key=(lambda r: (r["in"] + r["out"])) if a.sort == "price" else (lambda r: r["added"]),
              reverse=(a.sort == "new"))
    rows = rows[: a.limit]

    if a.json:
        print(json.dumps(rows, indent=1))
        return
    print(f"# {len(rows)} models · $ per 1M tokens (in/out) · source: OpenRouter · fetched {datetime.date.today()}")
    print(f"{'model':48} {'in':>8} {'out':>8} {'ctx':>9}  flags       added")
    for r in rows:
        flags = ("R" if r["reasoning"] else "-") + ("V" if r["vision"] else "-") + ("O" if r["open"] else "-")
        print(f"{r['id'][:48]:48} {r['in']:>8.3g} {r['out']:>8.3g} {r['ctx']:>9}  {flags:11} {r['added']}")
    print("flags: R=reasoning/effort knob  V=vision  O=open weights")


if __name__ == "__main__":
    main()
