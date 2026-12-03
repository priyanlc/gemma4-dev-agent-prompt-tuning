# DGX Spark setup

Three parts, as in the reference repo: (1) first run, (2) operator setup for unattended sessions,
(3) troubleshooting. The Spark is a GB10 box: 121 GB unified memory, 20 cores, **aarch64** Ubuntu 24.04,
CUDA 13, Docker 29 with the NVIDIA toolkit. Hostname alias `DGX-spark` from the Mac.

## Pod requirements

| Requirement | Why |
|---|---|
| aarch64 Linux with Docker + NVIDIA container toolkit | sandbox containers and the vLLM image |
| ≥ 100 GB free memory for vLLM at `--gpu-memory-utilization 0.45` plus 4 sandboxes | concurrency 4 |
| ~60 GB disk for the model, ~20 GB for snapshots, 3 TB free is comfortable | competition data |
| Competition data downloaded from Kaggle into `~/gemma4/data` | never in this repo |

## 1. First run

```bash
# workspace (already exists on the Spark; recreate from CLAUDE.md of the gemma4 project if lost)
~/gemma4/.venv                 # kaggle, huggingface_hub, swegemma 0.2.11, adk_submission 0.2.13,
                               # adk_eval_core 0.1.0, google_adk 1.36.1, litellm==1.83.14 (pinned, see F-002)
~/gemma4/data                  # tasks.jsonl, snapshots/, graphs/, embeddings/, wheels/ (aarch64-corrected set)
~/gemma4/models/gemma-4-31b-it-qat-w4a16-ct
~/gemma4/sandbox-local/setup.py  # re-pins deps from the snapshot pyproject (see F-001)
~/gemma4/tmp                   # TMPDIR for the harness wheel cache

# vLLM (derived image: vllm/vllm-openai:v0.27.1 + transformers==5.13.1; see F-003)
docker run -d --name vllm-gemma4 --gpus all -p 127.0.0.1:8000:8000 \
  -v ~/gemma4/models:/models -e VLLM_USE_V2_MODEL_RUNNER=0 vllm-gemma4:0.27.1-tf5.13.1 \
  --model /models/gemma-4-31b-it-qat-w4a16-ct --served-model-name gemma-4-31b-it-qat-w4a16-ct \
  --max-model-len 32768 --gpu-memory-utilization 0.45 --max-num-seqs 8 \
  --enable-auto-tool-choice --tool-call-parser gemma4 --reasoning-parser gemma4
curl -sf localhost:8000/health && echo vllm up

# remote vLLM instead (RunPod A100, see the deployment runbook): the scripts read the endpoint the
# way swegemma does; nothing else changes.
# export OPENAI_BASE_URL=https://<pod>-8000.proxy.runpod.net/v1 OPENAI_API_KEY=<key>
# export SANDBOX_IMAGE=swebench-sandbox:arm64   # only if the image name differs

# this repo
git clone <repo> ~/gemma4-dev-agent-prompt-tuning && cd ~/gemma4-dev-agent-prompt-tuning
python3 check_install.py
python3 scripts/eval.py --name smoke --tasks tasks/dev13.txt --seeds 1 --dry-run
nohup python3 scripts/eval.py --name smoke --tasks tasks/dev13.txt --seeds 1 > logs/smoke.log 2>&1 &
```

The first evaluation rebuilds the wheel cache at `~/gemma4/tmp/swegemma_sp_cache_v8/sp_base.tar` (~10 min).
Delete only that tar after changing `data/wheels`; never sweep `/tmp`.

## 2. Operator setup (unattended agent sessions)

```bash
sudo apt-get install -y tmux nodejs npm     # once
npm install -g @anthropic-ai/claude-code && claude login
tmux new -s autoresearch
cd ~/gemma4-dev-agent-prompt-tuning && claude --remote-control   # drive from claude.ai/code or the phone
# paste prompt.md as the first message
```

Run as the normal user, not root. `--dangerously-skip-permissions` is the human's call; the loop works
with ordinary permissions because every long command is `nohup`'d and polled.

## 3. Troubleshooting

| Symptom | See |
|---|---|
| grading fails with a pydantic_core import error | F-001 (x86 wheels on aarch64; use `data/wheels` aarch64 set + `swebench-sandbox:arm64`) |
| every model call fails with `cannot import name 'CacheableResult'` | F-002 (pin litellm 1.83.14) |
| vLLM rejects `thinking_token_budget` | F-003 (`VLLM_USE_V2_MODEL_RUNNER=0`) |
| prompt tokens climb to 24k+, `ContextWindowExceededError` | F-004 (run via eval.py/eval_local.py, not the CLI) |
| ssh to the Spark times out mid-run | F-005 (network drop; the run survives; poll later) |
| an ssh launch hangs forever | F-006 (`</dev/null`) |
| `summary.json` exists but the run is not done | it is rewritten per task; count `task_results.jsonl` lines |
