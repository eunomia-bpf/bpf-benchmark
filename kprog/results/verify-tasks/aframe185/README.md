Arm64 retained-program processing-limit evidence

Completed one first logging-only diagnostic capture of Tracee post-HZ4h1r B at aa16b20cc85dd01d59865685080d5d5ba25441ab, with the original standard checker, map context and loader in a 16 GiB KVM guest on spark1. Source and verification source are that same commit. Named accepted counts remain 0/1 -> 0/1; application-wide totals remain with the coordinator census. There are zero production changes, generation runs, ordinary verdict loads or new verdict-index observations. The clean task worktree was saved and dropped.

The retained refusal is B22095, 16777217 processed instructions and a 480-byte frame. The diagnostic independently captures that terminal record at B22095, with max_states_per_insn 82, total_states 1396980 and peak_states 34992. The 1073741823-byte rotating buffer contains 516945 instruction visits across 14762 instruction indices. The analyzer scans all allocated bytes, including bytes following NULs. Its snapshots describe the captured buffer rather than every chronological state. The original indexed verdict remains attached to its original B.

The image, native-link loader, verification script, checker utility and input archive hashes match the original aframe180-006 run; all 10 input member hashes were checked. identity-comparison.json records the five comparisons. The source reconstruction matches all 4848 nonzero BTF source records: 4758 generated-C records and 90 records checked against historical headers. The 170 line-zero records remain unmapped.

P0x133c maps to B8123, with 20 captured snapshots and 10 classes after reference-identifier normalization. Sixteen fields vary. Five have a direct read before full definition on the retained B CFG; eleven do not. Projecting away the latter eleven leaves 10 classes. This is diagnostic projection, not a changed-B measurement. Direct frame accesses alone do not prove the absence of indirect reads.

| Varying field | Forms | Representative first direct read | Generated native region |
| --- | ---: | --- | --- |
| fp-16 | 3 | B8648 | P0x1534, ldr x9, [sp, #40] |
| fp-312 | 3 | B8599 | P0x1514, conditional branch |
| fp-320 | 6 | B8593 | P0x1510, str x8, [x20, #128] |
| fp-376 | 2 | B11264 | P0x1ae8, ldr x8, [x13] |
| fp-192 | 3 | B9612 | counted-copy region after P0x17ec |

The fp-320 samples include a bufs map-value representative and scalar zero. fp-16 includes wide scalar intervals. These are live read sites, not permission to normalize their contents. Native slot 6 is native word -240 relative to entry SP. Its first native read from P0x133c is P0x1508, ldr x29, [sp, #48]; the native input hash matches the earlier lifetime analysis. A snapshot boundary B8567 in that region has 28 records and one normalized class. No snapshot at a BTF record for P0x166c/P0x17ec/P0x1ae8/P0x1bc8 is present in the selected windows; their exact generated ranges and direct frame-access lists remain in instruction-evidence.json.

B22095 (w2 = 1) is inside bpf_for at generated line 47246, corresponding to the counted-copy loop P0x3844-P0x3860. The preceding generated native-region comment P0x3840 describes sub w15, w13, #1; it is not an exact assignment of B22095 to that native instruction. The busiest captured records B25975-B25979 each have 310 visits around native regions P0x4e10/P0x4e28. The stopping site and visit counts do not establish a sole contributor to the processing limit.

No semantics-preserving production transformation is established by these mappings alone. The next step is to relate the five directly read fields to native and auxiliary lifetimes, preserving the live bufs representative, interval information and helper effects, before generation of a candidate. result.md gives the exact continuation. Every job completed, the transfer server stopped, and the compressed full buffer remains in /workspaces/kprog-raw/aframe185/diagnostic/full-state.log.gz beside the uploaded archive. This receipt completes the measured-cause endpoint without claiming an acceptance.
