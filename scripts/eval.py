#!/usr/bin/env python3
"""THE run command. Runs bundle/ on a task list for one or more seeds on the DGX Spark,
with the scorer's compaction config (via scripts/eval_local.py), collects the traces and
prints the loop metric:

    METRIC: 0.XXXX      fraction of task-seed outcomes resolved within --token-cap completion tokens

plus diagnostic lines and a ready-made results.tsv row (RESULTS_ROW: ...; fill in <commit>, <stage>
and <description>). Per task-seed outcomes go to results/<name>/metrics.json in this repo so
scripts/compare.py can pair runs on the task-seed keys they share.

Two-stage rule (docs/noise.md, T1.3): screen on disc40 x seed 1, confirm on sound111 x seed 1.
Runs sequentially per seed. Launch long runs detached:
    nohup python3 scripts/eval.py --name T2.1 > logs/T2.1.log 2>&1 &                                   # screen
    nohup python3 scripts/eval.py --name T2.1-111 --tasks tasks/sound111.txt > logs/T2.1-111.log 2>&1 &  # confirm

Requires on the Spark: $GEMMA4_HOME (default ~/gemma4) with .venv, data/, and a model server:
vLLM on :8000, or a remote one via OPENAI_BASE_URL + OPENAI_API_KEY ($SANDBOX_IMAGE overrides the sandbox image).
Read-only for the autoresearch agent: changing this file is a Tier 1 request to the human.
"""
import argparse, json, os, re, shutil, statistics, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get("GEMMA4_HOME", Path.home() / "gemma4"))
PY = HOME / ".venv/bin/python"

def seeded_bundle(name: str, seed: int) -> Path:
    """Copy bundle/ to $GEMMA4_HOME/bundles/<name>-s<seed> with `seed: <seed>` in configs/sampling.yaml."""
    dst = HOME / "bundles" / f"{name}-s{seed}"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(ROOT / "bundle", dst, ignore=shutil.ignore_patterns("README.md", ".gitkeep"))
    samp = dst / "configs/sampling.yaml"
    lines = [l for l in samp.read_text().splitlines() if not re.match(r"^seed\s*:", l)]
    lines.append(f"seed: {seed}")
    samp.write_text("\n".join(lines) + "\n")
    return dst

def run_seed(a, seed: int) -> str:
    run = f"{a.name}-s{seed}"
    bundle = seeded_bundle(a.name, seed)
    cmd = [str(PY), str(ROOT / "scripts/eval_local.py"), str(bundle.relative_to(HOME)), run, str((ROOT / a.tasks).resolve()),
           "--max-time-minutes", str(a.max_time_minutes), "--concurrency", str(a.concurrency),
           "--max-tool-calls", str(a.max_tool_calls), "--max-turns", str(a.max_turns), "--timeout-seconds", str(a.timeout_seconds)]
    if a.no_compaction:
        cmd.append("--no-compaction")
    if a.dry_run:
        cmd.append("--dry-run")
    log = HOME / "logs" / f"{run}.log"
    log.parent.mkdir(exist_ok=True)
    print(f"[eval] seed {seed}: {' '.join(cmd)}", flush=True)
    t0 = time.time()
    with open(log, "w") as lf:
        rc = subprocess.call(cmd, cwd=HOME, stdin=subprocess.DEVNULL, stdout=lf, stderr=subprocess.STDOUT)
    print(f"[eval] seed {seed}: exit {rc} after {(time.time()-t0)/60:.1f} min, log {log}", flush=True)
    if rc != 0:
        tail = log.read_text().splitlines()[-15:]
        print("[eval] log tail:\n  " + "\n  ".join(tail), flush=True)
        if not a.dry_run:
            sys.exit(f"seed {seed} failed (exit {rc})")
    return run

def collect(runs):
    out = subprocess.check_output([sys.executable, str(ROOT / "scripts/collect_runs.py"), *runs], cwd=HOME, text=True)
    return json.loads(out[out.index("{"):])

