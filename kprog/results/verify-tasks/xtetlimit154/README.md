# Tetragon scalar count spill continuation

The unlanded candidate a1e1e6c7a2 extends the existing written-width scalar cache to register-written subwords. It follows design.md's faithful ISA interpreter requirement: native bytes, helper effects and flags remain represented, and no range premise or cursor cap is inserted. Candidate b7c6307d66 carries the preceding ee04bcff35 lowering on current master.

The cache fixture passed 4,097 dynamic uint32 values with native truncation, read-width matching and overlapping/disjoint output invalidation. These fixture results cover the storage representation; the representative generation and first-load pipeline remains running. Retained Tetragon counts are 0/14 and representative counts are 0/2; new verdicts are pending.

Raw evidence and active driver: /workspaces/kprog-raw/xtetlimit154/. identity.json records commits and resource bounds; processes.txt records the running pipeline. result.md names its PID, expected completion, active worktree TTL and exact continuation. No production commit is landed yet.
