#!/usr/bin/env python3
"""Pre-flight for the autoresearch loop. Run on the DGX Spark from the repo root:
    python3 check_install.py
Exit code 0 = all checks passed (warnings allowed), 1 = at least one failure.
Checks the environment the loop depends on; fixes nothing (the human owns the preconditions).
"""
import json, os, shutil, subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOME = Path(os.environ.get("GEMMA4_HOME", Path.home() / "gemma4"))
PY = HOME / ".venv/bin/python"
IMAGE = os.environ.get("SANDBOX_IMAGE", "swebench-sandbox:arm64")
fails, warns = [], []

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

def ok(msg): print(f"  [ok]   {msg}")
def fail(msg): fails.append(msg); print(f"  [FAIL] {msg}")
def warn(msg): warns.append(msg); print(f"  [warn] {msg}")

print(f"GEMMA4_HOME = {HOME}  SANDBOX_IMAGE = {IMAGE}")
# 1. harness venv and versions
if not PY.exists():
    fail(f"harness venv missing: {PY}")
else:
    code = ("import importlib.metadata as m, json;"
            "print(json.dumps({p: m.version(p) for p in ['swegemma','adk_submission','adk_eval_core','google-adk','litellm']}))")
    try:
        v = json.loads(subprocess.check_output([str(PY), "-c", code], text=True))
        exp = {"swegemma": "0.2.11", "adk_submission": "0.2.13", "adk_eval_core": "0.1.0", "google-adk": "1.36.1", "litellm": "1.83.14"}
        for k, e in exp.items():
            (ok if v.get(k) == e else fail)(f"{k} {v.get(k)} (expected {e})")
    except Exception as e:
        fail(f"cannot read harness versions: {e}")
# 2. model server (local vLLM on :8000, or a remote one via OPENAI_BASE_URL / OPENAI_API_KEY)
BASE, KEY = model_endpoint()
try:
    check_health(BASE, KEY); ok(f"model server /health at {BASE}" + (" (key set)" if KEY != "EMPTY" else ""))
    # /health alone is not enough: another project's vLLM on the same port answers 200 and then 404s every
    # harness call. The served model list must contain the bundle's alias (every agent uses the same one).
    alias = next((l.split(":", 1)[1].strip() for l in (ROOT / "bundle/agent.yaml").read_text().splitlines()
                  if l.startswith("model:")), None)
    req = urllib.request.Request(BASE + "/models", headers={"Authorization": f"Bearer {KEY}"})
    served = [m["id"] for m in json.load(urllib.request.urlopen(req, timeout=10))["data"]]
    if alias in served:
        ok(f"model server serves {alias}")
    else:
        fail(f"model server at {BASE} serves {served or 'nothing'}, not the bundle's {alias}; "
             "the wrong vLLM is on this port. Do not stop or start containers unasked, tell the human")
except Exception as e:
    fail(f"model server not answering at {BASE} ({e}); do not restart it unasked, tell the human")
# 3. docker image and data
if shutil.which("docker"):
    rc = subprocess.call(["docker", "image", "inspect", IMAGE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    (ok if rc == 0 else fail)(f"docker image {IMAGE}" + ("" if IMAGE == "swebench-sandbox:arm64" else " (from $SANDBOX_IMAGE)"))
else:
    fail("docker not on PATH")
for p in ["data/tasks.jsonl", "data/snapshots", "data/wheels", "sandbox-local/setup.py"]:
    (ok if (HOME / p).exists() else fail)(f"{HOME / p}")
cache = Path(os.environ.get("TMPDIR", HOME / "tmp")) / "swegemma_sp_cache_v8/sp_base.tar"
(ok if cache.exists() else warn)(f"wheel cache {cache} ({'present' if cache.exists() else 'absent: first run rebuilds it, allow ~10 min'})")
# 4. repo files
for p in ["bundle/agent.yaml", "bundle/eval_config.yaml", "bundle/configs/sampling.yaml", "bundle/prompts/system.md",
          "tasks/dev13.txt", "tasks/disc40.txt", "tasks/sound111.txt", "scripts/eval_local.py", "scripts/collect_runs.py"]:
    (ok if (ROOT / p).exists() else fail)(f"{p}")
# 5. nothing running, tree clean
try:
    live = subprocess.run(["pgrep", "-f", "eval_local.py"], capture_output=True, text=True).stdout.split()
    # drop this process and its parent shell: a `bash -c "... eval_local.py ..."` command line matches -f too
    live = [p for p in live if p not in (str(os.getpid()), str(os.getppid()))]
    (ok if not live else fail)(f"eval_local processes running: {len(live)}")
except Exception:
    warn("pgrep unavailable")
try:
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    (ok if not dirty else warn)("git working tree " + ("clean" if not dirty else "DIRTY: commit or stash before a run so results.tsv's commit column is honest"))
except Exception as e:
    warn(f"git status failed: {e}")
# 6. organisers' validator on the bundle
if PY.exists():
    rc = subprocess.call([str(PY), str(ROOT / "scripts/validate_and_zip.py"), str(ROOT / "bundle")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    (ok if rc == 0 else fail)("validate_and_zip.py bundle/ " + ("passes" if rc == 0 else "FAILS: the bundle would be rejected by the scorer"))
print()
print(f"{len(fails)} failure(s), {len(warns)} warning(s)")
sys.exit(1 if fails else 0)
