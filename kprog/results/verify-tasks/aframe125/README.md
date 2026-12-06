aframe125: shared arm64 copy-tail position selection, completed

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee). Named-cohort before: 0 accepted / 1 refused. After: 0 accepted / 1 refused. Candidate verdict: refused. Other applications: zero generations and loads; their totals remain with the coordinator census.

Recovery b718f1210d applies the saved chain through b611f16849 onto master 6cf9940ab1bd62ebe5be9e74a4b12de77f5df516. Production candidate 9ec6108c4eaf1d93e50cebba79b22375395a1ea1 selects exact W9 offsets at the shared 4/2/1-byte native tail entry, rather than cloning the tail only at immediate entry definitions. Offsets 0,8,...,128 select constant-address load/store instructions; every other index follows the complete original tail. Native register updates, ordered memory effects and NZCV remain. This follows design.md's faithful ISA interpreter specialized to P. Source and verification-tool commit: 9ec6108c4eaf1d93e50cebba79b22375395a1ea1. Freeze opening evidence: aframe124/instruction-evidence.json, B11900 mapped to P0x332c.

The retained native CFG has four explicit incoming branches to P0x32ec from P0x2dd0, P0x2eb0, P0x2ee0 and P0x2f08, plus fallthrough from P0x32e8; all five immediate definitions were recognized by the recovered matcher. This inspection did not identify a loop-derived external edge at this native entry. The new shared-entry form supports induction-derived indices without asserting that such an edge was measured here. The original indexed operation remains available for unlisted indices.

Subset validation: Python compilation passed. check.py independently executed the emitted instruction sequences against the native CFG in 1,632 cases covering all selected bases and tail bit patterns, overlapping memory, full register results, high X9 bits, ordered reads/writes and NZCV. The original first branch remains the generic fallback; an altered tail shape retains original lowering.

Generation exit: 0; comparison against aframe123: different: rel .relkprobe/trusted sec kprobe/trusted. Claim exit: 1 (reserved). Land exit: none; drop exit: 0. Prior B at b611f16849 retains its indexed refusal (16,777,217 processed; 448-byte stack; stopping instruction B11900).

Raw output: /workspaces/kprog-raw/aframe125. Generation driver PID 167956; transfer server PID 171363. Fresh Spark output: /home/yunwei37/kprog-verify/aframe125-load, with driver.pid, guest.pid and guest.log. Relay: spark-relay/req/aframe125-1.sh; Workspace port 19625. Generation and the first load are expected around 2026-12-06T00:40Z; this estimate is not a completion record. Completion is established by generation.rc, postprocess.done and the indexed verdict. The generation process alone has a 6 GB virtual-memory limit; loads run outside it. No timing or paper work was performed.

Exact next step: Map the first refusal instruction in the newly indexed log to its BTF/native operation; retain this verdict and do not load this B again.
Blocker: the candidate remains refused; inspect its recorded instruction evidence.

First-load summary: /workspaces/kprog-raw/aframe125/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz	refused	B26400	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=448
