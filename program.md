# Autoresearch: agent-config tuning on `main`

> **Plan reference:** [`docs/plan.md`](docs/plan.md) is the why. This file is the operational contract for
> the autoresearch agent. Methodology: `docs/methodology.md` in
> [autoresearch-sft-grpo](https://github.com/priyanlc/autoresearch-sft-grpo).

## Active mode (as of 2026-11-03): bundle tuning, no training

The agent edits `bundle/` and nothing else. Every run goes through the organisers' harness on the DGX Spark
with the scorer's compaction config. The model is the 31B QAT checkpoint served by vLLM; it is never trained
on `main`. LoRA work, if any, is a separate branch that this loop can evaluate as a bundle.

### Preconditions (the human handles these; confirm, do not fix)

| Precondition | Verify | Expected |
|---|---|---|
| cwd is the repo root on the Spark | `pwd` | ends in `/gemma4-dev-agent-prompt-tuning` |
| branch is `main`, tree clean | `git rev-parse --abbrev-ref HEAD; git status --porcelain` | `main`, empty |
| harness workspace present | `ls ~/gemma4/.venv/bin/python ~/gemma4/data/tasks.jsonl` | both exist |
| vLLM serving | `curl -sf localhost:8000/health` | exit 0 |
| sandbox image | `docker image inspect swebench-sandbox:arm64 >/dev/null` | exit 0 |
| nothing running | `pgrep -f eval_local.py` | empty |

### Pre-flight (run before every Tier 2 run; STOP on any failure)

```bash
python3 check_install.py
python3 scripts/validate_and_zip.py bundle/
python3 scripts/eval.py --name preflight --tasks tasks/dev13.txt --seeds 1 --dry-run
```

| Check | Output | Action |
|---|---|---|
| check_install | `0 failure(s)` | proceed |
| check_install | vLLM failure | STOP. Do not restart the container. Write STATUS, tell the human |
| check_install | `serves [...], not the bundle's gemma-4-31b-...` | STOP. Another project's vLLM holds port 8000. Do not stop or start containers; tell the human |
| check_install | version mismatch | STOP. The venv drifted; FRICTION entry; tell the human |
| validate_and_zip | error | your edit is invalid for the scorer; revert it, FRICTION entry if non-obvious |
| eval.py --dry-run | prints `compaction=... token_threshold=14336 event_retention_size=5` | proceed |
| eval.py --dry-run | `compaction=None` or crash | STOP. The wrapper drifted (F-004 territory); FRICTION entry |
| anything else | neither expected outcome | STOP and add a FRICTION entry rather than guessing |

### Tier 1 changes — chronology

| ID | Change | Status |
|---|---|---|
| T1.1 | Repo bootstrap: 8-artefact set, scripts, bundle copy, task lists, docs | landed 2026-11-03 |
| T1.2 | Floor run on disc40 seeds 1,2 + third seed for noise | landed 2026-11-03: METRIC 0.7125 (s1,2), 0.7250 (s3); 10.7 discordant tasks per seed pair |
| T1.3 | Decision rule set from T1.2: two-stage screen (disc40 × s1, +3) then confirm (sound111 × s1, +4 and p < 0.10); `compare.py --stage`; `stage` column in results.tsv | landed 2026-11-06 |
| T1.4 | Screen p50 token guard +10 % → +25 % (stage-specific default in `compare.py`; confirm stays +10 %); applies from T2.14, closed rows not re-judged | landed 2026-11-08 (human decision) |

## Goal

Maximise the fraction of tasks the agent resolves within the scorer's per-task budget, on tasks that
discriminate between configurations, without overfitting to the four public repositories.

## Metric

`scripts/eval.py` prints exactly one line:

```
METRIC: 0.XXXX
```

= task-seed outcomes **resolved AND finished within 10,000 completion tokens** / (tasks × seeds).
The token cap stands in for the scorer's 8-minute wall clock (the Spark is slower per stream, so sessions
run with a 20-minute cap and the agent, not the clock, ends them). Higher is better; maximum 1.0.
Secondary lines (`RESOLVED`, `TOKENS`, `RESULTS_ROW`) go into `results.tsv`; they never decide keep/revert.
The screen stage runs on disc40, the confirm stage on sound111, both with seed 1 (docs/noise.md).

## Known baselines

