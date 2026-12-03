# arm64 Tracee range candidate: three further stock-verifier loads

Three newly generated B were each loaded once on spark1 (spark-9773), in a KVM guest running kernel 7.0.0-rc2+. The guest exited after writing all three verdicts. Source: 56899a5db59f3ddeac148ad62b9465c6124f46a5 plus /workspaces/kprog-raw/atrrange14/candidate.patch (50 insertions). Verification utility commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473; verify_guest.py equals that commit's file byte for byte. manifest.json retains the candidate and input hashes; guest.log retains kernel, native-link and module hashes. Production changes landed this step: zero.

| Request | Baseline first refusal | Candidate first refusal | Processed before / after |
|---|---|---|---|
| post-HjFXMH | B49050, R0 range maximum | B63293, stack write r10-648 size 8 | 343942 / 11765 |
| post-LZV15h | B8477, R0 range maximum | B33925, processed-instruction limit | 33506 / 16777217 |
| post-MK9IhI | B1244, R0 range maximum | B6008, processed-instruction limit | 95317 / 16777217 |

post-HjFXMH: B63287 reloads the config_map value pointer into r4 from r10-120; B63293 spills r4 to r10-648. B63290 takes the r2==0 branch before the store. Stack depth is 440. Object disassembly places the store in LBB_END0_13362, between generated C lines 2365 and 2368. Route this request, together with post-BaOvv0 and post-FALQqL from atrrange16, to the aframe12 continuation. The source used for these loads predates the landed db3677492b frame change.

post-LZV15h: the verifier stops after 16777217 processed instructions (limit 16777216), at the last printed B33925 tag-dispatch branch. The retained suffix shows the B33982 back edge to B33918, r7 advancing 3947 to 3948, a byte probe read, and a byte store into bufs. total_states=804701, peak_states=3739, max_states_per_insn=50; stack depth 320+0. Object line 13647 identifies the tag dispatch. This establishes a processed-instruction-limit refusal; the last instruction identifies the stopping point.

post-MK9IhI: the verifier stops after 16777217 processed instructions, last printed B6008 (r0<2), with r0=588. The retained suffix shows the B6421 byte-copy back edge, a return from the copy callee to B5996, and decoding the returned value before B6008. total_states=1278103, peak_states=1970, max_states_per_insn=14; stack depth 160+8. Object lines 5235 and 5329 surround the caller branch. The two processed-instruction-limit cases require a compiler-side complexity diagnosis using these loops and states. No P-side defect or acceptance of the original range condition is established by these three refusals.

| Application / cohort | Before | After this step |
|---|---|---|
| Tracee three newly loaded requests | 0/3 accepted | 0/3 accepted |
| Tracee 21-request range group | 0/21 baseline; 0/6 retained candidate | 0/9 retained candidate; 12 pending |
| Tracee application | historical 62/154 with P | current application census unmeasured |
| Tetragon, Katran, Cilium, BCC, OTel | no requests in this step | no requests loaded; application census unmeasured |

The nine retained candidate verdicts are post-RWetOk, post-3mXO9a, post-B0KoCB, post-B8AtyB, post-BaOvv0, post-FALQqL, post-HjFXMH, post-LZV15h and post-MK9IhI. Seven stop at the auxiliary frame; two stop at the processed-instruction limit. With zero measured gains the candidate remains unlanded.

Generation remains active in /var/tmp/kprog-worktrees/kprog-atrrange14 (launcher 1319539, gen.py 1319542), TTL around 08:37 UTC on 2026-12-03. At receipt preparation post-NKrkzP and post-OS7OZf had completed generation. Next: start from pending.tsv and prepare.py, package newly generated requests from ../atrrange14/gen and load each once. Keep the existing source stable while its generation runs. After generation ends, save/drop the worktree through wt.sh, then assess the retained range candidate against current master including db3677492b; fresh generation on that source can evaluate the frame-blocked requests. Give the two complexity cases their own compiler-side diagnosis using load-diagnostic.json, the retained contexts and original P requests. Every stock-verifier refusal remains recorded. No timing runs were made.
