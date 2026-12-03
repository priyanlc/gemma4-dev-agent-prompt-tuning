#!/usr/bin/env python
"""Gold-patch / empty-patch control using the harness Container-B grader (swegemma.harness.verification.verify_task),
i.e. exactly the code path that grades agent patches in `swegemma eval`.
  gold  : agent_patch = task.patch      -> must be resolved
  empty : agent_patch = ""              -> must NOT be resolved
A task is sound on this box iff gold resolved and empty unresolved.
Usage: TMPDIR=$HOME/gemma4/tmp .venv/bin/python gold_check2.py --ids data/dev13_task_ids.txt --image swebench-sandbox:arm64 --out results/gold-dev13.jsonl
"""
import argparse, asyncio, json, time, logging, os
if os.environ.get("GOLD_DEBUG"): logging.basicConfig(level=logging.DEBUG, format="%(name)s: %(message)s")
from pathlib import Path
from adk_submission import ModelRegistry
from swegemma.config import EvalConfig
from swegemma.models import load_tasks
from swegemma.sandbox import ContainerManager, ContainerConfig
from swegemma.harness.verification import verify_task

async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ids"); ap.add_argument("--task-id", action="append", default=[])
    ap.add_argument("--image", default="swebench-sandbox:arm64"); ap.add_argument("--out", required=True)
    ap.add_argument("--controls", default="gold,empty"); ap.add_argument("--no-fast-path", action="store_true"); ap.add_argument("--timeout", type=int, default=300)
    a = ap.parse_args()
    ids = set(a.task_id) | (set(Path(a.ids).read_text().split()) if a.ids else set())
    tasks = [t for t in load_tasks(Path("data/tasks.jsonl")) if t.instance_id in ids]
    out_dir = Path(a.out).parent; out_dir.mkdir(parents=True, exist_ok=True)
    cfg = EvalConfig(tasks_path=Path("data/tasks.jsonl"), snapshots_dir=Path("data/snapshots"), results_dir=out_dir / "verify-artifacts",
                     submission_dir=Path("bundles/budget-fit"), models=ModelRegistry(), image=a.image, wheels_dir=Path("data/wheels"),
                     verification_timeout_seconds=a.timeout, display_mode="quiet")
    docker = ContainerManager(ContainerConfig(image=a.image, network_mode="none"))
    verdict = {}
    with open(a.out, "a") as out:
        for t in tasks:
            for label in a.controls.split(","):
                patch = t.patch if label == "gold" else ""
                t0 = time.time()
                try:
                    r = await verify_task(docker, cfg, t, Path("data/snapshots") / f"{t.instance_id}.tgz", agent_patch=patch, fast_path=not a.no_fast_path)
                    rec = dict(instance_id=t.instance_id, repo=t.repo, control=label, resolved=bool(r.resolved), test_exit_code=r.test_exit_code,
                               error=r.error, test_tail=(r.test_output or "")[-700:])
                except Exception as e:
                    rec = dict(instance_id=t.instance_id, repo=t.repo, control=label, resolved=None, error=repr(e)[:400])
                rec["seconds"] = round(time.time() - t0, 1); out.write(json.dumps(rec) + "\n"); out.flush()
                verdict.setdefault(t.instance_id, {})[label] = rec["resolved"]
                print("%-16s %-5s resolved=%-5s exit=%s %ss %s" % (t.instance_id, label, rec["resolved"], rec.get("test_exit_code"), rec["seconds"], (rec.get("error") or "")[:80]), flush=True)
    print("\nSOUND on this box:", sorted(k for k, v in verdict.items() if v.get("gold") is True and v.get("empty") is False))
    print("NOT sound:", sorted(k for k, v in verdict.items() if not (v.get("gold") is True and v.get("empty") is False)))
asyncio.run(main())
