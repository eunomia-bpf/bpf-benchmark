# arm64 Tracee zero-comparison translation: six retained refusals

Production candidate: 290685531a3d1c69472be80c7936d3b53983325e, Preserve materialized arm64 addresses in zero branches. It adds 17 lines to pass 2 in kprog/verifier_shaping.py. The task worktree was dropped by the 3-hour reaper at 2026-12-03T19:07:14Z. The candidate is saved at /workspaces/kprog-raw/worktrees-saved/kprog-asubptr-20261203T190714Z/0001-Preserve-materialized-arm64-addresses-in-zero-branch.patch and was not landed on master.

| Application and cohort | Before accepted | Candidate accepted | Candidate refused |
|---|---:|---:|---:|
| Tracee named requests | 0/6 | 0/6 | 6/6 |

No application-wide census was run. The supplied baseline receipt 20261203T155038Z records Tracee 73/154 and all applications 191/325; those are the supplied snapshot's counts. This task landed no generator change.

Every named request has P instruction 0x1364, encoding b40004f8, cbz x24, 0x1400. The BTF line at each original refusing B index names ARM64_SIM_A64_CBZ(ARM64_X24, 0x1364, 0x1400, arm64_l_1400). P's preceding 0x12d8 adds 120 to x10 to form x24. P has a zero comparison here; the scalar-minus-pointer operation is introduced by LLVM rewriting the simulator's materialized-address comparison. instruction-evidence.txt contains each request's P window and original checker state. B-to-P.txt records each BTF mapping.

| Request | Original B index | Original processed | Candidate B index | Candidate processed | Candidate refusal |
|---|---:|---:|---:|---:|---|
| post-5BycZy | 124790 | 12442 | 61927 | 24417 | stack write -520, size 4 |
| post-7Qnv2s | 124790 | 12442 | 61927 | 24417 | stack write -520, size 4 |
| post-Fa3tiZ | 57953 | 6411 | 61927 | 24417 | stack write -520, size 4 |
| post-NgKbN3 | 57953 | 6411 | 61927 | 24417 | stack write -520, size 4 |
| post-XNsb6b | 60909 | 8025 | 61927 | 24417 | stack write -520, size 4 |
| post-hy9rXv | 60919 | 8028 | 61927 | 24417 | stack write -520, size 4 |

The candidate materializes each full-width CBZ/CBNZ input, retains it across the existing tied-register opacity barrier, and calls the existing branch macro. It preserves the source value, both branch outcomes and NZCV. It generated six B with source start/end 290685531a and no source diff. bsame.py compared each candidate against its retained B: all six changed executable sections and relocations. Each changed B was loaded once on spark-9773, in one KVM guest with two concurrent loads. All six received the checker refusal "invalid write to stack R10 off=-520 size=4". Each log reports stack depth 512 and processed 24417. after-B-lines.txt maps the new first refusal to the translation of P 0x11cc, ldr x8, [x24, w9, uxtw]. This precedes P 0x1364, so these loads do not establish that the original zero-comparison path now passes. The guest recorded ASUBPTR_GUEST_STATUS:0 and powered off. result.tar.gz keeps all six logs and loader records plus the guest log and Spark identity. generation-identities.json keeps source, tools, B hashes and verdicts; input-identity.json keeps transfer hashes.

Verification utility tree: 290685531a; last kprog/verify change 2bd897813666ac8b475ef08c9d874681cc8c03e8. verify-b SHA256 9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e; kernel image SHA256 0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265. The checker produced full refusal summaries for these loads.

Next: resume this problem in a fresh task worktree, starting from the saved candidate patch, /workspaces/kprog-raw/asubptr/narrow.py, and after-B-lines.txt. The narrowing draft selects zero tests following native immediate ADD/SUB definitions; it has not been applied, generated or loaded. Reduce the scope of pass 2 shaping and the resulting compiler spills, generate new B, compare against both retained original and candidate objects, and load only changed B. The current remaining refusal is B-side stack allocation; it is not classified as a P-side defect. Acceptance is still pending.

The attempted second generation started after cd to the reaped worktree failed, so it used shared master. Its exact process tree was stopped and is recorded in stopped-gen2.json; it supplied no checker loads or acceptance counts. No shared production change or production commit resulted from that command. Raw output and scripts remain under /workspaces/kprog-raw/asubptr/. The task transfer server was stopped. No generation or guest process started by this task remains active.
