atetframe303: preserve the invariant native word-copy bound at comparisons.

Candidate production commit: b6576fdb1a62773cdb23c985eac07ca689953d86 Preserve the invariant native word-copy bound at comparisons.
It restores 03644a7b37, 435fc49ad5 and e818752031 on master cd23754d78, then uses an equal-valued OR-zero ALU temporary for the lookahead comparison and flags. Native modulo-W arithmetic, ordered memory accesses, registers and flags remain represented. Design basis: faithful ISA interpreter specialized to P, without inserted runtime checks.

Eight focused suites pass, including 32,776 ordered-overlap memory/register/flag cases. The prior diagnostic records R3 and fp-136 refinement at B81313. Its P0x1950 entries record an advancing R1 cursor; they do not identify a refined invariant bound at that loop. That loop remains as restored.

State: saved-and-dropped-pending-step. Verification source: f55068655d978551b0ed876817f976d2fa2e3992.
Retained B at 2dd8bc3f02 is refused at the processing limit (16,777,217 instructions, B25988 / P0x195c); its recorded verdict stays indexed.
Candidate loads: 0. Candidate comparisons: 0.
Candidate instruction count 223931; deepest direct frame access -472 bytes.

Named application counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts belong to the coordinator census.
Blocker: prepare.log exit 1.
Exact next step: Read candidate-instruction-evidence.json and candidate-loop-evidence.json; restore the saved candidate chain in a fresh task worktree and address the measured refusal instruction. Keep its indexed verdict. If generation or transfer stopped, resume that incomplete step before any further change.
Background launch PIDs: {"completion": "1398148", "generate": "1396468"}. Check process command lines before acting on a PID.
Expected completion: within 20 minutes after the completion job launches; its deadline is recorded in completion-deadline.txt. Outputs: /workspaces/kprog-raw/atetframe303/complete.json, candidate-comparisons.json, load-results.json and results/atetframe303-001/. Relay request: spark-relay/req/atetframe303-1.sh; relay result: spark-relay/res/atetframe303-1.out. Transfer endpoint: http://10.42.1.20:57303/.
Raw output: /workspaces/kprog-raw/atetframe303. Candidate source worktree is removed by completion through wt.sh land or wt.sh drop; removal failures are recorded in complete.json.
