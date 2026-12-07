# xframe194: native single-chunk fill interval

Request: Tetragon post-0s9h2j, generic_retkprobe_filter_arg. Named-cohort counts remain Tetragon 0/33 → 0/33 and Tracee 0/19 → 0/19; candidate verdict pending. Only post-0s9h2j is generated in this step.

## Retained first-load result

B at f93ad5851194abc913362100495610f3c5275bac was refused at B30690 / native P0x13ac after 1,472,673 processed instructions, frame480+0. The first load is indexed by xframe193. This task reads that completed result and performs zero additional loads of that B. The previous B at d3bceab95d was refused at B39097 / P0x8b4 after16,777,217 processed instructions.

At B30690, the zero-byte store uses a position interval0..8,388,607 from the numeric iterator. The destination is a16,384-byte map value with base offset1 and a variable offset1..254, producing maximum offset8,388,862. The native fill count in the retained spills is2..255. The outer chunk loop subtracts its evolving base from that count; the resulting iterator bound reaches the generic8,388,608-byte chunk size. instruction-evidence.json preserves the mapping and intervals. BTF source line6662 maps to the P0x13ac memset call in candidate-native-source-mapping.json; the retained proof object's relocation at0x13ad names memset.

The heaviest cycle heads observed in the retained first-load log are B1745 (5 visits; source ALU_IMM RSI,+144) and B30676 / P0x13ac (2 visits, with latches30695 and30698). These are observed log visits. No full-state diagnostic was started. cycle-heads.json records every observed cycle and its source line.

## Production candidate

dc078f6782258c4c1ea4873b90247e293190c37b Preserve native count intervals in single-chunk byte fills.

The candidate reapplies the unlanded predecessor changes from3e64886da9 and f93ad58511 on master22909ea5a5, retaining the later indexed-map-load code. For a native fill count at most8,388,608, the count directly bounds one numeric iterator. Larger counts use the existing exact ordered chunks. Byte values, native64-bit counts, write order, flags and clobbers retain their semantics.

Design sentence: 逐指令 handler 内部的内存访问走普通 BPF 指针类型。verifier 用它现有的规则检查它们。

Focused host validation: fill-order/count/byte test passes lengths0..4096 and four chunk-boundary lengths in native and bytecode macro configurations. Twelve copy-count tests pass. Freeze-open rows name the retained evidence. Production changes remain unlanded pending a named gain.

## Running step and continuation

Pipeline PID1611814; generation PID1611817. Started2026-12-07T13:49:50Z, expected generation and first-load outputs around14:10Z. Generation runs on CPUs8-19 under6GiB; the16G guest is outside that limit on CPUs16-19. No timing run is started.

Worktree: /var/tmp/kprog-worktrees/kprog-xframe194, created13:47Z; TTL deadline16:47Z. The predecessor worktree was saved and dropped after its pipeline completed. Raw outputs: /workspaces/kprog-raw/xframe194/. Scratch: /var/tmp/kprog-tmp/xframe194/. Drivers and persistent-diagnostic hook are retained here.

Exact next step: after PID1611814 exits, read generation.exit and load.exit/load.json once. The driver compares against the retained f93ad58511 B with bsame.py by its printed word, records rounded chains above512B without a load, and uses the shared claim protocol. A reserved1 permits one first changed-B load; retained0 and busy3 stop without a load. On an actual load it records the verdict with vindex add and writes verdict-summary.log using vlog.py. Read that summary without repeating a claim or load. On a named acceptance, land with wt.sh land xframe194 and update the receipt; on refusal, record its first instruction/P mapping and processed count, save/drop the worktree, and target the newly measured interval. Remove scratch after the completed step; keep raw evidence.
