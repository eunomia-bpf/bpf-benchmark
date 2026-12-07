# xframe199 copy iterator lowering

Candidate `b6e8daf711` consumes exact numeric iterator positions under an existing native count-mask proof. The eight-byte copy operations and native control effects remain present. Eight focused suites passed (25 unittest cases and 9 private-store cases).

The single retained diagnostic of `e29f6e9d57` identifies B31409/P0x13f6 as the busiest cyclic entry (218 visits), with observed R1=0/1 from the iterator range comparison. B30386/P0x130b and B30329/P0x130f have 16 visits each. Printed observations at those heads contain no differing stack slot; complete per-visit snapshots are absent. `instruction-evidence.json` records these observations and distinguishes acyclic joins.

Tetragon named: 0/33 before, 0/33 on current landed source. Tracee named: 0/19 before, 0/19 on current landed source. Candidate verdict pending. Existing e29f6e9d57 refusal remains indexed at B39132, processed16777217, frame488+0, rounded512.

Generation/conditional first-load pipeline PID1735729 is running. Raw evidence: `/workspaces/kprog-raw/xframe199/`. The driver compares against e29 bytecode, stops on identical bytecode or retained/busy claims, and skips frames above512. `result.md` gives the exact continuation, expected finish, and worktree TTL.