| Run | Set | Seeds | METRIC | Notes |
|---|---|---|---|---|
| Budget-Fit, compaction off (CLI) | dev13 | 1, 2 | 9/13, 8/13 resolved | 2026-11-02, 20 min, concurrency 4; pre-repo |
| Budget-Fit, compaction on | dev13 | 1 | 8/13 resolved | 2026-11-03; mechanism check |
| **floor** (bundle 7c511ee) | disc40 | 1, 2 | **0.7125** (57/80) | T1.2, 2026-11-03; `results/floor`; the screen reference; revert target in BRANCH_NOTES |
| floor-s3 | disc40 | 3 | 0.7250 (29/40) | T1.2 noise estimate: 29/28/29 per seed, 10.7 discordant tasks per pair, 20 always / 4 never / 16 flip |
| **floor111** | sound111 | 1 | **0.3784** (42/111) | 2026-11-07, 7.3 h; `results/floor111`; the confirm reference. 27 at cap, 45 stray; same-seed re-run of the disc40 tasks: 10 discordant |

Public context: Budget-Fit scores 8–11 of 58 on the public board over seven identical submissions.

## What you can modify

**Only `bundle/`.** One axis per commit. `scripts/`, `tasks/`, `check_install.py`, the thresholds in
`scripts/compare.py` and this file are read-only; a change to any of them is a Tier 1 request to the human.
Never rewrite `prompts/system.md` wholesale in a Tier 2 commit: one rule per commit, diff reviewed.

### Tier 2 sweep targets — one axis per night, in this order

| ID | Axis | File | Floor | Sweep | Why |
|---|---|---|---|---|---|
| T2.1 | drop the 3 graph tools from `tools:` | agent.yaml | 9 tools | 6 workspace tools | 21/21 search calls useless publicly; removes a prompt section |
| T2.2 | `max_tool_calls` | eval_config.yaml | 28 | 35, then 45 | 50→25 cost 14/129 publicly; watch token cost |
| T2.3 | `max_output_tokens` | configs/sampling.yaml | 8192 | 6144; 12288 | truncation vs the 32k window; CTX_ERR is the guard |
| T2.4 | `thinking_budget` | configs/sampling.yaml | 4096 | 2048; 6144 | interacts with T2.3 |
| T2.5 | prompt: budget rule | prompts/system.md | edit by call 12 | by 8; by 16 | one rule only |
| T2.6 | prompt: test policy | prompts/system.md | targeted tests | repro in /tmp, never /workspace | STRAY column measures it |
| T2.7 | prompt: localisation prior | prompts/system.md | git grep first | main package or docs_src | repo-shaped: needs the cross-repo gate |
| T2.8 | `timeout_seconds` | eval_config.yaml | 240 | 120 | caps a runaway test run |
| T2.9 | `max_time_minutes` | eval_config.yaml | 8 | 6; 7; 9 | via token-cap mapping; last |
| T2.10 | prompt: edit over write | prompts/system.md | `edit_file` or `write_file` for the fix | `edit_file` in small hunks; `write_file` only for new files | a whole-file write after a 150-line read can truncate at 8192 output tokens and cut the tool call; CTX_ERR and submit rate are the guards |
| T2.11 | prompt: twin fix | prompts/system.md | no rule | fix the sync/async twin and any module-level wrapper too | wrong-or-partial fix class (15% of public E4B failures); resolve rate only, no secondary column |

Kept changes compound: each T2.x starts from the current `main`.

### Tier 3 — scaffolding only, DO NOT RUN

- `sub_agents/analyzer.yaml` wrapped as `agent_tool` with `skip_summarization: true` (+1 task publicly, inside noise).
- `skills/` directory with a `SKILL.md` (no public gain shown).
- `presence_penalty`, `frequency_penalty`, `top_k`, `stop_sequences` (no evidence).
- E4B model for the Small Model Bonus: a branch, not `main`.

## Constraints

- Declarative YAML only; `scripts/validate_and_zip.py` is the law. Allowed extensions: .yaml .yml .md .txt .py .json .safetensors.
- `model` stays `gemma-4-31b-it-qat-w4a16-ct` on `main`; the same alias on every agent.
- **Locked** (public evidence, see BRANCH_NOTES): `temperature 0.2`, `top_p 0.95`, `include_thoughts true`, thinking on.
- Submitted `max_time_minutes` ≤ 8 until the 12-hour fit is re-derived (~116 tasks must finish in 12 h on L4×4).
- Never run two evaluations at once. Never delete anything on the Spark. Never touch `/tmp` on the Spark.
- Never submit to Kaggle. The human submits from a validated zip; see docs/kaggle-log.md.
- Never commit anything from `~/gemma4/data`, `results/<run>/traces`, or sandbox logs.

## Logging & Reporting

The four artefacts below are part of the contract, not decoration. A future reader must be able to
reconstruct what was tried, what broke and what stuck from disk alone.

### 1. `results.tsv` — one row per run, including failures

