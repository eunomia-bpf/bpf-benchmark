# x86 range identity continuation

The anchored candidate completed generation for all 17 named requests at source commit 6dc3a8a3bf06ca00d1fb398c3b55dfda6082f64c. Canonical comparison retained seven verdicts and selected ten changed B for one load each. Generation and checking both exited 0; checking finished at 2026-12-03 16:29Z. Verification-tool commit: 2bd897813666ac8b475ef08c9d874681cc8c03e8.

| Application | Before this batch | After this batch | Accepted losses |
|---|---:|---:|---:|
| Tracee | 1/15 | 1/15 | 0 |
| Tetragon | 0/2 | 0/2 | 0 |

These counts describe the named cohort. The earlier landed range-identity step raised Tracee from 0/15 to 1/15. This batch retains post-q9evfW as accepted after canonical comparison. Its retained log reports 948196 processed instructions.

The candidate contains 75d558523d (Preserve bounded scalar lanes through x86 range merges; production +88/-22) and 6dc3a8a3bf (Keep scalar lane shifts within their existing stack branch; production +1/-0). Neither commit is on master. The batch has no new named acceptance. At 18:17:13Z the worktree reaper saved both commits and removed kprog-xrange9. The saved patches are under /workspaces/kprog-raw/worktrees-saved/kprog-xrange9-20261203T181713Z/. This receipt adds records only.

## Refusals and instruction evidence

programs.tsv records each verdict, refusing B index, processed count, first-load or retention action, and exact retained-record chain. vlog-summary.tsv preserves the tool output. For the two Tetragon logs, vlog.py returns the initial register line; programs.tsv uses the actual final refusal at B558332, "BPF program is too large. Processed 16777217 insn".

- post-FThtYp, post-2m5FnS and post-rgPk8n: the bounded-copy range representation reaches the processing limit, at B626614, B415353 and B528462 respectively. All report 16777217 processed instructions. The corresponding native byte stores are P0x9511, P0x707a and P0x7d54. Continue copy-loop representation with the existing copy-loop owner.
- post-fg2gAp and post-vGBOlO: the retained scalar-lane candidate reaches the same processing limit at B558332. The original native comparison is P0x47b6; the earlier length guards are P0x46f0..0x46f9 and P0x4716..0x471f. These remain B-side loop-representation work.
- post-ByqAD8: unchanged B retains B170487, "R9 pointer arithmetic with <<= operator prohibited", after 28552 instructions. The state loads R9 as the bufs map pointer at B170479 and shifts it by three at B170487. Debug information associates the latter with P0x130c XOR ECX,ECX, before the native byte-copy read at P0x131b. The native operation does not shift that pointer. The current scalar-lane barrier does not change this B. This is a B-side representation refusal.
- post-BGAWas, post-ZnDwkv and post-ymB6y0: retain the P-side signed negative-length paths documented in ../xrange7/causes.md. The native calls are P0xf8c, P0x146c and P0x1111. Current B indices are B121279, B109195 and B68541.
- post-GZE1UT, post-Gx7hFK, post-ei9IjK, post-fQC7PG, post-i1uoaS and post-y674rb: current B124344 retains the memory-range refusal after 428858 processed instructions. ../xrange7/gze-evidence.md distinguishes the first abstract byte path from the separately documented native overread. Native source-read instruction evidence is P0x1ca2 and P0x1e39.
- post-8wjan3: unchanged B150631 retains the memory-range refusal after 392184 processed instructions. post-8wjan3.cause.md and post-8wjan3.P.txt preserve the source-level cause and distinguish it from the first abstract byte path.

P-equivalence.tsv confirms all 17 frozen proof objects are byte-identical to the predecessor objects. The ten P-side cases above remain declined.

Raw output: /workspaces/kprog-raw/xrange8/xrange9/anchored/. raw-artifacts.sha256 binds the 17 generated object sets and resolved verifier logs. The ten new compressed verifier logs and all 17 verdict records accompany this receipt. comparison.tsv contains every canonical comparison. The inherited scalar-lanes-check.txt records 163 scalar lane, pointer isolation and invalidation checks.
