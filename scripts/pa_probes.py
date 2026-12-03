"""Select the E1 mechanism-probe tasks (docs/prompt-architectures-plan.md section 3, E1).

Pool: sound111 minus disc40. Three disjoint sets of 8, chosen in this order:
  P-budget   floor111 seed 1 used >= 24 tool calls or hit a cap (time, calls, turns)
  P-boundary gold patch touches >= 2 functions (non-test files)
  P-contract >= 2 exact identifiers from the issue appear in the gold patch's added lines
Ties are broken by a stable hash of the task id, so the selection is reproducible.
Writes tasks/probe24.txt and tasks/probe24.json (set membership + scores).
"""
import hashlib, json
from pa_common import ROOT, tasks, task_list, results, patch_functions, added_text, issue_identifiers

T = tasks()
pool = sorted(set(task_list("sound111.txt")) - set(task_list("disc40.txt")))
floor = results("floor111-s1")
h = lambda i: hashlib.sha256(i.encode()).hexdigest()


def budget(i):
    r = floor.get(i, {})
    return (r.get("tool_calls") or 0) >= 24 or "exceeded" in str(r.get("error") or "")


def nfun(i): return len(patch_functions(T[i]["patch"]))


def ncontract(i):
    add = added_text(T[i]["patch"])
    return sum(1 for x in issue_identifiers(T[i]["problem_statement"]) if x in add)


taken, sets = set(), {}
for name, ok, score in [("budget", budget, lambda i: floor.get(i, {}).get("tool_calls") or 0),
                        ("boundary", lambda i: nfun(i) >= 2, nfun),
                        ("contract", lambda i: ncontract(i) >= 2, ncontract)]:
    cand = sorted((i for i in pool if i not in taken and ok(i)), key=lambda i: (-score(i), h(i)))
    sets[name] = cand[:8]; taken |= set(sets[name])
    print(f"{name}: {len(cand)} qualify, picked {len(sets[name])}: {' '.join(sets[name])}")
ids = [i for s in sets.values() for i in s]
(ROOT / "tasks/probe24.txt").write_text("\n".join(ids) + "\n")
(ROOT / "tasks/probe24.json").write_text(json.dumps(
    {k: [{"id": i, "functions": nfun(i), "contract_ids": ncontract(i),
          "floor111": {"resolved": floor.get(i, {}).get("resolved"), "tool_calls": floor.get(i, {}).get("tool_calls")}} for i in v]
     for k, v in sets.items()}, indent=1))
print(f"{len(ids)} probe tasks -> tasks/probe24.txt; floor111 resolved {sum(bool(floor.get(i, {}).get('resolved')) for i in ids)}/{len(ids)}")
