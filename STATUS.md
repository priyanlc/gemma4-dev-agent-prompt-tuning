# Run log

Append-only heartbeat log. Contract: program.md § Logging & Reporting. Newest at the top.
Config delta and locks: BRANCH_NOTES.md. Failures: FRICTION.md. Metric history: results.tsv.

---

<!--
Block template:

### YYYY-MM-DD HH:MM UTC — <one-line summary>

- **Floor / best METRIC:** 0.XXXX (floor, commit) / 0.XXXX (best, commit)
- **Runs since last status:** N (most informative: <one line>)
- **What was tried:** <axis, values>; verdict: KEEP / REGRESS / INCONCLUSIVE; why
- **Next:** <axis + reason>
- **Blockers:** <F-ids>

Session summaries go at the very top under `### Session Summary YYYY-MM-DD`.
-->

## Session Summary — 2026-11-11 12:10 UTC (stopped: queue paused on human order)
- **Why stopped:** human order (Mac, ~13:40 Mac clock): the RTX PRO 6000 is unavailable, so the Spark GPU goes to the LoRA plan. The human killed the T2.35 eval at ~12/80. Row 58051b2 is marked killed, no verdict; its partial numbers are not judged. My wait loop is stopped. vllm-gemma4 is up and untouched.
- **Queue:** paused. No new round, no restart. bundle/ left as it is (T2.35 = candidates/t2.33-aligned, 58051b2).
- **Best screen:** T2.33 (e3260e9), 63/80, +6 vs floor (+3 each seed), PASS; no sound111 confirm run (needs a human order).
- **This session:** T2.31 CLOSE (+3), T2.32 REGRESS (-34; visible "Call N:" label broke tool-call format), T2.33 PASS (+6), T2.34 CLOSE (+3, -3 vs T2.33; the /tmp run_command line raised timeouts for the second time), T2.35 killed.
- Nothing pushed.

### 2026-11-11 11:29 UTC — Round T2.35: the aligned candidate (human order), screened whole
- **Bundle 58051b2:** candidates/t2.33-aligned copied over bundle/ (prompt sha 54aa90d9; bundle/README.md kept). Four changes vs T2.34, multi-change by design.
- **References:** verdict vs floor; also reported vs T2.33 (the base). T2.34 did not win, so it is not a reference.
- **Prediction (row 58051b2):** zero-call <= 1; failed /tmp writes 0-4; timeouts 6-12; p50 within +-8% of 5647; resolves vs T2.33 -4..+2, vs floor +2..+8. My prior is below T2.33 because the bundle carries the /tmp line that closed twice; the alignment fixes are untested.
- **Launched:** 11:29 UTC (ETA ~4.7 h later). Pre-flight: 0 failures; one warning, dirty tree from the untracked human-owned candidates/ (bundle committed).
- **Early-stop check (11:53 UTC):** 0 of the first 8 seed-1 sessions have zero tool calls (8-30 each); no calls to the removed tools so far. The run continues.
- **Early stop:** >= 3 of the first 8 seed-1 sessions with zero tool calls -> stop.

### 2026-11-11 11:28 UTC — T2.34 CLOSE (60/80, +3 vs floor, -3 vs T2.33); base stays T2.33
- **Result:** 60/80 (s1 31, s2 29). vs floor +3 (W11 L8) -> CLOSE. vs T2.33 -3 (W4 L7). p50 5470, at_cap 11/80, ctx_err 0, zero-call sessions 0.
- **Prediction check:** failed /tmp writes 62 -> 0 (hit); stray 12 -> 0; p50 -3.1% (hit); timeouts 6 -> 11 (predicted 4-8, missed); resolves -3 vs T2.33 (outside -2..+3).
- **Pattern:** this is the second time the /tmp run_command line removed the failed writes and raised timeouts (T2.31 on T2.30: 9 -> 12; T2.34 on T2.33: 6 -> 11). New timeouts are on winnable tasks (fastapi_5077 x2, fastapi_14459 x2, fastapi_14616@s1, rich_3676@s1). Two screens, both within noise on resolves, so not proof, but the line has not helped either time.
- **Bundle:** reverted to T2.33 (git diff e3260e9 -- bundle/ is empty). Row 8d9f4f4 closed.
- **Note for T2.35:** the queued aligned candidate is built on the T2.34 bundle, so it carries this line (in step 4 and again in What is graded). I am running it as ordered; flagging it here so the Kaggle submission decision can weigh it.

### 2026-11-11 08:29 UTC — Queued order (Mac clock 08:35 UTC): T2.35 = candidates/t2.33-aligned after the T2.34 verdict
- **Order:** after judging T2.34 as planned, copy candidates/t2.33-aligned/ (prompt sha 54aa90d9) over bundle/ as T2.35, commit, pre-register a two-seed screen vs floor and vs T2.33 (and vs T2.34 if it wins), with the early-stop rule, launch, report. Multi-change round by design (the aligned bundle is screened whole because it is being submitted to Kaggle in parallel by the human). Do not push.
- **Checked now:** diff vs the T2.34 bundle is exactly the four stated changes: agent.yaml drops get_status and the three graph tools; the prompt drops the sentence forbidding them, What is graded adds the run_command-for-/tmp and test-file-override clauses, Time says "your allowance" / "the time allowance stated in the task message" instead of 8, and the nudge line says to make the next tool call at once. validate_and_zip OK. The candidate has no README.md; the copy leaves bundle/README.md in place.
- T2.34 is still running (ETA ~11:20 UTC).

### 2026-11-11 06:38 UTC — Round T2.34 on T2.33: add T2.31's /tmp run_command line
- **Why now:** T2.33 still loses 62 write_file calls to /tmp in 57/80 sessions (each fails, each costs one of 28 calls and its composing time). T2.31 fixed this on T2.30 but the saved time went into exploration; T2.33's call-10 rule now bounds that. This is a new row on a new base, not a re-judge of the closed T2.31 row.
- **Change (bundle 8d9f4f4):** step 4 only, the T2.31 text verbatim. Nothing else changed.
- **Launched:** 06:38 UTC (ETA ~4.7 h later).
- **Early-stop check (07:00 UTC):** 0 of the first 8 seed-1 sessions have zero tool calls (10-31 each); the run continues.
- **Prediction (row 8d9f4f4):** failed /tmp writes 62 -> 0-8; timeouts 6 -> 4-8; p50 -3..-8%; resolves vs T2.33 -2..+3, vs floor +4..+9. Same early stop.

### 2026-11-11 06:37 UTC — T2.33 PASS (63/80, +6 vs floor, +3 each seed); new base
- **Result:** 63/80 (s1 32, s2 31). vs floor +6 (W11 L5) -> PASS; guards hold: p50 5647 (+6.0%), at_cap 6/80 (floor 11), ctx_err 0. vs T2.30 +2 (W7 L5). p ~0.21 vs floor: a screen pass, not proof.
- **Prediction check (all hit):** zero-call sessions 0; first edit 15+ or none 32 -> 25; timeouts 9 -> 6 (only rich_3506 x2, rich_3521 x2, fastapi_14430 x2); p50 -2.1% vs T2.30; resolves +2 vs T2.30.
- **First-edit buckets:** by call 10 37/40; 11-14 12/15; 15+ 14/20; none 0/5.
- **Losses vs T2.30:** fastapi_14430 x2 (timeouts), fastapi_14463@s2, fastapi_14791@s1, requests_7427@s1.
- **Base:** T2.33 (e3260e9) is the best screen so far and the new base. A sound111 confirm needs a human order; I have not run one. Not pushed.

### 2026-11-11 01:46 UTC — Round T2.33 on T2.30: count calls in the thinking; best-guess edit at call 10
- **Change (bundle e3260e9):** the T2.32 idea without visible text: "Keep count of your tool calls in your thinking (call 9 of 28). At call 10 with no source edit yet, that call is your best-guess `edit_file`." Nothing else changed.
- **Prediction (row e3260e9):** zero-call sessions <= 1; first edit 15+ or none 32 -> 20-28; timeouts 9 -> 5-10; p50 within +-8% of 5770; resolves vs T2.30 -2..+3, vs floor +2..+7.
- **Launched:** 01:46 UTC (ETA ~06:30 UTC).
- **Early stop:** if >= 3 of the first 8 finished seed-1 sessions have 0 tool calls, I stop the run (format break, row discard).
- **Early-stop check (02:08 UTC):** 0 of the first 8 seed-1 sessions have zero tool calls (8-31 calls each); the run continues.

### 2026-11-11 01:45 UTC — T2.32 REGRESS (23/80, -34 vs floor): the "Call N:" label breaks tool-call formatting
- **Result:** 23/80 (s1 10, s2 13). vs floor -34 (W3 L37), vs T2.30 -38. p50 2186, submit rate 0.41, 12 timeouts.
- **Cause:** 40/80 sessions made zero tool calls. The model writes the label and then the call as plain text (`Call 3: run_command{command:...}<tool_call|>`), with no opening tool-call token, so the harness parses no call; after the nudges the session ends "completed without calling submit_patch". The deadline idea itself was never tested.
- **Lesson for the next rounds:** never ask for visible text immediately before a tool call; Gemma's tool-call token must start the call. A call counter has to be carried another way (for example in the thinking, or by calling get_status).
- **Bundle:** reverted to T2.30 (git diff 8701d5c -- bundle/ is empty). Row 6f7494b discarded.

