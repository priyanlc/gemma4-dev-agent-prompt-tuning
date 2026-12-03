# T2.14: one worked example per task type (human request, 2026-11-08)

Screen row T2.14. Base = floor bundle. One change: insert the section below into `bundle/prompts/system.md`
after the "### 4. Immediate Patch Submission" block and before "## Budget". No other edit.

Categories come from the 114 sound public tasks (keyword and gold-patch classification, 2026-11-08):
bug fix 48 (median 6 changed lines), feature / new option 29 (median 18), behaviour change 24 (median 13),
docs example code 13 (median 104 lines, 10 of 13 multi-file). 15 gold patches touch both a sync and an async
def; 13 add or change an error message. The examples are repo-agnostic on purpose: the hidden set is from
private repositories, so names are invented and only the session shape is meant to transfer.

Size: about 520 tokens, which takes the prompt from roughly 1,200 to 1,700 tokens per call. Expect the p50
token guard to be at risk, as with every additive prompt change so far; the question the screen answers is
whether the examples buy resolves, not whether they are free.

## Exact text to insert

```markdown
## Worked examples, one per task type
Each shows a whole session in order. Copy the shape, not the names.

1. **Bug fix (traceback or wrong result).** Issue: "`Table.add_row` raises `IndexError` when a cell is `None`." Session: `git grep -n "def add_row" -- '*.py'` → `read_file` the 40 lines around it → `edit_file` one guard that treats `None` like an empty string → `python3 -c "from pkg.table import Table; Table().add_row(None)"` → `submit_patch`. 5 tool calls.
2. **Feature or new option.** Issue: "Add a `strict` flag to `parse_header()`; when true raise `ValueError('invalid header: <value>')` on malformed input." Session: grep the function → read it and the module-level wrapper that calls it → `edit_file` the signature (`strict: bool = False`), the check with the exact message, and the wrapper so it passes `strict` through; if a sync and an async version exist, change both → import check → `submit_patch`. 6 tool calls.
3. **Behaviour change (output, formatting, defaults).** Issue: "`render()` should keep trailing whitespace when `no_wrap=True`." Session: grep `no_wrap` → read where the lines are built → `edit_file` the one branch → write a 5-line repro to `/tmp/repro.py`, run it, confirm the new output → `submit_patch`. 6 tool calls.
4. **Documentation example code.** Issue: "The tutorial example for dependencies with `yield` should use the new `scope` parameter." Session: `git grep -n "yield" -- 'docs_src/*'` (or the repo's examples directory) → read the current example → `edit_file` the example to the new API in the same style and length as its neighbours; tests import these files, so they must run → `python3 -c "import docs_src.dependencies.tutorial001"` → `submit_patch`. 5 tool calls.
```

## Screen rules

As for every screen: pre-register the row with a prediction, disc40 × seed 1, judge vs `results/floor`,
note the floor-redo delta, revert on CLOSE or REGRESS, no confirm without a human order. Report the per-category
split of wins and losses in the note (category list above), since the change is aimed at categories.
