# arm64 immutable table-value continuation

Tracee named cohort: accepted 0/7, refused 7/7 before; accepted 0/7, refused 7/7 after this session. Candidate generation is running and has no new verdicts.

The predecessor output is /workspaces/kprog-raw/asubptr8/round1/. Its records compare source f6567e5a87 bytecode with the retained f69b004af7 bytecode using bsame.py. Six changed bytecode artifacts received their first loads; post-XNsb6b reused the shared indexed verdict. retained.json preserves request, source and verification commits, contexts, bytecode paths, comparison, load mode, logs and refusing instruction evidence. This session performs zero loads.

| Request | Previous verdict | Current retained verdict | First refusal |
|---|---|---|---|
| post-5BycZy | refused | refused | B12225: 8-byte read, map value size 200, offset 200 |
| post-7Qnv2s | refused | refused | B12225: 8-byte read, map value size 200, offset 200 |
| post-Fa3tiZ | refused | refused | B12225: 8-byte read, map value size 200, offset 200 |
| post-NgKbN3 | refused | refused | B12225: 8-byte read, map value size 200, offset 200 |
| post-XNsb6b | refused | refused | B12225: 8-byte read, map value size 200, offset 200 |
| post-hy9rXv | refused | refused | B12225: 8-byte read, map value size 200, offset 200 |
| post-zxouP5 | refused | refused | B14120: 8-byte read, map value size 200, offset 200 |

The native trace_ret_dup3 sequence at +0x1dbc loads the immutable table using the type selector, then +0x1dcc computes its one-hot mask and +0x1dd0..+0x1dd8 selects the argument-slot address or its loaded pointer. The retained refusing path has selector 6, copy size 110, and task_info_map+152; B12225 reads at +200. post-zxouP5 reaches the analogous read at B14120. These records do not classify the native source as semantically refused.

Candidate 6e4bebe824 emits exact little-endian arm64 immutable-table bytes as constants in the existing finite load cases. It retains the existing fallback reads, case control flow and value barrier. Production delta: 3 lines inserted, 1 removed in kprog/verifier_shaping.py. The commit follows the design sentence requiring a faithful translator without additional checks. The candidate remains unlanded pending bytecode comparison and first verdicts.

checks.txt records a compiled helper comparison for all 100 in-range combinations of offsets and widths 1 through 8, including fallback widths. The x86 emitted helper matches its entry baseline exactly. No repository tests or configuration were added.

Raw output: /workspaces/kprog-raw/asubptr9/. The predecessor transfer server PID 648027 is preserved. The session starts no transfer server or guest load.