def summarise(a, runs, data):
    task_ids = [l.strip() for l in open(ROOT / a.tasks) if l.strip()]
    outcomes, rows = {}, []
    for run in runs:
        seed = int(run.rsplit("-s", 1)[1])
        tasks = data[run]["tasks"]
        for t in task_ids:
            r = tasks.get(t)
            if r is None:
                outcomes[f"{t}@s{seed}"] = {"resolved": False, "tokens": None, "ok": False, "missing": True}
                continue
            tok = r.get("completion_tokens") or 0
            ok = bool(r["resolved"]) and tok <= a.token_cap
            outcomes[f"{t}@s{seed}"] = {"resolved": bool(r["resolved"]), "tokens": tok, "ok": ok, "repo": r["repo"],
                                        "tool_calls": r.get("tool_calls"), "duration_s": r.get("duration_s"),
                                        "submitted": r.get("submitted"), "error": r.get("error"),
                                        "max_prompt": r.get("max_prompt"), "stray": bool([p for p in (r.get("patch_files") or []) if not p.startswith(("fastapi/", "rich/", "src/", "httpx/", "docs_src/", "docs/"))])}
            rows.append(outcomes[f"{t}@s{seed}"])
    n = len(task_ids) * len(runs)
    ok = sum(1 for o in outcomes.values() if o["ok"])
    resolved = sum(1 for o in outcomes.values() if o["resolved"])
    toks = sorted(o["tokens"] for o in rows if o["tokens"] is not None)
    p50 = statistics.median(toks) if toks else 0
    p90 = toks[int(0.9 * (len(toks) - 1))] if toks else 0
    by_repo = {}
    for o in rows:
        by_repo.setdefault(o["repo"], [0, 0]); by_repo[o["repo"]][1] += 1; by_repo[o["repo"]][0] += o["ok"]
    ctx_err = sum(1 for o in rows if o.get("error") and "ContextWindow" in str(o["error"]))
    at_cap = sum(1 for o in rows if o.get("error") and "session timeout" in str(o["error"]))
    submit = sum(1 for o in rows if o.get("submitted")) / max(1, len(rows))
    stray = sum(1 for o in rows if o.get("stray"))
    wall_h = sum(o["duration_s"] or 0 for o in rows) / 3600 / a.concurrency
    metrics = {"name": a.name, "tasks": a.tasks, "seeds": [int(r.rsplit('-s',1)[1]) for r in runs], "token_cap": a.token_cap,
               "n": n, "ok": ok, "resolved": resolved, "metric": ok / n if n else 0.0, "by_repo": by_repo,
               "p50_tok": p50, "p90_tok": p90, "submit_rate": submit, "ctx_err": ctx_err, "at_cap": at_cap, "stray": stray,
               "wall_h": wall_h, "outcomes": outcomes, "config": {k: getattr(a, k) for k in ("max_time_minutes", "concurrency", "max_tool_calls", "max_turns", "timeout_seconds", "no_compaction")}}
    out = ROOT / "results" / a.name / "metrics.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(metrics, indent=1))
    repo_cols = [f"{by_repo.get(r, [0,0])[0]}/{by_repo.get(r, [0,0])[1]}" for r in ("fastapi/fastapi", "Textualize/rich", "psf/requests", "encode/httpx")]
    print(f"RESOLVED: {resolved}/{n}  WITHIN_CAP: {ok}/{n}  by_repo: " + " ".join(f"{k}={v[0]}/{v[1]}" for k, v in by_repo.items()))
    print(f"TOKENS: p50={p50:.0f} p90={p90:.0f}  SUBMIT_RATE: {submit:.2f}  CTX_ERR: {ctx_err}  AT_CAP: {at_cap}  STRAY: {stray}  WALL_H: {wall_h:.1f}")
    print("RESULTS_ROW: " + "\t".join(["<commit>", f"{ok/n:.4f}", str(ok), str(n), ",".join(map(str, metrics['seeds'])), "<stage>", *repo_cols,
                                     f"{p50:.0f}", f"{p90:.0f}", f"{submit:.2f}", str(ctx_err), str(at_cap), str(stray), f"{wall_h:.1f}", "success", "<description>"]))
    print(f"METRIC: {ok/n:.4f}")
    print(f"[eval] wrote {out}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="run name, e.g. floor or T2.1")
    ap.add_argument("--tasks", default="tasks/disc40.txt")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1], help="one seed per stage since T1.3; pairing device, never a sweep axis")
    ap.add_argument("--max-time-minutes", type=float, default=20)
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--max-tool-calls", type=int, default=None, help="default: bundle/eval_config.yaml")
    ap.add_argument("--max-turns", type=int, default=None)
    ap.add_argument("--timeout-seconds", type=int, default=None)
    ap.add_argument("--token-cap", type=int, default=10000)
    ap.add_argument("--no-compaction", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--collect-only", action="store_true", help="skip the runs, summarise existing results")
    a = ap.parse_args()
    # budgets default to the bundle's eval_config.yaml so the sweep axis lives in the bundle
    cfg = {}
    for line in (ROOT / "bundle/eval_config.yaml").read_text().splitlines():
        m = re.match(r"^\s*(max_tool_calls|max_turns|timeout_seconds)\s*:\s*(\d+)", line)
        if m:
            cfg[m.group(1)] = int(m.group(2))
    a.max_tool_calls = a.max_tool_calls or cfg.get("max_tool_calls", 28)
    a.max_turns = a.max_turns or cfg.get("max_turns", 80)
    a.timeout_seconds = a.timeout_seconds or cfg.get("timeout_seconds", 240)
    if not PY.exists():
        sys.exit(f"harness venv not found: {PY} (set GEMMA4_HOME)")
    if a.dry_run:
        run_seed(a, a.seeds[0]); return
    runs = [f"{a.name}-s{s}" for s in a.seeds] if a.collect_only else [run_seed(a, s) for s in a.seeds]
    summarise(a, runs, collect(runs))

if __name__ == "__main__":
    main()
