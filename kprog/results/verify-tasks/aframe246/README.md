Packed copy results produced at native exits

Request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r (Tracee).
Production candidate: de4b93ea1dbcb2986d3dead2c35a4d319871351e — Produce packed native copy results only at their exits.
Verification-tool source: de4b93ea1dbcb2986d3dead2c35a4d319871351e. Worktree: active. Landed: False.

Previous collection is complete. B at 77caa26f57 retains its indexed refusal: processing limit at B19573, processed 16777217, frames 464+32 B. No repeated claim or load. The BTF record starting at B19560 maps B19573 to generated line 45079, the bounded scalar byte-copy expansion. Reconstructed source matches that line and maps its native loop to P 0x3604..0x3620: compare x15/x16, load byte at 0x3610, store at 0x3618, and native backedge at 0x3620. The native bound is computed at 0x3600. Static slots: helper 93, main 35959, total 36052. The recorded refusal is the processing limit; there is no recorded stack refusal.

The candidate restores the saved joint-coordinate and exact native-loop-exit representation, preserving current master changes. The new lowering produces the packed 20-bit count/byte value only at an exit and returns it immediately; the packed result has no continuing backedge lifetime. Every byte, read, independent fault choice, count and native exit stays the same. Design: design.md's faithful ISA interpreter specialized to P, compiled into B and submitted to the stock checker. Frozen-path openings cite instruction-evidence.json.

Validation: PASS 393216 bound, scalar-address, fault-choice and exit-mode differential cases. All bounds 0..4095, address/count modes, six address boundaries including wraparound and four read/fault fixtures are covered. Return, read count, fault-choice count and destination bytes match. Python syntax, generation-shell syntax and diff whitespace checks pass.

Candidate status: generation running.
Checker summary: pending generation, comparison and first changed-B load.
Counts before -> retained after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Totals use supplied census counts plus a named landed gain; no census run.

Exact next step: Read finish.done, finish-error.txt, generate.rc and records.json. The finite driver compares with bsame.py, claims only a different B, collects one 16 GiB Spark guest load, indexes its verdict and lands a named acceptance or saves/drops otherwise. If collection is interrupted, recover only the missing archive using relay aframe246-1 and /home/yunwei37/kprog-verify/aframe246/worker.log; do not redispatch a completed load.
Workspace PIDs: {"finish": "422094", "generate": "420117", "server": "420118"}. Generation normally takes 5-10 minutes and transfer/load another 5-10 minutes. The finite collector deadline is 25 minutes after its start. Expected archive: /workspaces/kprog-raw/aframe246/aframe246-000-result.tar.gz; generation status: /workspaces/kprog-raw/aframe246/generate.rc; records: /workspaces/kprog-raw/aframe246/records.json. Spark PID/log: /home/yunwei37/kprog-verify/aframe246/worker.pid and worker.log. Relay: spark-relay/res/aframe246-1.out and .rc. Transfer: 10.42.1.20:20246. Generation alone has a 6 GiB limit; the 16 GiB guest runs outside it. The collector stops only transfer server PID 420118 after collection.
Blockers: none; candidate collection pending.