Header is fixed. **Pre-register**: append the row with `status=running` and the axis + prediction in
`description` *before* launching; complete it after. `commit` = `git rev-parse --short HEAD` of the bundle
state that ran. `metric` = `0.XXXX` or `FAILED`.

```
commit  metric  ok  n  seeds  stage  fastapi  rich  requests  httpx  p50_tok  p90_tok  submit_rate  ctx_err  at_cap  stray  wall_h  status  description
```

`stage` is `floor`, `screen`, `confirm` or `final` (docs/noise.md); one row per stage of an axis.

### 2. `STATUS.md` — append-only, newest at top

A block after every run and every ~40 minutes of agent work: timestamp, current floor and best, runs since
last block, what was tried and the verdict, next step and why, blockers as F-ids.

### 3. `FRICTION.md` — anything beyond a one-line fix

Sequential ids, template at the top of the file. Phases here: `env`, `vllm`, `sandbox`, `eval`, `collect`,
`validate`, `spark`, `other`. Read it before applying a workaround that feels familiar.

### 4. End-of-session summary

Prepend `### Session Summary YYYY-MM-DD` to STATUS.md before stopping: best METRIC, runs and verdicts,
top friction items, open problems, one paragraph on what surprised you.

## Branch hygiene

- One commit per change id, prefix `T1.x:` / `T2.x:` / `T3.x:`.
- Revert, don't fix-forward, on REGRESS or CLOSE at either stage. There is no re-seed; a CLOSE closes the axis.
- Commit the bundle state **before** launching so the results.tsv commit column is honest.
- `BRANCH_NOTES.md` gets a line per kept T2 change with the new floor: the kept run's screen and confirm
  results (`results/T2.x`, `results/T2.x-111`) are the floors for the next axis.

## Validation contract

Every run produces: METRIC, per-repo counts, token p50/p90, submit rate, CTX_ERR, AT_CAP, STRAY, wall hours
(all printed by eval.py). At every tier transition and before any Kaggle promotion:

1. `scripts/validate_and_zip.py bundle/ --zip submission.zip` passes (the deployment path).
2. The candidate has a KEEP from the confirm stage (`tasks/sound111.txt`, seed 1, paired against `floor111`).
3. Repo-shaped changes (T2.7 and prompt edits) also run on the cross-repo validation tasks from the
   soundness dataset (`~/gemma4/data/task-soundness/validation_tasks.jsonl`; needs their snapshots) and are not worse.

**Decision rule** (`scripts/compare.py --stage`, thresholds from docs/noise.md, T1.3): two stages, one seed each.

| Stage | Run (Spark hours) | Verdicts |
|---|---|---|
| screen | candidate on disc40 × seed 1 (~2.5 h), paired with the floor's seed-1 outcomes | PASS at wins − losses ≥ +3 with cost guards; REGRESS at ≤ −3; else CLOSE |
| confirm | candidate on sound111 × seed 1 (~7–8 h), paired with `floor111` | KEEP at ≥ +4 with exact sign-test p < 0.10 and cost guards; REGRESS at ≤ −4; else CLOSE |

Cost guards on the paired outcomes: CTX_ERR not up, p50 tokens ≤ +10 % (screen ≤ +25 % from T2.14, T1.4: human decision 2026-11-08; closed rows not re-judged), share of sessions at the time cap
≤ floor + 0.10. Only KEEP changes `main`; PASS means "launch the confirm". No re-seeds.

## Tips

- Budget-Fit resolves ~half of disc40 per seed; the informative tasks are the ones that flip.
- Token cost is a first-class metric: a kept change that raises p50 tokens risks the 12-hour wall on Kaggle.
- Read the STRAY column: patches with repro files under /workspace are a prompt problem, not a model problem.
- When the Spark drops off the network, a `nohup` run survives; wait and re-poll `task_results.jsonl`.
- If anything novel breaks, FRICTION.md is the first place to look and the first place to write.

## Operational realities (DGX Spark)

- vLLM 0.27.1 image with transformers 5.13.1, `VLLM_USE_V2_MODEL_RUNNER=0`, `--gpu-memory-utilization 0.45`: 4–5 concurrent 32k sequences, ~10 tok/s per stream.
- disc40 one seed at concurrency 4 ≈ 2.5 h (measured 2.2 h); sound111 one seed ≈ 7–8 h. A screen fits an evening, a confirm fits a night.
- `summary.json` is rewritten after every task; completion = `wc -l task_results.jsonl` equals the task count.
- The box has dropped off the LAN four times under evaluation load (2026-11-02/03) without rebooting; `ssh` watchers die, `nohup` jobs survive. Cause unknown (F-005).
- Launch over ssh with `</dev/null` or the call hangs (F-006). `eval.py` already redirects stdin.
