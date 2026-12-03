"""Trace audits for the prompt-architectures round (docs/prompt-architectures-plan.md).

  python3 scripts/pa_audit.py d0 --run floor111-s1 [--run floor-s1 ...]
      D0: classify every failed session against the gold patch.
        B  empty diff, a budget (time/calls/turns) ran out
        E  empty diff, ended for another reason (no submit, gave up)
        L  non-empty diff, no gold file edited, no gold file ever named in a tool call
        I  non-empty diff, no gold file edited, but a gold file was read or grepped
        M  a gold file was edited and the hidden tests still failed
  python3 scripts/pa_audit.py probe --run PA1-s1 --ref floor111-s1 [--tasks probe24.txt]
      E1: mechanism signatures and kill-rule counters for one arm vs the reference run.
"""
import argparse, collections, json, re, statistics as st
from pa_common import (tasks, task_list, results, agent_patch, trace, calls, agent_text_before_first_call,
                       patch_files, patch_functions, issue_identifiers, added_text, is_edit)

T = tasks()
FORMAT_ERR = re.compile(r"mandatory input parameters|old_string. is missing|malformed|Unknown tool|not a valid tool", re.I)


def d0(runs):
    tot = collections.Counter(); ex = collections.defaultdict(list)
    for run in runs:
        for iid, r in results(run).items():
            if r.get("resolved") or iid not in T: continue
            gold = set(patch_files(T[iid]["patch"]))
            mine = set(patch_files(agent_patch(run, iid)))
            named = any(g in json.dumps(a) for _, a, _, _ in calls(trace(run, iid)) for g in gold)
            if not mine:
                c = "B" if "exceeded" in str(r.get("error") or "") else "E"
            elif mine & gold: c = "M"
            else: c = "I" if named else "L"
            tot[c] += 1; ex[c].append(f"{run}/{iid}")
    n = sum(tot.values())
    print(f"failed sessions: {n}")
    for c in "MBILE":
        print(f"  {c} {tot[c]:4d} ({tot[c]/max(n,1):.0%})  e.g. {' '.join(ex[c][:5])}")
    return tot


def session(run, iid):
    r = results(run).get(iid, {}); tr = trace(run, iid); cs = calls(tr)
    first_edit = next((k + 1 for k, (n, a, _, _) in enumerate(cs) if is_edit(n, a)), None)
    pre = cs[:first_edit - 1] if first_edit else cs
    greps = [str(a.get("command", "")) for n, a, _, _ in pre if n == "run_command" and "grep" in str(a.get("command", ""))]
    gold = T[iid]["patch"]; mine = agent_patch(run, iid)
    ids = [x for x in issue_identifiers(T[iid]["problem_statement"]) if x in added_text(gold)]
    gf = patch_functions(gold)
    return {
        "resolved": bool(r.get("resolved")), "calls": len(cs), "zero_call": len(cs) == 0, "no_edit": not mine.strip(),
        "format_err": sum(bool(FORMAT_ERR.search(o)) for _, _, o, _ in cs),
        "first_edit": first_edit, "get_status": sum(n == "get_status" for n, _, _, _ in cs),
        "req_list": bool(re.search(r"\bR1\b", agent_text_before_first_call(tr)) and re.search(r"\bR2\b", agent_text_before_first_call(tr))),
        "id_cov": (sum(x in added_text(mine) for x in ids) / len(ids)) if ids else None,
        "rel_grep": any(re.search(r"\w\(|async|def ", g) for g in greps),
        "fn_cov": (len(gf & patch_functions(mine)) / len(gf)) if len(gf) >= 2 else None,
        "label_leak": any(re.search(r"\bState [A-E]\b|\bCall \d+\b", json.dumps(a)) for _, a, _, _ in cs),
        "at_cap": "exceeded" in str(r.get("error") or ""),
    }


def probe(run, ref, tlist):
    ids = task_list(tlist)
    sets = json.load(open(__import__("pa_common").ROOT / "tasks/probe24.json")) if tlist == "probe24.txt" else {"all": [{"id": i} for i in ids]}
    S = {k: {i: session(k, i) for i in ids} for k in (run, ref)}
    mean = lambda xs: (sum(xs) / len(xs)) if xs else float("nan")
    print(f"{'':22s}{run:>14s}{ref:>14s}")
    def row(label, f):
        print(f"{label:22s}" + "".join(f"{f(S[k]):>14}" for k in (run, ref)))
    row("resolved", lambda s: f"{sum(v['resolved'] for v in s.values())}/{len(s)}")
    row("zero-call sessions", lambda s: sum(v["zero_call"] for v in s.values()))
    row("no-edit sessions", lambda s: sum(v["no_edit"] for v in s.values()))
    row("format errors", lambda s: sum(v["format_err"] for v in s.values()))
    row("at cap", lambda s: sum(v["at_cap"] for v in s.values()))
    row("median calls", lambda s: st.median([v["calls"] for v in s.values()]))
    row("median first edit", lambda s: st.median([v["first_edit"] for v in s.values() if v["first_edit"]] or [0]))
    row("PA1 req list share", lambda s: f"{mean([v['req_list'] for v in s.values()]):.2f}")
    row("PA1 identifier cov", lambda s: f"{mean([v['id_cov'] for v in s.values() if v['id_cov'] is not None]):.2f}")
    row("PA2 rel-grep share", lambda s: f"{mean([v['rel_grep'] for v in s.values()]):.2f}")
    row("PA2 fn cov (boundary)", lambda s: f"{mean([s[x['id']]['fn_cov'] for x in sets.get('boundary', []) if s[x['id']]['fn_cov'] is not None]):.2f}")
    row("PA3 get_status>=2", lambda s: f"{mean([v['get_status'] >= 2 for v in s.values()]):.2f}")
    row("PA3 1st edit (budget)", lambda s: st.median([s[x['id']]['first_edit'] or 99 for x in sets.get('budget', [])] or [0]))
    row("label leaks", lambda s: sum(v["label_leak"] for v in s.values()))
    for k, v in sets.items():
        row(f"resolved {k}", lambda s, v=v: f"{sum(s[x['id']]['resolved'] for x in v)}/{len(v)}")
    z, ne, fe = (sum(S[run][i][k] for i in ids) for k in ("zero_call", "no_edit", "format_err"))
    ne0, fe0 = (sum(S[ref][i][k] for i in ids) for k in ("no_edit", "format_err"))
    kill = [m for m, c in [("zero-call >= 3", z >= 3), (f"no-edit {ne} >= ref {ne0} + 4", ne >= ne0 + 4), (f"format errors {fe} >= ref {fe0} + 3", fe >= fe0 + 3)] if c]
    print("KILL: " + ("; ".join(kill) if kill else "none"))
    json.dump(S, open(__import__("pa_common").HOME / "results" / run / "pa_audit.json", "w"), indent=1)


ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["d0", "probe"])
ap.add_argument("--run", action="append", required=True); ap.add_argument("--ref", default="floor111-s1")
ap.add_argument("--tasks", default="probe24.txt")
a = ap.parse_args()
d0(a.run) if a.mode == "d0" else probe(a.run[0], a.ref, a.tasks)
