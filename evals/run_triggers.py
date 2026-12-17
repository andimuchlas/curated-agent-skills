#!/usr/bin/env python3
"""Measure which skill Claude Code loads for each prompt in evals/triggers.json.

Runs `claude -p` once per case in an empty temp directory (so no project files or
CLAUDE.md steer it), with file and shell tools disabled so the first decision is
whether to load a skill. Records the first Skill tool call. The skills must already
be installed (./install.sh --claude --symlink).

Costs real API usage: about 40 cases x ~$0.03-0.10 with Sonnet.

Usage:
  python evals/run_triggers.py [--model sonnet] [--jobs 4] [--only presentation] [--repeat 1]
Exit code 1 if accuracy on non-confusable cases is below --min (default 0.9).
"""
import argparse
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLOCKED = ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebSearch", "WebFetch", "Agent", "Task", "NotebookEdit"]


def first_skill(prompt, model, timeout):
    with tempfile.TemporaryDirectory() as cwd:
        cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
               "--model", model, "--max-turns", "2", "--disallowedTools", *BLOCKED]
        try:
            out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout).stdout
        except subprocess.TimeoutExpired:
            return "TIMEOUT", 0.0
    skill, cost = "none", 0.0
    for line in out.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant" and skill == "none":
            for c in ev["message"].get("content", []):
                if c.get("type") == "tool_use" and c.get("name") == "Skill":
                    skill = c["input"].get("skill", "?").split(":")[-1]   # drop "plugin:" prefixes
                    break
        if ev.get("type") == "result":
            cost = ev.get("total_cost_usd") or 0.0
    return skill, cost


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", help="run only cases whose expected skill contains this text")
    ap.add_argument("--repeat", type=int, default=1, help="runs per case (triggering is not deterministic)")
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--min", type=float, default=0.9)
    ap.add_argument("--json", help="write raw results here")
    args = ap.parse_args()

    cases = json.loads((HERE / "triggers.json").read_text())["cases"]
    if args.only:
        cases = [c for c in cases if any(args.only in e for e in c["expect"])]
    jobs = [(i, c) for i, c in enumerate(cases) for _ in range(args.repeat)]

    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda ic: (ic[0], ic[1], *first_skill(ic[1]["prompt"], args.model, args.timeout)), jobs))

    ok = ok_plain = n_plain = 0
    total_cost = 0.0
    for i, case, got, cost in results:
        hit = got in case["expect"]
        ok += hit
        total_cost += cost
        if not case.get("confusable"):
            n_plain += 1
            ok_plain += hit
        mark = "ok  " if hit else "MISS"
        extra = f"  [confusable with {case['confusable']}]" if case.get("confusable") else ""
        print(f"{mark} {got:<30} expected {'/'.join(case['expect']):<30} {case['prompt'][:60]}{extra}")

    acc_plain = ok_plain / n_plain if n_plain else 1.0
    print(f"\naccuracy: {ok}/{len(results)} overall, {ok_plain}/{n_plain} on non-confusable "
          f"({acc_plain:.0%}); model={args.model}; cost ~${total_cost:.2f}")
    if args.json:
        Path(args.json).write_text(json.dumps([{"prompt": c["prompt"], "expect": c["expect"], "got": g}
                                               for _, c, g, _ in results], indent=1))
    return 0 if acc_plain >= args.min else 1


if __name__ == "__main__":
    sys.exit(main())
