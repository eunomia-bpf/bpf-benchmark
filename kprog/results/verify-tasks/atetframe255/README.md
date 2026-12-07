atetframe255: complete capture coverage and restore-state separation

The retained post-JJoagQ B at 1c62a4d15be89f6698fd9c7eccfff4d1d74d10ca remains refused at 16,777,217 processed instructions, stack 384 bytes, terminal B7878 / P0x190c. Verification source: c65d03ba6587a59916d4e33853e8757c12664b10. B SHA256: 894c43c49c3e6f56bdebca929693363658ae3f40ebb0f5cb6ab859019f651be1. Earlier verdicts remain attached to their own B and source commits.

The existing atetframe253 archive was extracted once. Coverage is complete: 16,777,217 visits, first sequence 0, last sequence 16,777,216, zero sequence gaps, and all six trace overrun/drop counters zero. The actual guest completion line is `# DIAGNOSTIC_STATUS:0`; the previous parser expected an unprefixed line. The original identity file and its false status/coverage fields remain in the archive. This receipt derives coverage directly from the completion line, counters and trace statistics. No capture was repeated.

| Native region | fc544ce3c9 visits | 1c62a4d15b visits |
| --- | ---: | ---: |
| P0x1900, map lookup | 2,114,819 | 3,575,883 |
| P0x1918, restore X20/X19 | 1,918,653 | 3,563,308 |
| P0x190c, map lookup | not recorded in the predecessor comparison | 3,548,804 |
| P0x1928, frame release | 2,421,720 | 560 |

The first three rows are this B's largest regions. The fc544ce3c9 B had 177 complete states at B40281 and 441 at B40605; its distinct instruction indices stay with that B.

This B's rotating tail contains 943 complete states at B8006 / P0x1910 and the same 943 separating signatures at B8078 / P0x1918. Exactly three fields vary: fp-192 has six constants (0 through 5), fp-232 has two scalar interval forms (0..7 and 0..65535), and fp-312 has 79 scalar interval forms, including 3192..3199, 3200..3207 and 3208..3215. Removing those three fields leaves one signature at each checkpoint. Thus the 943 signatures remain distinct through the first restore. These are rotating-tail state counts; the instruction visits cover the complete diagnostic.

The earlier standalone-state parser saw only R1=6 at B8168 (1,885 records) and R3=6 at B8194 (1,099 records). Complete `from ... to ...` records expose the three spill fields above. Per-instruction comments inside the restore have a single distinct local signature. These record forms describe different scopes.

Backward control-flow traversal to B8006, stopping at direct writes overlapping fp-312, reaches B14678, B14690, B27784 and B49163. The first two store the numeric-iterator stack pointer; B27784 and B49163 store R1 in the P0xbdc comparison region. Their direct R1 input candidates include the W2 load at P0xbc0 (B27738/B49117), its zero alternatives, and X1+4 paths at P0x4c4/P0x9f4. Path feasibility, indirect aliases and native value ownership remain to be established before changing the value's lifetime. Source locations and instruction fields are in instruction-evidence.json. This identifies the measured state-separation problem; it does not establish that dropping a native value is semantically permitted.

Production changes/commits: zero. The task worktree restored the saved 1c62a4d15b dependencies on current master for source inspection, then wt.sh drop saved them under /workspaces/kprog-raw/worktrees-saved/kprog-atetframe255-20261207T033148Z and removed the worktree. No candidate was selected. Generation, bsame comparisons, claims, new ordinary loads and diagnostic loads: zero each. The retained ordinary log was summarized once with vlog.py. No timing or paper changes.

Local validation: exact retained B hash and source-map identity; count sum and instruction range; complete sequence and zero loss; strict completion-line parser examples including rejection of a printed trap command; distinct-signature projection equality across both checkpoints; direct instruction/control-flow inspection. analyze.py and trace_slot.py reproduce the measured analysis from the retained files. Raw archive extraction and additional state/definition records live in /workspaces/kprog-raw/atetframe255/.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Full application totals remain with the coordinator census.

Services: predecessor transfer PID 1003039 and collector PID 1006982 were already absent. This session started no background service and leaves no running job or task worktree.

Exact next step: Resolve the native scalar/pointer alternatives reaching r1 at B27784 and B49163 (P0xbc0 W2 load, plus P0x4c4/P0x9f4 X1+4 paths), establish the source value lifetime through P0x1900/P0x190c and the P0x1918 restores, then implement the resulting semantics-preserving lowering change in a fresh current-master task worktree with the 1c62a4d15b dependencies. Generate only post-JJoagQ, compare executable B with bsame, claim/load/add a changed B once in a 16 GiB guest, and land only a named gain.

Remaining work: source ownership/lifetime proof and the resulting production change, generation, comparison and first verdict. No external/runtime blocker. This step ends with the measured instruction evidence recorded, as allowed by the task's completion condition.
