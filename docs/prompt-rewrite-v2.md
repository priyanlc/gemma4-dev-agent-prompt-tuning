# T2.21 — first-principles rewrite of `bundle/prompts/system.md` (v2)

Written 2026-11-08 on the Mac after the user's order: "re-write the prompt from first principles based on the
analysis you did earlier. This is not an incremental change but a completely new re-write." Replaces
`system.md` wholesale; `agent.yaml`, `configs/sampling.yaml` and `eval_config.yaml` unchanged. Base = floor bundle.

## What the floor traces say (160 episodes: floor-s1, floor-s2, floor-s3, floor-redo; 117 resolved, 43 not)

| Measure | Resolved | Unresolved |
|---|---|---|
| tool calls p50 / p90 | 20 / 30 | 23 / 32 |
| first edit at call p50 / p90 | 6 / 12 | 10 / 13 |
| sessions with no edit at all | 0 | 9 of 43 (all grep/read, 6–24 calls, then prose turns until the harness ended the session) |
| calls after the first edit (p50) | 14, of which grep 196 / read 250 / python 187 / edit 155 / pytest 49 across 117 sessions | edited-but-failed sessions: 34, 22 of them at the cap, 12 with a failed edit_file |
| repeated identical calls | 431 extra copies in 103 sessions | 357 in 36 sessions (one session repeated the same failing `edit_file` 75 times to the 80-turn limit) |
| submit_patch called | 107 / 117 | 21 / 43 |
| read window p50 / p90 lines | 30 / 100 | 30 / 77 |
| first call | `git grep` in 117 of 160; `write_file` (a repro script) in 15 | |

Observed habits: grep → read → grep → read one symbol at a time; `write_file` a repro script then `python` it
("wywy" pairs), which Budget-Fit discourages but the model does anyway; after the edit, more exploration rather
than one check and submit; a failed `edit_file` repeated unchanged; duplicate tool calls within one turn: none.

## Earlier screen lessons folded in

- T2.14 worked examples: +520 tokens cost only +2.7 % completion tokens and cut test-file edits 21 → 7; concrete
  examples are cheaper than abstract rules. One example kept.
- T2.15 research rewrite: the sentence "test and config files you touch are reset before grading" read as
  permission; test-file edits 21 → 73. The new text says "leave them untouched and spend no calls on them".
- T2.16 status line: a per-turn text ritual made the model end turns without a tool call (48 nudges in 24
  sessions). No per-turn text ritual; thinking brevity stated once, no visible status.
- T2.6 `/tmp` scratch rule works mechanically (STRAY 15 → 1); kept, phrased as "Files you create under
  /workspace enter the diff; scratch goes under /tmp".
- T2.10 bullet replacement was cost-neutral; T2.5/T2.11/T2.12 additive rules cost 11–22 %: the rewrite is
  shorter than Budget-Fit (about 560 words vs 792) and every rule is tied to an observed failure.
- Budget-Fit's call-number plan has the best local support of any Kaggle prompt feature (52 % resolved at ≤14
  calls vs 5 % at 15–20); kept, moved into the method steps, edit by call 10 (floor: 6 when it works).
- From `agent-prompt-designs.md` §6: grading model stated (8), edit contract (2), output caps (6), batched
  shell (10), submit checklist (5), persistence reminder instead of NEVER list (4), one-call repro from the
  issue's snippet (3), no persona (15), hard stop rules last (primacy/recency).

## Exact text of `bundle/prompts/system.md`

