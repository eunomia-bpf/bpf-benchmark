Candidate 23f9bfc06f: Preserve full-width scalar predicate spills during frame packing.
Production includes saved 07d32c8bfc chain; production has not landed.
Tetragon 0/1 -> 0/1; Tracee 1/1 -> 1/1. BCC, Cilium, Katran and OTel each 0/0 -> 0/0 (named cohort only).
At 07d32c8bfc, post-BZEDvA was refused at B83475; processed 12640; frame 504 B. Tracee's candidate B keeps its indexed refusal; master retains its accepted B.
Measured cause: B83473 reads a narrowed byte before the zero predicate at B83474. Saved pre-shaping MIR uses LDD for the same predicate, block 14822, component 252, context_tag=true, width=8.
Correction: retain full-width control/address dependency cells through final private frame packing; independent scalar cells keep compact storage. Source behavior and the standard checker are unchanged.
57 restored-chain tests pass; 31 focused tests pass, including the new full-width predicate-storage case.
Generation pipeline PID 843414; generation PID 843416. Expected generation/comparison completion about 2026-12-06T10:00:00Z. No new verdict is recorded yet.
Raw outputs /workspaces/kprog-raw/atetframe153/; task worktree /var/tmp/kprog-worktrees/kprog-atetframe153 (created about 09:42Z; 3-hour deadline about 12:42Z).
Pipeline: generate the two named candidate objects, compare against retained atetframe151 objects with bsame.py, reject a Tetragon frame over 512 B before claims, reserve only changed/unindexed B, and schedule each reserved first load on Spark1 with a 16 GiB guest. Same or retained B gets no new load.
Exact next: inspect generate.rc, prepare.rc, frame.rc, candidate-comparisons.json and candidate-frame-measurements.json. When atetframe153-001-result.tar.gz exists, run collect.py once; it records logs and adds verdicts to the shared index. If comparison has no reserved loads, use retained verdicts. On generation/frame failure, record measured evidence and revise the candidate before any load. Land only when post-BZEDvA gains and changed post-TNNfTY is accepted; otherwise save/drop with wt.sh. Commit the completion receipt.
No external blocker established. Pending work: generation, comparison, first-load verdict collection, and landing decision.
