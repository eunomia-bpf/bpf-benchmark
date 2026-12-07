# Arm64 frontend allocation at the zero stack store

The step records the measured frontend cause and a saved candidate. No production change landed. The task worktree started at `65329f1d8d` and restored `b11e9875bc` through `c46d70c02b`, `273f097a63`, and `8b7c48f41e`. Candidate `9e6c1accb4` changes stack-write scheduling before macro expansion: the primary write and up to eight discarded-byte writes use one expansion of the existing owned-write body. It follows design.md specialization step 2. The candidate adds 15 production lines and deletes five, adds an 88-line fixture, and adds two freeze-evidence rows relative to the restored source.

## Frontend allocation

The operation at source line 51575 is native PC `0x3a10`, `str xzr, [sp, #72]`. Its expansion includes writeback and alignment handling, zero-register and tag reads, stack classification, the primary owned write, up to eight discarded-byte writes, and post-writeback handling. Its current expanded source spans 114,540 bytes across 23 physical lines; the candidate uses 84,598 bytes across 19 lines. The preceding task's column 17884 identifies a position inside that expansion, rather than a checker instruction. Source and native instruction identities accompany the measurements.

One operation added to the initializer produces 5,691 unoptimized LLVM instructions, including 3,151 result-defining instructions and 415 allocas. The bounded candidate adds 3,642 instructions, including 1,941 result-defining instructions and 245 allocas. The focused operation adds 30,614 statement/expression AST nodes before this change. Repeating the original operation 16 and 64 times produces 92,028 and 364,620 total unoptimized instructions, respectively. These are compiler measurements, without checker verdicts.

Whole-source syntax-only processing succeeds under 6291456 KiB. Before -> candidate: preprocessed bytes 479,500,568 -> 474,270,106; statement/expression nodes 117,323,787 -> 106,746,113; statement storage 3,596,755,456 -> 3,273,102,624 bytes; allocated AST storage 4,210,556,928 -> 3,841,458,176 bytes; peak RSS 5,134,608 -> 4,736,796 KiB. Syntax-only elapsed times are 56.521 and 51.690 seconds. The large AST remains resident when frontend IR generation starts, before optimizer-region can partition the IR.

## Generation and fixture results

Fresh `post-5VMIVk` at `8b7c48f41e` reports generation error after 105.0 seconds under 6291456 KiB, in frontend IR generation at source line 51614 column 24012 (`0x3a1c`, `ldr x2, [x2]`). The full source contains 6,052 known-op macro sites and 8,974 native labels.

Fresh `post-5VMIVk` at `9e6c1accb4` reports generation error after 102.7 seconds under the same bound, in frontend IR generation at source line 77816 column 85 (`0x5a0c`, `ldrh w8, [x29, #3466]`). A fixture for that load adds 2,576 unoptimized instructions, including 1,339 result-defining instructions and 128 allocas, and 26,374 statement/expression nodes. The generation diagnostics are retained separately for each source commit.

The scheduling fixture matches all write events, offset/width/value operand evaluation, unspecified-value reads, and conditional tag evaluation on 540,672 cases at O0 and again at O2. It covers offsets -32..31, widths 0..255, and stack pointers -16..16. The existing owned-write implementation is unchanged. The focused original and candidate B compare `same` with bsame.py; each retains BTF types and 1,868 bytes of BTF line records. Both frontend fixtures retain 28 composite debug types. This comparison concerns the fixture only.

Neither full attempt produced request B. There are zero full-request frame measurements, full-request bsame comparisons, index claims, guest loads, or new checker verdicts. The other 19 requests were not generated. The exact-request index scan finds zero records for the 20 named requests. Earlier verdicts keep their source commits and B.

## Counts and next step

Inherited application counts, without a census refresh: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169; total 264/349 -> 264/349.

Restore saved candidate `9e6c1accb4` in the next task worktree. Move native region partitioning before expansion of the measured known-nonstack load at source line 77816, or emit that load's statically selected branch in bounded source form while retaining pointer types, interval semantics, BTF types and line information. Generate `post-5VMIVk` within 6291456 KiB; after a complete B exists, measure every rounded call chain (at most 512 B), compare against retained B, claim and load a reserved changed B once in a 16 GiB guest, record the verdict, and land on a named gain. Continue the other 19 requests afterward.

All jobs finished. No background PIDs remain. Raw diagnostics and scripts are under `/workspaces/kprog-raw/aframe269/`; the saved worktree path is recorded in result.md. No timing, performance, paper, kernel, checker or native-loader changes were made.
