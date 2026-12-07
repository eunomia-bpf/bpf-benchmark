atetframe301: post-BZEDvA processing-limit instruction and loop-state evidence.

Retained B at 2dd8bc3f02 is refused after 16,777,217 processed instructions at B25988 / P0x195c. It has 223,929 instructions and 472-byte deepest direct frame access. Verification source: f55068655d978551b0ed876817f976d2fa2e3992. That verdict remains indexed.

The retained log contains 8,380 instruction records and 2,197 distinct instruction indices. Its most-visited loop is B81298-B81313 (180 visits), the ordered word-copy loop P0x1984-P0x199c with fused entry P0x1980. At the latch, R2 has 179 forms, R3 180, R4 179, R5 180 and fp-136 180. R3 is the native W1 invariant bound; its minimum grows with the precise W9-derived comparison value while its maximum remains 4096. fp-136 has the same scalar identity and refinements as R3. R4 carries the next W9 counter. R3 and R4 are live on the backedge; R2 and R5 are overwritten before read. R1 is the destination base; fp-144 supplies the source base. The loop reads fp-144 and writes no direct frame slot. The bound spill fp-136 remains outside the loop's direct writes. Counts describe the captured retained log, not the complete checker traversal.

Restored candidate commits, saved and dropped rather than landed:
03644a7b37 Retain native word-copy counter and invariant bound through lowering.
435fc49ad5 Dispatch native copy lowering through the arm64 ISA module.
e818752031 Use native W induction for recognized word-copy loops.
They restore e52d7c980b, de025ff8ac and 673f007351 on master 2abb128280. Three focused tests pass, including 32,776 ordered-overlap memory/register/flag cases. No new production transformation, generation, comparison, claim or verdict load occurred.
Design basis: kprog/docs/design.md: a faithful ISA interpreter specialized to P, without inserted runtime checks.

The single permitted diagnostic is running in the Spark 16 GiB guest. It uses the retained B and existing verification source; it does not create a new indexed verdict. The input archive, diagnostic source, exact local B and verification identities are retained in raw output.

Exact next step: collect the one in-flight diagnostic with python3 /workspaces/kprog-raw/atetframe301/collect.py after its archive arrives; read diagnostic-summary.json and diagnostic-histogram.tsv, then restore the saved chain and implement convergence at the measured loop with native semantics kept. Generate only post-BZEDvA, compare against the retained B with bsame.py, claim each changed B, load once and land on a named-request gain. Do not dispatch another diagnostic.

Named application counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts belong to the coordinator census.
Blocker: the full diagnostic output is not yet uploaded; subsequent lowering depends on it.
Background processes: Workspace transfer server PID 1384641, collector PID 1388582; Spark worker PID 2179713 and guest PID 2179720. PIDs describe launch records; check existence before acting. Expected diagnostic finish: within 15 minutes of dispatch near 09:42 UTC on 2026-12-07; collector deadline about 10:10 UTC. Server endpoint: http://10.42.1.20:57301/. Relay poll: spark-relay/res/atetframe301-2.out. Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe301-20261207T094421Z. No task worktree remains.
Raw output: /workspaces/kprog-raw/atetframe301; candidate B: /workspaces/kprog-raw/atetframe296/gen.
