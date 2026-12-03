# Arm64 Tracee exploration-limit investigation

Task: atrlimit, continued as atrlimit2. Source base: `ffbb5e90d4e54ed7c13395bc8c5909494592c578`.
Verification-tool commit: `90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`.
Raw records: `/workspaces/kprog-raw/atrlimit/`.

## Per-program results

The retained baseline records five refusals at 16,777,217 processed instructions.
The targeted Tracee count is 0/5 accepted before this task. The final candidate
has 0/2 accepted among newly loaded B and three generation failures. The
retained application census in
`kprog/results/verify-baseline-arm64-20261202/head/groups.md` reports Tracee
62/154. This task archives its candidate and commits these records.

| Program | Baseline processed | gen3 / second load | gen4 / third load |
|---|---:|---|---|
| uprobe_mem_dump_trigger | 16,777,217 | refused: map range; 15,923 processed | refused: exploration limit; 16,777,217 processed |
| trace_ret_vfs_write_tail | 16,777,217 | generation out of memory (214.2 s) | generation blocker retained |
| trace_ret_kernel_write_tail | 16,777,217 | generation out of memory (221.5 s) | generation blocker retained |
| lkm_seeker_new_mod_only_tail | 16,777,217 | refused: exploration limit; 16,777,217 processed | refused: exploration limit; 16,777,217 processed |
| trace_ret_vfs_writev_tail | 16,777,217 | generation out of memory (250.6 s) | generation blocker retained |

The predecessor's gen2 / first load of `uprobe_mem_dump_trigger` records a
map-range refusal after 10,508 processed instructions. Every phase retains
its own JSON, full compressed checker log, generation identity and B hash.

## Candidate and instruction evidence

The candidate expresses adjacent CMP/branch pairs as their equivalent signed
or unsigned comparison and preserves NZCV updates. A 32-bit LSR/CMP/branch
sequence also expresses the equivalent original-operand bound when no alternate
edge enters the CMP or its branch. The final candidate uses the
existing identity primitive to retain that operand through compilation.
The final patch contains 44 added and 8 removed production lines and is archived.

For `uprobe_mem_dump_trigger`, native 0x504--0x50c shifts the offset by 8
and compares with 124; the equivalent original bound is 32000. The final B
compares the same offset directly at B3867, B3947 and B4027. The third checker
load reaches its exploration limit at B3670, mapped to generated C line 1066
and native 0x4e0 (`ldrb w9, [x23, w8, uxtw]`). This is the copy tail following
native tests at 0x4d4--0x4dc.

For `lkm_seeker_new_mod_only_tail`, generated C lines 1279--1293 map B1257--1280
to native 0x63c--0x650: load/store, increment by 8, compare and backedge.
The third load reaches its limit at B1321 in the copy tail, with R9=3840 and
the length in [3840,3847]. The B1263 loop condition compares the incremented
32-bit index with the length. The instruction mappings are retained in
`lkm-native-loop.txt` and `uprobe-native-path.txt`.

## Checks and remaining work

The comparison/NZCV check passed 4,840 cases. Adjacent-branch generation passed
24 cases, shifted-bound incoming-edge generation passed four cases, and
shifted unsigned-comparison equivalence passed 34,980 cases. Diff checks passed.
The two new phases used the same stock checker and loader on spark-9773.
The third transfer checked hashes for existing P, metadata and verification tools.

The inherited large-program compiler reached 6,010,408 KiB RSS; its task-owned
processes were stopped. The next generation used one worker with a
4,026,531,840-byte per-process address-space bound to stay within this task's
4 GiB allowance. All three large programs report `LLVM ERROR: out of memory`.
Their new checker verdicts and a P-side classification remain open.

Next work is generation of those three B within an adequate memory allocation
and investigation of the two retained copy-loop/state-limit diagnostics.
The candidate has zero newly accepted programs and was saved by `wt.sh drop atrlimit`.

## Continuation6 retained-result diagnosis

[The continuation6 receipt](../atrlimit6/README.md) identifies continuation5's
retained gen-v7 result: post-1Pr8DN accepted after 9,471,587 processed
instructions; post-tEHD9B refused at B1363 after 16,777,217. Its native
copy-loop component has six instructions, distinct from the acyclic copy
remainder at the refusal mapping. The receipt records exact B and tool
identities and the next fresh-generation step. This continuation ran no loads.