### 2026-11-10 22:15 UTC — Round T2.32 on T2.30: number each call; best-guess edit at Call 10
- **Cluster (T2.30, 80 sessions):** first edit by call 10: 39/41 resolved; calls 11-14: 7/7; call 15+: 15/24; no edit: 0/8. 32 sessions edit late or never. T2.31 confirmed it: its extra timeouts were winnable tasks with the first edit near call 20 or none. The prompt already says "by call 10, never later than call 12", but the model does not track the count (get_status 0 calls).
- **T2.32 (bundle 6f7494b):** one bullet in Time: "Begin the text of every turn with the number of the call you are about to make, such as `Call 9:`. At `Call 10:` with no source edit yet, that call is your best-guess `edit_file`." Nothing else changed.
- **Launched:** 22:15 UTC (ETA ~02:55 UTC).
- **Prediction (row 6f7494b):** sessions with first edit 15+ or none 32 -> 18-26; timeouts 9 -> 5-9; p50 within +-8% of 5770; resolves vs T2.30 -2..+3, vs floor +2..+7. Judged on the two-seed rule vs floor; base stays T2.30 unless T2.32 has more resolves.

### 2026-11-10 22:14 UTC — T2.31 CLOSE (+3 vs floor, -1 vs T2.30); base stays T2.30
- **Result:** 60/80 (s1 29, s2 31). vs floor +3 (W11 L8; per seed 0 / +3) -> CLOSE. vs T2.30 -1 (W8 L9). Guards hold: p50 5402, at_cap 12/80, ctx_err 0.
- **Prediction check:** failed /tmp write_file 64 -> 1 (hit); stray 11 -> 1 (hit); p50 -6.4% vs T2.30 (hit); timeouts 9 -> 12 (predicted 5-8, missed); resolves -1 vs T2.30 / +3 vs floor (in range, at the bottom).
- **Why it did not help:** the bug is fixed, but the clock moved, not shrank. Timeouts now land on winnable tasks (fastapi_11194@s1, fastapi_13207 x2, fastapi_14360@s1, fastapi_14616@s2, httpx_3672@s1): 6 of the 9 losses vs T2.30. Those sessions read 15-25 windows and either make the first edit near call 20 or never edit. The step-3 rule ("by call 10, never later than call 12") is not followed. get_status is never called.
- **Bundle:** reverted to T2.30 (git diff 8701d5c -- bundle/ is empty). Row 35bdd18 closed.
- **Next:** one change on T2.30 aimed at late or no first edit. No confirm without a human order. Not pushed.

### 2026-11-10 17:23 UTC — Round T2.31 on T2.30: write_file to /tmp always fails; tell the model to use run_command
- **Order (17:40 UTC):** continue on base T2.30 with the two-seed rule, one change per round, cluster of my choice. No confirm. Do not push.
- **Cluster choice:**
  - **Rejected, malformed loop:** one session (rich_3130@s1, 53 identical calls; the model kept saying "I will provide the old_string now" and never did) on a task no disc40 run has ever solved (0/29).
  - **Chosen, timeouts:** 9 sessions, 0 resolved. 4 are near-unsolvable tasks (rich_3506, rich_3521 ×2; 1/29 and 3/29 across all runs).
  - **The 3 winnable timeouts** (fastapi_5077, fastapi_9425, rich_2725 @s2; 17–28 of 29 runs resolve them) share one step: a `write_file` to `/tmp/repro.py` that fails with "Path traversal detected … escapes workspace root", after 700–1,600 tokens of composing, followed by heredoc retries.
- **Run-wide:** every `/tmp` write_file failed: T2.30 64/64, T2.29 72/72. T2.30 lost 61.6k completion tokens on them (~2 min of a 20-min clock per hit session), in 59/80 sessions and 8 of the 9 timeouts. The T2.24-family prompt causes it ("scratch goes under /tmp", "a script under /tmp"). The floor never hit it because it wrote repro files inside /workspace (hence its stray files).
- **T2.31 (bundle 35bdd18):** step 4 now says to create the /tmp script with `run_command` (`cat > /tmp/repro.py <<'EOF'` … `EOF`) because `write_file` cannot write outside /workspace. Prediction in the row. Launched 17:23 UTC (ETA ~22:05 UTC).

## Session Summary — 2026-11-10 17:15 UTC (stopped: T2.30 PASS; a sound111 confirm needs a human order)
- **Result:** T2.30 (T2.29 + submit gate, 8701d5c) **PASS** under the two-seed rule: 61/80 vs floor 57/80, +4 (12 wins, 8 losses), +2 on each seed. Guards pass (p50 +8.3%, at_cap 0.11 vs 0.14, ctx_err 0).
- **Caveats:**
  - The PASS is weak: exactly at the margin, sign-test p 0.50, and an estimated ~10% false-PASS rate.
  - Against T2.29 it is +2 (CLOSE).
  - The gate did not change the targeted behaviour (unchecked submits 7 → 8), so the extra +2 over T2.29 looks like noise, not mechanism.
  - The T2.29→T2.30 family is +2 / +4 over the floor on disc40. The T2.21/T2.24 family was also +2 on disc40 and −7 on sound111.
- **What improved vs floor (both T2.29 and T2.30):**
  - stray-file sessions 25 → 11
  - longest malformed-edit runs mostly ≤ 9 (floor 73/75), with the sed/python fallback in use
  - clean session endings 35 → 59
  - time-outs 11 → 9
  - graph-tool and outside-/workspace calls 0
- **Still open:**
  - one 53-call malformed loop (T2.30 s1)
  - test-file edits back to floor level (12 sessions), so cluster 2 is no longer a lead
  - no-edit sessions 6/80
- **State:** nothing running. `bundle/` = T2.30 (8701d5c), the current best base. Not pushed.
- **Decision for the human:** (a) run the sound111 confirm of T2.30 as `results/T2.30-111` (sound111 × s1 vs floor111 0.3784; KEEP ≥ +4, p < 0.10; p50 +10%, at_cap +0.10; ~7.5 h); or (b) keep mutating on T2.30 without a confirm. Next lead: the malformed-edit loop that escaped the fallback in s1. I'm holding instead of launching T2.31, so a 4.7 h screen doesn't delay a confirm you may want now.

### 2026-11-10 17:15 UTC — T2.30 PASS (+4 vs floor, +2 each seed; +2 vs T2.29); stopped for a confirm decision
- **Floor / best:** `results/floor` 57/80; best = T2.30 61/80 (8701d5c).
- **Runs since last status:** 1 (`T2.30`): 61/80, p50 5770, AT_CAP 9, STRAY 11, wall 4.8 h.
- **Details:** results.tsv row and the Session Summary above.
- **Blockers:** a human decision on the sound111 confirm.

### 2026-11-10 12:20 UTC — T2.29 CLOSE (+2 vs floor, +1 each seed) and kept as the better base; T2.30 (submit gate) launched
- **Floor / best:** `results/floor` 57/80 (two-seed screen floor). Base is now T2.29 (43ab3ba): 59/80, p50 5716 (+7.3%), at_cap 10/80 (floor 11), stray 6 (floor 25).
- **T2.29 verdict:** delta +2 (11 wins, 9 losses), +1 on each seed → CLOSE under the +4 rule; guards pass. Seed 1 vs T2.24 −1, vs floor-redo −1.
  - Draft predictions that held: p50, stray-file sessions, malformed-edit runs (longest 9/5 vs floor 73/75; the sed/python fallback was used 10 times), timeouts+turn-outs 11 (at the bound, equal to floor).
  - Missed: no-edit sessions 8/80 (≤4 predicted; floor 7) and submit loops 5 sessions (0 predicted; floor 2). Still, 53 sessions ended cleanly after submit vs 35 on the floor.
  - Test-file edits now touch **21 sessions vs floor 10**. This is loss-audit cluster 2, and the next candidate if it stays.
- **T2.30:** T2.29 + the 3806d8f submit gate (bundle commit 8701d5c). Prediction in the row. Launched after pre-flight.
- **Not pushed** (pushing was a one-off human order; back to no push unless it becomes standing).

### 2026-11-10 07:25 UTC — T2.29 running with draft v1; Mac amendment 3806d8f (submit gate) noted for the next round
- **T2.29** launched 07:15 UTC (disc40 × seeds 1 2, ETA ~12:00 UTC) with draft v1: system.md sha256 53a3457f, commit 43ab3ba. The amendment arrived after launch, so per the order the run continues unchanged.
- **Amendment 3806d8f (draft v2):** one sentence at the start of step 5: "Submit only after your check passed, or after two check calls whose failures are not caused by your change." It targets cluster 1 of the loss audit: 3 of 10 losses submitted an unchecked wrong fix. It is now merged into main (pull --rebase on human order; only this STATUS commit was rewritten, 43ab3ba was already on origin), but only in `drafts/`: `bundle/` stays v1 until the T2.29 verdict.
- **Next round candidate:** T2.29 + the 3806d8f sentence (v2), on whichever of floor or T2.29 is better per the two-seed rule.
- **Pre-flight false positive:** the Mac reports its relay and watcher no longer contain `eval_local.py`. From now on, if `check_install.py` still finds a process, I'll name it here instead of waiting.

