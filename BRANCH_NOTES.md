# `main` — Budget-Fit bundle, 31B, no training

**Branch:** `main` · **Parent:** none · **Floor:** METRIC 0.7125 on disc40 × s1,2 (57/80, bundle 7c511ee, `results/floor`); confirm floor METRIC 0.3784 on sound111 × s1 (42/111, `results/floor111`) · **Plan:** docs/plan.md

## Locked configuration and why

| Parameter | Value | Why locked |
|---|---|---|
| model | `gemma-4-31b-it-qat-w4a16-ct` | 31B solves far more than 12B/E4B with the same bundle; E4B is a branch |
| temperature / top_p | 0.2 / 0.95 | 0.0–1.0 flat within ±3 tasks in the public ablation (discussion 746250) |
| include_thoughts | true | false cost 16 of 51 tasks |
| thinking | on (budget > 0) | off halved the score (48 → 23 of 129) |
| compaction | scorer config via eval_local.py | the `swegemma eval` CLI runs without it (F-004) |
| metric set | tasks/disc40.txt | 38 discriminating + 2 canaries; never-resolved tasks excluded |
| seeds | seed 1 per stage (screen and confirm) | pairing device, never a sweep axis; disc40 floor also has seeds 2 and 3 for the noise estimate |
| decision rule | screen disc40 +3 → confirm sound111 +4 and p < 0.10 | docs/noise.md (T1.3); the two-seed rule had 0.33 power for a 10-point effect |
| Spark cap | 20 min, concurrency 4 | so the agent ends sessions; metric uses the 10k-token cap |

## Bundle at the floor

Byte-identical Budget-Fit (hashes in bundle/README.md). eval_config: 8 min, 28 tool calls, 80 turns, 240 s.

## Tier 1 chronology

- **T1.1 (2026-11-03)** — Repo bootstrap from the plan: 8-artefact set, scripts (eval.py, compare.py,
  select_tasks.py, check_install.py plus copies of eval_local.py, collect_runs.py, gold_check2.py,
  validate_and_zip.py), bundle copy, task lists (dev13, disc40, sound111), FRICTION seeded F-001..F-006.
  No run yet.
- **T1.2 (2026-11-03)** — Floor on disc40: seeds 1, 2 resolved 29, 28 of 40 (METRIC 0.7125, `results/floor`);
  seed 3 resolved 29 (0.7250, `results/floor-s3`). Discordant tasks per seed pair 13 / 10 / 9 (mean 10.7);
  20 tasks always resolve, 4 never, 16 flip. Max completion tokens 9,155, so the 10k cap never binds.
- **T1.3 (2026-11-06)** — Decision rule replaced by screen-then-confirm (docs/noise.md): the measured noise
  made the pre-registered +4-of-80 rule effectively +9 and the three-seed clause too expensive for its power.
  `compare.py` takes `--stage screen|confirm`; `eval.py` defaults to one seed; `results.tsv` gained a `stage`
  column; T2.10 and T2.11 prompt axes added (501d161). The sound111 floor `floor111` ran 2026-11-06/07: 0.3784 (42/111); a same-seed re-run of the 40 disc40 tasks showed 10 discordant outcomes, so the seed does not pin outcomes.

## Floors by stage

| Stage | Results dir | Set × seed | Status |
|---|---|---|---|
| screen | `results/floor` (seed-1 outcomes) | disc40 × 1 | 29/40 resolved |
| confirm | `results/floor111` | sound111 × 1 | 42/111 resolved (2026-11-07, 7.3 h); 27 at cap, 45 stray |

## Tier 2 chronology

No KEEP yet. Screens 2026-11-07 (disc40 × s1, all CLOSE and reverted): T2.1 drop graph tools +2, T2.2 max_tool_calls 35 +2,
T2.3 max_output_tokens 6144 +1, T2.4 thinking_budget 2048 +0 (p50 +13 %), all against `results/floor`. `floor-redo` (unchanged bundle,
31/40) scored +2 against `results/floor`, so the old screen floor reads about 2 tasks low; against floor-redo the four are +0, +0, −1, −2.
Human decision 2026-11-07: the screen floor stays `results/floor`; `results/floor-redo` is drift evidence only and its delta goes in each row note. A screen PASS at exactly +3 counts as weak; confirms need a human order.

## Fallback

If a change regresses below the floor, `git revert` to the floor commit recorded above and identify the T-id
before adding more variables.
