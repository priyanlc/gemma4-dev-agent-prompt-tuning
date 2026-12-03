# Seed noise and the decision rule

## What is known

Measured before the repo (dev13) and in T1.2 (disc40 floor, 2026-11-03):

- dev13, Budget-Fit, 20 min, concurrency 4: seeds 1 and 2 resolved 9 and 8 of 13; exactly one task flipped.
  Compaction on vs off, same seed: 8 vs 9, one flip. Per-pair noise on 13 tasks is about one task.
- On dev13, 5 tasks resolve in every run and 4 in none; only 4 of 13 are informative. disc40 excludes
  never-resolved tasks and keeps 2 always-resolved canaries.
- **disc40 floor (bundle 7c511ee, 20 min, concurrency 4, scorer compaction):** seeds 1, 2, 3 resolved 29, 28, 29
  of 40. METRIC 0.7125 on seeds {1,2} (57/80) and 0.7250 on seed 3. Discordant tasks per seed pair: 13 (s1–s2),
  10 (s1–s3), 9 (s2–s3), mean **10.7**. Across the three seeds 20 tasks always resolve, 4 never, 16 flip. The
  net per-seed difference is ±1, so the noise is task-level churn, not drift. Max completion tokens 9,155: the
  10k cap never binds. Sessions at the 20-minute cap 11/80 and 6/40; stray-file patches 26/80 and 13/40.
- Public board: identical files re-submitted differ by up to 6 of 58 (SD ≈ 1.4–1.8 tasks).

## Why the starting rule was replaced (T1.3, 2026-11-06)

The pre-registered rule was "KEEP at +4 of 80 with sign-test p < 0.10 on disc40 × seeds {1,2}", with a clause:
if the mean pairwise flip count exceeds 6, raise `--min-delta` to 6 and require three seeds. The clause fires
(10.7 > 6), but following it buys little:

- With ~21 discordant outcomes per 80, the exact sign test at α 0.10 needs about 15–6. The +4 margin never
  decides on its own; KEEP effectively needs about +9 of 80, i.e. an 11-point effect.
- Power by simulation (20,000 trials per cell, fixed effect on the discordant set plus coin-flip noise, exact
  two-sided sign test). Effect sizes are percentage points of resolve rate:

| Design | Spark hours per candidate | +5 pts | +10 pts | +15 pts |
|---|---|---|---|---|
| disc40 × 2 seeds, +4 and p < 0.10 (starting rule) | 5 | 0.09 | 0.33 | 0.67 |
| disc40 × 3 seeds, +6 and p < 0.10 (the clause) | 7.5 | 0.19 | 0.57 | 0.81 |
| sound111 × 1 seed, +4 and p < 0.10 | 7–8 | 0.14 | 0.58 | 0.86 |
| **screen disc40 × 1 seed at +3, then confirm sound111 × 1 seed** | 4.4 (null) / 7.6 (real effect) | 0.13 | 0.43 | 0.76 |

- A new seed of disc40 re-draws the same 16 informative tasks; a seed of sound111 adds 71 new tasks for the
  same order of hours. Tasks buy more information than seeds.
- Effects under about 8 points are undetectable in every design the Spark can afford. The loop must chase
  large axes and leave ±3-point effects (sampling, thinking budget) alone.

The false-keep rate of a null candidate is at most 10 % by construction in the single-stage designs and about
1 % in the two-stage design (the screen passes 28 % of nulls, the confirm then applies the sign test).

## Rule in force: screen, then confirm

| Stage | Run | Spark hours | Rule |
|---|---|---|---|
| 0 Floor | the current floor bundle on sound111 × seed 1, once per floor (`results/floor111`) | 7–8 | Reference for every confirm. Pre-register as `stage=floor` |
| 1 Screen | candidate on disc40 × seed 1, paired against the floor's seed-1 outcomes | 2.5 | wins − losses ≥ +3 and cost guards pass: **PASS**, go to confirm. ≤ −3: **REGRESS**, revert, close the axis. Otherwise **CLOSE** ("no large effect"), revert, no re-seed |
| 2 Confirm | candidate on sound111 × seed 1, paired against stage 0 | 7–8 | wins − losses ≥ +4 and exact two-sided sign-test p < 0.10 and cost guards pass: **KEEP**. ≤ −4: **REGRESS**. Otherwise **CLOSE**. Revert on anything but KEEP |
| 3 Finalists | best two or three bundles on the 165 external validation tasks × seed 1 | ~10 each | Rank by resolved count; the human picks the two final submissions |

Cost guards, computed on the paired outcomes only (both stages): context-window errors not up; p50 completion
tokens ≤ +10 % (screen: ≤ +25 % from T2.14 on, T1.4, 2026-11-08); share of sessions ending at the time cap ≤ floor share + 0.10. They protect the 12-hour wall on
Kaggle, which the local metric cannot see.

Commands (`scripts/compare.py` pairs on the task-seed keys both runs share, so a one-seed candidate pairs
against the matching seed of a multi-seed floor):

```bash
python3 scripts/compare.py --stage screen  results/<floor>/metrics.json    results/T2.x/metrics.json
python3 scripts/compare.py --stage confirm results/<floor>111/metrics.json results/T2.x-111/metrics.json
```

Bookkeeping:

- One `results.tsv` row per stage, pre-registered before launch with `stage` = `floor`, `screen`, `confirm` or
  `final` and the prediction in `description`. A closed axis is closed for a stated reason.
- After a KEEP the kept run's screen and confirm results become the floors for both stages (`results/T2.x` and
  `results/T2.x-111`); BRANCH_NOTES.md records their names. No extra floor run is needed.
- There is no re-seed at either stage. The three-seed re-run of an INCONCLUSIVE axis is gone; `INCONCLUSIVE`
  as a verdict is replaced by `CLOSE`.
- A screen that lands at +1 or +2 is a CLOSE, not a near miss to be re-run. Record it; a later axis that touches
  the same mechanism may revisit it.

Thresholds are read-only for the autoresearch agent; changing them is a Tier 1 request to the human.