### 2026-11-10 UTC — T2.29 (T2.24 prompt + Budget-Fit experience, Mac draft) committed and pre-registered under the two-seed screen
- **Bundle:** system.md = `drafts/t2.29-system.md` (sha256 53a3457f…, commit 43ab3ba); agent.yaml, sampling, eval_config and README byte-identical to Budget-Fit 7c511ee. Draft pulled from bb36c7d; my three unpushed local commits were rebased on top of it (disjoint files).
- **Screen:** disc40 × seeds 1 2 vs `results/floor` (57/80), rule acd270f. Prediction from `docs/prompt-v3-t2.29.md` is in the row. Also reported: the seed-1 delta vs `results/T2.24` (31/40) and vs floor-redo.
- **Loss clusters from `docs/t2.24-loss-audit.md` that the draft does not address** (for the next round; launch not held):
  1. **Wrong fix submitted without a passing check** (3/10 losses: fastapi_14873, requests_7205, requests_7427). In requests_7427 T2.24 submitted at call 9 with no check at all. The draft keeps "Submit (by call 16)", the five-call example, and adds "a typical fix takes 6 to 12 tool calls". All three pull toward early submission, and nothing ties `submit_patch` to a check that passed. Budget-Fit says to submit "once your targeted test passes".
  2. **Test-file edits** (T2.24 46 calls / 28 sessions vs floor 28 / 17; rich_3063 lost with 4 test edits and no source edit). The draft keeps T2.24's "discarded, leave them untouched" wording (chosen over T2.15's "reset", which read as permission), not Budget-Fit's flat prohibition. Watch test edits in T2.29; if they stay above the floor, that is the next sentence to try.
  Both are addressed or partly addressed elsewhere: late edits (step 3 "never later than call 12"), malformed loops (sed/python fallback), and submit loops (explicit ending).
- **Not addressed, minor:** the draft says "a minute or more of your 8" while sessions actually run on a 20-min clock (eval.py `--max-time-minutes 20`). This is the same 8-vs-20 gap as Budget-Fit's "8 minutes", so it isn't new.

### 2026-11-10 07:12 UTC — T2.28 aborted on human priority order; new direction: T2.24 prompt as base, Mac drafts
- **T2.28:** stopped ~6 min into seed 1 (SIGINT to eval_local; the harness removed its sandbox containers; vLLM untouched and healthy). Row marked `aborted`, with no metrics and no verdict. It may be re-run later.
- **New direction (human):** the next candidate builds on the T2.24 prompt (385085f system.md, hash dadc7677), improved with what Budget-Fit taught. The Mac session drafts the prompt. `bundle/` stays as it is (floor + T2.28 bullet, e726de5) until the Mac sends the new prompt; no runs until then.
- **My task meanwhile:** paired loss audit of T2.24-111 vs floor111 → `docs/t2.24-loss-audit.md`.
- **The two-seed screen rule (acd270f)** still stands for the next screen.

### 2026-11-10 UTC — Human decision (b) then (c): floor bundle restored; two-seed screen pre-registered; first mutation T2.28 proposed (NOT launched)
- **Bundle:** `bundle/` reverted to the floor (Budget-Fit), byte-identical to 7c511ee (system.md sha256 475cc9b7…; commit 8c49def).
- **New screen (pre-registered, applies from T2.28 on):** disc40 × seeds 1 and 2, i.e. `python3 scripts/eval.py --name X --seeds 1 2` (~4.7 h). Paired on 80 task-seed outcomes against `results/floor` (seeds 1,2: 57/80 = 0.7125; s1 29/40, s2 28/40) with `compare.py --stage screen --min-delta 4`.
  - **PASS:** delta ≥ +4 over the 80 pairs **and** neither seed's paired delta is negative, and all guards hold.
  - **REGRESS:** delta ≤ −4. Anything else is **CLOSE**.
  - **No sign test at screen:** at ~21 discordant pairs, p < 0.10 would need about +8. The screen stays a filter, and sound111 confirms (human order only) stay the test.
  - **Guards (T1.4, unchanged):** p50 completion tokens ≤ floor + 25% (floor 2-seed p50 5328 → ≤ 6660); at_cap share ≤ floor + 0.10 (11/80 = 0.1375 → ≤ 0.2375); ctx_err not up (floor 0).
  - **Noise basis:** floor seed pairs disagree on 13/10/9 tasks (T1.2), so the 80-pair delta has SD ≈ 4.6 under the null. Estimated false-PASS rate is ~10% with the per-seed condition, vs ~18% for the old +3 on one seed. A +4 PASS is still weak.
  - **Drift caveat:** floor-redo read s1 at 31 vs the floor's 29. If a PASS comes only from s1, I'll say so.
  - Also reported every screen: floor-redo delta on s1, the trace audit, and the time-out audit (below).
- **Time-out evidence** (scratchpad `timeout_audit.py`; floor-s1, floor-s2, floor111, T2.24-111):
  - Tool execution is ~0% of wall time. Generation runs at a steady 0.13–0.17 s per completion token in every run, so the 20-min clock is in effect a ~8k completion-token budget.
  - Time-out sessions total 7.0–7.9k completion tokens (others 4.5–5.6k). They spend 245–530 tokens per turn against ~200 in finished sessions.
  - Pooled floor runs: 29% of time-out tokens sit in single turns of ≥2,000 tokens, vs 6% in other sessions.
  - `get_status` was called 0 times in all 79 time-out sessions, and T2.27 showed a get_status trigger is ignored. So **shorter thinking** is the lever, not a time check.
  - thinking_budget 2048 (T2.4) is closed and is not re-run. T2.16's "think briefly" was bundled with a per-turn status line that caused 48 nudges, so the plain thinking sentence alone is untested on the floor.
- **T2.28 (first mutation, one change):** append one bullet to `## Budget` of the floor prompt:
  > - Your time is spent on your own reasoning, not on tools: tools answer in about a second, but every 1,000 tokens of thinking takes about two and a half minutes. Think in a short paragraph before each tool call; when you find yourself re-checking or weighing options at length, stop and make the tool call that settles it.
- **T2.28 prediction:**
  - Time-out sessions 11/80 → 5–9.
  - Share of tokens in ≥2k-token turns falls (floor ~10% overall).
  - p50 tokens −5..−15% vs 5328.
  - Resolves vs floor −2..+4, centre +1. A PASS (≥ +4) is unlikely, ~20%.
  - Risk: thinking-off halved scores publicly, so if resolves fall ≥3 the sentence is too strong.
- **Next:** waiting for a human go before editing `bundle/` and launching T2.28.

## Session Summary — 2026-11-09 23:00 UTC (stopped: confirm REGRESS, waiting for a human decision)
- **Result:** the T2.24 confirm (`results/T2.24-111`, sound111 × s1) resolved 35/111 against floor111's 42/111: delta −7 (3 wins, 10 losses), sign-test p 0.092, verdict **REGRESS**. The at_cap guard also fails (0.24 → 0.37, limit +0.10). p50 is +5.9%, inside the limit, and ctx_err stayed 0.
- **Why it lost:** 8 of 10 losses hit the 20-minute session limit or the 80-turn limit. Usually the model made fewer calls than the floor on the same task, so each call was slow (long thinking). Timeouts and turn limits rose 29 → 55, no-edit sessions 12 → 19, first-edit call p50 13 → 15, and repeated identical calls 528 → 1372. Two things improved: stray files (61 → 21) and FileEditErrors (17 → 16, flat).
- **What it means:** the screen said +2 on disc40 and the confirm says −7 on sound111. The seven rounds of disc40 selection among T2.21 mutations did not carry over. The disc40 single-seed screen is noise (±2) at best and misleading at worst for prompt rewrites. The T2.21 family (rewrite, ~570 words) does worse than Budget-Fit on the held-out set, mainly on wall time.
- **State:** nothing running. `bundle/` is still T2.24 (385085f), and no screen will run on it until you decide. Floor/Budget-Fit is the better base by the confirm.
- **Why I stopped instead of resuming rounds:** the order says resume from the better base, which is now the floor. But the instrument (disc40 × s1) that picked every round just failed to predict the held-out result. More 2.5-h screens judged on it would mostly measure noise. Options for you: (a) revert `bundle/` to the floor bundle and resume GEPA rounds on Budget-Fit with the same screen; (b) change the screen first (e.g. disc40 × 2 seeds, or a larger slice of sound111), then resume; (c) target the wall-time cluster directly (shorter thinking, a time check) on the floor bundle.
- **Not done:** no push, no submission, no restarts.

