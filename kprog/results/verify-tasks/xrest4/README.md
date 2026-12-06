Request post-jFjsww: refused (changed-first-load).

Candidate 8e7d5e5d57 tests the combined existing private copy-tag and tag-word storage choice after the three earlier choices. Three focused selection cases passed. Compiled entry/helper frame sizes: (False, False)=[664, 16]; (True, False)=[560, 16]; (False, True)=[568, 16]; (True, True)=[568, 16].

The unchanged native proof matches SHA-256 0db34770564e56c510056bb8345c8e04d61a4af30b2c63da0e39ad0d9acc2bf8. Native P0x1f39 reads task_info_map+52+RCX with a 4095-byte loop bound and no static terminating-byte invariant. A 148-byte nonzero suffix permits the next read at offset200 in a200-byte map value; this native semantic refusal stays recorded independently of the generated frame.

Named counts before -> after: Cilium0/5 ->0/5; OTel1/2 ->1/2; Tracee2/15 ->2/15; total3/22 ->3/22. Frame subset Tracee0/1 ->0/1. No new acceptance; no fresh census. No performance run.

Canonical B comparison: different: rel .relraw_tracepoint/trusted sec raw_tracepoint/trusted. Verdict and complete provenance: decision.json. Verification identity: verification-identity.json. Raw outputs: /workspaces/kprog-raw/xrest4/.

Next step: inspect the typed spill cells in the final private frame and reduce their live storage without changing native memory behavior. Preserve the independent native string-boundary refusal. The combined-storage candidate adds no acceptance and is saved and dropped. No production change lands.

The first refusal is B1: fp-544 eight-byte initialization, processed2. Final MIR assigns that address to compiler spill67; seven spill cells lie below fp-512. This generated prologue has no corresponding native P memory store. The final entry/helper frame sizes are568/16 bytes. A separate diagnostic on the copy-tag-only variant rematerialized one private cell, changing560 to552 bytes; no further B was loaded for that diagnostic.

Generation began at a2146ed413 with the candidate diff and ended at8e7d5e5d57 with that diff committed. Both endpoints record the same transitive compiler-input identity28d28707007787a4ea1c343f814a4b441133feedb0f081d2e426cf5a1652aff2; no generation was repeated. Candidate8e7d5e5d57 is saved under /workspaces/kprog-raw/worktrees-saved/kprog-xrest5-20261206T161231Z and its task worktree is removed.
