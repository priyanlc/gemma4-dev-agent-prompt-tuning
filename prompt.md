You are running on the DGX Spark inside the gemma4-dev-agent-prompt-tuning loop. The human has
cloned the repo at ~/gemma4-dev-agent-prompt-tuning on branch main, the harness workspace is at
~/gemma4 (venv, competition data, vLLM container up on :8000), and you are in a tmux session.

This is an autonomous run: you may run evaluations, edit bundle/, commit and log without
confirming each step. STOP only when this prompt says STOP, when a pre-flight check fails, or
when something novel breaks. Never submit to Kaggle. Never restart the vLLM container. Never
delete anything on this machine. Never sweep /tmp.

Read program.md first, then BRANCH_NOTES.md and the top of STATUS.md and FRICTION.md. Then:

1. Confirm the Preconditions table in program.md with the listed commands. Abort and ask if any fails.
2. Run `python3 check_install.py`. Expect `0 failure(s)`. On failure: FRICTION entry, STOP.
3. Run the pre-flight block from program.md (validate_and_zip, eval.py --dry-run). STOP on failure.
4. The disc40 floor exists (T1.2, `results/floor`, METRIC 0.7125). If `results/floor111/metrics.json` does
   not exist, the confirm reference is missing: pre-register a `stage=floor` row in results.tsv, then run
   `nohup python3 scripts/eval.py --name floor111 --tasks tasks/sound111.txt > logs/floor111.log 2>&1 &`
   (seed 1, ~7–8 h). Poll with `tail -3 logs/floor111.log` every 10–15 minutes; do not hold an ssh session
   open. When `METRIC:` appears, complete the row (commit, numbers, status), write a STATUS.md block, then
   STOP and report. Do not start Tier 2 in the same session.
5. If both floors exist: STOP and report before any Tier 2 change. Tier 2 sweeps need an explicit
   go-ahead; when given, take the next open axis from program.md § Tier 2 in order and run the two
   stages from docs/noise.md:
   a. Edit that one axis in bundle/, commit as `T2.x: <axis> <value>`, pre-register a `stage=screen` row.
   b. Screen: `nohup python3 scripts/eval.py --name T2.x > logs/T2.x.log 2>&1 &` (disc40, seed 1, ~2.5 h),
      then `python3 scripts/compare.py --stage screen results/<floor>/metrics.json results/T2.x/metrics.json`.
      PASS → go to c. REGRESS or CLOSE → `git revert`, complete the row, STATUS block, next axis.
   c. Confirm: pre-register a `stage=confirm` row, then
      `nohup python3 scripts/eval.py --name T2.x-111 --tasks tasks/sound111.txt > logs/T2.x-111.log 2>&1 &`
      (~7–8 h), then `python3 scripts/compare.py --stage confirm results/<floor>111/metrics.json results/T2.x-111/metrics.json`.
      KEEP → update BRANCH_NOTES: the floors are now `results/T2.x` and `results/T2.x-111`. REGRESS or
      CLOSE → `git revert`. Complete the row, STATUS block after each.
   `<floor>` is the floor name recorded in BRANCH_NOTES.md (`floor` until the first KEEP). No re-seeds.
6. Before stopping for any reason, prepend a Session Summary to STATUS.md.

Branch hygiene per program.md: one commit per change id, T-prefix in commit messages, commit before
launching, revert-not-fix-forward on REGRESS. FRICTION.md is the first place to look and the first
place to write when anything novel breaks.
