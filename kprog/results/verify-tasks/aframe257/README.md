# aframe257: scalar promotion and boundary measurements

Saved candidate c7745956d1 adds ordinary scalar replacement, scalar promotion, CFG simplification and dead-code cleanup after late rematerialization. Its 43 added lines consist of seven compiler lines, 34 semantic-fixture lines and two freeze evidence rows. The five preceding candidate commits restore the aframe252 source sequence on master base 447e58b279. The change follows design.md's faithful (no-sanitization) interpreter sentence; it acts before static checking.

| Candidate | Entry/helper frames B | Rounded chain B |
|---|---:|---:|
| wide | 624/96 | 736 |
| narrow | 560/56 | 640 |
| scope | 560/56 | 640 |
| predicate | 560/56 | 640 |
| address | 544/56 | 608 |
| edge2 | 568/56 | 640 |
| edge3 | 584/56 | 672 |
| edge-greedy | 584/64 | 672 |
| dce | 560/56 | 640 |
| sink | 560/56 | 640 |
| mem2reg | 544/56 | 608 |
| final | 544/56 | 608 |

The completed 256-byte and 128-byte boundary outputs were read once. The latter supplies the selected starting point. Constant-predicate rematerialization leaves frames unchanged. The closed-object lifetime experiment finds zero eligible unannotated objects. Pointer-select lowering finds zero selected accesses; ordinary scalar promotion in its following cleanup removes 16 bytes of entry storage. Dead-code elimination alone and dead-code elimination plus sinking retain 560/56-byte frames.

Moving leading PHI-address accesses to incoming edges changes 2,867 reads and 2,975 writes. It gives a 312-byte entry live peak and 568/56-byte frames. A second stage changes 2,443 reads and one write, giving a 332-byte peak and 584/56-byte frames. The separate greedy allocation measurement gives 584/64 bytes. These experiments remain in experiments.patch; the saved production candidate contains ordinary cleanup only. The experimental suite has 90 agreeing fixtures. The final production suite has 71 fixtures, each checking 65,536 inputs before/after at O0/O2. LLVM verification passes. An early test attempt records exit 1 when it encountered an executable being replaced during compilation; a PHI-edge prototype records exit status 139 before its result PHI was moved after edge splitting. The instruction-combining experiment records exit status 134 with 'Instruction Combining did not reach a fixpoint after 1 iterations'. Every attempt remains in the raw evidence.

Final entry frames are 544 bytes with 58 live frame objects, 501 object bytes and a 96-byte capture; helper frames are 56 bytes with seven objects. Entry live peak is 280 bytes / 38 virtual registers, nonrematerializable peak 260 bytes, at slot 1478928r, machine block 11989, do.body784364.i.i.i.i, COPY opcode 19. Resident entry object inventory is 293 bytes. The live-definition inventory contains 16 PHI values, six INLINEASM results and six COPY values. Helper peak is 120 bytes at block 15 / do.body885908.i.i.i, resident object bytes eight. Detailed register origins and frame object offsets remain in live-origins.log and final-frames.log.

Input and candidate retain 278 debug types, 27 subprograms, and debug attachments on both generated functions. Canonical BTF emission remains part of full B generation after the frame bound is reached. No complete B, bsame comparison, index claim, checker load or new verdict was produced. Retained application counts come from the task's post-aframe239 census: 264/349 overall, Tracee 140/169; counts.tsv records before/after values. Twenty manifest requests still lack B.

Raw evidence and exact stage commands live at /workspaces/kprog-raw/aframe257/. evidence.tar.gz snapshots the supporting logs, diagnostic sources, scripts, tests and experiment patch. artifact-identity.json records typed artifact hashes and metadata counts. pending-jobs.json records running driver PIDs and expected output paths at the receipt time.

Exact next step: Read cut64-stages.json / cut96-stages.json and their complete frame/live outputs once, keeping the smallest rounded chain against final.bc (608 B). Restore the six saved commits in a fresh task worktree. The cut drivers select do.body784364.i.i.i.i at 64/96-byte interfaces from aframe252/narrow-project.bc, then repack, schedule, promote, and run scalar-late with cleanup. Continue from the measured smallest typed input. When every rounded chain fits 512 B, integrate its exact measured sequence into generation, generate eligible requests starting post-5VMIVk, compare bsame, claim, load each reserved changed B once, index verdicts, and land on named gains.

- cut64: driver 584387, child 584391 (reshape); expected 2026-12-06T23:19:00Z; outputs /workspaces/kprog-raw/aframe257/cut64-stages.json, /workspaces/kprog-raw/aframe257/cut64-frames.log, /workspaces/kprog-raw/aframe257/cut64-live.log
- cut96: driver 584388, child 584390 (reshape); expected 2026-12-06T23:19:00Z; outputs /workspaces/kprog-raw/aframe257/cut96-stages.json, /workspaces/kprog-raw/aframe257/cut96-frames.log, /workspaces/kprog-raw/aframe257/cut96-live.log

Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-aframe257-20261206T231617Z. The worktree was removed within its three-hour TTL.
