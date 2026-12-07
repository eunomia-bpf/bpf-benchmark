Formal291 aligns the producer GPR layout and address proofs with current exported named composite __3131. Production changes: 0.
b2beacb3979e8e72bf0c99920edc8480527ced2f — Align producer GPR layout proof with current exported composite (proof +2/-2; signature record +14).
9596e46e8ae9faa361aa4fe2f0eaecfb31edb04f — Align producer GPR address proofs with exported named type (proof +1/-1; signature record +24/-1).
All 32 value/tag fields, their 16-byte stride and 8-byte tag offsets, the anonymous union member, theorem names and higher refinement assumptions are preserved.
Targeted X86ProducerGprLayout / X86ProducerGprAddress builds: exit 0 (269 / 284 jobs). Axiom reports: four layout declarations and five address theorems; new axioms / unfinished proofs 0 / 0. Dependencies: propext, Classical.choice, Quot.sound.
Full make check source fdcf6300138f1c1e88f0acd0c5d513493d6f58d5 is running: PID 2014270; started 2026-12-07T20:57:03.381669+00:00.
Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4: 4/1/1 -> 4/1/1. Hash differences: 0/571 application sources; 0/6 scoped witnesses.
Retained checker verdicts: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only).
First full make check at 05faa75893c72ff15b4c163b0a46f8be6b2034d7 exited 2 at X86ProducerGprAddress.lean:11:34 (__3130); its log and verdict are retained.
Exact next step: Read /workspaces/kprog-raw/formal291/check2-status.json and check2-build.log when PID 2014270 ends; record the first file/line failure or passing check, then migrate the next failing module in dependency order.
Background stage: PID 2014270 (CPUs 16-19, LEAN_NUM_THREADS=2); outputs /workspaces/kprog-raw/formal291/check2-status.json and check2-build.log. Expected finish: approximately 5-15 minutes after launch; log/status snapshots are as of checks.json observed_at.
Evidence: kprog/results/verify-tasks/formal291/ and /workspaces/kprog-raw/formal291/. Proof-only shared-tree task; no task worktree was created.
