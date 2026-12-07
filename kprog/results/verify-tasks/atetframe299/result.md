atetframe299: first verdict for post-BZEDvA B at 2dd8bc3f02.

State: saved-and-dropped; blocker: none.
The predecessor generated the candidate successfully and stopped in preparation before any comparison or load. Its optional native_counter_sites metadata was derived from removed compiler intermediates. This continuation reuses the clean-source B, restores the candidate chain, retains the 472-byte frame check, compares with the retained 9c027358b2 B and obtains one shared-index reservation. No generation, claim or stock-checker load from the predecessor is repeated.

Original production chain: 8a02f96a8e; 56f81a11b8; 2dd8bc3f02.
Restored production commits (landed only when State says landed):
e52d7c980bee097159cd6aad211fcc7369aa7f48
de025ff8ac11170006a540870459c48fa629ce94
673f007351f66a8aa86e999625ad34766d454ce4
Design basis: kprog/docs/design.md: faithful target-ISA interpreter specialized to P, without inserted runtime checks.
Validation: three focused native-counter tests pass after restoration; predecessor focused suite 41 tests and 32776 ordered-overlap cases pass. Relevant target-compiler and verification sources match the original candidate. Candidate B: 223929 instructions, deepest direct frame access 472 bytes. The standard checker determines the final frame verdict.
Verification-tool commit: f55068655d978551b0ed876817f976d2fa2e3992. The claim reserves one first load; comparison records a different relocation in .relkprobe/trusted. The Spark guest has 16 GiB, outside the generation memory limit.

Verdict: /workspaces/kprog-raw/atetframe299/results/atetframe299-002/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B25988	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=472
Retained before: B at 9c027358b2 refused after 16777217 processed instructions at B26141 / P0x1968; frame 472 bytes; most-visited loop P0x1984-P0x1994, 180 visits. This verdict stays with that B.

Named application counts: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts belong to the coordinator census.
Exact next step: Read candidate-instruction-evidence.json and candidate-loop-evidence.json; use their native P mapping to change the next still-refused lowering site in a fresh task worktree. Compare the next B with this retained B, claim it once, and load only a changed B.
Background PIDs: {"completion": "1378906", "load-server": "1375795"}. A PID is active only when its /proc entry still exists.
Expected finish: Spark relay dispatch plus one guest load, normally within 15 minutes; detached completion deadline about 09:59 UTC on 2026-12-07 (25 minutes after launch). Its durable output is /workspaces/kprog-raw/atetframe299/complete.json. A deadline without output preserves the reservation and upload server for later collection.
Raw output: /workspaces/kprog-raw/atetframe299; candidate B retained at /workspaces/kprog-raw/atetframe296/gen.