### 2026-11-09 23:00 UTC — T2.24-111 confirm: REGRESS (−7 vs floor111, at_cap guard fails); stopped
- **Floor / best METRIC:** `results/floor111` 0.3784 (42/111) remains the best confirmed result.
- **Runs since last status:** 1 (`T2.24-111`): 35/111 = 0.3153, p50 6514, AT_CAP 41, STRAY 13, wall 7.6 h.
- **What was tried:** the human-ordered confirm of T2.24. Details in the Session Summary above and the results.tsv row (51417e1).
- **Next:** waiting for a human decision. Mutation rounds stay paused.
- **Blockers:** the decision on base and screen design (see the Session Summary).

### 2026-11-09 15:05 UTC — T2.27 (round 6) CLOSE, −1 vs T2.24; reverted; sound111 confirm T2.24-111 launched
- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); base T2.24 (385085f) 31/40. Confirm floor `results/floor111` 0.3784 (42/111).
- **Runs since last status:** 1 (`T2.27`): 30/40, p50 5957, AT_CAP 7, STRAY 4. Running now: `T2.24-111` (sound111 × s1, started 15:03 UTC, ~7.3 h, ETA ~22:20 UTC).
- **What was tried:** round 6, a time trigger for the best-guess edit. vs floor +1 (W4 L3), vs floor-redo −1, vs T2.24 −1 (W5 L6): CLOSE. Guards pass vs floor, but p50 is +24.8%, just inside the limit, and +15.4% vs T2.24. Target cluster moved a little: no-edit sessions 5→3, empty-diff patches 6→4. But get_status calls *fell* 12→7, so the model did not follow the trigger, and repeated identical calls rose 180→400. Reverted; bundle diff vs 385085f is empty. T2.27 did not beat T2.24, so the confirm is T2.24 as ordered (noted in the row).
- **Confirm rules (T1.3):** KEEP at ≥ +4 vs floor111 with sign-test p < 0.10; p50 ≤ +10% (6152 → ≤ 6767), at_cap ≤ floor + 0.10, ctx_err not up. Prediction pre-registered: delta −1..+6, centre +2; KEEP ~30%.
- **Next:** wait for T2.24-111, judge with `compare.py --stage confirm results/floor111/metrics.json results/T2.24-111/metrics.json`, and write the verdict. Mutation rounds are paused until then; they resume from the better base afterwards.
- **Blockers:** none.

### 2026-11-09 13:20 UTC — Human order: sound111 confirm of T2.24 after T2.27; mutation rounds paused

- **Order (Mac, user):** when T2.27 finishes and is judged, launch the T1.3 confirm of T2.24 (bundle 385085f): sound111 × seed 1 as `results/T2.24-111`, stage confirm, paired against `results/floor111` (0.3784). KEEP at ≥ +4 with sign-test p < 0.10. Guards: p50 +10 % (confirm), at_cap floor + 0.10, ctx_err not up. No concurrency with T2.27. Mutation rounds pause while the confirm runs and resume from the better base after its verdict. If T2.27 beats T2.24 on resolves, T2.24 is still the one confirmed, and T2.27 is noted in the row.
- **Expected wall time:** about 7.3 h (floor111 took 7.28 h).

### 2026-11-09 13:00 UTC — T2.26 (round 5) −2 vs base; reverted to T2.24; round 6 (T2.27) launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1). Working base = T2.24 (385085f), 31/40, p50 5163.
- **Runs since last status:** 1 (`T2.26`): 29/40, p50 5758, AT_CAP 6, STRAY 5.
- **What was tried:** round 5, the T2.22 submit sentence on T2.24. vs floor +0, vs T2.24 −2 → reverted. Repeated identical calls 132, the lowest of any rewrite run; one submit loop remained.
- **Mutation tally so far (vs base):** R1 −1, R2 −5, R3 +0 at lower p50 (new base), R4 −2, R5 −2. Nothing has beaten 31/40, and the single-seed caveat (10:25 block) still applies.
- **Round 6 = T2.27:** a time trigger for the best-guess edit. Empty-diff losses die on the 20-min clock after only 10–30 calls (1–2 min per call), so "edit by call 10" never fires. The rule now also fires when `get_status`, checked after call 6, shows half the time used.
- **Blockers:** none.

### 2026-11-09 10:25 UTC — T2.25 (round 4) −2 vs base; reverted to T2.24; round 5 (T2.26) launched; noise caveat

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1). Working base = T2.24 (385085f), 31/40, p50 5163.
- **Runs since last status:** 1 (`T2.25`): 29/40, p50 5389, AT_CAP 7, STRAY 8.
- **What was tried:** round 4, "old_string must not end with `:`". Both target losses came back (fastapi_13207, rich_3718), but edit loops appeared in 4 other sessions and submit loops in 4. vs floor +0, vs T2.24 −2 → reverted.
- **Round 5 = T2.26:** the T2.22 submit sentence on T2.24. On T2.21 it removed submit loops entirely (6 → 0).
- **Noise caveat, for the human:** between near-identical prompts, 5–7 tasks flip in each direction per single-seed run, and loop counts move about as much. Single-seed rounds therefore cannot tell a ±2 change from noise. The ranking T2.24 ≈ T2.21 ≈ T2.13 (31/40) > T2.22, T2.25 (29–30) is not reliable at this resolution. Two ways to make the loop decisive: screen each round on seeds 1+2 (doubles wall time to about 5 h per round), or confirm the 31/40 group on sound111 (needs a human order). I am continuing single-seed rounds as ordered.
- **Blockers:** none.

### 2026-11-09 07:50 UTC — T2.24 (round 3) ties T2.21 at lower cost → new base; round 4 (T2.25) launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1). **Working base = T2.24 (385085f)**, 31/40, p50 5163.
- **Runs since last status:** 1 (`T2.24`): 31/40, p50/p90 5163/8355, AT_CAP 7, STRAY 3.
- **What was tried:** round 3, recovery rule for malformed edit_file calls. vs floor +2 (CLOSE); vs T2.21 +0 with p50 −8.6 % → new base under the tie-break rule. Repeated identical calls 459 → 180; submit loops 6 → 1 sessions; edit loops 3 → 2; stray files 3.
- **Losses:** 6 of 9 have an empty diff. Two are malformed-edit loops that survived the rule (43 and 35 calls). In both, the parser turned the `old_string` text into a key, cut at a colon (`if title_text is not None`). Four are read-only, among them the rich_3506/3521 pair with runaway turns, which fails in every run.
- **Round 4 = T2.25:** the recovery sentence adds "does not end with `:`".
- **Note:** `check_install` warns on a dirty tree between the bundle edit and its commit; it is clean at every launch.
- **Blockers:** none.

