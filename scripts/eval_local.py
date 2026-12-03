#!/usr/bin/env python3
"""Run the swegemma harness on the Spark with the Kaggle scorer's ADK context settings.

Same as `swegemma eval` (run_eval.sh) but builds EvalConfig in Python so that the
scorer's EventsCompactionConfig and ContextCacheConfig can be passed, exactly as
scripts/inference.py and the public run-locally notebook do.

  ./eval_local.py bundles/budget-fit-s1 dev13-bf-20m-c-s1 data/dev13_task_ids.txt \
      --max-time-minutes 20 --concurrency 4            # compaction ON (scorer config)
  ./eval_local.py ... --no-compaction                  # control, same as run_eval.sh
  ./eval_local.py ... --dry-run                        # print the config and exit
"""
import argparse, asyncio, os, sys, urllib.request
from pathlib import Path

HOME = Path(os.environ.get("GEMMA4_HOME", Path.home() / "gemma4"))

def model_endpoint():
    """Base URL and key of the model server, resolved exactly as swegemma's model registry does
    (MODEL_PROXY_URL > LITELLM_API_BASE > LOCAL_INFERENCE_URL > OPENAI_BASE_URL > localhost:8000/v1),
    so a remote vLLM (RunPod A100, runbook Step 4) needs only OPENAI_BASE_URL and OPENAI_API_KEY."""
    base = next((os.environ[k] for k in ("MODEL_PROXY_URL", "LITELLM_API_BASE", "LOCAL_INFERENCE_URL", "OPENAI_BASE_URL")
                 if os.environ.get(k)), "http://localhost:8000/v1").rstrip("/")
    key = next((os.environ[k] for k in ("MODEL_PROXY_API_KEY", "LITELLM_API_KEY", "LOCAL_API_KEY", "OPENAI_API_KEY")
                if os.environ.get(k)), "EMPTY")
    return base, key

def check_health(base, key, timeout=10):
    """GET <base without /v1>/health; raises on failure."""
    root = base[:-3] if base.endswith("/v1") else base
    req = urllib.request.Request(root + "/health", headers={"Authorization": f"Bearer {key}"})
    urllib.request.urlopen(req, timeout=timeout)

os.chdir(HOME)
os.environ.setdefault("TMPDIR", str(HOME / "tmp"))
os.environ.setdefault("KAGGLE_SANDBOX_DIR", str(HOME / "sandbox-local"))

ap = argparse.ArgumentParser()
ap.add_argument("bundle"); ap.add_argument("name"); ap.add_argument("ids")
ap.add_argument("--max-time-minutes", type=float, default=20)
ap.add_argument("--concurrency", type=int, default=4)
ap.add_argument("--max-tool-calls", type=int, default=28)
ap.add_argument("--max-turns", type=int, default=80)
ap.add_argument("--timeout-seconds", type=int, default=240)
ap.add_argument("--image", default=os.environ.get("SANDBOX_IMAGE", "swebench-sandbox:arm64"),
                help="sandbox image; default $SANDBOX_IMAGE or swebench-sandbox:arm64")
ap.add_argument("--no-compaction", action="store_true", help="omit the scorer's compaction + context cache (control)")
ap.add_argument("--token-threshold", type=int, default=14336)
ap.add_argument("--event-retention-size", type=int, default=5)
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

BASE, KEY = model_endpoint()
try:
    check_health(BASE, KEY)
except Exception as e:
    sys.exit(f"model server is not up at {BASE} ({e}); set OPENAI_BASE_URL/OPENAI_API_KEY for a remote vLLM")

from google.adk.agents.context_cache_config import ContextCacheConfig
from google.adk.apps._configs import EventsCompactionConfig
from swegemma.cli import _build_cli_model_registry, _suppress_warnings
from swegemma.config import EvalConfig
from swegemma.evaluate import Evaluator

task_ids = [l.strip() for l in open(a.ids) if l.strip()]
extra = {}
if not a.no_compaction:
    # Values from data/HARNESS_README.md §7.2 (scripts/inference.py on the scorer).
    extra["events_compaction_config"] = EventsCompactionConfig(
        compaction_interval=15, overlap_size=2,
        token_threshold=a.token_threshold, event_retention_size=a.event_retention_size)
    extra["context_cache_config"] = ContextCacheConfig(min_tokens=2048, ttl_seconds=1800, cache_intervals=10)

_suppress_warnings()
config = EvalConfig(
    tasks_path=Path("data/tasks.jsonl"), snapshots_dir=Path("data/snapshots"),
    results_dir=Path("results") / a.name, submission_dir=Path(a.bundle),
    models=_build_cli_model_registry(submission_dir=a.bundle),
    image=a.image, sandbox="docker",
    timeout_seconds=a.timeout_seconds, max_tool_calls=a.max_tool_calls, max_turns=a.max_turns,
    max_time_minutes=a.max_time_minutes, task_ids=task_ids, concurrency=a.concurrency,
    display_mode="quiet", **extra)

print(f"run={a.name} bundle={a.bundle} tasks={len(task_ids)} cap={a.max_time_minutes}min endpoint={BASE} image={a.image} "
      f"concurrency={a.concurrency} compaction={config.events_compaction_config} "
      f"context_cache={config.context_cache_config}", flush=True)
if a.dry_run:
    sys.exit(0)
result = asyncio.run(Evaluator(config).run())
print(f"Evaluation complete: {result.resolved}/{result.total} resolved ({result.resolution_rate:.2%})")
