# bundle/ — the editable unit

This directory IS the submission. The autoresearch agent may edit only the files here, one axis per
commit. `scripts/validate_and_zip.py bundle/ --zip submission.zip` packages it exactly as the scorer
expects (this README is skipped by the packager).

Origin: byte-identical copy of **"Gemma 4 Agent: Budget-Fit Single Agent"** by Wilmer E. Henao
(`verracodeguacas`, Apache 2.0), extracted 2026-11-01. Reference hashes at the floor commit:

| File | sha256 (first 20) | Content |
|---|---|---|
| `agent.yaml` | `680799291cc7d156d06f` | one `LlmAgent`, `gemma-4-31b-it-qat-w4a16-ct`, all 9 tools declared |
| `configs/sampling.yaml` | `571a934e899117349275` | temperature 0.2, top_p 0.95, max_output_tokens 8192, thinking_budget 4096, include_thoughts true |
| `eval_config.yaml` | `916cf6cb34a6cc3de398` | timeout_seconds 240, max_tool_calls 28, max_time_minutes 8, max_turns 80 |
| `prompts/system.md` | `475cc9b7fcc0dc295532` | 4-step workflow; edit by call 12; graph tools discouraged |

`seed:` is never set here. `scripts/eval.py` writes a seeded copy per run to `$GEMMA4_HOME/bundles/`.
`sub_agents/` does not exist until a Tier 3 flag is promoted: the validator rejects any file without an allowed extension, so no placeholder files go in here.
