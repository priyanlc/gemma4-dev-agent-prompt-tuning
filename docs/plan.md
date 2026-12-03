# Plan: autoresearch for the agent bundle

Full version with diagrams: https://claude.ai/artifact/K5NF4Rr3ZbEwVtYBZMMuEv (2026-11-03). This is the
in-repo summary; when they drift, this file wins.

## What transfers from autoresearch-sft-grpo and what does not

The loop (read program.md → edit → run → parse METRIC → keep/revert → log) and the discipline around it
transfer whole: eight artefacts, three tiers, pre-flight decision trees, logging contract, revert-not-fix-forward.
Three things differ: the editable unit is `bundle/` (a directory of YAML and prompts), the metric is noisy
and takes a night per paired run, and Kaggle is a second slower scoreboard that gates promotion but never
drives the loop.

## Metric

`METRIC` = task-seed outcomes resolved within 10,000 completion tokens / (tasks × seeds); the screen stage runs
disc40 × seed 1, the confirm stage sound111 × seed 1 (T1.3). The token cap is the proxy for the scorer's 8-minute clock (Spark sessions run with a 20-minute cap so
the agent, not the clock, ends them). It is the plan's main assumption; recalibrate if L4×4 timings ever become
available. Secondary: per-repo counts, token p50/p90, submit rate, context errors, sessions at cap, stray-file
patches, wall hours.

## Task tiers

| Set | n | Use |
|---|---|---|
| dev13 | 13 | smoke; only 4 informative tasks |
| disc40 | 40 | the metric set: all 38 "separates configurations" tasks sound on the Spark + 2 always-resolved canaries |
| sound111 | 111 | confirmation before promotion and at tier transitions |
| cross-repo (dataset validation tasks, 165) | gate for repo-shaped changes; needs their snapshots |

## Decision rule

See docs/noise.md (T1.3, 2026-11-06). The T1.2 floor measured 10.7 discordant tasks per seed pair on disc40, so
the starting two-seed rule had 0.33 power for a 10-point effect. Replaced by screen-then-confirm: screen on
disc40 × seed 1 passes at +3 (2.5 h); confirm on sound111 × seed 1 keeps at +4 with sign-test p < 0.10 (7–8 h);
cost guards at both stages; no re-seeds. A null candidate costs 4.4 h on average, a real 10-point effect is kept
43 % of the time with a ~1 % false-keep rate. Rows are pre-registered in results.tsv (with a `stage` value)
before launch. Finalists are ranked on the 165 external validation tasks.

## Search space

Screen p50 token guard relaxed from +10 % to +25 % over `results/floor` from T2.14 on (T1.4, 2026-11-08): floor drift (~+6 %) plus the 11–22 % every additive prompt edit cost; at_cap and ctx_err guards unchanged, since wall time is what the Kaggle run pays for.

Tier 2 in order: drop graph tools; max_tool_calls; max_output_tokens; thinking_budget; prompt budget rule;
prompt test policy; prompt localisation prior (cross-repo gate); timeout_seconds; max_time_minutes; prompt edit
over write; prompt twin fix (T2.10, T2.11 added 2026-11-05).
Locked: temperature, top_p, include_thoughts, thinking on, model 31B. Tier 3 scaffolds: analyzer sub-agent,
skills, penalties/top_k/stop_sequences. Out of scope: LoRA (separate branch; evaluable as a bundle).

## Calendar (final deadline 2026-12-02 23:59 UTC)

| Phase | Dates | Exit |
|---|---|---|
| 0 bootstrap | Nov 4–6 | check_install passes on the Spark; disc40 gold-checked |
| 1 floor | Nov 3–8 | done 2026-11-03 on disc40; rule set 2026-11-06; sound111 floor (`floor111`) still to run |
| 2 sweeps | Nov 8–24 | T2.1–T2.11 closed; each KEEP already carries its sound111 confirm; cross-repo check of the best |
| 3 promotion | Nov 15 on | kept + confirmed configs submitted by the human; ≥ 3 public draws of the best |
| 4 final picks | Nov 25–Dec 1 | two validated zips, second pick deliberately different |

## Licensing boundaries

Repo code and docs: Apache 2.0. bundle/: Budget-Fit, Apache 2.0, attributed in NOTICE. Task lists and
features: CC BY 4.0, attributed. Never in the repo: competition data, the organisers' unlicensed harness wheels,
traces and sandbox logs. Check the competition's code-sharing rule before making the repo public during the
competition; default is to publish after the deadline.

## Risks

Token cap as clock proxy; disc40 noise larger than dev13 suggested (10.7 discordant tasks per pair, hence T1.3); prompt sweeps
tempting multi-axis edits (one rule per commit, diff reviewed); overfitting to the four public repos (cross-repo
gate); Spark availability (F-005).
