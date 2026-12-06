# arm64 Tracee frontend expansion

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.

The saved typed-register-pair chain is restored on current master in the task worktree. Direct instructions with no SP write use the canonical GPR width/payload/tag behavior, and memory operands without native writeback retain SP. The frontend emits IR at O0 with optnone disabled before the existing simplifycfg/default O2 stage. This implements kprog/docs/design.md per-program specialization item 2.

Candidate commits, all unlanded:

- 913762a97e89f184022ff837fb8379bc006586df Preserve typed register pairs across arm64 copy lowering
- fd0021e12b0473d2a83dd6a824404b1857273336 Materialize arm64 register pairs before reconstruction
- fee5db95f9f70f18c593c64446b287b6b1f0b658 Avoid expanding inert SP release bodies in direct arm64 instructions
- c47950acaef60b456737787d199853b01f6b0ef7 Specialize direct arm64 register writes with no SP operands
- bb7c1e8d45293ea6c4719dbbf0fd513c653a62e3 Point arm64 frontend evidence at its retained phase records
- ea1e73225035595972111fe13a21c99343fe2cb5 Specialize SP-based direct accesses without native writeback
- 330214eed800fc33350211262b3270c49ada8e52 Emit arm64 frontend IR without optimized-codegen expansion

Measured stages (6 GiB virtual-memory limit per process):

| Stage | Result | Seconds | Peak RSS KiB |
| --- | --- | ---: | ---: |
| Saved-chain preprocessing | complete, 375416950 bytes | 16.29 | 792276 |
| Saved-chain O2 emission | exit -6, memory exhaustion, no IR | 61.72 | 5938384 |
| Release-only preprocessing | complete, 261994594 bytes | 13.15 | 632920 |
| Release-only O2 emission | memory exhaustion, no IR | 62.14 | 5714908 |
| GPR-specialized O2 emission | memory exhaustion, no IR | 67.93 | 5685680 |
| GPR-specialized syntax-only parsing | complete | 34.31 | 3374448 |
| GPR-specialized O0 IR emission diagnostic | complete, 6210673 instructions, 5 functions, no optnone | 54.18 | 5291636 |
| Final O0 IR emission | complete, 6210289 instructions, 97585348 byte module | 54.34 | 5276684 |

Final expanded source: 242005768 bytes, 3077462 semicolons, 3949 specialized direct instructions. The baseline expansion attributes 84654262 bytes to LDR and 28159753 bytes to STP. Native 0x5360 expands to 398133 bytes and 5434 semicolons; 0x2850, 0x2ac0 and 0x2d00 each expand to 391254 bytes. The retained per-instruction JSON records the full measured list. The expansion includes inactive SP release bodies and compile-time register-selection branches. The O0 experiment isolates the additional memory in IR emission from syntax-only parsing. No assertion is made about a bytecode frame before generation finishes.

Validation: 11 native CFG cases, 1980 materialized/raw reconstruction cases, 7680 actual-header scalar/pointer writer comparisons, 3 non-SP/call selection cases and 4 native SP-base addressing cases pass. The 7680-case driver is included; compile it with the chosen worktree on the include path and its vendor/libbpf src/include/uapi directories.

Retained B at de4b93ea1d stays refused at B36012, processed 16777217, caller/helper frames 464+40 bytes. Those frames round to 480+64=544 bytes. New bytecode objects: none at this snapshot. New bsame comparisons, vindex claims and loads: zero. The SP-read O2 generation was stopped before bytecode emission to use the successful measured O0 mode; its PIDs and reason are retained.

Counts before -> after (carried forward, no census refresh): bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; named request 0/1 -> 0/1.

Pending final generation: shell PID 641308, monitor PID 642717. Output /workspaces/kprog-raw/aframe261/final.rc, final-gen/<request>/gen.json and stage-profile.json. The final generation uses source 330214eed8 and that commit's kprog/verify. The frontend stage has completed; the simplifycfg/default O2 process is running. Expected output around 2026-12-06 23:40 UTC is an estimate for continuation scheduling. The feature worktree remains /var/tmp/kprog-worktrees/kprog-aframe261; keep it within its original three-hour TTL. All compiler intermediates are under /var/tmp/kprog-tmp/aframe261; raw stage logs remain on /workspaces.

Exact next step: read final.rc and stage-profile.json without regenerating. If generation succeeds, run frame-report.py on the monitor's final-ordered.mir, requiring every 32-byte-rounded call chain to fit 512 bytes; inspect any unresolved machine calls. Update stage.py/load.py to use final-gen (already prepared), run stage.py once for bsame and vindex claim, and stop before any load on same B, retained (0), or busy (3). For reserved (1), start server.py on port 20261 and dispatch load.py through a fresh aframe261 relay request, using one 16 GiB Spark guest. Collect with stage.py, summarize with vlog.py, add the verdict and land only a named gain. For a generation error or frame excess, record its measured instruction/stage evidence and save/drop the candidate. If the worktree is gone, restore the seven listed candidate commits in order before the next changed generation. No unchanged B is reloaded.
