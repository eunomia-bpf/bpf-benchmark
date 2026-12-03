# Tetragon native scan-length diagnosis

Session: xfacomplex3, 2026-12-03. This step diagnoses candidate 10 using its retained P, B and verifier logs. It performs no generation or load.
The saved candidate was applied in the task worktree at 3e3d6975e4 and then dropped. Production changes: 0 lines.

Verification implementation used by the retained loads: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
Generator base of those loads: 694de620c9bb314224566dbc63c79e61fa249477 plus the saved candidate10.patch in /workspaces/kprog-raw/xfacomplex/.
The instruction evidence was extracted directly from gen10/*/trusted_x86.proof.o, the proof objects belonging to the retained B. Both are byte-identical to the predecessor's parsed proof objects.

| Request | Before this step | After this step | B refusal | Processed instructions | Last retained scan position |
|---|---|---|---|---|---|
| post-0s9h2j | refused | refused; retained result | 7658: sequence of 65537 jumps | 5912942 | 13097 |
| post-5K7kE9 | refused | refused; retained result | 7869: sequence of 65537 jumps | 6159849 | 13095 |

Tetragon named targets: 0/2 accepted before, 0/2 after. The retained application baseline has 35 accepted requests; this session supplies no new full-application count. Other applications: no loads or new counts.

## Native instruction cause

For post-0s9h2j, call context (794, 2615):

- PC 0x160 loads a map-data offset, 0x168 masks that offset to 0x7ff, and 0x16d/0x171 form the data pointer. This bounds the offset, not the length stored in the data.
- PC 0x315 sets EDX=8 before call 0x31a. PC 0x9c7 sign-extends that offset, then 0x9ca loads EDX from DWORD [RSI+RCX-4]. This replaces the argument with a mutable 32-bit length. The intervening branches dispatch on a separate field; none bounds EDX before call 0xa37.
- PC 0x168b copies EDX to EBP. RCX starts at zero at 0x16cb; the scan increments it at 0x16cf, compares it to RBP at 0x16d5, and exits on equality at 0x16d8. The inner comparison can return to this increment on each mismatch.
- The separate 100-iteration bound at 0x174d controls RBX, the enclosing candidate loop. The 0x62 comparisons control RSI, the inner matching position. Neither bounds the RCX scan by a small constant.

For post-5K7kE9, call context (882, 2707), the corresponding length load is 0xa26, call 0xa93, EBP copy 0x16e7, RCX initialization 0x1727, increment 0x172b, length compare 0x1731, and equality exit 0x1734. Its separate candidate and matching bounds are 0x17a9 and 0x1762/0x177b.

At the retained refusing path, B's length register R6 has upper bound 0xffffffff in both programs. B's scan register R1 reaches 13097 and 13095 respectively. This matches P's mutable 32-bit length and increment/equality loop. The missing small iteration bound is present on the P side: there is no such bound on this native path for the generator to propagate. This diagnosis does not claim that all B control-flow overhead is minimal or that a different faithful representation must be refused.

Raw evidence: /workspaces/kprog-raw/xfacomplex/xfacomplex3/native-length-evidence.json, produced by diagnose.py in the same directory. It records native instructions, P/B/log SHA-256, call contexts, verifier tails and the exact verification implementation commit. Source logs remain under /workspaces/kprog-raw/xfacomplex/verdicts10/.

## Disposition and next step

P-side range boundary recorded for both requests. P remains frozen. The stock checker refusal remains recorded. No production change landed.

Coordinator next step: close this scan-length diagnosis and retain both refusals in the census. If a later task pursues a different faithful control-flow representation, start from candidate10.patch, this native-length-evidence.json, refusal-locations10.json and native-loops.json under /workspaces/kprog-raw/xfacomplex/. A bound on loaded EDX cannot be inferred from the masked map-data offset or the other two loop bounds.
