# Tracee fixed-offset stack-store refusal mapping

aframe126: aframe125 indexed refusal mapped; step complete

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee). Named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused. Other applications: zero generations and loads; totals remain with the coordinator census.

Candidate 9ec6108c4eaf1d93e50cebba79b22375395a1ea1: refused, 16,777,217 processed instructions against limit 16,777,216, stack depth 448 bytes. First stopping instruction B26400: *(u64 *)(r10 -208) = r2. BTF maps B26398 through the next line boundary B26419 to native P0x2ed4: str x9, [sp, #112]. The retained native proof has exactly one matching operand tuple. Maximum states per instruction 106; total states 1,150,327; peak states 14,523.

Generation exit 0; load pipeline exit 0; bsame against aframe123: different. aframe125 claim exit 1 reserved its first load; the index now reports retained refused with exactly one matching load. This task performed one read-only lookup and zero generations, claims, ordinary loads or diagnostics. The recorded refusal stays with this B and source/tool commit 9ec6108c4e. Prior B verdicts stay recorded with their own commits.

Candidate was saved and dropped (exit 0), not landed; it is not an ancestor of origin/master at inspection. Saved chain: /workspaces/kprog-raw/worktrees-saved/kprog-aframe125-20261206T003009Z. No worktree restoration or production change was needed for this evidence step.

Exact next step: Restore the saved aframe125 candidate chain through 9ec6108c4e in a fresh wt.sh task worktree, preserving current master changes. Use agenerr21 diagnose.py and analyze.py for one processing-limit state capture of this retained B (diagnostic only; its indexed ordinary refusal stays recorded). Histogram visits and states at B26398-B26418, the lowering of the fixed SP+112 64-bit STORE at P0x2ed4, and compare those counts with the capture's highest-count instructions. Map the dominant recorded sites through this B's BTF to native operations before selecting the next semantics-preserving lowering change. Preserve the native store, register values, tags and NZCV. Generate only post-TNNfTY after that change, compare against aframe125 with bsame.py, and claim/load a changed unindexed B once. Land after a named-cohort gain.

Blocker: the candidate remains refused at the processing limit. The ordinary log identifies the stopping operation; a state-count capture is the next measurement.
Background jobs: none. Predecessor driver PID 167956 and server PID 171363 were absent at inspection. Raw evidence: /workspaces/kprog-raw/aframe126. Retained log: /workspaces/kprog-raw/aframe125/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz.
