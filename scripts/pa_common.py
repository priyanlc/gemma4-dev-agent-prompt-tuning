"""Shared helpers for the prompt-architectures round (docs/prompt-architectures-plan.md)."""
import json, os, re
from pathlib import Path

HOME = Path(os.environ.get("GEMMA4_HOME", Path.home() / "gemma4"))
ROOT = Path(__file__).resolve().parents[1]
TESTY = re.compile(r"(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$|_test\.py$|conftest\.py$")


def tasks():
    return {json.loads(l)["instance_id"]: json.loads(l) for l in open(HOME / "data/tasks.jsonl")}


def task_list(name):
    return [l.strip() for l in open(ROOT / "tasks" / name) if l.strip()]


def patch_files(patch):
    return [f for f in re.findall(r"^\+\+\+ b/(\S+)", patch or "", re.M) if not TESTY.search(f)]


def patch_functions(patch):
    """Function/class names a patch touches: hunk-header contexts plus added defs, non-test files only."""
    out, keep = set(), False
    for line in (patch or "").splitlines():
        if line.startswith("+++ "):
            keep = not TESTY.search(line[6:])
        elif keep and line.startswith("@@"):
            m = re.search(r"@@.*?@@\s*(?:async\s+)?(?:def|class)\s+(\w+)", line)
            if m: out.add(m.group(1))
        elif keep and line.startswith("+"):
            m = re.match(r"\+\s*(?:async\s+)?def\s+(\w+)", line)
            if m: out.add(m.group(1))
    return out


def added_text(patch):
    out, keep = [], False
    for line in (patch or "").splitlines():
        if line.startswith("+++ "): keep = not TESTY.search(line[6:])
        elif keep and line.startswith("+"): out.append(line[1:])
    return "\n".join(out)


def issue_identifiers(text):
    """Exact names and strings the issue states: `code` spans, quoted strings, *Error/*Exception names."""
    ids = set(re.findall(r"`([^`\n]{3,60})`", text))
    ids |= set(re.findall(r"\"([^\"\n]{4,80})\"", text)) | set(re.findall(r"'([^'\n]{4,80})'", text))
    ids |= set(re.findall(r"\b([A-Z]\w*(?:Error|Exception|Warning))\b", text))
    return {i.strip() for i in ids if i.strip()}


def results(run):
    d = {}
    p = HOME / "results" / run / "task_results.jsonl"
    if p.exists():
        for l in open(p):
            r = json.loads(l); d[r["instance_id"]] = r
    return d


def agent_patch(run, iid):
    p = HOME / "results" / run / "patches" / f"{iid}.patch"
    return p.read_text(errors="replace") if p.exists() else ""


def trace(run, iid):
    p = HOME / "results" / run / "traces" / f"trace_{iid}.json"
    return json.loads(p.read_text()) if p.exists() else None


def calls(tr):
    """Tool calls in order: (name, args dict, observation text, agent text of that step)."""
    out = []
    for s in (tr or {}).get("steps", []):
        if s.get("source") != "agent": continue
        text = " ".join(str(s.get(k) or "") for k in ("message", "reasoning_content", "thought"))
        obs = str((s.get("observation") or {}).get("content", ""))
        for c in s.get("tool_calls") or []:
            out.append((c.get("function_name"), c.get("arguments") or {}, obs, text))
    return out


def agent_text_before_first_call(tr):
    out = []
    for s in (tr or {}).get("steps", []):
        if s.get("source") != "agent": continue
        out.append(" ".join(str(s.get(k) or "") for k in ("message", "reasoning_content", "thought")))
        if s.get("tool_calls"): break
    return "\n".join(out)


EDIT_CMD = re.compile(r"sed -i|>\s*[\w./-]+\.py|open\([^)]*['\"]w['\"]|write_text\(")


def is_edit(name, args):
    if name in ("edit_file", "write_file"): return True
    return name == "run_command" and bool(EDIT_CMD.search(str(args.get("command", "")))) and "/tmp/" not in str(args.get("command", ""))
