# xframe195: saved POP tag conversion

Tetragon post-0s9h2j is the only generated request in this step. Named-cohort counts: Tetragon 0/33 → 0/33; Tracee 0/19 → 0/19. The new candidate verdict is pending.

B at dc078f6782258c4c1ea4873b90247e293190c37b was refused at B38921 / P0x1582 after16,777,217 processed instructions, frame488+0, rounded chain512. xframe194 recorded and indexed its one first load. This session reads that result and summarizes it with vlog.py. Earlier verdicts remain: f93ad58511 at B30690 / P0x13ac after1,472,673; d3bceab95d at B39097 / P0x8b4 after16,777,217. instruction-evidence.json records the BTF POP records and native epilogue mapping.

The first refusal is in the saved R15 POP tag conversion. The observed tag is6, extracted from a packed spill. The admitted tag interval1..9 maps pointer tags1..8 to themselves and saved-scalar tag9 to0. Candidate ccfbedf228 replaces subtract/shift/mask with remainder9. Raw-byte reads, narrow and rodata cases, pointer representatives, native register values and flags keep their semantics. Fourteen focused tests pass, including all256 saved byte tags, representative selection and raw-read counts.

The candidate carries forward the predecessor fill/frame changes and retains current master changes. Its design sentence is: 逐指令 handler 内部的内存访问走普通 BPF 指针类型。verifier 用它现有的规则检查它们。 Freeze-open rows name the measured instruction evidence and focused test.

Pipeline1634129 and generation1634131 started14:20:26Z; expected finish around14:45Z. Generation uses CPUs8-19 under6GiB. The16G guest uses CPUs16-19 outside the generation limit. pipeline.sh and load.py record the exact generation, executable-object comparison, frame accounting and single-load claim/add flow. The previous completed worktree was saved/dropped; raw evidence stays on persistent storage.

Read result.md for the exact continuation and worktree TTL. Land the committed candidate only when the named requests gain; otherwise record the new measured cause and save/drop the worktree. No timing run is started.
