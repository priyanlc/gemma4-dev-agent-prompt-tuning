# Prompt research queue (2026-11-08)

Source: three vault pages written 2026-11-08 from 81 primary sources — `gemma4-vault/wiki/gemma4-prompting.md`
(official Gemma 4 docs), `prompting-techniques.md` (56 papers and vendor guides), `agent-prompt-designs.md`
(verbatim prompts of SWE-agent, mini-swe-agent, Agentless, OpenHands, Anthropic's and OpenAI's SWE-bench prompts,
Aider, SWE-smith, Kimi-Dev, 11 Kaggle prompts). This file turns them into screen rows. Rules as in program.md;
screen guard p50 +25 % (T1.4), at_cap floor + 0.10.

## Why single sentences keep closing

Ten screens, ten CLOSE. Each one-sentence addition moved −1..+1 tasks and cost 11–22 % more tokens; the one
replacement (T2.10) was cost-neutral. The literature says the same: on 30B+ instruction-tuned and thinking models
the classic prompt tricks (CoT triggers, personas, politeness, few-shot beyond one, re-reading) are null or
negative, and prompt length itself degrades performance from ~500 input tokens (Levy 2024). The published prompts
behind 49–70 % SWE-bench Verified are 200–500 words, affirmative, and specific about the edit contract, output
size, grading model and submission; Budget-Fit is 739 words, eight NEVER bullets, a persona, and silent on all four.
So the next screens test a *shape*, not a sentence.

## Ranked options (merged from the three pages)

| # | Intervention | Best evidence | Expected effect | Prompt cost | Screen |
|---|---|---|---|---|---|
| 1 | Short goal-first rewrite (~380 words): grading model, 5-step workflow, edit contract, output caps, submit checklist, affirmative rules, no persona | Anthropic 199 w → 49 % Verified; mini-swe-agent ~470 w → 70.6 %; Levy 2024 length degradation; SysBench per-constraint compliance; Zheng 2023 personas null | tokens down; resolve uncertain, the one test of style | −350 words | **T2.15** |
| 2 | Reduced-thinking instruction aimed at repetition + one-line visible status before each call | Google: LOW-thinking SI cuts thought tokens ~20 %; Cuadron 2025 overthinking β −7.9 on SWE-bench resolve; Google: feed summarised reasoning back as text to stop loops; every nudge strips thoughts (chat template) | fewer at-cap sessions, fewer post-nudge loops | +45 words, −10–20 % thinking tokens | **T2.16** |
| 3 | One worked example (never more) | Ge 2025: R1-Distill-32B 0-shot 13.3 / 1-shot 56.7 / 5-shot 43.3 | fewer malformed calls | +520 tokens | T2.14 (running next) |
| 4 | edit_file contract: copy old_string from read output, shortest unique span, re-read and shrink after failure | SWE-agent: 23.4 % of failures are cascading failed edits; success 90.5 → 57.2 % after one; Anthropic str_replace exact-once | fewer retries | +60 words | inside T2.15 |
| 5 | Output caps: 40–80-line reads, `| head`, `-x -q | tail` | SWE-agent 100-line window +5.3 pts vs whole file; 75/692 local runs died of context overflow | more calls before compaction | +45 words | inside T2.15 |
| 6 | State what is graded (hidden tests from issue text, exact strings, parallel implementations, test files reset, empty diff = 0) | OpenAI/Anthropic/SWE-agent all state it; E4B taxonomy 15 % wrong/partial fix | fewer partial fixes | +60 words replacing 35 | inside T2.15 |
| 7 | Submit checklist: `git status --short && git diff --stat`, revert test files, delete scratch, submit last | SWE-agent review_on_submit; mini 3-step submit; 6 % diff pollution | cleaner diffs | +45 words, +1 call | inside T2.15 |
| 8 | Affirmative replacements for NEVER rules (exactly one test function; edit only under the package dir) | Jang 2022 negation inverse scaling; RuLES; IFEval 98.9 means rules are obeyed even when wrong | neutral | 0 | inside T2.15 |
| 9 | Primacy/recency: goal first, hard stop rules last | Liu 2023 lost-in-the-middle; Gemini thinking guidance | late-session compliance | 0 | inside T2.15 |
| 10 | Nudge/compaction recovery: `git diff --stat`, continue, no summary | SysBench turn decay 84.8 → 33.7 %; nudges strip thoughts | saves 1–2 turns in nudged sessions | +30 words | inside T2.15 |
| 11 | No evidence-free self-review; submit after a passing check | Huang 2023 intrinsic self-correction hurts (70B 62.0 → 36.5) | fewer at-cap | +20 words | T2.17 (if T2.15 closes) |
| 12 | Conditional reproduce-first to /tmp when the issue has a snippet | every top scaffold; Reflexion ablation (no tests = 0) | fewer wrong fixes, +2 calls | +35 words | T2.18 |
| 13 | Re-read lines immediately before each edit | SWE-agent failed-edit stats | fewer failed edits, +1 call/edit | +20 words | T2.19 |
| 14 | py_compile after each edit | SWE-agent lint guardrail 15.0 → 18.0 | faster failure detection | +20 words | T2.20 |
| 15 | Manual GEPA-style revision: one rule per failure cluster from traces, ≤3 edits total, held-out confirm | GEPA 2025; ProTeGi peaks at ~3 steps; Ma 2024 | process, not a row | — | after T2.15/16 |

