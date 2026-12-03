#!/usr/bin/env python3
"""Paired comparison of two eval.py runs on the task-seed outcomes they share, with the two-stage
decision rule from docs/noise.md (T1.3).

    python scripts/compare.py --stage screen  results/floor/metrics.json    results/T2.1/metrics.json
    python scripts/compare.py --stage confirm results/floor111/metrics.json results/T2.1-111/metrics.json

screen  (disc40 x seed 1):   PASS when wins - losses >= +3 and the cost guards pass; REGRESS at <= -3; else CLOSE
confirm (sound111 x seed 1): KEEP when wins - losses >= +4, exact two-sided sign-test p < 0.10 and the cost
                             guards pass; REGRESS at <= -4; else CLOSE
Cost guards (on the paired outcomes): ctx_err not up, p50 completion tokens <= +25 % (screen, from T2.14,
T1.4) / +10 % (confirm), share of sessions at the time cap <= floor share + 0.10.

Prints wins/losses per task-seed, the sign test, the cost deltas and one line
    VERDICT: PASS | KEEP | REGRESS | CLOSE
Thresholds are read-only for the agent; change them only through docs/noise.md and a T1 commit.
"""
import argparse, json, math, statistics, sys
from pathlib import Path

STAGES = {
    # token_tol: allowed relative p50 increase. Screen relaxed 0.10 -> 0.25 by the human 2026-11-08 (T1.4),
    # from T2.14 on: covers floor drift (~+6 %) and the 11-22 % every additive prompt edit cost. Confirm unchanged.
    "screen":  {"min_delta": 3, "alpha": None, "good": "PASS", "token_tol": 0.25},
    "confirm": {"min_delta": 4, "alpha": 0.10, "good": "KEEP", "token_tol": 0.10},
}

def binom_two_sided(k, n):
    """Exact two-sided sign test p-value for k successes in n trials, p=0.5."""
    if n == 0:
        return 1.0
    pmf = [math.comb(n, i) / 2 ** n for i in range(n + 1)]
    pk = pmf[k]
    return min(1.0, sum(p for p in pmf if p <= pk + 1e-12))

def costs(outcomes, keys):
    """ctx_err count, at-cap share and p50 completion tokens over the paired keys only."""
    rows = [outcomes[k] for k in keys]
    ctx = sum(1 for o in rows if o.get("error") and "ContextWindow" in str(o["error"]))
    cap = sum(1 for o in rows if o.get("error") and "session timeout" in str(o["error"])) / len(rows)
    toks = [o["tokens"] for o in rows if o.get("tokens") is not None]
    return ctx, cap, (statistics.median(toks) if toks else 0.0)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("floor"); ap.add_argument("candidate")
    ap.add_argument("--stage", required=True, choices=sorted(STAGES), help="screen (disc40 x 1 seed) or confirm (sound111 x 1 seed)")
    ap.add_argument("--min-delta", type=int, default=None, help="override the stage's margin (exploration only)")
    ap.add_argument("--alpha", type=float, default=None, help="override the stage's sign-test alpha (exploration only)")
    ap.add_argument("--token-tolerance", type=float, default=None, help="allowed relative increase in p50 completion tokens (default: the stage's, screen 0.25 / confirm 0.10; screens before T2.14 used 0.10)")
    ap.add_argument("--cap-tolerance", type=float, default=0.10, help="allowed absolute increase in the share of sessions at the time cap")
    a = ap.parse_args()
    st = STAGES[a.stage]
    min_delta = a.min_delta if a.min_delta is not None else st["min_delta"]
    alpha = a.alpha if a.alpha is not None else st["alpha"]
    tok_tol = a.token_tolerance if a.token_tolerance is not None else st["token_tol"]
    F, C = json.load(open(a.floor)), json.load(open(a.candidate))
    keys = sorted(set(F["outcomes"]) & set(C["outcomes"]))
    if not keys:
        sys.exit("no common task-seed outcomes; are the task lists and seeds the same?")
    wins = [k for k in keys if C["outcomes"][k]["ok"] and not F["outcomes"][k]["ok"]]
    losses = [k for k in keys if F["outcomes"][k]["ok"] and not C["outcomes"][k]["ok"]]
    both = sum(1 for k in keys if F["outcomes"][k]["ok"] and C["outcomes"][k]["ok"])
    neither = len(keys) - both - len(wins) - len(losses)
    delta = len(wins) - len(losses)
    p = binom_two_sided(len(wins), len(wins) + len(losses))
    ctx_f, cap_f, tok_f = costs(F["outcomes"], keys)
    ctx_c, cap_c, tok_c = costs(C["outcomes"], keys)
    tok_rel = (tok_c - tok_f) / tok_f if tok_f else 0.0
    print(f"stage {a.stage}: margin {min_delta:+d}" + (f", sign-test alpha {alpha}" if alpha is not None else ", no sign test"))
    print(f"guards: ctx_err not up, p50 tokens <= {tok_tol:+.0%}, at_cap share <= floor + {a.cap_tolerance:.2f}")
    print(f"floor      {Path(a.floor).parent.name:<12} metric {F['metric']:.4f}  ok {F['ok']}/{F['n']}  seeds {F['seeds']}")
    print(f"candidate  {Path(a.candidate).parent.name:<12} metric {C['metric']:.4f}  ok {C['ok']}/{C['n']}  seeds {C['seeds']}")
    print(f"paired on {len(keys)} of {len(F['outcomes'])}/{len(C['outcomes'])} outcomes: wins {len(wins)}  losses {len(losses)}  both {both}  neither {neither}  delta {delta:+d}  sign-test p {p:.3f}")
    print(f"cost on paired: ctx_err {ctx_f}->{ctx_c}  at_cap {cap_f:.2f}->{cap_c:.2f}  p50_tok {tok_f:.0f}->{tok_c:.0f} ({tok_rel:+.1%})")
    if wins: print("  wins:   " + " ".join(wins))
    if losses: print("  losses: " + " ".join(losses))
    guards = []
    if ctx_c > ctx_f: guards.append("ctx_err up")
    if tok_rel > tok_tol: guards.append(f"p50 tokens {tok_rel:+.1%}")
    if cap_c > cap_f + a.cap_tolerance: guards.append(f"at_cap share {cap_f:.2f}->{cap_c:.2f}")
    significant = alpha is None or p < alpha
    if delta >= min_delta and significant and not guards:
        v = st["good"]
    elif delta <= -min_delta:
        v = "REGRESS"
    elif delta >= min_delta and significant:
        v = "CLOSE (score gain but cost regression: " + "; ".join(guards) + ")"
    elif delta >= min_delta:
        v = f"CLOSE (margin met but sign-test p {p:.3f} >= {alpha})"
    else:
        v = "CLOSE"
    print(f"VERDICT: {v}")

if __name__ == "__main__":
    main()
