# arm64 Cilium headlen continuation

Production commit a40db11d28 (pre-land 10daa4c1bf) carries paired len/data_len and packet-data provenance across native control flow. The lower bound is intersected at joins and erased by register clobbers, calls, packet-shape stores and atomic writes. Recognized headlen guards retain their existing branch rendering. This follows kprog/docs/design.md step 2: specialize the faithful interpreter to P, compile B, and give B to the stock verifier.

| Application or request | Retained predecessor acilpkt4 | Initial candidate | Final candidate |
|---|---|---|---|
| Cilium named requests | 1/2 accepted | 2/2 accepted | 2/2 accepted |
| post-JtM20y | accepted; processed 6740; stack 248 | accepted; processed 6740; stack 248 | accepted; processed 6740; stack 248 |
| post-p6yvsV | refused B2640; packet offset; processed 2439; stack 96 | accepted; processed 5135; stack 96 | accepted; processed 5135; stack 96 |
| Cilium full application | retained coordinator census 25/27 | targeted requests only | coordinator census pending |

P 0x98 loads len/data_len, 0x9c loads data, and 0xa0 computes headlen in w9. The taken branch at 0xa8 establishes headlen >=16. The path through 0xc0/0xc8 reaches 0x278 without changing headlen or data. The fallthrough of 0x27c gives headlen <=17, and the fallthrough of 0x284 excludes 16, so the byte load at 0x288 has 17 bytes available. The generator now represents that bound in B, including the subsequent comparisons in the same native branch family.

Both candidates were generated from worktree parent 56899a5db59f3ddeac148ad62b9465c6124f46a5, each request loaded once per candidate in a two-vCPU, 2 GiB KVM guest on spark-9773. The final source adds conservative atomic-write invalidation to the initial candidate. Each candidate keeps its own generation metadata, B, verdicts and guest log in evidence.tar.gz. Verification-tool revision is 7af777daa2130dff6b77289e410a0e3e1cdbb473. Guest kernel is 7.0.0-rc2+; its kernel-module and native-link digests are in the guest receipts.

Focused provenance checks show bound18 at P 0x27c and bound17 at P 0x284. Replacing P 0xc0 in analysis inputs with a headlen-register clobber, data-register clobber, SKB-length store or atomic write removes both continuation guards. These checks analyze instruction records; the retained native input objects remain unchanged. Python compilation and git diff --check passed. Production delta is +87/-1 in one generator file. Raw output remains under /workspaces/kprog-raw/acilpkt5/. No timing run was performed.

Next: the coordinator runs its per-program census at the landed master to determine the full application count. This named packet-bound problem has both requests accepted and no accepted request lost. No infrastructure blocker occurred.
