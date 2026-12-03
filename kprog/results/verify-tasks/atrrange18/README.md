# arm64 Tracee range candidate: two stock-verifier loads

Each newly generated B was loaded once on spark1 (spark-9773), in one KVM guest running kernel 7.0.0-rc2+. The guest completed both requests and powered off. Source: 56899a5db59f3ddeac148ad62b9465c6124f46a5 plus the retained atrrange14/candidate.patch (50 insertions). Verification utility commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473; verify_guest.py matches that commit byte for byte. manifest.json records input and candidate SHA-256 hashes; guest.log records kernel, linker and module evidence. Production changes landed this step: zero.

| Request | Baseline | Candidate | Processed before / after |
|---|---|---|---|
| post-NKrkzP | Refused B52791, R0 range maximum | Refused B65112, stack write r10-520 size 8 | 3572 / 11896 |
| post-OS7OZf | Refused B912, R0 range maximum | Accepted, stack 104 | 135822 / 435794 |

post-NKrkzP: B65110 sets w3=0, B65111 takes the nonnegative r1 path, and B65112 spills r3 to r10-520. The verifier reports stack depth 480. Object disassembly identifies LBB_END0_13975, between generated C lines 2726 and 2732. The baseline retained R1 maximum 65535 at B52786; B52791 writes four bytes at event_data_map offset 65673, past value_size 32536. The new refusal is an auxiliary B-frame write; no P-side defect is established. This B predates db3677492b, the landed auxiliary-frame reduction.

| Application / cohort | Before | After this step |
|---|---|---|
| Tracee two loaded requests | 0/2 accepted | 1/2 accepted |
| Tracee 21-request range group | 0/21 baseline; 0/9 retained candidate | 1/11 retained candidate; 10 pending |
| Tracee application | Baseline census 62/154 | Current application census unmeasured |
| Tetragon | Baseline census 49/114 | No requests loaded; current census unmeasured |
| Katran | Baseline census 1/1 | No requests loaded; current census unmeasured |
| Cilium | Baseline census 10/27 | No requests loaded; current census unmeasured |
| BCC | Baseline census 22/23 | No requests loaded; current census unmeasured |
| OTel | Baseline census 4/6 | No requests loaded; current census unmeasured |

The retained candidate cohort has one accepted, eight auxiliary-frame refusals and two processed-instruction-limit refusals. The candidate remains unlanded; the application census records future master results independently.

This session ends after the two-request load and diagnosis step. Active generation in kprog-atrrange14 remains preserved (launcher 1319539, gen.py 1319542; TTL around 08:37 UTC 2026-12-03). Next start from pending.tsv, candidate.patch and load-diagnostic.json. Four further pending requests already have generated artifacts: post-TnsNgx, post-X3m69G, post-bdmdyi and post-djjiwy; load each once through the retained prepare.py/load.py workflow. When generation ends, drop atrrange14 through wt.sh. Create task worktree atrrange18 on current master, apply the retained range candidate to that source, then generate fresh B for the eight frame-refused requests and the accepted post-OS7OZf control. Use that worktree's gen.py and retain its exact source/verification commit. Land through wt.sh only after the problem cohort gains with no accepted requests lost. Start compiler-side complexity diagnosis for post-LZV15h and post-MK9IhI from atrrange17/load-diagnostic.json. No timing runs were made.