Not worth a screen (evidence in `prompting-techniques.md` §5): CoT triggers, plan-and-solve wording, personas,
emotional/polite wording, few-shot > 1, many-shot, self-consistency, Reflexion/Self-Refine turns, structured-output
restatement, prompt compression, automatic prompt optimisers with Gemma as optimiser, separator/casing variants,
thinking-budget sweeps.

## T2.15 — research rewrite (replaces `bundle/prompts/system.md` wholesale; agent.yaml, sampling, eval_config unchanged)

Prediction to pre-register: p50 tokens down 10–25 %; at_cap down; resolves −2..+3 (the +3 is the point of the test).
Also count in traces: failed edit_file calls per session, bare `pytest` runs, test-file edits, stray files, nudges.

```markdown
You fix one issue in the Python repository at /workspace with the smallest correct source change.

## What is graded
A fresh checkout receives your `git diff` and hidden tests written from the issue text. The exact names, error messages, exception types, status codes and defaults in the issue are the specification. Apply the change to every parallel implementation (sync and async, Client and AsyncClient, module-level wrapper). Test and config files you touch are reset before grading, so edit only source under the package directory (or `docs_src/` for documentation-example tasks). Files you create under `/workspace` enter the diff; scratch goes to `/tmp`. An edit on disk counts even if you never submit; an empty diff scores zero.

## Workflow
1. From the issue and the directory listing, name at most three candidate files, then `git grep -n "<most specific identifier>" -- '*.py' | head -20`.
2. Read in windows of 40 to 80 lines around the symbol using the start and end line arguments of `read_file`; pipe shell output through `| head -40`. Combine independent commands in one `run_command`.
3. Edit with `edit_file`: copy `old_string` from a `read_file` result, including indentation, as the shortest span that is unique in the file. After a failed edit, re-read the lines and shrink the span; a call that failed will fail again unchanged.
4. Check once: `python3 -c "import <package>"` for a small change, otherwise one test function, `pytest tests/test_x.py -x -q -k name 2>&1 | tail -30`. Pre-existing failures from fixtures or imports are not yours; move on.
5. Finish: `git status --short && git diff --stat`; delete any scratch file listed; `git checkout --` any test or config file; then `submit_patch` as your last call.

## Budget: 28 tool calls, 8 minutes
Use at most about 10 calls to locate and read. By call 12 a source edit must exist; if not, make your best-guess edit in the most likely place now. Start no new exploration after call 20. If `get_status` shows under 90 seconds left, submit now.

## Keep going
If a message asks you to continue, or your earlier reasoning is no longer visible, run `git diff --stat` and continue from where the diff shows you are; do not summarise or apologise. Keep using tools until a source edit exists and is submitted.
```

(About 380 words, ~500 tokens, vs 739 words / ~960 tokens. The call-number plan is kept because it is the one
Kaggle prompt feature with local support: 52 % resolved at ≤14 calls vs 5 % at 15–20.)

## T2.16 — reduced thinking + visible status (two sentences, base = whichever bundle is current)

Insert at the top of the "Keep going" block (T2.15 base) or at the end of "## Budget" (floor base):

```markdown
Think briefly: a few sentences per tool call; do not re-derive analysis you already did, re-read the file instead. Before each tool call write one line: file or symbol | what you know | next.
```

Prediction: thinking tokens −10–20 %, at_cap down, resolves −1..+2. Risk: the public thinking-off ablation lost
half the tasks, so if resolves fall ≥3 the instruction is too strong; try "a short paragraph" instead.

## Order

T2.14 (running next) → **T2.15** → **T2.16** on the better of floor / T2.15 → T2.13 stack (only if T2.15 closes;
otherwise the stack is subsumed) → T2.17–T2.20 singly on the best base → T2.7 result already in.
