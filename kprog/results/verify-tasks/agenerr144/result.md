Tracee post-xKDiTz: shared exact-word stack snapshot frontend

Candidate: 52354db67855ca8665cd4322a36255a49e84ac3c, saved, not landed.
Production: arm64 numeric SP cache holds two exact 32-bit words; one non-inlined helper serves save and read, retaining one input sample and full native coordinate arithmetic. Host and formal paths keep the full-width representation.

Focused checks passed: 100000 exact snapshots, changed environment after the initial sample, modular coordinates, four 32-bit accesses, and one shared BPF helper.

Generation at candidate 52354db678: error after 66.2 s. Frontend process-tree peak RSS: 5738248 KiB (5.47 GiB), under a 6291456 KiB virtual-memory cap. The clang invocation used -disable-llvm-passes. Its stack records WriteBitcodeToFile, BitcodeWriterPass, and EmitBackendOutput after the parser reached EOF. The shared helper did not remove this serialization-stage allocation failure. No B was produced; comparison, claims and loads: 0. Candidate has no checker verdict.

Retained B at 60ba1829a8: refused, processed 16777217, first refusal B19895/P0x2f54, frame 392 B.
Retained B at 9066338d1e: refused, processed 16777217, first refusal B19702/P0x39b0, frame 424 B.
Retained capture at 8b30b64c18: B19608/P0x2d44, 769154 visits, 66 incoming states; fp-248 scalar survives the copy loop. Exact instruction evidence is retained-instruction-evidence.json. These verdicts and capture stay with their original B, without another load.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals remain with the coordinator census.

State: candidate committed and saved by wt.sh drop; task worktree removed. All task jobs exited; no Spark request or service started. Raw output: /workspaces/kprog-raw/agenerr144. Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-agenerr144-20261207T042833Z.

NEXT: Restore saved candidate 52354db678 in a fresh task worktree. Keep the shared exact-word helper and the 6 GiB limit. Change the initial unoptimized frontend emission from bitcode to textual LLVM IR (-S -emit-llvm), then feed that IR into the existing opt pipeline; the observed allocation failure is in WriteBitcodeToFile before opt. Generate only post-xKDiTz into a fresh output directory, compare B with bsame.py, claim and load each changed B once, and land only on the named gain.
Blocker: initial LLVM bitcode serialization exceeds the generation memory limit before B exists.
