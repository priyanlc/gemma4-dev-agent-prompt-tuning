# PA round D0: where floor failures go wrong (2026-11-12)

`python3 scripts/pa_audit.py d0 --run floor111-s1 --run floor-s1 --run floor-s2` on the Spark: 92 failed floor sessions
(floor bundle 7c511ee; sound111 × s1 and disc40 × s1, s2), classified against the gold patch's non-test files.

| Class | Meaning | Sessions | Share |
|---|---|---|---|
| M | edited a gold file, hidden tests still failed | 43 | 47% |
| I | non-empty diff, no gold file edited, but a gold file was read or grepped | 24 | 26% |
| B | empty diff, a budget ran out | 12 | 13% |
| E | empty diff, ended for another reason | 7 | 8% |
| L | non-empty diff, no gold file edited or ever named | 6 | 7% |

Reading: the largest loss is implementation (M), then edits in the wrong place after the right file was seen (I).
Pure localisation misses (L) are rare. Budget-type endings (B + E) are 21%.
Screen order (plan section 3, E2): **PA1** (requirements, targets M), **PA2** (boundary, targets I), **PA3** (budget, targets B + E).
Caveat: the classes use file overlap only; an M session may have edited the right file but the wrong function.
