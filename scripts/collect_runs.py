"""Collect per-task rows for one or more swegemma result dirs into JSON on stdout."""
import json, re, sys, glob
from pathlib import Path

runs = sys.argv[1:]
out = {}
for run in runs:
    rd = Path("results") / run
    rows = {}
    trf = rd / "task_results.jsonl"
    if not trf.exists():
        out[run] = None
        continue
    for line in trf.read_text().splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        tid = d["instance_id"]
        row = {
            "repo": d.get("repo"),
            "resolved": d.get("resolved"),
            "duration_s": d.get("duration_seconds"),
            "tool_calls": d.get("tool_calls"),
            "llm_calls": d.get("total_llm_calls"),
            "patch_size": d.get("agent_patch_size"),
            "test_exit_code": d.get("test_exit_code"),
            "error": d.get("error"),
        }
        tp = rd / "traces" / f"trace_{tid}.json"
        if tp.exists():
            t = json.load(open(tp))
            fm = t.get("final_metrics") or {}
            row["completion_tokens"] = fm.get("total_completion_tokens")
            row["prompt_tokens"] = fm.get("total_prompt_tokens")
            row["steps"] = fm.get("total_steps")
            # tool-call histogram and submit_patch presence
            hist = {}
            submitted = False
            for s in t.get("steps", []):
                for tc in s.get("tool_calls", []) or []:
                    name = tc.get("function_name") or tc.get("name") or "?"
                    hist[name] = hist.get(name, 0) + 1
                    if name == "submit_patch":
                        submitted = True
                txt = json.dumps(s)
                if "submit_patch" in txt and s.get("source") in ("agent", "model", "assistant"):
                    submitted = True
            prompts = [((s.get("usage") or s.get("metrics") or {}).get("prompt_tokens") or 0) for s in t.get("steps", [])]
            row["max_prompt"] = max(prompts) if prompts else None
            row["steps_over_14336"] = sum(1 for p in prompts if p >= 14336)
            row["compactor_steps"] = sum(1 for s in t.get("steps", []) if str(s.get("source", s.get("author", ""))).lower() == "compactor")
            row["prompt_drops"] = sum(1 for a, b in zip(prompts, prompts[1:]) if a and b and b < a - 2000)
            row["tool_hist"] = hist
            row["submitted"] = submitted
        # patch files touched
        pf = None
        for cand in glob.glob(str(rd / "patches" / f"{tid}*")):
            pf = cand
        if pf:
            txt = Path(pf).read_text(errors="replace")
            files = re.findall(r"^\+\+\+ b/(\S+)", txt, re.M)
            row["patch_files"] = files
        rows[tid] = row
    summ = rd / "summary.json"
    out[run] = {"summary": json.load(open(summ)) if summ.exists() else None, "tasks": rows}
print(json.dumps(out, indent=1))
