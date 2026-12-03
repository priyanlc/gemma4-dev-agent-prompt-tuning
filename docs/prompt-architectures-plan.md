# Prompt architectures round (PA): plan and pre-registration

Status: **launched 2026-11-12** on the human's go ("start the prompt experiments on the Spark, skip the 78"). The T2.33 rollout had already finished; its 78 unprepared-bundle sessions are not rerun. E0 is the install/validate/dry-run checks only: the Spark's vLLM served the T2.33 rollouts without fault until 10:48 UTC. D1 deferred.
Source design: `gemma4-vault/raw/design/gemma4_prompt_architectures_experiment_design.md` (three first-principles
prompts plus a staged test plan). This file adapts it to this repo's noise data and history.

## 1. What we take from the design, and what we change

| Design document says | We do | Why (evidence in this repo) |
|---|---|---|
| Three control principles: requirements (Contract Closure), code relationships (Dependency Boundary), patch state + budget (Patch-State Controller) | Keep all three as arms PA1, PA2, PA3 | They are the first prompts here that differ in *what drives the next action*, not in single rules. T2.1–T2.35 were rule edits or rewrites of the same locate→read→edit→check→submit workflow |
| Replace the whole prompt per architecture | Vary **only the opening line and the `## Method` section**. `## What is graded`, `## When a call fails` and a fact-only `## Budget` section are byte-identical across arms (`drafts/pa/_shared-*.md`) | The shared sections hold verified harness facts (protected files, /tmp scratch, exact strings, twin paths, FileEditError recovery). Dropping them would confound the control principle with losing facts. The design's prompts omit most of them |
| No call-count milestones | Kept for all three arms: no "by call 10" | This is the variable being tested. It runs against our best local evidence (T2.33's call counting = +6), so it is a real test, not a formality |
| Dependency Boundary uses the graph tools | PA2 traces relationships with `git grep`; graph tools stay off | All 21 public `search_similar_code` calls were useless; T2.1 removed the tools; the hidden repos' graphs are not guaranteed. A graph-tools variant PA2g is listed as optional (section 5) |
| Agent uses `get_status` | Nothing to add: the floor bundle (7c511ee) already declares `get_status` | Each arm's `agent.yaml`, `eval_config.yaml` and `configs/sampling.yaml` are byte-identical to the floor's; only `prompts/system.md` differs |
| Screen each architecture on **one** issue | One-issue runs become **mechanism probes** that judge behaviour, not score. Score decisions stay on the paired disc40 × 2 seeds screen and the sound111 confirm | Same bundle, same seed re-runs flip ~10 of 40 tasks (docs/noise.md). One issue cannot separate prompts; it can show whether the mechanism appears in the trace |
| Stress test PA3 at 3 min / 12 calls vs a control | Probe PA3 at the normal budget, plus one 12-call probe on the budget set vs the floor at 12 calls | The scorer's budget is 8 min / 28 calls; 3 min on the Spark (~10 tok/s) tests throughput, which the design itself flags as inconclusive |
| "Information-controlled replay" if all fail | Run it **first**, as diagnostic D0/D1 | It tells us which arm targets the real bottleneck (localisation vs implementation) before spending ~14 Spark hours on screens. D0 is free from existing traces |

## 2. Arms

| Arm | Prompt | sha256[:8] | Words | Controlling question in the prompt |
|---|---|---|---|---|
| floor | Budget-Fit (bundle 7c511ee) | — | 750 | reference for every verdict (results/floor, results/floor111) |
| T2.33 | current local best (e3260e9) | — | ~830 | reported alongside, never the verdict reference |
| PA1 Contract Closure | `drafts/pa/pa1-system.md` | 8848728c | 792 | which requirement R1..Rn is still open? |
| PA2 Dependency Boundary | `drafts/pa/pa2-system.md` | bd19903a | 768 | is there an unresolved relationship that could move the edit? |
| PA3 Patch-State Controller | `drafts/pa/pa3-system.md` | 4005f9ce | 854 | which state A–E am I in, and what does `get_status` say? |
| PA3m Patch-State + call-10 milestone | `drafts/pa/pa3m-system.md` | 8a7efe4d | 858 | PA3 with its "fewer than 15 calls or half the time" sentence replaced by T2.33's call-count line (keep count in thinking; at call 10 with no edit, best-guess `edit_file`). Added 2026-11-12 (human decision) |

All arms: `agent.yaml`, `eval_config.yaml`, `configs/sampling.yaml` byte-identical to the floor (7c511ee: nine tools incl. `get_status` and the graph tools, locked sampling, 8 min / 28 calls / 80 turns / 240 s). Bundles: `drafts/pa/bundles/<arm>/`.
PA3 carries the lesson from T2.32 (visible "Call N:" labels broke tool-call format): state is tracked in thinking only.

## 2a. Cap and stop rule (human decision 2026-11-12, after the D0 result)

D0 put 47% of floor failures in class M (right file, wrong fix), a capability limit that prompt structure is unlikely to move,
and dropping the call-10 milestone runs against T2.33's +6. The round is therefore capped:

1. **E1 runs as launched** (PA1, PA2, PA3 probes). PA3m is not probed separately: it differs from PA3 by one sentence, and PA3's probe tests the state mechanism.
2. **E2 screens at most two arms: PA1, then PA3m.** PA2 is screened only if its probe is striking: no kill rule, and boundary function coverage ≥ floor's + 0.25 with no rise in no-edit sessions. PA3 (without the milestone) is not screened.
3. **Stop rule:** if neither screen PASSes, the prompt line ends. No hybrid (E3), no mutations (E4). Budget-Fit stays the safety pick, T2.33 the local best, and the Spark moves to SFT data generation and prompt × adapter runs on sound111.
4. **If one PASSes:** at most two mutation rounds (E4), then the confirm (E5) and the transfer gate (E6). E3 only if both PASS.
5. Ceiling: E1 + two screens ≈ 14 Spark hours; with a pass, ≤ 31 hours to a confirmed, transfer-checked candidate.

## 3. Experiments, in order

Spark rate: ~17 sessions/hour (disc40 × 2 seeds = 4.7 h; sound111 × 1 seed = 7.3 h).

### E0. Apparatus check (~0.5 h)
`check_install.py`, `validate_and_zip.py` on each arm, `eval.py --dry-run` (compaction line), then the floor bundle on dev13 × seed 1.
Pass: 0 install failures; all three arms validate; dev13 resolves within ±2 of the 2026-11-03 run (8/13). The Spark was off the network
for two days and the vLLM container has served T2.33 rollouts since; a harness or server fault must not be read as a prompt result.

### D0. Where do floor failures go wrong? (no Spark time; traces already on disk)
For every failed session in `results/floor111` and `results/floor` (traces on the Spark), classify against the gold patch:
**L** never read a gold-patch file · **I** read a gold file, edited elsewhere or nothing · **M** edited a gold file, tests failed · **B** budget ran out before any edit.
Output: a table of counts and five example traces per class, in `docs/pa-d0-failure-classes.md`.
Prediction: M largest (~40%), then B (~25%), L (~20%), I (~15%).
Use: L+I large → PA2 first; M large → PA1 first; B large → PA3 first. The screen order in E2 follows D0.

### D1. Information-controlled replay (~2 h, optional, after D0)
The floor bundle on the ~30 sound111 tasks the floor failed in class L or I, seed 1, with one sentence appended to each problem statement
naming the gold file(s), never the fix (a task-file copy under `tasks/`, not a bundle change).
Reading: solved now → localisation was the bottleneck on that task; still fails after reading the right code → implementation.
Also feeds A2 (hint-guided rollouts) in the LoRA plan.

### E1. Mechanism probes (~4.5 h for all three arms)
Probe set = 24 sound111 tasks **not in disc40** (so the screen stays independent of probe-driven wording), 8 per mechanism, picked by
`scripts/select_probes.py` (to write; Tier 1):
- **P-contract:** issue names ≥ 2 exact identifiers, strings or exception types, and the gold patch changes ≥ 2 of them.
- **P-boundary:** gold patch edits ≥ 2 functions, or a sync/async or method/wrapper pair.
- **P-budget:** floor111 hit the time or call cap on the task, or used ≥ 24 calls.
Each arm runs all 24 tasks × seed 1 (so side effects on the other mechanisms show too). The floor's seed-1 outcomes come from floor111.
Trace audit (`scripts/mechanism_audit.py`, to write; Tier 1):

| Arm | Mechanism signature (per session, from the trace) | Target |
|---|---|---|
| PA1 | thinking before call 1 contains a numbered requirement list; share of the issue's exact identifiers that appear in the diff | list in ≥ 70% of sessions; identifier coverage ≥ floor's |
| PA2 | a caller/twin grep before the first edit; on P-boundary, share of gold-edited functions that the patch also edits | grep in ≥ 70%; coverage ≥ floor's + 0.15 |
| PA3 | `get_status` called ≥ 2 times; first edit at or before the floor's median first-edit call on P-budget; no state labels in replies | all three in ≥ 70% |

Kill rules (any arm): ≥ 3 of 24 sessions with zero tool calls; or no-edit sessions ≥ floor's + 4; or tool-call format errors ≥ floor's + 3.
Signature below target → **one** wording revision of that arm's Method section, re-probe, then drop or proceed. Resolves are reported, never decide.

### E1 results (filled in as they land)

| Arm | Probe resolves (floor) | Zero-call | No-edit (floor) | Format errors (floor) | At cap (floor) | Signature | Verdict |
|---|---|---|---|---|---|---|---|
| PA1 | 3/24 (3/24) | 0 | 7 (6) | 12 (11) | 5 (4) | requirement list in 38% of sessions (target 70%): present in 13 of 16 boundary/contract tasks, 0 of 8 budget tasks (long issues); identifier coverage 0.43 vs floor 0.55 | no kill; signature below target -> one revision PA1b (first thought must open with `Requirements:` and R1..Rn, also for long issues), re-probe after PA3 |
| PA2 | 3/24 (3/24) | 0 | 5 (6) | **21 (11)** | 5 (4) | caller/twin grep before the first edit 62% vs floor 54% (target 70%); share of gold-patch functions edited 0.03 vs 0.02 | **KILL** (format errors ≥ floor + 3). The 21 are `edit_file` calls missing `old_string`, looped in 3 sessions (rich_4070 alone 9); floor also has them in 3 sessions. The rule counts calls, not sessions, so the kill is noisy, but PA2 was not striking either way (section 2a), so it is out |
| PA3 | 3/24 (3/24) | 0 | 2 (6) | **15 (11)** | 4 (4) | `get_status` ≥ 2 in 0% of sessions (target 70%; the model never used the state check); first edit on P-budget at call 13.5 vs floor 25; no label leaks | **KILL** (format errors ≥ floor + 3), noisy as for PA2. The pacing gain (no-edit 2 vs 6, earlier first edit on budget tasks) came without the `get_status` mechanism, which supports PA3m (T2.33's call count in place of the state check) as the E2 candidate |

**E2 (2026-11-13): PA3m screen stopped early by the user.** Seed 1 reached 32 of 40 disc40 tasks with 20 resolved; on the shared tasks vs floor-s1 24 (W4 L8, net −4) and vs T2.33-s1 27 (W3 L10, net −7). A PASS needed net ≥ +4 over 80 pairs, i.e. about +8 on the remaining 48, so the run was stopped. PA1/PA1b were dropped at E1 (requirement list 50% < 70%), PA2 and PA3 killed at E1. Per section 2a the prompt-architecture line ends here; T2.33 stays the best prompt.

### E2. Screens (4.7 h each, ≤ 3 runs)
Each surviving arm on disc40 × seeds 1, 2, paired with `results/floor` under the two-seed rule (acd270f): **PASS** at delta ≥ +4 over 80 pairs,
neither seed negative, guards hold (p50 completion tokens ≤ 6,660; at-cap share ≤ 0.2375; ctx_err not up). Also report delta vs T2.33.
Order: PA1 then PA3m (section 2a cap; D0 put M first). PA2 only under the 2a exception. Pre-registered predictions are written into the results.tsv row before launch.

### E3. Hybrid (4.7 h, only if ≥ 2 arms PASS or both are within 2 of PASS)
Combine the two best Method sections: PA1's requirement list as the opening of PA3's state A, or PA2's boundary step inside PA1's step 2.
One screen, same rule. Multi-change by design, like T2.29 and T2.35.

### E4. Mutation rounds (4.7 h each, ≤ 3 rounds)
The usual loop on the best PASS arm: one sentence per round, from the trace audit's worst signature miss or D0's largest class.
Revert on CLOSE or REGRESS.

### E5. Confirm (7.3 h)
Best arm on sound111 × seed 1 vs floor111: **KEEP** at ≥ +4, exact sign-test p < 0.10, guards hold (confirm token guard +10%).

### E6. Transfer gate (RunPod, ~1 h on the H200)
Program.md's validation-contract item 3, made concrete: the KEEP arm on the held-out cross-repo validation pool (37 tasks, 35 repos,
`results/iter1/heldout-*-val` pipeline on the CPU pods, base model with no adapter) × seeds 1, 2. Pass: not worse than the base
Budget-Fit run on the same pool by more than 2. This is the gate T2.24 never had: it won locally (+2..+6) and scored 0.13–0.15 publicly.
Needs a slot on the H200 between A1 batches.

## 4. Pre-registered expectations

- Prompt rewrites here have landed within noise (T2.15 0, T2.21 +2, T2.29 +2 over two seeds). Prior for each arm: delta vs floor −2..+5, centre +1; P(PASS) ≈ 20–25% each, ≈ 50% that at least one passes.
- PA3 is the most likely to pass: budget exhaustion is the largest public failure class (58% for E4B), and it keeps the edit-early pressure without fixed numbers.
- PA2 is the least likely: T2.11 (the twin-fix rule) closed at +2, and PA2 adds reading, which raises p50 tokens (prompt edits raised p50 by 11–22% before).
- PA1 risks extra thinking tokens from the requirement list; the token guard is the likely failure.
- Removing the call milestones may cost what T2.33 gained (+6 vs floor). If every arm screens below T2.33, the conclusion is "milestones matter", and PA3 with T2.33's call-10 line is the obvious next mutation.

## 5. Optional runs (only if the main path leaves room)

- **PA2g:** PA2 with the three graph tools enabled and its step 2 using `get_code_neighbors`. Only the four public repos have graphs locally, so its screen says nothing about the hidden repos.
- **Adapter pairing:** if an arm KEEPs, run it with the iter1 adapter on sound111 (the adapter was trained on Budget-Fit traces; the prompt and adapter may interact).

## 6. Schedule (Spark only, sequential)

| Day | Runs | Spark hours |
|---|---|---|
| 1 | E0, D0, E1 (3 arms), screen 1 | 0.5 + 0 + 4.5 + 4.7 ≈ 10 |
| 2 | screens 2 and 3 (+ D1 if wanted) | 9.4 (+2) |
| 3 | E3 or E4 round 1, then E5 overnight | 4.7 + 7.3 |
| 4 | E6 on the H200; Kaggle candidate packaged for the human | — |

About 3.5 days to a confirmed candidate with a transfer check, inside the 2026-12-02 deadline.

## 7. Human decisions needed before launch

1. Stop the Spark's T2.33 rollout (its results are kept and copied into the SFT pool).
2. Approve Tier 1 additions: `scripts/select_probes.py`, `scripts/mechanism_audit.py`, and probe mode in `eval.py` (task list file only, no logic change).
3. Whether to run D1 (2 h) before the screens.
