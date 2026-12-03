# T2.29 — T2.24 prompt as base, improved with the Budget-Fit experience (v3)

Written 2026-11-10 on the Mac after the user's order: "take the T2.24 prompt - use this as the base and improve upon it.
Use the experience we have with budget fit to enhance this prompt. Make this your priority. Kill the current run."
T2.28 was stopped before any verdict. Exact text: `drafts/t2.29-system.md` (753 words; T2.24 603, Budget-Fit 739).
`agent.yaml`, `configs/sampling.yaml`, `eval_config.yaml` unchanged (byte-identical to Budget-Fit).

## Evidence used

| Source | Finding |
|---|---|
| T2.24-111 confirm (51417e1) | 35 vs 42 on sound111, −7 (W3 L10). 8 of 10 losses hit the 20-min or 80-turn limit; timeouts+turn-outs 29→55, no-edit sessions 12→19, first edit p50 call 13→15, repeated identical calls 528→1372. Stray files 61→21 (the one gain). |
| T2.24-111 malformed `edit_file` audit (session, 2026-11-10) | 16/111 sessions, 377 calls, 9 sessions with ≥10 identical retries, runs of up to 55; 11 of the 16 ended on the clock or turn limit. The T2.24 recovery sentence did not stop the loops. |
| Timeout audit (acd270f) | Generation 0.13–0.17 s/token locally, so the clock is a ~8k completion-token budget; timeout sessions spend 245–530 tokens/turn vs ~200; `get_status` called 0 times in 79 timeout sessions. |
| T2.21 traces | 352 `submit_patch` calls, 6 submit-loop sessions: the prompt never said how a session ends. T2.22/T2.26 (submit-once sentence) cut submit loops 6→0 and repeats to 120–132, resolves −1/−2 (noise). |
| T2.23 | "stop reasoning and make the tool call" lost 5 and raised repeats to 718: urging calls in general feeds loops. |
| T2.15 | "test files are reset before grading" read as permission (test edits 21→73); T2.24's "discarded, leave untouched" wording kept. |
| Budget-Fit (floor) | Better wall-time behaviour: faster calls, fewer no-edit sessions. Rules it has that T2.24 lacked: pace target ("under 8–10 turns"), "must have edited by call 12", graph tools forbidden, nothing outside /workspace, non-empty patch check, an explicit session ending (summary after submit). |

## Changes vs T2.24 (each tied to a finding)

| # | Change | Why |
|---|---|---|
| 1 | Opening adds "Work fast and decisively: a typical fix takes 6 to 12 tool calls." | Budget-Fit's pace framing; T2.24 sessions made fewer, slower calls. |
| 2 | "What is graded" adds: everything is under /workspace, never search or fix outside it. | Budget-Fit NEVER-search-outside rule, phrased positively. |
| 3 | Step 1 adds: do not call the three graph tools. | All 9 tools are declared in agent.yaml, so the harness advertises them; Budget-Fit forbids them, T2.24 did not. |
| 4 | Step 3: "by call 10, never later than call 12 … a best guess scores, more reading does not." | Budget-Fit's hard must-edit-by-12; no-edit sessions 12→19 in the confirm. |
| 5 | Step 5: empty-diff check ("you have fixed nothing, go back and edit"), `submit_patch` once, end the session with a one-line summary and no tool call. | Budget-Fit's patch_size>0 check and its explicit ending; T2.21 submit loops. |
| 6 | Removed "Every turn makes a tool call until submit_patch … three in a row end the session." | Nudges were 0 in every run; the rule urges calls in general (T2.23 lesson) and conflicts with ending the session. |
| 7 | New "When a call fails" section: never resend unchanged; FileEditError → shorter one-line span; malformed-call recovery (kept from T2.24); **second failure on the same spot → stop calling `edit_file`, apply with `run_command` (`sed -i` or a `python3 - <<'EOF'` replace), then `read_file` to confirm.** | The 55-long malformed loops: T2.24 said "use a different method" without naming one; the escape hatch bypasses the tool-call parser that drops `old_string`. |
| 8 | "Time" section replaces the dead `get_status` rule with the exchange rate: a tool answers in a second, a thousand tokens of thinking cost a minute or more; one short paragraph per call; do not re-check what a tool result settled. | Timeout audit; `get_status` never called. Rate stated as "a minute or more" so it holds on L4×4 as well as the Spark (T2.28 said 2.5 min, a Spark-only number). Avoids T2.23's "make the tool call" phrasing. |
| 10 | Step 5 gates submission: "only after your check passed, or after two check calls whose failures are not caused by your change". | Loss audit (df81396): 3 of 10 confirm losses submitted a wrong fix with no passing check (requests_7427 submitted at call 9 with no check at all); Budget-Fit ties submission to a passing targeted test. Added before launch. |
| 9 | Kept from T2.24: grading model, exact-spec copying, parallel implementations, test files "discarded", /tmp scratch, read windows, one-hunk edits, one-call check, example session, after-edit rule, nudge handling. | Stray files 61→21; T2.14 example cheap; T2.6 /tmp rule. |

## Screen and prediction

Instrument: the two-seed screen pre-registered at acd270f (disc40 × seeds 1,2 vs `results/floor` 57/80; PASS ≥ +4 with neither seed negative; guards p50 ≤ 6660, at_cap ≤ 0.2375, ctx_err 0). Also report the paired delta vs `results/T2.24` on seed 1 (31/40) since the question is whether the rebuild recovers Budget-Fit's wall time while keeping T2.24's gains.

Prediction: vs floor −2..+4 (centre +1); timeouts+turn-outs ≤ floor's 11/80 (T2.24 family was well above); no-edit sessions ≤ 4/80; malformed-edit retry runs ≤ 5 per session; submit loops 0; stray files ≤ 10 sessions; p50 tokens −10..+10 % vs 5328. If timeouts are not down, the Time section failed and the next round shortens thinking by config (thinking_budget) on this base instead.
