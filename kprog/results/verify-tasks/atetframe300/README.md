atetframe300: private spill lifetimes on branch entries.

Tetragon named cohort: 0/1 accepted before; 0/1 after so far. BCC, Cilium, Katran, OTel and Tracee each have 0/0 named requests. Application totals remain with the coordinator census.

The retained B at 93fe750aa9 has no read of fp-280 or fp-344 after B8204 / P0x190c or B8409 / P0x1914 before overwrite or exit. slot-trace.json records byte-level reaching definitions and forward paths in the retained executable CFG. Its reaching definitions include P0x1768, as well as clears on sibling paths. The existing lifetime pass clears after a final read and dead store; an edge bypassing a final read carries an old private value into a successor that never reads it.

Candidate 4a96fb14c5 extends the existing byte liveness to branch entries. Only complete private words dead on every path from the entry are zeroed. Live halves, loop reads and address-taken or volatile cells retain their previous handling. No native architectural value or addressable memory changes. Ten focused lifetime tests and 57 spill tests pass. Design conformance: design.md step 2 specializes the faithful interpreter to P for the ordinary static checker.

The five saved prerequisite commits restored cleanly on master at 2abb128280: b895cf40f7, 5959ea2989, a07522743c, c43c7f6914 and 5f9e3c86dd. Candidate 4a96fb14c5 adds 79 lines and removes one across production, focused tests and freeze evidence. The candidate remains unlanded pending its named-request result.

Generation uses this worktree source for post-JJoagQ only, ARCH=arm64 and the recorded kernel BTF, one process with a 6 GiB virtual-memory limit. Raw outputs live under /workspaces/kprog-raw/atetframe300. Compare against B at 93fe750aa9 with bsame.py; same retains the refusal with zero loads. The shared index claim reserves only a different B; retained or busy claims stop before a load. A reserved B receives one 16 GiB guest load.

Generation PID 1386273 was still running when this receipt was prepared. Expected completion about 09:55 UTC. No new B comparison or load has occurred yet. The exact next step and paths are in result.md; verification source f55068655d978551b0ed876817f976d2fa2e3992.
