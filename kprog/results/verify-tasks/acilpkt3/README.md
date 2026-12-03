# arm64 Cilium preloaded packet guard

Landed production commit: 2bc8da847927b5f8f30b016ba40145f1b8386309, preserving preloaded packet pointers at native length guards. Production delta: one file, 46 added and 11 removed lines. The restored generator has exactly the source digest recorded for the previously generated and loaded acilpkt2 candidate. The review in evidence.tar.gz maps its preloaded packet pointer and register-valued headlen comparison to P 0x108-0x12c for post-JtM20y. Pointer clobber, alternate-entry and compared-register clobber checks pass for both named requests.

| Application or request | Before | After |
|---|---|---|
| Cilium named requests | 0/2 accepted | 1/2 accepted |
| post-JtM20y | refused B1119, packet offset, processed 1941 | accepted, processed 6740, stack 248 |
| post-p6yvsV | refused B232, packet offset, processed 212 | refused B159, map-value range, processed 144, stack 88 |
| Cilium full application | retained census 25/27 accepted | coordinator census pending for landed commit |

The actual per-program loads were performed once per final candidate in acilpkt2 on spark-9773; this step reviews and lands that exact saved candidate, as requested. Verification-tool revision used by those loads: 7af777daa2130dff6b77289e410a0e3e1cdbb473. Logs and objects remain at /workspaces/kprog-raw/acilpkt/acilpkt2/{gen-final,probe-verdicts}/. Their source digest and all four proof/B digests match the retained manifest. This step adds no generation or load run. No accepted named request was lost.

Next: keep recognized packet-guard branches out of generic CMP/branch fusion in render_program, preserving flag semantics and the guard's pointer initialization. Then generate and load newly generated B for both named requests. The remaining post-p6yvsV refusal is a translation defect at P 0x68, not an established P-side refusal. The exact start files and evidence paths are in result.md. This step ends after landing the first requested gain. No infrastructure blocker occurred.
