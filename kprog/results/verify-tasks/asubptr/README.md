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


## Session 3: four generated candidates and 24 per-program refusals

The named Tracee cohort remains 0/6 accepted. All four rounds generated six B and loaded each changed B once. The six requests are post-5BycZy, post-7Qnv2s, post-Fa3tiZ, post-NgKbN3, post-XNsb6b and post-hy9rXv. No production change from this session landed. No application-wide census was run by this task; the supplied 20261203T155038Z snapshot remains a separate record.

| Round | Source commit | Tracee accepted before | Tracee accepted after | First refusal for all six | Processed | Reported stack depth |
|---|---|---:|---:|---|---:|---:|
| round3 | ad266092b303cd3cfc348230caf63e322b8885e5 | 0/6 | 0/6 | B61804, stack write -520 size 4 | 24391 | 512 |
| round4 | 6a002ff89b9d71c57e3c5c858304c9d8b7261b1e | 0/6 | 0/6 | B61857, stack write -520 size 4 | 24392 | 512 |
| round5 | 05d5b02fdad3328b6cbbe29963fd6e3e8c780dfa | 0/6 | 0/6 | B61937, stack write -520 size 4 | 24454 | 504 |
| round6 | 15a801187299d2fd644be68b14e409fba8973aca | 0/6 | 0/6 | B61937, stack write -520 size 4 | 24454 | 504 |

The entry candidate was rebased onto master 2d8b43e0932234b0da6dbbcf64c417f6448ccde3 before round3. The saved sequence contains ee401a0b914bba7d28375fc6025e6f769df48547 (address-arithmetic selection), ad266092b3 (direct zero-test edges), 6a002ff89b (conditional-load joins outside independent branch entries), 05d5b02fda (separate coordinate materialization) and 15a8011872 (existing C zero predicate for raw values). The final candidate adds 44 production lines in kprog/verifier_shaping.py. The sequence was saved and removed by the worktree reaper at 2026-12-03T22:27:15Z: /workspaces/kprog-raw/worktrees-saved/kprog-asubptr-20261203T222715Z/. This session landed zero production lines.

Round3 shaped seven zero tests. Round4 retained the five address-or-load comparisons at P 0x1364, 0x1620, 0x18dc, 0x1b9c and 0x1e5c, preserving the existing lowering at 0x74c and 0x113c. Round5 separated the simulator's existing STACK and RETURN coordinate materialization from the raw-value zero comparison. Round6 replaced the raw-value explicit branch edge with the existing zero-predicate macro and its tied-register opacity barrier. These source forms retain the original zero predicate, both branch outcomes and NZCV. They introduced no refusal path. Each generated P proof object is byte-identical to its retained round2 proof object; the per-round generation-identities.json records the hashes.

For every request, the original refusal maps to P 0x1364, cbz x24, 0x1400. P 0x12d8 forms x24 as x10 + 120, and 0x12e0 conditionally replaces it with a loaded value. The new first refusals map to the generated load corresponding to P 0x11cc, ldr x8, [x24, w9, uxtw]. P-stack-instruction-evidence.txt keeps the P window for each request; every round's instruction-evidence.txt keeps its BTF mapping and a 24-line checker window. The compiler stores a scalar tag value 3 at fp-520 after spilling event_data_map and task_info_map pointers. This occurs before P 0x1364, so these loads do not establish acceptance of the original zero-comparison path. The remaining cause is B-side stack allocation; no P-side defect is established for these six requests.

Each round's bsame.tsv compares its B against the retained baseline and preceding candidates. All 24 comparisons against the corresponding retained round2 B reported executable/relocation differences; only changed B were submitted. Each round used one KVM guest on spark-9773, with two concurrent per-program loads. All guests recorded ASUBPTR_GUEST_STATUS:0 and powered off. The first round4 transfer returned HTTP 404 before the archive was ready, before a guest or program load; transfer-before-ready.log preserves that error. The subsequent transfer supplied round4's single set of six loads.

The verification utility's last source change is 2bd897813666ac8b475ef08c9d874681cc8c03e8. verify-b SHA256 is 9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e; the kernel image SHA256 is 0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265. Per-round result.tar.gz keeps the full checker logs, loader records, guest log and Spark identity; generation-identities.json, input-identity.json, source.json and candidate.patch keep the source and artifact identities. Python syntax checks, full generation and diff checks completed for the candidates. The checker and P were unchanged.

The session began at 19:47 UTC. A pending transport query resumed at 22:24 UTC after a long connection timeout; round6 generation had completed in the Workspace. The final six changed B were then loaded once and the receipt collected. Generation and guest jobs are finished, and the owned transfer servers are stopped.

Next: recover the five saved patches into an authorized task worktree, then investigate the compiler's tag spill at B61937 before changing the zero-test form again. Start from session3/round6/instruction-evidence.txt, session3/P-stack-instruction-evidence.txt, /workspaces/kprog-raw/asubptr2/round6/gen/, kprog/verifier_shaping.py (Arm64RangeProvenance.append_compare_range and frame_allocation), and kprog/arm64/arm64_sim_local_bpf.h (the indexed-load expansion). Remove the B-side frame growth while preserving the P load and branch semantics, generate new B, compare against retained round6 objects, load only changed B once, and land only on a named-program gain with no loss.
