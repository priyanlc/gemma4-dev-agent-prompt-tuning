# Friction log

Non-trivial failures (more than a one-line fix) encountered while running the loop. Template below;
newest entries at the top of Entries; sequential ids never reused. Phases: `env`, `vllm`, `sandbox`,
`eval`, `collect`, `validate`, `spark`, `other`.

---

## Template

```markdown
### F-NNN — <one-line summary>

- **timestamp:** <YYYY-MM-DD HH:MM UTC>
- **phase:** <env | vllm | sandbox | eval | collect | validate | spark | other>
- **signature:**

  ```
  <error or symptom, ~10 lines max>
  ```

- **hypothesized root cause:** <specific; "uncertain" allowed>
- **attempts:**
  - <attempt> → <worked | no effect | made it worse | crashed differently>
- **final state:** <resolved | worked-around | punted | open>
- **notes:** <optional>
```

---

## Entries

<!-- newest first -->

### F-007 — pre-flight `python3 scripts/validate_and_zip.py bundle/` fails: system python lacks adk_submission

- **timestamp:** 2026-11-03 (session start, T1.2 pre-flight)
- **phase:** validate
- **signature:**

  ```
  File "scripts/validate_and_zip.py", line 42, in main
    from adk_submission import validate_directory, discover_adapters
  ModuleNotFoundError: No module named 'adk_submission'
  ```

- **hypothesized root cause:** program.md's pre-flight block calls the validator with system `python3`; adk_submission/swegemma live only in `~/gemma4/.venv`. check_install.py already runs it with the venv python (line 66), which is why it reports "passes".
- **attempts:**
  - `~/gemma4/.venv/bin/python scripts/validate_and_zip.py bundle/` → worked (`OK model=gemma-4-31b-it-qat-w4a16-ct adapters=none files=4 bytes=5,210`)
  - human fix a4ed4df (T1.1a, re-exec under the venv) → no effect: still exits 1 with "adk_submission not importable and no harness venv at $GEMMA4_HOME/.venv". `~/gemma4/.venv/bin/python` is a symlink to `/usr/bin/python3.12`, the same realpath as system `python3`, so the guard `realpath(sys.executable) != realpath(_venv)` is false and the execv is skipped. (Briefly mis-marked resolved in 119eaf0: my check read `head`'s exit code, not the script's.)
- **final state:** resolved by the human in a9224ec (T1.1b: re-exec guard uses an env flag). Verified 2026-11-07: `python3 scripts/validate_and_zip.py bundle/` prints OK and the script itself exits 0 (no pipe this time).
- **notes:** the dry-run's `compaction=... token_threshold=14336 event_retention_size=5` line goes to `~/gemma4/logs/<run>-s<seed>.log`, not stdout; eval.py only prints the command and exit code. Worth saying in program.md too.

### F-006 — ssh-launched nohup run hangs the ssh call

- **timestamp:** 2026-11-03 07:50 UTC
- **phase:** spark
- **signature:** `ssh DGX-spark 'nohup ... &'` never returns; later "Broken pipe", exit 255; the run itself is fine.
- **hypothesized root cause:** the backgrounded process inherits ssh's stdin, so ssh waits for it.
- **attempts:**
  - append `</dev/null` to the ssh command → worked
- **final state:** resolved (scripts/eval.py redirects stdin itself)

### F-005 — Spark drops off the LAN under evaluation load

- **timestamp:** 2026-11-02 00:20, ~17:30, ~19:37 UTC; 2026-11-03 ~07:52 UTC; 2026-11-08 01:20–08:00 UTC (fifth, longest; reported by the human)
- **phase:** spark
- **signature:** `ssh: connect to host 172.16.23.100 port 22: Operation timed out`; no ping; back after 30–120 min; `uptime` shows no reboot; wired link up afterwards.
- **hypothesized root cause:** uncertain. All four drops coincided with sandboxes busy; candidates: NIC, Docker bridge under load, the router between 192.168.0.0/24 and 172.16.23.0/24. Needs `sudo dmesg -T | grep -iE "link|carrier"` on the box.
- **attempts:**
  - wait → worked every time; `nohup` runs unaffected; ssh watchers die
  - 2026-11-08: T2.12 (00:55–03:23) and T2.11 (03:30–05:54) ran through the drop under nohup, all 40/40 tasks completed; the agent session runs locally in tmux, so it saw nothing → no action needed
- **final state:** open (worked around by detached runs and polling)

### F-004 — `swegemma eval` CLI runs without the scorer's context compaction

- **timestamp:** 2026-11-02
- **phase:** eval
- **signature:** prompt tokens grow monotonically; three 20-minute sessions hit the 32k window (`ContextWindowExceededError`); no compaction events.
- **hypothesized root cause:** the CLI never sets `EvalConfig.events_compaction_config`; `scripts/inference.py` on the scorer does (threshold 14,336, retain 5).
- **attempts:**
  - `eval_local.py` builds EvalConfig with the scorer's config → worked (11 compactions in 9/13 tasks, 0 context errors; score within noise)
- **final state:** resolved (all runs go through eval.py → eval_local.py)

### F-003 — vLLM 0.27.1 V2 runner rejects `thinking_token_budget`; stock image cannot load Gemma 4

- **timestamp:** 2026-11-02
- **phase:** vllm
- **signature:** stock `vllm/vllm-openai:v0.27.1` fails on Gemma 4 (transformers 5.15 exposes per-layer `head_dim`); with transformers pinned, every request fails on `thinking_token_budget`.
- **hypothesized root cause:** harness passes `extra_body.thinking_token_budget`, unsupported by the V2 model runner.
- **attempts:**
  - derived image with `transformers==5.13.1` → loads
  - `-e VLLM_USE_V2_MODEL_RUNNER=0` → worked
- **final state:** resolved

### F-002 — every model call fails: `cannot import name 'CacheableResult'`

- **timestamp:** 2026-11-02
- **phase:** env
- **signature:** litellm 1.106.x imports `CacheableResult` from an older `mcp`.
- **attempts:**
  - `litellm==1.83.14` (google-adk's tested range) → worked
- **final state:** resolved (check_install.py enforces the pin)

### F-001 — public sandbox wheel cache cannot grade on aarch64

- **timestamp:** 2026-11-02
- **phase:** sandbox
- **signature:** grading fails importing `pydantic_core` (x86_64 wheel); fastapi snapshots get starlette 1.6 and fail at import.
- **hypothesized root cause:** four packages ship x86-only; `typing_inspection` and fastapi test extras absent; the harness injects the newest wheel of every package and the stock `setup.py` ignores version specifiers.
- **attempts:**
  - aarch64 wheel set (`data/wheels`), image `swebench-sandbox:arm64`, `sandbox-local/setup.py` re-pinning from pyproject → worked (gold passes, empty fails on 111 tasks)
- **final state:** resolved; three tasks remain unsound on this box (rich_3296, requests_7328, requests_7505) and are excluded from sound111