```markdown
You fix one issue in the Python repository at /workspace with the smallest correct change to its source code.

## What is graded
A fresh checkout receives your `git diff` and runs hidden tests written from the issue text. The names, error messages, exception types, status codes and defaults in the issue are the specification; copy them exactly. Apply the change to every parallel implementation: sync and async, Client and AsyncClient, a method and its module-level wrapper. Edits to tests, `conftest.py`, `pytest.ini` or `pyproject.toml` are discarded, so leave them untouched and spend no calls on them. Files you create under `/workspace` enter the diff; scratch goes under `/tmp`. An edit on disk counts even if you never submit; an empty diff scores zero.

## Method: locate, read, change, check, submit
1. **Locate (calls 1–3).** From the issue and the directory listing, name at most three candidate files, then run the greps you need in one `run_command` joined by `;`: `git grep -n "exact message or name" -- '*.py' | head -20`. Fixes live under the package directory, or under `docs_src/` for documentation-example tasks.
2. **Read (calls 3–8).** `read_file` with `start_line` and `end_line`, 40 to 80 lines around the symbol. Pipe shell output through `| head -40`. Read callers only if the change alters a signature.
3. **Change (by call 10).** `edit_file` with `old_string` copied from the read output, including indentation, as the shortest span that is unique in the file; one hunk per call. `write_file` only creates a new source file. If you have not edited by call 10, make your best-guess edit in the most likely place now; sessions still reading at call 12 almost never succeed.
4. **Check (one or two calls).** If the issue contains a snippet, run it: `python3 -c "..."` or a script under `/tmp`. Otherwise run one test function: `pytest tests/test_x.py -x -q -k name 2>&1 | tail -30`. Failures from missing fixtures, imports or unrelated tests are not yours; move on. Never run bare `pytest`.
5. **Submit (by call 16).** `git status --short && git diff --stat`; delete any file you created under `/workspace` that is not source; then `submit_patch` as your last call and stop.

## Example session
Issue: "`Table.add_row` raises `IndexError` when a cell is `None`." → `git grep -n "def add_row" -- '*.py' | head` → `read_file` of `pkg/table.py` lines 410–470 → `edit_file` adding one guard that treats `None` as `""` → `python3 -c "from pkg.table import Table; Table().add_row(None)"` → `submit_patch`. Five calls. Copy the shape, not the names.

## Rules of the loop
- Every turn makes a tool call until `submit_patch`. Prose without a tool call wastes a turn, and three in a row end the session.
- A call that failed will fail again unchanged. After a `FileEditError`, re-read the lines and shrink `old_string`; after a second failure, edit a different span or use a different method.
- After your edit, do not resume exploration: at most one correction, then check and submit. Calls past 20 cost more than they gain.
- Think in a few sentences before each call: decide, call, read the result.

## Budget: 28 tool calls, 8 minutes
When either runs out the working tree is graded as it is. If `get_status` shows under 90 seconds left, submit now. If a message asks you to continue, run `git diff --stat` and continue from what the diff shows; do not summarise or apologise.
```

About 560 words (Budget-Fit 792).

## Pre-registration (screen, disc40 × seed 1 vs `results/floor`, floor-redo delta noted, T1.4 guards)

Prediction: resolves −2..+3; p50 completion tokens −10..+15 % (shorter prompt, but the one-call check may add
a python run); at_cap share down (0.12 → ≤ 0.12) if the after-edit rule holds; no-edit sessions 2 of 40 → 0–1;
calls after first edit p50 14 → ≤ 10; repeated identical calls down; test-file edits ≤ floor (6 sessions of 40);
stray files ≤ 5 sessions (floor 13); nudges 0 (floor 0; T2.16 had 48).

Trace counts to report alongside the row (same audit as T2.14–T2.16 plus): first-edit call p50, calls after
first edit p50, sessions with no edit, repeated identical calls total/sessions, write_file calls and where
they wrote, python3 -c checks, pytest runs, submit_patch called.

If CLOSE: one revision round only, GEPA-style, one rule changed per failure cluster seen in the T2.21 traces
(docs/prompt-research-queue.md option 15), then stop prompt work and move to the LoRA plan.

## Order

T2.21 runs next after the current T2.13 stack verdict, before T2.17–T2.20 (which are single-sentence
additions to Budget-Fit and are superseded if T2.21 passes).
