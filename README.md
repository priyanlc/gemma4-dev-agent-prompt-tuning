# gemma4-dev-agent-prompt-tuning — Gemma 4 Developer Agent

Formerly `autoresearch-agent-config` (renamed 2026-12-01).

A Karpathy-style [autoresearch](https://github.com/karpathy/autoresearch) loop, in the shape of
[autoresearch-sft-grpo](https://github.com/priyanlc/autoresearch-sft-grpo), applied to the
[Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent).
The model is never trained. The thing being tuned is the **submission bundle** (`bundle/`: prompt, tool
list, per-task budgets, sampling and thinking settings), and the metric comes from paired runs on a DGX
Spark through the organisers' own harness with the scorer's context-compaction config.

An AI coding agent reads `program.md`, edits one axis in `bundle/`, runs `scripts/eval.py`, parses
`METRIC: 0.XXXX`, applies the pre-registered decision rule in `scripts/compare.py`, commits or reverts,
and logs. Nothing in the loop touches Kaggle; the human submits promoted configs.

Plan and rationale: [`docs/plan.md`](docs/plan.md). Floor and locked values: [`BRANCH_NOTES.md`](BRANCH_NOTES.md).

**Scope since 2026-12-01:** prompt and bundle tuning only. The adapter work (SFT and GRPO trainers, `factory/`,
`runpod/`, `program-train.md` and the former `grpo` branch) moved to
[`priyanlc/gemma4-dev-agent-training`](https://github.com/priyanlc/gemma4-dev-agent-training). This public copy is a
snapshot of the code as of 2026-12-03, without the development history.

## Quickstart (on the DGX Spark)

```bash
git clone <this repo> ~/gemma4-dev-agent-prompt-tuning && cd ~/gemma4-dev-agent-prompt-tuning
# preconditions (human): ~/gemma4 with the harness venv, competition data, vLLM up on :8000 — see spark-setup.md
python3 check_install.py                       # must print 0 failure(s)
python3 scripts/eval.py --name smoke --tasks tasks/dev13.txt --seeds 1 --dry-run
nohup python3 scripts/eval.py --name floor --tasks tasks/disc40.txt --seeds 1 2 > logs/floor.log 2>&1 &
tail -f logs/floor.log                          # ends with METRIC: 0.XXXX and a RESULTS_ROW line
```

For an unattended agent session, paste [`prompt.md`](prompt.md) into Claude Code inside `tmux` on the Spark.

## Tiers

- **Tier 1** — correctness and tooling. Scripts, docs, task lists, thresholds. No `bundle/` change.
- **Tier 2** — one axis of `bundle/` per commit, one paired run per night, keep / revert / inconclusive by
  `scripts/compare.py`. The axis order is in `program.md` § "Tier 2 sweep targets".
- **Tier 3** — scaffolds for bigger bets (analyzer sub-agent, skills, penalties): flags off, no runs.

## Repo layout

```
program.md            agent contract            prompt.md          kickoff prompt
spark-setup.md        Spark bootstrap           BRANCH_NOTES.md    locked config of main
STATUS.md             append-only run log       FRICTION.md        failure log (F-001 ...)
results.tsv           per-experiment ledger     build.log          first-bootstrap provenance
check_install.py      pre-flight                bundle/            THE editable unit (agent edits)
scripts/eval.py       THE run command           scripts/compare.py decision rule
scripts/select_tasks.py builds tasks/disc40.txt scripts/eval_local.py, collect_runs.py, gold_check2.py, validate_and_zip.py
tasks/                dev13, disc40, sound111, task_features.csv
docs/                 plan.md, noise.md, kaggle-log.md
```

## Licensing

- **Code and documents in this repo:** Apache License 2.0 (`LICENSE`).
- **`bundle/`** starts as a byte-identical copy of "Gemma 4 Agent: Budget-Fit Single Agent" by Wilmer E. Henao
  (Kaggle user `verracodeguacas`), Apache 2.0. See `NOTICE` and `bundle/README.md`.
- **`tasks/task_features.csv`** and the task-id lists derive from the Kaggle dataset
  `dmitriigluzdov/gemma-4-task-soundness-and-local-results` (CC BY 4.0, Dmitrii Gluzdov).
- **Not in this repo, on purpose:** the competition data (`tasks.jsonl`, snapshots, graphs, embeddings,
  wheel cache), the organisers' harness wheels (`swegemma`, `adk_submission`, `adk_eval_core`, which carry no
  licence), run traces and sandbox logs (they contain task text and repository source). `.gitignore` enforces
  this; `results/` holds only `metrics.json` aggregates. Download the data from the competition page into
  `~/gemma4/data` as described in `spark-setup.md`.
- Check the competition rules on code sharing before making this repository public while the competition is
  running; the safe default is to publish after the final deadline (2026-12-02).
