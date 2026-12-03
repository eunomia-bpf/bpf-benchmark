# arm64 Cilium packet guards loaded before comparison

This session completed the instruction-level diagnosis of the two retained refusals. The session made zero production changes and performed zero new B generations or verifier loads. The task continues with a generator change.

Source inspection: task worktree at `ee0483c7ff`. Baseline loads: `/workspaces/kprog-raw/acilreg/verdicts6/`, generator parent `60002b8890cffc74872e99031a23b27457820618` plus the one-line pointer-comparison change subsequently landed as `ab681a116d`. Verification-tool revision used by these retained loads: `7af777daa2130dff6b77289e410a0e3e1cdbb473`.

| Application or request | Before | After this session | Refusal | Processed instructions |
|---|---|---|---|---:|
| Cilium, retained application run | 25/27 accepted | 25/27 retained; zero new loads | | |
| post-JtM20y | refused | retained refusal | B1119, R1 offset is outside of the packet | 1941 |
| post-p6yvsV | refused | retained refusal | B232, R1 offset is outside of the packet | 212 |

## post-JtM20y

B1119 is the 16-bit packet read at offset 12 with R1=pkt(r=0). Its DWARF location is generated C line 441. Rendering the historical generator in memory against the retained proof object reproduces line 441 exactly as native P `0x1a4: ldrh w27, [x8, #12]`.

P loads len/data_len at 0x108, loads data into x8 at 0x114, subtracts lengths at 0x124, compares headlen to the configuration byte at 0x128, and branches on unsigned >= at 0x12c to the read at 0x1a4. The retained verifier state has the configuration byte fixed to 14 at B511/B517 and the successful headlen comparison at B523/B524. The native guard therefore covers the two-byte read ending at 14.

The existing headlen matcher started at native 0x108 returns without a guard at 0x10c (`and w8, w8, #0xfffffffb`), an independent operation. The remaining shape also differs from its recognized patterns: data is loaded before the guard, a protocol store at 0x110 lies in the prefix, and the comparison uses a register holding the configuration byte rather than an immediate. These are generator pattern gaps; this diagnosis does not establish a P-side defect.

## post-p6yvsV

B232 is the byte read at offset 14 with R1=pkt(r=0). Its DWARF location is generated C line 179, reproduced exactly as native P `0xb0: ldrb w24, [x8, #14]`.

After the helper at 0x90, P reloads len/data_len at 0x98 and data at 0x9c, computes headlen at 0xa0, and compares it to 15 at 0xa4. The unsigned > branch at 0xa8 goes to the two-byte read at 0xc0. Its fallthrough reaches the != branch at 0xac; only equality with 15 reaches the one-byte read at 0xb0. Both native access widths are bounded on their respective paths. B226/B227 retain the scalar predicates, while the packet pointer has no associated range.

The existing matcher started at 0x98 returns without a guard on the unsupported `b.hi` at 0xa8, with comparison=15. It also expects the data load after the guard. This diagnosis does not establish a P-side defect.

`evidence.tar.gz` contains the two original compressed verifier logs and verdict records, short register-state and P excerpts, exact B/C mappings, artifact digests, and the diagnosis script/output. Raw files remain at `/workspaces/kprog-raw/acilpkt/`. The script reads historical source into memory and creates no private generator source copy. The task worktree was dropped after the diagnosis; no production commit was landed.

Next: follow `result.md` to carry these existing native guards into B while preserving their predicates, target edges, pointer identity and read widths, then generate and load the two requests once and compare the named-program verdicts.
