# arm64 Cilium guard fusion and packet-range continuation

One candidate was generated per request from parent e32478ccfc636407a288294ed0fb049185f32852 plus candidate.patch. Both candidates were loaded once in a KVM guest on spark-9773, using verification-tool revision 7af777daa2130dff6b77289e410a0e3e1cdbb473.

| Application or request | Before | Candidate |
|---|---|---|
| Cilium named requests | 1/2 accepted | 1/2 accepted |
| post-JtM20y | accepted, processed 6740, stack 248 | accepted, processed 6740, stack 248 |
| post-p6yvsV | refused B159, map-value range, processed 144, stack 88 | refused B2640, packet offset, processed 2439, stack 96 |
| Cilium full application | predecessor retained census 25/27 | coordinator census owns application counts; this step ran only two requests |

The +3/-1 candidate preserves recognized packet guards during CMP/branch rendering. render-check.log records that all five recognized branches emit their existing guards. B2640 maps to P 0x288: its scalar branches establish headlen=17 while its packet pointer retains only range 16. diagnosis.md and refusal-mapping.txt record the native path and the stock verifier register state.

The candidate is saved and the worktree dropped; no production change lands because the accepted count stayed 1/2. evidence.tar.gz preserves generated B, generation identity, verdicts and the guest receipt. Raw artifacts remain in /workspaces/kprog-raw/acilpkt4/. result.md names the next generator change and exact starting files. No timing run was performed. No infrastructure blocker occurred.
