# Budget-Fit prompt review: the six one-line changes

Source: the "Budget-Fit Prompt Review" doc (2026-11-05, https://claude.ai/artifact/H5iucSrkVv87x5EzjdntiT).
Line numbers refer to `bundle/prompts/system.md` at 25263a8 (45 lines; verified 2026-11-07).
Each change is one screen row under program.md's rules: one change per run, base = floor bundle,
pre-register, judge vs `results/floor`, revert on CLOSE or REGRESS. Where a change maps to an existing
Tier 2 axis, run it under that axis id; the exact text below is the sweep value.

| # | Change | Tier 2 axis | Status 2026-11-07 |
|---|---|---|---|
| 1 | Scratch-file rule | T2.6 test policy | queued (first value) |
| 2 | Test cost rule | T2.8 / budget schedule | **new, queue after T2.6** |
| 3 | Edit over write | T2.10 | queued |
| 4 | Twin-fix reminder | T2.11 | queued |
| 5 | Drop graph tools | T2.1 | done, CLOSE (0 vs floor-redo) |
| 6 | "search tools" housekeeping | bundle with 1 | **new, bundle with T2.6** |

## 1. Scratch-file rule (T2.6). Add after line 24 (the `find tests -name` bullet):

```markdown
- Write any repro or scratch script to `/tmp`, never under `/workspace`. Every file you create under `/workspace` becomes part of your patch.
```

Evidence: 39 of 120 floor patches carried files outside the package directory; 12–17 stray files per screen since.

## 2. Test cost rule (budget schedule). Replace line 36 ("After your edit: one compile check or one targeted test …") with:

```markdown
- After your edit: one check, then `submit_patch`. Prefer `python3 -c "import <package>"` for a small fix; otherwise run one test function, `pytest tests/test_target.py -x -q -k test_name`, never a whole file. Do not start new exploration after your 20th tool call.
```

Evidence: 17 of 120 floor sessions ended on the 20-minute clock; one targeted test file can take minutes on a cold sandbox and the command timeout is 240 s.

## 3. Edit over write (T2.10). Replace line 15 ("Apply the minimal necessary fix … using `edit_file` or `write_file`.") with:

```markdown
- Apply the minimal fix with `edit_file`, in small hunks. Use `write_file` only to create a new source file, never to rewrite an existing one.
```

Evidence: a whole-file write after a 150-line read can truncate at the 8,192-token output cap and cut the tool call. CTX_ERR has been 0 in every run so far, so expected effect is small.

## 4. Twin-fix reminder (T2.11). Add after line 16 (the strict error strings bullet):

```markdown
- If the function has a sync and an async twin, or a method and a module-level wrapper, fix both.
```

Evidence: httpx_3672 in the T2.3 screen fixed only the sync half; wrong or partial fixes are 15 % of the public E4B failure taxonomy.

## 5. Drop graph tools (T2.1). Already screened 2026-11-07: 31/40, 0 vs floor-redo, CLOSE, reverted. Do not re-run.

## 6. Housekeeping (bundle with change 1, same T2.6 row). On line 10 replace `or search tools` with:

```markdown
or `run_command` with `git grep`
```

Evidence: the "search tools" named on line 10 do not exist; an occasional wasted call.

## Not to change (from the same review)

Budget numbers on lines 32–36 except as listed above; tone, headings and the bold NEVER lines; sampling and thinking settings (T2.3 and T2.4 confirmed: both CLOSE with a cost penalty); the fastapi-specific lines.
