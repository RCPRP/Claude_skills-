#!/usr/bin/env python3
"""Turn a headless review-scorecard run log into a readable trace.

Usage:
  python3 trace.py run.jsonl [--report scorecard.md]

run.jsonl is what `claude -p ... --output-format stream-json --verbose` writes.
The trace shows the session start (model, permission mode), every tool call
(main session, or the forked /code-review agent marked with "↳"), and the totals
(time, turns, tokens, cost). With --report, the final report text is saved to that file.
"""
import json
import sys


def short(text, n=100):
    return " ".join(str(text).split())[:n]


def describe(name, inp):
    if name == "Skill":
        return f"{inp.get('skill', '')} {inp.get('args', '')}".strip()
    for key in ("description", "command", "file_path", "pattern", "prompt"):
        if inp.get(key):
            return inp[key]
    return ""


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    report = sys.argv[sys.argv.index("--report") + 1] if "--report" in sys.argv else None

    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass

    seen, step, result = set(), 0, None
    for r in rows:
        kind = r.get("type")
        if kind == "system" and r.get("subtype") == "init":
            print(f"START  model={r.get('model')}  permission_mode={r.get('permissionMode')}  "
                  f"tools={len(r.get('tools', []))}  cwd={r.get('cwd')}")
            continue
        if kind == "system" and r.get("subtype") in ("task_started", "task_notification"):
            label = r.get("description") or r.get("status") or ""
            print(f"       [{r.get('subtype')}] {short(label, 80)}")
            continue
        if kind == "result":
            result = r
            continue
        msg = r.get("message") or {}
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for c in content:
            if c.get("type") == "tool_use" and c.get("id") not in seen:
                seen.add(c.get("id"))
                step += 1
                who = "  ↳ code-review agent" if r.get("parent_tool_use_id") else "main"
                print(f"{step:>4}  {who:<22} {c.get('name', ''):<6} {short(describe(c.get('name'), c.get('input', {})))}")

    if not result:
        print("\nNo result line: the run did not finish (stopped, crashed or timed out).")
        sys.exit(1)

    u = result.get("usage", {})
    print(f"\nEND    {result.get('subtype')}  time={round(result.get('duration_ms', 0) / 1000)}s  "
          f"turns={result.get('num_turns')}  cost=${result.get('total_cost_usd', 0):.2f}")
    print(f"       tokens: output={u.get('output_tokens', 0):,}  cache_read={u.get('cache_read_input_tokens', 0):,}  "
          f"cache_write={u.get('cache_creation_input_tokens', 0):,}")
    denials = result.get("permission_denials") or []
    print(f"       permission denials: {len(denials)}")
    for d in denials:
        print(f"         - {d.get('tool_name')}: {short(d.get('tool_input', ''), 80)}")

    text = result.get("result") or ""
    last = text.strip().splitlines()[-1] if text.strip() else ""
    print(f"       last line: {last}")
    if report:
        with open(report, "w") as f:
            f.write(text)
        print(f"       report saved to {report}")


if __name__ == "__main__":
    main()
