#!/usr/bin/env python3
"""Build tasks/disc40.txt: the loop's metric set.

Rule (deterministic, documented in docs/noise.md):
  1. every task in group "separates configurations" (task_features.csv, 8 local configs)
     that is also in tasks/sound111.txt (sound on the Spark)          -> 38 tasks
  2. plus N canaries from group "always resolved" and sound111, one per repo in
     fastapi, rich order, chosen by task_id                            -> 2 tasks
Never-resolved tasks are excluded: they carry no signal at any budget.

Usage: python scripts/select_tasks.py [--canaries 2] [--out tasks/disc40.txt]
"""
import argparse, csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--canaries", type=int, default=2)
    ap.add_argument("--out", default="tasks/disc40.txt")
    a = ap.parse_args()
    feat = {r["task_id"]: r for r in csv.DictReader(open(ROOT / "tasks/task_features.csv"))}
    sound = set((ROOT / "tasks/sound111.txt").read_text().split())
    sep = sorted(t for t, f in feat.items() if f["group"] == "separates configurations" and t in sound)
    always = sorted(t for t, f in feat.items() if f["group"] == "always resolved" and t in sound)
    canaries = []
    for repo in ["fastapi/fastapi", "Textualize/rich", "psf/requests", "encode/httpx"]:
        for t in always:
            if feat[t]["repository"] == repo and t not in canaries and len(canaries) < a.canaries:
                canaries.append(t); break
    chosen = sorted(sep + canaries, key=lambda t: (feat[t]["repository"], t))
    out = ROOT / a.out
    out.write_text("".join(t + "\n" for t in chosen))
    print(f"{'task_id':<16}{'repo':<18}{'group':<26}{'rate':>5}{'fix_lines':>10}{'split':>12}")
    for t in chosen:
        f = feat[t]
        print(f"{t:<16}{f['repository']:<18}{f['group']:<26}{float(f['resolve_rate']):>5.2f}{int(f['fix_lines_changed']):>10}{f['split']:>12}")
    print(f"\n{len(chosen)} tasks -> {out.relative_to(ROOT)} ({len(sep)} discriminating + {len(canaries)} canaries)")
    print(f"expected resolved per run at reference-like rates: {sum(float(feat[t]['resolve_rate']) for t in chosen):.1f}")

if __name__ == "__main__":
    main()