### 2026-11-09 05:15 UTC — T2.23 (round 2) REGRESS; reverted to T2.21; round 3 (T2.24) launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1). Working base = T2.21 (48a5766), 31/40.
- **Runs since last status:** 1 (`T2.23`): 26/40, p50 5829, AT_CAP 7, STRAY 6.
- **What was tried:** round 2, "on 'Wait' or re-checking, make the settling tool call". Runaway turns fell (4 → 2 sessions) but loops grew (submit loops 6 → 9 sessions, edit_file loops 3 → 4; repeated identical calls 718). vs floor −3 → **REGRESS**; vs T2.21 −5. Reverted. Lesson: urging the model toward calls, rather than toward a specific call, feeds the loops.
- **Round 3 cluster, found in the traces:** every edit_file loop of more than 10 repeats in T2.21–T2.23 is a malformed call. The tool-call parser has dropped `old_string` ("mandatory input parameters are not present: old_string"), sometimes turning its text into a key. The model then resends the same broken call 12–72 times. Sessions with the error: floor-s1 4, T2.21 3, T2.22 6, T2.23 10. **T2.24** appends a recovery sentence to the FileEditError rule: argument order filepath/old_string/new_string, and an `old_string` of one or two lines with no quotes or backslashes.
- **Running list:** submit-loop fix (T2.22's sentence; worked mechanically, −1 on resolves, likely noise) can be stacked once the edit-loop round is in. Wrong fixes are not yet addressed.
- **Blockers:** none.

### 2026-11-09 02:40 UTC — T2.22 (round 1) CLOSE, worse than base; reverted to T2.21; round 2 (T2.23) launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1). Working base = T2.21 (48a5766), 31/40.
- **Runs since last status:** 1 (`T2.22`): 30/40, p50 5480, AT_CAP 8, STRAY 8.
- **What was tried:** round 1, "submit once, then a one-line summary with no tool call". The target cluster was fixed as predicted (submit-loop sessions 6 → 0; repeated identical calls 459 → 120), and both loop losses came back. But 5 other fastapi tasks were lost to the 20-min timeout. vs floor +1, vs T2.21 −1 → **T2.21 is the better base; T2.22 reverted.** The sentence stays a candidate for a later round.
- **A correction to my own analysis:** I first read the counts as "timeouts never resolve". That is an artifact: `swegemma/harness/verification.py:697` clears `error` when a task resolves, so a resolved timeout no longer shows as one. Timed-out sessions are graded on their disk diff.
- **Round 2 cluster:** runaway reasoning turns, single turns at the ~4,100-token per-call ceiling ("Wait, …" monologues). Sessions with such turns: floor-s1 2, floor-redo 1, T2.13 1, **T2.21 4 (3 unresolved), T2.22 4 (3 unresolved)**. In T2.21 they are exactly the three read-only timeout losses. **T2.23** appends one sentence to the "think in a few sentences" rule: on "Wait" or re-checking, stop and make the tool call that settles it.
- **Next:** round 3 picks from the T2.23 traces. Remaining clusters: identical failing edit_file loops (one session per run, ~50 turns), the submit sentence, wrong fixes.
- **Blockers:** none.

### 2026-11-08 23:55 UTC — T2.21 rewrite v2 CLOSE (+2, guards pass); kept as mutation base per human order; round 1 (T2.22) launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. **Working base = T2.21 bundle (48a5766)**, by human order, not by PASS. `git diff 7c511ee HEAD -- bundle/` is intentionally non-empty from here on.
- **Runs since last status:** 1 (`T2.21`, disc40 × s1, 141.5 min): 31/40, p50/p90 5650/7653, submit 0.93, CTX_ERR 0, AT_CAP 5, STRAY 8.
- **What was tried:** T2.21 first-principles rewrite (docs/prompt-rewrite-v2.md). vs floor wins 6, losses 4, delta +2 → **CLOSE**; guards pass (p50 +18.4 %, at_cap 0.12 → 0.12). floor-redo +0. Ties T2.13 on resolves (31/40) with lower p90 and a different failure profile.
- **Trace audit vs floor-s1:** first-edit p50 9 (11); after-edit p50 10 (10); no-edit 3 (4); repeated identical calls 459 in 35 sessions (168 in 34); python -c 44 (25); pytest 7 (19); submit_patch called 35/40 (31/40). Full numbers in the row.
- **Failure clusters in T2.21:** (a) **submit loops**, 6 sessions with >3 submit_patch calls, several running to the 80-turn limit, about 330 of the 459 repeats, 2 of 9 losses. Cause: the prompt never says how a session ends, while the floor's "output a short summary to end the session" did (floor-s1: 0 loop sessions; T2.15, also without it: 10). (b) 3 read-only sessions killed by the 20-min session timeout after 7–20 slow calls. (c) one identical failing edit_file ×48. (d) 3 wrong fixes.
- **Human order (Mac, 2026-11-08):** mutate from T2.21 and keep going; this replaces the "one revision round then stop" rule. Each round: read the latest traces, pick the dominant failure cluster, change one rule or add one targeted sentence/example, pre-register, screen disc40 × s1 vs `results/floor` with the T1.4 guards, report the same audit, then mutate from the better of the two. T2.17–T2.20 parked. No sound111 confirm without a user order. **My operating reading of "better":** more resolves vs floor; on a tie, the one that passes the guards with lower p50, then lower at_cap. A mutant that is not better is reverted to the base.
- **Round 1 = T2.22:** step 5's last clause changed to tell the model how to end: call `submit_patch` once; on `"status": "ok"`, reply with a one-line summary and no tool call; never call it twice.
- **Blockers:** none.

### 2026-11-08 21:20 UTC — T2.13 stack CLOSE (+2, best screen so far, all guards pass); reverted; T2.21 rewrite v2 launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS yet).
- **Runs since last status:** 1 (`T2.13`, disc40 × s1, 137.7 min): 31/40, p50/p90 5412/8119, submit 0.97, CTX_ERR 0, AT_CAP 5, STRAY 1.
- **What was tried:** T2.13 stack = floor + review changes 1, 6, 4, 3. vs floor: wins 5, losses 3, delta +2 → **CLOSE**, one short of PASS. Guards pass: p50 +13.4 %, at_cap unchanged. floor-redo delta +0. The stack is the strongest screen so far and the cleanest in behaviour: stray files 16 → 2, test-file edits 21 → 1, calls after first edit p50 10 → 6, submit_patch 31 → 35 of 40. Reverted per rule; worth a human look as a confirm candidate (I have not run one; confirms need a human order).
- **Human order (Mac, ddb1062):** T2.21 = docs/prompt-rewrite-v2.md, system.md replaced wholesale, runs now, before T2.17–T2.20. If CLOSE: one GEPA-style revision round, then stop prompt work (LoRA plan; I will stop and wait rather than start it). If PASS: T2.17–T2.20 superseded.
- **Trace audit definitions** (T2.21 note): "first edit" = first edit_file/write_file to a non-test, non-/tmp, non-repro path; floor-s1 gives first-edit p50 11, after-edit p50 10, no-edit 4/40, repeated identical calls 168 in 34 sessions, submit_patch 31/40. These differ from the doc's table (first edit p50 6 resolved), which used a different definition or pooled four floor runs; T2.21 is compared against floor-s1 counted the same way.
- **Next:** T2.21 (launched).
- **Blockers:** none.

### 2026-11-08 18:55 UTC — T2.16 CLOSE (−1; status line causes text-only turns); reverted; T2.13 stack launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS yet).
- **Runs since last status:** 1 (`T2.16`, disc40 × s1, 144.2 min): 28/40, p50/p90 5613/7814, submit 0.85, CTX_ERR 0, AT_CAP 8, STRAY 13.
- **What was tried:** T2.16 reduced thinking + one-line status before each call (exact doc text, end of ## Budget, floor base). vs floor: wins 5, losses 6, delta −1 → **CLOSE**; guards pass (p50 +17.6 %, at_cap 0.12 → 0.20). floor-redo delta −3.
- **Mechanism (traces):** text-only turns ("nudges") 48 in 24 sessions vs 0 on floor-s1. The model writes the status line as a message *instead of* a tool call, often copying the template literally ("file or symbol | … | next"), and the harness re-prompts. So the status line costs turns rather than saving them. Failed edit_file also rose 3 → 11. If the reduced-thinking half is worth testing alone, it needs the status-line sentence removed; I have not queued that, since it is not in the human's list.
- **Next:** T2.13 stack (T2.15 closed, so the stack runs): floor + changes 1, 6, 4, 3. Then T2.17–T2.20 singly.
- **Blockers:** none.

### 2026-11-08 16:25 UTC — T2.15 rewrite CLOSE (+0; p50 +32.8 % and at_cap fail guards); reverted; T2.16 on floor launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS yet).
- **Runs since last status:** 1 (`T2.15`, disc40 × s1, 159.1 min): 29/40, p50/p90 6336/8460, submit 0.85, CTX_ERR 0, AT_CAP 10, STRAY 7.
- **What was tried:** T2.15 research rewrite (384 words replacing 750, exact doc text). vs floor: wins 5, losses 5, delta +0 → **CLOSE**; fails p50 (+32.8 %) and at_cap (0.12 → 0.25) guards. floor-redo delta −2. The pre-registered cost prediction (p50 −10..−25 %) was wrong in sign.
- **Trace counts** vs floor-s1: failed edit_file 2/1 vs 3/3; bare pytest 0 vs 0; **test-file edits 73/15 vs 21/6**; stray new files 12/7 vs 16/13; nudges 0 vs 0. The shorter prompt traded stray files for test editing: "test and config files you touch are reset before grading" appears to read as licence to edit tests, and the floor's NEVER-edit-tests bullets are gone. If the rewrite is retried, the first fix is one affirmative sentence: "Do not edit or create test files; check with existing tests only."
- **Queue consequence:** T2.15 closed, so T2.13 stack runs after T2.16. T2.16 base = floor (T2.15 tied on resolves but cost more).
- **Next:** T2.16 reduced thinking + status line on floor, at the end of "## Budget" (doc placement for a floor base).
- **Blockers:** none.

### 2026-11-08 13:45 UTC — T2.14 screen CLOSE (+0, cost neutral); reverted; T2.15 launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS yet).
- **Runs since last status:** 1 (`T2.14`, disc40 × s1, 141.8 min): 29/40, p50/p90 4902/7872, submit 0.90, CTX_ERR 0, AT_CAP 6, STRAY 14.
- **What was tried:** T2.14 one worked example per task type (exact section from docs/one-shot-examples.md). vs floor: wins 3, losses 3, delta +0 → **CLOSE**. Guards (T1.4: p50 +25 %, at_cap floor + 0.10, ctx_err) all pass: p50 +2.7 %, at_cap 0.12 → 0.15. floor-redo delta −2, p50 −3.1 %. Per category vs floor (my classification): bug fix W2 L2 (n22), feature W0 L1 (n7), behaviour W1 L0 (n10), docs W0 L0 (n1). No category moved. Reverted.
- **Notable:** the largest addition so far (+520 tokens) is the first that did not raise completion p50; concrete examples seem to cost less than abstract rules. Test-file edits fell 21 → 7 against floor-s1; failed edit_file calls rose 3 → 7.
- **Next:** T2.15 research rewrite (launched).
- **Blockers:** none.

### 2026-11-08 11:15 UTC — T2.7 screen CLOSE (−2; fails p50 and at_cap guards); reverted; queue updated from docs/prompt-research-queue.md; T2.14 next

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS yet).
- **Runs since last status:** 1 (`T2.7`, disc40 × s1, 157.7 min): 27/40, p50/p90 5412/7728, submit 0.85, CTX_ERR 0, AT_CAP 10, STRAY 13.
- **What was tried:** T2.7 localisation prior (git-grep bullet replaced by "main package dir first, widen to *.py only if nothing"). vs floor: wins 5, losses 7, delta −2 → **CLOSE**, judged with the pre-T1.4 guards it launched under (p50 +10 %); it would fail the cost guards under T1.4 too (p50 +13.4 % passes +25 %, but at_cap 0.12 → 0.25 exceeds floor + 0.10). floor-redo delta −4. Three of the seven losses are rich; restricting the first search to the package directory probably hid the right file. Reverted. Eleven screens, eleven CLOSE.
- **Queue (human, 2026-11-08, docs/prompt-research-queue.md):** T2.14 (one worked example per task type) → **T2.15** full system.md rewrite (~384 words replacing 750) → **T2.16** reduced-thinking + status line on the better of floor / T2.15 → T2.13 stack only if T2.15 closes → T2.17–T2.20 singly. The doc's argument for why single sentences keep closing replaces my planned Next-tier proposal block.
- **Prepared for T2.15:** per-session trace counter (scratchpad, not committed; scripts are Tier 1). Baselines, total / sessions-with: floor-s1 failed edit_file 3/3, bare pytest 0, test-file edits 21/6, stray new files 16/13, nudges 0; floor-redo 5/4, 0, 16/8, 22/15, 2/1. "Nudge" = a text-only agent turn followed by another tool call; the harness logs no nudge event.
- **Next:** T2.14 screen, now (screen guards per T1.4: p50 +25 %, at_cap floor + 0.10, ctx_err not up).
- **Blockers:** none.

### 2026-11-08 08:30 UTC — T2.10 screen CLOSE (+0, cost neutral); reverted; T2.7 launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS yet).
- **Runs since last status:** 1 (`T2.10`, disc40 × s1, 142.1 min): 29/40, p50/p90 4854/7610, submit 0.90, CTX_ERR 0, AT_CAP 5, STRAY 15.
- **What was tried:** T2.10 edit over write (review change 3, replaces one bullet). vs floor: wins 5, losses 5, delta +0 → **CLOSE**. **No cost penalty**: p50 +1.7 %, at_cap unchanged. floor-redo delta −2, p50 −4.1 %. Reverted. Change 3 qualifies for the T2.13 stack (human condition: "if T2.10 closes without a cost penalty").
- **Token question, update:** T2.10 ran late and still has a low p50 (4854), so the server-slows-with-uptime explanation (06:00 block) looks weaker. The one prompt edit that replaced text instead of adding it is the one that cost nothing; T2.1, which removed a bullet, was also low (4902). Working hypothesis: every added instruction costs tokens; replacing or removing text does not.
- **Human order (2026-11-08) in the queue:** after T2.7, T2.13 = floor + changes 1, 6, 4 and (now) 3 in one bundle. Caveat already given to the human: changes 1+6 (T2.6: −1, p50 +11.5 %) and 4 (T2.11: +1, p50 +18 %) were neither +1s nor cost-neutral alone, so T2.13 will most likely fail the p50 guard. Then a Next-tier proposal block and its first axis.
- **Next:** T2.7 localisation prior (last single axis in the queue).
- **Blockers:** none. F-005 recurred 01:20–08:00 UTC (logged, 842e9b5); the screens were unaffected.

### 2026-11-08 06:00 UTC — T2.11 screen CLOSE (+1; p50 +18 % fails guard); reverted; T2.10 launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS yet).
- **Runs since last status:** 1 (`T2.11`, disc40 × s1, 146.9 min): 30/40, p50/p90 5629/8118, submit 0.90, CTX_ERR 0, AT_CAP 6, STRAY 15.
- **What was tried:** T2.11 twin-fix bullet (review change 4). vs floor: wins 5, losses 4, delta +1 → **CLOSE**; p50 +18.0 % fails the guard. floor-redo delta −1, p50 +11.2 %. Reverted.
- **Token trend, a second explanation:** p50 by launch order since Nov 6: T2.1 4902, T2.2 5202, T2.3 5014, floor-redo 5060, T2.4 5399, T2.5 5661, T2.6 5319, T2.12 5830, T2.11 5629. That rises with time as well as with prompt additions, so "prompt edits cost tokens" (03:30 block) and "the server or sandbox slows over a long uptime" are confounded. A second unchanged-floor run (`floor-redo2`) after the queue would separate them; it would also re-check the resolve-rate drift. Recommended; not run, since it is not in the standing queue.
- **Next:** T2.10 edit over write (review change 3), then T2.7 (last in the queue).
- **Blockers:** none.

### 2026-11-08 03:30 UTC — T2.12 screen CLOSE (+0; p50 +22 % fails guard); reverted; T2.11 launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS yet).
- **Runs since last status:** 1 (`T2.12`, disc40 × s1, 147.3 min): 29/40, p50/p90 5830/7866, submit 0.93, CTX_ERR 0, AT_CAP 8, STRAY 14.
- **What was tried:** T2.12 test cost rule (review change 2). vs floor: wins 4, losses 4, delta +0 → **CLOSE**; p50 +22.2 % fails the guard; at_cap 0.12 → 0.20 (inside its +0.10 guard). floor-redo delta −2. Reverted.
- **Pattern across the prompt edits:** vs floor-redo, p50 tokens rose on all three (T2.5 +11.9 %, T2.6 +5.1 %, T2.12 +15.2 %) and resolves fell (−1, −3, −2). Each edit I predicted would shorten sessions lengthened them. Hypothesis, untested: the Budget-Fit prompt is near a local optimum for this model, and any new instruction costs attention or adds turns. Reading a few traces (call counts per session, T2.12 vs floor-redo) would test it; I have not done that.
- **Next:** T2.11 twin fix (review change 4).
- **Blockers:** none.

### 2026-11-08 00:55 UTC — T2.6 screen CLOSE (−1; STRAY 1); reverted; T2.12 launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS yet).
- **Runs since last status:** 1 (`T2.6`, disc40 × s1, 140.3 min): 28/40, p50/p90 5319/7423, submit 0.93, CTX_ERR 0, AT_CAP 6, **STRAY 1**.
- **What was tried:** T2.6 = review change 1 (scratch files in /tmp) + change 6 (line 10 wording), bundled by human order. vs floor: wins 3, losses 4, delta −1 → **CLOSE**; p50 +11.5 % also over the guard. floor-redo delta −3 (would be REGRESS against it; context only). Reverted.
- **Finding:** the rule does what it says (stray-file patches 13–17 → 1 per 40), but resolves did not move. Stray files under /workspace do not cost the grade on this harness, so STRAY is a hygiene column, not a lever for METRIC. If stray files matter on Kaggle (patch size, a scorer rule), this edit is worth revisiting as a cost-free cleanup; that is the human's call.
- **Correction:** my previous chat message gave the T2.5 revert as "0de1d6a-range"; the actual revert commit is 9224c46.
- **Next:** T2.12 test cost rule (review change 2, replaces the "After your edit" bullet).
- **Blockers:** none.

### 2026-11-07 22:35 UTC — T2.5 screen CLOSE (+1; p50 +18.6 % fails guard); reverted; T2.6 launched

- **Floor / best METRIC:** screen floor `results/floor` (29/40 s1); confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS yet).
- **Runs since last status:** 1 (`T2.5`, disc40 × s1, 145.5 min): 30/40, p50/p90 5661/8066, submit 0.90, CTX_ERR 0, AT_CAP 7, STRAY 13.
- **What was tried:** T2.5 budget rule, edit by call 12 → 8 (one bullet). vs floor: wins 6, losses 5, delta +1 → **CLOSE**; the p50 token guard fails as well (+18.6 %), at_cap 0.12 → 0.17. floor-redo delta −1. Pushing the agent to edit sooner made it spend more tokens (more correction rounds after early guesses, presumably). Reverted.
- **Queue (standing order 21:50 UTC + docs/prompt-review-changes.md):** T2.6 (review changes 1 + 6, bundled by human order) → T2.12 test cost rule (review change 2; new id, because program.md's T2.8 is timeout_seconds) → T2.11 twin fix (change 4) → T2.10 edit over write (change 3) → T2.7 localisation prior.
- **Next:** T2.6 screen, launched right after this block.
- **Blockers:** none.

### 2026-11-07 20:05 UTC — human decision: screen floor stays `results/floor`; floor-switch blocker cleared

- **Floor / best METRIC:** screen floor `results/floor` (disc40 s1 29/40) **stays**, by human decision. `results/floor-redo` (31/40) is drift evidence only. Confirm floor `floor111` 0.3784.
- **Runs since last status:** 0 complete; `T2.5` screen in progress (bb92d59, edit by call 8).
- **What was decided:** verdicts are judged against `results/floor` as before. Every screen row also notes its floor-redo delta for context. Because the floor reads about +2 low, a screen PASS at exactly +3 is marked **weak** in its note. No confirm run without a human order.
- **Next:** T2.5 verdict, then T2.6 prompt test policy ("repro in /tmp, never /workspace").
- **Blockers:** none (the floor-switch blocker from the 19:50 block is cleared).

### Session Summary 2026-11-07

- **Best METRIC:** no change kept. Screen floor `floor` 0.7125 (disc40 s1,2; s1 = 29/40), recommended replacement `floor-redo` 31/40 (0.7750); confirm floor `floor111` 0.3784. `bundle/` is byte-identical to the 7c511ee floor (hashes 6807…, 571a…, 916c…, 475c…).
- **Runs and verdicts (disc40 × seed 1, screens only under the standing orders):**

  | Run | Change | Resolved | vs `floor` | vs `floor-redo` | Verdict |
  |---|---|---|---|---|---|
  | T2.1 | drop 3 graph tools + their prompt bullet | 31/40 | +2 (6/4) | +0 (3/3) | CLOSE, reverted |
  | T2.2 | `max_tool_calls` 35 | 31/40 | +2 (4/2), p50 +9.0 % | +0 (3/3) | CLOSE, reverted |
  | T2.3 | `max_output_tokens` 6144 | 30/40 | +1 (4/3) | −1 (4/5) | CLOSE, reverted |
  | floor-redo | none (measurement) | 31/40 | +2 (4/2) | — | floor drift confirmed |
  | T2.4 | `thinking_budget` 2048 | 29/40 | +0 (4/4), **p50 +13.1 % fails guard** | −2 (2/4) | CLOSE, reverted |

  Pre-flight passed before every launch; no confirms ran, so there was nothing to defer (no PASS). Axes T2.1–T2.4 are closed at their first sweep values; T2.2's 45 and T2.3's 12288 / T2.4's 6144 were not tried under screens-only orders.
- **Top friction:** none new. F-007 is resolved by a9224ec (verified on the script's own exit code). F-005 did not recur over about 12 h of load. The one hiccup was mine: `git revert -q` is not a valid flag, so the first revert failed cleanly and was redone with `--no-commit`.
- **Open problems for the human:**
  1. **Switch the screen floor to `floor-redo`?** The unchanged bundle scores +2 against `results/floor` today. Four post-Nov-6 runs all landed at 31/40, against 29/28/29 on Nov 3. Against the old floor a null candidate starts at about +2, which makes the +3 PASS bar about +1 real.
  2. **Why it drifted:** AT_CAP fell from 11/80 (Nov 3) to 3–7/40 per run, so sessions now finish faster. Candidates: 9373ade (eval_local endpoint/sandbox from the environment), vLLM or server load, Docker state. Not investigated.
  3. **Effect sizes:** all four axes land within ±2 of floor-redo, consistent with docs/noise.md's warning that effects under about 8 points are undetectable. The remaining axes most likely to move ≥ 3 tasks are the prompt ones; T2.6 (test policy) targets the STRAY column, still at 12–17/40.
  4. **Next axis on resume:** T2.5 prompt budget rule ("edit by call 8").
- **Surprise:** T2.4 went the opposite way on cost. Halving the thinking budget raised p50 completion tokens (+6.7 % vs floor-redo) and dropped the submit rate to 0.85. One explanation is that less thinking per turn means more turns and more visible output, so the session spends more tokens in total. The bigger lesson of the day is that the floor itself moved by as much as the screen margin: the most useful run of the session was the one that changed nothing.

### 2026-11-07 19:50 UTC — T2.4 screen CLOSE (+0; p50 guard fails); reverted; STOP

- **Floor / best METRIC:** screen floor `floor` (29/40 s1), recommended `floor-redo` (31/40); confirm floor `floor111` 0.3784. Working base = floor bundle.
- **Runs since last status:** 1 (`T2.4`, disc40 × s1, 144.7 min): 29/40, p50/p90 5399/7998, submit 0.85, CTX_ERR 0, AT_CAP 7, STRAY 17.
- **What was tried:** T2.4 `thinking_budget` 4096 → 2048. vs `floor`: wins 4, losses 4, delta +0 → **CLOSE**; p50 tokens +13.1 % also breaks the +10 % guard. vs `floor-redo`: delta −2, p50 +6.7 %, at_cap 0.07 → 0.17. Reverted; axis closed.
- **Next:** STOP (8-hour window over). On resume: T2.5, after the human decides the screen floor.
- **Blockers:** floor-switch decision (human).

### 2026-11-07 17:15 UTC — floor-redo 31/40: the +2 deltas of T2.1 and T2.2 were floor drift, not effects

- **Floor / best METRIC:** screen floor still `floor` (disc40 s1 29/40) as ordered; recommended replacement `floor-redo` (31/40). Confirm floor `floor111` 0.3784.
- **Runs since last status:** 1 (`floor-redo`, unchanged floor bundle at 0526265, hashes = 7c511ee, disc40 × s1, 139.4 min): 31/40, p50/p90 5060/8037, submit 0.95, CTX_ERR 0, AT_CAP 3, STRAY 16.
- **Delta vs `results/floor`:** wins 4, losses 2, **delta +2** with no bundle change at all: the same +2 that T2.1 and T2.2 scored.
- **Reading:** floor-redo also lands at 31/40, so the T2.1 and T2.2 deltas of +2 were drift of the floor, not effects. That makes four post-Nov-6 disc40 runs at 31/40 (floor111's same-seed re-run, T2.1, T2.2, floor-redo) against 29/28/29 on Nov 3. Re-paired against floor-redo, the three screens are T2.1 +0 (3 wins / 3 losses), T2.2 +0 (3/3), T2.3 −1 (4/5): all CLOSE either way, so no verdict changes. AT_CAP fell too (floor 11/80 → 3–6/40 now), which suggests the Spark serves faster than on Nov 3; I have not looked for the cause (candidates: the 9373ade env-var change to eval_local.py, server load).
- **Recommendation (not acted on):** use `results/floor-redo` as the screen floor for later axes. Against the old floor a null candidate starts about +2, so a +3 PASS would mean about +1 real. floor111 (Nov 6) already postdates the shift, so the confirm floor looks fine. Switching the floor is the human's decision; T2.4 will still pair against `results/floor` as ordered, and I will also report its delta against floor-redo.
- **Next:** T2.4 `thinking_budget` 4096 → 2048.
- **Blockers:** none.

### 2026-11-07 14:55 UTC — T2.3 screen CLOSE (+1); reverted; floor-redo next (human addendum)

- **Floor / best METRIC:** screen floor `floor` (disc40 s1 29/40) / confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS so far).
- **Runs since last status:** 1 (`T2.3`, disc40 × s1, 136.4 min): 30/40, p50/p90 5014/7587, submit 0.93, CTX_ERR 0, AT_CAP 4, STRAY 13.
- **What was tried:** T2.3 `max_output_tokens` 8192 → 6144. Paired: wins 4, losses 3, delta +1 → **CLOSE**. Cost guards fine (p50 +5.1%). The predicted truncation damage did not show (submit 0.93, CTX_ERR 0). Reverted; axis closed at its first value.
- **Next:** `floor-redo`, the unchanged floor bundle on disc40 × s1 (human addendum, testing the 31/40 drift observation), then T2.4 `thinking_budget` 2048.
- **Blockers:** none.

### 2026-11-07 12:40 UTC — T2.2 screen CLOSE (+2); reverted; possible baseline drift; T2.3 next

- **Floor / best METRIC:** screen floor `floor` (disc40 s1 29/40) / confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS so far).
- **Runs since last status:** 1 (`T2.2`, disc40 × s1, 139.9 min): 31/40, p50/p90 5202/7891, submit 0.88, CTX_ERR 0, AT_CAP 6, STRAY 6.
- **What was tried:** T2.2 `max_tool_calls` 28 → 35 (prompt still says 28). Paired: wins 4, losses 2, delta +2 → **CLOSE**. p50 tokens +9.0% (just under the +10 % guard), at_cap 0.12 → 0.15. Reverted; axis closed at its first value (no 45 under screens-only orders).
- **Observation for the human, possible drift:** every disc40 run since 2026-11-06 resolves 31/40 (the floor111 same-seed re-run, T2.1, T2.2), against 29/28/29 for the three Nov 3 floor seeds (task-wise expectation 28.7). Each is ~1.2 SD; together ~2 SD. If the harness or server drifted between Nov 3 and Nov 6 (9373ade moved eval_local's endpoint and sandbox to env vars in that window), `results/floor` is about 2 tasks low and a +3 screen means about +1 real. Suggest re-running the floor bundle on disc40 × s1 before trusting any PASS. Not acting on it: the standing orders pair every screen with `results/floor`.
- **Next:** T2.3 `max_output_tokens` 8192 → 6144.
- **Blockers:** none.

### 2026-11-07 10:15 UTC — T2.1 screen CLOSE (+2); reverted; T2.2 next

- **Floor / best METRIC:** screen floor `floor` (disc40 s1 29/40) / confirm floor `floor111` 0.3784. Working base = floor bundle (no PASS so far).
- **Runs since last status:** 1 (`T2.1`, disc40 × s1, 138.3 min): 31/40, p50/p90 4902/7617, submit 0.95, CTX_ERR 0, AT_CAP 4, STRAY 12.
- **What was tried:** T2.1 drop 3 graph tools + their prompt bullet. Paired vs floor s1: wins 6, losses 4, delta +2 → **CLOSE** (margin +3). Cost guards fine (p50 +2.7%, at_cap 0.12→0.10). Identical 6–4 split to the same-seed floor111 re-run, so read as noise; the higher submit rate (0.95) is the only hint of anything. Reverted (6006b70); axis closed.
- **Next:** T2.2 `max_tool_calls` 28 → 35 (standing orders: screens only, first sweep value, every screen vs `results/floor`).
- **Blockers:** none.

### 2026-11-07 — T2.1 screen launched (drop graph tools)

- **Floor / best METRIC:** screen floor `floor` (disc40 s1 29/40) / confirm floor `floor111` 0.3784. No Tier 2 verdict yet.
- **Runs since last status:** 0 complete; pre-flight clean (check_install 0 failures incl. served-model check; validator OK under bare python3, F-007 resolved by a9224ec; dry-run compaction line confirmed).
- **What was tried:** T2.1 (729b485): 9 → 6 tools in agent.yaml, plus deletion of the single system.md bullet naming the dropped tools. Screen `T2.1` on disc40 × seed 1, log logs/T2.1.log, ~2.5 h. Prediction: CLOSE (|delta| ≤ 2).
- **Next:** `compare.py --stage screen results/floor/metrics.json results/T2.1/metrics.json`. PASS → STOP and report before the confirm (human's instruction). REGRESS / CLOSE → `git revert 729b485`, report.
- **Blockers:** none.

### 2026-11-07 04:30 UTC — floor111 done: 0.3784 (42/111), the confirm reference exists

- **Floor / best METRIC:** screen floor 0.7125 (disc40 s1,2, `results/floor`, bundle 7c511ee) / confirm floor 0.3784 (sound111 s1, `results/floor111`). No Tier 2 run yet.
- **Runs since last status:** 1 (`floor111`, launched by the human 2026-11-06 20:37 UTC, 7.3 h wall at concurrency 4; predicted 0.36-0.45).
- **What was tried:** measurement only. 42/111 resolved: fastapi 22/62, rich 14/43, requests 5/5, httpx 1/1. 27 sessions at the 20-min cap, none resolved. 45 stray-file patches, 15 of them resolved. 13 unsubmitted, 2 resolved by the fallback diff. p50 tokens 6152 (disc40 floor: 5328).
- **Noise check:** the 40 disc40 tasks were run again with the same bundle and the same seed 1: 31/40 vs 29/40, 10 discordant (6 wins, 4 losses, delta +2, p 0.75). Same-seed noise equals the 10.7 seed-to-seed figure, so vLLM's seed does not pin a task's outcome; the T1.3 rule already assumes ~11 discordant per 40, so nothing changes.
- **Next:** Tier 2 can start on the human's go-ahead: T2.1 screen (disc40 s1, ~2.5 h on the Spark). The 27 at-cap and 45 stray traces are the first thing to read before T2.6.
- **Blockers:** none. F-005 did not recur over 7.3 h.

### Session Summary 2026-11-03

- **Best METRIC:** 0.7125 floor (disc40 × s1,2, 57/80, bundle 7c511ee); seed 3 0.7250 (29/40). No Tier 2 run.
- **Runs and verdicts:** `preflight` dry-run OK; `floor` 0.7125; `floor-s3` 0.7250. Both measurement runs, no keep/revert decisions.
- **Top friction:** F-007, the pre-flight validator failed under system python3; the human's fix a4ed4df (T1.1a, pulled mid-session) does not work: the venv python symlinks to /usr/bin/python3.12, so the realpath guard skips the re-exec. Still open, Tier 1 one-line fix proposed in FRICTION. F-005 did not recur (about 7.5 h of load).
- **Open problems for the human (T1.3):**
  1. Noise is above the docs/noise.md trigger. Discordant tasks per seed pair are 13 (s1–s2), 10 (s1–s3) and 9 (s2–s3), mean 10.7 > 6. If "flip count" means this, the pre-registered rule says raise `--min-delta` to 6 and use three seeds per run. Net per-seed difference is only ±1, so the noise is task-level churn, not drift.
  2. The sign test dominates the margin. At ~20 discordant outcomes per 80-outcome comparison, the +4 margin never reaches p < 0.10: 12–8 gives p 0.50, 14–6 gives 0.115, 15–5 gives 0.041. KEEP effectively needs about +10/80 net. Decide whether that is the intended power.
  3. Headroom: 20 of 40 tasks are always solved and 4 never, so 16 are informative. METRIC 0.71 sits far above the ~0.5 disc40 was designed for.
  4. The 10k-token cap never binds (max 9155 / 9114). METRIC = resolve rate; the 20-min clock (AT_CAP 11 + 6) is the binding limit. The token-cap mapping to the scorer's 8 min needs re-deriving.
  5. STRAY 26/80 and 13/40: repro files outside the package dirs. This is a strong signal for T2.6.
- **Surprise:** I predicted ~0.40 because the 10k-token cap was meant to cost resolved tasks; it cost none. The config is closer to the ceiling of this task set than the plan assumed. The real question for Tier 2 is whether disc40 can still show a 2-task effect at all, not which axis to try first.

### 2026-11-03 21:50 UTC — T1.2 complete: floor-s3 0.7250; noise measured; STOP for T1.3

- **Floor / best METRIC:** 0.7125 (floor, 7c511ee) / 0.7125 (s3 alone 0.7250, not comparable as a pair)
- **Runs since last status:** 1 (`floor-s3`, disc40 × seed 3, 139.0 min): 29/40, p50/p90 5070/7896, CTX_ERR 0, AT_CAP 6, STRAY 13
- **What was tried:** noise estimate. Pairwise discordant tasks 13 / 10 / 9 (mean 10.7); across three seeds 20 always, 4 never, 16 flip.
- **Next:** STOP. Human confirms the floor and the docs/noise.md thresholds (T1.3), and gives the go-ahead for T2.1.
- **Blockers:** F-007 (a4ed4df fix ineffective; proposed one-line fix). T1.3 decision pending.

### 2026-11-03 19:30 UTC — T1.2 floor measured: METRIC 0.7125 (57/80)

- **Floor / best METRIC:** 0.7125 (floor, bundle 7c511ee) / same
- **Runs since last status:** 1 (`floor`, disc40 × seeds 1,2; 144.8 + 152.6 min)
- **What was tried:** unchanged Budget-Fit. Seed 1 29/40, seed 2 28/40. by repo: fastapi 29/42, rich 17/26, requests 9/10, httpx 2/2. p50/p90 tokens 5328/7988, submit 0.86, CTX_ERR 0, AT_CAP 11, STRAY 26 (15 of them still resolved). Per task: 22 solved on both seeds, 5 on neither, 13 flip.
- **Surprises for the human:** (1) 0.71 vs the ~0.5 disc40 was built for: headroom is 18 tasks, and only 13 are flipping. (2) max completion tokens 9155, so the 10k-token cap never binds and METRIC = resolve rate; the 20-min session clock (AT_CAP 11) is what actually limits. Worth a look at whether the token-cap mapping in program.md still holds. (3) STRAY 26/80 is high: T2.6 (test policy) looks promising.
- **Next:** `floor-s3` (seed 3) for the noise estimate, then STOP for floor + docs/noise.md threshold confirmation.
- **Blockers:** F-007 (Tier 1 doc fix). Known: F-005 (no drop this run).

### 2026-11-03 — T1.2 floor launched (disc40 × seeds 1,2)

- **Floor / best METRIC:** not measured yet; run `floor` in progress (bundle = 7c511ee, unchanged Budget-Fit)
- **Runs since last status:** 0 complete; preflight dry-run OK (compaction line confirmed in ~/gemma4/logs/preflight-s1.log)
- **What was tried:** preconditions all pass; check_install `0 failure(s)`; validator OK under the venv python (fails under system python3, F-007, worked around); floor launched detached with `nohup python3 scripts/eval.py --name floor ...`, log logs/floor.log. Expect ~6 h.
- **Next:** complete the results.tsv row when `METRIC:` lands, then `floor-s3` (seed 3) for noise, then STOP for the human to confirm the floor and the docs/noise.md thresholds.
- **Blockers:** F-007 (Tier 1 doc fix requested). Known: F-005.

### 2026-11-03 — T1.1 repo bootstrap (no runs)

- **Floor / best METRIC:** not measured yet (T1.2 pending on the Spark)
- **Runs since last status:** 0
- **What was tried:** repo created from docs/plan.md; disc40 built (38 discriminating + 2 canaries, expected ~19 resolved per seed at reference rates); scripts compiled; bundle hashes match the reference copy.
- **Next:** on the Spark: `check_install.py`, dry run, then the floor on disc40 seeds 1,2 and a third seed for noise (prompt.md step 4).
- **Blockers:** none. Known: F-005 network drops under load.
